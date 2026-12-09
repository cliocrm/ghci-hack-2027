"""Local web UI for the Cliosight pipeline. Stdlib only.

    python3 -m cliosight.cli ui
"""
import argparse
import glob
import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from . import adversary, cli, harness, models

STATIC = os.path.join(os.path.dirname(__file__), "static")
CONFIG_PATH = "runs/ui_config.json"
MAX_BODY = 1_000_000


class Job:
    def __init__(self):
        self.lock = threading.Lock()
        self.running = False
        self.action = None
        self.log = ""
        self.error = None

    def snapshot(self):
        with self.lock:
            return {
                "running": self.running,
                "action": self.action,
                "log": self.log,
                "error": self.error,
            }

    def begin(self, action):
        with self.lock:
            if self.running:
                return False
            self.running = True
            self.action = action
            self.log = ""
            self.error = None
            return True

    def write(self, text):
        with self.lock:
            self.log = (self.log + text)[-20000:]

    def finish(self, error=None):
        with self.lock:
            self.running = False
            self.error = error


class Tee:
    def __init__(self, original, write):
        self.original = original
        self.write = write

    def write(self, data):
        self.original.write(data)
        self.original.flush()
        self.write(data)

    def flush(self):
        self.original.flush()


class App:
    def __init__(self):
        self.job = Job()
        self.config_path = CONFIG_PATH
        self.rules = "rules"
        self.items = cli.ITEMS
        self.results = cli.RESULTS
        self.fixed = cli.FIXED
        self.report = cli.REPORT
        self.agent_report = "runs/agent_report.md"


APP = App()


def list_rules(rules_dir):
    paths = sorted(glob.glob(os.path.join(rules_dir, "*.txt"))) + sorted(glob.glob(os.path.join(rules_dir, "*.md")))
    return [os.path.basename(p) for p in paths]


def items_view(path):
    if not os.path.exists(path):
        return {"items": [], "path": path}
    slim = []
    for item in adversary.load(path):
        slim.append(
            {
                "rule_id": item.get("rule_id"),
                "reviewed": bool(item.get("reviewed")),
                "facts": item.get("facts", []),
                "function_name": item.get("function_name"),
                "test_count": len(item.get("tests", [])),
                "questions": item.get("questions", {}),
                "tasks": item.get("tasks", {}),
                "critique": item.get("critique") or {},
            }
        )
    return {"items": slim, "path": path}


def results_view(path):
    if not os.path.exists(path):
        return {"records": [], "passed": 0, "failed": 0, "path": path}
    records = harness.load(path)
    slim = []
    for record in records:
        verdict = record.get("verdict") or {}
        slim.append(
            {
                "rule_id": record.get("rule_id"),
                "lang": record.get("lang"),
                "kind": record.get("kind"),
                "target": record.get("target"),
                "pass": bool(verdict.get("pass")),
                "disputed": bool(verdict.get("disputed")),
                "detail": (verdict.get("detail") or "")[:400],
            }
        )
    passed = sum(row["pass"] for row in slim)
    return {"records": slim, "passed": passed, "failed": len(slim) - passed, "path": path}


def read_text(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read()


def meta():
    payload = models.public_config()
    payload["rules"] = list_rules(APP.rules)
    payload["items_path"] = APP.items
    payload["has_items"] = os.path.exists(APP.items)
    payload["has_results"] = os.path.exists(APP.results)
    payload["has_report"] = os.path.exists(APP.report)
    return payload


def run_action(action, payload):
    temperature = float(payload.get("temperature", 0.0))
    seed = int(payload.get("seed", 0))
    common = argparse.Namespace(
        rules=APP.rules,
        items=APP.items,
        results=APP.results,
        fixed=APP.fixed,
        report=APP.report,
        temperature=temperature,
        seed=seed,
        approve=True,
    )
    adversary_provider, adversary_model = models.role_config("adversary")
    critic_provider, critic_model = models.role_config("critic")
    verifier_provider, verifier_model = models.role_config("verifier")
    dispute_provider, dispute_model = models.role_config("dispute")
    print(
        "Using adversary %s/%s, critic %s/%s, verifier %s/%s, dispute %s/%s"
        % (
            adversary_provider,
            adversary_model,
            critic_provider,
            critic_model,
            verifier_provider,
            verifier_model,
            dispute_provider,
            dispute_model,
        )
    )
    print("Target is one model, read from TARGET_PROVIDER and TARGET_MODEL.")
    if action == "generate":
        cli.cmd_generate(common)
    elif action == "approve":
        cli.cmd_review(common)
    elif action == "run":
        cli.cmd_run(common)
    elif action == "fix":
        cli.cmd_fix(common)
    elif action == "report":
        cli.cmd_report(common)
    elif action == "agent-run":
        common.report = APP.agent_report
        cli.cmd_agent_run(common)
    else:
        raise ValueError("Unknown action %r" % action)


def execute(action, payload):
    old = sys.stdout
    sys.stdout = Tee(old, APP.job.write)
    error = None
    try:
        run_action(action, payload)
    except (Exception, SystemExit) as exc:
        error = str(exc) or exc.__class__.__name__
        print("error: %s" % error)
    finally:
        sys.stdout = old
        APP.job.finish(error)


def start_job(action, payload):
    if action not in ("generate", "approve", "run", "fix", "report", "agent-run"):
        raise ValueError("Unknown action")
    if not APP.job.begin(action):
        raise RuntimeError("A job is already running")
    threading.Thread(target=execute, args=(action, payload), daemon=True).start()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._file(os.path.join(STATIC, "index.html"), "text/html; charset=utf-8")
            return
        routes = {
            "/api/meta": meta,
            "/api/items": lambda: items_view(APP.items),
            "/api/results": lambda: results_view(APP.results),
            "/api/job": APP.job.snapshot,
            "/api/report": lambda: {"markdown": read_text(APP.report), "path": APP.report},
            "/api/agent-report": lambda: {"markdown": read_text(APP.agent_report), "path": APP.agent_report},
        }
        if path not in routes:
            self._json(404, {"error": "Not found"})
            return
        try:
            self._json(200, routes[path]())
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            self._json(500, {"error": str(exc)})

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            payload = self._body()
        except ValueError as exc:
            self._json(400, {"error": str(exc)})
            return
        try:
            if path == "/api/config":
                applied = models.save_config(payload, APP.config_path)
                self._json(200, {"saved": applied, "config": models.public_config()})
                return
            if path == "/api/job":
                action = payload.get("action")
                start_job(action, payload)
                self._json(202, APP.job.snapshot())
                return
        except models.ConfigError as exc:
            self._json(400, {"error": str(exc)})
            return
        except (RuntimeError, ValueError, TypeError) as exc:
            self._json(409 if isinstance(exc, RuntimeError) else 400, {"error": str(exc)})
            return
        self._json(404, {"error": "Not found"})

    def _body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            raise ValueError("Request body is too large")
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            raise ValueError("Body must be JSON")
        if not isinstance(data, dict):
            raise ValueError("Body must be a JSON object")
        return data

    def _json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path, content_type):
        if not os.path.isfile(path):
            self._json(500, {"error": "UI file is missing"})
            return
        with open(path, "rb") as f:
            body = f.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def serve(host="127.0.0.1", port=8765, open_browser=False, block=True, load_config=True):
    if load_config:
        models.load_saved_config(APP.config_path)
    httpd = ThreadingHTTPServer((host, port), Handler)
    bound = httpd.server_address
    url = "http://%s:%s" % (bound[0], bound[1])
    print("Cliosight UI at %s" % url)
    print("Drafter, critic, and verifier choices apply to this server only. The target stays one model. The CLI is unchanged.")
    if open_browser:
        webbrowser.open(url)
    if not block:
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        return httpd
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        httpd.server_close()
    return httpd


def main(argv=None):
    parser = argparse.ArgumentParser(description="Serve the Cliosight UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true", help="open a browser tab")
    args = parser.parse_args(argv)
    serve(args.host, args.port, open_browser=args.open)


if __name__ == "__main__":
    main()
