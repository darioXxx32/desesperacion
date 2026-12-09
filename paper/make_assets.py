"""Build the LaTeX tables and headline macros of the MDPI article.

Usage:
    python -m paper.make_assets [--results results] [--out paper]
    python paper/make_assets.py [--results results] [--out paper]

The results folder holds summary.csv (required; written by experiments/analyze.py)
and, when present, paired.csv (analyze.py), hr_sweep.csv (hr_sweep.py) and
faults.csv (faults.py). An output whose input is missing is skipped with a
warning. Outputs: <out>/tables/{accuracy,cost,paired,faults,sweep}.tex and
<out>/numbers.tex.

Units are those of the source files: test accuracy is a fraction (analyze.py
shows it as a percentage), byte counts are bytes and times are modelled seconds.
Only the standard library and pandas are used.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import pandas as pd

MIB = 2 ** 20
MISSING = "--"

# Dataset ids as in semifl/types.py (DATASETS), with the article name and a
# letters-only suffix for macro names. The synthetic dataset is not in the article.
DATASETS = (
    ("fashion", "Fashion-MNIST", "Fashion"),
    ("cifar10", "CIFAR-10", "Cifar"),
    ("har", "UCI HAR", "Har"),
)
# Aggregation methods in table order: (id, label).
METHODS = (("fedavg", "FedAvg"), ("fedavgm", "FedAvgM"), ("fedadam", "FedAdam"))
METHOD_LABEL = dict(METHODS)
# Variant rows of the accuracy and cost tables: (label, paradigm, policy).
# CenFL has no selection policy.
VARIANTS = (("CenFL", "cenfl", ""), ("RR", "semifl", "round_robin"),
            ("Lottery", "semifl", "lottery"), ("Score", "semifl", "adaptive"), ("HR", "semifl", "hysteresis"))
ALPHAS = (10.0, 1.0, 0.5, 0.1)
COST_ALPHA = 0.5
PAIRED_ALPHAS = (0.1, 0.5)
# Contrasts in paired.csv: (id, label).
CONTRASTS = (("hysteresis-round_robin", "HR $-$ RR"),
             ("hysteresis-lottery", "HR $-$ Lottery"))
# Grids of experiments/faults.py and experiments/hr_sweep.py.
FAULT_METHODS = ("fedavg", "fedadam")
FAULT_POLICIES = (("round_robin", "RR"), ("lottery", "Lottery"), ("adaptive", "Score"), ("hysteresis", "HR"))
SWEEP_MARGINS = (0.0, 0.25, 1.0)
SWEEP_TURNS = (1, 3, 10)
SWEEP_BASELINES = (("round_robin", "RR"), ("lottery", "Lottery"))


# ---------------------------------------------------------------- cell parsing

def _clean(value) -> str:
    """A cell as stripped text; None and NaN (short CSV rows) become ''."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    return str(value).strip()


def _number(value) -> float | None:
    """A finite float from a cell, or None when it is blank or not numeric."""
    text = _clean(value)
    if not text:
        return None
    try:
        number = float(text)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def _alpha_key(value) -> str:
    """Alpha as analyze.py writes it ('10', '1', '0.5', '0.1'); '' when blank."""
    number = _number(value)
    return "" if number is None else f"{number:g}"


def _unfinished(row: dict) -> bool:
    """True for a run whose status is recorded and is not 'completed'."""
    status = _clean(row.get("status")).lower()
    return bool(status) and status != "completed"


def _column(rows: list[dict], key: str) -> list[float | None]:
    return [_number(row.get(key)) for row in rows]


def mean_std(values) -> tuple[float | None, float | None]:
    """Mean and sample standard deviation (ddof = 1) of the defined values."""
    numbers = [value for value in values if value is not None]
    if not numbers:
        return None, None
    mean = sum(numbers) / len(numbers)
    if len(numbers) < 2:
        return mean, None
    variance = sum((value - mean) ** 2 for value in numbers) / (len(numbers) - 1)
    return mean, math.sqrt(variance)


# ---------------------------------------------------------------- reading

def read_rows(path: Path) -> list[dict] | None:
    """Rows of a CSV as dicts of text cells; None (after a warning) if it is unusable."""
    path = Path(path)
    if not path.is_file():
        print(f"warning: {path} not found")
        return None
    try:
        frame = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    except (OSError, ValueError) as exc:
        print(f"warning: cannot read {path}: {exc}")
        return None
    frame.columns = [_clean(name) for name in frame.columns]
    return frame.to_dict("records")


def summary_index(rows: list[dict]) -> dict:
    """Map (dataset, paradigm, policy, method, alpha, metric) to (mean, std)."""
    index = {}
    for row in rows:
        key = (_clean(row.get("dataset")), _clean(row.get("paradigm")),
               _clean(row.get("policy")), _clean(row.get("method")),
               _alpha_key(row.get("alpha")), _clean(row.get("metric")))
        index[key] = (_number(row.get("mean")), _number(row.get("std")))
    return index


def stat(index: dict, dataset: str, paradigm: str, policy: str, method: str,
         alpha, metric: str) -> tuple[float | None, float | None]:
    """(mean, std) of one summary cell; (None, None) when the cell is absent."""
    return index.get((dataset, paradigm, policy, method, _alpha_key(alpha), metric),
                     (None, None))


def mean_over_cells(rows: list[dict], dataset: str, contrast: str, metric: str) -> float | None:
    """Mean of one paired column over the alphas and methods of a dataset."""
    values = [_number(row.get(metric)) for row in rows
              if _clean(row.get("dataset")) == dataset
              and _clean(row.get("contrast")) == contrast]
    mean, _ = mean_std(values)
    return mean


# ---------------------------------------------------------------- formatting

def _tex_sign(text: str) -> str:
    """Typeset a leading minus sign as a math minus."""
    return "$-$" + text[1:] if text.startswith("-") else text


def pm(mean, std, digits: int, scale: float = 1.0) -> str:
    """'mean $\\pm$ sd', scaled and rounded; the mean alone when sd is undefined."""
    if mean is None:
        return MISSING
    centre = _tex_sign(f"{mean * scale:.{digits}f}")
    if std is None:
        return centre
    return centre + " $\\pm$ " + f"{std * scale:.{digits}f}"


def pm_values(values, digits: int, scale: float = 1.0) -> str:
    """pm() applied to the mean and sample standard deviation of raw values."""
    mean, std = mean_std(values)
    return pm(mean, std, digits, scale)


def tex_escape(text: str) -> str:
    """Escape LaTeX special characters in free text such as names and captions."""
    replacements = {
        "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
        "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(char, char) for char in text)


def multicolumn(span: int, align: str, text: str) -> str:
    return f"\\multicolumn{{{span}}}{{{align}}}{{{text}}}"


def render_table(caption: str, label: str, colspec: str, header: list[str],
                 blocks: list[list[list[str]]]) -> str:
    """One table float. Plain \\hline rules: after the header and after each block."""
    lines = [
        r"\begin{table}[H]",
        rf"\caption{{{caption}}}",
        rf"\label{{{label}}}",
        r"\centering",
        r"\small",
        rf"\begin{{tabular}}{{{colspec}}}",
        r"\hline",
        " & ".join(header) + r" \\",
        r"\hline",
    ]
    for block in blocks:
        lines += [" & ".join(cells) + r" \\" for cells in block]
        lines.append(r"\hline")
    lines += [r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def write_text(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return path


# ---------------------------------------------------------------- tables

def accuracy_tex(index: dict) -> str:
    alpha_heads = [rf"$\alpha={alpha:g}$" for alpha in ALPHAS]
    tables = []
    for dataset, name, _ in DATASETS:
        mean, std = stat(index, dataset, "traditional", "", "", None, "test_accuracy")
        blocks = [[[multicolumn(2, "l", "Traditional"),
                    multicolumn(4, "c", pm(mean, std, 1, 100))]]]
        for method, method_label in METHODS:
            block = []
            for variant, paradigm, policy in VARIANTS:
                cells = [method_label if not block else "", variant]
                for alpha in ALPHAS:
                    mean, std = stat(index, dataset, paradigm, policy, method, alpha,
                                     "test_accuracy")
                    cells.append(pm(mean, std, 1, 100))
                block.append(cells)
            blocks.append(block)
        caption = (rf"Test accuracy (\%) on {tex_escape(name)} by aggregation method, selection "
                   r"variant and Dirichlet heterogeneity $\alpha$: mean $\pm$ sample standard "
                   r"deviation over seeds. The Traditional row has no $\alpha$ and is shown once "
                   r"per dataset. CenFL keeps the aggregator on a central server; RR, Lottery and "
                   r"HR (hysteresis rule) choose it among the clients.")
        tables.append(render_table(caption, f"tab:acc-{dataset}", "llcccc",
                                   ["Method", "Variant", *alpha_heads], blocks))
    return "\n".join(tables)


def cost_tex(index: dict) -> str:
    tables = []
    for dataset, name, _ in DATASETS:
        blocks = []
        for method, method_label in METHODS:
            block = []
            for variant, paradigm, policy in VARIANTS:
                cells = [method_label if not block else "", variant]
                mean, std = stat(index, dataset, paradigm, policy, method, COST_ALPHA,
                                 "total_bytes")
                cells.append(pm(mean, std, 1, 1 / MIB))
                mean, std = stat(index, dataset, paradigm, policy, method, COST_ALPHA,
                                 "seconds_total")
                cells.append(pm(mean, std, 1))
                mean, std = stat(index, dataset, paradigm, policy, method, COST_ALPHA,
                                 "handoffs")
                cells.append(pm(mean, std, 1))
                mean, std = stat(index, dataset, paradigm, policy, method, COST_ALPHA,
                                 "updates_per_mib")
                cells.append(pm(mean, std, 2))
                if paradigm == "cenfl":
                    cells.append(MISSING)
                else:
                    mean, std = stat(index, dataset, paradigm, policy, method, COST_ALPHA,
                                     "jain")
                    cells.append(pm(mean, std, 2))
                block.append(cells)
            blocks.append(block)
        caption = (rf"Communication cost on {tex_escape(name)} at $\alpha=0.5$ only (mean "
                   r"$\pm$ sample standard deviation over seeds). Traffic is the total bytes "
                   r"divided by $2^{20}$ (MiB); time is the modelled total run time; handoffs "
                   r"count the transfers of the aggregator role; VU/MiB is the number of accepted client "
                   r"updates per MiB of traffic; the Jain index measures how "
                   r"evenly that role is shared (1 = equal shares). CenFL has a fixed central "
                   r"server, so its Jain index is not defined and is shown as --.")
        tables.append(render_table(
            caption, f"tab:cost-{dataset}", "llccccc",
            ["Method", "Variant", "Traffic (MiB)", "Time (s)", "Handoffs", "VU/MiB",
             "Jain index"], blocks))
    return "\n".join(tables)


def _pair_pm(row: dict, metric: str, digits: int, scale: float = 1.0) -> str:
    return pm(_number(row.get(f"{metric}_mean")), _number(row.get(f"{metric}_std")),
              digits, scale)


def paired_tex(rows: list[dict]) -> str:
    index = {}
    for row in rows:
        key = (_clean(row.get("dataset")), _alpha_key(row.get("alpha")),
               _clean(row.get("method")), _clean(row.get("contrast")))
        index[key] = row
    tables = []
    for dataset, name, _ in DATASETS:
        blocks = []
        for method, method_label in METHODS:
            block = []
            for alpha in PAIRED_ALPHAS:
                for contrast, contrast_label in CONTRASTS:
                    row = index.get((dataset, _alpha_key(alpha), method, contrast), {})
                    block.append([
                        method_label if not block else "", f"{alpha:g}", contrast_label,
                        _pair_pm(row, "seconds_total", 1),
                        _pair_pm(row, "total_bytes", 1, 1 / MIB),
                        _pair_pm(row, "jain", 2),
                    ])
            blocks.append(block)
        caption = (rf"Paired differences between HR and the baselines on {tex_escape(name)} at "
                   r"$\alpha=0.1$ and $\alpha=0.5$: mean $\pm$ sample standard deviation of the "
                   r"per-seed differences (HR minus baseline). Negative time and traffic "
                   r"differences mean that HR is cheaper; positive Jain differences mean that HR "
                   r"shares the aggregator role more evenly.")
        tables.append(render_table(
            caption, f"tab:paired-{dataset}", "lclccc",
            ["Method", r"$\alpha$", "Contrast", r"$\Delta$ time (s)",
             r"$\Delta$ traffic (MiB)", r"$\Delta$ Jain"], blocks))
    return "\n".join(tables)


def faults_tex(rows: list[dict]) -> str:
    groups: dict[tuple[str, str], list[dict]] = {}
    for row in rows:
        if not _unfinished(row):
            key = (_clean(row.get("method")), _clean(row.get("policy")))
            groups.setdefault(key, []).append(row)
    blocks = []
    for method in FAULT_METHODS:
        block = []
        for policy, policy_label in FAULT_POLICIES:
            members = groups.get((method, policy), [])
            block.append([
                METHOD_LABEL[method] if not block else "", policy_label,
                pm_values(_column(members, "test_accuracy"), 1, 100),
                pm_values(_column(members, "handoffs"), 1),
                pm_values(_column(members, "seconds_total"), 1),
            ])
        blocks.append(block)
    caption = (r"Planned-fault runs on Fashion-MNIST at $\alpha=0.5$ with FedAvg and FedAdam: "
               r"client c1 goes down in round 5 during aggregation and returns in round 9. Mean "
               r"$\pm$ sample standard deviation over seeds; the modelled time is the total "
               r"simulated run time.")
    return render_table(caption, "tab:faults", "llccc",
                        ["Method", "Policy", r"Accuracy (\%)", "Handoffs",
                         "Modelled time (s)"], blocks)


def _sweep_cells(policy_label: str, members: list[dict], margin: str, turns: str) -> list[str]:
    return [policy_label, margin, turns,
            pm_values(_column(members, "jain"), 2),
            pm_values(_column(members, "seconds_comm"), 1)]


def sweep_tex(rows: list[dict]) -> str:
    groups: dict[tuple, list[dict]] = {}
    for row in rows:
        if _unfinished(row):
            continue
        policy = _clean(row.get("policy"))
        if policy == "hysteresis":
            key = (policy, _number(row.get("hr_margin")), _number(row.get("hr_max_turns")))
        else:
            key = (policy, None, None)
        groups.setdefault(key, []).append(row)

    blocks = []
    for margin in SWEEP_MARGINS:
        block = []
        for turns in SWEEP_TURNS:
            members = groups.get(("hysteresis", float(margin), float(turns)), [])
            block.append(_sweep_cells("HR", members, f"{margin:g}", f"{turns:d}"))
        blocks.append(block)
    blocks.append([_sweep_cells(label, groups.get((policy, None, None), []), MISSING, MISSING)
                   for policy, label in SWEEP_BASELINES])
    caption = (r"HR parameter sweep on Fashion-MNIST at $\alpha=0.5$ with FedAvg, on tuning "
               r"seeds that do not overlap the evaluation seeds (mean $\pm$ sample standard "
               r"deviation over seeds). $h$ is the hysteresis margin and $T$ the maximum number "
               r"of consecutive successful turns before the role moves; RR and Lottery are the "
               r"baselines. The Jain index measures how evenly the aggregator role is shared "
               r"(1 = equal shares); communication time is the modelled transfer time.")
    return render_table(caption, "tab:sweep", "lcccc",
                        ["Policy", r"Margin $h$", r"Max turns $T$", "Jain index",
                         "Communication time (s)"], blocks)


# ---------------------------------------------------------------- macros

def numbers_tex(index: dict, paired_rows: list[dict]) -> str:
    lines = [
        "% Headline numbers for the text, generated by the paper asset script.",
        "% accTrad: traditional test accuracy in percent.",
        "% secDiffRR: mean over alphas and methods of the HR-minus-RR difference in",
        "% modelled total seconds.",
    ]
    for dataset, _, suffix in DATASETS:
        mean, _ = stat(index, dataset, "traditional", "", "", None, "test_accuracy")
        value = MISSING if mean is None else f"{mean * 100:.1f}"
        lines.append(rf"\newcommand{{\accTrad{suffix}}}{{{value}}}")
    for dataset, _, suffix in DATASETS:
        diff = mean_over_cells(paired_rows, dataset, "hysteresis-round_robin",
                               "seconds_total_mean")
        value = MISSING if diff is None else _tex_sign(f"{diff:+.1f}")
        lines.append(rf"\newcommand{{\secDiffRR{suffix}}}{{{value}}}")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- entry point

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Build the LaTeX tables and headline macros of the article.")
    parser.add_argument("--results", default="results",
                        help="folder with the experiment CSV files")
    parser.add_argument("--out", default="paper",
                        help="output folder; tables are written to <out>/tables")
    args = parser.parse_args(argv)

    results = Path(args.results)
    out = Path(args.out)
    summary = read_rows(results / "summary.csv")
    if summary is None:
        print("error: summary.csv is required; nothing was written")
        return 2
    paired = read_rows(results / "paired.csv")
    sweep = read_rows(results / "hr_sweep.csv")
    faults = read_rows(results / "faults.csv")

    tables = out / "tables"
    index = summary_index(summary)
    written = [
        write_text(tables / "accuracy.tex", accuracy_tex(index)),
        write_text(tables / "cost.tex", cost_tex(index)),
    ]
    if paired is None:
        print("warning: skipped tables/paired.tex (no paired.csv)")
    else:
        written.append(write_text(tables / "paired.tex", paired_tex(paired)))
    if faults is None:
        print("warning: skipped tables/faults.tex (no faults.csv)")
    else:
        written.append(write_text(tables / "faults.tex", faults_tex(faults)))
    if sweep is None:
        print("warning: skipped tables/sweep.tex (no hr_sweep.csv)")
    else:
        written.append(write_text(tables / "sweep.tex", sweep_tex(sweep)))
    if paired is None:
        print("warning: numbers.tex has no HR-minus-RR differences (no paired.csv)")
    written.append(write_text(out / "numbers.tex", numbers_tex(index, paired or [])))

    for path in written:
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
