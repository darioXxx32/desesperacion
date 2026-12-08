"""Tests for the learning track: models, local training and the pooled baseline."""
from __future__ import annotations

import unittest
from unittest import mock

import numpy as np
import torch
from torch import nn

from semifl import training
from semifl.models import build_model, get_weights, init_weights, set_weights
from semifl.training import evaluate, local_seed, train_local, train_traditional
from semifl.types import DataBundle, RunConfig, RunStopped


def _easy_data(seed=3):
    rng = np.random.default_rng(seed)
    centers = np.array(
        [[2.0, 0.0], [0.0, 2.0], [-2.0, 0.0], [0.0, -2.0]],
        dtype=np.float32,
    )
    y = np.repeat(np.arange(4, dtype=np.int64), 60)
    X = centers[y] + rng.normal(0.0, 0.25, size=(y.size, 2)).astype(np.float32)
    order = rng.permutation(y.size)
    return X[order], y[order]


def _bundle():
    X, y = _easy_data()
    return DataBundle(
        name="synthetic",
        num_classes=4,
        input_shape=(2,),
        X_train=X[:180],
        y_train=y[:180],
        X_val=X[180:210],
        y_val=y[180:210],
        X_test=X[210:],
        y_test=y[210:],
    )


def _config(**overrides):
    values = dict(
        dataset="synthetic",
        paradigm="traditional",
        rounds=3,
        clients=4,
        local_epochs=2,
        batch_size=16,
        lr=0.3,
        seed=7,
    )
    values.update(overrides)
    return RunConfig(**values)


class ModelTest(unittest.TestCase):
    def test_model_families(self):
        image_28 = build_model((1, 28, 28), 10)
        self.assertEqual(sum(p.numel() for p in image_28.parameters()), 20490)

        image_32 = build_model((3, 32, 32), 10)
        self.assertTrue(60000 <= sum(p.numel() for p in image_32.parameters()) <= 120000)
        self.assertFalse(any(isinstance(m, nn.BatchNorm2d) for m in image_32.modules()))
        self.assertEqual(sum(isinstance(m, nn.Conv2d) for m in image_32.modules()), 3)

        small = build_model((1, 8, 8), 6)
        self.assertEqual(small(torch.zeros(2, 1, 8, 8)).shape, (2, 6))

        mlp = build_model((5,), 3)
        linears = [m for m in mlp.modules() if isinstance(m, nn.Linear)]
        self.assertEqual([m.out_features for m in linears], [64, 3])
        self.assertEqual(mlp(torch.zeros(2, 5)).shape, (2, 3))

    def test_weight_roundtrip_uses_copies(self):
        w = init_weights((1, 8, 8), 6, 11)
        model = build_model((1, 8, 8), 6)
        set_weights(model, w)
        copy = get_weights(model)
        for name in w:
            np.testing.assert_array_equal(w[name], copy[name])
            self.assertEqual(copy[name].dtype, np.float32)

        name = next(iter(copy))
        copy[name][...] = 0.0
        self.assertFalse(np.all(w[name] == 0.0))

        w2 = init_weights((1, 8, 8), 6, 11)
        w3 = init_weights((1, 8, 8), 6, 12)
        for key in w:
            np.testing.assert_array_equal(w[key], w2[key])
        self.assertTrue(any(not np.array_equal(w[key], w3[key]) for key in w))


class LocalTrainingTest(unittest.TestCase):
    def test_learns_easy_data(self):
        X, y = _easy_data()
        w0 = init_weights((2,), 4, 5)
        before = evaluate(w0, X, y, (2,), 4)
        delta, loss = train_local(w0, X, y, _config(local_epochs=8, lr=0.3), 9, (2,), 4)
        w1 = {name: w0[name] + delta[name] for name in w0}
        after = evaluate(w1, X, y, (2,), 4)
        self.assertGreater(after["accuracy"], 0.9)
        self.assertLess(after["loss"], before["loss"])
        self.assertLess(float(loss), before["loss"])

    def test_deterministic_and_global_rng_independent(self):
        X, y = _easy_data()
        cfg = _config(local_epochs=2, batch_size=17, lr=0.1)
        w = init_weights((2,), 4, 21)

        torch.manual_seed(1)
        delta_a, loss_a = train_local(w, X, y, cfg, 42, (2,), 4)
        torch.manual_seed(999)
        torch.rand(100)
        delta_b, loss_b = train_local(w, X, y, cfg, 42, (2,), 4)
        for name in delta_a:
            np.testing.assert_array_equal(delta_a[name], delta_b[name])
        self.assertEqual(loss_a, loss_b)

        delta_c, _ = train_local(w, X, y, cfg, 43, (2,), 4)
        self.assertTrue(any(not np.array_equal(delta_a[name], delta_c[name]) for name in delta_a))

        # Reversing the logical call order must not change either result.
        torch.manual_seed(7)
        delta_d, _ = train_local(w, X, y, cfg, 43, (2,), 4)
        delta_e, _ = train_local(w, X, y, cfg, 42, (2,), 4)
        for name in delta_a:
            np.testing.assert_array_equal(delta_a[name], delta_e[name])
            np.testing.assert_array_equal(delta_c[name], delta_d[name])

        self.assertEqual(local_seed(7, 1, "c1"), local_seed(7, 1, "c1"))
        self.assertNotEqual(local_seed(7, 1, "c1"), local_seed(7, 1, "c2"))

    def test_purity_of_weights_data_and_global_rng(self):
        X, y = _easy_data()
        X0, y0 = X.copy(), y.copy()
        w = init_weights((2,), 4, 31)
        w0 = {name: value.copy() for name, value in w.items()}
        torch.manual_seed(123)
        rng_state = torch.get_rng_state().clone()

        delta, _ = train_local(w, X, y, _config(), 5, (2,), 4)

        self.assertTrue(torch.equal(torch.get_rng_state(), rng_state))
        np.testing.assert_array_equal(X, X0)
        np.testing.assert_array_equal(y, y0)
        for name in w:
            np.testing.assert_array_equal(w[name], w0[name])

        name = next(iter(delta))
        delta[name][...] += 1.0
        np.testing.assert_array_equal(w[name], w0[name])


class EvaluationTest(unittest.TestCase):
    @staticmethod
    def _constant_model(biases):
        w = init_weights((1,), 3, 0)
        for value in w.values():
            value[...] = 0.0
        w["3.bias"][...] = np.asarray(biases, dtype=np.float32)
        return w

    def test_macro_f1_by_hand(self):
        # All predictions are class 2: TP=2, FP=2 for class 2 -> F1=2/3.
        w = self._constant_model([0.0, 1.0, 2.0])
        metrics = evaluate(w, np.zeros((4, 1), dtype=np.float32), np.array([0, 1, 2, 2]), (1,), 3)
        self.assertEqual(metrics["accuracy"], 0.5)
        self.assertAlmostEqual(metrics["macro_f1"], 2.0 / 9.0)

        # Classes never predicted and never present have a zero denominator -> F1 0.
        w = self._constant_model([2.0, 1.0, 0.0])
        metrics = evaluate(w, np.zeros((2, 1), dtype=np.float32), np.array([0, 0]), (1,), 3)
        self.assertEqual(metrics["accuracy"], 1.0)
        self.assertAlmostEqual(metrics["macro_f1"], 1.0 / 3.0)


class TraditionalTest(unittest.TestCase):
    def test_events_and_summary(self):
        bundle = _bundle()
        cfg = _config()
        events = []
        with mock.patch.object(training, "evaluate", wraps=training.evaluate) as spy:
            summary = train_traditional(bundle, cfg, events.append, lambda: False)

        # Validation once per round, test exactly once after the last round.
        self.assertEqual(spy.call_count, cfg.rounds + 1)
        for call in spy.call_args_list[:-1]:
            self.assertIs(call.args[1], bundle.X_val)
        self.assertIs(spy.call_args_list[-1].args[1], bundle.X_test)

        names = [event["event"] for event in events]
        self.assertEqual(names[0], "run_started")
        self.assertEqual(names[-1], "run_finished")
        self.assertEqual(names.count("aggregator_selected"), cfg.rounds)
        self.assertEqual(names.count("client_update"), cfg.rounds)
        self.assertEqual(names.count("round_committed"), cfg.rounds)

        started = events[0]
        expected_counts = np.bincount(bundle.y_train, minlength=4).astype(int).tolist()
        self.assertEqual(started["clients"], [{
            "id": "server",
            "n_samples": len(bundle.y_train),
            "class_counts": expected_counts,
        }])
        self.assertEqual(started["config"], cfg.to_dict())
        self.assertEqual(started["state_bytes"], 0)
        self.assertGreater(started["model_bytes"], 0)

        per_round = len(bundle.y_train) * cfg.local_epochs * 4e-4 / 4.0
        committed = [event for event in events if event["event"] == "round_committed"]
        self.assertEqual([event["round"] for event in committed], [1, 2, 3])
        self.assertEqual([event["version"] for event in committed], [1, 2, 3])
        for index, event in enumerate(committed, start=1):
            self.assertEqual(event["aggregator"], "server")
            self.assertEqual(event["participants"], ["server"])
            self.assertEqual(set(event["val"]), {"loss", "accuracy", "macro_f1"})
            self.assertEqual(event["bytes"], {"down": 0, "up": 0, "state": 0, "wasted": 0})
            self.assertAlmostEqual(event["seconds"]["total"], per_round)
            self.assertAlmostEqual(event["seconds"]["train"], per_round)
            self.assertEqual(event["seconds"]["comm"], 0.0)
            self.assertEqual(event["seconds"]["agg"], 0.0)
            self.assertEqual(event["seconds"]["handoff"], 0.0)
            self.assertEqual(event["cumulative"]["bytes"], 0)
            self.assertAlmostEqual(event["cumulative"]["seconds"], index * per_round)

        self.assertEqual(summary["status"], "completed")
        self.assertEqual(summary["config"], cfg.to_dict())
        self.assertEqual(summary["rounds_committed"], cfg.rounds)
        self.assertEqual(summary["rounds_skipped"], 0)
        self.assertEqual(summary["total_bytes"], 0)
        self.assertEqual(summary["bytes"], {"down": 0, "up": 0, "state": 0, "wasted": 0})
        self.assertEqual(summary["bytes_per_round"], 0.0)
        self.assertAlmostEqual(summary["seconds_total"], cfg.rounds * per_round)
        self.assertEqual(summary["seconds_comm"], 0.0)
        self.assertEqual(summary["handoffs"], 0)
        self.assertEqual(summary["failovers"], 0)
        self.assertEqual(summary["counts"], {"server": cfg.rounds})
        self.assertIsNone(summary["jain"])
        self.assertIsNone(summary["partition"])
        self.assertEqual(summary["state_bytes"], 0)
        self.assertGreater(summary["model_bytes"], 0)
        self.assertEqual(summary["time_kind"], "modelled")
        self.assertGreaterEqual(summary["wall_seconds"], 0.0)
        self.assertEqual(set(summary["test"]), {"loss", "accuracy", "macro_f1"})
        self.assertEqual(summary["val_best_accuracy"], max(e["val"]["accuracy"] for e in committed))

        finished = events[-1]
        self.assertEqual(finished["status"], "completed")
        self.assertEqual(finished["summary"], summary)

    def test_should_stop_raises(self):
        bundle = _bundle()
        cfg = _config(rounds=3)
        answers = iter([False, True])
        events = []

        def should_stop():
            return next(answers)

        with self.assertRaises(RunStopped):
            train_traditional(bundle, cfg, events.append, should_stop)
        names = [event["event"] for event in events]
        self.assertEqual(names.count("round_committed"), 1)
        self.assertNotIn("run_finished", names)


if __name__ == "__main__":
    unittest.main()
