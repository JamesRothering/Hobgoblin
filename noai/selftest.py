"""Self-test without PDFs: rebuild the tables, count parses, reproduce the corrected forest."""
import json
import sys

from .checks import Case
from .glr import canonical, count_trees
from .grammar import build_slr, compare_tables, conflicts, count_parses, earley_defect_counts
from .glr import load_table

CASE = 'cases/tomita-glr'


def main():
    load = lambda f: json.load(open(f'{CASE}/{f}'))
    case = load('case.json')
    C = Case(case, load('data/frames.json'), load('data/figures.json'))
    ok = True

    def expect(name, got, want):
        nonlocal ok
        good = got == want
        ok &= good
        print(f'{"PASS" if good else "FAIL"}  {name}: got {got}, expected {want}')

    for g in ('G1', 'G2'):
        G = case['grammars'][g]
        _, diffs = compare_tables(build_slr(G['rules'], G['start']), load_table(G['printed_table']))
        expect(f'{g} table rebuilt from grammar matches the printed table', diffs, [])
    expect('G1 multiple entries', conflicts(C.tables['G1'][0]), [(11, '*prep'), (12, '*prep')])
    for k, s in case['sentences'].items():
        gname, G, words, cats = C.sentence(k)
        expect(f'parses of "{s["text"]}"', count_parses(G['rules'], G['start'], [tuple(c) for c in cats]), s['claimed_parses'])
        p, root = C.run(k)
        expect(f'reference forest trees for "{s["text"]}"', count_trees(p.nodes, root), s['claimed_parses'])
    expect('Earley representation of xxx (correct, encoded)', earley_defect_counts(3), (2, 4))
    expect('Earley representation of xxxx (correct, encoded)', earley_defect_counts(4), (5, 36))
    p, root = C.run('ex1')
    f = canonical(p.nodes, root)
    np22 = f[('NP', (2, 10))]
    s25 = f[('S', (0, 10))]
    expect('corrected node 22: NP over "a man ... telescope" has 2 alternatives', len(np22), 2)
    expect('corrected node 25: S over the whole sentence has 3 alternatives', sorted(tuple(x[0] for x in a) for a in s25),
           [('NP', 'VP'), ('S', 'PP'), ('S', 'PP')])
    print('all passed' if ok else 'FAILURES')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
