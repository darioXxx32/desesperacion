"""Hub for nodes on other machines (contract: semifl/hub).

Same topology as the classic client/server setup: only the machine that runs the panel opens
a port. A teammate runs ``python -m semifl.remote --config remote.json``, which dials the hub,
says HELLO with its client id and keeps that one encrypted connection open. Both sides then
multiplex requests and replies over it (a Tunnel).

During a TCP run the hub gives every connected client a proxy port on the panel's loopback.
The panel and the local node processes talk to that port exactly as they talk to any node;
the hub forwards each request through the tunnel. When the remote node has to reach a peer
(download the model, upload its update, hand off the state), it asks the hub to dial that
peer for it (DIAL). Teammates therefore need no open port, no firewall rule and no route to
each other: a Tailscale share of the panel machine, or a shared Wi-Fi or hotspot, is enough.
"""
from __future__ import annotations

import itertools
import re
import socket
import threading
from collections.abc import Callable

from common.protocol import Connection, from_socket, make_listener
from semifl.types import RunConfig

LOOPBACK = "127.0.0.1"
HELLO_TIMEOUT_S = 10.0
SETUP_TIMEOUT_S = 300.0  # the remote node loads its dataset and builds its shard
CALL_TIMEOUT_S = 120.0   # one forwarded RPC; local training happens inside TRAIN
CLIENT_ID = re.compile(r"^c[1-9][0-9]?$")

_ACTIVE: "Hub | None" = None


def active() -> "Hub | None":
    """The hub started by this process (the panel), or None."""
    return _ACTIVE


class TunnelClosed(ConnectionError):
    pass


class Tunnel:
    """Requests and replies in both directions over one Connection.

    Frames are {"t": "req"|"rep", "id": n, "m": message}. Incoming requests are answered by
    `handler` on their own thread, so a slow request never blocks the reader.
    """

    def __init__(self, conn: Connection, handler: Callable[[dict], dict], name: str = ""):
        self.conn = conn
        self.handler = handler
        self.name = name
        self.closed = threading.Event()
        self._send_lock = threading.Lock()
        self._ids = itertools.count(1)
        self._pending: dict[int, list] = {}
        self._pending_lock = threading.Lock()
        threading.Thread(target=self._read, daemon=True).start()

    def _send(self, frame: dict) -> None:
        with self._send_lock:
            self.conn.send(frame)

    def call(self, msg: dict, timeout_s: float = CALL_TIMEOUT_S) -> dict:
        if self.closed.is_set():
            raise TunnelClosed(f"tunnel {self.name} is closed")
        rid = next(self._ids)
        slot = [threading.Event(), None]
        with self._pending_lock:
            self._pending[rid] = slot
        try:
            self._send({"t": "req", "id": rid, "m": msg})
            if not slot[0].wait(timeout_s):
                raise TimeoutError(f"tunnel {self.name}: no reply within {timeout_s:g} s")
        except OSError as exc:
            self.close()
            raise TunnelClosed(str(exc)) from exc
        finally:
            with self._pending_lock:
                self._pending.pop(rid, None)
        if slot[1] is None:
            raise TunnelClosed(f"tunnel {self.name} closed while waiting")
        return slot[1]

    def _read(self) -> None:
        try:
            while True:
                frame = self.conn.recv()
                if frame.get("t") == "rep":
                    with self._pending_lock:
                        slot = self._pending.get(frame.get("id"))
                    if slot is not None:
                        slot[1] = frame.get("m")
                        slot[0].set()
                elif frame.get("t") == "req":
                    threading.Thread(target=self._answer, args=(frame,), daemon=True).start()
        except Exception:
            pass
        finally:
            self.close()

    def _answer(self, frame: dict) -> None:
        try:
            reply = self.handler(frame.get("m") or {})
        except Exception as exc:
            reply = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
        try:
            self._send({"t": "rep", "id": frame.get("id"), "m": reply})
        except Exception:
            self.close()

    def close(self) -> None:
        if self.closed.is_set():
            return
        self.closed.set()
        self.conn.close()
        with self._pending_lock:
            for slot in self._pending.values():
                slot[0].set()  # waiters see None and raise TunnelClosed


class Hub:
    """Accepts remote nodes on host:port with the shared key and lends them to TCP runs."""

    def __init__(self, host: str, port: int, key: bytes, log: Callable[[str], None] = print):
        global _ACTIVE
        self.key = key
        self.log = log
        self.tunnels: dict[str, Tunnel] = {}
        self.peers: dict[str, str] = {}
        self._lock = threading.Lock()
        self._binding: Binding | None = None
        self._listener = make_listener(host, port)
        self.address = self._listener.getsockname()[:2]
        threading.Thread(target=self._accept, daemon=True).start()
        _ACTIVE = self

    def close(self) -> None:
        global _ACTIVE
        try:
            self._listener.close()
        except OSError:
            pass
        for tunnel in list(self.tunnels.values()):
            tunnel.close()
        if _ACTIVE is self:
            _ACTIVE = None

    def connected(self) -> list[str]:
        with self._lock:
            return sorted((cid for cid, t in self.tunnels.items() if not t.closed.is_set()),
                          key=lambda c: int(c[1:]))

    def tunnel(self, cid: str) -> Tunnel | None:
        with self._lock:
            tunnel = self.tunnels.get(cid)
        return None if tunnel is None or tunnel.closed.is_set() else tunnel

    def _accept(self) -> None:
        while True:
            try:
                sock, addr = self._listener.accept()
            except OSError:
                return
            threading.Thread(target=self._greet, args=(sock, addr), daemon=True).start()

    def _greet(self, sock: socket.socket, addr) -> None:
        sock.settimeout(HELLO_TIMEOUT_S)
        conn = from_socket(sock, self.key)
        try:
            hello = conn.recv()  # a wrong key fails here
            cid = str(hello.get("client_id", ""))
            if hello.get("type") != "HELLO" or not CLIENT_ID.match(cid):
                conn.send({"ok": False, "error": "expected HELLO with a client id like c2"})
                conn.close()
                return
            conn.send({"ok": True, "client_id": cid})
        except Exception:
            conn.close()
            return
        sock.settimeout(None)
        tunnel = Tunnel(conn, self._on_request, name=cid)
        with self._lock:
            old = self.tunnels.get(cid)
            self.tunnels[cid] = tunnel
            self.peers[cid] = str(addr[0])
        if old is not None:
            old.close()
        self.log(f"hub: {cid} connected from {addr[0]}")
        threading.Thread(target=self._watch, args=(cid, tunnel), daemon=True).start()
        binding = self._binding
        if binding is not None and cid in binding.proxies:
            binding.reconnected(cid)

    def _watch(self, cid: str, tunnel: Tunnel) -> None:
        tunnel.closed.wait()
        with self._lock:
            current = self.tunnels.get(cid) is tunnel
        if current:
            self.log(f"hub: {cid} disconnected")

    def _on_request(self, msg: dict) -> dict:
        """A remote node asks the hub to dial a peer for it."""
        from semifl.tcp import _exchange
        if msg.get("type") != "DIAL":
            return {"ok": False, "error": f"unknown hub request {msg.get('type')!r}"}
        binding = self._binding
        if binding is None:
            return {"ok": False, "error": "no run in progress"}
        try:
            reply = _exchange(str(msg["host"]), int(msg["port"]), binding.key,
                              float(msg.get("timeout_s", CALL_TIMEOUT_S)), msg["msg"])
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
        return {"ok": True, "reply": reply}

    def bind(self, config: RunConfig, key: bytes, ids: list[str]) -> "Binding":
        """Proxy ports for the connected clients among `ids`, set up for this run."""
        if self._binding is not None:
            raise RuntimeError("the hub is already serving a run")
        binding = Binding(self, config, key, [cid for cid in ids if cid in self.connected()])
        self._binding = binding
        try:
            binding.start()
        except BaseException:
            binding.close()
            raise
        return binding


class Binding:
    """One run's use of the hub: a loopback proxy per remote node, and kill/restart for faults."""

    def __init__(self, hub: Hub, config: RunConfig, key: bytes, ids: list[str]):
        self.hub = hub
        self.config = config
        self.key = key
        self.proxies: dict[str, socket.socket] = {}
        self.addresses: dict[str, tuple[str, int]] = {}
        self.down: set[str] = set()
        self._ids = ids

    def start(self) -> None:
        for cid in self._ids:
            listener = make_listener(LOOPBACK, 0)
            self.proxies[cid] = listener
            self.addresses[cid] = (LOOPBACK, listener.getsockname()[1])
            threading.Thread(target=self._serve, args=(cid, listener), daemon=True).start()
        errors: dict[str, str] = {}

        def setup(cid):
            try:
                self.setup(cid)
            except Exception as exc:
                errors[cid] = str(exc)

        threads = [threading.Thread(target=setup, args=(cid,)) for cid in self._ids]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        if errors:
            raise RuntimeError("remote setup failed: " + "; ".join(f"{c}: {e}" for c, e in errors.items()))
        if self._ids:
            self.hub.log("hub: run uses remote " + ", ".join(self._ids))

    def setup(self, cid: str) -> None:
        tunnel = self.hub.tunnel(cid)
        if tunnel is None:
            raise TunnelClosed(f"{cid} is not connected")
        reply = tunnel.call({"type": "SETUP", "config": self.config.to_dict()}, SETUP_TIMEOUT_S)
        if reply.get("ok") is not True:
            raise RuntimeError(reply.get("error", "setup refused"))

    def reconnected(self, cid: str) -> None:
        """A node came back on its own: rebuild it (its state is lost) unless a fault holds it down."""
        if cid in self.down:
            return
        try:
            self.setup(cid)
            self.hub.log(f"hub: {cid} rejoined the run (state lost)")
        except Exception as exc:
            self.hub.log(f"hub: {cid} could not rejoin: {exc}")

    def _serve(self, cid: str, listener: socket.socket) -> None:
        while True:
            try:
                sock, _ = listener.accept()
            except OSError:
                return
            threading.Thread(target=self._forward, args=(cid, sock), daemon=True).start()

    def _forward(self, cid: str, sock: socket.socket) -> None:
        """One request from a local caller, answered by the remote node; any failure drops it."""
        sock.settimeout(CALL_TIMEOUT_S)
        conn = from_socket(sock, self.key)
        try:
            tunnel = self.hub.tunnel(cid)
            if cid in self.down or tunnel is None:
                return  # closing without a reply reads as "node unavailable"
            msg = conn.recv()
            reply = tunnel.call({"type": "RPC", "msg": msg})
            if reply.get("down"):
                return
            conn.send(reply)
        except Exception:
            pass
        finally:
            conn.close()

    # NodeControl for TcpCluster: a fault takes the node down and loses its state.
    def kill(self, cid: str) -> None:
        self.down.add(cid)
        tunnel = self.hub.tunnel(cid)
        if tunnel is not None:
            try:
                tunnel.call({"type": "DROP"}, 10.0)
            except Exception:
                pass

    def restart(self, cid: str) -> None:
        self.setup(cid)
        self.down.discard(cid)

    def close(self) -> None:
        for cid, listener in self.proxies.items():
            try:
                listener.close()
            except OSError:
                pass
            tunnel = self.hub.tunnel(cid)
            if tunnel is not None:
                try:
                    tunnel.call({"type": "DROP"}, 10.0)
                except Exception:
                    pass
        if self.hub._binding is self:
            self.hub._binding = None

    def __enter__(self) -> "Binding":
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()
