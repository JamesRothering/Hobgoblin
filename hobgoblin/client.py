"""Talks to the Hobgoblin service. Standard library only."""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

CHECKS = ("consistency", "integrity")


class ServiceError(Exception):
    def __init__(self, code: int, body: dict):
        super().__init__(body.get("error", f"HTTP {code}"))
        self.code, self.body = code, body


class Client:
    def __init__(self, server: str | None = None, token: str | None = None, timeout: float = 120):
        server = server or os.environ.get("HOBGOBLIN_SERVER")
        if not server:
            raise SystemExit("Set HOBGOBLIN_SERVER (or pass --server) to the address of the Hobgoblin service.")
        self.base = server.rstrip("/") + "/v1"
        self.token = token if token is not None else os.environ.get("HOBGOBLIN_TOKEN")
        self.timeout = timeout

    def _call(self, path: str, body: dict | None = None, raw: bool = False):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method="POST" if data else "GET",
                                     headers={"Content-Type": "application/json"})
        if self.token:
            req.add_header("Authorization", f"Bearer {self.token}")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                payload = r.read()
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read().decode())
            except ValueError:
                err = {"error": f"HTTP {e.code}"}
            raise ServiceError(e.code, err) from None
        except urllib.error.URLError as e:
            raise SystemExit(f"Can't reach the Hobgoblin service at {self.base}: {e.reason}") from None
        return payload.decode() if raw else json.loads(payload)

    def checks(self) -> list[dict]:
        return self._call("/checks")["checks"]

    def thresholds(self) -> list[dict]:
        return self._call("/thresholds")["thresholds"]

    def submit_body(self, body: dict) -> dict:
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
