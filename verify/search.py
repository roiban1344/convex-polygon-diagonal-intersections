"""Exhaustive search: is there a set of multiple points that satisfies all rules and loses enough intersection points?

The rules are: (a) two different points share at most one diagonal; (b) no row "these cannot all occur" of the table is
violated; (c) every row "if these occur, so does that one" is respected.  Rows for n = 8 are applied to every choice of
eight of the nine vertices.  Standard library only.
"""
from itertools import combinations

from certificates import triples
from polygon import compatible, poles


def bits(m):
    while m:
        low = m & -m
        yield low.bit_length() - 1
        m ^= low


class Rules:
    def __init__(self, n, rows):
        self.n, self.P = n, poles(n)
        self.id = {p: i for i, p in enumerate(self.P)}
        self.triple = sum(1 << i for i, p in enumerate(self.P) if len(p) == 6)
        self.inside = [sum(1 << self.id[t] for t in triples(p)) if len(p) > 6 else 0 for p in self.P]
        self.nb = [sum(1 << j for j, q in enumerate(self.P) if j != i and compatible(p, q))
                   for i, p in enumerate(self.P)]
        forbidden, implied = {}, {}
        for r in rows:
            m = r["n"]
            for W in combinations(range(n), m):
                for s in (1, -1):
                    for t in range(m):
                        f = lambda p: self.id[tuple(sorted(W[(s * v + t) % m] for v in p))]
                        mask = sum(1 << f(p) for p in r["if"])
                        if r["then"]:
                            implied.setdefault((mask, f(r["then"])), r["id"])
                        else:
                            forbidden.setdefault(mask, r["id"])
        self.symmetries = [[self.id[tuple(sorted((s * v + t) % n for v in p))] for p in self.P]
                           for s in (1, -1) for t in range(n)]
        for m, rid in forbidden.items():            # forbidden pairs are treated like incompatible pairs
            if bin(m).count("1") == 2:
                i, j = bits(m)
                self.nb[i] &= ~(1 << j)
                self.nb[j] &= ~(1 << i)
        self.by = [[] for _ in self.P]
        self.then = [[] for _ in self.P]
        for m in sorted(forbidden, key=lambda m: bin(m).count("1")):
            for i in bits(m):
                self.by[i].append(m)
        for (m, q) in implied:
            for i in bits(m):
                self.then[i].append((m, q))

    def add(self, have, cand, i):
        """Add the point i and draw all immediate conclusions.  None if a rule is violated."""
        todo = [i]
        while todo:
            i = todo.pop()
            if have >> i & 1:
                continue
            if not cand >> i & 1:
                return None
            have |= 1 << i
            cand &= self.nb[i] & ~(1 << i)
            for m in self.by[i]:
                r = m & ~have
                if not r:
                    return None
                if not r & (r - 1):
                    cand &= ~r
            for m, q in self.then[i]:
                if not m & ~have:
                    todo.append(q)
        return have, cand

    def exists(self, four, need):
        """Search for a set whose points on four diagonals are exactly `four`, with at least `need` points on three.
        Returns (such a set or None, number of nodes of the search tree)."""
        C = [self.id[p] for p in four]
        inner, cand = 0, self.triple
        for i in C:
            inner |= self.inside[i]
            cand &= self.nb[i]
        have = inner | sum(1 << i for i in C)
        for i in bits(have):
            for m in self.by[i]:
                r = m & ~have
                if not r:
                    return None, 0
                if not r & (r - 1):
                    cand &= ~r
        nodes = 0

        def rec(have, cand):
            nonlocal nodes
            nodes += 1
            missing = need - bin(have & self.triple & ~inner).count("1")
            if missing <= 0:
                return have
            # Group candidates into classes of pairwise excluding points.  Each class gives at most one point, so a
            # solution must use a candidate outside the first `missing - 1` classes.
            rest = cand
            for _ in range(missing - 1):
                q = rest
                while q:
                    i = min(bits(q), key=lambda j: bin(q & self.nb[j]).count("1"))
                    rest &= ~(1 << i)
                    q &= ~(1 << i) & ~self.nb[i]
            for i in sorted(bits(rest), key=lambda j: bin(cand & self.nb[j]).count("1")):
                if cand >> i & 1:
                    new = self.add(have, cand, i)
                    if new:
                        found = rec(*new)
                        if found:
                            return found
                    cand &= ~(1 << i)
            return None

        # Symmetry: for each orbit of candidates, either some member occurs -- then we may take the first one -- or none.
        same = [g for g in self.symmetries if {g[i] for i in C} == set(C)]
        orbits = sorted({tuple(sorted({g[i] for g in same})) for i in bits(cand)},
                        key=lambda o: bin(cand & self.nb[o[0]]).count("1"))
        for o in orbits:
            o = [i for i in o if cand >> i & 1]
            if o:
                new = self.add(have, cand, o[0])
                found = new and rec(*new)
                if found:
                    return [self.P[i] for i in bits(found)], nodes
                for i in o:
                    cand &= ~(1 << i)
        return None, nodes
