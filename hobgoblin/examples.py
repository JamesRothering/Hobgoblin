"""The worked examples in GETTING-STARTED.md, so anyone can repeat them.

  hobgoblin example                 list them
  hobgoblin example NAME            fetch the files, check them, compare with our reference run
  hobgoblin example NAME --fetch    only fetch the files

Each file is fetched from its publisher and checked against the SHA-256 recorded here, so you
check exactly the bytes we checked. Our reference result is fetched from this repository.
"""
from __future__ import annotations

import hashlib
import json
import urllib.request
from collections import Counter
from pathlib import Path

SPEC = json.loads((Path(__file__).with_name("examples.json")).read_text())
UA = {"User-Agent": "hobgoblin-client"}


def _get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def fetch(name: str, into: Path) -> dict:
    ex = SPEC["examples"][name]
    into.mkdir(parents=True, exist_ok=True)
    for f in [ex["paper"], *ex["data"]]:
        p = into / f["name"]
        if not (p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == f["sha256"]):
            print(f"  fetching {f['name']}")
            blob = _get(f["url"])
            if hashlib.sha256(blob).hexdigest() != f["sha256"]:
                blob = _get(f"{SPEC['base']}/{name}/{f['name']}")    # our copy, where the licence allows
                if hashlib.sha256(blob).hexdigest() != f["sha256"]:
                    raise SystemExit(f"{f['name']}: the file at {f['url']} is not the one we checked "
                                     "(its SHA-256 differs). Download it yourself and compare.")
            p.write_bytes(blob)
        print(f"  {f['name']}  sha256 {f['sha256'][:12]}... ok")
    return ex


def reference(name: str) -> dict | None:
    try:
        return json.loads(_get(f"{SPEC['base']}/{name}/reference/result.json"))
    except Exception:
        return None


def compare(mine: dict, ref: dict | None) -> str:
    def tally(r):
        return Counter(f.get("verdict") or "-" for f in r.get("findings", []))
    a = tally(mine)
    lines = ["", "Verdicts        ours (reference)   yours"]
    if ref is None:
        lines.append("(couldn't fetch the reference result)")
        b = Counter()
    else:
        b = tally(ref)
    for k in sorted(set(a) | set(b)):
        lines.append(f"  {k:<14}{b.get(k, 0):>8}            {a.get(k, 0):>5}")
    lines.append(f"  {'total':<14}{sum(b.values()):>8}            {sum(a.values()):>5}")
    lines.append("Findings are worded afresh each run, so compare the reports side by side. "
                 "A later version may find more; that is the point of repeating the example.")
    return "\n".join(lines)
