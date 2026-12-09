"""Hub and remote nodes on loopback: a TCP run where c2 and c3 join through the hub."""
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path

from cryptography.fernet import Fernet

from common.protocol import connect
from semifl import hub as hubmod
from semifl.remote import RemoteAgent
from semifl.hub import Hub, Tunnel


def join(hub_port, key, cid):
    agent = RemoteAgent(cid, log=lambda text: None)
    agent.seen = []
    handle = agent.handle
    agent.handle = lambda msg: (agent.seen.append(msg.get("type")), handle(msg))[1]
    conn = connect("127.0.0.1", hub_port, key, 10)
    conn.send({"type": "HELLO", "client_id": cid})
    assert conn.recv()["ok"] is True
    conn.sock.settimeout(None)
    agent.tunnel = Tunnel(conn, agent.handle, name="hub")
    return agent


class HubTest(unittest.TestCase):
    def setUp(self):
        self.key = Fernet.generate_key()
        self.hub = Hub("127.0.0.1", 0, self.key, log=lambda text: None)
        self.port = self.hub.address[1]

    def tearDown(self):
        self.hub.close()

    def wait_connected(self, ids):
        deadline = time.monotonic() + 5
        while self.hub.connected() != ids and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertEqual(self.hub.connected(), ids)

    def test_wrong_key_is_rejected(self):
        conn = connect("127.0.0.1", self.port, Fernet.generate_key(), 5)
        conn.send({"type": "HELLO", "client_id": "c2"})
        with self.assertRaises(Exception):
            conn.recv()
        time.sleep(0.1)
        self.assertEqual(self.hub.connected(), [])

    def run_tcp(self, run_id, **extra):
        from semifl.runner import run
        from semifl.types import RunConfig
        cfg = RunConfig.from_dict({**RunConfig().to_dict(), "dataset": "synthetic", "runtime": "tcp",
                                   "rounds": 3, "max_train": 600, "method": "fedadam",
                                   "policy": "round_robin", "seed": 11, **extra})
        with tempfile.TemporaryDirectory() as tmp:
            run(cfg, out_root=tmp, run_id=run_id)
            return json.loads((Path(tmp) / run_id / "summary.json").read_text(encoding="utf-8"))

    def test_fault_on_a_remote_node(self):
        agents = [join(self.port, self.key, cid) for cid in ("c2",)]
        self.wait_connected(["c2"])
        summary = self.run_tcp("hub-fault", rounds=4, faults=[
            {"round": 2, "client": "c2", "action": "down", "phase": "start"},
            {"round": 3, "client": "c2", "action": "up", "phase": "start"}])
        self.assertEqual(summary["status"], "completed")
        self.assertEqual(agents[0].seen.count("SETUP"), 2)  # initial and after "up"

    def test_tcp_run_with_remote_nodes(self):
        agents = [join(self.port, self.key, cid) for cid in ("c2", "c3")]
        self.wait_connected(["c2", "c3"])
        self.assertIs(hubmod.active(), self.hub)
        summary = self.run_tcp("hub-test")
        self.assertEqual(summary["status"], "completed")
        self.assertGreaterEqual(summary["handoffs"], 1)
        for agent in agents:
            self.assertEqual(agent.seen.count("SETUP"), 1)
            self.assertGreater(agent.seen.count("RPC"), 3)
            self.assertIsNone(agent.server)  # the run's end dropped their state

    def test_adaptive_scores_remote_nodes(self):
        agents = [join(self.port, self.key, cid) for cid in ("c2", "c3")]
        self.wait_connected(["c2", "c3"])
        summary = self.run_tcp("hub-adaptive", policy="adaptive")
        self.assertEqual(summary["status"], "completed")
        self.assertGreater(summary["updates_per_mib"], 0)
        for agent in agents:
            self.assertGreater(agent.seen.count("RPC"), 3)  # RESOURCES travels as an RPC through the hub


if __name__ == "__main__":
    unittest.main()
