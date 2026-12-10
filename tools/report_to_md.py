"""Make a Markdown copy of the HTML report that renders on GitHub.

usage: python tools/report_to_md.py REPORT_DIR CROPS_DIR
  REPORT_DIR  folder holding the report's index.html (e.g. cases/tomita-glr/report-ai)
  CROPS_DIR   folder of figure crops made by `make check` (e.g. build/tomita-glr/img)

Writes into REPORT_DIR:
  REPORT.md        the report
  badges/*.svg     coloured verdict badges (GitHub strips inline colour, but shows SVG images)
  img/             copies of the crops (frames, figures)
  img-annotated/   the finding figures with the red-pen boxes, circles and arrows burned in

Needs Node.js (to read the report's data straight out of index.html) and Pillow.
"""
import json
import os
import re
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

COLOURS = {'C': '#1a7f4b', 'N': '#5d7385', 'M': '#c27c0e', 'O': '#d4570f', 'D': '#c8102e',
           'X': '#7a1440', 'U': '#8a8f98', 'K': '#8a8f98'}
LEVEL_COLOURS = ['#1a7f4b', '#c9a227', '#d4570f', '#c8102e', '#7a1440']
PEN = (208, 2, 27)


def extract(html):
    """Run the report's own script in Node with a stub document, and dump its data."""
    script = html.split('<script>\n{', 1)[1].rsplit('}\n</script>', 1)[0]
    js = ('const document={getElementById:()=>({set innerHTML(v){}})};\n{' + script +
          'console.log(JSON.stringify({V,F,ex1,ex2,ex3,exF,c1,c2,xr,r1,r2,scale,levels}));\n}')
    out = subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def md(s):
    """Report snippets are small HTML fragments; keep tags GitHub allows, flatten the rest."""
    s = re.sub(r'<p class="pp">(.*?)</p>', r'<i>\1</i><br>', s)
    s = re.sub(r'</?p>', '', s)
    s = s.replace('|', '\\|').replace('\n', ' ')
    return s.strip()


def badge_svg(text, colour):
    w = 12 + int(len(text) * 6.6)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="20" role="img" aria-label="{text}">'
            f'<rect rx="3" width="{w}" height="20" fill="{colour}"/>'
            f'<text x="{w / 2}" y="14" fill="#fff" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11" '
            f'font-weight="bold" text-anchor="middle">{text}</text></svg>\n')


def annotate(src, dst, f):
    im = Image.open(src).convert('RGB')
    sx, sy = im.width / f['W'], im.height / f['H']
    d = ImageDraw.Draw(im)
    lw = max(3, round(im.width / 300))
    try:
        font = ImageFont.truetype('DejaVuSans-Bold.ttf', max(14, lw * 5))
    except OSError:
        font = ImageFont.load_default()

    def pin(x, y, n):
        r = max(11, lw * 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=PEN, outline='white', width=2)
        d.text((x, y), str(n), fill='white', font=font, anchor='mm')

    def dashed(p, q, dash=12):
        (x1, y1), (x2, y2) = p, q
        L = max(1, ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5)
        k = 0
        while k < L:
            a, b = k / L, min(k + dash, L) / L
            d.line([(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a), (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b)], fill=PEN, width=lw)
            k += 2 * dash

    for m in f['marks']:
        if 'b' in m or 'd' in m:
            x, y, w, h = m.get('b') or m.get('d')
            box = [x * sx, y * sy, (x + w) * sx, (y + h) * sy]
            if 'd' in m:
                for p, q in [((box[0], box[1]), (box[2], box[1])), ((box[2], box[1]), (box[2], box[3])),
                             ((box[2], box[3]), (box[0], box[3])), ((box[0], box[3]), (box[0], box[1]))]:
                    dashed(p, q, 8)
            else:
                d.rectangle(box, outline=PEN, width=lw)
            if m.get('n'):
                pin(box[0], box[1], m['n'])
        if 'c' in m:
            cx, cy, r = m['c']
            d.ellipse([(cx - r) * sx, (cy - r) * sy, (cx + r) * sx, (cy + r) * sy], outline=PEN, width=lw)
            pin((cx - r) * sx, (cy - r) * sy, m['n'])
        if 'l' in m:
            x1, y1, x2, y2 = m['l']
            dashed((x1 * sx, y1 * sy), (x2 * sx, y2 * sy))
        if 'a' in m:
            x1, y1, x2, y2 = [v * s for v, s in zip(m['a'], (sx, sy, sx, sy))]
            d.line([(x1, y1), (x2, y2)], fill=PEN, width=lw + 1)
            L = max(1, ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5)
            ux, uy, hl = (x2 - x1) / L, (y2 - y1) / L, lw * 6
            d.polygon([(x2, y2), (x2 - ux * hl - uy * hl / 2, y2 - uy * hl + ux * hl / 2),
                       (x2 - ux * hl + uy * hl / 2, y2 - uy * hl - ux * hl / 2)], fill=PEN)
    im.save(dst, optimize=True)


def main(rdir, crops):
    D = extract(open(os.path.join(rdir, 'index.html'), encoding='utf-8').read())
    V = D['V']
    os.makedirs(os.path.join(rdir, 'badges'), exist_ok=True)
    for k, (name, _) in V.items():
        open(os.path.join(rdir, 'badges', f'{k}.svg'), 'w').write(badge_svg(name, COLOURS[k]))
    for i, l in enumerate(D['levels']):
        open(os.path.join(rdir, 'badges', f'L{i + 1}.svg'), 'w').write(badge_svg(f'{l[1]}: {l[2]}', LEVEL_COLOURS[i]))
    for sub in ('img', 'img-annotated'):
        os.makedirs(os.path.join(rdir, sub), exist_ok=True)
    for name in os.listdir(crops):
        shutil.copy(os.path.join(crops, name), os.path.join(rdir, 'img', name))
    for f in D['F']:
        if f.get('img'):
            annotate(os.path.join(crops, f['img'] + '.png'), os.path.join(rdir, 'img-annotated', f['id'] + '.png'), f)

    b = lambda k: f'![{V[k][0]}](badges/{k}.svg)'
    L = []
    w = L.append
    w('# Both Tomita papers are substantially correct, but neither is totally correct\n')
    w('*PaperChecker verification report, Phase 1 (internal consistency, worked examples, figures against text, '
      'cross-paper comparison, cited references). Prepared 9 December 2026. Markdown copy of `index.html`; '
      'images are rebuilt from your own PDFs by `make report-md`.*\n')
    w('The algorithm, its parsing table, and almost every one of the 50 printed trace frames check out against an '
      'independent re-run. What fails is reporting: the final parse forest printed in both papers does not match the '
      'trace it summarises, several figures carry wrong labels, and the 1987 paper overstates its grammar coverage and '
      'draws two empirical conclusions its own figures do not show. Every error is fixable by erratum; none overturns '
      'the algorithm.\n')
    w('| | Roll-up | Findings |\n|---|---|---|')
    for key, label in (('P1', 'Paper 1 (1985), IJCAI-85'), ('P2', 'Paper 2 (1987), Computational Linguistics')):
        ticks = ' '.join(f'[{f["id"]}](#{f["id"].lower()})' for f in sorted(
            [f for f in D['F'] if key in f['p']], key=lambda f: 'XDOMNU'.index(f['v'])))
        w(f'| **{label}** | ![Level 3](badges/L3.svg) | {ticks} |')
    w('')
    w('## Verdict scale\n')
    w('| Verdict | Standard it must meet | Example from these papers |\n|---|---|---|')
    for k, std, ex in D['scale']:
        w(f'| {b(k)} | {md(std)} | {md(ex)} |')
    w('\n**Scope.** *Core*: the stated contribution (correctness, grammar coverage, complexity). *Supporting*: worked '
      'examples, experiments, comparisons. *Presentation*: labels, captions, wording, references.\n')
    w('**Roll-up.** A paper\'s level is the worst level any of its findings triggers. Only Level 1 means "totally correct".\n')
    w('| Level | Rule |\n|---|---|')
    for i, l in enumerate(D['levels']):
        w(f'| ![{l[1]}](badges/L{i + 1}.svg){" ◀ both papers" if i == 2 else ""} | {md(l[3])} |')
    w('\n## Findings register\n')
    w('| ID | Verdict | Scope | Paper | Where | Finding | Fix |\n|---|---|---|---|---|---|---|')
    for f in D['F']:
        w(f'| [{f["id"]}](#{f["id"].lower()}) | {b(f["v"])} | {f["s"]} | {f["p"]} | {md(f["w"])} | {md(f["t"])} | {md(f["fix"])} |')
    w('\n## Findings in detail\n')
    for f in D['F']:
        w(f'### {f["id"]}\n')
        w(f'{b(f["v"])} **{md(f["t"])}**  \n*{f["s"]} · {f["p"]} · {md(f["w"])}*\n')
        if f.get('img'):
            w(f'<img src="img-annotated/{f["id"]}.png" alt="{f["id"]} figure" width="760">\n')
            w(f'<sub>{md(f["cap"])}</sub>\n')
        for head, k in (('What the paper says', 'says'), ('What the check found', 'check'), ('Why it matters', 'why'),
                        ('Suggested erratum', 'fix'), ('Confidence', 'conf')):
            w(f'**{head}.** {md(f[k])}\n')
    for title, rows in (('Worked example 1: "I saw a man in the park with a telescope"', D['ex1']),
                        ('Worked example 2: "That information is important is doubtful"', D['ex2']),
                        ('Worked example 3: "I * a *" (unknown words)', D['ex3']),
                        ('Figures and tables', D['exF'])):
        w(f'\n## {title}\n')
        w('| # | Printed frame | What the paper says, and what the check found | Verdict |\n|---|---|---|---|')
        for r in rows:
            link = f'<br>[{r[4]}](#{r[4].lower()})' if len(r) > 4 and r[4] else ''
            w(f'| {r[0]} | <img src="img/{r[1]}.png" width="420"> | {md(r[2])} | {b(r[3])}{link} |')
    w('\n## Claims inventory\n')
    for title, rows in (('Paper 1 (1985)', D['c1']), ('Paper 2 (1987)', D['c2'])):
        w(f'### {title}\n\n| Where | Claim | Verdict | Basis |\n|---|---|---|---|')
        for r in rows:
            w(f'| {md(r[0])} | {md(r[1])} | {b(r[2])} | {md(r[3])} |')
        w('')
    w('## Paper 2 extends Paper 1; it contradicts it once\n')
    w('| Topic | Paper 1 (1985) | Paper 2 (1987) | Relationship |\n|---|---|---|---|')
    for r in D['xr']:
        w(f'| **{md(r[0])}** | {md(r[1])} | {md(r[2])} | {md(r[3])} |')
    w('\n## Cited references\n')
    w('"Not checked" means the entry was not compared with a public record in this pass, not that it is wrong. '
      'Sources are listed in [REFERENCES.md](../../../REFERENCES.md).\n')
    for title, rows in (('Paper 1 reference list', D['r1']), ('Paper 2 reference list', D['r2'])):
        w(f'### {title}\n\n| Ref | Cited for | Record | Attribution | Verdict |\n|---|---|---|---|---|')
        for r in rows:
            w(f'| {md(r[0])} | {md(r[1])} | {md(r[2])} | {md(r[3])} | {b(r[4])} |')
        w('')
    w('## Phase 2 leads (not yet verified)\n')
    w('- P1 §6.1 says the algorithm handles ε-grammars. Later GLR work (Nozohoor-Farshi; Scott & Johnstone\'s right-nulled GLR) '
      'reports that the original formulation mishandles some grammars with ε-rules and hidden left recursion.')
    w('- Both papers assert polynomial time without proof. Complexity analyses of Tomita\'s algorithm (Johnson; Kipps 1988) '
      'bear on P1\'s O(n⁵) remark for its Fig. 20.')
    w('- Later shared packed forest constructions on Earley recognisers (e.g., Scott 2008) bear on how general P1 §6.3\'s critique is.\n')
    open(os.path.join(rdir, 'REPORT.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(f'wrote {rdir}/REPORT.md, {len(os.listdir(os.path.join(rdir, "badges")))} badges, '
          f'{len(os.listdir(os.path.join(rdir, "img-annotated")))} annotated figures')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
