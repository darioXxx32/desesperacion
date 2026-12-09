"""Tests for the experiments track: grid scheduling/aggregation and analysis."""
from __future__ import annotations

import csv
import importlib.util
import io
import json
import math
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from experiments import analyze, faults, grid, hr_sweep

HAS_MATPLOTLIB = importlib.util.find_spec("matplotlib") is not None


class GridConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full = grid.profile_configs("full")

    def test_full_counts(self):
        self.assertEqual(len(self.full), 549)
        counts = {}
        for config in self.full:
            counts[config.paradigm] = counts.get(config.paradigm, 0) + 1
        self.assertEqual(counts, {"cenfl": 108, "semifl": 432, "traditional": 9})
        # 3 datasets x 4 alphas x 3 methods x 3 seeds for cenfl.
        cenfl = [config for config in self.full if config.paradigm == "cenfl"]
        self.assertEqual(len({(c.dataset, c.alpha, c.method, c.seed) for c in cenfl}), 108)
        semifl = [config for config in self.full if config.paradigm == "semifl"]
        self.assertEqual(
            len({(c.dataset, c.alpha, c.method, c.policy, c.seed) for c in semifl}), 432)
        self.assertEqual({c.policy for c in semifl},
                         {"round_robin", "lottery", "hysteresis", "adaptive"})
        self.assertEqual({c.dataset for c in self.full}, {"fashion", "cifar10", "har"})
        self.assertEqual(sum(grid.block_counts(self.full).values()), 549)

    def test_full_keys_unique_and_readable(self):
        keys = [grid.config_key(config) for config in self.full]
        self.assertEqual(len(set(keys)), 549)
        self.assertIn("semifl-fashion-fedavg-hysteresis-a0.1-s11", keys)
        self.assertIn("cenfl-fashion-fedavg-a0.1-s11", keys)
        self.assertIn("traditional-har-s33", keys)
        for key in keys:
            self.assertNotIn(" ", key)
            self.assertEqual(key, key.strip())

    def test_smoke_is_eight_synthetic_runs(self):
        smoke = grid.profile_configs("smoke")
        self.assertEqual(len(smoke), 10)
        self.assertEqual({config.dataset for config in smoke}, {"synthetic"})
        self.assertEqual({config.rounds for config in smoke}, {3})
        self.assertEqual(len({grid.config_key(config) for config in smoke}), 10)

    def test_preliminary_count_and_unique(self):
        preliminary = grid.profile_configs("preliminary")
        self.assertEqual(len(preliminary), 309)
        self.assertEqual(len({grid.config_key(config) for config in preliminary}), 309)

    def test_rounds_and_max_train_override(self):
        configs = grid.profile_configs("smoke", rounds=2, max_train=500)
        self.assertEqual({config.rounds for config in configs}, {2})
        self.assertEqual({config.max_train for config in configs}, {500})
        full = grid.profile_configs("full", rounds=7, max_train=1000)
        self.assertEqual({config.rounds for config in full}, {7})
        self.assertEqual({config.max_train for config in full}, {1000})

    def test_list_prints_count_per_block(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = grid.main(["--profile", "full", "--list"])
        output = buffer.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("549", output)
        self.assertIn("cenfl", output)
        self.assertIn("semifl", output)
        self.assertIn("traditional", output)

    def test_resumability_skips_only_completed(self):
        with tempfile.TemporaryDirectory() as temporary:
            out = Path(temporary)
            chosen = self.full[:3]
            for config in chosen[:2]:
                run_dir = out / grid.config_key(config)
                run_dir.mkdir(parents=True)
                (run_dir / "summary.json").write_text(
                    json.dumps({"status": "completed"}), encoding="utf-8")
            stopped = out / grid.config_key(chosen[2])
            stopped.mkdir(parents=True)
            (stopped / "summary.json").write_text(
                json.dumps({"status": "stopped"}), encoding="utf-8")
            pending, skipped = grid.split_completed(chosen, out)
            self.assertEqual([grid.config_key(c) for c in skipped],
                             [grid.config_key(c) for c in chosen[:2]])
            self.assertEqual([grid.config_key(c) for c in pending],
                             [grid.config_key(chosen[2])])
            self.assertFalse(grid.is_completed(out, grid.config_key(chosen[2])))

    def test_worker_calls_runner_with_run_id_and_out(self):
        captured = {}

        def fake_run(config, out_root="runs", emit=None, run_id=None, control=None):
            captured.update(config=config, out_root=out_root, run_id=run_id)
            run_dir = Path(out_root) / run_id
            run_dir.mkdir(parents=True, exist_ok=True)
            (run_dir / "summary.json").write_text(
                json.dumps({"status": "completed"}), encoding="utf-8")

        fake_runner = types.ModuleType("semifl.runner")
        fake_runner.run = fake_run
        fake_torch = types.ModuleType("torch")
        fake_torch.set_num_threads = lambda value: captured.setdefault("threads", value)

        config = grid.profile_configs("smoke")[0]
        with tempfile.TemporaryDirectory() as temporary:
            temporary = Path(temporary)
            config_path = temporary / "config.json"
            config_path.write_text(json.dumps(config.to_dict()), encoding="utf-8")
            out = temporary / "raw"
            with mock.patch.dict(sys.modules, {"torch": fake_torch,
                                               "semifl.runner": fake_runner}):
                code = grid.worker_main(config_path, out)
            self.assertEqual(code, 0)
            self.assertEqual(captured["run_id"], grid.config_key(config))
            self.assertEqual(captured["out_root"], str(out.resolve()))
            self.assertEqual(captured["threads"], 1)
            self.assertTrue(grid.is_completed(out, grid.config_key(config)))


    def test_worker_failure_returns_nonzero(self):
        fake_runner = types.ModuleType("semifl.runner")

        def fail(*args, **kwargs):
            raise RuntimeError("boom")

        fake_runner.run = fail
        fake_torch = types.ModuleType("torch")
        fake_torch.set_num_threads = lambda value: None
        config = grid.profile_configs("smoke")[0]
        with tempfile.TemporaryDirectory() as temporary:
            temporary = Path(temporary)
            config_path = temporary / "config.json"
            config_path.write_text(json.dumps(config.to_dict()), encoding="utf-8")
            with mock.patch.dict(sys.modules, {"torch": fake_torch,
                                               "semifl.runner": fake_runner}), \
                    redirect_stderr(io.StringIO()):
                code = grid.worker_main(config_path, temporary / "raw")
            self.assertEqual(code, 1)

    def test_main_reports_failure_with_exit_code_one(self):
        configs = grid.profile_configs("smoke")[:1]
        buffer = io.StringIO()
        with tempfile.TemporaryDirectory() as temporary:
            with mock.patch.object(grid, "profile_configs", return_value=configs), \
                    mock.patch.object(grid, "run_pending",
                                      return_value=[(grid.config_key(configs[0]), "boom")]), \
                    redirect_stdout(buffer):
                code = grid.main(["--profile", "smoke", "--out", temporary])
        self.assertEqual(code, 1)
        self.assertIn("boom", buffer.getvalue())
        self.assertIn(grid.config_key(configs[0]), buffer.getvalue())


class AnalyzeUnitTests(unittest.TestCase):
    def test_mean_and_sample_std_by_hand(self):
        mean, std = analyze.mean_std([1, 2, 3, 4])
        self.assertAlmostEqual(mean, 2.5)
        self.assertAlmostEqual(std, math.sqrt(5.0 / 3.0))
        self.assertEqual(analyze.mean_std([]), (None, None))
        self.assertEqual(analyze.mean_std([5]), (5.0, None))
        mean, std = analyze.mean_std([1, None, 3])
        self.assertAlmostEqual(mean, 2.0)
        self.assertAlmostEqual(std, math.sqrt(2.0))

    def test_rounds_to_threshold_and_alpha_text(self):
        curve = [(1, 0.5), (2, 0.7), (3, 0.75), (4, 0.8)]
        self.assertEqual(analyze.rounds_to_threshold(curve, 0.72), 3)
        self.assertEqual(analyze.rounds_to_threshold([(1, 0.72)], 0.9 * 0.8), 1)
        self.assertIsNone(analyze.rounds_to_threshold(curve, 0.99))
        self.assertIsNone(analyze.rounds_to_threshold(curve, None))
        self.assertEqual(analyze.alpha_text(10.0), "10")
        self.assertEqual(analyze.alpha_text(0.1), "0.1")
        self.assertEqual(analyze.alpha_text(None), "")

    def test_hr_keeps_its_label_colour_and_marker(self):
        self.assertEqual(analyze.VARIANT_LABELS["hysteresis"], "HR (histéresis)")
        self.assertEqual(analyze.VARIANT_COLORS["hysteresis"], "#009E73")
        self.assertEqual(analyze.VARIANT_MARKERS["hysteresis"], "v")


class AnalyzeFabricatedTreeTests(unittest.TestCase):
    @staticmethod
    def config(dataset="fashion", paradigm="semifl", policy="hysteresis",
               method="fedavg", alpha=0.5, seed=11):
        return {"dataset": dataset, "paradigm": paradigm, "policy": policy,
                "method": method, "alpha": alpha, "seed": seed}

    @staticmethod
    def write_run(raw, key, config, *, status="completed", accuracy=0.8,
                  macro_f1=0.7, loss=0.5, total_bytes=1000, bytes_per_round=50,
                  state_bytes=0, seconds_total=10.0, seconds_comm=2.0,
                  handoffs=1, jain=None, val_best=0.8, curve=None,
                  partition=None, write_config=True):
        run_dir = Path(raw) / key
        run_dir.mkdir(parents=True, exist_ok=True)
        if write_config:
            (run_dir / "config.json").write_text(json.dumps(config), encoding="utf-8")
        summary = {
            "status": status,
            "config": config,
            "test": {"accuracy": accuracy, "macro_f1": macro_f1, "loss": loss},
            "bytes_per_round": bytes_per_round,
            "state_bytes": state_bytes,
            "seconds_total": seconds_total,
            "seconds_comm": seconds_comm,
            "handoffs": handoffs,
            "val_best_accuracy": val_best,
        }
        if total_bytes is not None:
            summary["total_bytes"] = total_bytes
        if jain is not None:
            summary["jain"] = jain
        if partition is not None:
            summary["partition"] = partition
        (run_dir / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
        if curve is not None:
            with open(run_dir / "rounds.csv", "w", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["round", "val_accuracy"])
                writer.writerows(curve)

    @staticmethod
    def read_rows(path):
        with open(path, "r", encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def build_tree(self, raw):
        curve = [(1, 0.5), (2, 0.65), (3, 0.75)]
        for seed, val in zip((11, 22, 33), (0.8, 0.8, 0.8)):
            self.write_run(raw, f"traditional-fashion-s{seed}",
                           self.config(paradigm="traditional", policy="round_robin",
                                       alpha=0.5, seed=seed),
                           val_best=val, accuracy=0.6, total_bytes=0, jain=None,
                           curve=curve, handoffs=0)

        hysteresis = {"accuracy": (0.80, 0.82, 0.84), "total": (100, 110, 120),
                      "seconds": (5.0, 6.0, 7.0), "jain": (0.5, 0.6, 0.7)}
        baseline = {
            "round_robin": {"accuracy": (0.70, 0.72, 0.74),
                            "total": (140, 120, 100),
                            "seconds": (8.0, 8.0, 8.0),
                            "jain": (0.4, 0.5, 0.6)},
            "lottery": {"accuracy": (0.75, 0.76, 0.77),
                        "total": (90, 95, 100),
                        "seconds": (4.0, 5.0, 6.0),
                        "jain": (0.55, 0.6, 0.65)},
        }
        for seed_index, seed in enumerate((11, 22, 33)):
            for policy in ("hysteresis", "round_robin", "lottery"):
                values = hysteresis if policy == "hysteresis" else baseline[policy]
                self.write_run(
                    raw, f"semifl-fashion-{policy}-s{seed}",
                    self.config(policy=policy, seed=seed),
                    accuracy=values["accuracy"][seed_index],
                    total_bytes=values["total"][seed_index],
                    seconds_total=values["seconds"][seed_index],
                    jain=values["jain"][seed_index],
                    curve=curve, state_bytes=20,
                    partition={"counts": [[1, 2, 3], [3, 2, 1]]},
                )

        # A single cenfl run without total_bytes/jain: those cells must stay blank.
        self.write_run(raw, "cenfl-fashion-fedavg-s11",
                       self.config(paradigm="cenfl", policy="round_robin"),
                       accuracy=0.6, total_bytes=None, jain=None, curve=curve)
        # A semifl run on a dataset with no traditional baseline.
        self.write_run(raw, "semifl-har-hysteresis-s11",
                       self.config(dataset="har", policy="hysteresis"),
                       accuracy=0.5, total_bytes=500, jain=0.5, curve=curve)
        # Not completed: skipped and listed.
        self.write_run(raw, "bad-run", self.config(seed=99), status="error")
        # No summary at all: also skipped.
        (Path(raw) / "empty-run").mkdir()

    def test_analyze_writes_tables_figures_and_paired_differences(self):
        with tempfile.TemporaryDirectory() as temporary:
            temporary = Path(temporary)
            raw, out = temporary / "raw", temporary / "results"
            self.build_tree(raw)
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = analyze.main(["--raw", str(raw), "--out", str(out)])
            self.assertEqual(code, 0)
            text = buffer.getvalue()
            self.assertIn("bad-run", text)
            self.assertIn("empty-run", text)

            for name in ("runs.csv", "summary.csv", "paired.csv", "summary.md"):
                self.assertTrue((out / name).is_file(), name)
            if HAS_MATPLOTLIB:
                for name in ("quality_vs_alpha.png", "curves.png", "payload.png",
                             "time_per_policy.png", "jain.png", "partitions.png"):
                    self.assertTrue((out / name).is_file(), name)

            runs = self.read_rows(out / "runs.csv")
            run_ids = {row["run_id"] for row in runs}
            self.assertNotIn("bad-run", run_ids)
            self.assertNotIn("empty-run", run_ids)
            hysteresis_11 = next(row for row in runs
                                 if row["run_id"] == "semifl-fashion-hysteresis-s11")
            self.assertEqual(hysteresis_11["rounds_to_90"], "3")
            traditional = next(row for row in runs
                               if row["run_id"] == "traditional-fashion-s11")
            self.assertEqual(traditional["rounds_to_90"], "3")
            no_baseline = next(row for row in runs if row["run_id"] == "semifl-har-hysteresis-s11")
            self.assertEqual(no_baseline["rounds_to_90"], "")
            cenfl = next(row for row in runs if row["run_id"] == "cenfl-fashion-fedavg-s11")
            self.assertEqual(cenfl["total_bytes"], "")
            self.assertEqual(cenfl["jain"], "")

            summary = self.read_rows(out / "summary.csv")
            accuracy = next(row for row in summary
                            if row["dataset"] == "fashion" and row["paradigm"] == "semifl"
                            and row["policy"] == "hysteresis" and row["method"] == "fedavg"
                            and row["alpha"] == "0.5" and row["metric"] == "test_accuracy")
            self.assertAlmostEqual(float(accuracy["mean"]), 0.82)
            self.assertAlmostEqual(float(accuracy["std"]), 0.02)
            self.assertEqual(accuracy["n"], "3")
            # The cenfl group has no bytes value at all: the cell stays blank, not zero.
            cenfl_bytes = next(row for row in summary
                               if row["dataset"] == "fashion" and row["paradigm"] == "cenfl"
                               and row["metric"] == "total_bytes")
            self.assertEqual(cenfl_bytes["mean"], "")
            self.assertEqual(cenfl_bytes["std"], "")
            self.assertEqual(cenfl_bytes["n"], "0")
            self.assertEqual(cenfl_bytes["alpha"], "0.5")
            cenfl_accuracy = next(row for row in summary
                                  if row["dataset"] == "fashion" and row["paradigm"] == "cenfl"
                                  and row["metric"] == "test_accuracy")
            self.assertEqual(cenfl_accuracy["n"], "1")
            self.assertTrue("n < 3" in (out / "summary.md").read_text(encoding="utf-8"))

            pairs = self.read_rows(out / "paired.csv")
            pair = next(row for row in pairs
                        if row["dataset"] == "fashion" and row["alpha"] == "0.5"
                        and row["method"] == "fedavg"
                        and row["contrast"] == "hysteresis-round_robin")
            self.assertEqual(pair["n"], "3")
            self.assertAlmostEqual(float(pair["total_bytes_mean"]), -10.0)
            self.assertAlmostEqual(float(pair["total_bytes_std"]), 30.0)
            self.assertAlmostEqual(float(pair["seconds_total_mean"]), -2.0)
            self.assertAlmostEqual(float(pair["seconds_total_std"]), 1.0)
            self.assertAlmostEqual(float(pair["jain_mean"]), 0.1)
            self.assertAlmostEqual(float(pair["jain_std"]), 0.0)
            lottery = next(row for row in pairs if row["contrast"] == "hysteresis-lottery")
            self.assertAlmostEqual(float(lottery["total_bytes_mean"]), 15.0)

    def test_missing_summary_and_bad_status_are_listed(self):
        with tempfile.TemporaryDirectory() as temporary:
            temporary = Path(temporary)
            raw = temporary / "raw"
            self.write_run(raw, "stopped-run", self.config(), status="stopped")
            (raw / "no-summary").mkdir(parents=True)
            runs, skipped = analyze.load_runs(raw)
            self.assertEqual(runs, [])
            self.assertEqual(dict(skipped), {"stopped-run": "status stopped",
                                             "no-summary": "missing summary.json"})


class HrSweepTests(unittest.TestCase):
    @staticmethod
    def summary():
        return {
            "status": "completed",
            "test": {"accuracy": 0.7, "macro_f1": 0.6, "loss": 0.4},
            "val_best_accuracy": 0.75,
            "rounds_committed": 20,
            "rounds_skipped": 0,
            "total_bytes": 1000,
            "bytes_per_round": 50.0,
            "seconds_total": 12.0,
            "seconds_comm": 2.5,
            "jain": 0.6,
            "handoffs": 2,
        }

    @staticmethod
    def read_rows(path):
        with open(path, "r", encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def test_tuning_seeds_differ_from_the_exam_seeds(self):
        seeds = hr_sweep.tuning_seeds(4)
        self.assertEqual(seeds, (101, 202, 303, 404))
        self.assertFalse(set(seeds) & {11, 22, 33})
        self.assertEqual(hr_sweep.tuning_seeds(1), (101,))
        with self.assertRaises(ValueError):
            hr_sweep.tuning_seeds(0)

    def test_configs_cover_margins_turns_and_baselines(self):
        seeds = hr_sweep.tuning_seeds(2)
        configs = hr_sweep.sweep_configs(seeds)
        expected = (len(hr_sweep.MARGINS) * len(hr_sweep.MAX_TURNS)
                    + len(hr_sweep.BASELINES)) * len(seeds)
        self.assertEqual(len(configs), expected)
        self.assertEqual({config.dataset for config in configs}, {"fashion"})
        self.assertEqual({config.alpha for config in configs}, {0.5})
        self.assertEqual({config.method for config in configs}, {"fedavg"})
        self.assertEqual({config.rounds for config in configs}, {20})
        self.assertEqual({config.seed for config in configs}, set(seeds))
        self.assertEqual({config.policy for config in configs},
                         {"hysteresis", "round_robin", "lottery"})
        hr = [config for config in configs if config.policy == "hysteresis"]
        self.assertEqual({(config.hr_margin, config.hr_max_turns) for config in hr},
                         {(margin, turns) for margin in hr_sweep.MARGINS
                          for turns in hr_sweep.MAX_TURNS})
        self.assertEqual(len({hr_sweep.run_id(config) for config in configs}),
                         len(configs))
        with self.assertRaises(ValueError):
            hr_sweep.sweep_configs((11,))

    def test_main_writes_csv_and_figure_with_fake_runner(self):
        calls = []

        def fake_run(config, out_root="runs", emit=None, run_id=None, control=None):
            calls.append((config, out_root, run_id))
            return self.summary()

        with tempfile.TemporaryDirectory() as temporary:
            out = Path(temporary)
            buffer = io.StringIO()
            with mock.patch.object(hr_sweep, "run", fake_run), redirect_stdout(buffer):
                code = hr_sweep.main(["--out", str(out), "--seeds", "2"])
            self.assertEqual(code, 0)
            self.assertEqual(len(calls), 22)
            self.assertEqual(calls[0][1], str(out / "raw_hr_sweep"))
            self.assertEqual(calls[0][2], "hr_sweep-hysteresis-m0-t1-s101")
            rows = self.read_rows(out / "hr_sweep.csv")
            self.assertEqual(len(rows), 22)
            selected = next(row for row in rows
                            if row["policy"] == "hysteresis"
                            and row["hr_margin"] == "0.25"
                            and row["hr_max_turns"] == "3")
            self.assertEqual(selected["jain"], "0.6")
            self.assertEqual(selected["seconds_comm"], "2.5")
            self.assertEqual(selected["seed"], "101")
            self.assertTrue(any(row["policy"] == "round_robin" for row in rows))
            self.assertTrue(any(row["policy"] == "lottery" for row in rows))
            if HAS_MATPLOTLIB:
                self.assertTrue((out / "hr_sweep.png").is_file())


class FaultsTests(unittest.TestCase):
    @staticmethod
    def summary():
        return {
            "status": "completed",
            "test": {"accuracy": 0.65, "macro_f1": 0.55, "loss": 0.6},
            "val_best_accuracy": 0.7,
            "rounds_committed": 20,
            "rounds_skipped": 0,
            "total_bytes": 1234,
            "bytes_per_round": 61.7,
            "seconds_total": 15.0,
            "seconds_comm": 3.0,
            "jain": 0.8,
            "handoffs": 3,
            "failovers": 1,
        }

    @staticmethod
    def read_rows(path):
        with open(path, "r", encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def test_schedule_and_configs(self):
        seeds = (5, 6)
        configs = faults.faults_configs(seeds)
        self.assertEqual(len(configs), len(faults.METHODS) * len(faults.POLICIES)
                         * len(seeds))
        self.assertEqual({config.dataset for config in configs}, {"fashion"})
        self.assertEqual({config.alpha for config in configs}, {0.5})
        self.assertEqual({config.method for config in configs}, {"fedavg", "fedadam"})
        self.assertEqual({config.policy for config in configs}, set(faults.POLICIES))
        self.assertEqual({config.runtime for config in configs}, {"sim"})
        self.assertEqual({config.rounds for config in configs}, {20})
        for config in configs:
            down, up = config.faults
            self.assertEqual((down.round, down.client, down.action, down.phase),
                             (5, "c1", "down", "aggregate"))
            self.assertEqual((up.round, up.client, up.action, up.phase),
                             (9, "c1", "up", "start"))

    def test_parse_seeds(self):
        self.assertEqual(faults.parse_seeds("11, 22,33"), (11, 22, 33))
        self.assertEqual(faults.parse_seeds("5"), (5,))
        with self.assertRaises(ValueError):
            faults.parse_seeds(" , ")

    def test_main_writes_recovery_columns_and_markdown(self):
        def fake_run(config, out_root="runs", emit=None, run_id=None, control=None):
            if emit is not None:
                emit({"type": "failover", "round": 5})
                emit({"type": "state_lost", "round": 5})
                emit({"type": "client_down", "round": 5})
                emit({"type": "client_up", "round": 9})
            return self.summary()

        with tempfile.TemporaryDirectory() as temporary:
            out = Path(temporary)
            with mock.patch.object(faults, "run", fake_run), \
                    redirect_stdout(io.StringIO()):
                code = faults.main(["--out", str(out), "--seeds", "5,6"])
            self.assertEqual(code, 0)
            rows = self.read_rows(out / "faults.csv")
            self.assertEqual(len(rows), 16)
            self.assertEqual({row["method"] for row in rows}, {"fedavg", "fedadam"})
            self.assertEqual({row["policy"] for row in rows}, set(faults.POLICIES))
            self.assertEqual({row["seed"] for row in rows}, {"5", "6"})
            first = rows[0]
            self.assertEqual(first["run_id"], "faults-fedavg-round_robin-s5")
            self.assertEqual(first["handoffs"], "3")
            self.assertEqual(first["failovers"], "1")
            self.assertEqual(first["state_lost"], "1")
            self.assertEqual(first["client_down"], "1")
            self.assertEqual(first["client_up"], "1")
            self.assertEqual(first["recoveries"], "2")
            markdown = (out / "faults.md").read_text(encoding="utf-8")
            self.assertIn("Media ± desviación típica", markdown)
            self.assertIn("| fedavg | round_robin |", markdown)


if __name__ == "__main__":
    unittest.main()
