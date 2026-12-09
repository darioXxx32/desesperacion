# Contract: didactic final-exam repository

Read `contracts/semifl.md` for the system (paradigms, methods, engine, runner, TCP, panel). This contract changes
only what is listed here. Everything else (datasets, models, Dirichlet partitions, alphas 10/1/0.5/0.1, seeds,
aggregators FedAvg/FedAvgM/FedAdam, round-robin, lottery, engine, TCP runtime, panel features) stays as it is.

## Objective

A repository the team shares to run and defend the Machine Learning final exam: compare traditional learning,
CenFL and semidecentralized FL; three aggregation methods; three aggregator-selection policies (round-robin,
lottery, and our proposal HR); three datasets; Dirichlet alpha 10, 1, 0.5, 0.1; three seeds. It is a teaching
resource, not a research artifact: code and documents explain the ideas plainly and claim only what the results
show. The earlier proposal policy and its parameters are removed from code, tests, panel and documents.

## The proposed policy: HR, "histéresis con relevo"

Id `hysteresis`. Spanish display name "HR (histéresis con relevo)". Short label "HR".
`semifl/types.py`: `POLICIES = ("round_robin", "lottery", "hysteresis")`; `RunConfig.policy` defaults to
`"hysteresis"`; new fields replace the old ones:

| Field | Default | Valid range | Meaning |
|---|---|---|---|
| `hr_margin` | 0.25 | 0 <= h <= 10 | keep the current aggregator while its cost <= (1 + h) * best cost |
| `hr_max_turns` | 3 | 1 <= T <= 500 | consecutive successful rounds after which the role must move if anyone else is eligible |
| `hr_cooldown` | 2 | 0 <= R <= 500 | selections a node is excluded after it fails as aggregator or goes down while holding the role |

Invalid values are rejected by the same validation path as the other fields.

Cost of node i, in seconds (same estimate the old code used, kept because it is easy to explain):
`c_i = (2*(K_e-1)*model_bytes + (0 if i == ctx.previous else state_bytes)) * 8 / (b_i * 1e6) + g_i`,
where K_e is the number of candidates, b_i and g_i are EWMAs (weight 0.5 on the newest) of
`ctx.telemetry[i].bandwidth_mbps` and `.agg_seconds`; with no telemetry yet for i, use the median of the known
values, or 10 Mbps and 0.05 s when none is known. Telemetry with bandwidth <= 0 or agg_seconds < 0 raises ValueError.

`select(ctx)`:
1. `E = ctx.eligible`; empty raises ValueError. `C = E minus nodes whose cooldown counter is > 0`; if C is empty,
   `C = E`. Then every counter above 0 drops by 1 (so R = 2 excludes a node from exactly the next two selections).
2. The holder is `ctx.previous`; `t` is its count of consecutive successful turns (from `observe`).
3. Keep the holder when it is in C, `t < T`, and `c_holder <= (1 + h) * min_{j in C} c_j`.
4. Otherwise choose the argmin of c_j over C, ties by id; when the holder is in C, `t >= T` and `|C| > 1`, the holder
   is left out of that argmin (the relay).
5. `Decision.scores` = {j: c_j for j in C} (seconds, lower is better). `Decision.reason` is one short Spanish sentence
   that says which rule decided: keep (within the margin, turn t of T), relay (turn limit reached), lowest cost,
   or cooldown. Numbers use a decimal comma.

`observe(agg, ok)`: when ok, `t` becomes t+1 if agg is the node counted so far, else 1 (new holder). When not ok:
agg's cooldown counter is set to R and `t` resets to 0.
`observe_alive(cid, alive)`: when `alive` is False and cid is the node whose turns are being counted, its cooldown is
set to R and `t` resets to 0. Other calls change nothing.

Acceptance example: three nodes, c1 at 100 Mbps, c2 and c3 at 10 Mbps, agg 0.05 s, model 1,000,000 bytes, state
2,000,000 bytes, T = 3. Round 1 (no previous) chooses c1. With previous c1 and each round observed ok, rounds 2 and
3 keep c1; round 4 relays to c2 (c2 and c3 tie, id decides). Round 5 with previous c2 returns to c1, because c1 is
more than 25 % cheaper even after paying the state transfer.

Negative example: after `observe("c1", False)` with R = 2, the next two selections never return c1 even though it
is the cheapest; the third may.

Margin example: two nodes, previous c1 with t = 1, state 0, c1 at 10 Mbps and c2 at 12 Mbps: keep c1 (ratio about
1.19). With c2 at 20 Mbps: choose c2.

## Experiments

- `experiments/grid.py`: same profiles; the policy axis is round_robin, lottery, hysteresis, adaptive. `--profile full` is the
  exam grid: 549 runs = 3 datasets x 4 alphas x 3 seeds x (3 methods x (CenFL + 4 policies)) + 9 traditional runs.
- `experiments/hr_sweep.py` replaces the old trade-off script: `python -m experiments.hr_sweep [--out results]
  [--seeds N]`, on the setting the old script used, sweeps `hr_margin` in {0, 0.25, 1} x `hr_max_turns` in {1, 3, 10}
  against round-robin and lottery, on tuning seeds that differ from 11, 22, 33. Writes `hr_sweep.csv` and
  `hr_sweep.png` (Jain index of the role on x, communication seconds on y; one line per margin).
- `experiments/faults.py`: `python -m experiments.faults [--out results] [--seeds 11,22,33]`. Fashion-MNIST,
  alpha 0.5, FedAvg and FedAdam, each of the three policies, 20 rounds: client c1 goes down at round 5 (phase
  `aggregate`) and comes back at round 9 (phase `start`). Writes `faults.csv` (one row per run with the runner's
  summary metrics plus handoffs and any recovery events it records) and `faults.md` (mean +- sd table per method and
  policy). Runs in the simulated runtime.
- `experiments/analyze.py`: every old-policy name becomes `hysteresis`, label "HR (histéresis)"; paired contrasts
  are `hysteresis-round_robin` and `hysteresis-lottery`.

## Panel

Everything the panel showed for the old policy now shows HR: the policy option and its name, the three HR
parameters in Configurar (numeric inputs with the ranges above), the score list in En vivo (estimated cost in
seconds, lower is better), legends and colours, Resultados filters. Remove the old parameters from the UI.

## Documents (Spanish, for the team)

`README.md` replaces `README_FINAL.md`. `docs/conceptos.md` teaches the concepts. `docs/demo.md` is the live demo
script. Written for classmates who will run and defend this: plain, direct, short sentences mixed with longer
ones; no hype, no filler, no mention of AI tools or of how the repository was produced. Team members appear only as
roles (Nodo 1..4, presentador), never by name.

## Limits

No new dependencies. Keep public names that other modules use unless this contract renames them. Tests that covered
the old policy are replaced by tests of HR covering the three examples above.
