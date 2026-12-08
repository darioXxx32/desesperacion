"""Sweep the HR policy parameters on the setting of the old trade-off script.

Usage:
    python -m experiments.hr_sweep [--out results] [--seeds N]

The setting is Fashion-MNIST with Dirichlet alpha 0.5, FedAvg, four clients and
20 rounds. HR is compared with round-robin and lottery on tuning seeds that do
not overlap the exam seeds 11, 22 and 33. The sweep writes ``hr_sweep.csv`` and
``hr_sweep.png`` below ``--out``.
"""
from __future__ import annotations

import argparse
import csv
import inspect
import json
import math
from pathlib import Path

from semifl.types import RunConfig

DATASET = "fashion"
ALPHA = 0.5
METHOD = "fedavg"
CLIENTS = 4
ROUNDS = 20
MAX_TRAIN = 12000
MARGINS = (0.0, 0.25, 1.0)
MAX_TURNS = (1, 3, 10)
BASELINES = ("round_robin", "lottery")
DEFAULT_SEEDS = 3
TUNING_SEED_STEP = 101
EXAM_SEEDS = (11, 22, 33)
RAW_DIR = "raw_hr_sweep"

FIELDS = (
    "run_id", "dataset", "method", "alpha", "policy", "hr_margin",
    "hr_max_turns", "seed", "status", "test_accuracy", "test_macro_f1",
    "test_loss", "val_best_accuracy", "rounds_committed", "rounds_skipped",
    "total_bytes", "bytes_per_round", "seconds_total", "seconds_comm",
    "jain", "handoffs",
)


def _number(value):
    if value is None or value == "" or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _csv_value(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        if not math.isfinite(value):
            return ""
        return format(value, ".12g")
    return str(value)


def mean_std(values) -> tuple[float | None, float | None]:
    """Mean and sample standard deviation (ddof=1); None when undefined."""
    numbers = [number for number in (_number(value) for value in values)
               if number is not None]
    if not numbers:
        return None, None
    mean = sum(numbers) / len(numbers)
    if len(numbers) < 2:
        return mean, None
    variance = sum((number - mean) ** 2 for number in numbers) / (len(numbers) - 1)
    return mean, math.sqrt(variance)


def write_csv(path, rows, fieldnames=FIELDS) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({name: _csv_value(row.get(name)) for name in fieldnames})


def tuning_seeds(count: int) -> tuple[int, ...]:
    """Tuning seeds separated from the exam seeds: 101, 202, 303, ..."""
    count = int(count)
    if count < 1:
        raise ValueError("--seeds must be at least 1")
    return tuple(TUNING_SEED_STEP * (index + 1) for index in range(count))


def _seeds_tuple(seeds) -> tuple[int, ...]:
    if isinstance(seeds, int) and not isinstance(seeds, bool):
        return tuning_seeds(seeds)
    return tuple(int(seed) for seed in seeds)


def sweep_configs(seeds) -> list[RunConfig]:
    """HR margin x turn combinations plus the two baselines, one run per seed."""
    seeds = _seeds_tuple(seeds)
    if any(seed in EXAM_SEEDS for seed in seeds):
        raise ValueError("tuning seeds must differ from 11, 22 and 33")
    configs: list[RunConfig] = []
    for margin in MARGINS:
        for turns in MAX_TURNS:
            for seed in seeds:
                configs.append(RunConfig(
                    dataset=DATASET, paradigm="semifl", method=METHOD,
                    policy="hysteresis", alpha=ALPHA, seed=seed,
                    clients=CLIENTS, rounds=ROUNDS, max_train=MAX_TRAIN,
                    hr_margin=margin, hr_max_turns=turns,
                ).validate())
    for policy in BASELINES:
        for seed in seeds:
            configs.append(RunConfig(
                dataset=DATASET, paradigm="semifl", method=METHOD,
                policy=policy, alpha=ALPHA, seed=seed, clients=CLIENTS,
                rounds=ROUNDS, max_train=MAX_TRAIN,
            ).validate())
    return configs


def run_id(config: RunConfig) -> str:
    """Stable, readable run id for one sweep run."""
    if config.policy == "hysteresis":
        margin = f"{float(config.hr_margin):g}"
        return (f"hr_sweep-{config.policy}-m{margin}"
                f"-t{config.hr_max_turns}-s{config.seed}")
    return f"hr_sweep-{config.policy}-s{config.seed}"


def _call_kwargs(fn, values) -> dict:
    """Keep only the keyword arguments the callable accepts."""
    try:
        parameters = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return dict(values)
    if any(parameter.kind == inspect.Parameter.VAR_KEYWORD
           for parameter in parameters.values()):
        return dict(values)
    return {name: value for name, value in values.items() if name in parameters}


def run(config, out_root="runs", emit=None, run_id=None, control=None):
    """Call the runner lazily so tests can replace this function."""
    from semifl.runner import run as runner_run
    values = {"out_root": out_root}
    if emit is not None:
        values["emit"] = emit
    if run_id is not None:
        values["run_id"] = run_id
    if control is not None:
        values["control"] = control
    return runner_run(config, **_call_kwargs(runner_run, values))


def _test_metric(summary: dict, key: str):
    block = summary.get("test")
    if isinstance(block, dict):
        value = _number(block.get(key))
        if value is not None:
            return value
    return _number(summary.get(f"test_{key}"))


def _read_summary(path) -> dict:
    try:
        summary = json.loads((Path(path) / "summary.json").read_text(
            encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return summary if isinstance(summary, dict) else {}


def _row(config: RunConfig, summary) -> dict:
    summary = summary if isinstance(summary, dict) else {}
    row = {
        "run_id": run_id(config),
        "dataset": config.dataset,
        "method": config.method,
        "alpha": config.alpha,
        "policy": config.policy,
        "hr_margin": config.hr_margin if config.policy == "hysteresis" else None,
        "hr_max_turns": config.hr_max_turns if config.policy == "hysteresis" else None,
        "seed": config.seed,
        "status": summary.get("status", ""),
        "test_accuracy": _test_metric(summary, "accuracy"),
        "test_macro_f1": _test_metric(summary, "macro_f1"),
        "test_loss": _test_metric(summary, "loss"),
        "val_best_accuracy": _number(summary.get("val_best_accuracy")),
        "rounds_committed": _number(summary.get("rounds_committed")),
        "rounds_skipped": _number(summary.get("rounds_skipped")),
        "total_bytes": _number(summary.get("total_bytes")),
        "bytes_per_round": _number(summary.get("bytes_per_round")),
        "seconds_total": _number(summary.get("seconds_total")),
        "seconds_comm": _number(summary.get("seconds_comm")),
        "jain": _number(summary.get("jain")),
        "handoffs": _number(summary.get("handoffs")),
    }
    return row


def run_sweep(configs: list[RunConfig], out_root) -> list[dict]:
    rows, total = [], len(configs)
    for index, config in enumerate(configs, start=1):
        key = run_id(config)
        kwargs = _call_kwargs(run, {"out_root": str(out_root), "run_id": key})
        summary = run(config, **kwargs)
        if not isinstance(summary, dict):
            summary = _read_summary(Path(out_root) / key)
        row = _row(config, summary)
        rows.append(row)
        print(f"[{index:>3}/{total}] {key} {row['status'] or 'unknown'}", flush=True)
    return rows


def _pyplot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "legend.fontsize": 8,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
    })
    return plt


def _style(ax) -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#D8DEE6")
    ax.tick_params(colors="#4A5568", labelsize=8, length=3)
    ax.grid(color="#D8DEE6", linestyle=(0, (3, 3)), linewidth=0.6)
    ax.set_axisbelow(True)


def _placeholder(text: str, path):
    plt = _pyplot()
    fig, ax = plt.subplots(figsize=(6.2, 3.6), layout="constrained")
    ax.axis("off")
    ax.text(0.5, 0.5, text, ha="center", va="center", color="#4A5568",
            fontsize=10)
    return _save(fig, path, plt)


def _save(fig, path, plt):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


MARGIN_STYLE = {
    0.0: ("#0072B2", "o"),
    0.25: ("#D55E00", "s"),
    1.0: ("#009E73", "^"),
}
BASELINE_STYLE = {
    "round_robin": ("#E69F00", "D", "Turno rotatorio"),
    "lottery": ("#CC79A7", "P", "Lotería"),
}


def _value(row: dict, key: str):
    return _number(row.get(key))


def _points(rows: list[dict], margin: float) -> list[tuple[float, float, float, float, int]]:
    """One (jain, seconds, xerr, yerr, turns) point per turn limit and margin."""
    members = [row for row in rows
               if row.get("policy") == "hysteresis"
               and _number(row.get("hr_margin")) == margin]
    points = []
    for turns in MAX_TURNS:
        selected = [row for row in members
                    if int(_number(row.get("hr_max_turns")) or 0) == turns]
        x, xstd = mean_std([_value(row, "jain") for row in selected])
        y, ystd = mean_std([_value(row, "seconds_comm") for row in selected])
        if x is None or y is None:
            continue
        points.append((x, y, xstd if xstd is not None else 0.0,
                       ystd if ystd is not None else 0.0, turns))
    return points


def make_figure(rows: list[dict], path) -> Path:
    """Jain index on x, communication seconds on y; one line per margin."""
    plt = _pyplot()
    fig, ax = plt.subplots(figsize=(6.6, 4.2), layout="constrained")
    drew = False
    for margin in MARGINS:
        points = _points(rows, margin)
        if not points:
            continue
        color, marker = MARGIN_STYLE.get(margin, ("#4A5568", "o"))
        xs = [point[0] for point in points]
        ys = [point[1] for point in points]
        ax.errorbar(xs, ys, xerr=[point[2] for point in points],
                    yerr=[point[3] for point in points], color=color,
                    marker=marker, markersize=6, linewidth=1.6, capsize=3,
                    elinewidth=0.8, label=f"HR · margen {margin:g}")
        for x, y, _xstd, _ystd, turns in points:
            ax.annotate(f"T={turns}", (x, y), textcoords="offset points",
                        xytext=(5, 5), fontsize=7, color=color)
        drew = True

    for policy in BASELINES:
        members = [row for row in rows if row.get("policy") == policy]
        x, xstd = mean_std([_value(row, "jain") for row in members])
        y, ystd = mean_std([_value(row, "seconds_comm") for row in members])
        if x is None or y is None:
            continue
        color, marker, label = BASELINE_STYLE[policy]
        ax.errorbar([x], [y], xerr=[xstd or 0.0], yerr=[ystd or 0.0],
                    color=color, marker=marker, markersize=7, linestyle="none",
                    capsize=3, elinewidth=0.8, label=f"{label} (media)")
        drew = True

    if not drew:
        plt.close(fig)
        return _placeholder("Sin datos del barrido de HR.", path)

    _style(ax)
    ax.set_xlabel("Índice de Jain del rol (1 = reparto igual)")
    ax.set_ylabel("Tiempo de comunicación (s)")
    ax.set_title("Compromiso de HR: reparto del rol frente a tiempo de comunicación",
                 loc="left", fontweight="bold")
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False, loc="best")
    return _save(fig, path, plt)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Sweep the HR policy parameters.")
    parser.add_argument("--out", default="results", help="output directory")
    parser.add_argument("--seeds", type=int, default=DEFAULT_SEEDS,
                        help="number of tuning seeds")
    args = parser.parse_args(argv)
    if args.seeds < 1:
        parser.error("--seeds must be at least 1")

    try:
        seeds = tuning_seeds(args.seeds)
        configs = sweep_configs(seeds)
    except ValueError as exc:
        parser.error(str(exc))

    out_dir = Path(args.out)
    rows = run_sweep(configs, out_dir / RAW_DIR)
    write_csv(out_dir / "hr_sweep.csv", rows)
    try:
        make_figure(rows, out_dir / "hr_sweep.png")
    except ImportError as exc:
        print(f"warning: figure skipped, matplotlib is not available ({exc})")
    print(f"HR sweep: {len(rows)} run(s) from {len(seeds)} seed(s)")
    print(f"Results written to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
