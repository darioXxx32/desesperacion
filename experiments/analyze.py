"""Aggregate a raw grid directory into tables and figures.

Reads ``<raw>/*/summary.json``, ``config.json`` and ``rounds.csv``. Runs whose
summary is not ``completed`` are listed and skipped. Grouping keys are dataset,
paradigm, policy (blank unless semifl), method and alpha (blank for traditional;
method too). Missing measurements stay missing everywhere: they are never
turned into zeros.

Outputs, in --out: runs.csv, summary.csv, paired.csv, summary.md and six PNG
figures drawn with matplotlib's Agg backend, Spanish labels, Okabe-Ito colours
and 150 dpi.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

from semifl.types import DATASETS, METHODS, POLICIES

GROUP_FIELDS = ("dataset", "paradigm", "policy", "method", "alpha")
METRICS = (
    ("test_accuracy", "Precisión de prueba", "pct"),
    ("test_macro_f1", "F1 macro", "pct"),
    ("test_loss", "Pérdida de prueba", "loss"),
    ("total_bytes", "Bytes totales", "bytes"),
    ("bytes_per_round", "Bytes por ronda", "bytes"),
    ("state_bytes", "Bytes de estado", "bytes"),
    ("seconds_total", "Tiempo total (s)", "seconds"),
    ("seconds_comm", "Tiempo de comunicación (s)", "seconds"),
    ("handoffs", "Traspasos", "count"),
    ("updates_per_mib", "Aportes válidos por MiB", "ratio"),
    ("jain", "Índice de Jain", "jain"),
    ("rounds_to_90", "Rondas hasta el 90 %", "rounds"),
)
METRIC_KIND = {name: kind for name, _, kind in METRICS}
METRIC_LABEL = {name: label for name, label, _ in METRICS}

RUN_FIELDS = (
    "run_id", "dataset", "paradigm", "policy", "method", "alpha", "seed",
    "status", "test_accuracy", "test_macro_f1", "test_loss", "total_bytes",
    "bytes_per_round", "state_bytes", "seconds_total", "seconds_comm",
    "handoffs", "updates_per_mib", "jain", "rounds_to_90",
)
SUMMARY_FIELDS = ("dataset", "paradigm", "policy", "method", "alpha",
                  "metric", "mean", "std", "n")
PAIRED_FIELDS = (
    "dataset", "alpha", "method", "contrast", "n", "seeds",
    "total_bytes_mean", "total_bytes_std",
    "seconds_total_mean", "seconds_total_std",
    "jain_mean", "jain_std",
)

DATASET_LABELS = {"fashion": "Fashion-MNIST", "cifar10": "CIFAR-10",
                  "har": "HAR", "synthetic": "Sintético"}
VARIANTS = ("round_robin", "lottery", "hysteresis", "adaptive", "cenfl", "traditional")
VARIANT_LABELS = {"round_robin": "Turno rotatorio", "lottery": "Lotería",
                  "hysteresis": "HR (histéresis)", "adaptive": "Score adaptativo", "cenfl": "CenFL (servidor)",
                  "traditional": "Tradicional"}
# Okabe-Ito, colour-blind safe; one colour per policy/paradigm.
VARIANT_COLORS = {"round_robin": "#E69F00", "lottery": "#CC79A7",
                  "hysteresis": "#009E73", "adaptive": "#D55E00", "cenfl": "#0072B2",
                  "traditional": "#000000"}
VARIANT_MARKERS = {"round_robin": "o", "lottery": "^", "hysteresis": "v", "adaptive": "P",
                   "cenfl": "s", "traditional": "D"}
OKABE = ("#0072B2", "#D55E00", "#009E73", "#CC79A7",
         "#E69F00", "#56B4E9", "#000000")
INK = "#2D3748"
MUTED = "#4A5568"
GRID = "#D8DEE6"


def _number(value):
    if value is None or value == "" or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _integer(value):
    number = _number(value)
    return None if number is None else int(number)


def _text(value) -> str:
    return "" if value is None else str(value).strip()


def alpha_text(value) -> str:
    if value is None or value == "":
        return ""
    try:
        return f"{float(value):g}"
    except (TypeError, ValueError):
        return str(value)


def _alpha_sort(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return -1.0


def mean_std(values) -> tuple[float | None, float | None]:
    """Mean and sample standard deviation (ddof=1); None when undefined."""
    numbers = []
    for value in values:
        number = _number(value)
        if number is not None:
            numbers.append(number)
    if not numbers:
        return None, None
    mean = sum(numbers) / len(numbers)
    if len(numbers) < 2:
        return mean, None
    variance = sum((number - mean) ** 2 for number in numbers) / (len(numbers) - 1)
    return mean, math.sqrt(variance)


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


def write_csv(path, rows, fieldnames) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({name: _csv_value(row.get(name)) for name in fieldnames})


def _load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def read_curve(path) -> list[tuple[float, float]]:
    """Read (round, validation accuracy) from rounds.csv, tolerating names."""
    path = Path(path)
    if not path.is_file():
        return []
    try:
        with open(path, "r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            names = {(name or "").strip().lstrip("\ufeff").lower(): name
                     for name in reader.fieldnames or []}
            round_name = next((names[key] for key in
                               ("round", "ronda", "episode", "epoch", "época", "epoca")
                               if key in names), None)
            value_name = next((names[key] for key in
                               ("val_accuracy", "val_acc", "accuracy",
                                "val.accuracy", "validation_accuracy")
                               if key in names), None)
            if value_name is None:
                return []
            curve = []
            for index, row in enumerate(reader, start=1):
                accuracy = _number(row.get(value_name))
                if accuracy is None:
                    continue
                round_value = _number(row.get(round_name)) if round_name else index
                if round_value is None:
                    round_value = index
                curve.append((round_value, accuracy))
    except (OSError, csv.Error, ValueError):
        return []
    curve.sort(key=lambda item: item[0])
    return curve


def _test_metric(summary: dict, key: str):
    block = summary.get("test")
    if isinstance(block, dict):
        value = _number(block.get(key))
        if value is not None:
            return value
    return _number(summary.get(f"test_{key}"))


def _updates_per_mib(run_dir: Path, summary: dict):
    """Accepted updates per MiB of traffic (AV/MiB). Older runs lack `updates_ok`: it is
    recounted from the participants of their round_committed events. None for traditional."""
    if summary.get("updates_per_mib") is not None:
        return _number(summary.get("updates_per_mib"))
    total = _number(summary.get("total_bytes"))
    if not total:
        return None
    updates = 0
    try:
        with open(run_dir / "events.jsonl", encoding="utf-8") as handle:
            for line in handle:
                if '"round_committed"' in line:
                    updates += len(json.loads(line).get("participants") or [])
    except (OSError, ValueError):
        return None
    return updates * 2**20 / total if updates else None


def read_run(run_dir) -> tuple[dict | None, str]:
    """Return (run, "") or (None, reason) when the run cannot be used."""
    run_dir = Path(run_dir)
    summary_path = run_dir / "summary.json"
    if not summary_path.is_file():
        return None, "missing summary.json"
    try:
        summary = _load_json(summary_path)
    except (OSError, ValueError):
        return None, "invalid summary.json"
    if not isinstance(summary, dict):
        return None, "invalid summary.json"
    status = str(summary.get("status", "")).strip().lower()
    if status != "completed":
        return None, f"status {status or 'unknown'}"

    config = {}
    config_path = run_dir / "config.json"
    if config_path.is_file():
        try:
            loaded = _load_json(config_path)
        except (OSError, ValueError):
            loaded = None
        if isinstance(loaded, dict):
            config.update(loaded)
    elif not isinstance(summary.get("config"), dict):
        return None, "missing config.json"
    summary_config = summary.get("config")
    if isinstance(summary_config, dict):
        for key, value in summary_config.items():
            config.setdefault(key, value)

    dataset = _text(config.get("dataset"))
    paradigm = _text(config.get("paradigm"))
    if not dataset or not paradigm:
        return None, "missing dataset or paradigm"
    policy = _text(config.get("policy")) if paradigm == "semifl" else ""
    method = "" if paradigm == "traditional" else _text(config.get("method"))
    alpha = None if paradigm == "traditional" else _number(config.get("alpha"))
    seed = _integer(config.get("seed"))

    curve = read_curve(run_dir / "rounds.csv")
    val_best = _number(summary.get("val_best_accuracy"))
    if val_best is None and curve:
        val_best = max(value for _, value in curve)

    byte_block = summary.get("bytes") if isinstance(summary.get("bytes"), dict) else {}
    state_bytes = _number(summary.get("state_bytes"))
    if state_bytes is None:
        state_bytes = _number(byte_block.get("state"))
    handoff_bytes = _number(byte_block.get("state"))
    if handoff_bytes is None:
        handoff_bytes = state_bytes

    run = {
        "run_id": run_dir.name,
        "dataset": dataset,
        "paradigm": paradigm,
        "policy": policy,
        "method": method,
        "alpha": alpha,
        "seed": seed,
        "status": status,
        "test_accuracy": _test_metric(summary, "accuracy"),
        "test_macro_f1": _test_metric(summary, "macro_f1"),
        "test_loss": _test_metric(summary, "loss"),
        "total_bytes": _number(summary.get("total_bytes")),
        "bytes_per_round": _number(summary.get("bytes_per_round")),
        "state_bytes": state_bytes,
        "handoff_bytes": handoff_bytes,
        "seconds_total": _number(summary.get("seconds_total")),
        "seconds_comm": _number(summary.get("seconds_comm")),
        "handoffs": _number(summary.get("handoffs")),
        "updates_per_mib": _updates_per_mib(run_dir, summary),
        "jain": _number(summary.get("jain")),
        "rounds_to_90": None,
        "val_best_accuracy": val_best,
        "curve": curve,
        "partition": summary.get("partition") if isinstance(summary.get("partition"), dict) else None,
        "bytes_down": _number(byte_block.get("down")),
        "bytes_up": _number(byte_block.get("up")),
        "bytes_wasted": _number(byte_block.get("wasted")),
    }
    return run, ""


def load_runs(raw_dir) -> tuple[list[dict], list[tuple[str, str]]]:
    """Read every completed run below raw_dir; return (runs, skipped)."""
    raw_dir = Path(raw_dir)
    runs, skipped = [], []
    if not raw_dir.is_dir():
        return runs, skipped
    for run_dir in sorted(raw_dir.iterdir()):
        if not run_dir.is_dir():
            continue
        run, reason = read_run(run_dir)
        if run is None:
            skipped.append((run_dir.name, reason))
        else:
            runs.append(run)
    return runs, skipped


def rounds_to_threshold(curve, threshold: float | None):
    if threshold is None:
        return None
    for round_value, accuracy in sorted(curve, key=lambda item: item[0]):
        if accuracy >= threshold - 1e-12:
            return round_value
    return None


def apply_rounds_to_90(runs: list[dict]) -> dict[str, float]:
    """Set rounds_to_90 on every run; return the traditional target per dataset."""
    per_dataset: dict[str, list[float]] = {}
    for run in runs:
        if run["paradigm"] == "traditional" and run["val_best_accuracy"] is not None:
            per_dataset.setdefault(run["dataset"], []).append(run["val_best_accuracy"])
    targets = {}
    for dataset, values in per_dataset.items():
        target, _ = mean_std(values)
        if target is not None:
            targets[dataset] = target
    for run in runs:
        run["rounds_to_90"] = None
        target = targets.get(run["dataset"])
        if target is None:
            continue
        run["rounds_to_90"] = rounds_to_threshold(run["curve"], 0.9 * target)
    return targets


def _run_fields(run: dict) -> dict:
    return {
        "dataset": run["dataset"],
        "paradigm": run["paradigm"],
        "policy": run["policy"] if run["paradigm"] == "semifl" else "",
        "method": "" if run["paradigm"] == "traditional" else run["method"],
        "alpha": "" if run["paradigm"] == "traditional" else alpha_text(run["alpha"]),
    }


def _order(values, value) -> int:
    return values.index(value) if value in values else len(values)


def _group_sort_key(fields: dict):
    return (
        _order(DATASETS, fields["dataset"]),
        _order(("traditional", "cenfl", "semifl"), fields["paradigm"]),
        _order(("",) + POLICIES, fields["policy"]),
        _order(("",) + METHODS, fields["method"]),
        _alpha_sort(fields["alpha"]),
        fields["dataset"], fields["paradigm"], fields["policy"],
        fields["method"], fields["alpha"],
    )


def build_summary(runs: list[dict]) -> list[dict]:
    """One row per cell and metric; missing metrics stay blank with n = 0."""
    groups: dict[tuple, list[dict]] = {}
    for run in runs:
        fields = _run_fields(run)
        key = tuple(fields[name] for name in GROUP_FIELDS)
        groups.setdefault(key, []).append(run)

    rows = []
    for key in sorted(groups, key=lambda item: _group_sort_key(dict(zip(GROUP_FIELDS, item)))):
        fields = dict(zip(GROUP_FIELDS, key))
        members = groups[key]
        for metric, _, _ in METRICS:
            values = [run.get(metric) for run in members if run.get(metric) is not None]
            mean, std = mean_std(values)
            rows.append({**fields, "metric": metric, "mean": mean,
                         "std": std, "n": len(values)})
    return rows


def build_runs_rows(runs: list[dict]) -> list[dict]:
    rows = []
    for run in runs:
        row = {**run}
        row["alpha"] = _run_fields(run)["alpha"]
        row["method"] = _run_fields(run)["method"]
        row["policy"] = _run_fields(run)["policy"]
        rows.append(row)
    return rows


def build_paired(runs: list[dict]) -> list[dict]:
    """Paired policy differences (hysteresis minus baseline) per seed, then mean/std."""
    index = {}
    for run in runs:
        if run["paradigm"] != "semifl" or run["seed"] is None:
            continue
        if run["policy"] not in ("hysteresis", "round_robin", "lottery"):
            continue
        key = (run["dataset"], alpha_text(run["alpha"]), run["method"],
               run["policy"], run["seed"])
        index.setdefault(key, run)

    groups = {(dataset, alpha, method)
              for dataset, alpha, method, policy, _ in index if policy == "hysteresis"}
    rows = []
    for dataset, alpha, method in sorted(groups,
                                          key=lambda item: (_order(DATASETS, item[0]),
                                                            _alpha_sort(item[1]),
                                                            _order(METHODS, item[2]), item)):
        hysteresis = {seed: index[(dataset, alpha, method, "hysteresis", seed)]
                      for seed in {key[4] for key in index
                                   if key[:4] == (dataset, alpha, method, "hysteresis")}}
        for baseline in ("round_robin", "lottery"):
            seeds = sorted(seed for seed in hysteresis
                           if (dataset, alpha, method, baseline, seed) in index)
            if not seeds:
                continue
            row = {"dataset": dataset, "alpha": alpha, "method": method,
                   "contrast": f"hysteresis-{baseline}", "n": len(seeds),
                   "seeds": ";".join(str(seed) for seed in seeds)}
            for metric in ("total_bytes", "seconds_total", "jain"):
                differences = []
                for seed in seeds:
                    left = hysteresis[seed].get(metric)
                    right = index[(dataset, alpha, method, baseline, seed)].get(metric)
                    if left is not None and right is not None:
                        differences.append(left - right)
                mean, std = mean_std(differences)
                row[f"{metric}_mean"] = mean
                row[f"{metric}_std"] = std
            rows.append(row)
    return rows


def _format_value(metric: str, value) -> str:
    if value is None:
        return "—"
    kind = METRIC_KIND.get(metric, "count")
    if kind == "pct":
        return f"{value * 100:.2f} %"
    if kind == "loss":
        return f"{value:.4f}"
    if kind == "bytes":
        return f"{value:,.0f}"
    if kind == "seconds":
        return f"{value:.2f}"
    if kind == "ratio":
        return f"{value:.2f}"
    if kind == "jain":
        return f"{value:.4f}"
    if kind == "rounds":
        return f"{value:.2f}"
    return f"{value:.2f}"


def write_summary_md(path, summary_rows: list[dict],
                     skipped: list[tuple[str, str]]) -> None:
    lines = [
        "# Resultados de los experimentos",
        "",
        "Desviación típica muestral (ddof = 1). Las celdas con n < 3 se marcan.",
        "",
    ]
    sections: dict[str, list[dict]] = {}
    for row in summary_rows:
        sections.setdefault(row["dataset"], []).append(row)
    if not sections:
        lines += ["No hay ejecuciones completas.", ""]
    for dataset, rows in sections.items():
        label = DATASET_LABELS.get(dataset, dataset)
        heading = f"## {dataset}" if label == dataset else f"## {dataset} · {label}"
        lines += [heading, "",
                  "| Paradigma | Política | Método | α | Métrica | Media | Desv. típ. | n |",
                  "|---|---|---|---|---|---|---|---|"]
        for row in rows:
            n = int(row["n"])
            n_label = f"{n} (n < 3)" if n < 3 else str(n)
            lines.append(
                f"| {row['paradigm']} | {row['policy'] or '—'} | "
                f"{row['method'] or '—'} | {row['alpha'] or '—'} | "
                f"{METRIC_LABEL.get(row['metric'], row['metric'])} | "
                f"{_format_value(row['metric'], row['mean'])} | "
                f"{_format_value(row['metric'], row['std'])} | {n_label} |")
        lines.append("")
    lines += ["## Ejecuciones omitidas", ""]
    if skipped:
        lines += [f"- {run_id}: {reason}" for run_id, reason in skipped]
    else:
        lines.append("Ninguno.")
    lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")


METHOD_STYLE = {
    "fedavg": ("FedAvg", "#0072B2", "o"),
    "fedavgm": ("FedAvgM", "#D55E00", "s"),
    "fedadam": ("FedAdam", "#009E73", "^"),
}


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
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8, length=3)
    ax.grid(axis="y", color=GRID, linestyle=(0, (3, 3)), linewidth=0.6)
    ax.set_axisbelow(True)


def _dataset_label(dataset: str) -> str:
    return DATASET_LABELS.get(dataset, dataset)


def _variant(run: dict) -> str:
    if run["paradigm"] == "semifl":
        return run["policy"] or "semifl"
    if run["paradigm"] == "cenfl":
        return "cenfl"
    if run["paradigm"] == "traditional":
        return "traditional"
    return run["paradigm"]


def _variants_present(runs: list[dict]) -> list[str]:
    present = {_variant(run) for run in runs}
    ordered = [name for name in VARIANTS if name in present]
    return ordered + sorted(present - set(ordered))


def _variant_label(variant: str) -> str:
    return VARIANT_LABELS.get(variant, variant)


def _variant_style(variant: str, index: int):
    color = VARIANT_COLORS.get(variant, OKABE[index % len(OKABE)])
    marker = VARIANT_MARKERS.get(variant, ("o", "s", "^", "D", "v")[index % 5])
    return color, marker


def _present_datasets(runs: list[dict]) -> list[str]:
    present = {run["dataset"] for run in runs}
    ordered = [name for name in DATASETS if name in present]
    return ordered + sorted(present - set(ordered))


def _save(fig, out_dir, name: str) -> Path:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / name
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    _pyplot().close(fig)
    return path


def _placeholder(text: str, out_dir, name: str) -> Path:
    plt = _pyplot()
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    ax.axis("off")
    ax.text(0.5, 0.5, text, ha="center", va="center", color=MUTED, fontsize=10)
    return _save(fig, out_dir, name)


def _methods_present(runs: list[dict]) -> list[str]:
    present = {run["method"] for run in runs if run["method"]}
    ordered = [name for name in METHOD_STYLE if name in present]
    return ordered + sorted(present - set(ordered))


def _method_style(method: str):
    return METHOD_STYLE.get(method, (method, MUTED, "o"))


def _seed_means(runs: list[dict], value) -> list[float]:
    """One value per seed: mean over the cells, so that n is the number of seeds."""
    by_seed: dict = {}
    for run in runs:
        if value(run) is not None:
            by_seed.setdefault(run["seed"], []).append(value(run))
    return [sum(items) / len(items) for items in by_seed.values()]


def _errors(stats) -> list[float]:
    return [std if std is not None else 0.0 for _, std in stats]


def _row_of_axes(count: int):
    return _pyplot().subplots(1, count, figsize=(5.2 * count, 4.0), squeeze=False,
                              layout="constrained")


def _figure_quality(runs: list[dict], out_dir) -> Path:
    datasets = _present_datasets(runs)
    if not datasets:
        return _placeholder("Sin datos de calidad.", out_dir, "quality_vs_alpha.png")
    fig, axes = _row_of_axes(len(datasets))
    for ax, dataset in zip(axes[0], datasets):
        subset = [run for run in runs if run["dataset"] == dataset]
        federated = [run for run in subset if run["paradigm"] != "traditional"
                     and run["alpha"] is not None and run["test_accuracy"] is not None]
        mean, _ = mean_std([run["test_accuracy"] for run in subset
                            if run["paradigm"] == "traditional"])
        if mean is not None:
            ax.axhline(mean, color=INK, linestyle=(0, (5, 3)), linewidth=1.4,
                       label="Tradicional")
        alphas = sorted({run["alpha"] for run in federated})
        methods = _methods_present(federated)
        for index, method in enumerate(methods):
            label, color, marker = _method_style(method)
            xs, stats = [], []
            for position, alpha in enumerate(alphas):
                values = _seed_means([run for run in federated if run["method"] == method
                                      and run["alpha"] == alpha],
                                     lambda run: run["test_accuracy"])
                if values:
                    xs.append(position + 0.1 * (index - (len(methods) - 1) / 2))
                    stats.append(mean_std(values))
            if xs:
                ax.errorbar(xs, [item for item, _ in stats], yerr=_errors(stats),
                            color=color, marker=marker, markersize=5, linewidth=1.6,
                            capsize=3, elinewidth=0.8, label=label)
        _style(ax)
        ax.set_title(_dataset_label(dataset), loc="left", fontweight="bold")
        ax.set_xlabel("α (Dirichlet)")
        ax.set_ylabel("Precisión de prueba")
        ax.set_xticks(range(len(alphas)))
        ax.set_xticklabels([alpha_text(value) for value in alphas])
        ax.set_xlim(-0.4, max(len(alphas) - 0.6, 0.4))
        if ax.get_legend_handles_labels()[0]:
            ax.legend(frameon=False, loc="best")
        else:
            ax.text(0.5, 0.5, "Sin datos", transform=ax.transAxes,
                    ha="center", va="center", color=MUTED)
    fig.suptitle("Calidad frente a α por método (promedio de los sistemas; media ± "
                 "desv. típ. entre semillas)", x=0.01, ha="left", fontweight="bold")
    return _save(fig, out_dir, "quality_vs_alpha.png")


def _figure_curves(runs: list[dict], out_dir) -> Path:
    datasets = [name for name in _present_datasets(runs)
                if any(run["dataset"] == name and run["curve"] for run in runs)]
    if not datasets:
        return _placeholder("Sin curvas de validación.", out_dir, "curves.png")
    fig, axes = _row_of_axes(len(datasets))
    for ax, dataset in zip(axes[0], datasets):
        subset = [run for run in runs if run["dataset"] == dataset and run["curve"]]
        federated = [run for run in subset if run["paradigm"] != "traditional"
                     and run["alpha"] is not None]
        alpha = min((run["alpha"] for run in federated), default=None)
        groups = [("Tradicional", INK, "D",
                   [run for run in subset if run["paradigm"] == "traditional"])]
        groups += [(*_method_style(method),
                    [run for run in federated if run["method"] == method
                     and run["alpha"] == alpha]) for method in _methods_present(federated)]
        for label, color, marker, members in groups:
            xs = sorted({x for run in members for x, _ in run["curve"]})
            if not xs:
                continue
            stats = [mean_std(_seed_means(
                members, lambda run, x=x: dict(run["curve"]).get(x))) for x in xs]
            means = [mean for mean, _ in stats]
            errors = _errors(stats)
            ax.plot(xs, means, color=color, marker=marker, markersize=3, linewidth=1.5,
                    label=label)
            ax.fill_between(xs, [m - e for m, e in zip(means, errors)],
                            [m + e for m, e in zip(means, errors)],
                            color=color, alpha=0.14, linewidth=0)
        _style(ax)
        title = _dataset_label(dataset)
        if alpha is not None:
            title += f" · α = {alpha_text(alpha)}"
        ax.set_title(title, loc="left", fontweight="bold")
        ax.set_xlabel("Ronda (época en el modo tradicional)")
        ax.set_ylabel("Precisión de validación")
        ax.locator_params(axis="x", integer=True)
        ax.legend(frameon=False, loc="best")
    fig.suptitle("Curvas de validación en la mayor heterogeneidad (media ± desv. típ. "
                 "entre semillas)", x=0.01, ha="left", fontweight="bold")
    return _save(fig, out_dir, "curves.png")


def _payload(run: dict):
    total = run["total_bytes"]
    handoff = run["handoff_bytes"]
    if total is None or handoff is None:
        return None
    return total - handoff, handoff


def _grouped_bars(ax, runs: list[dict], lower, upper=None) -> None:
    """Bars grouped by method, one per system. Error bars: std of the total over seeds."""
    from matplotlib.patches import Patch
    methods = _methods_present(runs)
    variants = _variants_present(runs)
    width = 0.8 / max(len(variants), 1)
    handles = []
    for index, variant in enumerate(variants):
        color, _ = _variant_style(variant, index)
        handles.append(Patch(facecolor=color, label=_variant_label(variant)))
        for group, method in enumerate(methods):
            members = [run for run in runs
                       if _variant(run) == variant and run["method"] == method]
            total, spread = mean_std(_seed_means(members, lower))
            if total is None:
                continue
            x = group + (index - (len(variants) - 1) / 2) * width
            ax.bar(x, total, width=width * 0.92, color=color)
            if upper is not None:
                base = total
                total, spread = mean_std(_seed_means(
                    members, lambda run: None if lower(run) is None
                    else lower(run) + upper(run)))
                ax.bar(x, total - base, bottom=base, width=width * 0.92, color=color,
                       alpha=0.45, edgecolor="white", linewidth=0, hatch="///")
            ax.errorbar(x, total, yerr=spread or 0.0, fmt="none", ecolor=INK, capsize=2,
                        elinewidth=0.8)
    ax.set_xticks(range(len(methods)))
    ax.set_xticklabels([_method_style(method)[0] for method in methods])
    if upper is not None:
        handles.append(Patch(facecolor="#DDDDDD", edgecolor=MUTED, hatch="///",
                             label="Traspaso del rol"))
    ax.set_ylim(0, ax.get_ylim()[1] * 1.32)
    ax.legend(handles=handles, frameon=False, fontsize=7, loc="upper left", ncols=2)


def _bar_figure(runs, out_dir, name, title, ylabel, empty, lower, upper=None) -> Path:
    runs = [run for run in runs if run["paradigm"] != "traditional" and run["method"]]
    datasets = [dataset for dataset in _present_datasets(runs)
                if any(run["dataset"] == dataset and lower(run) is not None for run in runs)]
    if not datasets:
        return _placeholder(empty, out_dir, name)
    fig, axes = _row_of_axes(len(datasets))
    for ax, dataset in zip(axes[0], datasets):
        _grouped_bars(ax, [run for run in runs if run["dataset"] == dataset], lower, upper)
        _style(ax)
        ax.set_title(_dataset_label(dataset), loc="left", fontweight="bold")
        ax.set_ylabel(ylabel)
    fig.suptitle(title, x=0.01, ha="left", fontweight="bold")
    return _save(fig, out_dir, name)


def _figure_payload(runs: list[dict], out_dir) -> Path:
    def part(index):
        return lambda run: None if _payload(run) is None else _payload(run)[index] / 2**20
    return _bar_figure(runs, out_dir, "payload.png",
                       "Carga transmitida por método: modelo y traspaso del rol "
                       "(media ± desv. típ. entre semillas)",
                       "MiB por ejecución", "Sin datos de bytes.", part(0), part(1))


def _figure_time(runs: list[dict], out_dir) -> Path:
    return _bar_figure(runs, out_dir, "time_per_policy.png",
                       "Tiempo de comunicación por método "
                       "(media ± desv. típ. entre semillas)",
                       "Segundos por ejecución", "Sin datos de tiempo.",
                       lambda run: run["seconds_comm"])


def _figure_jain(runs: list[dict], out_dir) -> Path:
    runs = [run for run in runs if run["paradigm"] == "semifl" and run["jain"] is not None]
    return _bar_figure(runs, out_dir, "jain.png",
                       "Índice de Jain del rol de agregador (1 = reparto igual)",
                       "Índice de Jain",
                       "Sin datos de Jain (no aplica a CenFL ni al modo tradicional).",
                       lambda run: run["jain"])


def _figure_partitions(runs: list[dict], out_dir) -> Path:
    partitions = [run for run in runs if isinstance(run["partition"], dict)
                  and run["partition"].get("counts")]
    if not partitions:
        return _placeholder("Sin datos de partición.", out_dir, "partitions.png")
    datasets = _present_datasets(partitions)
    alphas = sorted({alpha_text(run["alpha"]) for run in partitions},
                    key=_alpha_sort)
    plt = _pyplot()
    fig, axes = plt.subplots(len(datasets), len(alphas),
                             figsize=(3.4 * len(alphas), 2.4 * len(datasets)),
                             squeeze=False, layout="constrained")
    for row, dataset in enumerate(datasets):
        for column, alpha in enumerate(alphas):
            ax = axes[row][column]
            candidates = [run for run in partitions
                          if run["dataset"] == dataset and alpha_text(run["alpha"]) == alpha]
            if not candidates:
                ax.axis("off")
                continue
            chosen = min(candidates, key=lambda run: (run["seed"] != 11,
                                                      run["seed"] if run["seed"] is not None else 0))
            counts = chosen["partition"]["counts"]
            matrix = [[_number(value) or 0.0 for value in line] for line in counts]
            if not matrix or not matrix[0]:
                ax.axis("off")
                continue
            ax.imshow(matrix, cmap="Blues", aspect="auto")
            peak = max(max(line) for line in matrix)
            cells = len(matrix) * (len(matrix[0]) if matrix else 0)
            if cells <= 60:
                for y, line in enumerate(matrix):
                    for x, value in enumerate(line):
                        ax.text(x, y, f"{value:.0f}", ha="center", va="center",
                                fontsize=7,
                                color="white" if value > 0.55 * peak else INK)
            ax.set_yticks(range(len(matrix)))
            ax.set_yticklabels([f"c{i + 1}" for i in range(len(matrix))], fontsize=7)
            ax.set_xticks(range(len(matrix[0]) if matrix else 0))
            ax.tick_params(axis="x", labelsize=7)
            ax.set_title(f"{_dataset_label(dataset)} · α={alpha or '—'}",
                         fontsize=8, loc="left")
            ax.set_xlabel("Clase", fontsize=8)
            ax.set_ylabel("Cliente", fontsize=8)
    fig.suptitle("Particiones Dirichlet por cliente y clase (semilla 11)",
                 x=0.01, ha="left", fontweight="bold")
    return _save(fig, out_dir, "partitions.png")


def make_figures(runs: list[dict], out_dir) -> list[Path]:
    return [
        _figure_quality(runs, out_dir),
        _figure_curves(runs, out_dir),
        _figure_payload(runs, out_dir),
        _figure_time(runs, out_dir),
        _figure_jain(runs, out_dir),
        _figure_partitions(runs, out_dir),
    ]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Aggregate a semifl grid directory.")
    parser.add_argument("--raw", default="results/raw", help="raw runs directory")
    parser.add_argument("--out", default="results", help="output directory")
    args = parser.parse_args(argv)

    raw_dir = Path(args.raw)
    out_dir = Path(args.out)
    if not raw_dir.is_dir():
        print(f"error: raw directory not found: {raw_dir}")
        return 2
    runs, skipped = load_runs(raw_dir)
    apply_rounds_to_90(runs)
    out_dir.mkdir(parents=True, exist_ok=True)

    runs_rows = build_runs_rows(runs)
    summary_rows = build_summary(runs)
    paired_rows = build_paired(runs)
    write_csv(out_dir / "runs.csv", runs_rows, RUN_FIELDS)
    write_csv(out_dir / "summary.csv", summary_rows, SUMMARY_FIELDS)
    write_csv(out_dir / "paired.csv", paired_rows, PAIRED_FIELDS)
    write_summary_md(out_dir / "summary.md", summary_rows, skipped)
    try:
        make_figures(runs, out_dir)
    except ImportError as exc:
        print(f"warning: figures skipped, matplotlib is not available ({exc})")

    print(f"{len(runs)} completed run(s), {len(skipped)} skipped")
    for run_id, reason in skipped:
        print(f"  skipped {run_id}: {reason}")
    print(f"Results written to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
