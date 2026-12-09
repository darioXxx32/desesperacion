"""Adaptive score policy: the team's weighted resource score."""
import unittest

from semifl.network import SimNetwork
from semifl.policies import SCORE_WEIGHTS, Adaptive
from semifl.types import Resources, SelectionContext


def ctx(resources, eligible=("c1", "c2", "c3")):
    return SelectionContext(round=1, eligible=list(eligible), previous=None, n_clients=len(eligible),
                            model_bytes=1000, state_bytes=1000, telemetry={}, counts={},
                            resources=resources)


class AdaptiveTests(unittest.TestCase):
    def test_nonfinite_measurements_and_weights_are_rejected(self):
        policy = Adaptive()
        for value in (float('inf'), float('-inf'), float('nan')):
            with self.assertRaises(ValueError):
                policy.score_terms('c1', Resources(20, 30, value))
            with self.assertRaises(ValueError):
                Adaptive({**SCORE_WEIGHTS, 'network': value})

    def test_weights_sum_to_one(self):
        self.assertAlmostEqual(sum(SCORE_WEIGHTS.values()), 1.0)

    def test_score_matches_the_formula(self):
        policy = Adaptive()
        terms = policy.score_terms("c1", Resources(cpu=40.0, ram=60.0, latency_ms=50.0))
        expected = 0.30 * 0.6 + 0.20 * 0.4 + 0.25 / 1.5 + 0.15 * 1.0 + 0.10 * 1.0
        self.assertAlmostEqual(sum(terms.values()), expected)

    def test_highest_score_wins_and_terms_are_reported(self):
        policy = Adaptive()
        decision = policy.select(ctx({
            "c1": Resources(90.0, 90.0, 200.0),
            "c2": Resources(10.0, 20.0, 10.0),
            "c3": Resources(50.0, 50.0, 50.0),
        }))
        self.assertEqual(decision.aggregator, "c2")
        self.assertTrue(decision.higher_is_better)
        self.assertEqual(set(decision.terms["c2"]), set(SCORE_WEIGHTS))
        self.assertEqual(max(decision.scores, key=decision.scores.get), "c2")

    def test_fairness_and_reliability_move_the_role(self):
        policy = Adaptive()
        same = {cid: Resources(50.0, 50.0, 50.0) for cid in ("c1", "c2", "c3")}
        first = policy.select(ctx(same)).aggregator
        policy.observe(first, False)            # failed turn: reliability 0
        second = policy.select(ctx(same)).aggregator
        self.assertNotEqual(first, second)
        self.assertAlmostEqual(policy.reliability(first), 0.0)

    def test_unmeasured_clients_are_skipped_and_none_falls_back(self):
        policy = Adaptive()
        only_c3 = policy.select(ctx({"c1": Resources(None, None, 5.0), "c3": Resources(80.0, 80.0, 90.0)}))
        self.assertEqual(only_c3.aggregator, "c3")
        fallback = Adaptive().select(ctx({}))
        self.assertEqual(fallback.aggregator, "c1")
        self.assertEqual(fallback.scores, {})

    def test_simulated_resources_are_deterministic_and_in_range(self):
        net = SimNetwork(["c1", "c2", "c3", "c4"], seed=11)
        a = net.resources("c2", 3)
        self.assertEqual(a, SimNetwork(["c1", "c2", "c3", "c4"], seed=11).resources("c2", 3))
        for cid in ("c1", "c2", "c3", "c4"):
            r = net.resources(cid, 0)
            self.assertTrue(1 <= r.cpu <= 99 and 1 <= r.ram <= 99 and r.latency_ms > 20)


if __name__ == "__main__":
    unittest.main()
