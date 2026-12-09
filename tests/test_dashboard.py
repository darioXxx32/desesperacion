"""Tests for the loopback control panel (dashboard/server.py)."""
from __future__ import annotations

import http.client
import json
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import urlencode

from dashboard import server as panel


class FakeControl:
    def __init__(self):
        self.stopped, self.stop_event, self.clients = False, threading.Event(), []

    def stop(self):
        self.stopped = True
        self.stop_event.set()

    def set_client(self, client_id, alive):
        self.clients.append((client_id, alive))


def completed(*args, **kwargs):
    return {"status": "completed"}


class PanelTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "results").mkdir()
        self.allow, self.started, self.seen = threading.Event(), threading.Event(), []
        self.patch = mock.patch.object(panel, "RunControl", FakeControl)
        self.patch.start()

    def tearDown(self):
        self.allow.set()
        if hasattr(self, "server"):
            self.server.shutdown()
            self.server.server_close()
        self.patch.stop()
        self.tmp.cleanup()

    def start(self, run_fn=completed):
        self.server = panel.create_app(self.root / "runs", self.root / "results", run_fn, port=0)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.port = self.server.server_address[1]

    def call(self, method, path, payload=None, headers=None):
        """One request on its own connection: (status, headers, JSON body or None)."""
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        sent = dict(headers or {})
        body = json.dumps(payload).encode() if payload is not None else None
        if body is not None:
            sent.setdefault("Content-Type", "application/json")
        conn.request(method, path, body=body, headers=sent)
        response = conn.getresponse()
        raw = response.read()
        conn.close()
        try:
            return response.status, dict(response.getheaders()), json.loads(raw)
        except ValueError:
            return response.status, dict(response.getheaders()), None

    def stream(self, run_id, last_event_id=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        headers = {} if last_event_id is None else {"Last-Event-ID": str(last_event_id)}
        conn.request("GET", f"/api/runs/{run_id}/stream", headers=headers)
        return conn, conn.getresponse()

    @staticmethod
    def next_event(response):
        """The next SSE event as {"id", "data"}; None at the end of the stream."""
        event = {}
        for line in iter(response.readline, b""):
            text = line.decode().strip()
            if not text and event:
                return event
            if text.startswith("id:"):
                event["id"] = int(text[3:])
            elif text.startswith("data:"):
                event["data"] = json.loads(text[5:])
        return event or None

    def drain(self, run_id, last_event_id=None):
        conn, response = self.stream(run_id, last_event_id)
        events = []
        while (event := self.next_event(response)) is not None:
            events.append(event)
        conn.close()
        return events

    def post_runs(self, *seeds):
        return self.call("POST", "/api/runs", {"configs": [{"seed": s, "rounds": 2} for s in seeds]})

    def wait_until(self, predicate):
        deadline = time.monotonic() + 5
        while not predicate():
            self.assertLess(time.monotonic(), deadline, "condition was not met in time")
            time.sleep(0.01)

    def wait_status(self, run_id, status):
        self.wait_until(lambda: (self.call("GET", f"/api/runs/{run_id}")[2] or {}).get("status") == status)

    def test_queue_is_fifo_and_one_at_a_time(self):
        active = {"now": 0, "max": 0}

        def fake(config, out_root, emit, run_id, control):
            active["now"] += 1
            active["max"] = max(active["max"], active["now"])
            self.seen.append(config.seed)
            if config.seed == 1:
                self.started.set()
                self.allow.wait(5)
            active["now"] -= 1
            return {"status": "completed"}

        self.start(fake)
        status, _, body = self.post_runs(1, 2)
        first, second = body["ids"]
        self.assertEqual(status, 202)
        self.assertTrue(self.started.wait(5))
        self.allow.set()
        self.wait_status(second, "completed")
        self.assertEqual((self.seen, active["max"]), ([1, 2], 1))
        self.assertEqual([r["id"] for r in self.call("GET", "/api/runs")[2]], [second, first])

    def test_queued_run_can_be_stopped_before_it_starts(self):
        def fake(config, out_root, emit, run_id, control):
            self.seen.append(config.seed)
            if config.seed == 1:
                self.started.set()
                self.allow.wait(5)
            return {"status": "completed"}

        self.start(fake)
        first, second = self.post_runs(1, 2)[2]["ids"]
        self.assertTrue(self.started.wait(5))
        self.assertEqual(self.call("POST", f"/api/runs/{second}/stop")[2]["status"], "stopped")
        self.allow.set()
        self.wait_status(first, "completed")
        self.wait_status(second, "stopped")
        self.assertEqual(self.seen, [1])

    def test_client_control_and_running_stop(self):
        holder = {}

        def fake(config, out_root, emit, run_id, control):
            holder["control"] = control
            control.stop_event.wait(5)
            return {"status": "stopped" if control.stopped else "completed"}

        self.start(fake)
        run_id = self.post_runs(3)[2]["ids"][0]
        self.wait_until(lambda: "control" in holder)
        status, _, body = self.call("POST", f"/api/runs/{run_id}/clients/c2", {"alive": False})
        self.assertEqual((status, body["alive"], holder["control"].clients), (200, False, [("c2", False)]))
        self.assertEqual(self.call("POST", f"/api/runs/{run_id}/stop")[0], 200)
        self.wait_status(run_id, "stopped")
        self.assertTrue(holder["control"].stopped)
        self.assertEqual(self.call("POST", f"/api/runs/{run_id}/clients/c2", {"alive": True})[0], 409)

    def test_run_error_does_not_stop_the_queue(self):
        def fake(config, out_root, emit, run_id, control):
            self.seen.append(config.seed)
            if config.seed == 1:
                raise RuntimeError("boom")
            return {"status": "completed"}

        self.start(fake)
        first, second = self.post_runs(1, 2)[2]["ids"]
        self.wait_status(second, "completed")
        self.wait_status(first, "error")
        self.assertEqual(self.seen, [1, 2])
        last = self.drain(first)[-1]["data"]
        self.assertEqual((last["type"], last["status"]), ("run_finished", "error"))

    def test_invalid_configs_are_400_and_nothing_is_queued(self):
        self.start()
        cases = [{"configs": [{"seed": 1}, {"seed": 2, "nope": 1}]}, {"configs": [{"seed": 1}, {"rounds": 0}]},
                 {"configs": [{"seed": 1, "hr_margin": 11}]}, {"configs": [{"seed": 1, "hr_max_turns": 0}]},
                 {"configs": [{"seed": 1, "hr_cooldown": -1}]},
                 {"configs": []}, {"configs": "x"}, {"configs": [1]}, []]
        for payload in cases:
            status, _, body = self.call("POST", "/api/runs", payload)
            self.assertEqual((status, "error" in body), (400, True), payload)
        self.assertEqual(self.call("GET", "/api/runs")[2], [])

    def test_hr_fields_are_accepted_and_passed_to_the_run(self):
        seen = {}

        def fake(config, out_root, emit, run_id, control):
            seen.update(config.to_dict())
            return {"status": "completed"}

        self.start(fake)
        status, _, body = self.call("POST", "/api/runs", {"configs": [{
            "seed": 1, "rounds": 2, "hr_margin": 0.5, "hr_max_turns": 5, "hr_cooldown": 4}]})
        self.assertEqual(status, 202)
        self.wait_status(body["ids"][0], "completed")
        self.assertEqual((seen["policy"], seen["hr_margin"], seen["hr_max_turns"], seen["hr_cooldown"]),
                         ("hysteresis", 0.5, 5, 4))
        detail = self.call("GET", f"/api/runs/{body['ids'][0]}")[2]
        config = detail["config"]
        self.assertEqual((config["hr_margin"], config["hr_max_turns"], config["hr_cooldown"]), (0.5, 5, 4))

    def test_sse_replay_last_event_id_and_synthetic_finish(self):
        run_dir = self.root / "runs" / "old_run"
        run_dir.mkdir(parents=True)
        (run_dir / "config.json").write_text(json.dumps({"seed": 7}), encoding="utf-8")
        (run_dir / "summary.json").write_text(json.dumps({"status": "completed"}), encoding="utf-8")
        lines = [{"type": "run_started", "seq": 1}, {"type": "round_committed", "seq": 2},
                 {"type": "run_finished", "seq": 3, "status": "completed", "summary": {}}]
        (run_dir / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in lines), encoding="utf-8")
        self.start()
        got = self.drain("old_run")
        self.assertEqual([e["id"] for e in got], [1, 2, 3])
        self.assertEqual(got[0]["data"]["type"], "run_started")
        self.assertEqual([e["id"] for e in self.drain("old_run", 1)], [2, 3])

    def test_live_sse_and_disconnect_do_not_break_run(self):
        def fake(config, out_root, emit, run_id, control):
            emit({"type": "run_started", "seq": 1})
            self.started.set()
            self.allow.wait(5)
            emit({"type": "round_committed", "seq": 2})
            emit({"type": "run_finished", "seq": 3, "status": "completed", "summary": {}})
            return {"status": "completed"}

        self.start(fake)
        run_id = self.post_runs(4)[2]["ids"][0]
        self.assertTrue(self.started.wait(5))
        conn, response = self.stream(run_id)
        self.assertEqual(self.next_event(response)["data"]["type"], "run_started")
        self.allow.set()
        self.assertEqual(self.next_event(response)["data"]["type"], "round_committed")
        self.assertEqual(self.next_event(response)["data"]["type"], "run_finished")
        conn.close()
        self.wait_status(run_id, "completed")

        # A client that leaves in the middle of a live stream must not stop the run.
        self.started.clear()
        self.allow.clear()
        second = self.post_runs(5)[2]["ids"][0]
        self.assertTrue(self.started.wait(5))
        conn, response = self.stream(second)
        self.assertEqual(self.next_event(response)["data"]["type"], "run_started")
        conn.close()
        self.allow.set()
        self.wait_status(second, "completed")

    def test_synthetic_run_finished_when_fake_emits_none(self):
        def fake(config, out_root, emit, run_id, control):
            emit({"type": "run_started", "seq": 1})
            return {"status": "completed"}

        self.start(fake)
        run_id = self.post_runs(6)[2]["ids"][0]
        self.wait_status(run_id, "completed")
        last = self.drain(run_id)[-1]["data"]
        self.assertEqual((last["type"], last["status"]), ("run_finished", "completed"))

    def test_interrupted_old_run_and_synthetic_status(self):
        run_dir = self.root / "runs" / "interrupted_run"
        run_dir.mkdir(parents=True)
        (run_dir / "config.json").write_text(json.dumps({"seed": 9}), encoding="utf-8")
        (run_dir / "events.jsonl").write_text(json.dumps({"type": "run_started", "seq": 1}) + "\n", encoding="utf-8")
        self.start()
        self.assertEqual(self.call("GET", "/api/runs")[2][0]["status"], "interrupted")
        self.assertEqual(self.call("GET", "/api/runs/interrupted_run")[2]["status"], "interrupted")
        last = self.drain("interrupted_run")[-1]["data"]
        self.assertEqual((last["type"], last["status"]), ("run_finished", "interrupted"))

    def test_host_origin_content_type_and_oversized_body(self):
        self.start()
        payload = {"configs": [{"seed": 1}]}
        self.assertEqual(self.call("GET", "/api/options", headers={"Host": "evil.example"})[0], 403)
        self.assertEqual(self.call("POST", "/api/runs", payload, {"Origin": "http://evil.example"})[0], 403)
        self.assertEqual(self.call("POST", "/api/runs", payload, {"Content-Type": "text/plain"})[0], 415)
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        conn.putrequest("POST", "/api/runs")
        conn.putheader("Content-Type", "application/json")
        conn.putheader("Content-Length", str(panel.MAX_BODY + 1))
        conn.endheaders()
        self.assertEqual(conn.getresponse().status, 413)
        conn.close()
        self.assertEqual(self.call("GET", "/api/runs")[2], [])

    def test_security_headers_and_options(self):
        self.start()
        status, headers, body = self.call("GET", "/api/options")
        self.assertEqual((status, headers["X-Content-Type-Options"], headers["Cache-Control"]), (200, "nosniff", "no-store"))
        self.assertEqual(headers["Content-Security-Policy"], "default-src 'self'; style-src 'self' 'unsafe-inline'")
        self.assertTrue({"datasets", "paradigms", "methods", "policies", "alphas", "runtimes", "defaults"} <= body.keys())
        self.assertTrue(body["available"]["synthetic"])
        self.assertEqual(body["policies"], ["round_robin", "lottery", "hysteresis", "adaptive"])
        defaults = body["defaults"]
        self.assertEqual((defaults["policy"], defaults["hr_margin"], defaults["hr_max_turns"], defaults["hr_cooldown"]),
                         ("hysteresis", 0.25, 3, 2))

    def test_legacy_coordinator_aliases_expose_live_score_and_clients(self):
        def fake(config, out_root, emit, run_id, control):
            emit({"type": "run_started", "clients": [{"id": "c1"}, {"id": "c2"}]})
            emit({"type": "aggregator_selected", "round": 1, "aggregator": "c1",
                  "scores": {"c1": 0.8, "c2": 0.4}, "terms": {"c1": {"cpu_free": 0.2}}})
            self.started.set()
            self.allow.wait(5)
            return {"status": "completed"}

        self.start(fake)
        run_id = self.post_runs(10)[2]["ids"][0]
        self.assertTrue(self.started.wait(5))
        status, _, live = self.call("GET", "/api/live")
        self.assertEqual((status, live["run_id"], live["coordinator"]["aggregator"]), (200, run_id, "c1"))
        self.assertEqual(set(live["clients"]), {"c1", "c2"})
        detail = self.call("GET", "/api/run?id=" + run_id)
        self.assertEqual((detail[0], detail[2]["id"]), (200, run_id))
        self.allow.set()
        self.wait_status(run_id, "completed")

    def test_static_files_mime_types_and_traversal(self):
        static = self.root / "static"
        (static / "sub").mkdir(parents=True)
        for name in ("index.html", "style.css", "app.js", "mod.mjs", "icon.svg"):
            (static / name).write_text("x", encoding="utf-8")
        (self.root / "secret.txt").write_text("secret", encoding="utf-8")
        self.start()
        expected = {"/": "text/html", "/static/index.html": "text/html", "/static/style.css": "text/css",
                    "/static/app.js": "text/javascript", "/static/mod.mjs": "text/javascript",
                    "/static/icon.svg": "image/svg+xml"}
        with mock.patch.object(panel, "STATIC_DIR", static):
            for path, content_type in expected.items():
                status, headers, _ = self.call("GET", path)
                self.assertEqual(status, 200, path)
                self.assertTrue(headers["Content-Type"].startswith(content_type), path)
                self.assertEqual(headers["Cache-Control"], "no-store")
            for path in ("/static/", "/static/sub/", "/static/../secret.txt", "/static/%2e%2e/secret.txt",
                         "/api/runs/..%2f..%2fsecret.txt", "/api/runs/../secret.txt"):
                self.assertEqual(self.call("GET", path)[0], 404, path)

    def test_results_csv_numbers_and_nan(self):
        self.start()
        self.assertEqual(self.call("GET", "/api/results")[2], [])
        (self.root / "results" / "summary.csv").write_text(
            "dataset,alpha,accuracy,note\nfashion,0.5,1,nan\nhar,1,2.5,nan\n,3,,x\n", encoding="utf-8")
        rows = self.call("GET", "/api/results")[2]
        self.assertEqual(len(rows), 3)
        self.assertEqual((rows[0]["alpha"], rows[0]["accuracy"], rows[0]["note"]), (0.5, 1, None))
        self.assertEqual((rows[1]["accuracy"], rows[1]["note"]), (2.5, None))
        self.assertEqual((rows[2]["dataset"], rows[2]["accuracy"], rows[2]["note"]), (None, None, "x"))

    def test_partition_endpoint_validation_and_missing_file(self):
        fake_data = types.ModuleType("semifl.data")
        bundle = types.SimpleNamespace(y_train=[0, 1, 2, 3], num_classes=2)
        fake_data.load_dataset = lambda name, seed=0, max_train=0: bundle
        fake_data.dirichlet_partition = lambda y, clients, alpha, seed: [[0, 1], [2, 3]]
        fake_data.partition_stats = lambda y, parts, classes: {
            "sizes": [2, 2], "mean_entropy": 0.75, "size_cv": float("nan")}
        self.start()
        query = {"dataset": "synthetic", "alpha": 0.5, "seed": 1, "clients": 2, "max_train": 1000}
        with mock.patch.dict(sys.modules, {"semifl.data": fake_data}):
            status, _, body = self.call("GET", "/api/partition?" + urlencode(query))
            self.assertEqual((status, body["sizes"], body["size_cv"]), (200, [2, 2], None))
            bad = "/api/partition?" + urlencode(dict(query, alpha="x"))
            self.assertEqual(self.call("GET", bad)[0], 400)
            short = {k: v for k, v in query.items() if k != "max_train"}
            self.assertEqual(self.call("GET", "/api/partition?" + urlencode(short))[0], 400)

            def missing(name, seed=0, max_train=0):
                raise FileNotFoundError("missing fashion file; run experiments/prepare_data.py")

            fake_data.load_dataset = missing
            status, _, body = self.call("GET", "/api/partition?" + urlencode(query))
            self.assertEqual((status, "prepare_data" in body["error"]), (409, True))


if __name__ == "__main__":
    unittest.main()
