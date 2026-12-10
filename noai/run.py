"""hobgoblin no-AI pipeline.

usage: python -m noai.run CASE_DIR --p1 PAPER1.pdf --p2 PAPER2.pdf [--out build/CASE] [--online] [--pdf]

Runs every deterministic check for the case, writes findings.json and report.html
(plus report.pdf with --pdf), and exits non-zero if any paper is below Level 1.
"""
import argparse
import datetime
import json
import os
import sys

from . import checks, quotes, refs, report
from .crops import make_crops


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('case_dir')
    ap.add_argument('--p1', required=True)
    ap.add_argument('--p2', required=True)
    ap.add_argument('--out')
    ap.add_argument('--online', action='store_true', help='re-check citations against Crossref')
    ap.add_argument('--pdf', action='store_true', help='also print report.pdf (needs Playwright + Chromium)')
    ap.add_argument('--chrome', help='path to a Chrome/Chromium binary for --pdf')
    ap.add_argument('--no-crops', action='store_true')
    a = ap.parse_args(argv)

    d = a.case_dir
    load = lambda f: json.load(open(os.path.join(d, f)))
    case = load('case.json')
    C = checks.Case(case, load('data/frames.json'), load('data/figures.json'))
    out = a.out or os.path.join('build', os.path.basename(os.path.normpath(d)))
    os.makedirs(out, exist_ok=True)
    pdfs = {'p1': a.p1, 'p2': a.p2}

    findings, steps = [], []
    for fn in (checks.check_tables, checks.check_counts, checks.check_figures):
        f, s = fn(C)
        findings += f
        steps += s
    f, frames = checks.check_frames(C)
    findings += f

    texts = {k: quotes.pdf_text(p) for k, p in pdfs.items()}
    qrows = []
    claims = load('data/claims.json')
    author = claims.get('_author', 'author not stated')
    for h in claims['findings']:
        ok = True
        for q in h['quotes']:
            r, _ = quotes.find(q['text'], texts[q['paper']])
            qrows.append(dict(finding=h['id'], paper=q['paper'], text=q['text'], ratio=r, ok=r >= 0.85))
            ok &= r >= 0.85
        findings.append(dict(id=h['id'], verdict=h['verdict'], scope=h['scope'], papers=h['papers'], where=h['where'],
                             title=h['title'], detail=h.get('detail', ''), fix=h['fix'], source='judgment', author=author,
                             quotes_ok=ok, crop=h.get('crop')))
    rf, rrows = refs.check(load('data/references.json')['entries'], online=a.online)
    findings += rf

    warnings = []
    if not a.no_crops:
        warnings = make_crops(os.path.join(d, 'data/crops.json'), pdfs, os.path.join(out, 'img'),
                              {k: v['sha256'] for k, v in case['papers'].items()})
    R = dict(case=case, findings=findings, steps=steps, frames=frames, quotes=qrows, refs=rrows, warnings=warnings,
             generated=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))
    json.dump(R, open(os.path.join(out, 'findings.json'), 'w'), indent=1, default=str)
    with open(os.path.join(out, 'report.html'), 'w') as fh:
        fh.write(report.render(R))
    if a.pdf:
        from .html2pdf import html_to_pdf
        html_to_pdf(os.path.join(out, 'report.html'), os.path.join(out, 'report.pdf'), a.chrome)

    levels = {k: report.rollup(findings, k) for k in case['papers']}
    for k, lvl in levels.items():
        print(f'{k.upper()}: Level {lvl} ({report.LEVELS[lvl - 1][1]})')
    tally = {}
    for f in findings:
        tally[f['verdict']] = tally.get(f['verdict'], 0) + 1
    print('findings:', ', '.join(f'{report.VERDICTS[k][0]} {n}' for k, n in sorted(tally.items(), key=lambda t: 'XDOMNU'.index(t[0]))))
    for w in warnings:
        print('warning:', w)
    print(f'report: {os.path.join(out, "report.html")}')
    return 0 if all(v == 1 for v in levels.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
