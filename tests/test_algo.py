"""Tests for the algorithms track: aggregators and selection policies. Synthetic data only, no network.

Expected values are hand-computed from the formulas in contracts/semifl.md and contracts/didactic.md.
"""
import unittest
from collections import Counter

import numpy as np

from semifl.aggregators import make_aggregator
from semifl.policies import make_policy
from semifl.types import POLICIES, RunConfig, SelectionContext, Telemetry, Update, state_bytes, weights_bytes


def ctx(eligible, *, previous=None, telemetry=None, n=3, state=0, model=1_000_000):
    return SelectionContext(round=1, eligible=list(eligible), previous=previous, n_clients=n,
                            model_bytes=model, state_bytes=state, telemetry=dict(telemetry or {}), counts={})


def hr(margin=0.25, max_turns=3, cooldown=2):
    return make_policy(RunConfig(policy="hysteresis", hr_margin=margin,
                                 hr_max_turns=max_turns, hr_cooldown=cooldown))


def upd(cid, n, *vals):
    return Update(cid, n, {"p": np.array(vals, dtype=np.float32)})


class AggregatorTests(unittest.TestCase):
    def setUp(self):
        self.w = {"p": np.array([1.0, 2.0], dtype=np.float32)}
        # d = 3/4 * [0, 4] + 1/4 * [2, 0] = [0.5, 3.0]
        self.updates = [upd("c2", 1, 2.0, 0.0), upd("c1", 3, 0.0, 4.0)]

    def test_fedavg_hand_values(self):
        a = make_aggregator(RunConfig(method="fedavg"))
        s0 = a.init_state(self.w)
        self.assertEqual((s0.version, s0.opt_state), (0, {}))
        s1 = a.step(s0, self.updates)
        self.assertEqual(s1.version, 1)
        self.assertEqual(s1.weights["p"].dtype, np.float32)
        np.testing.assert_allclose(s1.weights["p"], [1.5, 5.0], rtol=1e-6)
        self.assertEqual(s1.opt_state, {})

    def test_fedavgm_hand_values(self):
        # server_lr 0.5, beta 0.9. Step 1: m = d = [0.5, 3]. Step 2: m = 0.9*[0.5, 3] + [0.5, 3] = [0.95, 5.7]
        a = make_aggregator(RunConfig(method="fedavgm", server_lr=0.5, server_momentum=0.9))
        s1 = a.step(a.init_state(self.w), self.updates)
        np.testing.assert_allclose(s1.opt_state["m"]["p"], [0.5, 3.0], rtol=1e-6)
        np.testing.assert_allclose(s1.weights["p"], [1.25, 3.5], rtol=1e-6)
        s2 = a.step(s1, self.updates)
        self.assertEqual(s2.version, 2)
        np.testing.assert_allclose(s2.opt_state["m"]["p"], [0.95, 5.7], rtol=1e-6)
        np.testing.assert_allclose(s2.weights["p"], [1.725, 6.35], rtol=1e-6)

    def test_fedadam_hand_values(self):
        # adam_lr 0.1, tau 0.5, d = 0.5. v0 = 0.25. Step 1: m = 0.05, v = 0.25, w += 0.1*0.05/(0.5+0.5)
        # Step 2: m = 0.095, v = 0.25, w += 0.1*0.095/1
        a = make_aggregator(RunConfig(method="fedadam", adam_lr=0.1, adam_tau=0.5))
        s0 = a.init_state({"p": np.array([1.0])})
        np.testing.assert_allclose(s0.opt_state["m"]["p"], [0.0])
        np.testing.assert_allclose(s0.opt_state["v"]["p"], [0.25])
        one = [Update("c1", 5, {"p": np.array([0.5])})]
        s1 = a.step(s0, one)
        np.testing.assert_allclose(s1.weights["p"], [1.005], rtol=1e-6)
        np.testing.assert_allclose(s1.opt_state["m"]["p"], [0.05], rtol=1e-6)
        np.testing.assert_allclose(s1.opt_state["v"]["p"], [0.25], rtol=1e-6)
        s2 = a.step(s1, one)
        np.testing.assert_allclose(s2.weights["p"], [1.0145], rtol=1e-6)
        np.testing.assert_allclose(s2.opt_state["m"]["p"], [0.095], rtol=1e-6)

    def test_state_sizes_are_B_2B_3B(self):
        b = weights_bytes(self.w)
        self.assertEqual(state_bytes(make_aggregator(RunConfig(method="fedavg")).init_state(self.w)), b)
        self.assertEqual(state_bytes(make_aggregator(RunConfig(method="fedavgm")).init_state(self.w)), 2 * b)
        self.assertEqual(state_bytes(make_aggregator(RunConfig(method="fedadam")).init_state(self.w)), 3 * b)

    def test_order_independent_bitwise(self):
        ups = [upd("c1", 2, 1.0, -1.0), upd("c3", 5, 0.3, 0.7), upd("c2", 1, 2.0, 0.0)]
        for method in ("fedavg", "fedavgm", "fedadam"):
            with self.subTest(method):
                a = make_aggregator(RunConfig(method=method))
                s = a.init_state(self.w)
                r1 = a.step(s, ups)
                for order in (list(reversed(ups)), [ups[1], ups[2], ups[0]]):
                    r = a.step(s, order)
                    np.testing.assert_array_equal(r.weights["p"], r1.weights["p"])
                    for name in r1.opt_state:
                        np.testing.assert_array_equal(r.opt_state[name]["p"], r1.opt_state[name]["p"])

    def test_pure_inputs_are_not_mutated(self):
        a = make_aggregator(RunConfig(method="fedadam", adam_lr=0.1, adam_tau=0.5))
        s = a.init_state(self.w)
        before_w = self.w["p"].copy()
        before_d = self.updates[0].delta["p"].copy()
        before_m = s.opt_state["m"]["p"].copy()
        out1 = a.step(s, self.updates)
        out2 = a.step(s, self.updates)
        np.testing.assert_array_equal(self.w["p"], before_w)
        np.testing.assert_array_equal(self.updates[0].delta["p"], before_d)
        np.testing.assert_array_equal(s.opt_state["m"]["p"], before_m)
        self.assertEqual(s.version, 0)
        np.testing.assert_array_equal(out1.weights["p"], out2.weights["p"])

    def test_bad_updates_raise_value_error(self):
        a = make_aggregator(RunConfig(method="fedavg"))
        s = a.init_state(self.w)
        bad = {
            "empty": [],
            "duplicate client": [upd("c1", 1, 1.0, 1.0), upd("c1", 2, 1.0, 1.0)],
            "other parameter names": [Update("c1", 1, {"q": np.array([1.0, 1.0], dtype=np.float32)})],
            "shape": [Update("c1", 1, {"p": np.array([1.0], dtype=np.float32)})],
            "zero samples": [upd("c1", 0, 1.0, 1.0)],
        }
        for name, updates in bad.items():
            with self.subTest(name), self.assertRaises(ValueError):
                a.step(s, updates)

    def test_state_must_match_the_method(self):
        # A silent optimizer reset is a failure: the wrong state is refused.
        fedavg_state = make_aggregator(RunConfig(method="fedavg")).init_state(self.w)
        with self.assertRaises(ValueError):
            make_aggregator(RunConfig(method="fedavgm")).step(fedavg_state, self.updates)
        fedavgm_state = make_aggregator(RunConfig(method="fedavgm")).init_state(self.w)
        with self.assertRaises(ValueError):
            make_aggregator(RunConfig(method="fedadam")).step(fedavgm_state, self.updates)

    def test_unknown_method_raises(self):
        with self.assertRaises(ValueError):
            make_aggregator(RunConfig(method="sgd"))


class RoundRobinTests(unittest.TestCase):
    def test_cycles_and_skips_ineligible(self):
        pol = make_policy(RunConfig(policy="round_robin"))
        picks = [
            pol.select(ctx(["c1", "c2", "c3"], n=3)).aggregator,
            pol.select(ctx(["c1", "c3"], n=3)).aggregator,  # c2 is down: next eligible is c3
            pol.select(ctx(["c1", "c2", "c3"], n=3)).aggregator,  # wraps to c1
            pol.select(ctx(["c1", "c2", "c3"], n=3)).aggregator,
        ]
        self.assertEqual(picks, ["c1", "c3", "c1", "c2"])

    def test_first_choice_is_c1_when_eligible(self):
        pol = make_policy(RunConfig(policy="round_robin"))
        self.assertEqual(pol.select(ctx(["c1", "c2"], n=3)).aggregator, "c1")
        self.assertEqual(make_policy(RunConfig(policy="round_robin")).select(ctx(["c2", "c3"], n=3)).aggregator, "c2")


class LotteryTests(unittest.TestCase):
    EL = ["c1", "c2", "c3", "c4"]

    def picks(self, seed, eligible, n=40):
        pol = make_policy(RunConfig(policy="lottery", seed=seed))
        return [pol.select(ctx(eligible, n=4)).aggregator for _ in range(n)]

    def test_same_seed_same_sequence(self):
        self.assertEqual(self.picks(11, self.EL), self.picks(11, self.EL))
        self.assertNotEqual(self.picks(11, self.EL), self.picks(12, self.EL))

    def test_only_eligible_and_order_independent(self):
        picks = self.picks(5, ["c4", "c2"], n=200)
        self.assertTrue(set(picks) <= {"c2", "c4"})
        self.assertEqual(picks, self.picks(5, ["c2", "c4"], n=200))

    def test_long_run_is_uniform(self):
        pol = make_policy(RunConfig(policy="lottery", seed=3))
        counts = Counter(pol.select(ctx(self.EL, n=4)).aggregator for _ in range(4000))
        for cid in self.EL:
            self.assertAlmostEqual(counts[cid] / 4000, 0.25, delta=0.04)


class HysteresisTests(unittest.TestCase):
    TEL3 = {"c1": Telemetry(100.0, 0.05), "c2": Telemetry(10.0, 0.05), "c3": Telemetry(10.0, 0.05)}

    def test_acceptance_example_keeps_relays_and_returns(self):
        # B = 1e6, S = 2e6, K_e = 3. Costs without state: 48/b + 0.05.
        pol = hr()
        first = pol.select(ctx(["c1", "c2", "c3"], telemetry=self.TEL3, state=2_000_000))
        self.assertEqual(first.aggregator, "c1")
        self.assertEqual(set(first.scores), {"c1", "c2", "c3"})
        self.assertAlmostEqual(first.scores["c1"], 0.53, places=9)
        self.assertAlmostEqual(first.scores["c2"], 4.85, places=9)
        pol.observe("c1", True)

        second = pol.select(ctx(["c1", "c2", "c3"], previous="c1", telemetry=self.TEL3, state=2_000_000))
        self.assertEqual(second.aggregator, "c1")
        self.assertIn("al mejor", second.reason)
        self.assertIn("turno 2 de 3", second.reason)
        pol.observe("c1", True)

        third = pol.select(ctx(["c1", "c2", "c3"], previous="c1", telemetry=self.TEL3, state=2_000_000))
        self.assertEqual(third.aggregator, "c1")
        self.assertIn("turno 3 de 3", third.reason)
        pol.observe("c1", True)

        fourth = pol.select(ctx(["c1", "c2", "c3"], previous="c1", telemetry=self.TEL3, state=2_000_000))
        self.assertEqual(fourth.aggregator, "c2")  # c2 and c3 tie, id decides
        self.assertIn("relevo", fourth.reason.lower())
        self.assertAlmostEqual(fourth.scores["c1"], 0.37, places=9)
        pol.observe("c2", True)

        fifth = pol.select(ctx(["c1", "c2", "c3"], previous="c2", telemetry=self.TEL3, state=2_000_000))
        self.assertEqual(fifth.aggregator, "c1")

    def test_negative_example_cooldown_blocks_two_selections(self):
        pol = hr(cooldown=2)
        pol.observe("c1", False)
        first = pol.select(ctx(["c1", "c2", "c3"], previous="c1", telemetry=self.TEL3, n=3, state=0))
        second = pol.select(ctx(["c1", "c2", "c3"], previous="c1", telemetry=self.TEL3, n=3, state=0))
        self.assertEqual((first.aggregator, second.aggregator), ("c2", "c2"))
        self.assertEqual(set(first.scores), {"c2", "c3"})
        self.assertIn("enfriamiento", first.reason.lower())
        third = pol.select(ctx(["c1", "c2", "c3"], previous="c1", telemetry=self.TEL3, n=3, state=0))
        self.assertEqual(third.aggregator, "c1")  # the third may return

    def test_margin_example_keeps_then_switches(self):
        pol = hr()
        pol.observe("c1", True)
        keep = pol.select(ctx(["c1", "c2"], previous="c1", n=2, state=0,
                              telemetry={"c1": Telemetry(10.0, 0.05), "c2": Telemetry(12.0, 0.05)}))
        self.assertEqual(keep.aggregator, "c1")  # ratio about 1.19, below 1.25
        self.assertIn("al mejor", keep.reason)

        pol = hr()
        pol.observe("c1", True)
        switch = pol.select(ctx(["c1", "c2"], previous="c1", n=2, state=0,
                                telemetry={"c1": Telemetry(10.0, 0.05), "c2": Telemetry(20.0, 0.05)}))
        self.assertEqual(switch.aggregator, "c2")
        self.assertIn("costo", switch.reason)

    def test_observe_alive_only_cools_the_counted_holder(self):
        tel = {"c1": Telemetry(10.0, 0.05), "c2": Telemetry(10.0, 0.05)}
        pol = hr(cooldown=2)
        pol.observe("c1", True)
        pol.observe_alive("c2", False)  # c2 is not the counted holder: no effect
        pol.observe("c2", True)
        kept = pol.select(ctx(["c1", "c2"], previous="c2", telemetry=tel, n=2, state=0))
        self.assertEqual(kept.aggregator, "c2")

        pol.observe_alive("c2", False)  # the counted holder goes down
        first = pol.select(ctx(["c1", "c2"], previous="c2", telemetry=tel, n=2, state=0))
        second = pol.select(ctx(["c1", "c2"], previous="c2", telemetry=tel, n=2, state=0))
        self.assertNotEqual(first.aggregator, "c2")
        self.assertNotEqual(second.aggregator, "c2")
        third = pol.select(ctx(["c1", "c2"], previous="c2", telemetry=tel, n=2, state=0))
        self.assertEqual(third.aggregator, "c2")

    def test_single_candidate(self):
        d = hr().select(ctx(["c3"]))
        self.assertEqual(d.aggregator, "c3")
        self.assertEqual(set(d.scores), {"c3"})
        self.assertIn("c3", d.reason)

    def test_all_in_cooldown_falls_back_to_all_eligible(self):
        tel = {"c1": Telemetry(100.0, 0.05), "c2": Telemetry(10.0, 0.05)}
        pol = hr(cooldown=2)
        pol.observe("c1", False)
        pol.observe("c2", False)
        first = pol.select(ctx(["c1", "c2"], telemetry=tel, n=2, state=0))
        self.assertEqual(first.aggregator, "c1")
        self.assertEqual(set(first.scores), {"c1", "c2"})
        self.assertIn("enfriamiento", first.reason.lower())
        for _ in range(2):
            d = pol.select(ctx(["c1", "c2"], telemetry=tel, n=2, state=0))
            self.assertEqual(d.aggregator, "c1")
            self.assertEqual(set(d.scores), {"c1", "c2"})

    def test_empty_eligible_raises(self):
        with self.assertRaises(ValueError):
            hr().select(ctx([]))

    def test_scores_use_the_cost_formula(self):
        pol = hr()
        pol.observe("c1", True)
        d = pol.select(ctx(["c1", "c2"], previous="c1", n=2, state=2_000_000,
                           telemetry={"c1": Telemetry(10.0, 0.05), "c2": Telemetry(20.0, 0.1)}))
        # c1 does not receive the state; c2 does: 2e6*8/10e6 + 0.05 and 4e6*8/20e6 + 0.1.
        self.assertAlmostEqual(d.scores["c1"], 1.65, places=9)
        self.assertAlmostEqual(d.scores["c2"], 1.7, places=9)
        self.assertEqual(d.aggregator, "c1")

    def test_ewma_of_telemetry_puts_half_weight_on_the_newest(self):
        pol = hr()
        pol.select(ctx(["c1", "c2"], telemetry={"c1": Telemetry(8.0, 0.1), "c2": Telemetry(8.0, 0.1)}))
        d = pol.select(ctx(["c1", "c2"], telemetry={"c1": Telemetry(4.0, 0.1)}))
        # bandwidth of c1 = 0.5*4 + 0.5*8 = 6: cost1 = 2e6*8/6e6 + 0.1, cost2 = 2e6*8/8e6 + 0.1
        self.assertEqual(d.aggregator, "c2")
        self.assertAlmostEqual(d.scores["c1"], 2.7666666666666666, places=9)
        self.assertAlmostEqual(d.scores["c2"], 2.1, places=9)

    def test_missing_telemetry_uses_median_of_known_values(self):
        d = hr().select(ctx(["c1", "c2"], telemetry={"c1": Telemetry(8.0, 0.1)}))
        self.assertAlmostEqual(d.scores["c1"], 2.1, places=9)
        self.assertAlmostEqual(d.scores["c2"], 2.1, places=9)

    def test_no_telemetry_defaults_to_10_mbps_and_50_ms(self):
        d = hr().select(ctx(["c1", "c2"], previous="c1", state=1_000_000))
        self.assertEqual(d.aggregator, "c1")
        self.assertAlmostEqual(d.scores["c1"], 1.65, places=9)
        self.assertAlmostEqual(d.scores["c2"], 2.45, places=9)

    def test_order_independent_and_context_not_mutated(self):
        a = hr().select(ctx(["c1", "c2", "c3"], telemetry=self.TEL3, state=2_000_000, previous="c3"))
        b = hr().select(ctx(["c3", "c1", "c2"], telemetry=self.TEL3, state=2_000_000, previous="c3"))
        self.assertEqual(a.aggregator, b.aggregator)
        self.assertEqual(a.scores, b.scores)
        self.assertEqual(a.reason, b.reason)

        c = ctx(["c2", "c1"], telemetry={"c1": Telemetry(8.0, 0.1)})
        hr().select(c)
        self.assertEqual(c.eligible, ["c2", "c1"])
        self.assertEqual(list(c.telemetry), ["c1"])
        self.assertEqual(c.telemetry["c1"], Telemetry(8.0, 0.1))

    def test_bad_telemetry_raises(self):
        for telemetry in (Telemetry(0.0, 0.1), Telemetry(8.0, -0.1)):
            with self.subTest(telemetry), self.assertRaises(ValueError):
                hr().select(ctx(["c1"], telemetry={"c1": telemetry}))

    def test_config_defaults_ranges_and_policy_list(self):
        self.assertEqual(POLICIES, ("round_robin", "lottery", "hysteresis", "adaptive"))
        cfg = RunConfig()
        self.assertEqual((cfg.policy, cfg.hr_margin, cfg.hr_max_turns, cfg.hr_cooldown),
                         ("hysteresis", 0.25, 3, 2))
        self.assertEqual(make_policy(cfg).name, "hysteresis")
        for values in ({"hr_margin": 0}, {"hr_margin": 10}, {"hr_max_turns": 1},
                       {"hr_max_turns": 500}, {"hr_cooldown": 0}, {"hr_cooldown": 500}):
            RunConfig(**values).validate()
        for values in ({"hr_margin": -0.01}, {"hr_margin": 10.01}, {"hr_max_turns": 0},
                       {"hr_max_turns": 501}, {"hr_cooldown": -1}, {"hr_cooldown": 501}):
            with self.subTest(values), self.assertRaises(ValueError):
                RunConfig(**values).validate()


class EveryPolicyTests(unittest.TestCase):
    def test_empty_eligible_raises(self):
        for policy in POLICIES:
            with self.subTest(policy), self.assertRaises(ValueError):
                make_policy(RunConfig(policy=policy)).select(ctx([]))

    def test_unknown_policy_raises(self):
        with self.assertRaises(ValueError):
            make_policy(RunConfig(policy="random"))

    def test_never_returns_an_ineligible_client(self):
        rng = np.random.default_rng(0)
        ids = ["c1", "c2", "c3", "c4"]
        for policy in POLICIES:
            pol = make_policy(RunConfig(policy=policy, seed=1))
            for _ in range(200):
                eligible = sorted(rng.choice(ids, size=int(rng.integers(1, 5)), replace=False).tolist())
                d = pol.select(ctx(eligible, n=4))
                self.assertIn(d.aggregator, eligible)
                pol.observe(d.aggregator, True)


if __name__ == "__main__":
    unittest.main()
