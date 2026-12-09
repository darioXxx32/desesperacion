"""Round engine: drives nodes through rounds and emits the contract events (semifl and CenFL).

Per round: faults -> probe -> aggregator_selected -> handoff -> client_update... -> round_committed.
One Engine runs one session; create a new Engine for each run.
"""
from __future__ import annotations

import threading
import time
from dataclasses import asdict
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

from semifl.types import (
    SERVER_ID,
    Aggregator,
    Emit,
    GlobalState,
    NodeHandle,
    NodeUnavailable,
    Policy,
    RunConfig,
    RunStopped,
    SelectionContext,
    Timing,
    Weights,
    state_bytes,
    weights_bytes,
)


def jain_index(counts) -> float:
    """Jain fairness of commit counts: 1 = equal shares, 1/n = one client does everything. 0 if no commits."""
    xs = [float(x) for x in counts]
    sq = sum(x * x for x in xs)
    if not xs or sq == 0.0:
        return 0.0
    return sum(xs) ** 2 / (len(xs) * sq)


def _plain(d) -> dict:
    return {str(k): float(v) for k, v in dict(d).items()}


class Engine:
    """Runs one session. `init_weights` is a zero-argument callable returning the initial Weights."""

    def __init__(self, config: RunConfig, nodes: dict[str, NodeHandle], aggregator: Aggregator,
                 policy: Policy | None, timing: Timing | None, evaluate_val: Callable[[Weights], dict],
                 evaluate_test: Callable[[Weights], dict], init_weights: Callable[[], Weights],
                 emit: Emit, set_alive: Callable[[str, bool], None] | None = None,
                 clients_info: list[dict] | None = None):
        self.config = config
        self.nodes = dict(nodes)
        self.aggregator = aggregator
        self.cenfl = config.paradigm == "cenfl"
        if not self.cenfl and policy is None:
            raise ValueError("semifl needs a policy")
        self.policy = None if self.cenfl else policy  # CenFL calls no policy
        self.timing = timing
        self.evaluate_val = evaluate_val
        self.evaluate_test = evaluate_test
        self.init_weights = init_weights
        self._emit = emit
        self._set_alive_fn = set_alive
        self._clients_info = clients_info
        self.clients = sorted(c for c in self.nodes if c != SERVER_ID)
        if self.cenfl and SERVER_ID not in self.nodes:
            raise ValueError("cenfl needs the node 'server'")
        self._ids = ([SERVER_ID] if self.cenfl else []) + self.clients
        self.model_bytes = 0
        self.state_bytes = 0
        self._init: GlobalState | None = None
        self._seq = 0
        self._t0 = time.time()
        self._stop = threading.Event()
        self._req_lock = threading.Lock()
        self._requests: list[tuple[str, bool]] = []
        self._fired: set[int] = set()
        self._known: dict[str, bool] = {}
        self._counts = {c: 0 for c in self.clients}
        self._holder: str | None = None      # node holding the committed copy
        self._version: int | None = None     # committed version
        self._copies: set[str] = set()       # nodes given the committed state on this timeline; a version number alone
                                             # cannot tell a fork (an aggregator that returns after state_lost)
        self._phase: str | None = None
        self._lost_round: set[str] = set()
        self._rb: dict[str, int] = {}
        self._att: dict[str, int] = {}
        self._secs: dict = {}
        self._cum_b = {"down": 0, "up": 0, "state": 0, "wasted": 0}
        self._cum_seconds = 0.0
        self._cum_comm = 0.0
        self._rounds_committed = 0
        self._rounds_skipped = 0
        self._handoffs = 0
        self._failovers = 0
        self._updates_ok = 0
        self._val_best: float | None = None
        self._selection_resources: dict = {}

    # ----- public API -------------------------------------------------------------------------

    def run(self) -> dict:
        status = "completed"
        try:
            self._start()
            for r in range(1, self.config.rounds + 1):
                self._check_stop()
                self._apply_faults(r, "start", self._holder)
                self._apply_requests(r)
                alive = self._probe(r)
                self._run_round(r, alive)
                self._observe_round(alive)
        except RunStopped:
            status = "stopped"
        except Exception as exc:
            self._send("run_error", message=str(exc))
            raise
        summary = self._summary(status)
        self._send("run_finished", status=status, summary=summary)
        return summary

    def stop(self) -> None:
        self._stop.set()

    def request_alive(self, client_id: str, alive: bool) -> None:
        with self._req_lock:
            self._requests.append((client_id, bool(alive)))

    # ----- events and node control -------------------------------------------------------------

    def _send(self, kind: str, **fields) -> None:
        self._seq += 1
        self._emit({"type": kind, "seq": self._seq, "t": time.time(), **fields})

    def _check_stop(self) -> None:
        if self._stop.is_set():
            raise RunStopped("stopped by user")

    def _set_node_alive(self, cid: str, up: bool) -> None:
        if self._set_alive_fn is not None:
            self._set_alive_fn(cid, up)
        else:
            self.nodes[cid].set_alive(up)

    def _mark(self, r: int, cid: str, up: bool) -> None:
        if self._known.get(cid, True) != up:
            self._known[cid] = up
            self._send("client_up" if up else "client_down", round=r, client=cid)

    def _lost(self, r: int, cid: str) -> None:
        self._send("client_lost", round=r, client=cid)
        self._lost_round.add(cid)
        self._known[cid] = False

    def _apply_faults(self, r: int, phase: str, agg: str | None) -> None:
        for i, f in enumerate(self.config.faults):
            if i in self._fired or f.round != r or f.phase != phase:
                continue
            self._fired.add(i)
            target = agg if f.client == "aggregator" else f.client
            if target is None or target not in self.nodes:
                continue
            up = f.action == "up"
            self._set_node_alive(target, up)
            self._mark(r, target, up)

    def _apply_requests(self, r: int) -> None:
        with self._req_lock:
            pending, self._requests = self._requests, []
        for cid, up in pending:
            if cid in self.nodes:
                self._set_node_alive(cid, up)
                self._mark(r, cid, up)

    def _probe(self, r: int) -> dict[str, bool]:
        alive = {}
        for cid in self._ids:
            alive[cid] = bool(self.nodes[cid].ping())
            self._mark(r, cid, alive[cid])
        return alive

    def _observe_round(self, alive: dict[str, bool]) -> None:
        if self.policy is None:
            return
        for cid in self.clients:
            self.policy.observe_alive(cid, alive.get(cid, False) and cid not in self._lost_round)

    # ----- run setup and summary ---------------------------------------------------------------

    def _start(self) -> None:
        w0 = self.init_weights()
        self._init = self.aggregator.init_state(w0)
        self.model_bytes = weights_bytes(w0)
        self.state_bytes = state_bytes(self._init)
        clients = self._clients_info or [{"id": c} for c in self.clients]
        self._send("run_started", config=self.config.to_dict(), clients=clients,
                   model_bytes=self.model_bytes, state_bytes=self.state_bytes)

    def _newest_live(self):
        """(id, version, weights) of the newest model among live nodes, or None."""
        best = None
        for cid in self._ids:
            node = self.nodes[cid]
            if not node.ping():
                continue
            try:
                m = node.model()
            except NodeUnavailable:
                continue
            if m is not None and (best is None or m[0] > best[1]):
                best = (cid, m[0], m[1])
        return best

    def _summary(self, status: str) -> dict:
        final = self._newest_live()
        test = _plain(self.evaluate_test(final[2])) if final is not None else None
        total = sum(self._cum_b.values())
        n = self._rounds_committed
        counts = {c: self._counts[c] for c in self.clients}
        return {
            "status": status,
            "config": self.config.to_dict(),
            "test": test,
            "val_best_accuracy": self._val_best,
            "rounds_committed": n,
            "rounds_skipped": self._rounds_skipped,
            "total_bytes": total,
            "bytes": dict(self._cum_b),
            "bytes_per_round": total / n if n else 0.0,
            "seconds_total": self._cum_seconds,
            "seconds_comm": self._cum_comm,
            "handoffs": self._handoffs,
            "updates_ok": self._updates_ok,
            "updates_per_mib": self._updates_ok * 2**20 / total if total else None,
            "failovers": self._failovers,
            "counts": counts,
            "jain": None if self.cenfl else jain_index(counts.values()),
            "model_bytes": self.model_bytes,
            "state_bytes": self.state_bytes,
            "partition": None,
            "wall_seconds": time.time() - self._t0,
            "time_kind": "modelled" if self.timing is not None else "measured",
        }

    # ----- one round ---------------------------------------------------------------------------

    def _run_round(self, r: int, alive: dict[str, bool]) -> None:
        self._lost_round = set()
        self._rb = {"down": 0, "up": 0, "state": 0, "wasted": 0}
        self._begin_attempt()
        if self.cenfl:
            self._cenfl_round(r, alive)
        else:
            self._semifl_round(r, alive)

    def _begin_attempt(self) -> None:
        self._att = {"down": 0, "up": 0, "state": 0}
        self._secs = {"handoff": 0.0, "down": {}, "up": {}, "train": {}}

    def _wasted_attempt(self) -> None:
        for k in ("down", "up", "state"):
            self._rb["wasted"] += self._att[k]
            self._att[k] = 0

    def _end_round(self) -> None:
        for k in self._cum_b:
            self._cum_b[k] += self._rb[k]

    def _skip(self, r: int, reason: str) -> None:
        self._wasted_attempt()
        self._end_round()
        self._rounds_skipped += 1
        self._send("round_skipped", round=r, reason=reason)

    def _install_initial(self, r: int, targets: list[str]) -> list[str]:
        """Round 1 (or the first round with a live holder): version 0 on every target. Not counted as bytes."""
        done = []
        for cid in targets:
            try:
                self.nodes[cid].install(self._init)
            except NodeUnavailable:
                self._lost(r, cid)
                continue
            done.append(cid)
        if done:
            self._version = int(self._init.version)
            self._copies = set(done)
            self._holder = SERVER_ID if self.cenfl else None
        return done

    def _cenfl_round(self, r: int, alive: dict[str, bool]) -> None:
        if not alive[SERVER_ID]:
            return self._skip(r, "server_down")
        if self._version is None and not self._install_initial(r, [SERVER_ID]):
            return self._skip(r, "server_down")
        cands = [c for c in self.clients if alive[c] and c not in self._lost_round]
        if not cands:
            return self._skip(r, "no_nodes")
        try:  # a restarted server process comes back without state
            held = self.nodes[SERVER_ID].export_state()
            if (held is None or held.version != self._version) and self._state_lost(r, SERVER_ID) is None:
                return self._skip(r, "no_state")
        except NodeUnavailable:
            return self._skip(r, "server_down")
        self._send("aggregator_selected", round=r, attempt=1, aggregator=SERVER_ID, previous=SERVER_ID,
                   scores={}, reason="Servidor fijo (CenFL)", eligible=cands)
        try:
            participants = self._train(r, 1, SERVER_ID, cands)
            if not participants:
                return self._skip(r, "no_nodes")
            return self._commit(r, 1, SERVER_ID, participants)
        except NodeUnavailable as exc:
            if exc.client_id != SERVER_ID:
                raise
            return self._skip(r, "server_down")

    def _semifl_round(self, r: int, alive: dict[str, bool]) -> None:
        eligible = [c for c in self.clients if alive[c]]
        if self._version is None:
            eligible = self._install_initial(r, eligible)
        if not eligible:
            return self._skip(r, "no_nodes")
        tel = self._telemetry(eligible, r)
        attempt = 0
        while True:
            attempt += 1
            cands = [c for c in eligible if c not in self._lost_round]
            if not cands or attempt > len(self.nodes) + 2:
                return self._skip(r, "no_nodes")
            decision = self._select(r, cands, tel)
            agg = decision.aggregator
            self._begin_attempt()
            self._send("aggregator_selected", round=r, attempt=attempt, aggregator=agg, previous=self._holder,
                       scores=_plain(decision.scores), reason=decision.reason, eligible=list(cands),
                       resources=self._selection_resources,
                       terms={c: _plain(t) for c, t in decision.terms.items()}, higher_is_better=decision.higher_is_better)
            try:
                if not self._ensure_state(r, agg):
                    return self._skip(r, "no_state")
                participants = self._train(r, attempt, agg, cands)
                if not participants:
                    return self._skip(r, "no_nodes")
                return self._commit(r, attempt, agg, participants)
            except NodeUnavailable as exc:
                self._failover(r, attempt, exc.client_id, agg)

    def _telemetry(self, eligible: list[str], r: int) -> dict:
        out = {}
        for cid in eligible:
            if self.timing is not None:
                out[cid] = self.timing.telemetry(cid, r - 1)
                continue
            try:
                t = self.nodes[cid].telemetry()
            except NodeUnavailable:
                continue
            if t is not None:
                out[cid] = t
        return out

    def _resources(self, cands: list[str], r: int) -> dict:
        out = {}
        for cid in cands:
            if self.timing is not None:
                out[cid] = self.timing.resources(cid, r - 1)
                continue
            try:
                out[cid] = self.nodes[cid].resources()
            except (NodeUnavailable, AttributeError):
                continue
        return out

    def _select(self, r: int, cands: list[str], tel: dict):
        ctx = SelectionContext(
            round=r, eligible=list(cands), previous=self._holder, n_clients=len(self.clients),
            model_bytes=self.model_bytes, state_bytes=self.state_bytes,
            telemetry={c: tel[c] for c in cands if c in tel}, counts=dict(self._counts),
            resources=self._resources(cands, r) if self.policy.name == "adaptive" else {},
        )
        decision = self.policy.select(ctx)
        self._selection_resources = {cid: asdict(res) for cid, res in ctx.resources.items()}
        if decision.aggregator not in cands:
            raise RuntimeError(f"policy chose {decision.aggregator!r}, which is not eligible")
        return decision

    def _failover(self, r: int, attempt: int, failed: str, agg: str) -> None:
        self._send("failover", round=r, attempt=attempt, failed=failed, phase=self._phase)
        self._failovers += 1
        self._lost_round.add(failed)
        self._known[failed] = False
        if failed == agg and self.policy is not None:
            self.policy.observe(agg, False)
        self._wasted_attempt()

    def _find_source(self) -> str | None:
        """A live node whose committed copy has the committed version. The previous holder is preferred."""
        order = [self._holder] if self._holder is not None else []
        order += [c for c in self._ids if c != self._holder]
        for cid in (c for c in order if c in self._copies):
            node = self.nodes[cid]
            if not node.ping():
                continue
            try:
                st = node.export_state()
            except NodeUnavailable:
                continue
            if st is not None and st.version == self._version:
                return cid
        return None

    def _state_lost(self, r: int, target: str | None = None) -> str | None:
        """No holder is left: install the newest live model with fresh optimizer state (never silently).

        It goes to `target` (the CenFL server), or to the node that has it."""
        found = self._newest_live()
        if found is None:
            return None
        cid, version, weights = found
        cid = target or cid
        state = GlobalState(version=version, weights=weights,
                            opt_state=self.aggregator.init_state(weights).opt_state)
        self.nodes[cid].install(state)
        from_version = self._version
        self._version, self._holder, self._copies = version, cid, {cid}
        self._send("state_lost", round=r, from_version=from_version, to_version=version)
        return cid

    def _ensure_state(self, r: int, agg: str) -> bool:
        """Makes `agg` hold the committed version: handoff from a live source, or state_lost. False if none left."""
        self._phase = "handoff"
        agg_node = self.nodes[agg]
        held = agg_node.export_state()
        if agg in self._copies and held is not None and held.version == self._version:
            return True
        src = self._find_source()
        if src is None:
            src = self._state_lost(r)
            if src is None:
                return False
            if src == agg:
                return True
        nbytes, secs = self.nodes[src].handoff(agg_node)
        if self.timing is not None:
            secs = self.timing.transfer_seconds(src, agg, nbytes, r, 1, hub=agg)
        self._att["state"] += nbytes
        self._secs["handoff"] = float(secs)
        self._handoffs += 1
        self._copies.add(agg)
        self._send("handoff", round=r, source=src, target=agg, bytes=nbytes, seconds=float(secs))
        return True

    def _run_trainers(self, r: int, attempt: int, agg_node, cands: list[str]) -> dict:
        def job(cid: str):
            try:
                return "ok", self.nodes[cid].train(r, attempt, agg_node)
            except Exception as exc:  # re-raised in the main thread, in id order
                return "err", exc

        if self.timing is None and len(cands) > 1:
            with ThreadPoolExecutor(max_workers=len(cands)) as pool:
                futures = {c: pool.submit(job, c) for c in cands}
                return {c: futures[c].result() for c in cands}
        return {c: job(c) for c in cands}

    def _train(self, r: int, attempt: int, agg: str, cands: list[str]) -> list[str]:
        self._phase = "train"
        outcomes = self._run_trainers(r, attempt, self.nodes[agg], cands)
        participants, reports = [], {}
        for cid in cands:
            kind, val = outcomes[cid]
            if kind == "err":
                if isinstance(val, NodeUnavailable) and val.client_id != agg:
                    self._lost(r, cid)
                    continue
                raise val
            participants.append(cid)
            reports[cid] = val
            self._att["down"] += val.down_bytes
            self._att["up"] += val.up_bytes
            if self.timing is not None:
                train_s = self.timing.train_seconds(cid, val.n_samples, self.config.local_epochs, r)
            else:
                train_s = val.train_seconds
            self._secs["train"][cid] = float(train_s)
            self._send("client_update", round=r, attempt=attempt, client=cid, loss=float(val.loss),
                       n_samples=int(val.n_samples), down_bytes=int(val.down_bytes),
                       up_bytes=int(val.up_bytes), train_seconds=float(train_s))
        remote = [c for c in participants if c != agg]
        for cid in remote:
            rep = reports[cid]
            if self.timing is not None:
                self._secs["down"][cid] = self.timing.transfer_seconds(agg, cid, rep.down_bytes, r, len(remote), hub=agg)
                self._secs["up"][cid] = self.timing.transfer_seconds(cid, agg, rep.up_bytes, r, len(remote), hub=agg)
            else:
                self._secs["down"][cid] = float(rep.down_seconds)
                self._secs["up"][cid] = float(rep.up_seconds)
        return participants

    def _commit(self, r: int, attempt: int, agg: str, participants: list[str]) -> None:
        self._check_stop()
        self._apply_faults(r, "aggregate", agg)
        self._apply_requests(r)
        self._phase = "commit"
        agg_node = self.nodes[agg]
        rep = agg_node.commit(r, attempt, participants)
        self._version = int(rep.version)
        self._holder, self._copies = agg, {agg}
        if agg in self._counts:
            self._counts[agg] += 1
        _, weights = agg_node.model()
        val = _plain(self.evaluate_val(weights))
        for k in ("down", "up", "state"):
            self._rb[k] += self._att[k]
            self._att[k] = 0
        self._end_round()
        secs = self._secs
        handoff_s = secs["handoff"]
        down_s = max(secs["down"].values(), default=0.0)
        train_s = max(secs["train"].values(), default=0.0)
        up_s = max(secs["up"].values(), default=0.0)
        if self.timing is not None:
            agg_s = self.timing.agg_seconds(agg, self.model_bytes, len(participants), r)
        else:
            agg_s = float(rep.agg_seconds)
        total = handoff_s + down_s + train_s + up_s + agg_s
        comm = handoff_s + down_s + up_s
        self._cum_seconds += total
        self._cum_comm += comm
        self._rounds_committed += 1
        self._updates_ok += len(participants)
        if "accuracy" in val:
            self._val_best = val["accuracy"] if self._val_best is None else max(self._val_best, val["accuracy"])
        self._send("round_committed", round=r, version=self._version, aggregator=agg,
                   participants=list(participants), val=val, bytes=dict(self._rb),
                   seconds={"total": total, "comm": comm, "train": train_s, "agg": agg_s, "handoff": handoff_s},
                   cumulative={"bytes": sum(self._cum_b.values()), "seconds": self._cum_seconds})
        if self.policy is not None:
            self.policy.observe(agg, True)
