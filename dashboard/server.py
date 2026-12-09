"""Local control panel for semifl runs (loopback only).

    python -m dashboard.server [--port 8765] [--runs runs] [--results results]
"""
from __future__ import annotations

import argparse, csv, importlib, json, math, re, threading, time, uuid
from collections import deque
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from common.protocol import load_key
from semifl import hub as semifl_hub
from semifl.runner import RunControl, run
from semifl.types import ALPHAS, DATASETS, METHODS, PARADIGMS, POLICIES, RUNTIMES, RunConfig

STATIC_DIR, DATA_DIR = Path(__file__).resolve().parent / "static", Path("data")
JSON, MAX_BODY, MAX_CONFIGS = "application/json; charset=utf-8", 256 * 1024, 50
FINAL, ACTIVE = {"completed", "stopped", "error", "interrupted"}, {"queued", "running"}
ID_RE, CLIENT_RE = re.compile(r"[A-Za-z0-9._-]{1,120}"), re.compile(r"[A-Za-z0-9._-]{1,64}")
SECURITY = {"X-Content-Type-Options": "nosniff", "Cache-Control": "no-store",
            "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'"}
MIME = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml",
        ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8"}
DATA_FILES = {"fashion": ("train-images-idx3-ubyte.gz", "train-labels-idx1-ubyte.gz",
                          "t10k-images-idx3-ubyte.gz", "t10k-labels-idx1-ubyte.gz"),
              "cifar10": ("cifar-10-python.tar.gz",), "har": ("har.zip",)}
DATA_MIN_BYTES = {"train-images-idx3-ubyte.gz": 20_000_000, "train-labels-idx1-ubyte.gz": 20_000,
                  "t10k-images-idx3-ubyte.gz": 4_000_000, "t10k-labels-idx1-ubyte.gz": 5_000,
                  "cifar-10-python.tar.gz": 100_000_000, "har.zip": 50_000_000}
GET_ROUTES = [(r"/api/options", "_options"), (r"/api/results", "_results"), (r"/api/partition", "_partition"),
              (r"/api/hub", "_hub"), (r"/api/runs", "_list_runs"), (r"/api/runs/([^/]+)", "_detail"),
              (r"/api/runs/([^/]+)/stream", "_stream"),
              # Compatibility aliases used by the earlier coordinator dashboard.
              (r"/api/live", "_legacy_live"), (r"/api/run", "_legacy_run")]
POST_ROUTES = [(r"/api/runs", "_post_runs"), (r"/api/runs/([^/]+)/stop", "_stop"),
               (r"/api/runs/([^/]+)/clients/([^/]+)", "_client")]


class HTTPProblem(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def valid_id(value: str, pattern=ID_RE) -> bool:
    return bool(pattern.fullmatch(value)) and ".." not in value and value.strip(".") != ""


def plain(value):
    """JSON-safe copy: numpy values become Python ones; NaN and infinity become None."""
    if hasattr(value, "tolist"):
        value = value.tolist()
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value if value is None or isinstance(value, (str, bool, int, float)) else str(value)


def json_bytes(value) -> bytes:
    return json.dumps(plain(value), ensure_ascii=False, allow_nan=False).encode("utf-8")


def sse(event: dict) -> bytes:
    return f"id: {event['seq']}\ndata: ".encode() + json_bytes(event) + b"\n\n"


def read_json(path: Path):
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def read_events(path: Path) -> list[dict]:
    """Events of events.jsonl: broken lines are skipped, a missing seq is the line's position."""
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError):
        return []
    events = []
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            events.append({"seq": len(events) + 1, **event})
    return events


def final_status(summary) -> str | None:
    status = summary.get("status") if isinstance(summary, dict) else None
    return status if status in FINAL else None


def cell(text):
    """A CSV cell as a number when it is one; empty and NaN become None."""
    try:
        number = float(text)
    except (TypeError, ValueError):
        return text or None
    return number if math.isfinite(number) else None


def load_results(results_dir: Path) -> list[dict]:
    try:
        with (results_dir / "summary.csv").open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
    except (OSError, UnicodeError, csv.Error):
        return []
    return [{k: cell(v) for k, v in row.items() if k is not None} for row in rows]


def dataset_available(name: str) -> bool:
    names = DATA_FILES.get(name, ())  # only checks that the raw files exist
    return name == "synthetic" or bool(names) and all(
        (DATA_DIR / "raw" / f).is_file() and (DATA_DIR / "raw" / f).stat().st_size >= DATA_MIN_BYTES.get(f, 1)
        for f in names
    )


@dataclass
class RunRecord:
    id: str
    config: dict | None = None
    config_obj: RunConfig | None = None
    status: str = "queued"
    summary: dict | None = None
    events: list = field(default_factory=list)
    seq: int = 0
    control: object = None
    order: int = 0
    created: float = 0.0
    stop_requested: bool = False


class State:
    """Run records, the FIFO queue and the one worker; a single Condition guards them all."""

    def __init__(self, runs_dir, results_dir, run_fn):
        self.runs_dir, self.results_dir, self.run_fn = Path(runs_dir), Path(results_dir), run_fn
        for path in (self.runs_dir, self.results_dir):
            path.mkdir(parents=True, exist_ok=True)
        self.cond, self.records, self.pending, self.counter = threading.Condition(), {}, deque(), 0
        for path in self.runs_dir.iterdir():  # runs left by an earlier process
            if (path / "config.json").is_file() and valid_id(path.name):
                summary = read_json(path / "summary.json")
                self.counter += 1
                self.records[path.name] = RunRecord(
                    path.name, read_json(path / "config.json"), None,
                    final_status(summary) or "interrupted", summary,
                    order=self.counter, created=path.stat().st_mtime)
        threading.Thread(target=self._worker, daemon=True).start()

    def get(self, run_id: str) -> RunRecord | None:
        with self.cond:
            return self.records.get(run_id)

    def enqueue(self, configs: list[RunConfig]) -> list[str]:
        with self.cond:
            ids = []
            for config in configs:
                self.counter += 1
                run_id = f"run_{time.strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:10]}"
                self.records[run_id] = RunRecord(run_id, plain(config.to_dict()), config,
                                                 order=self.counter, created=time.time())
                self.pending.append(run_id)
                ids.append(run_id)
            self.cond.notify_all()
            return ids

    def stop(self, record: RunRecord) -> str:
        """Returns the status after the request."""
        with self.cond:
            if record.status == "queued":
                record.status = "stopped"
            if record.status != "running":
                self.cond.notify_all()
                return record.status
            record.stop_requested, control = True, record.control
        control.stop()
        return "running"

    def set_client(self, record: RunRecord, client_id: str, alive: bool) -> bool:
        with self.cond:
            if record.status != "running":
                return False
            control = record.control
        control.set_client(client_id, alive)
        return True

    def listing(self) -> list[dict]:
        with self.cond:
            records = sorted(self.records.values(), key=lambda r: (r.created, r.order), reverse=True)
            return [{"id": r.id, "status": r.status, "config": r.config, "summary": r.summary} for r in records]

    def stored_events(self, record: RunRecord) -> tuple[bool, list[dict]]:
        """(live, events): memory while the run is live, events.jsonl once it has finished."""
        with self.cond:
            live, events = record.status in ACTIVE, [dict(e) for e in record.events]
        path = self.runs_dir / record.id / "events.jsonl"
        return live, (events if live or not path.is_file() else read_events(path))

    def _worker(self):
        while True:
            with self.cond:
                while not self.pending:
                    self.cond.wait()
                record = self.records[self.pending.popleft()]
                if record.status != "queued":  # stopped while it waited
                    continue
                record.status, record.control = "running", RunControl()
                control = record.control
                self.cond.notify_all()
            self._execute(record, control)

    def _execute(self, record: RunRecord, control):
        try:
            result = self.run_fn(record.config_obj, out_root=self.runs_dir, run_id=record.id,
                                 control=control, emit=lambda event: self.emit(record, event))
        except Exception:
            return self._finish(record, "error", None)
        summary = result if isinstance(result, dict) else read_json(self.runs_dir / record.id / "summary.json")
        self._finish(record, final_status(summary) or ("stopped" if record.stop_requested else "completed"),
                     summary)

    def emit(self, record: RunRecord, event):
        with self.cond:
            record.seq += 1
            record.events.append({**event, "seq": record.seq})
            self.cond.notify_all()

    def _finish(self, record: RunRecord, status: str, summary):
        with self.cond:
            record.status, record.control = status, None
            if isinstance(summary, dict):
                record.summary = plain(summary)
            self.cond.notify_all()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def do_GET(self):
        self._dispatch(GET_ROUTES, post=False)

    def do_POST(self):
        self._dispatch(POST_ROUTES, post=True)

    def _dispatch(self, routes, post: bool):
        try:
            self._guard(post)
            path = urlsplit(self.path).path
            for pattern, name in routes:
                match = re.fullmatch(pattern, path.rstrip("/") or "/")
                if match:
                    return getattr(self, name)(*match.groups())
            if post or path.split("/")[1:2] == ["api"]:
                raise HTTPProblem(404, "not found")
            self._static(path)
        except HTTPProblem as problem:
            self.close_connection = True
            self._json(problem.status, {"error": str(problem)})
        except (OSError, ValueError):  # the client went away
            self.close_connection = True

    def _guard(self, post: bool):
        """Host must be loopback; a POST's Origin, when sent, must be loopback too."""
        port = self.server.server_port
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origins = {"", *(f"http://{h}" for h in hosts)}
        host = (self.headers.get("Host") or "").strip().lower()
        origin = (self.headers.get("Origin") or "").strip().lower()
        if host not in hosts or (post and origin not in origins):
            if post:
                self._drain()
            raise HTTPProblem(403, "forbidden")

    def _send(self, status: int, content_type: str, body: bytes | None = None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        if body is not None:
            self.send_header("Content-Length", str(len(body)))
        for key, value in SECURITY.items():
            self.send_header(key, value)
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        if body is not None:
            self.wfile.write(body)

    def _json(self, status: int, payload):
        self._send(status, JSON, json_bytes(payload))

    def _json_body(self):
        raw = self.headers.get("Content-Length", "")
        if not raw.isdigit():
            raise HTTPProblem(411, "Content-Length is required")
        if int(raw) > MAX_BODY:
            raise HTTPProblem(413, "request body too large")
        body = self.rfile.read(int(raw))  # read before answering, or the reply can be reset
        if (self.headers.get("Content-Type") or "").split(";")[0].strip().lower() != "application/json":
            raise HTTPProblem(415, "Content-Type must be application/json")
        try:
            return json.loads(body)
        except ValueError as exc:
            raise HTTPProblem(400, f"invalid JSON: {exc}")

    def _drain(self):
        """Reads a small rejected body so the error reply reaches the client intact."""
        raw = self.headers.get("Content-Length", "")
        if raw.isdigit() and int(raw) <= MAX_BODY:
            self.rfile.read(int(raw))

    def _record(self, run_id: str) -> RunRecord:
        record = self.server.state.get(run_id) if valid_id(run_id) else None
        if record is None:
            raise HTTPProblem(404, "run not found")
        return record

    def _options(self):
        self._json(200, {"datasets": list(DATASETS), "paradigms": list(PARADIGMS), "methods": list(METHODS),
                         "policies": list(POLICIES), "alphas": list(ALPHAS), "runtimes": list(RUNTIMES),
                         "defaults": RunConfig().to_dict(),
                         "available": {name: dataset_available(name) for name in DATASETS}})

    def _hub(self):
        hub = semifl_hub.active()
        if hub is None:
            self._json(200, {"enabled": False, "connected": []})
            return
        self._json(200, {"enabled": True, "port": hub.address[1], "connected": hub.connected(),
                         "peers": {cid: hub.peers.get(cid) for cid in hub.connected()}})

    def _results(self):
        self._json(200, load_results(self.server.state.results_dir))

    def _list_runs(self):
        self._json(200, self.server.state.listing())

    def _legacy_live(self):
        """Expose a coordinator-shaped snapshot for the previous dashboard API.

        The current panel remains event/SSE based, but this endpoint makes the
        same live coordinator state available to older clients and scripts.
        It is deliberately read-only and is derived from the exact events that
        feed the live view, so scores, aggregator and client liveness cannot
        diverge between dashboards.
        """
        with self.server.state.cond:
            records = sorted(self.server.state.records.values(), key=lambda r: (r.created, r.order), reverse=True)
            record = next((r for r in records if r.status in ACTIVE), records[0] if records else None)
            events = [dict(e) for e in record.events] if record else []
            status = record.status if record else "idle"
        latest = events[-1] if events else {}
        selected = next((e for e in reversed(events) if e.get("type") == "aggregator_selected"), {})
        started = next((e for e in events if e.get("type") == "run_started"), {})
        clients = {c.get("id"): {**c, "active": True, "status": "connected"}
                   for c in started.get("clients", []) if isinstance(c, dict) and c.get("id")}
        for event in events:
            if event.get("type") in {"client_down", "client_up"} and event.get("client") in clients:
                clients[event["client"]]["active"] = event["type"] == "client_up"
                clients[event["client"]]["status"] = "connected" if event["type"] == "client_up" else "offline"
        payload = {
            "status": "live" if status in ACTIVE else status,
            "run_id": record.id if record else None,
            "server_time": time.time(),
            "coordinator": {"role": "hub", "aggregator": selected.get("aggregator"),
                            "policy": (record.config or {}).get("policy") if record else None,
                            "round": latest.get("round")},
            "clients": clients,
            "selection": selected,
            "connected": list(clients),
        }
        self._json(200, payload)

    def _legacy_run(self):
        """Compatibility alias: /api/run?id=... -> the current run detail."""
        query = parse_qs(urlsplit(self.path).query)
        run_id = query.get("id", [""])[0]
        if not run_id:
            raise HTTPProblem(400, "id is required")
        self._detail(run_id)

    def _detail(self, run_id: str):
        record = self._record(run_id)
        _, events = self.server.state.stored_events(record)
        self._json(200, {"id": record.id, "status": record.status, "config": record.config,
                         "summary": record.summary, "events": events})

    def _partition(self):
        query = parse_qs(urlsplit(self.path).query)
        try:
            dataset, alpha, seed = query["dataset"][0], float(query["alpha"][0]), int(query["seed"][0])
            clients, max_train = int(query["clients"][0]), int(query["max_train"][0])
        except (KeyError, IndexError, ValueError):
            raise HTTPProblem(400, "dataset, alpha, seed, clients and max_train are required")
        if not (dataset in DATASETS and math.isfinite(alpha) and 0 < alpha <= 1000 and 0 <= seed < 2**31
                and 2 <= clients <= 16 and 100 <= max_train <= 60000):
            raise HTTPProblem(400, "partition parameters are out of range")
        data = importlib.import_module("semifl.data")
        try:
            bundle = data.load_dataset(dataset, seed=seed, max_train=max_train)
            parts = data.dirichlet_partition(bundle.y_train, clients, alpha, seed)
            stats = data.partition_stats(bundle.y_train, parts, bundle.num_classes)
        except OSError as exc:
            raise HTTPProblem(409, str(exc))
        except (TypeError, ValueError) as exc:
            raise HTTPProblem(400, str(exc))
        self._json(200, stats)

    def _post_runs(self):
        body = self._json_body()
        configs = body.get("configs") if isinstance(body, dict) else None
        if not isinstance(configs, list) or not 1 <= len(configs) <= MAX_CONFIGS:
            raise HTTPProblem(400, f"configs must be a list of 1 to {MAX_CONFIGS} objects")
        parsed = []
        for item in configs:
            if not isinstance(item, dict):
                raise HTTPProblem(400, "each config must be an object")
            try:
                parsed.append(RunConfig.from_dict(item))
            except (TypeError, ValueError) as exc:
                raise HTTPProblem(400, str(exc))
        self._json(202, {"ids": self.server.state.enqueue(parsed)})

    def _stop(self, run_id: str):
        status = self.server.state.stop(self._record(run_id))
        if status not in ("stopped", "running"):
            raise HTTPProblem(409, "run is not active")
        self._json(200, {"id": run_id, "status": status})

    def _client(self, run_id: str, client_id: str):
        if not valid_id(client_id, CLIENT_RE):
            raise HTTPProblem(404, "run not found")
        body = self._json_body()
        if not isinstance(body, dict) or not isinstance(body.get("alive"), bool):
            raise HTTPProblem(400, 'body must be {"alive": true|false}')
        if not self.server.state.set_client(self._record(run_id), client_id, body["alive"]):
            raise HTTPProblem(409, "run is not active")
        self._json(200, {"id": run_id, "client": client_id, "alive": body["alive"]})

    def _stream(self, run_id: str):
        """Replays the stored events (or the live ones so far), then follows live ones to run_finished."""
        record, state = self._record(run_id), self.server.state
        try:
            last = int(self.headers.get("Last-Event-ID", "").strip())
        except ValueError:
            last = None
        live, batch = state.stored_events(record)
        self.close_connection = True
        self._send(200, "text/event-stream; charset=utf-8")
        index, beat = 0, time.monotonic()
        while True:
            with state.cond:
                if live:
                    if len(record.events) == index and record.status in ACTIVE:
                        state.cond.wait(0.2)
                    batch = [dict(e) for e in record.events[index:]]
                    index += len(batch)
                status, summary = record.status, record.summary
            for event in batch:
                if last is None or event["seq"] > last:
                    self.wfile.write(sse(event))
                    last, beat = event["seq"], time.monotonic()
                    if event.get("type") == "run_finished":
                        return
            if status not in ACTIVE:
                self.wfile.write(sse({"type": "run_finished", "status": status, "summary": summary,
                                      "seq": (last or 0) + 1, "t": time.time()}))
                return
            if time.monotonic() - beat >= 10:
                self.wfile.write(b": keepalive\n\n")
                beat = time.monotonic()

    def _static(self, raw_path: str):
        prefix = "/static/" if raw_path.startswith("/static/") else "/"
        relative = "index.html" if raw_path == "/" else unquote(raw_path[len(prefix):])
        try:
            base = STATIC_DIR.resolve()
            target = (base / relative).resolve()
            target.relative_to(base)
            body = target.read_bytes()  # a directory or a missing file raises OSError
        except (OSError, ValueError):
            raise HTTPProblem(404, "not found")
        self._send(200, MIME.get(target.suffix.lower(), "application/octet-stream"), body)


def create_app(runs_dir, results_dir, run_fn, port: int = 0) -> ThreadingHTTPServer:
    """The panel on 127.0.0.1 (port 0 picks a free port). Tests pass a fake run_fn."""
    server = ThreadingHTTPServer(("127.0.0.1", int(port)), Handler)
    server.state = State(runs_dir, results_dir, run_fn)
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description="semifl live control panel")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--runs", default="runs")
    parser.add_argument("--results", default="results")
    parser.add_argument("--hub-port", type=int, default=None,
                        help="accept nodes from other machines on this port (e.g. 5000)")
    parser.add_argument("--hub-host", default="0.0.0.0", help="interface for the hub (default: all)")
    parser.add_argument("--key", default="secret.key", help="shared key file for the hub")
    args = parser.parse_args(argv)
    server = create_app(args.runs, args.results, run, port=args.port)
    host, port = server.server_address[:2]
    print(f"semifl panel on http://{host}:{port}", flush=True)
    if args.hub_port is not None:
        hub = semifl_hub.Hub(args.hub_host, args.hub_port, load_key(args.key),
                             log=lambda text: print(text, flush=True))
        print(f"hub listening on {args.hub_host}:{hub.address[1]}: in TCP real, every connected "
              "client id is played by its remote machine, the rest run here", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
