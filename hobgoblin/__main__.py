"""Hobgoblin: check a scholarly paper for consistency and integrity.

  hobgoblin request [--name NAME] [--paper TITLE] [--doi DOI]   ask for access (opens a form)
  hobgoblin config [--server URL] [--token T] [--model M] [--model-key K | --no-model-key]
  hobgoblin whoami
  hobgoblin example [NAME] [--fetch]                         repeat a worked example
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
import webbrowser
from pathlib import Path


from .client import CHECKS, CONFIG, Client, ServiceError, load_config, request_url, save_config
DEFAULT_MODEL = "the service's default"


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
    rq = sub.add_parser("request", help="ask for access: opens the request form on GitHub")
    rq.add_argument("--name", default="")
    rq.add_argument("--paper", default="", help="the paper's title")
    rq.add_argument("--doi", default="", help="its DOI or a link to it")
    cf = sub.add_parser("config", help="save your service address, token and model settings")
    cf.add_argument("--server", dest="cfg_server", help="the service address you were sent")
    cf.add_argument("--token", help="the token you were sent")
    cf.add_argument("--model", help="model to run your checks, e.g. claude-opus-5-5 (default: the service's)")
    cf.add_argument("--model-key", help="your own Anthropic API key: your checks run on it and you pay")
    cf.add_argument("--no-model-key", action="store_true", help="forget your model key; the service pays")
    sub.add_parser("whoami", help="check that your address and token work")
    ex = sub.add_parser("example", help="repeat one of the worked examples in GETTING-STARTED.md")
    ex.add_argument("name", nargs="?")
    ex.add_argument("--fetch", action="store_true", help="only download and verify the files")
    ui = sub.add_parser("ui", help="a local web page for submitting papers")
    ui.add_argument("--port", type=int, default=8700)
    a = ap.parse_args(argv)

    if a.cmd == "request":
        url = request_url(a.name, a.paper, a.doi)
        print("Fill in the form at\n  " + url + "\nand submit it. You'll be sent an address and a token.")
        try:
            webbrowser.open(url)
        except Exception:
            pass
        return 0
    if a.cmd == "config":
        cfg = load_config()
        given = {"server": a.cfg_server or a.server, "token": a.token, "model": a.model, "model_key": a.model_key}
        cfg.update({k: v for k, v in given.items() if v})
        if a.no_model_key:
            cfg.pop("model_key", None)
        if any(given.values()) or a.no_model_key:
            print(f"Saved to {save_config(cfg)} (readable only by you).")
        show = lambda v: (v[:6] + "..." + v[-4:]) if v and len(v) > 12 else (v or "")
        print(f"  server     {cfg.get('server', '(not set: run hobgoblin request)')}\n"
              f"  token      {show(cfg.get('token')) or '(not set)'}\n"
              f"  model      {cfg.get('model') or DEFAULT_MODEL}\n"
              f"  model key  {show(cfg.get('model_key')) or 'none: the service pays for the model'}")
        return 0

    if a.cmd == "ui":       # starts even when nothing is set up, so you can enter your settings there
        from .ui import run
        run(None, a.port, a.server)
        return 0
    if a.cmd == "example":
        from . import examples
        if not a.name:
            for k, v in examples.SPEC["examples"].items():
                print(f"  {k:<10} {v['title']}")
            print("Run: hobgoblin example NAME")
            return 0
        if a.name not in examples.SPEC["examples"]:
            raise SystemExit(f"No example {a.name!r}. Run 'hobgoblin example' to list them.")
        d = Path(f"hobgoblin-example-{a.name}")
        print(f"Example {a.name}: files in {d}/")
        ex = examples.fetch(a.name, d)
        if a.fetch:
            return 0
        a.cmd, a.paper, a.data = "check", d / ex["paper"]["name"], [d / f["name"] for f in ex["data"]]
        a.threshold, a.no_wait, a.out = ex["threshold"], False, d / "report"
        for k in ("consistency", "integrity"):
            setattr(a, k, k in ex["checks"] and len(ex["checks"]) == 1)
        print(f"Checking with the example's settings: checks {', '.join(ex['checks'])}, threshold {ex['threshold']:g}")

    c = Client(a.server)
    try:
        if a.cmd == "whoami":
            print(f"Connected to {c.base[:-3]} as {c.whoami()}.")
        elif a.cmd == "thresholds":
            for o in c.thresholds():
                print(f"{o['value']:g}  {o['meaning']}")
        elif a.cmd == "status":
            print(json.dumps(c.status(a.job), indent=1))
        elif a.cmd == "fetch":
            save(c, a.job, a.out or Path(f"hobgoblin-{a.job[:8]}"))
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
            if getattr(a, "name", None) and a.out and a.out.parent.name == f"hobgoblin-example-{a.name}":
                from . import examples
                print(examples.compare(json.loads((a.out / "result.json").read_text()),
                                       examples.reference(a.name)))
                print(f"Our reference report: https://github.com/JamesRothering/Hobgoblin/tree/main/examples/{a.name}/reference")
    except ServiceError as e:
        raise SystemExit(f"The service refused: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
