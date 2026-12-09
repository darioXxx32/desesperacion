"""End-to-end tests of semifl/runner.py: real runs on the synthetic dataset, no fakes."""
from __future__ import annotations

import contextlib
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from semifl import runner
from semifl.types import Fault, RunConfig

BASE = {"dataset": "synthetic", "max_train": 600, "rounds": 2, "clients": 3, "alpha": 0.5, "seed": 5}
FILES = ("config.json", "events.jsonl", "rounds.csv", "summary.json")


class RunnerTests(unittest.TestCase):
    def test_adaptive_events_preserve_resource_measurements(self):
        runner.run(self.config(policy='adaptive'), out_root=self.out, run_id='score')
        selections = [e for e in self.checked_events('score') if e['type'] == 'aggregator_selected']
        for event in selections:
            self.assertEqual(set(event['resources']), set(event['eligible']))
            self.assertEqual(set(event['terms']), set(event['resources']))
            for res in event['resources'].values():
                self.assertEqual(set(res), {'cpu', 'ram', 'latency_ms'})

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)

    def config(self, **changes) -> RunConfig:
        return RunConfig(**{**BASE, **changes}).validate()

    def summary(self, run_id: str) -> dict:
        return json.loads((self.out / run_id / "summary.json").read_text(encoding="utf-8"))

    def rows(self, run_id: str) -> list[dict]:
        with open(self.out / run_id / "rounds.csv", encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def checked_events(self, run_id: str) -> list[dict]:
        """Four files exist; seq is 1..n; run_finished appears exactly once, as the last event."""
        for name in FILES:
            self.assertTrue((self.out / run_id / name).is_file(), name)
        self.assertFalse((self.out / run_id / "summary.json.tmp").exists())
        lines = (self.out / run_id / "events.jsonl").read_text(encoding="utf-8").splitlines()
        events = [json.loads(line) for line in lines]
        self.assertEqual([e["seq"] for e in events], list(range(1, len(events) + 1)))
        self.assertTrue(all(isinstance(e["t"], float) for e in events))
        self.assertEqual([e["type"] for e in events].count("run_finished"), 1)
        self.assertEqual(events[-1]["type"], "run_finished")
        return events

    def test_traditional_files_events_and_broken_listener(self):
        def broken(event):
            raise RuntimeError("listener broke")

        summary = runner.run(self.config(paradigm="traditional"), out_root=self.out, run_id="trad", emit=broken)

        kinds = [e["type"] for e in self.checked_events("trad")]
        self.assertEqual(kinds[0], "run_started")
        self.assertEqual(kinds.count("round_committed"), 2)
        self.assertEqual(summary["status"], "completed")
        self.assertEqual(summary["total_bytes"], 0)
        self.assertIsNone(summary["partition"])
        self.assertEqual([row["round"] for row in self.rows("trad")], ["1", "2"])
        self.assertIn("val_accuracy", self.rows("trad")[0])

    def test_cenfl_and_semifl_agree_and_bytes_add_up(self):
        cen = runner.run(self.config(paradigm="cenfl"), out_root=self.out, run_id="cen")
        sem = runner.run(self.config(paradigm="semifl"), out_root=self.out, run_id="sem")
        self.checked_events("cen")
        self.checked_events("sem")
        self.assertIsNotNone(cen["test"])
        self.assertEqual(cen["test"], sem["test"])
        self.assertEqual(self.summary("sem")["test"], sem["test"])
        model, clients, rounds = cen["model_bytes"], 3, 2
        self.assertEqual(cen["bytes"]["down"] + cen["bytes"]["up"], 2 * clients * rounds * model)
        self.assertEqual(sem["bytes"]["down"] + sem["bytes"]["up"], 2 * (clients - 1) * rounds * model)
        self.assertEqual(sem["bytes"]["state"], sem["handoffs"] * sem["state_bytes"])
        self.assertEqual(sem["total_bytes"], sum(sem["bytes"].values()))
        self.assertEqual(len(self.rows("sem")), 2)

    def test_control_queued_before_engine_and_stop_during_run(self):
        control = runner.RunControl()
        control.set_client("c3", False)  # queued until the engine exists

        def stop_after_first_commit(event):
            if event["type"] == "round_committed":
                control.stop()

        summary = runner.run(self.config(paradigm="semifl"), out_root=self.out, run_id="ctl",
                             emit=stop_after_first_commit, control=control)

        events = self.checked_events("ctl")
        self.assertEqual(summary["status"], "stopped")
        self.assertEqual(summary["rounds_committed"], 1)
        downs = [(e["round"], e["client"]) for e in events if e["type"] == "client_down"]
        self.assertEqual(downs, [(1, "c3")])
        self.assertEqual(events[-1]["status"], "stopped")
        self.assertEqual(summary["counts"]["c3"], 0)

    def test_tcp_run_with_scheduled_fault_removes_secret(self):
        summary = runner.run(self.config(runtime="tcp", faults=[Fault(round=2, client="c1")]),
                             out_root=self.out, run_id="tcp")

        events = self.checked_events("tcp")
        self.assertEqual(summary["status"], "completed")
        self.assertEqual(summary["rounds_committed"], 2)
        downs = [(e["round"], e["client"]) for e in events if e["type"] == "client_down"]
        self.assertEqual(downs, [(2, "c1")])
        self.assertFalse((self.out / "tcp" / "nodes" / "secret.key").exists())

    def test_stop_before_start_writes_only_run_finished(self):
        control = runner.RunControl()
        control.stop()
        summary = runner.run(self.config(), out_root=self.out, run_id="early", control=control)
        self.assertEqual(summary["status"], "stopped")
        self.assertEqual([e["type"] for e in self.checked_events("early")], ["run_finished"])

    def test_error_is_recorded_once_and_reraised(self):
        with mock.patch.object(runner, "make_policy", side_effect=ValueError("boom")):
            with self.assertRaisesRegex(ValueError, "boom"):
                runner.run(self.config(), out_root=self.out, run_id="err")
        events = self.checked_events("err")
        summary = self.summary("err")
        self.assertEqual((summary["status"], summary["error"]), ("error", "boom"))
        self.assertEqual([e["type"] for e in events], ["run_error", "run_finished"])
        self.assertEqual(events[-1]["status"], "error")

    def test_tcp_start_failure_is_an_error_and_removes_secret(self):
        def dying_child(python, client_id, port, config_path, key_path):
            return [python, "-c", "import sys; sys.exit(3)"]

        with mock.patch("semifl.tcp.default_argv", dying_child):
            with self.assertRaisesRegex(RuntimeError, "exited with code 3"):
                runner.run(self.config(runtime="tcp"), out_root=self.out, run_id="tcp-fail")
        self.assertEqual(self.summary("tcp-fail")["status"], "error")
        self.checked_events("tcp-fail")
        self.assertFalse((self.out / "tcp-fail" / "nodes" / "secret.key").exists())

    def test_cli_parses_values_and_runs(self):
        parsed = runner.parse_set(["alpha=0.5", "dataset=synthetic", "flag=true", "name=hello world",
                                   'faults=[{"round": 1, "client": "c1"}]'])
        self.assertEqual(parsed, {"alpha": 0.5, "dataset": "synthetic", "flag": True,
                                  "name": "hello world", "faults": [{"round": 1, "client": "c1"}]})
        for bad in ("missing-equals", "=value"):
            with self.assertRaises(ValueError):
                runner.parse_set([bad])
        argv = ["--set", "dataset=synthetic", "--set", "paradigm=traditional", "--set", "max_train=600",
                "--set", "rounds=1", "--set", "clients=3", "--out", str(self.out), "--run-id", "cli"]
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            self.assertEqual(runner.main(argv), 0)
        self.assertIn('"status": "completed"', printed.getvalue())
        self.checked_events("cli")


if __name__ == "__main__":
    unittest.main()
