"""Checks one line of the table of forbidden sets ("these multiple points cannot all occur") or implications ("if these
occur, so does that one").  Standard library only.

Notation: [ijk] is the determinant of homogeneous coordinates of the vertices i, j, k.  In a convex polygon no bracket
is zero, and with suitable signs of the coordinates every [ijk] with i < j < k is positive.  Three diagonals ab, cd, ef
pass through one point exactly when det(a x b, c x d, e x f) = 0.
"""
from itertools import combinations

from poly import (add, coefficients, const, cross, degree, det, is_constant, mul, parse, power, quotient, resultant,
                  substitute)
from polygon import diagonals


def triples(pole):
    """The concurrences of three diagonals contained in a point on k diagonals, written as 6-sets of vertices."""
    if len(pole) == 6:
        return [tuple(pole)]
    D = diagonals(pole)
    return [tuple(sorted(v for d in t for v in d)) for t in combinations(D, 3)]


# ---------------------------------------------------------------- inequalities
def sorted_bracket(i, j, k):
    """(sign, sorted triple)"""
    s = (-1) ** sum(x > y for x, y in combinations((i, j, k), 2))
    return s, tuple(sorted((i, j, k)))


def concurrence_relation(pole, k):
    """Leave out of the three diagonals the one number k = pq, and let xy, zw be the others.  Concurrence means
    [xyq][zwp] = [xyp][zwq].  Returns the two sides as pairs of brackets; their signs must agree."""
    D = diagonals(pole)
    p, q = D[k]
    (x, y), (z, w) = [D[j] for j in range(3) if j != k]
    (s1, a), (s2, b) = sorted_bracket(x, y, q), sorted_bracket(z, w, p)
    (s3, c), (s4, d) = sorted_bracket(x, y, p), sorted_bracket(z, w, q)
    assert s1 * s2 == s3 * s4
    return (a, b), (c, d)


def larger_smaller(a, quad, k):
    """The relation [abc][ade] - [abd][ace] + [abe][acd] = 0 says that one product of two positive brackets is the sum
    of the other two, hence larger than each.  Returns (larger product, the k-th of the smaller ones)."""
    b, c, d, e = quad
    T = []
    for s, u, v in ((1, (a, b, c), (a, d, e)), (-1, (a, b, d), (a, c, e)), (1, (a, b, e), (a, c, d))):
        (s1, t1), (s2, t2) = sorted_bracket(*u), sorted_bracket(*v)
        T.append((s * s1 * s2, (t1, t2)))
    total = sum(s for s, _ in T)
    (big,) = [t for s, t in T if s == -total]
    return big, [t for s, t in T if s == total][k]


def check_inequality(poles, cert):
    """Multiply the strict inequalities (larger > smaller) and the equations with the given exponents: if every bracket
    cancels, we get 1 > 1."""
    allowed = {t for p in poles for t in triples(p)}
    exponent = {}

    def count(brackets, m):
        for t in brackets:
            exponent[t] = exponent.get(t, 0) + m

    assert cert["inequalities"]
    for a, quad, k, m in cert["inequalities"]:
        assert m > 0
        big, small = larger_smaller(a, quad, k)
        count(big, m)
        count(small, -m)
    for pole, k, m in cert["equations"]:
        assert tuple(pole) in allowed
        left, right = concurrence_relation(tuple(pole), k)
        count(left, m)
        count(right, -m)
    return not any(exponent.values())


# ---------------------------------------------------------------- equations
class Tree:
    """Follows a case tree.  The vertices are constructed one after another with unknown parameters; what is left of the
    concurrences are polynomial equations G = 0.  N is a list of polynomials assumed to be nonzero."""

    def __init__(self, n, cert):
        self.n, self.names = n, cert["names"] or ["unused"]
        self.v = len(self.names)
        self.cert = cert

    def P(self, text):
        return parse(text, self.names)

    def construct(self, poles, conclusion):
        one, zero = const(1, self.v), {}
        pts = dict(zip(self.cert["frame"], ([one, zero, zero], [zero, one, zero], [zero, zero, one], [one, one, one])))
        # A point on four diagonals d1, ..., d4 means that d1, d2, d3 and d1, d2, d4 are concurrent.
        G, conds = [], []
        for p in poles:
            D = diagonals(p)
            conds += [tuple(sorted(D[0] + D[1] + d)) for d in D[2:]]
        for v in self.cert["order"]:
            groups = {}
            for pole in conds:
                if v in pole and all(u == v or u in pts for u in pole):
                    D = diagonals(pole)
                    (own,) = [d for d in D if v in d]
                    u = own[0] if own[1] == v else own[1]
                    (a, b), (c, d) = [d for d in D if d != own]
                    groups.setdefault(u, []).append(cross(cross(pts[a], pts[b]), cross(pts[c], pts[d])))
            for u, X in groups.items():
                G += [det(pts[u], X[0], Y) for Y in X[1:]]
            heads = [(u, X[0]) for u, X in groups.items()]
            if len(heads) >= 2:
                pts[v] = cross(cross(pts[heads[0][0]], heads[0][1]), cross(pts[heads[1][0]], heads[1][1]))
                G += [det(pts[u], X, pts[v]) for u, X in heads[2:]]
            elif heads:
                u, X = heads[0]
                s = self.P(f"s{v}")
                pts[v] = [add(pts[u][i], mul(s, X[i])) for i in range(3)]
            else:
                pts[v] = [self.P(f"a{v}"), self.P(f"b{v}"), one]
        assert sorted(pts) == list(range(self.n))
        pts = [pts[i] for i in range(self.n)]
        N = []
        if conclusion is not None:
            (a, b), (c, d), (e, f) = diagonals(conclusion)
            N = [det(cross(pts[a], pts[b]), cross(pts[c], pts[d]), cross(pts[e], pts[f]))]
        return G, pts, N

    def check(self, poles, conclusion=None):
        self.node(self.cert["root"], *self.construct(poles, conclusion))
        return True

    def factored(self, fact, value, B, N):
        """value = c * product of f^m; every factor that is not kept divides a bracket or an assumed nonzero polynomial.
        Returns the product of the factors that are kept (it has to vanish when value does), or None."""
        assert int(fact["c"]) != 0
        total, kept = const(int(fact["c"]), self.v), None
        for text, m, role in fact["f"]:
            f = self.P(text)
            total = mul(total, power(f, m, self.v))
            if role == "k":
                kept = f if kept is None else mul(kept, f)
            else:
                host = B(role[1]) if role[0] == "b" else N[role[1]]
                assert host and quotient(host, f) is not None, "factor does not divide"
        assert total == value or total == {e: -c for e, c in value.items()}, "wrong factorization"
        return kept

    def node(self, nd, G, pts, N):
        tri = list(combinations(range(self.n), 3))
        memo = {}

        def B(t):
            if t not in memo:
                i, j, k = tri[t]
                memo[t] = det(pts[i], pts[j], pts[k])
            return memo[t]

        kind = nd.get("leaf", [None])[0]
        if kind == "zero_point":
            assert not any(pts[nd["leaf"][1]])
            return
        if kind == "degenerate":
            assert not B(nd["leaf"][1])
            return
        if kind == "assumed_zero":
            assert not N[nd["leaf"][1]]
            return
        kept = [self.factored(e, G[e["src"]], B, N) for e in nd["clean"]]
        if kind == "contradiction":
            assert kept[nd["leaf"][1]] is None
            return
        H = [kept[i] for i in nd.get("G2", [])]
        assert all(h is not None for h in H)
        if kind == "nonconvex":
            self.positive_sum(nd["leaf"][1]["terms"], H, lambda t: B(tri.index(tuple(t))))
            return
        act, kids = nd["action"], nd["children"] if "children" in nd else []
        if act["type"] == "sub":
            x, a, b = self.names.index(act["x"]), self.P(act["a"]), self.P(act["b"])
            g = H[act["g"]]
            X = tuple(int(i == x) for i in range(self.v))
            assert a and not degree(a, x) and not degree(b, x) and add(mul(a, {X: 1}), b) == g
            rest, cache = [h for i, h in enumerate(H) if i != act["g"]], {}
            s = lambda p, d=None: substitute(p, x, a, b, degree(p, x) if d is None else d, self.v, cache)
            new = [[s(c, max(degree(q, x) for q in p)) for c in p] for p in pts]
            self.node(kids[0], [s(h) for h in rest], new, [s(q) for q in N] + ([] if is_constant(a) else [a]))
            if not is_constant(a):
                self.node(kids[1], rest + [a, b], pts, N)
            assert len(kids) == 2 - is_constant(a)
        elif act["type"] == "split":
            total = const(int(act["c"]), self.v)
            parts = [self.P(f) for f, _ in act["f"]]
            for f, (_, m) in zip(parts, act["f"]):
                total = mul(total, power(f, m, self.v))
            assert total == H[0] and len(kids) == len(parts)
            for f, kid in zip(parts, kids):
                self.node(kid, [f] + H[1:], pts, N)
        else:
            assert act["type"] == "res"
            r = resultant(H[act["g"]], H[act["h"]], self.names.index(act["x"]), self.v)
            if "res_contradiction" in nd:
                assert r and self.factored(nd["res_contradiction"], r, B, N) is None
            else:
                self.node(kids[0], [r] + H, pts, N)

    def positive_sum(self, terms, H, bracket):
        """A sum of products of brackets with positive coefficients.  All products contain each vertex equally often,
        so they have the same sign in a convex polygon; the sum cannot vanish.  Here it vanishes."""
        total, types = {}, set()
        for ts, c in terms:
            assert c > 0 and all(i < j < k for i, j, k in ts)
            types.add(tuple(sorted(v for t in ts for v in t)))
            p = const(c, self.v)
            for t in ts:
                p = mul(p, bracket(t))
            total = add(total, p)
        assert len(types) == 1 and terms
        if total:
            assert len(H) == 1 and quotient(total, H[0]) is not None
