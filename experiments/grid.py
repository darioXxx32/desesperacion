"""Run the semifl experiment grid, one worker subprocess per configuration.

Usage:
    python -m experiments.grid --profile smoke|preliminary|full [--jobs N]
    python -m experiments.grid --profile full --list
    python -m experiments.grid --worker CONFIG.json --out results/raw

A worker is ``python -m experiments.grid --worker CONFIG.json --out DIR``: it
reads one RunConfig, pins torch to one thread and calls ``semifl.runner.run``
with ``run_id = config_key(config)``. The parent only schedules workers, so a
failing configuration never stops the rest.

The grid is resumable: a configuration whose ``summary.json`` says
``status == "completed"`` is skipped. Ctrl+C terminates the workers that are
still running and leaves every finished run directory untouched.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from collections import Counter, deque
from pathlib import Path

from semifl.types import DATASETS, METHODS, POLICIES, RunConfig

PROFILES = ("smoke", "preliminary", "full")
FULL_DATASETS = ("fashion", "cifar10", "har")
FULL_ALPHAS = (0.1, 0.5, 1.0, 10.0)
PRELIM_OTHER_ALPHAS = (0.1, 0.5)
SEEDS = (11, 22, 33)
DEFAULT_MAX_TRAIN = 12000
DEFAULT_ROUNDS = 20
SMOKE_ROUNDS = 3


def alpha_text(value) -> str:
    """Readable alpha: 10.0 -> '10', 0.5 -> '0.5'."""
    if value is None or value == "":
        return ""
    try:
        return f"{float(value):g}"
    except (TypeError, ValueError):
        return str(value)


def _field(config, name):
    if isinstance(config, dict):
        return config.get(name, "")
    return getattr(config, name, "")


def config_key(config) -> str:
    """Stable, readable run id for a configuration."""
    paradigm = str(_field(config, "paradigm"))
    dataset = str(_field(config, "dataset"))
    seed = _field(config, "seed")
    if paradigm == "traditional":
        return f"traditional-{dataset}-s{seed}"
    method = _field(config, "method")
    alpha = alpha_text(_field(config, "alpha"))
    if paradigm == "cenfl":
        return f"cenfl-{dataset}-{method}-a{alpha}-s{seed}"
    policy = _field(config, "policy")
    return f"semifl-{dataset}-{method}-{policy}-a{alpha}-s{seed}"


def _make(dataset, paradigm, method, policy, alpha, seed, rounds, max_train) -> RunConfig:
    return RunConfig(
        dataset=dataset, paradigm=paradigm, method=method, policy=policy,
        alpha=alpha, seed=seed, rounds=rounds, max_train=max_train,
    ).validate()


def profile_configs(profile: str, rounds: int | None = None,
                    max_train: int | None = None) -> list[RunConfig]:
    """Build the configurations of a profile, in a deterministic order.

    smoke: 8 synthetic runs (2 alphas, fedavg, cenfl + 3 policies), 3 rounds.
    preliminary: fashion with every alpha, method and policy; cifar10 and har
    with alpha 0.1/0.5 and fedavg/fedadam; 3 seeds; plus traditional.
    full: 3 datasets x 4 alphas x 3 methods x (cenfl + 3 policies) x 3 seeds,
    plus 9 traditional runs (441 in total).
    """
    if profile not in PROFILES:
        raise ValueError(f"unknown profile: {profile}")
    default_rounds = SMOKE_ROUNDS if profile == "smoke" else DEFAULT_ROUNDS
    rounds = default_rounds if rounds is None else int(rounds)
    max_train = DEFAULT_MAX_TRAIN if max_train is None else int(max_train)

    configs: list[RunConfig] = []
    if profile == "smoke":
        blocks = [("synthetic", (0.5, 0.1), ("fedavg",), SEEDS[:1])]
    elif profile == "preliminary":
        blocks = [("fashion", FULL_ALPHAS, METHODS, SEEDS)]
        blocks += [(name, PRELIM_OTHER_ALPHAS, ("fedavg", "fedadam"), SEEDS)
                   for name in ("cifar10", "har")]
    else:
        blocks = [(name, FULL_ALPHAS, METHODS, SEEDS) for name in FULL_DATASETS]

    for dataset, alphas, methods, seeds in blocks:
        for alpha in alphas:
            for method in methods:
                variants = [("cenfl", "round_robin")]
                variants += [("semifl", policy) for policy in POLICIES]
                for paradigm, policy in variants:
                    for seed in seeds:
                        configs.append(_make(dataset, paradigm, method, policy,
                                             alpha, seed, rounds, max_train))

    if profile != "smoke":
        for dataset in FULL_DATASETS:
            for seed in SEEDS:
                configs.append(_make(dataset, "traditional", "fedavg",
                                     "round_robin", 0.5, seed, rounds, max_train))
    return configs


def is_completed(out_root, key: str) -> bool:
    """True when ``<out>/<key>/summary.json`` reports a completed run."""
    path = Path(out_root) / key / "summary.json"
    try:
        summary = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return False
    return isinstance(summary, dict) and str(summary.get("status", "")).strip().lower() == "completed"


def split_completed(configs: list[RunConfig], out_root) -> tuple[list[RunConfig], list[RunConfig]]:
    """Return (pending, skipped) preserving the configuration order."""
    pending, skipped = [], []
    for config in configs:
        (skipped if is_completed(out_root, config_key(config)) else pending).append(config)
    return pending, skipped


def block_counts(configs: list[RunConfig]) -> dict[tuple[str, str], int]:
    """Count configurations per (dataset, paradigm) block."""
    return dict(Counter((config.dataset, config.paradigm) for config in configs))


def _block_order(item):
    (dataset, paradigm), _ = item
    dataset_order = {name: i for i, name in enumerate(DATASETS)}
    paradigm_order = {name: i for i, name in enumerate(("traditional", "cenfl", "semifl"))}
    return (dataset_order.get(dataset, len(dataset_order)),
            paradigm_order.get(paradigm, len(paradigm_order)), dataset, paradigm)


def print_list(configs: list[RunConfig], profile: str) -> None:
    """Print the number of configurations per block and in total."""
    print(f"{profile}: {len(configs)} configs")
    for (dataset, paradigm), count in sorted(block_counts(configs).items(), key=_block_order):
        print(f"  {dataset}/{paradigm}: {count}")
    by_paradigm = Counter(config.paradigm for config in configs)
    for paradigm in ("traditional", "cenfl", "semifl"):
        if by_paradigm.get(paradigm):
            print(f"  {paradigm}: {by_paradigm[paradigm]}")
    print(f"  total: {len(configs)}")


def format_duration(seconds: float) -> str:
    seconds = max(0, int(round(seconds)))
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def _log_tail(path: Path, limit: int = 8) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return " | ".join(lines[-limit:])[:800]


def _terminate(running: dict) -> None:
    procs = []
    for proc, entry in list(running.items()):
        procs.append(proc)
        try:
            proc.terminate()
        except OSError:
            pass
        entry["log"].close()
        running.pop(proc, None)
    for proc in procs:
        try:
            proc.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            try:
                proc.kill()
            except OSError:
                pass


def run_pending(configs: list[RunConfig], out_root, jobs: int = 1) -> list[tuple[str, str]]:
    """Run pending configurations in worker subprocesses; return failed (key, detail)."""
    out_root = Path(out_root).resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    total = len(configs)
    if total == 0:
        return []
    jobs = max(1, int(jobs))
    queue = deque(configs)
    running: dict[subprocess.Popen, dict] = {}
    failed: list[tuple[str, str]] = []
    done = 0
    started = time.monotonic()
    print(f"Running {total} config(s) with {jobs} worker(s)", flush=True)

    env = os.environ.copy()
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS"):
        env[name] = "1"
    repo_root = Path(__file__).resolve().parents[1]

    with tempfile.TemporaryDirectory(prefix="semifl-grid-") as tmp:
        tmp = Path(tmp)
        try:
            while queue or running:
                while queue and len(running) < jobs:
                    config = queue.popleft()
                    key = config_key(config)
                    config_path = tmp / f"{key}.json"
                    config_path.write_text(
                        json.dumps(config.to_dict(), ensure_ascii=False),
                        encoding="utf-8",
                    )
                    log_path = tmp / f"{key}.log"
                    log = open(log_path, "w", encoding="utf-8")
                    command = [sys.executable, "-m", "experiments.grid",
                               "--worker", str(config_path), "--out", str(out_root.resolve())]
                    proc = subprocess.Popen(command, cwd=str(repo_root), env=env,
                                            stdout=log, stderr=subprocess.STDOUT)
                    running[proc] = {"key": key, "log": log, "log_path": log_path,
                                     "started": time.monotonic()}

                finished = [proc for proc in running if proc.poll() is not None]
                for proc in finished:
                    entry = running.pop(proc)
                    entry["log"].close()
                    done += 1
                    key = entry["key"]
                    elapsed = time.monotonic() - entry["started"]
                    code = proc.returncode
                    detail = ""
                    if code == 0 and not is_completed(out_root, key):
                        try:
                            summary = json.loads(
                                (out_root / key / "summary.json").read_text(encoding="utf-8-sig"))
                            status = str(summary.get("status", "unknown"))
                        except (OSError, ValueError):
                            status = "missing summary"
                        code = 1
                        detail = f"status {status}"
                    if code == 0:
                        state = "ok"
                    else:
                        state = "FAIL"
                        failed.append((key, detail or (f"exit code {code}; "
                                                       + (_log_tail(entry["log_path"]) or "no output"))))
                    spent = time.monotonic() - started
                    eta = spent / done * (total - done) if done else 0.0
                    print(f"[{done:>4}/{total}] {state:4s} {key} "
                          f"({elapsed:.1f}s, ETA {format_duration(eta)})", flush=True)

                if running and not finished:
                    time.sleep(0.1)
        except KeyboardInterrupt:
            _terminate(running)
            raise
        finally:
            for entry in running.values():
                entry["log"].close()
    return failed


def worker_main(config_file, out_root) -> int:
    """Run one configuration. Kept import-light so tests can inject fakes."""
    import traceback

    try:
        import torch
        torch.set_num_threads(1)
        from semifl.runner import run

        data = json.loads(Path(config_file).read_text(encoding="utf-8-sig"))
        config = RunConfig.from_dict(data)
        destination = Path(out_root).resolve()
        destination.mkdir(parents=True, exist_ok=True)
        run(config, out_root=str(destination), run_id=config_key(config))
        return 0
    except Exception:
        traceback.print_exc()
        return 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run the semifl experiment grid.")
    parser.add_argument("--profile", choices=PROFILES, default="full")
    parser.add_argument("--jobs", type=int, default=1, help="worker subprocesses")
    parser.add_argument("--out", default="results/raw", help="raw results directory")
    parser.add_argument("--list", action="store_true", dest="list_only",
                        help="print the count per block and exit")
    parser.add_argument("--rounds", type=int, default=None, help="override every config")
    parser.add_argument("--max-train", type=int, default=None, help="override every config")
    parser.add_argument("--worker", default=None, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    if args.worker:
        return worker_main(args.worker, args.out)
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")
    try:
        configs = profile_configs(args.profile, rounds=args.rounds,
                                  max_train=args.max_train)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.list_only:
        print_list(configs, args.profile)
        return 0

    out_root = Path(args.out).resolve()
    pending, skipped = split_completed(configs, out_root)
    print(f"{args.profile}: {len(configs)} config(s), {len(skipped)} completed, "
          f"{len(pending)} pending", flush=True)
    if skipped:
        print(f"Skipping {len(skipped)} completed run(s) (resumable)", flush=True)
    if not pending:
        print("Nothing to do.")
        return 0

    try:
        failed = run_pending(pending, out_root, args.jobs)
    except KeyboardInterrupt:
        print("\nInterrupted: finished runs were kept; pending runs will resume next time.",
              flush=True)
        return 130

    if failed:
        print(f"\n{len(failed)} config(s) failed:", flush=True)
        for key, detail in failed:
            print(f"  {key}: {detail}", flush=True)
        return 1
    print("All configs completed.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
