# Contract: traditional vs CenFL vs semidecentralized FL, with a live control panel

Objective: compare three paradigms, three aggregation methods and three aggregator-selection policies on three datasets
with Dirichlet partitions, and show and control runs live in a browser. All types are in `semifl/types.py` (frozen).
Python 3.12, only `numpy`, `torch` (CPU), `cryptography`, `matplotlib`, `pandas`. No pytest, scikit-learn, scipy, Flask or CDN.
Tests use stdlib `unittest`, synthetic data and no network beyond 127.0.0.1. Code and comments in English, UI text in Spanish.
Tracks are built in parallel: a module of another track may be absent in your worktree. Import it lazily inside functions
and, in tests, inject fakes that satisfy the types. Do not write a substitute for it in your own files.

## Modules and public functions (one owner each)

### data: `semifl/data.py`, `experiments/prepare_data.py`
- `load_dataset(name, seed=0, max_train=12000, root="data") -> DataBundle`. `fashion` reads the four IDX `.gz` files in `data/raw/`;
  `cifar10` reads `data/raw/cifar-10-python.tar.gz`; `har` reads `data/raw/har.zip` (UCI HAR, which may be nested: the outer zip holds
  `UCI HAR Dataset.zip`; use `train/X_train.txt`, `train/y_train.txt`, `test/...`, labels 1..6 -> 0..5).
  `synthetic` is generated: 6 classes, shape (1,8,8), learnable, 3000 train pool, 600 test, no file needed.
  The tar is untrusted: read members in memory with a restricted unpickler that allows only numpy array reconstruction and builtin
  containers, never `extractall`. Missing file -> `FileNotFoundError` naming the file and `experiments/prepare_data.py`.
- Official test set stays test. From the official train set, a stratified seeded draw keeps `max_train` samples (all if fewer);
  validation is another stratified draw from the remainder, size `min(2000, remainder)`. If the remainder is too small, take 10% of
  train as validation first. Train, validation and test never share a sample. HAR keeps the official subject split for test.
- Normalization uses training-set statistics only (per channel for images, per feature for HAR with std floor 1e-6).
- HAR reads only the four feature/label text files, including from a nested ZIP. Unused inertial signals are not decompressed.
  A CenFL TCP server builds its state holder without loading a dataset: it has no training data.
- `dirichlet_partition(y, n_clients, alpha, seed, min_size=10) -> list[np.ndarray]`: for each class draw p ~ Dir(alpha * ones(K)) and
  split that class's shuffled indices by the cumulative p. Every index is assigned exactly once. Redraw everything while any client has
  fewer than `min_size` samples (max 1000 draws, then ValueError). Same seed -> identical result.
- `partition_stats(y, parts, num_classes) -> dict`: `counts` (K x C ints), `sizes`, `mean_entropy` (normalized by log C),
  `missing` (zero cells), `size_cv` (sample std / mean).
- `prepare_data.py [--dataset all|fashion|cifar10|har]` downloads missing raw files over HTTPS, prints source, size and SHA-256.

### algorithms: `semifl/aggregators.py`, `semifl/policies.py`
- `make_aggregator(config) -> Aggregator`. Let d = sum n_k/N * delta_k. Pure functions, float32 out, inputs never mutated;
  empty updates -> ValueError; mismatched keys/shapes -> ValueError; updates are sorted by client_id so the result is order independent.
  - fedavg: w + d. No state. (McMahan et al. 2017)
  - fedavgm: m = beta*m + d; w + server_lr*m. State {"m"}. (Hsu et al. 2019)
  - fedadam: m = 0.9 m + 0.1 d; v = 0.99 v + 0.01 d^2; w + adam_lr * m / (sqrt(v) + tau). m0 = 0, v0 = tau^2, no bias correction.
    State {"m","v"}. (Reddi et al. 2021)
- `make_policy(config) -> Policy`. All choose only from `ctx.eligible`; empty -> ValueError.
  - round_robin: keeps the last chosen id; next id in the cyclic order c1..cK that is eligible. First choice c1.
  - lottery: uniform over eligible with its own `np.random.default_rng([seed, 7919])`, one draw per call.
  - hysteresis (our proposal, "HR: histéresis con relevo"): keep the current aggregator while its estimated cost is
    within `hr_margin` of the best, move the role after `hr_max_turns` consecutive turns, and exclude a node that failed
    for `hr_cooldown` selections. Full definition in `contracts/didactic.md`.
    - `scores` holds every eligible score; `reason` says which term decided.
  - adaptive (the team's resource score, ported from their `AggregatorSelector`): score = 0.30 (1 - cpu/100)
    + 0.20 (1 - ram/100) + 0.25 / (1 + latency_ms/100) + 0.15 reliability + 0.10 / (1 + times selected); the highest
    score wins, ties go to the lowest id. reliability = committed turns / turns as aggregator, 1 before the first turn.
    Inputs come from `SelectionContext.resources` {id: Resources(cpu, ram, latency_ms)}: modelled by
    `SimNetwork.resources(id, round)` in simulation, measured by the `RESOURCES` RPC (psutil, RTT of the call) in TCP.
    A client without cpu or ram is skipped; with nobody measured the least selected client wins. The Decision sets
    `higher_is_better=True` and `terms` {id: {cpu_free, ram_free, network, reliability, fairness}} (weighted parts).

### learning: `semifl/models.py`, `semifl/training.py`
- `build_model(input_shape, num_classes) -> nn.Module`: (1,28,28) the 20,490-parameter CNN of `common/model.py` (reuse it); (3,32,32) a CNN
  of 3 conv layers without batch norm, 60k-120k parameters; (1,8,8) a small CNN; 1-D shapes an MLP with one hidden layer of 64.
- `init_weights(input_shape, num_classes, seed) -> Weights` (deterministic), `set_weights(model, w)`, `get_weights(model) -> Weights` (copies).
- `train_local(w, X, y, config, seed, input_shape, num_classes) -> (Weights delta, float mean_loss)`: SGD, fresh optimizer, seeded shuffle,
  no global RNG side effects that change another client's result. `local_seed(run_seed, round, client_id) -> int` is stable across processes
  (hashlib, not `hash`).
- `evaluate(w, X, y, input_shape, num_classes) -> {"loss","accuracy","macro_f1"}`; F1 of a class with zero denominator is 0.
- `train_traditional(bundle, config, emit, should_stop) -> dict`: pooled data, `rounds * local_epochs` epochs, same model, init, SGD and batch
  size. Emits the same events as the engine (round = local_epochs epochs), 0 bytes. Returns the summary dict below.

### engine: `semifl/network.py`, `semifl/node.py`, `semifl/engine.py`
- `SimNetwork(client_ids, seed)` implements Timing. Base Mbps cycle 20, 10, 5, 2 and speed 1.5, 1.0, 0.7, 0.5, assigned to clients by a seeded
  shuffle; bandwidth varies per round as a log AR(1) (rho 0.8, sigma 0.25), independent of the call order. `server`: 100 Mbps, speed 4.
  transfer = nbytes*8 / (min(b_hub/fanout, b_other)*1e6) + 0.02 s, where the hub is the aggregator (src on download, dst on upload);
  a handoff has fanout 1. train = n*epochs*4e-4/speed. agg = nbytes*n_updates*2e-9/speed + 0.005. Telemetry = own link of that round with 10% log-normal noise.
- `NodeCore` (weights, inbox, training, commit) and `LocalNode(core)` implementing NodeHandle; `LocalNode.set_alive(bool)`: while down every call
  except `ping` raises NodeUnavailable. State survives a disconnection, but a returning node's stale version is never used as if it were current.
  An update is stored once per (round, attempt, client): a duplicate or stale one is ignored. `commit` uses exactly `participants`, and fails
  with ValueError if one is missing.
- `Engine(config, nodes: dict[str, NodeHandle], aggregator, policy, timing, evaluate_val, evaluate_test, init_weights, emit, set_alive=None)` with
  `run() -> summary`, `stop()`, `request_alive(client_id, alive)` (thread-safe; applied at the next safe point, for the live panel).
  CenFL uses the fixed node `server`, which has no data; in semifl there is no `server`.
- Round: apply faults -> eligible = pinged clients -> select -> handoff if the holder changed (round 1 installs version 0 on every eligible node:
  bytes counted as kind "init", not in the totals) -> every eligible client trains from the aggregator -> commit -> validation.
  A client lost while training is skipped with event `client_lost`; the round continues with the rest. Nobody left -> `round_skipped`.
- Failover (semifl): if the aggregator fails at handoff, training or commit, emit `failover`, call `policy.observe(agg, False)`, exclude it for this
  round, select again, attempt + 1, and repeat the round's training. Bytes already sent stay counted, and are added to `wasted_bytes`.
  The state source is a live node whose `export_state().version` is the committed one (the previous holder keeps its copy). If none is left, the newest
  `model()` among live nodes is installed with fresh optimizer state: event `state_lost` {from_version, to_version}. Never silently reset.
- CenFL with the server down: `round_skipped` reason `server_down`; training resumes when it returns.
- One committed version per successful round. Every committed round emits `round_committed`.
- Equal conditions: with no faults, the same dataset, alpha, seed and method give identical weights for every policy and for CenFL
  (bitwise; participants are sorted). This is the acceptance example.
- Byte accounting without faults, B = model bytes, S = state bytes: CenFL 2*K*R*B; semifl 2*(K-1)*R*B + h*S, with h handoffs after round 1.
  S = B, 2B, 3B for fedavg, fedavgm, fedadam.
- Round seconds (timing given) = handoff + max down + max train + max up + agg; communication seconds exclude train and agg. Without timing, use reports.

### tcp: `semifl/tcp.py`
- `python -m semifl.tcp --client-id c1 --config FILE --port P [--host 127.0.0.1] [--key FILE]` runs a real node: builds its own shard from the config, and serves
  RPCs on `common.protocol.Connection` (Fernet when a key is given; non-loopback hosts require a key). Data plane is node to node: `handoff` and
  `train` make the node dial its peer; the panel process never relays weights in a round.
- `RemoteNode(client_id, host, port, key=None, timeout_s=60)` implements NodeHandle; any socket error, timeout or refused connection -> NodeUnavailable.
  `TcpCluster(config, workdir)` spawns the processes on free loopback ports with a generated key: `.nodes`, `.kill(id)`, `.restart(id)`, `.close()` (no child left behind).
  It also takes `addresses: dict[id, (host, port)]` for nodes started by hand on other machines. A node ignores malformed messages and stays up. `restart` returns after the node answers.

### runner: `semifl/runner.py`
- `run(config, out_root="runs", emit=None, run_id=None, control=None) -> summary`: builds everything for the config and writes `runs/<run_id>/`: `config.json`,
  `events.jsonl` (flushed per line), `rounds.csv`, `summary.json` (also on error or stop, `status` completed|stopped|error). CLI: `python -m semifl.runner --set key=value ...`.
- `RunControl`: `stop()`, `set_client(id, alive)`; forwards to the engine (sim) or kills and restarts processes (tcp). Safe before the engine exists.

### experiments: `experiments/grid.py`, `experiments/analyze.py`
- `grid.py --profile smoke|preliminary|full [--jobs N] [--out results/raw] [--list]`: resumable (skips configs whose summary is completed); one subprocess per worker, 1 torch thread.
  full = 549 runs (3 datasets x 4 alphas x 3 methods x (cenfl + 4 policies) x seeds 11, 22, 33, + 9 traditional). preliminary = alphas 0.1, 0.5, 1 and 10 on fashion with every method and
  policy, plus alpha 0.5 and 0.1 fedavg and fedadam on the other two, 3 seeds, + traditional. `config_key(config)` is a stable readable id.
- `analyze.py [--raw results/raw] [--out results]`: `runs.csv`, `summary.csv` (mean, sample std ddof=1, n), `summary.md` (Spanish tables) and PNG figures: quality vs alpha per dataset,
  curves, payload split (model vs handoff), time per policy, Jain index, partition heatmaps. A cell with n < 3 is labelled as such. Missing runs never fail it, and are listed.

### panel server: `dashboard/server.py`
- `python -m dashboard.server [--port 8765] [--runs runs] [--results results]`: stdlib `ThreadingHTTPServer` on 127.0.0.1. One run at a time, FIFO queue. `create_app(runs_dir, results_dir, run_fn) -> server` for tests.
- `GET /api/options` {datasets, paradigms, methods, policies, alphas, runtimes, defaults, available: {dataset: bool}}; `POST /api/runs` {"configs": [..1..50]} -> 202 {ids} or 400 {error};
  `GET /api/runs` -> [{id, status, config, summary}] newest first; `GET /api/runs/<id>` -> {id, status, config, summary, events};
  `GET /api/runs/<id>/stream` SSE: replay from `events.jsonl`, then live, honours `Last-Event-ID`, heartbeat comment every 10 s, ends after `run_finished`;
  `POST /api/runs/<id>/stop`; `POST /api/runs/<id>/clients/<cid>` {"alive": bool}; `GET /api/results` -> rows of `summary.csv`; `GET /api/partition?dataset&alpha&seed&clients&max_train` -> partition_stats.
- Ids match `[A-Za-z0-9._-]{1,120}` and never `..`; static files only from `dashboard/static`. POST needs `Content-Type: application/json`, body <= 256 KB, Host in {127.0.0.1, localhost}:port, and a matching Origin if present (else 403).

### panel UI: `dashboard/static/**` (plain ES modules, inline SVG charts)
Three views: **En vivo**, **Configurar**, **Resultados**. Organizing idea: the aggregator role is a baton. The main figure is a relay chart: one lane per node, time left to right by round, a line that
carries the baton between lanes, handoff size on the step, marks for disconnections, failovers and lost state. Beside it: validation accuracy, macro F1 and loss curves, bytes and time per round,
policy scores for the current round with the reason, node list with a connect/disconnect button each, event log, stop button. Configurar: every RunConfig field, presets, multi-select sweep that shows how many
runs it queues, partition preview heatmap, fault schedule. Resultados: filterable mean ± std table, quality-vs-alpha and payload charts, comparison of selected past runs. Loading, empty, error and disconnected-server states.
Works offline, at 1280 px and at 390 px, light and dark, contrast >= 4.5:1, keyboard reachable; colour never the only signal; untrusted strings via textContent only.

## Events (JSON objects; the engine adds `seq` from 1 and `t` unix seconds)
`run_started` {config, clients:[{id,n_samples,class_counts}], model_bytes, state_bytes} - `aggregator_selected` {round, attempt, aggregator, previous, scores, reason, eligible, terms, higher_is_better, resources} -
`handoff` {round, source, target, bytes, seconds} - `client_update` {round, attempt, client, loss, n_samples, down_bytes, up_bytes, train_seconds} -
`round_committed` {round, version, aggregator, participants, val:{loss,accuracy,macro_f1}, bytes:{down,up,state,wasted}, seconds:{total,comm,train,agg,handoff}, cumulative:{bytes,seconds}} -
`client_down` / `client_up` {round, client} - `client_lost` {round, client} - `failover` {round, attempt, failed, phase} - `state_lost` - `round_skipped` {round, reason} - `run_finished` {status, summary} - `run_error` {message}.
CenFL uses aggregator `server`; traditional uses `server`, no transfers.

## Summary
`aggregator_selected.resources` is `{id: {cpu, ram, latency_ms}}` for adaptive decisions (empty for other policies).
It preserves the raw inputs alongside weighted terms, so a hardware run can independently reconstruct every score.
Non-finite resource values and score weights are rejected. Missing measurements still use the documented fallback;
hardware acceptance explicitly requires measured scores rather than accepting that fallback.

{status, config, test:{loss,accuracy,macro_f1}, val_best_accuracy, rounds_committed, rounds_skipped, total_bytes, bytes:{down,up,state,wasted}, bytes_per_round, seconds_total, seconds_comm, handoffs, updates_ok, updates_per_mib, failovers, counts:{id:int},
jain, model_bytes, state_bytes, partition: partition_stats or null, wall_seconds, time_kind: "modelled"|"measured"}. Test data is used once, after the last round. Jain covers the K clients; null for cenfl and traditional. updates_per_mib (AV/MiB) = updates_ok * 2^20 / total_bytes, where updates_ok sums the participants of committed rounds; null when no bytes moved.

## Negative cases (must hold)
Killing the aggregator in phase `aggregate` never loses the run: the round is committed once, by another client, and versions stay consecutive. A policy never returns an ineligible client. An update counted twice, a silent
optimizer reset, test data used before the end, and a 200 for a cross-origin POST are failures.

## Limits
Minimum code that meets this. No new dependency beyond `psutil` (optional at run time: without it a TCP node reports no CPU or RAM and the adaptive policy skips it). Do not edit `common/`, `server/`, `client/`, `tools/` or `data/prepare.py`: they are the earlier CenFL system and stay working.

## semifl/hub

- `python -m dashboard.server --hub-port 5000 [--hub-host 0.0.0.0] [--key secret.key]` starts the panel and a hub. Remote nodes run `python -m semifl.remote --config remote.json` (`hub_host`, `hub_port`, `client_id`, `key_file`, optional `retry_delay_s`), dial the hub, send `HELLO {client_id}` encrypted with the shared key and keep that connection open. A wrong key or a malformed HELLO is dropped. A second connection with the same id replaces the first.
- The connection is a Tunnel: frames `{"t": "req"|"rep", "id", "m"}` in both directions. Hub to node: `SETUP {config}` (build the core for this run), `RPC {msg}` (one NodeServer request; `{"down": true}` if the node is not set up), `DROP` (forget the state). Node to hub: `DIAL {peer_id, host, port, msg}`, which the hub performs on its side with the run's key.
- In a TCP run every client id connected to the hub is played remotely; the rest are spawned locally. The hub binds one loopback proxy port per remote node and passes them to `TcpCluster(addresses=..., key=..., controls=binding)`. `kill` marks the node down and drops its state; `restart` sends SETUP again. A node that drops its connection is unavailable until it reconnects and the panel marks it alive.
- `GET /api/hub` returns `{"enabled", "port", "connected": [ids], "peers": {id: address}}`; the Configure view shows it under *Entorno* when the runtime is TCP.
