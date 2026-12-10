"""Reference implementation of Tomita's generalized LR parser.

Graph-structured stack, sub-tree sharing and local ambiguity packing, driven by a
parsing table given as data (the table printed in the paper, or one built by slr.py).

The three rules the papers leave implicit, made explicit here:
  1. Sub-tree sharing: one forest node per (label, children); a reduction that pops back
     along several stack paths to different left vertices reuses that one node.
  2. When a new edge is added to a vertex whose actions have already run, its reductions
     are re-run along the NEW EDGE ONLY.
  3. Packing: a derivation whose label, left vertex and right vertex all match an existing
     edge is added to that edge's node as another alternative, and no new node is made.
"""


class Node:
    def __init__(self, nid, label, word=None, pos=None):
        self.id, self.label, self.word, self.pos = nid, label, word, pos
        self.alts = []  # tuples of child node ids

    def __repr__(self):
        if self.word is not None:
            return f"{self.id} [{self.label} '{self.word}']"
        return f"{self.id} [{self.label} " + ' '.join('(' + ' '.join(map(str, a)) + ')' for a in self.alts) + "]"


class Vertex:
    def __init__(self, state, pos, uid):
        self.state, self.pos, self.uid = state, pos, uid
        self.edges = []  # (node, left vertex)


def load_table(t):
    """JSON tables use string keys; convert to ints."""
    return ({int(s): row for s, row in t['action'].items()},
            {int(s): row for s, row in t['goto'].items()})


class Parser:
    """rules: {rule_no: (lhs, [rhs...])}; action: {state: {cat: ['sh3','re2','acc']}}; goto: {state: {nt: state}}"""

    def __init__(self, rules, action, goto, words, cats, order=-1):
        self.G = {int(k): (v[0], list(v[1])) for k, v in rules.items()}
        self.A, self.GT = action, goto
        self.words, self.cats = list(words) + ['$'], [list(c) for c in cats] + [['$']]
        self.nodes, self.log, self.order, self._uid = [], [], order, 0

    def _vertex(self, state, pos):
        self._uid += 1
        return Vertex(state, pos, self._uid)

    def _node(self, label, word=None, pos=None):
        n = Node(len(self.nodes), label, word, pos)
        self.nodes.append(n)
        return n

    def _share(self, lhs, kids):
        for n in self.nodes:
            if n.label == lhs and kids in n.alts:
                return n
        n = self._node(lhs)
        n.alts.append(kids)
        return n

    def acts(self, state, i):
        out = []
        for c in self.cats[i]:
            for a in self.A.get(state, {}).get(c, []):
                if a not in out:
                    out.append(a)
        return out

    def _snap(self, msg, tops, i):
        seen, stack, edges = set(), list(tops), set()
        while stack:
            v = stack.pop()
            if v.uid in seen:
                continue
            seen.add(v.uid)
            for n, l in v.edges:
                edges.add((l.pos, l.state, n.id, n.label, v.pos, v.state))
                stack.append(l)
        self.log.append({'msg': msg, 'next': self.words[i], 'edges': sorted(edges),
                         'tops': [(v.state, v.pos, self.acts(v.state, i)) for v in tops]})

    def _paths(self, v, k):
        if k == 0:
            return [(v, [])]
        return [(w, ns + [n]) for n, l in v.edges for (w, ns) in self._paths(l, k - 1)]

    def parse(self):
        frontier = [self._vertex(0, 0)]
        self._snap('initial', frontier, 0)
        for i in range(len(self.words)):
            U, todo, done, shifts, acc = list(frontier), [], set(), [], []

            def actor(v):
                done.add(v.uid)
                for a in self.acts(v.state, i):
                    if a.startswith('sh'):
                        shifts.append((v, int(a[2:])))
                    elif a.startswith('re'):
                        todo.append((v, int(a[2:]), None))
                    elif a == 'acc':
                        acc.append(v)

            for v in list(U):
                actor(v)
            while todo:
                v, r, via = todo.pop(self.order)
                lhs, rhs = self.G[r]
                deferred = []
                for (w, ns) in self._paths(v, len(rhs)):
                    if via is not None and (ns[-1] is not via[0] or not any(e is via for e in v.edges)):
                        continue
                    s2 = self.GT[w.state][lhs]
                    kids = tuple(n.id for n in ns)
                    u = next((x for x in U if x.state == s2), None)
                    if u is not None:
                        e = next(((n, l) for (n, l) in u.edges if l is w and n.label == lhs), None)
                        if e is not None:                       # rule 3: packing
                            if kids not in e[0].alts:
                                e[0].alts.append(kids)
                                self._snap(f're{r}: pack {kids} into node {e[0].id}', U, i)
                            continue
                        n = self._share(lhs, kids)              # rule 1: sharing
                        newe = (n, w)
                        u.edges.append(newe)
                        self._snap(f're{r}: node {n} on new edge into existing vertex {u.state}@{u.pos}', U, i)
                        if u.uid in done:                       # rule 2: new edge only
                            for a in self.acts(u.state, i):
                                if a.startswith('re'):
                                    deferred.append(('red', (u, int(a[2:]), newe)))
                    else:
                        n = self._share(lhs, kids)
                        u = self._vertex(s2, i)
                        u.edges.append((n, w))
                        U.append(u)
                        self._snap(f're{r}: node {n}, new vertex {s2}@{i}', U, i)
                        deferred.append(('act', u))
                for kind, x in reversed(deferred):
                    if kind == 'act':
                        actor(x)
                    else:
                        todo.append(x)
            if self.words[i] == '$':
                if acc:
                    root = acc[0].edges[0][0]
                    self._snap(f'accept, root {root.id}', U, i)
                    return root
                self._snap('reject', U, i)
                return None
            newf, leaves = {}, {}
            for (v, s) in sorted(shifts, key=lambda t: t[1]):
                cat = next(c for c in self.cats[i] if f'sh{s}' in self.A[v.state].get(c, []))
                key = (self.words[i], cat)
                if key not in leaves:
                    leaves[key] = self._node(cat, self.words[i], i)
                if s not in newf:
                    newf[s] = self._vertex(s, i + 1)
                if not any(n is leaves[key] and l is v for n, l in newf[s].edges):
                    newf[s].edges.append((leaves[key], v))
            frontier = list(newf.values())
            if not frontier:
                self._snap('all processes died', U, i)
                return None
            self._snap('shift ' + ', '.join(f'sh{s}' for _, s in shifts), frontier, i + 1)


# ---- forest utilities -------------------------------------------------------

def spans(nodes):
    """(start, end) word span of every node, from leaf positions."""
    memo = {}

    def sp(i):
        if i in memo:
            return memo[i]
        n = nodes[i]
        if n.word is not None:
            memo[i] = (n.pos, n.pos + 1)
        else:
            a = n.alts[0]
            memo[i] = (sp(a[0])[0], sp(a[-1])[1])
        return memo[i]
    for k in range(len(nodes)):
        sp(k)
    return memo


def canonical(nodes, root):
    """Forest as {(label, span): {tuple of child (label, span)}} for nodes reachable from root,
    so forests with different node numbering can be compared."""
    root = getattr(root, 'id', root)
    S = spans(nodes)
    sig = lambda i: (nodes[i].label, S[i])
    out, stack, seen = {}, [root], set()
    while stack:
        i = stack.pop()
        if i in seen:
            continue
        seen.add(i)
        if nodes[i].word is None:
            out.setdefault(sig(i), set()).update(tuple(sig(c) for c in a) for a in nodes[i].alts)
            for a in nodes[i].alts:
                stack.extend(a)
    return out


def count_trees(nodes, root):
    root = getattr(root, 'id', root)
    memo = {}

    def t(i):
        if i not in memo:
            n = nodes[i]
            if n.word is not None:
                memo[i] = 1
            else:
                tot = 0
                for a in n.alts:
                    x = 1
                    for c in a:
                        x *= t(c)
                    tot += x
                memo[i] = tot
        return memo[i]
    return t(root)
