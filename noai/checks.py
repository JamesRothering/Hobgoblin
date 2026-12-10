"""Deterministic checks for a case. No AI: every verdict here comes from a rule applied
to the case data (grammar, printed tables, transcribed figures) and the reference parser."""
import math
from collections import Counter

from .glr import Parser, load_table, canonical, count_trees, spans
from .grammar import build_slr, compare_tables, conflicts, count_parses, earley_defect_counts, norm_rules

SCOPE_OF = {'frame': 'Presentation', 'listing': 'Supporting', 'figure': 'Presentation'}


def finding(fid, verdict, scope, papers, where, title, detail, fix, source='machine', crop=None):
    return dict(id=fid, verdict=verdict, scope=scope, papers=papers, where=where, title=title,
                detail=detail, fix=fix, source=source, crop=crop)


class Case:
    def __init__(self, case, frames, figures):
        self.case, self.frames, self.figures = case, frames, figures
        self.tables = {g: load_table(v['printed_table']) for g, v in case['grammars'].items()}

    def sentence(self, key):
        s = self.case['sentences'][key]
        g = self.case['grammars'][s['grammar']]
        words = s['text'].split()
        return s['grammar'], g, words, [g['lexicon'][w] for w in words]

    def run(self, key):
        gname, g, words, cats = self.sentence(key)
        A, GT = self.tables[gname]
        p = Parser(g['rules'], A, GT, words, cats)
        root = p.parse()
        return p, root


# ---- table ------------------------------------------------------------------

def check_tables(C):
    out, steps = [], []
    for gname, g in C.case['grammars'].items():
        built = build_slr(g['rules'], g['start'])
        mapping, diffs = compare_tables(built, C.tables[gname])
        v = 'C' if not diffs else 'M'
        steps.append(dict(item=f'Table for {gname}', where=g['where'], verdict=v,
                          result=('Rebuilt SLR(1) table matches the printed one up to state numbering '
                                  f'({len(mapping)} states).') if not diffs else '; '.join(diffs)))
        if diffs:
            out.append(finding(f'M-table-{gname}', 'M', 'Supporting', ['p1', 'p2'], g['where'],
                               f'Printed table for {gname} differs from the table built from the grammar',
                               '; '.join(diffs), 'Correct the table entries listed'))
    tc = C.figures.get('table_conflicts')
    if tc:
        got = [list(x) for x in conflicts(C.tables[tc['grammar']][0])]
        ok = sorted(map(tuple, got)) == sorted(map(tuple, tc['claimed']))
        steps.append(dict(item='Multiple entries in the table', where=tc['where'], verdict='C' if ok else 'D',
                          result=f'Conflicts at {got}; claimed {tc["claimed"]}.'))
    return out, steps


# ---- parse counts -----------------------------------------------------------

def check_counts(C):
    out, steps = [], []
    for key, s in C.case['sentences'].items():
        gname, g, words, cats = C.sentence(key)
        n = count_parses(g['rules'], g['start'], [tuple(c) for c in cats])
        p, root = C.run(key)
        m = count_trees(p.nodes, root) if root is not None else 0
        ok = n == s['claimed_parses'] == m
        steps.append(dict(item=f'Number of parses: "{s["text"]}"', where=s['where'], verdict='C' if ok else 'D',
                          result=f'Brute force {n}; reference parser forest encodes {m}; paper says {s["claimed_parses"]}.'))
        if not ok:
            out.append(finding(f'D-count-{key}', 'D', 'Supporting', ['p1', 'p2'], s['where'],
                               f'Parse count for "{s["text"]}" is wrong',
                               f'Brute force gives {n}, paper says {s["claimed_parses"]}.', 'Correct the count'))
    ed = C.figures.get('earley_defect')
    if ed:
        for c in ed['claims']:
            corr, enc = earley_defect_counts(c['n'])
            ok = (corr, enc) == (c['correct'], c['encoded'])
            steps.append(dict(item=f'Earley representation of x^{c["n"]}', where=ed['where'], verdict='C' if ok else 'D',
                              result=f'{enc} trees encoded, {corr} correct; paper says {c["encoded"]} and {c["correct"]}.'))
    return out, steps


# ---- trace frames -----------------------------------------------------------

def _printed_nodes(ex):
    """Printed node table -> objects compatible with glr.spans/canonical."""
    class N:
        pass
    nodes = []
    for k in sorted(ex['nodes'], key=int):
        lab, val = ex['nodes'][k]
        n = N()
        n.id, n.label = int(k), lab
        if isinstance(val, int):
            n.word, n.pos, n.alts = lab, val, []
        else:
            n.word, n.pos, n.alts = None, None, [tuple(a) for a in val]
        nodes.append(n)
    return nodes


def check_frames(C):
    out, rows = [], {}
    for exkey, ex in C.frames['examples'].items():
        gname, g, words, cats = C.sentence(ex['sentence'])
        A, GT = C.tables[gname]
        rules = norm_rules(g['rules'])
        rhs_of = {}
        for l, r in rules.values():
            rhs_of.setdefault(l, set()).add(r)
        p, root = C.run(ex['sentence'])
        ref = canonical(p.nodes, root)
        rsp = spans(p.nodes)
        created = {(n.label, rsp[n.id]) for n in p.nodes if n.word is None}  # includes branches that later die
        pn = _printed_nodes(ex)
        sp = spans(pn)
        sig = lambda i: (pn[i].label, sp[i])
        allcats = cats + [['$']]
        bad_frames = []
        res = []
        for fr in ex['frames']:
            problems = []
            nxt = allcats[fr['next']]
            for ls, nid, rs in fr['edges']:
                n = pn[nid]
                if n.word is not None:
                    if f'sh{rs}' not in A.get(ls, {}).get(n.label, []):
                        problems.append(f'edge {ls} -[{nid}]-> {rs}: table has no shift to {rs} from {ls} on {n.label}')
                else:
                    want = GT.get(ls, {}).get(n.label)
                    if want != rs:
                        problems.append(f'edge {ls} -[{nid} {n.label}]-> {rs}: goto({ls}, {n.label}) is {want}, not {rs}')
                    if sig(nid) not in created:
                        problems.append(f'node {nid} {n.label} over words {sp[nid][0]}-{sp[nid][1] - 1} is never built by the reference parser')
            for st, acts in fr['tops'].items():
                want = sorted({a for c in nxt for a in A.get(int(st), {}).get(c, [])})
                if sorted(acts) != want:
                    problems.append(f'state {st}: printed actions {acts or ["error"]}, table gives {want or ["error"]}')
            if 'listing_max' in fr:
                hidden = [nid for _, nid, _ in fr['edges'] if nid > fr['listing_max']]
                if hidden:
                    problems.append(f'node(s) {hidden} are on the stack but missing from the frame\'s listing (it stops at {fr["listing_max"]})')
            v = 'M' if problems else 'C'
            res.append(dict(id=fr['id'], verdict=v, result='; '.join(problems) if problems else
                            'Every printed edge agrees with the table (shift or goto), every printed node occurs in the '
                            'reference forest, and every pending action matches the table.'))
            if problems:
                bad_frames.append((fr['id'], problems))
        # final listing
        invalid = []
        for n in pn:
            for a in n.alts:
                labs = tuple(pn[c].label for c in a)
                if labs not in rhs_of.get(n.label, set()):
                    invalid.append(f'{n.id} [{n.label} ({" ".join(map(str, a))})] would need a rule {n.label} -> {" ".join(labs)}, which the grammar does not have')
        printed = {}
        for n in pn:
            if n.word is None:
                printed.setdefault(sig(n.id), set()).update(tuple(sig(c) for c in a) for a in n.alts)
        missing = []
        for k, alts in ref.items():
            for a in alts - printed.get(k, set()):
                missing.append(f'{k[0]} over words {k[1][0]}-{k[1][1] - 1} is missing the alternative ({" ".join(x[0] for x in a)})')

        def valid_trees(i):
            n = pn[i]
            if n.word is not None:
                return 1
            tot = 0
            for a in n.alts:
                if tuple(pn[c].label for c in a) not in rhs_of.get(n.label, set()):
                    continue
                x = 1
                for c in a:
                    x *= valid_trees(c)
                tot += x
            return tot
        nprinted = valid_trees(ex['root'])
        nref = count_trees(p.nodes, root)
        lv = 'C' if not invalid and not missing and nprinted == nref else 'D'
        res.append(dict(id='listing', verdict=lv, result=(
            f'Printed forest matches the reference ({nref} trees).' if lv == 'C' else
            '; '.join(invalid + missing) + f'. The printed forest encodes {nprinted} valid trees; the trace produces {nref}.')))
        if lv == 'D':
            out.append(finding(f'D-listing-{exkey}', 'D', 'Supporting', ['p1', 'p2'] if exkey == 'ex1' else ['p2'],
                               ex.get('listing_where', ex['where']),
                               'The final parse forest listing contradicts the trace it summarises',
                               '; '.join(invalid + missing) + f'. Printed: {nprinted} valid trees; trace: {nref}.',
                               'Print the forest the trace produces', crop='PFOREST2B' if exkey == 'ex1' else None))
        for fid, probs in bad_frames:
            out.append(finding(f'M-frame-{fid}', 'M', 'Presentation', ['p1', 'p2'] if exkey == 'ex1' else ['p2'],
                               f'{ex["where"]}, frame {fid}', f'Printed frame {fid} disagrees with the table',
                               '; '.join(probs), 'Correct the frame', crop=fid))
        rows[exkey] = res
    return out, rows


# ---- figures ----------------------------------------------------------------

def simulate_stacks(rules, A, GT, cats, stop_after):
    G = norm_rules(rules)
    procs = [[0]]
    for i, c in enumerate(cats):
        shifted, work = [], list(procs)
        while work:
            st = work.pop(0)
            for cat in c:
                for a in A.get(st[-1], {}).get(cat, []):
                    if a.startswith('sh'):
                        shifted.append(st + [cat, int(a[2:])])
                    elif a.startswith('re'):
                        lhs, rhs = G[int(a[2:])]
                        base = st[:len(st) - 2 * len(rhs)]
                        work.append(base + [lhs, GT[base[-1]][lhs]])
        procs = shifted
        if i == stop_after:
            return procs
    return procs


def check_figures(C):
    out, steps = [], []
    F = C.figures
    sl = F.get('stack_list')
    if sl:
        gname, g, words, cats = C.sentence(sl['sentence'])
        A, GT = C.tables[gname]
        ab = sl.get('abbrev', {})
        idx = words.index(sl['after_word'])
        ref = simulate_stacks(g['rules'], A, GT, cats, idx)
        inv = {v: k for k, v in ab.items()}
        refrows = Counter(' '.join(inv.get(str(x), str(x)) for x in r) for r in ref)
        printed = Counter(sl['rows'])
        problems = []
        for k, row in enumerate(sl['rows'], 1):
            t = row.split()
            for j in range(0, len(t) - 2, 2):
                s, sym, s2 = int(t[j]), ab.get(t[j + 1], t[j + 1]), int(t[j + 2])
                ok = (f'sh{s2}' in A.get(s, {}).get(sym, [])) if sym.startswith('*') else GT.get(s, {}).get(sym) == s2
                if not ok:
                    problems.append(f'row {k}: "{s} {t[j + 1]} {s2}" is not a transition in the table')
                    break
        extra, lacking = printed - refrows, refrows - printed
        detail = '; '.join(problems)
        if extra or lacking:
            detail += f'. Printed but impossible: {dict(extra)}; expected but not printed: {dict(lacking)}'
        v = 'C' if not problems and not extra and not lacking else 'M'
        steps.append(dict(item='Stack list', where=sl['where'], crop=sl['id'], verdict=v,
                          result=f'{len(ref)} stacks expected, {len(sl["rows"])} printed. ' + (detail or 'All rows match.')))
        if v != 'C':
            out.append(finding('M-stacklist', 'M', 'Presentation', ['p1', 'p2'], sl['where'],
                               'Stacks in the stack-list figure that the table cannot produce', detail,
                               'Correct the rows listed', crop=sl['id']))
    gs = F.get('gss')
    if gs:
        A, GT = C.tables['G1']
        probs = []
        for e in gs['edges_doubtful']:
            s, sym, s2 = e['left_state'], e['symbol'], e['right_state']
            if sym is None or s2 is None:
                ok = False
            elif sym.startswith('*'):
                ok = f'sh{s2}' in A.get(s, {}).get(sym, [])
            else:
                ok = GT.get(s, {}).get(sym) == s2
            if not ok:
                want = GT.get(s, {}).get(sym) if sym and not sym.startswith('*') else None
                probs.append(f'{e["note"]} (confidence {e["confidence"]})' + (f'; the table gives {want}' if want is not None else ''))
        # ambiguity claim, from the reference run right after shifting the word after 'with'
        p, root = C.run('bed')
        snap = [s for s in p.log if s['msg'].startswith('shift') and s['next'] == 'a'][-1]
        ids = {e[2] for e in snap['edges']}
        amb = sorted((count_trees(p.nodes, i) for i in ids if p.nodes[i].word is None and count_trees(p.nodes, i) > 1), reverse=True)
        amb_ok = amb == gs['claim']['packed_tree_counts']
        steps.append(dict(item='Graph-structured stack: local ambiguities', where=gs['where'], crop=gs['id'],
                          verdict='N' if amb_ok else 'D',
                          result=f'Ambiguous nodes on the stack encode {amb} trees; the paper says "{gs["claim"]["text"]}". '
                                 'Correct if "N-way" counts trees; with packing these are nodes with 3, 2 and 2 subnodes.'))
        steps.append(dict(item='Graph-structured stack: labels and edges', where=gs['where'], crop=gs['id'],
                          verdict='M' if probs else 'C', result='; '.join(probs) or 'All transcribed edges agree with the table.'))
        if probs:
            out.append(finding('M-gss', 'M', 'Presentation', ['p1', 'p2'], gs['where'],
                               'Edges in the graph-structured stack figure that the table forbids', '; '.join(probs),
                               'Relabel or redraw the edges listed', crop=gs['id']))
    fs = F.get('forest_size')
    if fs:
        sizes = []
        A, GT = C.tables['G1']
        g = C.case['grammars']['G1']
        for k in range(13):
            words = 'I saw a man'.split() + ['in', 'the', 'park'] * k
            p = Parser(g['rules'], A, GT, words, [g['lexicon'][w] for w in words])
            root = p.parse()
            sizes.append((count_trees(p.nodes, root), len(p.nodes)))
        d2 = [sizes[i + 1][1] - 2 * sizes[i][1] + sizes[i - 1][1] for i in range(1, len(sizes) - 1)]
        pts = fs['points_read_from_figure']
        X = [math.log10(x) for x, _ in pts]
        Y = [y for _, y in pts]
        lin, quad = _rss(X, Y, 1), _rss(X, Y, 2)
        better = 1 - quad[0] / lin[0]
        superlog = all(d > 0 for d in d2) and quad[1][2] > 0 and better > 0.5
        detail = (f'Reference forest sizes for 0-12 PPs ({sizes[0][0]} to {sizes[-1][0]} parses): '
                  f'{[s for _, s in sizes]}; second differences {sorted(set(d2))}, so size is quadratic in the number of PPs, '
                  f'i.e. about (log n)^2. Points read from the figure: a quadratic in log10(n) cuts the residual of a straight line by {better:.0%} '
                  f'(curvature {quad[1][2]:+.1f}).')
        steps.append(dict(item='Forest size against ambiguity', where=fs['where'], crop=fs['id'],
                          verdict='O' if superlog else 'C', result=detail))
        if superlog:
            out.append(finding('O-logn', 'O', 'Supporting', ['p2'], fs['where'],
                               f'"{fs["claim"]}" is contradicted by the shape of the data', detail,
                               'Say "grows roughly as (log n)^2, i.e. polynomially in sentence length"', crop=fs['id']))
    for a in F.get('axis_vs_caption', []):
        bad = 'time' in a['caption'].lower() and 'time' not in a['y_axis'].lower()
        steps.append(dict(item='Caption against axis', where=a['where'], crop=a['id'], verdict='D' if bad else 'C',
                          result=f'Caption "{a["caption"]}"; y-axis "{a["y_axis"]}".'))
        if bad:
            out.append(finding('D-axis', 'D', 'Supporting', ['p2'], a['where'],
                               'Figure captioned and cited as parsing time plots something else',
                               f'Caption: "{a["caption"]}". Text: "{a["text_claim"]}". Y-axis: "{a["y_axis"]}". The conclusion drawn from it has no timing data behind it.',
                               'Supply the timing data or recaption the figure', crop=a['id']))
    for r in F.get('remaining_words', []):
        gname, g, words, cats = C.sentence(r['sentence'])
        rest = ' '.join(words[words.index(r['after_word']) + 1:])
        ok = rest == r['printed']
        steps.append(dict(item='Remaining words', where=r['where'], verdict='C' if ok else 'N',
                          result=f'After "{r["after_word"]}" the sentence continues "{rest}"; the paper says "{r["printed"]}".'))
        if not ok:
            out.append(finding('N-rest', 'N', 'Presentation', ['p1', 'p2'], r['where'],
                               f'"the rest of the sentence" is quoted as "{r["printed"]}"; it is "{rest}"',
                               '', f'"{rest}"'))
    for fw in F.get('figure_words', []):
        gname, g, words, cats = C.sentence(fw['sentence'])
        ab = fw.get('abbreviations_allowed', {})
        diff = [(i, pw, w) for i, (pw, w) in enumerate(zip(fw['leaf_words_printed'], words)) if ab.get(pw, pw) != w]
        steps.append(dict(item='Words drawn in the figure', where=fw['where'], crop=fw['id'], verdict='M' if diff else 'C',
                          result='; '.join(f'word {i + 1} drawn as "{pw}", text has "{w}"' for i, pw, w in diff) or 'Leaves match the sentence.'))
        if diff:
            out.append(finding('M-figwords', 'M', 'Presentation', ['p1', 'p2'], fw['where'],
                               'The figure is drawn for a different sentence from the one the text names',
                               '; '.join(f'word {i + 1} drawn as "{pw}", text has "{w}"' for i, pw, w in diff),
                               'Relabel the leaves', crop=fw['id']))
    return out, steps


def _rss(X, Y, deg):
    """Least-squares polynomial fit without numpy: returns (rss, coefficients low->high)."""
    m = deg + 1
    M = [[sum(x ** (i + j) for x in X) for j in range(m)] for i in range(m)]
    v = [sum(y * x ** i for x, y in zip(X, Y)) for i in range(m)]
    for c in range(m):                       # Gauss-Jordan
        piv = max(range(c, m), key=lambda r: abs(M[r][c]))
        M[c], M[piv], v[c], v[piv] = M[piv], M[c], v[piv], v[c]
        for r in range(m):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
                v[r] -= f * v[c]
    coef = [v[i] / M[i][i] for i in range(m)]
    coef += [0] * (3 - len(coef))
    rss = sum((y - sum(coef[i] * x ** i for i in range(m))) ** 2 for x, y in zip(X, Y))
    return rss, coef
