"""Talks to the Hobgoblin service. Standard library only."""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

CHECKS = ("consistency", "integrity")
REPO = "https://github.com/JamesRothering/Hobgoblin"
CONFIG = Path(os.environ.get("HOBGOBLIN_CONFIG") or
              Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "hobgoblin" / "config.json")
SETTINGS = ("server", "token", "model", "model_key")
NO_SERVER = ("Hobgoblin needs a service address and a token, and you get them by asking.\n"
             "Run 'hobgoblin request' to open an access request, then 'hobgoblin config' with what you're sent.")


def load_config() -> dict:
    try:
        return {k: v for k, v in json.loads(CONFIG.read_text()).items() if k in SETTINGS and v}
    except (OSError, ValueError):
        return {}


def save_config(cfg: dict) -> Path:
    """Saved readable only by you: it holds your token and any model key."""
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump({k: v for k, v in cfg.items() if k in SETTINGS and v}, f, indent=1)
    tmp.replace(CONFIG)
    return CONFIG


class ServiceError(Exception):
    def __init__(self, code: int, body: dict):
        super().__init__(body.get("error", f"HTTP {code}"))
        self.code, self.body = code, body


class Client:
    """Settings come from, in order: arguments, HOBGOBLIN_* environment variables, the config file."""

    def __init__(self, server: str | None = None, token: str | None = None, timeout: float = 120):
        cfg = load_config()
        server = server or os.environ.get("HOBGOBLIN_SERVER") or cfg.get("server")
        if not server:
            raise SystemExit(NO_SERVER)
        self.base = server.rstrip("/") + "/v1"
        self.token = token if token is not None else os.environ.get("HOBGOBLIN_TOKEN") or cfg.get("token")
        self.model = os.environ.get("HOBGOBLIN_MODEL") or cfg.get("model")
        self.model_key = os.environ.get("HOBGOBLIN_MODEL_KEY") or cfg.get("model_key")
        self.timeout = timeout

    def _call(self, path: str, body: dict | None = None, raw: bool = False):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method="POST" if data else "GET",
                                     headers={"Content-Type": "application/json"})
        if self.token:
            req.add_header("Authorization", f"Bearer {self.token}")
        if data and path == "/jobs" and self.model_key:     # your own key, for this job only
            req.add_header("X-Model-Key", self.model_key)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                payload = r.read()
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read().decode())
            except ValueError:
                err = {"error": f"HTTP {e.code}"}
            if e.code == 401:
                err["error"] = (f"{err.get('error', 'not authorised')}. Check the token you were sent "
                                "('hobgoblin config --token ...'); if you don't have one, run 'hobgoblin request'.")
            raise ServiceError(e.code, err) from None
        except urllib.error.URLError as e:
            raise SystemExit(f"Can't reach the Hobgoblin service at {self.base}: {e.reason}") from None
        return payload.decode() if raw else json.loads(payload)

    def checks(self) -> list[dict]:
        return self._call("/checks")["checks"]

    def thresholds(self) -> list[dict]:
        return self._call("/thresholds")["thresholds"]

    def whoami(self) -> str:
        return self._call("/whoami")["user"]

    def submit_body(self, body: dict) -> dict:
        if self.model and not body.get("model"):
            body = {**body, "model": self.model}
        return self._call("/jobs", body)

    def submit(self, paper: Path, checks=CHECKS, threshold: float | None = None, data_files=()) -> dict:
        enc = lambda p: {"filename": Path(p).name, "content_b64": base64.b64encode(Path(p).read_bytes()).decode()}
        return self.submit_body({"paper": enc(paper), "checks": list(checks), "threshold": threshold,
                                 "data_files": [enc(p) for p in data_files]})

    def status(self, job: str) -> dict:
        return self._call(f"/jobs/{job}")

    def result(self, job: str) -> dict:
        return self._call(f"/jobs/{job}/result")

    def report(self, job: str) -> str:
        return self._call(f"/jobs/{job}/report", raw=True)


def request_url(name: str = "", paper: str = "", doi: str = "") -> str:
    """The access-request form on GitHub, with what you've told us filled in."""
    from urllib.parse import urlencode
    q = {"template": "access-request.yml", "title": f"Access request: {name or 'your name'}"}
    if name:
        q["name"] = name
    if paper or doi:
        q["paper"] = "\n".join(x for x in (paper, doi) if x)
    return f"{REPO}/issues/new?{urlencode(q)}"
