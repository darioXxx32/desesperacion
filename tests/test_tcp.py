"""Tests for semifl/tcp.py. No data files and no network beyond 127.0.0.1.

NodeCore is replaced by FakeCore. In-process tests run NodeServer threads; the cluster tests
start real child processes that run the node entry point around FakeCore.
"""
from __future__ import annotations

import contextlib
import io
import socket
import sys
import tempfile
import threading
import time
import unittest

import numpy as np
from cryptography.fernet import Fernet

from common.protocol import connect, make_listener
from semifl import tcp
from semifl.tcp import NodeServer, RemoteNode, TcpCluster, ewma_mbps, is_loopback, node_ids
from semifl.types import CommitReport, GlobalState, NodeUnavailable, RunConfig, Telemetry, Update, state_bytes

WEIGHT_BYTES = 4 * (2 * 3 + 3)  # make_weights(): float32 "w" (2x3) and "b" (3)


def make_weights(value: float) -> dict:
    return {"w": np.full((2, 3), value, np.float32), "b": np.full((3,), value, np.float32)}


def make_config() -> RunConfig:
    return RunConfig(clients=2, hr_margin=0.25).validate()


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


class FakeCore:
    """Stands in for semifl.node.NodeCore. A local update adds 0.5 to every weight; no data."""

    def __init__(self, client_id: str):
        self.client_id = client_id
        self.state: GlobalState | None = None
        self.updates: dict[tuple[int, int], dict[str, Update]] = {}

    def install(self, state):
        self.state = state

    def export_state(self):
        return self.state

    def model(self):
        return None if self.state is None else (self.state.version, self.state.weights)

    def get_model_for(self, round, attempt):
        if self.state is None:
            raise ValueError("node holds no model")
        return self.state.version, self.state.weights

    def local_update(self, round, attempt, version, weights):
        delta = {name: np.full_like(array, 0.5) for name, array in weights.items()}
        return Update(self.client_id, 10, delta), 0.25

    def receive_update(self, round, attempt, update):
        self.updates.setdefault((round, attempt), {})[update.client_id] = update

    def commit(self, round, attempt, participants):
        got = self.updates.get((round, attempt), {})
        missing = [p for p in participants if p not in got]
        if missing:
            raise ValueError(f"missing updates: {missing}")
        self.state = GlobalState(self.state.version + 1, self.state.weights, {})
        return CommitReport(self.state.version, list(participants))


def serve_fake(client_id: str, key: bytes, server_timeout_s: float = 5.0):
    """Start an in-process NodeServer around a FakeCore. Returns (RemoteNode, core)."""
    core = FakeCore(client_id)
    listener = make_listener("127.0.0.1", 0)
    server = NodeServer(client_id, core, key, timeout_s=server_timeout_s)
    threading.Thread(target=server.serve, args=(listener,), daemon=True).start()
    node = RemoteNode(client_id, "127.0.0.1", listener.getsockname()[1], key=key, timeout_s=5.0)
    return node, core


def fake_node_main() -> None:
    """Child entry point: the real node entry point around FakeCore (see fake_argv)."""
    raise SystemExit(tcp.main(sys.argv[1:], core_factory=lambda config, client_id: FakeCore(client_id)))


def fake_argv(python, client_id, port, config_path, key_path):
    return [python, "-c", "from tests.test_tcp import fake_node_main; fake_node_main()",
            "--client-id", client_id, "--config", str(config_path),
            "--port", str(port), "--key", str(key_path)]


class RpcTests(unittest.TestCase):
    """Node RPCs and the node-to-node data plane, in process."""

    def setUp(self):
        self.key = Fernet.generate_key()
        self.c1, self.core1 = serve_fake("c1", self.key)
        self.c2, self.core2 = serve_fake("c2", self.key)

    def ask(self, node: RemoteNode, msg: dict) -> dict:
        conn = connect("127.0.0.1", node.port, self.key, 2.0)
        try:
            conn.send(msg)
            return conn.recv()
        finally:
            conn.close()

    def test_install_export_and_model_round_trip(self):
        self.assertTrue(self.c1.ping())
        self.assertIsNone(self.c1.export_state())
        self.assertIsNone(self.c1.model())
        state = GlobalState(3, make_weights(2.0), {"m": make_weights(0.5)})
        self.c1.install(state)
        got = self.c1.export_state()
        self.assertEqual(got.version, 3)
        np.testing.assert_array_equal(got.weights["w"], state.weights["w"])
        np.testing.assert_array_equal(got.opt_state["m"]["b"], state.opt_state["m"]["b"])
        version, weights = self.c1.model()
        self.assertEqual(version, 3)
        self.assertEqual(weights["w"].dtype, np.float32)

    def test_train_pulls_the_model_and_pushes_the_update(self):
        self.c2.install(GlobalState(1, make_weights(1.0), {}))
        report = self.c1.train(1, 1, source=self.c2)
        self.assertEqual(report.client_id, "c1")
        self.assertEqual(report.n_samples, 10)
        self.assertAlmostEqual(report.loss, 0.25)
        self.assertEqual(report.down_bytes, WEIGHT_BYTES)  # raw float32 nbytes
        self.assertEqual(report.up_bytes, WEIGHT_BYTES)
        self.assertGreaterEqual(report.down_seconds, 0.0)
        self.assertGreaterEqual(report.train_seconds, 0.0)
        self.assertEqual(self.c2.commit(1, 1, ["c1"]).version, 2)  # c2 holds c1's update

    def test_training_from_the_aggregator_itself_moves_no_bytes(self):
        self.c1.install(GlobalState(1, make_weights(1.0), {}))
        report = self.c1.train(1, 1, source=self.c1)
        self.assertEqual((report.down_bytes, report.up_bytes), (0, 0))
        self.assertEqual(self.c1.commit(1, 1, ["c1"]).participants, ["c1"])

    def test_commit_without_every_participant_update_is_a_value_error(self):
        self.c2.install(GlobalState(1, make_weights(1.0), {}))
        with self.assertRaises(ValueError):
            self.c2.commit(1, 1, ["c1"])  # c1 never sent its update

    def test_handoff_copies_the_state_and_reports_its_bytes(self):
        state = GlobalState(4, make_weights(2.0), {"m": make_weights(0.1), "v": make_weights(0.2)})
        self.c1.install(state)
        nbytes, seconds = self.c1.handoff(self.c2)
        self.assertEqual(nbytes, state_bytes(state))
        self.assertEqual(nbytes, 3 * WEIGHT_BYTES)
        self.assertGreaterEqual(seconds, 0.0)
        self.assertEqual(self.c2.export_state().version, 4)
        self.assertIsNotNone(self.c1.export_state())  # the previous holder keeps its copy

    def test_telemetry_is_none_until_the_first_commit(self):
        self.assertIsNone(self.c2.telemetry())
        self.c2.install(GlobalState(1, make_weights(1.0), {}))
        self.c1.train(1, 1, source=self.c2)
        self.c2.commit(1, 1, ["c1"])
        telemetry = self.c2.telemetry()
        self.assertIsInstance(telemetry, Telemetry)
        self.assertGreaterEqual(telemetry.agg_seconds, 0.0)
        self.assertEqual(telemetry.bandwidth_mbps, 10.0)  # c2 dialled nobody: no transfer of its own

    def test_a_peer_that_fails_is_named_in_the_error(self):
        gone = RemoteNode("c2", "127.0.0.1", free_port(), key=self.key, timeout_s=2.0)
        self.c1.install(GlobalState(1, make_weights(1.0), {}))
        with self.assertRaises(NodeUnavailable) as caught:
            self.c1.handoff(gone)
        self.assertEqual(caught.exception.client_id, "c2")
        with self.assertRaises(NodeUnavailable) as caught:
            self.c1.train(1, 1, source=gone)
        self.assertEqual(caught.exception.client_id, "c2")

    def test_a_dead_node_is_unavailable_under_its_own_id(self):
        ghost = RemoteNode("c9", "127.0.0.1", free_port(), key=self.key, timeout_s=2.0)
        self.assertFalse(ghost.ping())
        with self.assertRaises(NodeUnavailable) as caught:
            ghost.model()
        self.assertEqual(caught.exception.client_id, "c9")

    def test_a_hung_peer_times_out_and_is_named(self):
        hung_listener = make_listener("127.0.0.1", 0)  # accepts the connection, never answers
        self.addCleanup(hung_listener.close)
        hung = RemoteNode("c3", "127.0.0.1", hung_listener.getsockname()[1], key=self.key)
        impatient, _ = serve_fake("c4", self.key, server_timeout_s=0.3)
        impatient.install(GlobalState(1, make_weights(1.0), {}))
        start = time.perf_counter()
        with self.assertRaises(NodeUnavailable) as caught:
            impatient.handoff(hung)
        self.assertEqual(caught.exception.client_id, "c3")
        self.assertLess(time.perf_counter() - start, 4.0)

    def test_a_wrong_key_is_unavailable(self):
        stranger = RemoteNode("c1", "127.0.0.1", self.c1.port, key=Fernet.generate_key(), timeout_s=2.0)
        self.assertFalse(stranger.ping())
        self.assertTrue(self.c1.ping())

    def test_malformed_frames_are_dropped_and_the_node_stays_up(self):
        for junk in (b"\x00\x00\x00\x03abc", b"\xff\xff\xff\xff", b"\x00\x00"):
            with socket.create_connection(("127.0.0.1", self.c1.port), timeout=2.0) as sock:
                sock.sendall(junk)
                sock.shutdown(socket.SHUT_WR)
                with contextlib.suppress(ConnectionResetError):
                    self.assertEqual(sock.recv(64), b"")  # dropped without a reply
        self.assertTrue(self.c1.ping())

    def test_invalid_messages_get_an_error_reply_and_the_node_stays_up(self):
        self.assertFalse(self.ask(self.c1, {"type": "NOPE"})["ok"])
        self.assertFalse(self.ask(self.c1, {"type": "TRAIN", "round": 1})["ok"])  # missing fields
        bad_state = {"type": "INSTALL", "state": {"version": 1, "weights": {"w": 5}}}
        self.assertFalse(self.ask(self.c1, bad_state)["ok"])  # not an array
        self.assertTrue(self.ask(self.c1, {"type": "PING"})["ok"])

    def test_non_loopback_without_a_key_is_refused(self):
        self.assertTrue(is_loopback("127.0.0.1"))
        self.assertTrue(is_loopback("localhost"))
        self.assertFalse(is_loopback("192.168.1.20"))
        with self.assertRaises(ValueError):
            RemoteNode("c1", "192.168.1.20", 5000)
        self.assertEqual(RemoteNode("c1", "192.168.1.20", 5000, key=self.key).host, "192.168.1.20")

    def test_node_refuses_a_non_loopback_host_without_a_key(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            tcp.main(["--client-id", "c1", "--config", "missing.json", "--port", "5000", "--host", "0.0.0.0"])


class HelperTests(unittest.TestCase):
    def test_bandwidth_ewma_weights_the_newest_transfer(self):
        self.assertEqual(ewma_mbps(10.0, 0, 1.0), 10.0)            # nothing moved
        self.assertEqual(ewma_mbps(10.0, 1_000_000, 0.0), 10.0)    # no time measured
        self.assertAlmostEqual(ewma_mbps(10.0, 1_000_000, 0.4), 15.0)  # 20 Mbps newest, half weight

    def test_cenfl_adds_the_server_node(self):
        self.assertEqual(node_ids(RunConfig(clients=2, hr_margin=0.25, paradigm="semifl")), ["c1", "c2"])
        self.assertEqual(node_ids(RunConfig(clients=2, hr_margin=0.25, paradigm="cenfl")),
                         ["c1", "c2", "server"])


class ClusterTests(unittest.TestCase):
    """Real child processes running the node entry point around FakeCore."""

    def test_spawned_nodes_answer_and_close_leaves_no_child(self):
        with tempfile.TemporaryDirectory() as workdir:
            cluster = TcpCluster(make_config(), workdir, argv_builder=fake_argv)
            try:
                self.assertTrue(cluster.nodes["c1"].ping())
                self.assertTrue(cluster.nodes["c2"].ping())
                procs = list(cluster._procs.values())
            finally:
                cluster.close()
        self.assertEqual(len(procs), 2)
        self.assertTrue(all(proc.poll() is not None for proc in procs))

    def test_kill_loses_the_state_and_restart_answers_again(self):
        with tempfile.TemporaryDirectory() as workdir, \
                TcpCluster(make_config(), workdir, argv_builder=fake_argv) as cluster:
            node = cluster.nodes["c1"]
            node.install(GlobalState(5, make_weights(1.0), {}))
            cluster.kill("c1")
            self.assertFalse(node.ping())
            with self.assertRaises(NodeUnavailable):
                node.model()
            cluster.restart("c1")  # returns once the node answers
            self.assertIsNone(node.model())  # a restarted node starts empty

    def test_data_plane_between_processes_and_a_killed_aggregator(self):
        with tempfile.TemporaryDirectory() as workdir, \
                TcpCluster(make_config(), workdir, argv_builder=fake_argv) as cluster:
            aggregator = cluster.nodes["c2"]
            aggregator.install(GlobalState(1, make_weights(1.0), {}))
            report = cluster.nodes["c1"].train(1, 1, source=aggregator)
            self.assertEqual((report.down_bytes, report.up_bytes), (WEIGHT_BYTES, WEIGHT_BYTES))
            self.assertEqual(aggregator.commit(1, 1, ["c1"]).version, 2)
            cluster.kill("c2")
            with self.assertRaises(NodeUnavailable) as caught:
                cluster.nodes["c1"].train(2, 1, source=aggregator)
            self.assertEqual(caught.exception.client_id, "c2")

    def test_a_child_that_exits_at_start_fails_the_constructor(self):
        def exits(python, client_id, port, config_path, key_path):
            return [python, "-c", "import sys; sys.exit(3)"]

        with tempfile.TemporaryDirectory() as workdir, self.assertRaises(RuntimeError):
            TcpCluster(make_config(), workdir, argv_builder=exits)

    def test_start_gives_up_at_the_ping_deadline_and_kills_the_child(self):
        def never_answers(python, client_id, port, config_path, key_path):
            return [python, "-c", "import time; time.sleep(600)"]

        with tempfile.TemporaryDirectory() as workdir, self.assertRaises(RuntimeError):
            TcpCluster(make_config(), workdir, argv_builder=never_answers, start_timeout_s=1.0)

    def test_hand_started_nodes_are_not_spawned_and_remote_ones_need_a_key(self):
        key = Fernet.generate_key()
        c1, _ = serve_fake("c1", key)
        c2, _ = serve_fake("c2", key)

        def never_spawn(*args):
            raise AssertionError("a node given an address must not be spawned")

        addresses = {"c1": ("127.0.0.1", c1.port), "c2": ("127.0.0.1", c2.port)}
        with tempfile.TemporaryDirectory() as workdir:
            with TcpCluster(make_config(), workdir, addresses=addresses, key=key,
                            argv_builder=never_spawn) as cluster:
                self.assertTrue(cluster.nodes["c1"].ping())
                self.assertEqual(cluster._procs, {})
            with self.assertRaises(ValueError):
                TcpCluster(make_config(), workdir, addresses={"c1": ("192.168.1.20", 5000)},
                           argv_builder=never_spawn)


if __name__ == "__main__":
    unittest.main()
