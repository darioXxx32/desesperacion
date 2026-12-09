"""A node on another machine, connected to the panel's hub (contract: semifl/hub).

    python -m semifl.remote --config remote.json

remote.json:
    {"hub_host": "100.x.y.z", "hub_port": 5000, "client_id": "c2",
     "key_file": "secret.key", "retry_delay_s": 3}

The process dials the hub, keeps the connection open and waits. At the start of each TCP run
in which its client id takes part, the hub sends the run configuration; the node builds its
Dirichlet shard from its own copy of the data (``python -m experiments.prepare_data``) and then
answers the panel's requests. It reconnects by itself if the link drops. Ctrl+C stops it.
"""
from __future__ import annotations

import argparse
import json
import threading
import time
from pathlib import Path

from common.protocol import connect, load_key
from semifl.hub import CALL_TIMEOUT_S, CLIENT_ID, Tunnel
from semifl.tcp import NodeServer, _PeerUnavailable, build_core, node_ids
from semifl.types import RunConfig
from experiments.prepare_data import prepare as prepare_data

REQUIRED = ("hub_host", "hub_port", "client_id", "key_file")


class TunnelNodeServer(NodeServer):
    """A NodeServer whose peer calls go through the hub instead of a direct connection."""

    def __init__(self, client_id: str, core, tunnel: Tunnel):
        super().__init__(client_id, core, key=None)
        self.tunnel = tunnel

    def _peer_call(self, peer_id: str, host: str, port: int, msg: dict) -> dict:
        try:
            outer = self.tunnel.call({"type": "DIAL", "peer_id": peer_id, "host": host,
                                      "port": port, "msg": msg, "timeout_s": self.timeout_s},
                                     CALL_TIMEOUT_S)
        except Exception as exc:
            raise _PeerUnavailable(peer_id, f"hub unreachable: {exc}") from exc
        if outer.get("ok") is not True:
            raise _PeerUnavailable(peer_id, str(outer.get("error", "dial failed")))
        reply = outer["reply"]
        if reply.get("ok") is not True:
            raise ValueError(f"{peer_id} refused: {reply.get('error', 'no reason given')}")
        return reply


class RemoteAgent:
    def __init__(self, client_id: str, log=print):
        self.client_id = client_id
        self.log = log
        self.server: TunnelNodeServer | None = None
        self.tunnel: Tunnel | None = None
        self._lock = threading.Lock()

    def handle(self, msg: dict) -> dict:
        kind = msg.get("type")
        if kind == "SETUP":
            config = RunConfig.from_dict(msg["config"])
            if self.client_id not in node_ids(config):
                return {"ok": False, "error": f"{self.client_id} is not a node of this run"}
            self.log(f"setting up for a run: {config.dataset}, {config.method}, "
                     f"policy {config.policy}, alpha {config.alpha}, seed {config.seed}")
            try:
                core = build_core(config, self.client_id)
            except FileNotFoundError as exc:
                # A fresh clone on a remote client may not have downloaded the
                # selected dataset yet.  Provision it automatically and retry
                # setup so the live TCP demo does not fail with a cryptic
                # missing-archive error.
                self.log(f"dataset missing ({exc}); downloading {config.dataset}...")
                prepare_data(config.dataset)
                core = build_core(config, self.client_id)
            with self._lock:
                self.server = TunnelNodeServer(self.client_id, core, self.tunnel)
            self.log("ready")
            return {"ok": True}
        if kind == "DROP":
            with self._lock:
                had = self.server is not None
                self.server = None
            if had:
                self.log("run finished or node taken down; state dropped")
            return {"ok": True}
        if kind == "RPC":
            with self._lock:
                server = self.server
            if server is None:
                return {"ok": False, "down": True, "error": "this node is not set up"}
            return server.answer(msg["msg"])
        return {"ok": False, "error": f"unknown request {kind!r}"}


def load_config(path: str) -> dict:
    cfg = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    missing = [k for k in REQUIRED if k not in cfg]
    if missing:
        raise SystemExit(f"{path}: missing {', '.join(missing)}")
    if not CLIENT_ID.match(str(cfg["client_id"])):
        raise SystemExit(f"{path}: client_id must look like c2")
    return cfg


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m semifl.remote",
                                     description="Join the panel's hub as one federated node.")
    parser.add_argument("--config", default="remote.json")
    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    key = load_key(cfg["key_file"])
    cid = str(cfg["client_id"])
    host, port = str(cfg["hub_host"]), int(cfg["hub_port"])
    delay = float(cfg.get("retry_delay_s", 3))
    agent = RemoteAgent(cid, log=lambda text: print(f"[{cid}] {text}", flush=True))
    try:
        while True:
            try:
                conn = connect(host, port, key, float(cfg.get("connect_timeout_s", 10)))
                conn.send({"type": "HELLO", "client_id": cid})
                hello = conn.recv()
                if hello.get("ok") is not True:
                    raise SystemExit(f"hub refused: {hello.get('error')}")
                conn.sock.settimeout(None)
                tunnel = Tunnel(conn, agent.handle, name="hub")
                agent.tunnel = tunnel
                agent.log(f"connected to hub {host}:{port}; waiting for a run")
                tunnel.closed.wait()
                agent.server = None
                agent.log("connection to the hub lost")
            except SystemExit:
                raise
            except Exception as exc:
                agent.log(f"cannot reach the hub at {host}:{port} ({type(exc).__name__}: {exc})")
            time.sleep(delay)
            agent.log("retrying")
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
