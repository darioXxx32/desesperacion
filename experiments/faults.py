"""Run the planned-fault experiment in the simulated runtime.

Usage:
    python -m experiments.faults [--out results] [--seeds 11,22,33]

Fashion-MNIST with Dirichlet alpha 0.5, FedAvg and FedAdam, the three selection
policies and 20 rounds. Client c1 goes down in round 5 (phase ``aggregate``) and
comes back in round 9 (phase ``start``). The script writes ``faults.csv`` with
one row per run and ``faults.md`` with the mean +- sample sd per method and
policy.
"""
from __future__ import annotations

import argparse
import csv
import inspect
import json
import math
from pathlib import Path

from semifl.types import Fault, POLICIES, RunConfig

DATASET = "fashion"
ALPHA = 0.5
CLIENTS = 4
ROUNDS = 20
MAX_TRAIN = 12000
METHODS = ("fedavg", "fedadam")
DEFAULT_SEEDS = (11, 22, 33)
FAULT_CLIENT = "c1"
FAULT_DOWN_ROUND = 5
FAULT_UP_ROUND = 9
RAW_DIR = "raw_faults"

FIELDS = (
    "run_id", "dataset", "method", "policy", "alpha", "seed", "status",
    "test_accuracy", "test_macro_f1", "test_loss", "val_best_accuracy",
    "rounds_committed", "rounds_skipped", "total_bytes", "bytes_per_round",
    "seconds_total", "seconds_comm", "jain", "handoffs", "failovers",
    "state_lost", "client_lost", "client_down", "client_up", "recoveries",
)

RECOVERY_EVENTS = ("failover", "state_lost", "client_lost", "client_down",
                   "client_up")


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


def parse_seeds(value) -> tuple[int, ...]:
    """Parse a comma-separated seed list such as ``11,22,33``."""
    if isinstance(value, (list, tuple)):
        return tuple(int(seed) for seed in value)
    seeds = []
    for part in str(value).split(","):
        text = part.strip()
        if not text:
            continue
        seeds.append(int(text))
    if not seeds:
        raise ValueError("the seed list is empty")
    return tuple(seeds)


def fault_schedule() -> list[Fault]:
    """c1 goes down at round 5 (aggregate) and returns at round 9 (start)."""
    return [
        Fault(round=FAULT_DOWN_ROUND, client=FAULT_CLIENT, action="down",
              phase="aggregate"),
        Fault(round=FAULT_UP_ROUND, client=FAULT_CLIENT, action="up",
              phase="start"),
    ]


def faults_configs(seeds) -> list[RunConfig]:
    """One simulated configuration per method, policy and seed."""
    if isinstance(seeds, str):
        seeds = parse_seeds(seeds)
    elif isinstance(seeds, int) and not isinstance(seeds, bool):
        seeds = (seeds,)
    seeds = tuple(int(seed) for seed in seeds)
    configs: list[RunConfig] = []
    for method in METHODS:
        for policy in POLICIES:
            for seed in seeds:
                configs.append(RunConfig(
                    dataset=DATASET, paradigm="semifl", method=method,
                    policy=policy, alpha=ALPHA, seed=seed, clients=CLIENTS,
                    rounds=ROUNDS, max_train=MAX_TRAIN, runtime="sim",
                    faults=fault_schedule(),
                ).validate())
    return configs


def run_id(config: RunConfig) -> str:
    return f"faults-{config.method}-{config.policy}-s{config.seed}"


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


def _event_counts(events) -> dict[str, int]:
    counts = {name: 0 for name in RECOVERY_EVENTS}
    for event in events or ():
        kind = str(event.get("type", ""))
        if kind in counts:
            counts[kind] += 1
    return counts


def _row(config: RunConfig, summary, events) -> dict:
    summary = summary if isinstance(summary, dict) else {}
    events = _event_counts(events)
    failovers = _number(summary.get("failovers"))
    failovers = events["failover"] if failovers is None else int(failovers)
    row = {
        "run_id": run_id(config),
        "dataset": config.dataset,
        "method": config.method,
        "policy": config.policy,
        "alpha": config.alpha,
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
        "failovers": failovers,
        "state_lost": events["state_lost"],
        "client_lost": events["client_lost"],
        "client_down": events["client_down"],
        "client_up": events["client_up"],
        "recoveries": int(failovers) + events["state_lost"],
    }
    return row


def _read_summary(path) -> dict:
    try:
        summary = json.loads((Path(path) / "summary.json").read_text(
            encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return summary if isinstance(summary, dict) else {}


def _read_events(path) -> list[dict]:
    path = Path(path)
    if not path.is_file():
        return []
    events = []
    try:
        with open(path, "r", encoding="utf-8-sig") as handle:
            for line in handle:
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if isinstance(event, dict):
                    events.append(event)
    except OSError:
        return []
    return events


def run_faults(configs: list[RunConfig], out_root) -> list[dict]:
    rows, total = [], len(configs)
    for index, config in enumerate(configs, start=1):
        key = run_id(config)
        events = []
        kwargs = _call_kwargs(run, {
            "out_root": str(out_root), "run_id": key, "emit": events.append,
        })
        summary = run(config, **kwargs)
        if not isinstance(summary, dict):
            summary = _read_summary(Path(out_root) / key)
        if not events:
            events = _read_events(Path(out_root) / key / "events.jsonl")
        row = _row(config, summary, events)
        rows.append(row)
        print(f"[{index:>3}/{total}] {key} {row['status'] or 'unknown'}",
              flush=True)
    return rows


def _format_pct(mean, std) -> str:
    if mean is None:
        return "—"
    if std is None:
        return f"{mean * 100:.2f} %"
    return f"{mean * 100:.2f} ± {std * 100:.2f} %"


def _format_number(mean, std, digits: int = 2, unit: str = "") -> str:
    if mean is None:
        return "—"
    text = f"{mean:.{digits}f}"
    if std is not None:
        text += f" ± {std:.{digits}f}"
    if unit:
        text += f" {unit}"
    return text


def write_markdown(path, rows: list[dict]) -> None:
    lines = [
        "# Fallos programados",
        "",
        "Fashion-MNIST, α = 0,5, 20 rondas. El cliente c1 cae en la ronda 5 "
        "(fase `aggregate`) y vuelve en la ronda 9 (fase `start`).",
        "",
        "Media ± desviación típica muestral (ddof = 1) entre semillas.",
        "",
        "| Método | Política | Precisión de prueba | F1 macro | "
        "Tiempo de comunicación (s) | Traspasos | Conmutaciones | "
        "Recuperaciones | n |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    groups: dict[tuple[str, str], list[dict]] = {}
    for row in rows:
        groups.setdefault((row["method"], row["policy"]), []).append(row)
    if not groups:
        lines += ["", "No hay ejecuciones completas.", ""]
    for (method, policy), members in groups.items():
        accuracy = mean_std([row.get("test_accuracy") for row in members])
        f1 = mean_std([row.get("test_macro_f1") for row in members])
        seconds = mean_std([row.get("seconds_comm") for row in members])
        handoffs = mean_std([row.get("handoffs") for row in members])
        failovers = mean_std([row.get("failovers") for row in members])
        recoveries = mean_std([row.get("recoveries") for row in members])
        lines.append(
            f"| {method} | {policy} | {_format_pct(*accuracy)} | "
            f"{_format_pct(*f1)} | {_format_number(*seconds)} | "
            f"{_format_number(*handoffs)} | {_format_number(*failovers)} | "
            f"{_format_number(*recoveries)} | {len(members)} |")
    lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run the planned-fault experiment.")
    parser.add_argument("--out", default="results", help="output directory")
    parser.add_argument("--seeds", type=parse_seeds, default=DEFAULT_SEEDS,
                        help="comma-separated seeds")
    args = parser.parse_args(argv)

    seeds = parse_seeds(args.seeds)
    configs = faults_configs(seeds)
    out_dir = Path(args.out)
    rows = run_faults(configs, out_dir / RAW_DIR)
    write_csv(out_dir / "faults.csv", rows)
    write_markdown(out_dir / "faults.md", rows)
    print(f"Faults: {len(rows)} run(s) from {len(seeds)} seed(s)")
    print(f"Results written to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
