"""Hobgoblin: check a scholarly paper for consistency and integrity.

  hobgoblin check PAPER.pdf [--consistency] [--integrity] [--threshold T] [--data FILE ...]
  hobgoblin status JOB
  hobgoblin fetch JOB [--out DIR]
  hobgoblin thresholds
  hobgoblin ui [--port 8700]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from .client import CHECKS, Client, ServiceError


def choose_threshold(c: Client) -> float:
    opts = c.thresholds()
    print("The integrity check needs a threshold, and you must choose it.\n"
          "A match is reported as generated data only if a match that strong arising by chance is\n"
          "at least this unlikely. Smaller numbers are stricter.\n")
    for i, o in enumerate(opts, 1):
        print(f"  {i}. {o['value']:g}  {o['meaning']}")
    if not sys.stdin.isatty():
        raise SystemExit("\nPass --threshold VALUE to choose one.")
    while True:
        s = input(f"\nChoose 1-{len(opts)}, or type a value: ").strip()
        try:
            if s.isdigit() and 1 <= int(s) <= len(opts):
                return opts[int(s) - 1]["value"]
            v = float(s)
            if v > 0:
                return v
        except ValueError:
            pass
        print("Not a choice.")


def save(c: Client, job: str, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    res = c.result(job)
    (out / "result.json").write_text(json.dumps(res, indent=1))
    (out / "report.html").write_text(c.report(job))
    print(f"Findings: {len(res.get('findings', []))}")
    print(f"Report: {out / 'report.html'}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="hobgoblin", description=__doc__.split("\n\n")[0])
    ap.add_argument("--server", help="service address (default: $HOBGOBLIN_SERVER)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    ck = sub.add_parser("check", help="submit a paper and wait for the report")
    ck.add_argument("paper", type=Path)
    ck.add_argument("--consistency", action="store_true", help="only the consistency check (default: both)")
    ck.add_argument("--integrity", action="store_true", help="only the integrity check (default: both)")
    ck.add_argument("--threshold", type=float, help="integrity threshold you choose (asked if omitted)")
    ck.add_argument("--data", nargs="*", type=Path, default=[], help="the paper's data files, if you have them")
    ck.add_argument("--out", type=Path, help="where to save the report (default: hobgoblin-<paper>/)")
    ck.add_argument("--no-wait", action="store_true", help="submit and print the job ID")
    st = sub.add_parser("status")
    st.add_argument("job")
    fe = sub.add_parser("fetch")
    fe.add_argument("job")
    fe.add_argument("--out", type=Path, default=None)
    sub.add_parser("thresholds")
    ui = sub.add_parser("ui", help="a local web page for submitting papers")
    ui.add_argument("--port", type=int, default=8700)
    a = ap.parse_args(argv)

    c = Client(a.server)
    try:
        if a.cmd == "thresholds":
            for o in c.thresholds():
                print(f"{o['value']:g}  {o['meaning']}")
        elif a.cmd == "status":
            print(json.dumps(c.status(a.job), indent=1))
        elif a.cmd == "fetch":
            save(c, a.job, a.out or Path(f"hobgoblin-{a.job[:8]}"))
        elif a.cmd == "ui":
            from .ui import run
            run(c, a.port)
        elif a.cmd == "check":
            if not a.paper.is_file():
                raise SystemExit(f"No such file: {a.paper}")
            checks = [k for k in CHECKS if getattr(a, k)] or list(CHECKS)
            thr = a.threshold
            if "integrity" in checks and thr is None:
                thr = choose_threshold(c)
            job = c.submit(a.paper, checks, thr, a.data)
            print(f"Submitted. Job {job['id']}")
            if a.no_wait:
                return 0
            last = None
            while True:
                s = c.status(job["id"])
                if s["state"] != last:
                    print(f"  {time.strftime('%H:%M:%S')} {s['state']}", flush=True)
                    last = s["state"]
                if s["state"] == "failed":
                    raise SystemExit(f"The check failed: {s.get('error', 'no reason given')}")
                if s["state"] == "done":
                    break
                time.sleep(10)
            save(c, job["id"], a.out or Path(f"hobgoblin-{a.paper.stem}"))
    except ServiceError as e:
        raise SystemExit(f"The service refused: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
