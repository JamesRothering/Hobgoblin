"""Render findings.json as an HTML report (prints cleanly to PDF). No AI: all text is
either fixed template text, machine-generated check output, or human-written case data."""
import html

VERDICTS = {
    'C': ('Correct', '#1a7f4b', 'Re-derived independently and matches exactly.'),
    'N': ('Correct, with note', '#5d7385', 'Correct in substance; wording or framing is loose.'),
    'M': ('Minor error', '#c27c0e', 'Wrong as printed, but intent recoverable and no conclusion depends on it.'),
    'O': ('Overstated', '#d4570f', 'Broader than the paper\'s own argument or data supports.'),
    'D': ('Does not follow', '#c8102e', 'Does not follow from what precedes it or from the evidence offered.'),
    'X': ('Contradicted', '#7a1440', 'The paper\'s own figures, its companion paper or the cited source state the opposite.'),
    'U': ('Unverifiable', '#8a8f98', 'Cannot be checked from the paper and reachable sources.'),
}
LEVELS = [
    (1, 'Totally correct', 'Only Correct and Correct-with-note.'),
    (2, 'Correct with minor errata', 'Adds Minor errors; nothing overstated, unsupported or contradicted.'),
    (3, 'Substantially correct, errata required', 'Any Overstated, or Does-not-follow / Contradicted outside the core.'),
    (4, 'Significant problems', 'A core claim does not follow or is contradicted, but is repairable.'),
    (5, 'Not sound', 'The core contribution fails. Never assigned automatically; a human must decide.'),
]


def rollup(findings, paper):
    lvl = 1
    for f in findings:
        if paper not in f['papers']:
            continue
        v, s = f['verdict'], f['scope']
        if v == 'M':
            lvl = max(lvl, 2)
        elif v == 'O':
            lvl = max(lvl, 3)
        elif v in 'DX':
            lvl = max(lvl, 4 if s == 'Core' else 3)
    return lvl


e = html.escape


def badge(v):
    name, col, _ = VERDICTS[v]
    return f'<span class="v" style="background:{col}">{e(name)}</span>'


def img(crop):
    return f'<img src="img/{e(crop)}.png" alt="{e(crop)}">' if crop else ''


CSS = """
body{margin:0;font:15px/1.5 system-ui,-apple-system,'Segoe UI',Inter,sans-serif;color:#121212;background:#fff}
main{max-width:1100px;margin:0 auto;padding:28px 20px 60px}
h1{font:700 32px/1.1 Georgia,serif;margin:0 0 10px}h2{font:700 23px/1.2 Georgia,serif;margin:36px 0 10px;border-top:2px solid #121212;padding-top:14px}
.meta{color:#555;font-size:13.5px}
table{border-collapse:collapse;width:100%;font-size:13.5px}th,td{border-bottom:1px solid #ddd;padding:7px 8px;vertical-align:top;text-align:left}th{border-bottom:2px solid #121212}
.v{display:inline-block;white-space:nowrap;color:#fff;font-weight:600;font-size:12px;padding:1px 7px;border-radius:3px}
.lv{display:grid;grid-template-columns:repeat(5,1fr);gap:4px;margin:10px 0}.lv div{background:#f2f5f7;padding:8px;font-size:13px;border-top:5px solid #999}.lv .on{outline:2px solid #121212;background:#fff}
img{max-width:100%;height:auto;border:1px solid #ddd;background:#fff}
.frame{display:grid;grid-template-columns:4em minmax(0,1.2fr) minmax(0,1fr) 9em;gap:12px;border-bottom:1px solid #ddd;padding:8px 0;font-size:13.5px}
.bad{background:#fff4f4}.src{color:#555;font-size:12px}
@media(max-width:700px){.frame{grid-template-columns:1fr}.lv{grid-template-columns:1fr}}
@media print{h2{break-before:auto}.frame,tr{break-inside:avoid}}
"""


def render(R):
    F = R['findings']
    papers = R['case']['papers']
    out = [f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
           f'<title>{e(R["case"]["title"])}: deterministic check</title><style>{CSS}</style></head><body><main>']
    out.append(f'<p class="meta">hobgoblin, no-AI pipeline. Every verdict below comes from a fixed rule applied to the case data, '
               f'or from the claims file (marked "judgment from claims.json", with its author). Generated {e(R["generated"])}.</p>')
    out.append(f'<h1>{e(R["case"]["title"])}</h1>')
    for k, p in papers.items():
        lvl = rollup(F, k)
        out.append(f'<h2>{k.upper()}: Level {lvl}, {e(LEVELS[lvl - 1][1])}</h2><p>{e(p["cite"])} <a href="{e(p["url"])}">{e(p["url"])}</a></p>')
        out.append('<div class="lv">' + ''.join(
            f'<div class="{"on" if n == lvl else ""}"><b>Level {n}</b><br>{e(t)}</div>' for n, t, _ in LEVELS) + '</div>')
    for w in R.get('warnings', []):
        out.append(f'<p style="color:#c8102e"><b>Warning:</b> {e(w)}</p>')
    out.append('<h2>Verdict scale and roll-up rule</h2><table><tr><th>Verdict</th><th>Standard</th></tr>' +
               ''.join(f'<tr><td>{badge(k)}</td><td>{e(d)}</td></tr>' for k, (_, _, d) in VERDICTS.items()) + '</table>')
    out.append('<table style="margin-top:12px"><tr><th>Level</th><th>Rule</th></tr>' +
               ''.join(f'<tr><td>{n}. {e(t)}</td><td>{e(r)}</td></tr>' for n, t, r in LEVELS) + '</table>')
    out.append(f'<h2>Findings ({len(F)})</h2><table><tr><th>Verdict</th><th>Scope</th><th>Paper</th><th>Where</th><th>Finding</th><th>Fix</th><th>Basis</th></tr>')
    order = 'XDOMNU'
    for f in sorted(F, key=lambda f: (order.index(f['verdict']), f['id'])):
        basis = ('machine check' if f['source'] == 'machine' else
                 f'judgment from claims.json ({f.get("author", "author not stated")}); ' +
                 ('quoted phrases found in the paper' if f.get('quotes_ok', True) else 'QUOTE NOT FOUND'))
        out.append(f'<tr><td>{badge(f["verdict"])}</td><td>{e(f["scope"])}</td><td>{e(", ".join(p.upper() for p in f["papers"]))}</td>'
                   f'<td>{e(f["where"])}</td><td><b>{e(f["title"])}</b><br><span class="src">{e(f.get("detail", ""))}</span>'
                   f'{"<br>" + img(f["crop"]) if f.get("crop") else ""}</td><td>{e(f["fix"])}</td><td class="src">{e(basis)}</td></tr>')
    out.append('</table>')
    out.append('<h2>Tables, counts and figures</h2>')
    for s in R['steps']:
        out.append(f'<div class="frame {"bad" if s["verdict"] in "MODX" else ""}"><div>{badge(s["verdict"])}</div>'
                   f'<div>{img(s.get("crop"))}</div><div><b>{e(s["item"])}</b> <span class="src">{e(s["where"])}</span><br>{e(s["result"])}</div><div></div></div>')
    for ex, rows in R['frames'].items():
        out.append(f'<h2>Trace frames: {e(ex)}</h2>')
        for r in rows:
            crop = 'PFOREST2' if r['id'] == 'listing' and ex == 'ex1' else (r['id'] if r['id'] != 'listing' else None)
            out.append(f'<div class="frame {"bad" if r["verdict"] in "MODX" else ""}"><div><b>{e(r["id"])}</b></div><div>{img(crop)}</div>'
                       f'<div>{e(r["result"])}</div><div>{badge(r["verdict"])}</div></div>')
    out.append('<h2>Quoted phrases found in the papers\' text</h2><table><tr><th>Finding</th><th>Paper</th><th>Phrase</th><th>Match</th></tr>')
    for q in R['quotes']:
        out.append(f'<tr><td>{e(q["finding"])}</td><td>{e(q["paper"].upper())}</td><td>{e(q["text"])}</td>'
                   f'<td>{"found" if q["ok"] else "NOT FOUND"} ({q["ratio"]:.2f})</td></tr>')
    out.append('</table><h2>References</h2><table><tr><th>Work</th><th>Paper</th><th>Check</th><th>Verdict</th></tr>')
    for r in R['refs']:
        out.append(f'<tr><td>{e(r["title"])}<br><a class="src" href="{e(r["source"])}">{e(r["source"])}</a></td>'
                   f'<td>{e(", ".join(p.upper() for p in r["papers"]))}</td><td>{e(r["result"])}<br><span class="src">{e(r["note"])}</span></td><td>{badge(r["verdict"])}</td></tr>')
    out.append('</table></main></body></html>')
    return '\n'.join(out)
