"""Diagonals, multiple points and exact counting (standard library only).

Vertices are 0, ..., n-1 in counterclockwise order.  If k diagonals pass through one interior point, their 2k ends are
distinct vertices u_0 < ... < u_{2k-1}, and the diagonals are u_i u_{i+k}.  We call the set of ends a *pole*; it
determines the k diagonals.
"""
from fractions import Fraction
from itertools import combinations
from math import comb


def diagonals(pole):
    k = len(pole) // 2
    return [(pole[i], pole[i + k]) for i in range(k)]


def compatible(p, q):
    """Two different points lie on at most one common diagonal."""
    return len(set(diagonals(p)) & set(diagonals(q))) <= 1


def saving(pole):
    """How many intersection points are lost at a point on k diagonals: C(k,2) - 1."""
    return comb(len(pole) // 2, 2) - 1


def poles(n):
    return [p for k in range(3, n // 2 + 1) for p in combinations(range(n), 2 * k)]


def orient(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def is_convex(pts):
    return all(orient(p, q, r) > 0 for p, q, r in combinations(pts, 3))


def multiple_points(pts):
    """The poles of all points on three or more diagonals, and the number of intersection points.  Exact."""
    n, at = len(pts), {}
    for a, b, c, d in combinations(range(n), 4):
        p, q, r, s = pts[a], pts[c], pts[b], pts[d]
        num, den = orient(r, s, p), orient(r, s, p) - orient(r, s, q)
        t = num / den if not isinstance(den, int) else Fraction(num, den)
        x = (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
        at.setdefault(x, set()).update((a, b, c, d))
    found = [tuple(sorted(v)) for v in at.values() if len(v) > 4]
    assert all(len(v) % 2 == 0 for v in found)
    return sorted(found), len(at)


class NumberField:
    """Q(alpha), alpha the only root of a monic irreducible polynomial in a given rational interval.  Elements are
    tuples of rationals; equality is equality of tuples and the sign is decided by shrinking the interval."""

    def __init__(self, poly, lo, hi):
        self.f, self.lo, self.hi = [Fraction(c) for c in poly], Fraction(lo), Fraction(hi)
        self.d = len(self.f) - 1
        assert self.f[-1] == 1 and self.value(self.f, self.lo) * self.value(self.f, self.hi) < 0

    @staticmethod
    def value(c, x):
        r = Fraction(0)
        for a in reversed(c):
            r = r * x + a
        return r

    def __call__(self, coeffs):
        c = [Fraction(x) for x in coeffs]
        return Element(self, tuple(c + [Fraction(0)] * (self.d - len(c))))

    def halve(self):
        m = (self.lo + self.hi) / 2
        if self.value(self.f, self.lo) * self.value(self.f, m) < 0:
            self.hi = m
        else:
            self.lo = m


class Element:
    __slots__ = ("F", "c")

    def __init__(self, F, c):
        self.F, self.c = F, c

    def _co(self, o):
        return o if isinstance(o, Element) else self.F([o])

    def __eq__(self, o):
        return self.c == self._co(o).c

    def __hash__(self):
        return hash(self.c)

    def __add__(self, o):
        return Element(self.F, tuple(a + b for a, b in zip(self.c, self._co(o).c)))

    def __sub__(self, o):
        return Element(self.F, tuple(a - b for a, b in zip(self.c, self._co(o).c)))

    def __mul__(self, o):
        F, o = self.F, self._co(o)
        r = [Fraction(0)] * (2 * F.d - 1)
        for i, a in enumerate(self.c):
            for j, b in enumerate(o.c):
                r[i + j] += a * b
        for k in range(2 * F.d - 2, F.d - 1, -1):
            for i in range(F.d):
                r[k - F.d + i] -= r[k] * F.f[i]
        return Element(F, tuple(r[:F.d]))

    def __truediv__(self, o):
        """Solve o * x = self by linear algebra over Q."""
        F, o = self.F, self._co(o)
        cols = [(o * F([0] * j + [1])).c for j in range(F.d)]
        M = [[cols[j][i] for j in range(F.d)] + [self.c[i]] for i in range(F.d)]
        for i in range(F.d):
            p = next(r for r in range(i, F.d) if M[r][i])
            M[i], M[p] = M[p], M[i]
            M[i] = [x / M[i][i] for x in M[i]]
            for r in range(F.d):
                if r != i and M[r][i]:
                    M[r] = [x - M[r][i] * y for x, y in zip(M[r], M[i])]
        return Element(F, tuple(M[i][-1] for i in range(F.d)))

    def __gt__(self, o):
        x = self - o
        if not any(x.c):
            return False
        F = self.F
        while True:
            lo = hi = Fraction(0)
            for a in reversed(x.c):
                v = [lo * F.lo, lo * F.hi, hi * F.lo, hi * F.hi]
                lo, hi = min(v) + a, max(v) + a
            if lo > 0 or hi < 0:
                return lo > 0
            F.halve()


def heaviest_compatible_set(P):
    """The largest total saving of pairwise compatible poles (branch and bound)."""
    w = [saving(p) for p in P]
    nb = [sum(1 << j for j, q in enumerate(P) if j != i and compatible(p, q)) for i, p in enumerate(P)]
    best = 0

    def bound(cand):
        """Greedy partition into classes of pairwise incompatible poles; each class contributes at most its maximum."""
        total = 0
        while cand:
            q, top = cand, 0
            while q:
                i = max((j for j in range(len(P)) if q >> j & 1), key=lambda j: w[j])
                top = max(top, w[i])
                cand &= ~(1 << i)
                q &= ~(1 << i) & ~nb[i]
            total += top
        return total

    def rec(cand, value):
        nonlocal best
        best = max(best, value)
        while cand and value + bound(cand) > best:
            i = max((j for j in range(len(P)) if cand >> j & 1), key=lambda j: (w[j], -bin(nb[j] & cand).count("1")))
            rec(cand & nb[i], value + w[i])
            cand &= ~(1 << i)

    rec((1 << len(P)) - 1, 0)
    return best
