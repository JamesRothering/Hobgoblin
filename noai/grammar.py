"""Grammar utilities: SLR(1) table construction, comparison with a printed table
(up to state renumbering), and brute-force parse counting."""
from functools import lru_cache


def norm_rules(rules):
    return {int(k): (v[0], tuple(v[1])) for k, v in rules.items()}


def first_follow(G, start):
    nts = {l for l, _ in G.values()}
    first = {a: set() for a in nts}
    nullable = set()
    changed = True
    while changed:
        changed = False
        for l, r in G.values():
            if all(x in nullable for x in r) and l not in nullable:
                nullable.add(l); changed = True
            for x in r:
                f = first[x] if x in nts else {x}
                if not f <= first[l]:
                    first[l] |= f; changed = True
                if x not in nullable:
                    break
    follow = {a: set() for a in nts}
    follow[start].add('$')
    changed = True
    while changed:
        changed = False
        for l, r in G.values():
            for i, x in enumerate(r):
                if x not in nts:
                    continue
                trail = set()
                rest_nullable = True
                for y in r[i + 1:]:
                    trail |= first[y] if y in nts else {y}
                    if y not in nullable:
                        rest_nullable = False
                        break
                if rest_nullable:
                    trail |= follow[l]
                if not trail <= follow[x]:
                    follow[x] |= trail; changed = True
    return nts, follow


def build_slr(rules, start):
    """Returns (action, goto) with states numbered in discovery order from state 0."""
    G = norm_rules(rules)
    Gp = {0: ("S'", (start,))}
    Gp.update(G)
    nts, follow = first_follow(G, start)

    def closure(items):
        I = set(items)
        changed = True
        while changed:
            changed = False
            for (r, d) in list(I):
                rhs = Gp[r][1]
                if d < len(rhs) and rhs[d] in nts:
                    for k, (l, _) in Gp.items():
                        if l == rhs[d] and (k, 0) not in I:
                            I.add((k, 0)); changed = True
        return frozenset(I)

    syms = sorted({x for _, r in Gp.values() for x in r})
    states, trans = [closure({(0, 0)})], {}
    i = 0
    while i < len(states):
        for X in syms:
            J = closure({(r, d + 1) for r, d in states[i] if d < len(Gp[r][1]) and Gp[r][1][d] == X})
            if J:
                if J not in states:
                    states.append(J)
                trans[(i, X)] = states.index(J)
        i += 1
    terms = sorted({x for x in syms if x not in nts}) + ['$']
    action, goto = {}, {}
    for s, I in enumerate(states):
        for t in terms:
            a = []
            if (s, t) in trans:
                a.append(f'sh{trans[(s, t)]}')
            for r, d in I:
                l, rhs = Gp[r]
                if d == len(rhs):
                    if r == 0 and t == '$':
                        a.append('acc')
                    elif r > 0 and t in follow[l]:
                        a.append(f're{r}')
            if a:
                action.setdefault(s, {})[t] = a
        for X in nts:
            if (s, X) in trans:
                goto.setdefault(s, {})[X] = trans[(s, X)]
    return action, goto


def compare_tables(built, printed):
    """Match states by walking both tables from state 0 along the same symbols.
    Returns (mapping built->printed, list of differences)."""
    (ba, bg), (pa, pg) = built, printed
    mapping, diffs, queue = {0: 0}, [], [0]

    def succ(act, gt, s):
        out = {}
        for c, acts in act.get(s, {}).items():
            for a in acts:
                if a.startswith('sh'):
                    out[c] = int(a[2:])
        out.update(gt.get(s, {}))
        return out

    while queue:
        b = queue.pop(0)
        p = mapping[b]
        bs, ps = succ(ba, bg, b), succ(pa, pg, p)
        for X in sorted(set(bs) | set(ps)):
            if X not in bs or X not in ps:
                diffs.append(f'printed state {p}: transition on {X} only in the {"built" if X in bs else "printed"} table')
                continue
            if bs[X] in mapping:
                if mapping[bs[X]] != ps[X]:
                    diffs.append(f'printed state {p} on {X} goes to {ps[X]}; expected {mapping[bs[X]]}')
            else:
                mapping[bs[X]] = ps[X]
                queue.append(bs[X])
    for b, p in mapping.items():
        def red(act, s):
            return {(c, a) for c, acts in act.get(s, {}).items() for a in acts if not a.startswith('sh')}
        if red(ba, b) != red(pa, p):
            diffs.append(f'printed state {p}: reduce/accept entries {sorted(red(pa, p))} but built {sorted(red(ba, b))}')
    unmatched = sorted(set(pa) - set(mapping.values()))
    if unmatched:
        diffs.append(f'printed states never reached from state 0: {unmatched}')
    return mapping, diffs


def conflicts(action):
    return sorted((s, c) for s, row in action.items() for c, a in row.items() if len(a) > 1)


def count_parses(rules, start, cats):
    """Number of parse trees of a category sequence (each position may allow several
    categories). Assumes no epsilon or cyclic rules, as in the papers' example grammars."""
    G = norm_rules(rules)
    n = len(cats)

    @lru_cache(None)
    def c(X, i, j):
        tot = 0
        if j == i + 1 and X in cats[i]:
            tot += 1
        for l, rhs in G.values():
            if l != X:
                continue
            tot += seq(rhs, i, j)
        return tot

    @lru_cache(None)
    def seq(rhs, i, j):
        if len(rhs) == 1:
            return c(rhs[0], i, j)
        return sum(c(rhs[0], i, k) * seq(rhs[1:], k, j) for k in range(i + 1, j - len(rhs) + 2))
    return c(start, 0, n)


def earley_defect_counts(n):
    """For S -> S S | x on x^n: (trees actually correct, trees Earley's representation encodes)."""
    @lru_cache(None)
    def correct(i, j):
        return 1 if j == i + 1 else sum(correct(i, k) * correct(k, j) for k in range(i + 1, j))

    @lru_cache(None)
    def encoded(i, j):
        if j == i + 1:
            return 1
        return sum(encoded(i, k) for k in range(i + 1, j)) * sum(encoded(k, j) for k in range(i + 1, j))
    return correct(0, n), encoded(0, n)
