"""Engine, nodes and sim network: rules and negative cases, with tiny numpy fakes (no data files)."""
import unittest

import numpy as np

from semifl.engine import Engine, jain_index
from semifl.network import SimNetwork
from semifl.node import LocalNode, NodeCore
from semifl.types import SERVER_ID, Decision, Fault, GlobalState, NodeUnavailable, RunConfig, Update

IDS = ["c1", "c2", "c3"]
W0 = {"w": np.arange(4, dtype=np.float32)}
B = 16  # bytes of W0


class FakeAgg:
    """Adds the weighted mean delta; n_opt extra zero tensors make the state S = B * (1 + n_opt)."""

    def __init__(self, n_opt=0):
        self.name = f"fake{n_opt}"
        self.n_opt = n_opt

    def init_state(self, weights):
        opt = {f"o{i}": {k: np.zeros_like(v) for k, v in weights.items()} for i in range(self.n_opt)}
        return GlobalState(0, {k: np.array(v, copy=True) for k, v in weights.items()}, opt)

    def step(self, state, updates):
        ups = sorted(updates, key=lambda u: u.client_id)
        n = sum(u.n_samples for u in ups)
        w = {k: (state.weights[k] + sum((u.n_samples / n) * u.delta[k] for u in ups)).astype(np.float32)
             for k in state.weights}
        return GlobalState(state.version + 1, w, state.opt_state)


def make_train(i, boom=None):
    def train(weights, round):
        if boom is not None and i == 1 and round == boom:
            raise RuntimeError("boom")
        delta = {k: (0.01 * (i + 1) * np.ones_like(v) - 0.001 * round * v).astype(np.float32)
                 for k, v in weights.items()}
        return delta, float(i + round)
    return train


class RoundRobin:
    name = "round_robin"

    def __init__(self, order):
        self.order, self.last = list(order), None
        self.calls, self.tel_keys = [], []

    def select(self, ctx):
        self.tel_keys.append(sorted(ctx.telemetry))
        start = (self.order.index(self.last) + 1) if self.last in self.order else 0
        for k in range(len(self.order)):
            cid = self.order[(start + k) % len(self.order)]
            if cid in ctx.eligible:
                self.last = cid
                return Decision(aggregator=cid, scores={cid: 0.0}, reason="rr")
        raise ValueError("no eligible node")

    def observe(self, agg, ok):
        self.calls.append(("observe", agg, ok))

    def observe_alive(self, cid, alive):
        self.calls.append(("alive", cid, alive))


class Last:
    name = "last"

    def select(self, ctx):
        return Decision(aggregator=max(ctx.eligible), reason="last")

    def observe(self, agg, ok):
        pass

    def observe_alive(self, cid, alive):
        pass


class Bad(Last):
    def select(self, ctx):
        return Decision(aggregator="c9", reason="bad")


class FlakyInstall(LocalNode):
    """Fails its `fail_on`-th install call (round 1 is call 1)."""

    def __init__(self, core, fail_on):
        super().__init__(core)
        self.calls, self.fail_on = 0, fail_on

    def install(self, state):
        self.calls += 1
        if self.calls == self.fail_on:
            raise NodeUnavailable(self.client_id, "flaky")
        super().install(state)


class FlakyTrain(LocalNode):
    """Fails when it is asked to train in round 2, attempt 1."""

    def train(self, round, attempt, source):
        if round == 2 and attempt == 1:
            raise NodeUnavailable(self.client_id, "flaky")
        return super().train(round, attempt, source)


def build(paradigm="semifl", rounds=3, policy=None, faults=(), timing=False, n_opt=0, boom=None,
          sa_calls=None, factory=None, stop_after_first=False):
    agg = FakeAgg(n_opt)
    factory = factory or {}
    nodes = {}
    for i, cid in enumerate(IDS):
        core = NodeCore(cid, 10 + 5 * i, make_train(i, boom), agg)
        nodes[cid] = factory[cid](core) if cid in factory else LocalNode(core)
    if paradigm == "cenfl":
        nodes[SERVER_ID] = LocalNode(NodeCore(SERVER_ID, 0, None, agg))
    if sa_calls is not None:
        def set_alive(cid, up):
            sa_calls.append((cid, up))
            nodes[cid].set_alive(up)
    else:
        set_alive = None
    cfg = RunConfig(paradigm=paradigm, clients=len(IDS), rounds=rounds, faults=list(faults))
    pol = policy if policy is not None else RoundRobin(IDS)
    box, final, events, calls = {}, {}, [], [0]

    def ev_val(w):
        calls[0] += 1
        if stop_after_first and calls[0] == 1:
            box["e"].stop()
        return {"loss": float(w["w"].sum()), "accuracy": 0.5, "macro_f1": 0.25}

    def ev_test(w):
        final["w"] = {k: np.array(v, copy=True) for k, v in w.items()}
        return {"loss": 0.0, "accuracy": 0.5, "macro_f1": 0.25}

    timing_obj = SimNetwork(IDS, seed=7) if timing else None
    e = Engine(cfg, nodes, agg, pol, timing_obj, ev_val, ev_test,
               lambda: {k: np.array(v, copy=True) for k, v in W0.items()}, events.append, set_alive=set_alive)
    box["e"] = e
    return e, events, final, pol, nodes


def of_type(events, kind):
    return [ev for ev in events if ev["type"] == kind]


class EngineTests(unittest.TestCase):

    def test_bitwise_equal_across_policies_timing_and_cenfl(self):
        runs = [
            build(policy=RoundRobin(IDS), timing=True),
            build(policy=Last(), timing=True),
            build(policy=RoundRobin(IDS), timing=False),
            build(paradigm="cenfl", timing=True),
            build(paradigm="cenfl", timing=False),
        ]
        weights = []
        for e, _events, final, _pol, _nodes in runs:
            self.assertEqual(e.run()["status"], "completed")
            weights.append(final["w"]["w"].tobytes())
        self.assertTrue(all(w == weights[0] for w in weights))

    def test_byte_formulas_for_each_state_size(self):
        for n_opt in (0, 1, 2):
            S = B * (1 + n_opt)
            with self.subTest(n_opt=n_opt):
                e, _events, _final, _pol, _nodes = build(rounds=4, n_opt=n_opt)
                s = e.run()
                self.assertEqual(s["state_bytes"], S)
                self.assertEqual(s["handoffs"], 3)
                self.assertEqual(s["bytes"]["state"], 3 * S)
                self.assertEqual(s["bytes"]["down"] + s["bytes"]["up"], 2 * (len(IDS) - 1) * 4 * B)
                self.assertEqual(s["bytes"]["wasted"], 0)
                self.assertEqual(s["total_bytes"], 2 * (len(IDS) - 1) * 4 * B + 3 * S)
                self.assertAlmostEqual(s["jain"], jain_index([2, 1, 1]))  # round robin over 4 rounds
        e, _events, _final, _pol, _nodes = build(paradigm="cenfl", rounds=4)
        s = e.run()
        self.assertEqual(s["total_bytes"], 2 * len(IDS) * 4 * B)
        self.assertEqual(s["bytes"]["state"], 0)
        self.assertIsNone(s["jain"])

    def test_failover_in_aggregate_phase_keeps_versions_consecutive(self):
        faults = [Fault(round=2, client="aggregator", action="down", phase="aggregate")]
        e, events, _final, pol, _nodes = build(faults=faults)
        s = e.run()
        fo = of_type(events, "failover")
        self.assertEqual([(f["round"], f["failed"], f["phase"], f["attempt"]) for f in fo], [(2, "c2", "commit", 1)])
        committed = of_type(events, "round_committed")
        self.assertEqual([ev["version"] for ev in committed], [1, 2, 3])
        self.assertEqual(committed[1]["aggregator"], "c3")
        self.assertEqual(committed[1]["participants"], ["c1", "c3"])
        self.assertIn(("observe", "c2", False), pol.calls)
        self.assertEqual(s["failovers"], 1)
        self.assertGreater(s["bytes"]["wasted"], 0)

    def test_failover_in_handoff_phase(self):
        factory = {"c2": lambda core: FlakyInstall(core, fail_on=2)}
        e, events, _final, _pol, _nodes = build(factory=factory)
        e.run()
        fo = of_type(events, "failover")
        self.assertEqual([(f["round"], f["failed"], f["phase"]) for f in fo], [(2, "c2", "handoff")])
        committed = of_type(events, "round_committed")
        self.assertEqual([ev["version"] for ev in committed], [1, 2, 3])
        self.assertEqual(committed[1]["aggregator"], "c3")

    def test_failover_in_train_phase_takes_state_from_previous_holder(self):
        factory = {"c2": lambda core: FlakyTrain(core)}
        e, events, _final, _pol, _nodes = build(factory=factory)
        e.run()
        fo = of_type(events, "failover")
        self.assertEqual([(f["round"], f["failed"], f["phase"]) for f in fo], [(2, "c2", "train")])
        committed = of_type(events, "round_committed")
        self.assertEqual([ev["version"] for ev in committed], [1, 2, 3])
        # c2 held version 1 after the first handoff, but the previous holder c1 keeps its copy and is preferred
        sources = [h["source"] for h in of_type(events, "handoff") if h["round"] == 2]
        self.assertEqual(sources, ["c1", "c1"])

    def test_state_lost_when_only_holder_dies(self):
        faults = [Fault(round=2, client="c1", action="down", phase="start")]
        e, events, _final, _pol, _nodes = build(rounds=2, faults=faults)
        e.run()
        lost = of_type(events, "state_lost")
        self.assertEqual([(ev["from_version"], ev["to_version"]) for ev in lost], [(1, 0)])
        self.assertEqual([ev["version"] for ev in of_type(events, "round_committed")], [1, 1])
        self.assertEqual([h for h in of_type(events, "handoff") if h["round"] == 2], [])

    def test_cenfl_server_down_skips_and_resumes(self):
        faults = [Fault(round=2, client=SERVER_ID, action="down", phase="start"),
                  Fault(round=3, client=SERVER_ID, action="up", phase="start")]
        e, events, _final, _pol, _nodes = build(paradigm="cenfl", rounds=3, faults=faults)
        e.run()
        self.assertEqual([(ev["round"], ev["reason"]) for ev in of_type(events, "round_skipped")],
                         [(2, "server_down")])
        self.assertEqual([ev["version"] for ev in of_type(events, "round_committed")], [1, 2])

    def test_client_out_and_back(self):
        faults = [Fault(round=2, client="c2", action="down", phase="start"),
                  Fault(round=3, client="c2", action="up", phase="start")]
        calls = []
        e, events, _final, pol, _nodes = build(faults=faults, timing=True, sa_calls=calls)
        e.run()
        self.assertEqual(calls, [("c2", False), ("c2", True)])
        self.assertEqual([(ev["type"], ev["round"], ev["client"]) for ev in events
                          if ev["type"] in ("client_down", "client_up")],
                         [("client_down", 2, "c2"), ("client_up", 3, "c2")])
        committed = {ev["round"]: ev["participants"] for ev in of_type(events, "round_committed")}
        self.assertEqual(committed[2], ["c1", "c3"])
        self.assertEqual(committed[3], ["c1", "c2", "c3"])
        self.assertEqual(pol.tel_keys, [["c1", "c2", "c3"], ["c1", "c3"], ["c1", "c2", "c3"]])
        self.assertIn(("alive", "c2", False), pol.calls)
        self.assertIn(("alive", "c2", True), pol.calls)

    def test_request_alive_applies_at_next_round(self):
        e, events, _final, _pol, _nodes = build(rounds=2)
        e.request_alive("c3", False)
        e.run()
        self.assertEqual([(ev["round"], ev["client"]) for ev in of_type(events, "client_down")], [(1, "c3")])
        self.assertEqual([ev["participants"] for ev in of_type(events, "round_committed")],
                         [["c1", "c2"], ["c1", "c2"]])

    def test_event_order_within_a_round(self):
        e, events, _final, _pol, _nodes = build(rounds=2)
        e.run()
        self.assertEqual([ev["seq"] for ev in events], list(range(1, len(events) + 1)))
        self.assertEqual([ev["type"] for ev in events if ev.get("round") == 2],
                         ["aggregator_selected", "handoff", "client_update", "client_update",
                          "client_update", "round_committed"])
        self.assertEqual(events[-1]["type"], "run_finished")

    def test_train_error_emits_run_error_and_propagates(self):
        e, events, _final, _pol, _nodes = build(boom=2)
        with self.assertRaises(RuntimeError):
            e.run()
        self.assertEqual(events[-1]["type"], "run_error")

    def test_stop_before_run_and_during_run(self):
        e, events, _final, _pol, _nodes = build()
        e.stop()
        s = e.run()
        self.assertEqual((s["status"], s["rounds_committed"]), ("stopped", 0))
        self.assertEqual(events[-1]["type"], "run_finished")
        e, _events, _final, _pol, _nodes = build(rounds=3, stop_after_first=True)
        s = e.run()
        self.assertEqual((s["status"], s["rounds_committed"]), ("stopped", 1))

    def test_policy_must_pick_an_eligible_node(self):
        e, events, _final, _pol, _nodes = build(policy=Bad())
        with self.assertRaises(RuntimeError):
            e.run()
        self.assertEqual(events[-1]["type"], "run_error")

    def test_cenfl_calls_no_policy(self):
        pol = RoundRobin(IDS)
        e, _events, _final, _pol, _nodes = build(paradigm="cenfl", policy=pol)
        e.run()
        self.assertEqual(pol.calls, [])
        self.assertEqual(pol.tel_keys, [])


class NodeTests(unittest.TestCase):

    def test_duplicate_and_stale_updates_are_ignored(self):
        node = LocalNode(NodeCore("c1", 5, make_train(0), FakeAgg()))
        node.install(GlobalState(0, {k: v.copy() for k, v in W0.items()}, {}))
        node.get_model_for(1, 1)
        first = Update("c2", 5, {"w": np.ones(4, np.float32)})
        self.assertTrue(node.receive_update(1, 1, first))
        self.assertFalse(node.receive_update(1, 1, Update("c2", 5, {"w": 5 * np.ones(4, np.float32)})))
        self.assertFalse(node.receive_update(1, 2, first))
        self.assertFalse(node.receive_update(0, 1, first))
        rep = node.commit(1, 1, ["c2"])
        self.assertEqual(rep.version, 1)
        np.testing.assert_array_equal(node.export_state().weights["w"], W0["w"] + 1.0)
        self.assertFalse(node.receive_update(1, 1, Update("c3", 5, {"w": np.ones(4, np.float32)})))

    def test_commit_fails_when_a_participant_is_missing(self):
        node = LocalNode(NodeCore("c1", 5, make_train(0), FakeAgg()))
        node.install(GlobalState(0, {k: v.copy() for k, v in W0.items()}, {}))
        node.get_model_for(2, 1)
        with self.assertRaises(ValueError):
            node.commit(2, 1, ["c2"])

    def test_trainer_keeps_newest_model_never_a_state(self):
        node = LocalNode(NodeCore("c2", 5, make_train(1), FakeAgg()))
        node.local_update(1, 1, 3, W0)
        self.assertIsNone(node.export_state())
        version, _weights = node.model()
        self.assertEqual(version, 3)

    def test_down_node_refuses_calls_but_keeps_state(self):
        node = LocalNode(NodeCore("c1", 5, make_train(0), FakeAgg()))
        node.install(GlobalState(0, {k: v.copy() for k, v in W0.items()}, {}))
        node.set_alive(False)
        self.assertFalse(node.ping())
        for call in (node.export_state, node.model, lambda: node.get_model_for(1, 1),
                     lambda: node.commit(1, 1, ["c1"])):
            with self.assertRaises(NodeUnavailable):
                call()
        node.set_alive(True)
        self.assertEqual(node.export_state().version, 0)


class NetworkTests(unittest.TestCase):

    def test_network_is_deterministic_and_call_order_independent(self):
        a = SimNetwork(IDS, seed=9)
        b = SimNetwork(IDS, seed=9)
        queries = [(c, r) for c in IDS for r in (1, 2, 3, 4)]
        fwd = {q: (a.bandwidth_mbps(*q), a.telemetry(*q).bandwidth_mbps) for q in queries}
        rev = {q: (b.bandwidth_mbps(*q), b.telemetry(*q).bandwidth_mbps) for q in reversed(queries)}
        self.assertEqual(fwd, rev)
        self.assertNotEqual(SimNetwork(IDS, seed=10).bandwidth_mbps("c1", 2), a.bandwidth_mbps("c1", 2))

    def test_transfer_uses_the_hub_and_fanout(self):
        net = SimNetwork(IDS, seed=9)
        bw = net.bandwidth_mbps("c1", 2)
        expected = 1000 * 8 / (min(bw / 3, 100.0) * 1e6) + 0.02
        self.assertAlmostEqual(net.transfer_seconds("c1", SERVER_ID, 1000, 2, 3, hub="c1"), expected)

    def test_jain_index(self):
        self.assertAlmostEqual(jain_index([1, 1, 1, 1]), 1.0)
        self.assertAlmostEqual(jain_index([4, 0, 0, 0]), 0.25)
        self.assertEqual(jain_index([0, 0]), 0.0)
        self.assertEqual(jain_index([]), 0.0)


if __name__ == "__main__":
    unittest.main()
