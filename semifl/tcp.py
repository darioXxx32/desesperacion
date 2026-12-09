"""Real node process and the TCP handle the panel uses (contract: semifl/tcp).

Node:  python -m semifl.tcp --client-id c1 --config FILE --port P [--host 127.0.0.1] [--key FILE]
  Builds its own shard from the config and answers one request per connection on
  common.protocol (Fernet when --key is given; a non-loopback --host requires --key).
  HANDOFF and TRAIN make the node dial its peer, so weights move node to node and the
  panel never relays them. A node exits when its stdin reaches EOF, which is how it learns
  that its parent died: start it with stdin open.

Panel: RemoteNode implements NodeHandle over TCP; TcpCluster spawns nodes on loopback.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
import socket
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import IO

import numpy as np
from cryptography.fernet import Fernet

from common.protocol import Connection, connect, from_socket, load_key, make_listener
from semifl.types import (
    SERVER_ID, CommitReport, GlobalState, NodeUnavailable, Resources, RunConfig, Telemetry,
    TrainReport, Update, Weights, state_bytes, weights_bytes,
)

LOOPBACK = "127.0.0.1"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RPC_TIMEOUT_S = 60.0     # per connection: dial, send and reply
START_TIMEOUT_S = 60.0   # TcpCluster waits this long for each node to answer PING
DEFAULT_MBPS = 10.0      # bandwidth estimate before the first measured transfer
EWMA_NEWEST = 0.5        # weight of the newest measured transfer


def client_ids(config: RunConfig) -> list[str]:
    return [f"c{i + 1}" for i in range(config.clients)]


def node_ids(config: RunConfig) -> list[str]:
    """Every node of the run: the clients, plus `server` for CenFL (it holds no data)."""
    return client_ids(config) + ([SERVER_ID] if config.paradigm == "cenfl" else [])


def is_loopback(host: str) -> bool:
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def ewma_mbps(current: float, nbytes: int, seconds: float) -> float:
    """Blend one measured transfer rate into the running estimate. Empty or instant moves are ignored."""
    if nbytes <= 0 or seconds <= 0:
        return current
    measured = nbytes * 8 / (seconds * 1e6)
    return EWMA_NEWEST * measured + (1 - EWMA_NEWEST) * current


def _weights(obj) -> Weights:
    if not isinstance(obj, dict) or not all(isinstance(a, np.ndarray) for a in obj.values()):
        raise ValueError("weights must map names to float32 arrays")
    return {str(name): array for name, array in obj.items()}


def _state_to_wire(state: GlobalState) -> dict:
    return {"version": int(state.version), "weights": state.weights, "opt_state": state.opt_state}


def _state_from_wire(obj) -> GlobalState:
    return GlobalState(
        version=int(obj["version"]),
        weights=_weights(obj["weights"]),
        opt_state={str(name): _weights(value) for name, value in obj.get("opt_state", {}).items()},
    )


def _exchange(host: str, port: int, key: bytes | None, timeout_s: float, msg: dict) -> dict:
    """One request and one reply on a fresh connection. Any failure raises."""
    conn = connect(host, port, key, timeout_s)
    try:
        conn.sock.settimeout(timeout_s)
        conn.send(msg)
        return conn.recv()
    finally:
        conn.close()


class _PeerUnavailable(Exception):
    """A peer this node dialled did not answer; the reply names it."""

    def __init__(self, peer_id: str, detail: str):
        super().__init__(detail)
        self.peer_id = peer_id


class NodeServer:
    """Serves one node's RPCs around `core` (semifl.node.NodeCore, or anything with its methods).

    Core calls are serialized by a lock that is never held while dialling a peer.
    """

    def __init__(self, client_id: str, core, key: bytes | None = None, timeout_s: float = RPC_TIMEOUT_S):
        self.client_id = client_id
        self.core = core
        self.key = key
        self.timeout_s = timeout_s
        self.bandwidth_mbps = DEFAULT_MBPS
        self.commit_seconds: float | None = None  # last commit; None before the first
        self._lock = threading.Lock()
        self._handlers = {
            "PING": self._ping, "INSTALL": self._install, "EXPORT": self._export,
            "MODEL": self._model, "HANDOFF": self._handoff, "TRAIN": self._train,
            "COMMIT": self._commit, "TELEMETRY": self._telemetry,
            "GET_MODEL": self._get_model, "PUSH_UPDATE": self._push_update,
            "RESOURCES": self._resources,
        }

    def serve(self, listener) -> None:
        """Accept forever, one thread per connection. Returns only if the listener fails."""
        while True:
            try:
                sock, _ = listener.accept()
            except OSError:
                return
            threading.Thread(target=self._serve_socket, args=(sock,), daemon=True).start()

    def _serve_socket(self, sock: socket.socket) -> None:
        sock.settimeout(self.timeout_s)
        conn = from_socket(sock, self.key)
        try:
            self._handle(conn)
        finally:
            conn.close()

    def _handle(self, conn: Connection) -> None:
        try:
            msg = conn.recv()
        except Exception:  # malformed or foreign frame: drop it, stay up
            return
        reply = self.answer(msg)
        try:
            conn.send(reply)
        except Exception:  # the caller has gone
            pass

    def answer(self, msg: dict) -> dict:
        """The reply to one request; never raises (the hub's tunnel uses this too)."""
        try:
            return self._dispatch(msg)
        except _PeerUnavailable as exc:
            return {"ok": False, "peer": exc.peer_id, "error": str(exc)}
        except Exception as exc:  # malformed request, or refused by the core: say so, stay up
            return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

    def _dispatch(self, msg: dict) -> dict:
        handler = self._handlers.get(msg.get("type"))
        if handler is None:
            raise ValueError(f"unknown message type {msg.get('type')!r}")
        return handler(msg)

    def _peer_call(self, peer_id: str, host: str, port: int, msg: dict) -> dict:
        """Dial a peer node. Any failure to get its reply means the peer is unavailable."""
        try:
            reply = _exchange(host, port, self.key, self.timeout_s, msg)
        except Exception as exc:  # refused, timed out, dropped, or wrong key
            raise _PeerUnavailable(peer_id, str(exc)) from exc
        if reply.get("ok") is not True:
            raise ValueError(f"{peer_id} refused: {reply.get('error', 'no reason given')}")
        return reply

    def _record(self, nbytes: int, seconds: float) -> None:
        with self._lock:
            self.bandwidth_mbps = ewma_mbps(self.bandwidth_mbps, nbytes, seconds)

    # -- panel RPCs -----------------------------------------------------------
    def _ping(self, msg: dict) -> dict:
        return {"ok": True, "client_id": self.client_id}

    def _install(self, msg: dict) -> dict:
        state = _state_from_wire(msg["state"])
        with self._lock:
            self.core.install(state)
        return {"ok": True}

    def _export(self, msg: dict) -> dict:
        with self._lock:
            state = self.core.export_state()
        return {"ok": True, "state": None if state is None else _state_to_wire(state)}

    def _model(self, msg: dict) -> dict:
        with self._lock:
            found = self.core.model()
        if found is None:
            return {"ok": True, "model": None}
        version, weights = found
        return {"ok": True, "model": {"version": int(version), "weights": weights}}

    def _handoff(self, msg: dict) -> dict:
        with self._lock:
            state = self.core.export_state()
        if state is None:
            raise ValueError("this node holds no committed state to hand off")
        start = time.perf_counter()
        self._peer_call(str(msg["target_id"]), str(msg["host"]), int(msg["port"]),
                        {"type": "INSTALL", "state": _state_to_wire(state)})
        seconds = time.perf_counter() - start
        nbytes = state_bytes(state)
        self._record(nbytes, seconds)
        return {"ok": True, "bytes": nbytes, "seconds": seconds}

    def _train(self, msg: dict) -> dict:
        round_, attempt = int(msg["round"]), int(msg["attempt"])
        source_id = str(msg["source_id"])
        remote = source_id != self.client_id
        host, port = (str(msg["host"]), int(msg["port"])) if remote else (LOOPBACK, 0)

        if remote:  # download the model from the aggregator
            start = time.perf_counter()
            reply = self._peer_call(source_id, host, port,
                                    {"type": "GET_MODEL", "round": round_, "attempt": attempt})
            down_s = time.perf_counter() - start
            version, weights = int(reply["version"]), _weights(reply["weights"])
            down_bytes = weights_bytes(weights)
            self._record(down_bytes, down_s)
        else:  # the aggregator is this node: no transfer
            with self._lock:
                version, weights = self.core.get_model_for(round_, attempt)
            down_bytes, down_s = 0, 0.0

        start = time.perf_counter()
        with self._lock:
            update, loss = self.core.local_update(round_, attempt, version, weights)
        train_s = time.perf_counter() - start

        if remote:  # upload the update to the aggregator
            start = time.perf_counter()
            self._peer_call(source_id, host, port, {
                "type": "PUSH_UPDATE", "round": round_, "attempt": attempt,
                "client_id": update.client_id, "n_samples": int(update.n_samples),
                "delta": update.delta,
            })
            up_s = time.perf_counter() - start
            up_bytes = weights_bytes(update.delta)
            self._record(up_bytes, up_s)
        else:
            with self._lock:
                self.core.receive_update(round_, attempt, update)
            up_bytes, up_s = 0, 0.0

        return {"ok": True, "n_samples": int(update.n_samples), "loss": float(loss),
                "down_bytes": down_bytes, "up_bytes": up_bytes, "train_seconds": train_s,
                "down_seconds": down_s, "up_seconds": up_s}

    def _commit(self, msg: dict) -> dict:
        with self._lock:
            start = time.perf_counter()
            report = self.core.commit(int(msg["round"]), int(msg["attempt"]),
                                      [str(p) for p in msg["participants"]])
            seconds = time.perf_counter() - start
            self.commit_seconds = seconds
        return {"ok": True, "version": int(report.version),
                "participants": [str(p) for p in report.participants], "agg_seconds": seconds}

    def _telemetry(self, msg: dict) -> dict:
        with self._lock:
            return {"ok": True, "bandwidth_mbps": self.bandwidth_mbps,
                    "agg_seconds": self.commit_seconds}

    def _resources(self, msg: dict) -> dict:
        from semifl.resources import sample
        cpu, ram = sample()
        return {"ok": True, "cpu": cpu, "ram": ram}

    # -- node-to-node RPCs ----------------------------------------------------
    def _get_model(self, msg: dict) -> dict:
        with self._lock:
            version, weights = self.core.get_model_for(int(msg["round"]), int(msg["attempt"]))
        return {"ok": True, "version": int(version), "weights": weights}

    def _push_update(self, msg: dict) -> dict:
        update = Update(client_id=str(msg["client_id"]), n_samples=int(msg["n_samples"]),
                        delta=_weights(msg["delta"]))
        with self._lock:
            self.core.receive_update(int(msg["round"]), int(msg["attempt"]), update)
        return {"ok": True}


class RemoteNode:
    """NodeHandle over TCP: one request and one reply per connection.

    Any socket error, timeout or refused connection raises NodeUnavailable with this node's id.
    When a node reports that a peer it dialled failed, NodeUnavailable carries that peer's id.
    """

    def __init__(self, client_id: str, host: str, port: int, key: bytes | None = None,
                 timeout_s: float = RPC_TIMEOUT_S):
        if key is None and not is_loopback(host):
            raise ValueError(f"node {client_id} at {host} is not loopback: a shared key is required")
        self.client_id = client_id
        self.host = host
        self.port = int(port)
        self.key = key
        self.timeout_s = timeout_s

    def _call(self, msg: dict) -> dict:
        try:
            reply = _exchange(self.host, self.port, self.key, self.timeout_s, msg)
        except Exception as exc:  # refused, timed out, closed, or a broken frame
            raise NodeUnavailable(self.client_id, str(exc)) from exc
        if reply.get("ok") is True:
            return reply
        if "peer" in reply:  # this node reached a peer that did not answer
            raise NodeUnavailable(str(reply["peer"]), str(reply.get("error", "")))
        raise ValueError(f"{self.client_id} refused: {reply.get('error', 'no reason given')}")

    def ping(self) -> bool:
        try:
            self._call({"type": "PING"})
            return True
        except (NodeUnavailable, ValueError):
            return False

    def install(self, state: GlobalState) -> None:
        self._call({"type": "INSTALL", "state": _state_to_wire(state)})

    def export_state(self) -> GlobalState | None:
        state = self._call({"type": "EXPORT"})["state"]
        return None if state is None else _state_from_wire(state)

    def model(self) -> tuple[int, Weights] | None:
        found = self._call({"type": "MODEL"})["model"]
        return None if found is None else (int(found["version"]), _weights(found["weights"]))

    def handoff(self, target) -> tuple[int, float]:
        reply = self._call({"type": "HANDOFF", "host": target.host, "port": int(target.port),
                            "target_id": target.client_id})
        return int(reply["bytes"]), float(reply["seconds"])

    def train(self, round: int, attempt: int, source) -> TrainReport:
        reply = self._call({"type": "TRAIN", "round": int(round), "attempt": int(attempt),
                            "source_id": source.client_id, "host": source.host,
                            "port": int(source.port)})
        return TrainReport(
            client_id=self.client_id, n_samples=int(reply["n_samples"]), loss=float(reply["loss"]),
            down_bytes=int(reply["down_bytes"]), up_bytes=int(reply["up_bytes"]),
            train_seconds=float(reply["train_seconds"]), down_seconds=float(reply["down_seconds"]),
            up_seconds=float(reply["up_seconds"]),
        )

    def commit(self, round: int, attempt: int, participants: list[str]) -> CommitReport:
        reply = self._call({"type": "COMMIT", "round": int(round), "attempt": int(attempt),
                            "participants": [str(p) for p in participants]})
        return CommitReport(version=int(reply["version"]),
                            participants=[str(p) for p in reply["participants"]],
                            agg_seconds=float(reply["agg_seconds"]))

    def telemetry(self) -> Telemetry | None:
        reply = self._call({"type": "TELEMETRY"})
        if reply["agg_seconds"] is None:  # nothing committed yet: no measurement
            return None
        return Telemetry(bandwidth_mbps=float(reply["bandwidth_mbps"]),
                         agg_seconds=float(reply["agg_seconds"]))

    def resources(self) -> Resources:
        """Host load reported by the node; latency is this call's round trip in ms."""
        start = time.perf_counter()
        reply = self._call({"type": "RESOURCES"})
        latency_ms = (time.perf_counter() - start) * 1000.0
        cpu, ram = reply.get("cpu"), reply.get("ram")
        return Resources(cpu=None if cpu is None else float(cpu), ram=None if ram is None else float(ram),
                         latency_ms=latency_ms)

    def close(self) -> None:
        """Nothing to release: every call dials afresh."""


def build_core(config: RunConfig, client_id: str):
    """The node's real core: its Dirichlet shard, trained as semifl/runner.py does. Imports are lazy."""
    import torch
    from semifl.aggregators import make_aggregator
    from semifl.data import dirichlet_partition, load_dataset
    from semifl.node import NodeCore
    from semifl.training import local_seed, train_local

    torch.set_num_threads(1)
    train_fn = None
    n_samples = 0
    if client_id != SERVER_ID:  # the CenFL server holds no data
        bundle = load_dataset(config.dataset, seed=config.seed, max_train=config.max_train)
        parts = dirichlet_partition(bundle.y_train, config.clients, config.alpha, config.seed)
        index = parts[client_ids(config).index(client_id)]
        X, y = bundle.X_train[index], bundle.y_train[index]
        n_samples = len(index)

        def train_fn(weights, round_):
            return train_local(weights, X, y, config, local_seed(config.seed, round_, client_id),
                               bundle.input_shape, bundle.num_classes)

    # Constructor arguments follow the engine's NodeCore; keep them in step with semifl/node.py.
    return NodeCore(client_id=client_id, aggregator=make_aggregator(config),
                    train_fn=train_fn, n_samples=n_samples)


def _exit_on_eof() -> None:
    """Exit when stdin reaches EOF: the parent holds the pipe, so EOF means it is gone."""
    def watch():
        try:
            sys.stdin.buffer.read()
        except (AttributeError, OSError, ValueError):
            return  # no usable stdin: keep serving
        os._exit(0)

    threading.Thread(target=watch, daemon=True).start()


def main(argv: list[str] | None = None, core_factory: Callable | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m semifl.tcp", description="Run one semifl node.")
    parser.add_argument("--client-id", required=True)
    parser.add_argument("--config", required=True, help="RunConfig as JSON")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--host", default=LOOPBACK)
    parser.add_argument("--key", help="shared Fernet key file (required for a non-loopback --host)")
    args = parser.parse_args(argv)
    key = load_key(args.key) if args.key else None
    if key is None and not is_loopback(args.host):
        parser.error("a non-loopback --host needs --key")
    config = RunConfig.from_dict(json.loads(Path(args.config).read_text(encoding="utf-8-sig")))
    if args.client_id not in node_ids(config):
        parser.error(f"{args.client_id!r} is not a node of this config")
    _exit_on_eof()
    core = (core_factory or build_core)(config, args.client_id)
    NodeServer(args.client_id, core, key).serve(make_listener(args.host, args.port))
    return 0


def default_argv(python: str, client_id: str, port: int, config_path: Path, key_path: Path) -> list[str]:
    return [python, "-m", "semifl.tcp", "--client-id", client_id, "--config", str(config_path),
            "--port", str(port), "--key", str(key_path)]


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind((LOOPBACK, 0))
        return probe.getsockname()[1]


def _real_interpreter(python: str) -> tuple[str | None, dict[str, str] | None]:
    """The executable and environment that make the child the node itself.

    In a Windows venv python.exe is a launcher that starts the real interpreter, so killing it
    returns while the node is still alive. This is what multiprocessing does (bpo-35797).
    """
    base = getattr(sys, "_base_executable", sys.executable)
    if sys.platform != "win32" or python != sys.executable or base == sys.executable:
        return None, None
    return base, {**os.environ, "__PYVENV_LAUNCHER__": sys.executable}


def _terminate(proc: subprocess.Popen) -> None:
    if proc.poll() is None:
        proc.kill()
    proc.wait()
    if proc.stdin is not None:
        proc.stdin.close()


class TcpCluster:
    """Node processes on free loopback ports (one per node id) and a RemoteNode for each.

    `addresses` maps ids to (host, port) of nodes started by hand on other machines: those are
    not spawned, and a non-loopback address needs `key`, the shared key those nodes run with.
    """

    def __init__(self, config: RunConfig, workdir, *, addresses: dict[str, tuple[str, int]] | None = None,
                 key: bytes | None = None, python: str | None = None,
                 argv_builder: Callable[..., list[str]] | None = None,
                 start_timeout_s: float = START_TIMEOUT_S, controls=None):
        remote = {cid: (str(host), int(port)) for cid, (host, port) in (addresses or {}).items()}
        if key is None and any(not is_loopback(host) for host, _ in remote.values()):
            raise ValueError("nodes on non-loopback addresses need the shared key")
        self.config = config
        self.controls = controls  # kill/restart for nodes in `addresses` (the hub's Binding)
        self.key = Fernet.generate_key() if key is None else key
        self.python = python or sys.executable
        self.argv_builder = argv_builder or default_argv
        self.start_timeout_s = start_timeout_s
        self.nodes: dict[str, RemoteNode] = {}
        self._dir = Path(workdir)
        self._dir.mkdir(parents=True, exist_ok=True)
        self._config_path = self._dir / "config.json"
        self._key_path = self._dir / "secret.key"
        self._config_path.write_text(json.dumps(config.to_dict()), encoding="utf-8")
        self._key_path.write_bytes(self.key)
        self._procs: dict[str, subprocess.Popen] = {}
        self._logs: dict[str, IO[bytes]] = {}
        self._ports: dict[str, int] = {}
        try:
            for cid in node_ids(config):
                if cid in remote:
                    host, port = remote[cid]
                    self.nodes[cid] = RemoteNode(cid, host, port, key=self.key)
                else:
                    self._start(cid)
            for cid in node_ids(config):
                self._await_ping(cid)
        except BaseException:
            self.close()
            raise

    def _start(self, cid: str) -> None:
        if cid not in self._ports:
            self._ports[cid] = _free_port()
        port = self._ports[cid]
        if cid not in self.nodes:
            self.nodes[cid] = RemoteNode(cid, LOOPBACK, port, key=self.key)
        old_log = self._logs.pop(cid, None)
        if old_log is not None:
            old_log.close()
        log = open(self._dir / f"{cid}.log", "ab")
        self._logs[cid] = log
        argv = self.argv_builder(self.python, cid, port, self._config_path, self._key_path)
        executable, env = _real_interpreter(argv[0])
        self._procs[cid] = subprocess.Popen(argv, executable=executable, env=env,
                                            stdin=subprocess.PIPE, stdout=log,
                                            stderr=subprocess.STDOUT, cwd=PROJECT_ROOT)

    def _await_ping(self, cid: str) -> None:
        node = self.nodes[cid]
        deadline = time.monotonic() + self.start_timeout_s
        while not node.ping():
            proc = self._procs.get(cid)
            if proc is not None and proc.poll() is not None:
                raise RuntimeError(f"node {cid} exited with code {proc.returncode}; "
                                   f"see {self._dir / (cid + '.log')}")
            if time.monotonic() >= deadline:
                raise RuntimeError(f"node {cid} did not answer PING within {self.start_timeout_s:g} s")
            time.sleep(0.05)

    def _spawned(self, cid: str) -> subprocess.Popen:
        if cid not in self._procs:
            raise ValueError(f"{cid} was not started by this cluster")
        return self._procs[cid]

    def kill(self, cid: str) -> None:
        """Kill the node process; its state is lost and its RemoteNode raises NodeUnavailable."""
        if self.controls is not None and cid not in self._procs:
            self.controls.kill(cid)
            return
        _terminate(self._spawned(cid))

    def restart(self, cid: str) -> None:
        """Start the node again on the same port; returns once it answers PING."""
        if self.controls is not None and cid not in self._procs:
            self.controls.restart(cid)
            self._await_ping(cid)
            return
        self.kill(cid)
        self._start(cid)
        self._await_ping(cid)

    def close(self) -> None:
        """Kill every child process spawned here and close their logs."""
        for proc in self._procs.values():
            _terminate(proc)
        for log in self._logs.values():
            log.close()
        self._logs.clear()

    def __enter__(self) -> "TcpCluster":
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()


if __name__ == "__main__":
    raise SystemExit(main())
