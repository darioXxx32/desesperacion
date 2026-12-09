"""Tests for paper/make_assets.py on tiny synthetic result files (no real results)."""
from __future__ import annotations

import csv
import io
import re
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from paper import make_assets

# Subsets of the columns that experiments/analyze.py, hr_sweep.py and faults.py write.
SUMMARY_FIELDS = ("dataset", "paradigm", "policy", "method", "alpha", "metric",
                  "mean", "std", "n")
PAIRED_FIELDS = ("dataset", "alpha", "method", "contrast", "n", "seeds",
                 "total_bytes_mean", "total_bytes_std", "seconds_total_mean",
                 "seconds_total_std", "jain_mean", "jain_std")
FAULT_FIELDS = ("run_id", "dataset", "method", "policy", "alpha", "seed", "status",
                "test_accuracy", "handoffs", "seconds_total")
SWEEP_FIELDS = ("run_id", "dataset", "method", "alpha", "policy", "hr_margin",
                "hr_max_turns", "seed", "status", "jain", "seconds_comm")
TABLE_FILES = ("accuracy.tex", "cost.tex", "paired.tex", "faults.tex", "sweep.tex")
NEWCOMMAND = re.compile(r"^\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}$")


def _write_csv(path: Path, fieldnames, rows) -> None:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _summary(dataset, paradigm, policy, method, alpha, metric, mean, std=None) -> dict:
    return {"dataset": dataset, "paradigm": paradigm, "policy": policy,
            "method": method, "alpha": alpha, "metric": metric,
            "mean": mean, "std": std, "n": 3}


def _summary_rows() -> list[dict]:
    return [
        _summary("fashion", "traditional", "", "", None, "test_accuracy", 0.882, 0.005),
        _summary("har", "traditional", "", "", None, "test_accuracy", 0.915, 0.004),
        _summary("fashion", "cenfl", "", "fedavg", 10.0, "test_accuracy", 0.85),
        _summary("fashion", "cenfl", "", "fedavg", 0.5, "test_accuracy", 0.80, 0.01),
        _summary("fashion", "semifl", "round_robin", "fedavg", 0.5, "test_accuracy",
                 0.70, 0.02),
        _summary("fashion", "semifl", "hysteresis", "fedavg", 0.5, "test_accuracy",
                 0.75, 0.01),
        # Cost metrics at alpha 0.5: CenFL and HR with FedAvg.
        _summary("fashion", "cenfl", "", "fedavg", 0.5, "total_bytes", 10485760.0, 1048576.0),
        _summary("fashion", "cenfl", "", "fedavg", 0.5, "seconds_total", 12.34, 0.56),
        _summary("fashion", "cenfl", "", "fedavg", 0.5, "handoffs", 0.0, 0.0),
        _summary("fashion", "cenfl", "", "fedavg", 0.5, "jain", 1.0, 0.0),
        _summary("fashion", "semifl", "hysteresis", "fedavg", 0.5, "total_bytes",
                 20971520.0, 0.0),
        _summary("fashion", "semifl", "hysteresis", "fedavg", 0.5, "seconds_total", 9.0, 0.5),
        _summary("fashion", "semifl", "hysteresis", "fedavg", 0.5, "handoffs", 4.0, 1.0),
        _summary("fashion", "semifl", "hysteresis", "fedavg", 0.5, "jain", 0.93, 0.02),
    ]


def _paired(alpha, contrast, seconds, seconds_std, total_bytes, jain, jain_std) -> dict:
    return {"dataset": "fashion", "alpha": alpha, "method": "fedavg",
            "contrast": contrast, "n": 2, "seeds": "11;22",
            "total_bytes_mean": total_bytes, "total_bytes_std": 0.0,
            "seconds_total_mean": seconds, "seconds_total_std": seconds_std,
            "jain_mean": jain, "jain_std": jain_std}


def _paired_rows() -> list[dict]:
    return [
        _paired(0.5, "hysteresis-round_robin", -3.4, 0.5, 1048576.0, 0.05, 0.01),
        _paired(0.1, "hysteresis-round_robin", -1.4, 0.3, 2097152.0, 0.02, 0.01),
        _paired(0.5, "hysteresis-lottery", -2.0, 0.1, 0.0, -0.01, 0.02),
    ]


def _fault(seed, accuracy, handoffs, seconds, policy="round_robin",
           status="completed") -> dict:
    return {"run_id": f"faults-fedavg-{policy}-s{seed}", "dataset": "fashion",
            "method": "fedavg", "policy": policy, "alpha": 0.5, "seed": seed,
            "status": status, "test_accuracy": accuracy, "handoffs": handoffs,
            "seconds_total": seconds}


def _fault_rows() -> list[dict]:
    return [
        _fault(11, 0.70, 3.0, 10.0),
        _fault(22, 0.72, 5.0, 12.0),
        _fault(33, 0.10, 99.0, 99.0, status="failed"),  # not completed: left out
        _fault(11, 0.75, 2.0, 9.0, policy="hysteresis"),
    ]


def _sweep(policy, margin, turns, seed, jain, seconds) -> dict:
    return {"run_id": f"hr_sweep-{policy}-s{seed}", "dataset": "fashion",
            "method": "fedavg", "alpha": 0.5, "policy": policy, "hr_margin": margin,
            "hr_max_turns": turns, "seed": seed, "status": "completed",
            "jain": jain, "seconds_comm": seconds}


def _sweep_rows() -> list[dict]:
    return [
        _sweep("hysteresis", 0.25, 3, 101, 0.8, 5.0),
        _sweep("hysteresis", 0.25, 3, 202, 0.9, 6.0),
        _sweep("round_robin", None, None, 101, 0.6, 4.0),
    ]


class PaperAssetsTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.results = root / "results"
        self.out = root / "paper"
        self.results.mkdir()
        _write_csv(self.results / "summary.csv", SUMMARY_FIELDS, _summary_rows())
        _write_csv(self.results / "paired.csv", PAIRED_FIELDS, _paired_rows())
        _write_csv(self.results / "faults.csv", FAULT_FIELDS, _fault_rows())
        _write_csv(self.results / "hr_sweep.csv", SWEEP_FIELDS, _sweep_rows())

    def tearDown(self):
        self._tmp.cleanup()

    def run_main(self, results=None):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = make_assets.main(["--results", str(results or self.results),
                                     "--out", str(self.out)])
        return code, buffer.getvalue()

    def text(self, *parts) -> str:
        return self.out.joinpath(*parts).read_text(encoding="utf-8")

    def test_all_outputs_are_written_and_well_formed(self):
        code, _ = self.run_main()
        self.assertEqual(code, 0)
        for name in TABLE_FILES:
            text = self.text("tables", name)
            self.assertIn(r"\begin{tabular}", text, name)
            self.assertEqual(text.count("{"), text.count("}"), name)
            self.assertEqual(text.count(r"\begin{table}[H]"), text.count(r"\end{table}"), name)
            self.assertIsNone(re.search(r"(?<!\\)_", text), name)  # underscores escaped
        self.assertTrue((self.out / "numbers.tex").is_file())

    def test_accuracy_mean_sd_in_percent_and_missing_cells(self):
        self.run_main()
        text = self.text("tables", "accuracy.tex")
        self.assertIn(r"\multicolumn{4}{c}{88.2 $\pm$ 0.5}", text)
        self.assertIn(r"\multicolumn{4}{c}{91.5 $\pm$ 0.4}", text)  # HAR table
        self.assertIn(r"FedAvg & CenFL & 85.0 & -- & 80.0 $\pm$ 1.0 & -- \\", text)
        self.assertIn(r"& RR & -- & -- & 70.0 $\pm$ 2.0 & -- \\", text)
        self.assertIn(r"FedAvgM & CenFL & -- & -- & -- & -- \\", text)
        self.assertIn(r"$\alpha=0.5$", text)

    def test_cost_units_and_cenfl_jain_is_missing(self):
        self.run_main()
        text = self.text("tables", "cost.tex")
        self.assertIn(r"FedAvg & CenFL & 10.0 $\pm$ 1.0 & 12.3 $\pm$ 0.6 & 0.0 $\pm$ 0.0 & -- & -- \\",
                      text)
        self.assertIn(r"& HR & 20.0 $\pm$ 0.0 & 9.0 $\pm$ 0.5 & 4.0 $\pm$ 1.0 & -- & 0.93 $\pm$ 0.02 \\",
                      text)
        self.assertIn(r"$\alpha=0.5$ only", text)

    def test_paired_rows_are_alpha_01_and_05_only(self):
        self.run_main()
        text = self.text("tables", "paired.tex")
        self.assertIn(r"FedAvg & 0.1 & HR $-$ RR & $-$1.4 $\pm$ 0.3 & 2.0 $\pm$ 0.0 & "
                      r"0.02 $\pm$ 0.01 \\", text)
        self.assertIn(r"& 0.5 & HR $-$ RR & $-$3.4 $\pm$ 0.5 & 1.0 $\pm$ 0.0 & "
                      r"0.05 $\pm$ 0.01 \\", text)
        self.assertIn(r"& 0.1 & HR $-$ Lottery & -- & -- & -- \\", text)
        self.assertNotIn(r"& 10 &", text)
        self.assertNotIn(r"& 1 &", text)

    def test_faults_mean_sd_and_only_completed_runs(self):
        self.run_main()
        text = self.text("tables", "faults.tex")
        # The failed seed 33 (accuracy 0.10) must not enter the mean.
        self.assertIn(r"FedAvg & RR & 71.0 $\pm$ 1.4 & 4.0 $\pm$ 1.4 & 11.0 $\pm$ 1.4 \\",
                      text)
        self.assertIn(r"& HR & 75.0 & 2.0 & 9.0 \\", text)
        self.assertIn(r"FedAdam & RR & -- & -- & -- \\", text)

    def test_sweep_grid_and_baselines(self):
        self.run_main()
        text = self.text("tables", "sweep.tex")
        self.assertIn(r"HR & 0.25 & 3 & 0.85 $\pm$ 0.07 & 5.5 $\pm$ 0.7 \\", text)
        self.assertIn(r"HR & 0 & 1 & -- & -- \\", text)
        self.assertIn(r"RR & -- & -- & 0.60 & 4.0 \\", text)
        self.assertIn(r"Lottery & -- & -- & -- & -- \\", text)

    def test_numbers_define_valid_macros(self):
        self.run_main()
        macros = {}
        for line in self.text("numbers.tex").splitlines():
            if not line.strip() or line.startswith("%"):
                continue
            match = NEWCOMMAND.match(line)
            self.assertIsNotNone(match, line)
            macros[match.group(1)] = match.group(2)
        self.assertEqual(set(macros), {"accTradFashion", "accTradCifar", "accTradHar",
                                       "secDiffRRFashion", "secDiffRRCifar",
                                       "secDiffRRHar"})
        self.assertEqual(macros["accTradFashion"], "88.2")
        self.assertEqual(macros["accTradHar"], "91.5")
        self.assertEqual(macros["accTradCifar"], "--")
        # Mean of -3.4 (alpha 0.5) and -1.4 (alpha 0.1) for HR minus RR.
        self.assertEqual(macros["secDiffRRFashion"], "$-$2.4")
        self.assertEqual(macros["secDiffRRHar"], "--")

    def test_missing_optional_inputs_are_skipped_with_warnings(self):
        bare = self.results.parent / "bare"
        bare.mkdir()
        _write_csv(bare / "summary.csv", SUMMARY_FIELDS, _summary_rows())
        code, output = self.run_main(bare)
        self.assertEqual(code, 0)
        self.assertIn("warning", output)
        self.assertTrue((self.out / "tables" / "accuracy.tex").is_file())
        self.assertTrue((self.out / "tables" / "cost.tex").is_file())
        for name in ("paired.tex", "faults.tex", "sweep.tex"):
            self.assertFalse((self.out / "tables" / name).exists(), name)
        self.assertTrue((self.out / "numbers.tex").is_file())

    def test_missing_summary_is_an_error(self):
        empty = self.results.parent / "empty"
        empty.mkdir()
        code, output = self.run_main(empty)
        self.assertEqual(code, 2)
        self.assertIn("summary.csv", output)
        self.assertFalse(self.out.exists())


class FormattingTests(unittest.TestCase):
    def test_pm_mean_sd_missing_and_minus_sign(self):
        self.assertEqual(make_assets.pm(88.2, 0.5, 1), r"88.2 $\pm$ 0.5")
        self.assertEqual(make_assets.pm(-3.4, 0.5, 1), r"$-$3.4 $\pm$ 0.5")
        self.assertEqual(make_assets.pm(85.0, None, 1), "85.0")
        self.assertEqual(make_assets.pm(None, None, 1), "--")

    def test_pm_scales_bytes_to_mib(self):
        self.assertEqual(make_assets.pm(10485760.0, 1048576.0, 1, 1 / make_assets.MIB),
                         r"10.0 $\pm$ 1.0")

    def test_tex_escape_underscores_and_percent(self):
        self.assertEqual(make_assets.tex_escape("round_robin 50%"), r"round\_robin 50\%")


if __name__ == "__main__":
    unittest.main()
