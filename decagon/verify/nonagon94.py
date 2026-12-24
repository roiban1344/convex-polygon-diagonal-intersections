"""D5, D6: the convex nonagon with 94 intersection points is unique up to projective maps and relabelling, and a convex
decagon that contains it has at least 155 intersection points.  Standard library only, exact arithmetic.

Step 1  Every row of data/rules-nonagon94.jsonl has a correct certificate.
Step 2  With these rows and those of the first paper, a nonagon of defect 32 has the 13 multiple points S.
Step 3  The conditions in S determine the nonagon.
Step 4  All ways to add a vertex are examined.
"""
import json
import sys
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "verify"))
from certificates import Tree, check_inequality  # noqa: E402
from poly import add, cross, det, mul, parse, quotient  # noqa: E402
from polygon import NumberField, is_convex, multiple_points  # noqa: E402
from search import Rules  # noqa: E402
from witnesses import load  # noqa: E402

S = [tuple(map(int, p)) for p in ("01234567 01234678 012346 012357 012478 013567 014678 023456 024567 025678 123457 "
                                  "134567 145678").split()]


def rows():
    new = [json.loads(x) for x in (HERE.parent / "data" / "rules-nonagon94.jsonl").open()]
    for r in new:
        P = [tuple(p) for p in r["if"]]
        if r["kind"] == "inequality":
            assert check_inequality(P, r["certificate"]), r["id"]
        else:
            Tree(r["n"], r["certificate"]).check(P)
    print(f"  {len(new)} rows checked")
    return new + [json.loads(x) for x in (HERE.parents[1] / "data" / "rules.jsonl").open()]


def candidates(table):
    """Defect 32 = 2a + 5b with b <= 3 means (a, b) = (16, 0), (11, 2); at least that many points are searched for.
    S itself is excluded by an extra row; then the search must find nothing."""
    R = Rules(9, table + [{"id": "S", "n": 9, "if": S, "then": None}])

    def without(j):
        return tuple(v for v in range(9) if v != j)
    for four, need in (([], 16), ([without(0), without(3)], 11), ([without(0), without(4)], 11)):
        found, nodes = R.exists(four, need)
        assert found is None, found
        print(f"  {len(four)} points on four diagonals, at least {need} on three: nothing but S ({nodes} nodes)")


def solve():
    """Coordinates: 0, 1, 2 = unit vectors, 4 = (1,1,1), 8 = (x,y,1).  The points 7, 6, 5, 3 lie on known lines, and
    three conditions of S give z = y/(y^2 - x), x^2 - 2xy^2 + y^3 = 0 and x^2 - 3xy^2 + 3xy - 2x + y^3 = 0."""
    def V(*c):
        return [parse(t, "xyz") for t in c]
    P = {0: V("1", "0", "0"), 1: V("0", "1", "0"), 2: V("0", "0", "1"), 4: V("1", "1", "1"), 8: V("x", "y", "1"),
         7: V("-x*z", "1-y*z", "-y*z")}

    def L(d):
        return cross(P[d[0]], P[d[1]])

    def D(*t):
        return det(*map(L, t))

    def place(u, a, b, v, c, d):
        """The vertex on the line through u and the point ab, and on the line through v and the point cd."""
        return cross(cross(P[u], cross(L(a), L(b))), cross(P[v], cross(L(c), L(d))))
    P[6] = place(0, (1, 7), (4, 8), 1, (0, 4), (2, 7))
    P[5] = place(1, (0, 4), (2, 6), 8, (0, 6), (2, 7))
    P[3] = place(0, (1, 4), (2, 6), 7, (0, 4), (2, 6))
    for t in (((0, 4), (1, 7), (2, 8)), ((0, 6), (1, 7), (4, 8)), ((0, 4), (1, 6), (2, 7)), ((0, 4), (1, 5), (2, 6)),
              ((0, 6), (2, 7), (5, 8)), ((0, 3), (1, 4), (2, 6)), ((0, 4), (2, 6), (3, 7))):
        assert not D(*t)
    e1, e2, e3 = (parse(t, "xyz") for t in ("x*z-y^2*z+y", "x^2-2*x*y^2+y^3", "x^2-3*x*y^2+3*x*y-2*x+y^3"))
    assert quotient(D((1, 6), (4, 7), (5, 8)), e1) is not None
    w, y1 = parse("y^2-x", "xyz"), parse("y", "xyz")

    def cleared(p):
        """p(x, y, y/w) times a power of w"""
        top, out = max(e[2] for e in p), {}
        for e, c in p.items():
            t = {(e[0], e[1], 0): c}
            for k in range(top):
                t = mul(t, y1 if k < e[2] else w)
            out = add(out, t)
        return out
    assert quotient(cleared(D((0, 4), (2, 7), (3, 8))), e2) is not None
    assert quotient(cleared(D((0, 5), (2, 6), (4, 7))), e3) is not None
    assert add(e2, e3, -1) == parse("x*y^2-3*x*y+2*x", "xyz")  # = x (y-1) (y-2); x, y-1 are brackets: [138], [048]
    K = NumberField([-2, 0, 1], 1, 2)
    zero, good = K([0]), 0
    for s in (1, -1):                                          # y = 2, x = 4 +- 2 sqrt 2
        x, y = K([4, 2 * s]), K([2])
        z = y / (y * y - x)
        assert x * x - x * 8 + 8 == zero

        def at(p):
            r = zero
            for e, c in p.items():
                t = K([c])
                for v, k in zip((x, y, z), e):
                    for _ in range(k):
                        t = t * v
                r = r + t
            return r
        A = [[at(c) for c in P[i]] for i in range(9)]
        sign = {}
        for t in combinations(range(9), 3):
            u, v, w3 = (A[i] for i in t)
            d = (u[0] * (v[1] * w3[2] - v[2] * w3[1]) - u[1] * (v[0] * w3[2] - v[2] * w3[0])
                 + u[2] * (v[0] * w3[1] - v[1] * w3[0]))
            sign[t] = (d > zero) - (zero > d)
        good += any(len({v * e[i] * e[j] * e[k] for (i, j, k), v in sign.items()} - {0}) == 1 and 0 not in sign.values()
                    for e in product((1, -1), repeat=9))
    assert good == 1
    print("  S has exactly one convex realization up to projective maps")


def line(p, q):
    return (p[1] - q[1], q[0] - p[0], p[0] * q[1] - p[1] * q[0])


def normal(l):
    c = next(x for x in l if any(x.c))
    return tuple(x / c for x in l)


def meet(l, m):
    d = l[0] * m[1] - l[1] * m[0]
    if not any(d.c):
        return None
    return (l[1] * m[2] - l[2] * m[1]) / d, (l[2] * m[0] - l[0] * m[2]) / d


def extend():
    """Letsko's nonagon has the multiple points S.  A new vertex X increases the defect by the sum of k(Q) over the
    intersection points Q (on k(Q) diagonals) that lie on a line through X and a vertex."""
    P = load(json.loads((HERE.parents[1] / "data" / "witnesses.json").read_text())["9"]["94"])
    zero = P[0][0] - P[0][0]
    assert is_convex(P)
    found, count = multiple_points(P)
    images = [sorted(tuple(sorted((s * v + t) % 9 for v in p)) for p in S) for s in (1, -1) for t in range(9)]
    assert count == 94 and sorted(found) in images
    at = defaultdict(set)
    for a, b, c, d in combinations(range(9), 4):
        at[meet(line(P[a], P[c]), line(P[b], P[d]))] |= {(a, c), (b, d)}
    old = {(v, normal(line(P[v], P[u]))) for v in range(9) for u in range(9) if u != v}
    gain = defaultdict(int)
    for v in range(9):
        for Q, D in at.items():
            key = (v, normal(line(P[v], Q)))
            if key not in old:
                gain[key] += len(D)
    side = [line(P[i], P[(i + 1) % 9]) for i in range(9)]

    def signs(X):
        val = [l[0] * X[0] + l[1] * X[1] + l[2] for l in side]
        return [(v > zero) - (zero > v) for v in val]
    for i in range(9):  # the two neighbouring sides, prolonged, meet beyond side i: X stays in a bounded triangle
        assert signs(meet(side[i - 1], side[(i + 1) % 9]))[i] == -1
    through = defaultdict(set)
    for a, b in combinations(gain, 2):
        if a[0] != b[0]:
            X = meet(a[1], b[1])
            if X:
                through[X] |= {a, b}
    best = defaultdict(list)
    for X, lines in through.items():
        g = sum(gain[l] for l in lines)
        if g >= 20:
            s = signs(X)
            if s.count(-1) == 1 and s.count(0) == 0:
                best[g].append((s.index(-1), X))
    top = max(best)
    assert max(gain.values()) == 8 and top == 23 and len(best[top]) == 1
    i, X = best[top][0]
    T, count = multiple_points(P[:i + 1] + [X] + P[i + 1:])
    assert count == 210 - 32 - 23 == 155
    print(f"  {len(gain)} lines, {len(through)} points; the largest gain {top} occurs once and gives {count} points,",
          "3, 4, 5 diagonals:", [sum(len(p) == 2 * k for p in T) for k in (3, 4, 5)])


def main():
    candidates(rows())
    solve()
    extend()


if __name__ == "__main__":
    main()
