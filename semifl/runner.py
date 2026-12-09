"""Build and run one experiment into <out_root>/<run_id>/ (contracts/semifl.md, runner)."""
from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import json
import os
import threading
import time
from datetime import datetime
from functools import partial
from pathlib import Path

import numpy as np
import torch

from semifl.aggregators import make_aggregator
from semifl.data import dirichlet_partition, load_dataset, partition_stats
from semifl.engine import Engine
from semifl.models import init_weights
from semifl.network import SimNetwork
from semifl.node import LocalNode, NodeCore
from semifl.policies import make_policy
from cryptography.fernet import Fernet

from semifl.hub import active as active_hub
from semifl.tcp import TcpCluster, client_ids
from semifl.training import evaluate, local_seed, train_local, train_traditional
from semifl.types import SERVER_ID, RunConfig, RunStopped

def _dumps(data, indent=None) -> str:
    return json.dumps(data, ensure_ascii=False, indent=indent, default=lambda value: value.tolist())

def _write_json(path: Path, data) -> None:
    tmp = path.with_name(path.name + ".tmp")  # OneDrive may lock the target: a PermissionError is retried
    tmp.write_text(_dumps(data, indent=2) + "\n", encoding="utf-8")
    for _ in range(19):
        try:
            return os.replace(tmp, path)
        except PermissionError:
            time.sleep(0.25)
    return os.replace(tmp, path)

def _csv_row(event: dict) -> dict:
    row = {}
    for key, value in event.items():
        for name, leaf in (value.items() if isinstance(value, dict) else [(None, value)]):
            row[key if name is None else f"{key}_{name}"] = _dumps(leaf) if isinstance(leaf, list) else leaf
    return row

class RunControl:
    def __init__(self):
        self.stopped, self._lock, self._engine, self._pending = False, threading.Lock(), None, []

    def stop(self) -> None:
        with self._lock:
            self.stopped, engine = True, self._engine
        if engine is not None:
            engine.stop()

    def set_client(self, client_id: str, alive: bool) -> None:
        with self._lock:
            if self._engine is None:
                self._pending.append((str(client_id), bool(alive)))
                return
        self._engine.request_alive(str(client_id), bool(alive))

    def bind(self, engine) -> None:
        with self._lock:
            self._engine, pending, self._pending, stopped = engine, self._pending, [], self.stopped
        for client_id, alive in pending:
            engine.request_alive(client_id, alive)
        if stopped:
            engine.stop()

def _empty_summary(config: RunConfig, status: str) -> dict:
    return {"status": status, "config": config.to_dict(), "test": None, "val_best_accuracy": None,
            "rounds_committed": 0, "rounds_skipped": 0, "total_bytes": 0, "bytes_per_round": 0.0,
            "bytes": {"down": 0, "up": 0, "state": 0, "wasted": 0}, "seconds_total": 0.0, "seconds_comm": 0.0,
            "handoffs": 0, "failovers": 0, "counts": {}, "jain": None, "model_bytes": 0, "state_bytes": 0,
            "partition": None, "wall_seconds": 0.0,
            "time_kind": "modelled" if config.runtime == "sim" or config.paradigm == "traditional" else "measured"}

class _Run:
    def __init__(self, config: RunConfig, run_dir: Path, emit, control: RunControl):
        self.config, self.run_dir, self.control = config, run_dir, control
        self.handle = open(run_dir / "events.jsonl", "w", encoding="utf-8", newline="\n")
        self.user_emit, self.lock, self.seq, self.rounds = emit or (lambda event: None), threading.Lock(), 0, []
        self.errored = self.finished = False
        self.partition, self.started = None, time.monotonic()

    def emit(self, event: dict) -> None:
        with self.lock:
            if self.finished:
                return  # run_finished is the last line
            item = dict(event)
            item["type"] = item.get("type") or item.pop("event", "")  # train_traditional names events "event"
            self.seq += 1
            item.update(seq=self.seq, t=item.get("t", time.time()))
            print(_dumps(item), file=self.handle, flush=True)
            if item["type"] == "round_committed":
                self.rounds.append(_csv_row(item))
            self.errored = self.errored or item["type"] == "run_error"
            self.finished = self.finished or item["type"] == "run_finished"
        with contextlib.suppress(Exception):  # a listener that raises must not break the run
            self.user_emit(item)

    def execute(self) -> dict:
        cfg = self.config
        if self.control.stopped:
            return _empty_summary(cfg, "stopped")
        if os.environ.get("SEMIFL_THREADS"):
            torch.set_num_threads(int(os.environ["SEMIFL_THREADS"]))
        bundle = load_dataset(cfg.dataset, seed=cfg.seed, max_train=cfg.max_train)
        if cfg.paradigm == "traditional":
            return train_traditional(bundle, cfg, self.emit, lambda: self.control.stopped)
        parts = dirichlet_partition(bundle.y_train, cfg.clients, cfg.alpha, cfg.seed)
        self.partition = partition_stats(bundle.y_train, parts, bundle.num_classes)
        aggregator = make_aggregator(cfg)
        info = [{"id": f"c{i + 1}", "n_samples": len(p),
                 "class_counts": np.bincount(bundle.y_train[p], minlength=bundle.num_classes).tolist()}
                for i, p in enumerate(parts)]
        if cfg.paradigm == "cenfl":  # the CenFL server holds no data
            info.append({"id": SERVER_ID, "n_samples": 0, "class_counts": [0] * bundle.num_classes})
        if cfg.runtime != "tcp":
            nodes = self._sim_nodes(bundle, parts, aggregator)
            return self._engine(bundle, aggregator, nodes, SimNetwork(list(nodes), cfg.seed),
                                lambda cid, up: nodes[cid].set_alive(up), info)
        nodes_dir = self.run_dir / "nodes"
        hub, key = active_hub(), Fernet.generate_key()
        binding = hub.bind(cfg, key, client_ids(cfg)) if hub is not None else None
        try:
            with TcpCluster(cfg, nodes_dir, key=key, addresses=binding.addresses if binding else None,
                            controls=binding) as cluster:
                return self._engine(bundle, aggregator, cluster.nodes, None,
                                    lambda cid, up: cluster.restart(cid) if up else cluster.kill(cid), info)
        finally:
            if binding is not None:
                binding.close()
            (nodes_dir / "secret.key").unlink(missing_ok=True)

    def _sim_nodes(self, bundle, parts, aggregator) -> dict:
        cfg, nodes = self.config, {}
        for index, part in enumerate(parts):
            cid = f"c{index + 1}"

            def train(weights, rnd, cid=cid, X=bundle.X_train[part], y=bundle.y_train[part]):
                seed = local_seed(cfg.seed, rnd, cid)  # defaults bind this client's data; seed as in tcp.build_core
                return train_local(weights, X, y, cfg, seed, bundle.input_shape, bundle.num_classes)
            core = NodeCore(client_id=cid, n_samples=len(part), train_fn=train, aggregator=aggregator)
            nodes[cid] = LocalNode(core)
        if cfg.paradigm == "cenfl":  # the server holds no data
            core = NodeCore(client_id=SERVER_ID, n_samples=0, train_fn=None, aggregator=aggregator)
            nodes[SERVER_ID] = LocalNode(core)
        return nodes

    def _engine(self, bundle, aggregator, nodes, timing, set_alive, info) -> dict:
        cfg, shape, classes = self.config, bundle.input_shape, bundle.num_classes
        ev = partial(evaluate, input_shape=shape, num_classes=classes)
        engine = Engine(config=cfg, nodes=nodes, aggregator=aggregator, policy=make_policy(cfg), timing=timing,
                        evaluate_val=partial(ev, X=bundle.X_val, y=bundle.y_val),
                        evaluate_test=partial(ev, X=bundle.X_test, y=bundle.y_test),
                        init_weights=lambda: init_weights(shape, classes, cfg.seed),
                        emit=self.emit, set_alive=set_alive, clients_info=info)
        self.control.bind(engine)
        return engine.run()

    def finish(self, summary: dict) -> dict:
        summary.update(partition=self.partition, wall_seconds=time.monotonic() - self.started)
        if not self.finished:  # the engine and train_traditional send their own run_finished
            self.emit({"type": "run_finished", "status": summary["status"], "summary": summary})
        fields = list(dict.fromkeys(key for row in self.rounds for key in row))
        with open(self.run_dir / "rounds.csv", "w", encoding="utf-8", newline="") as handle:
            if fields:
                writer = csv.DictWriter(handle, fieldnames=fields, restval="")
                writer.writeheader()
                writer.writerows(self.rounds)
        _write_json(self.run_dir / "summary.json", summary)
        return summary

def run(config, out_root="runs", emit=None, run_id=None, control=None) -> dict:
    config = RunConfig.from_dict(config) if isinstance(config, dict) else config.validate()
    digest = hashlib.sha256(_dumps(config.to_dict()).encode("utf-8")).hexdigest()[:8]
    run_dir = Path(out_root) / (run_id or f"{datetime.now():%Y%m%d-%H%M%S}_{config.paradigm}_{config.dataset}_{digest}")
    run_dir.mkdir(parents=True, exist_ok=True)
    _write_json(run_dir / "config.json", config.to_dict())
    job = _Run(config, run_dir, emit, control if control is not None else RunControl())
    try:
        try:
            return job.finish(job.execute())
        except RunStopped:  # train_traditional stops by raising it
            return job.finish({**_empty_summary(config, "stopped"), "rounds_committed": len(job.rounds)})
        except Exception as exc:
            if not job.errored:
                job.emit({"type": "run_error", "message": str(exc)})
            summary = {**_empty_summary(config, "error"), "error": str(exc), "rounds_committed": len(job.rounds)}
            job.finish(summary)
            raise
    finally:
        job.handle.close()

def parse_set(values) -> dict:
    result = {}
    for item in values:
        key, sep, text = item.partition("=")
        if not sep or not key.strip():
            raise ValueError(f"expected KEY=VALUE, got {item!r}")
        try:
            result[key.strip()] = json.loads(text)
        except ValueError:
            result[key.strip()] = text
    return result

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run one semifl experiment.")
    parser.add_argument("--set", dest="settings", action="append", default=[], metavar="KEY=VALUE")
    parser.add_argument("--out", default="runs")
    parser.add_argument("--run-id")
    args = parser.parse_args(argv)
    summary = run(RunConfig.from_dict(parse_set(args.settings)), out_root=args.out, run_id=args.run_id)
    print(_dumps(summary, indent=2), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
