"""D7 (second part): the decagon with a point on 5 diagonals and 24 points on 3 diagonals.  Standard library only.

    python3 decagon/verify/five.py [output of search.rs]     with a file: the sets found by the search are checked, too

Its vertices are (+-e, 0), (+-1, +-1), (+-c, +-d) with c = e(e - 1)/((2 - e)(1 + e)), d = e/(2 - e) and e^3 = e + 1.
Without the last equation the same formulas give a family with the point on 5 diagonals and 16 points on 3 diagonals.  The exhaustive search leaves
only its pattern (up to rotation and reflection).  data/five-solution.json follows all cases of the equations of that
pattern: every case but one is contradictory, and the remaining one has a single real solution.
"""
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "verify"))
from certificates import Tree, triples  # noqa: E402
from poly import cross, degree, det, parse, quotient  # noqa: E402
from polygon import NumberField, diagonals, is_convex, multiple_points  # noqa: E402

DATA = HERE.parent / "data"


class Solutions(Tree):
    """A case tree in which some leaves are not contradictory; they are collected."""
    found = ()

    def node(self, nd, G, pts, N):
        if nd.get("leaf") == ["solution"]:
            self.found += ((G, pts),)
        else:
            super().node(nd, G, pts, N)


def one_real_solution(tree, G, pts):
    """All vertices are functions of one variable t, and t is a zero of a cubic with one real zero (negative discriminant)."""
    used = {x for p in [*G, *(c for q in pts for c in q)] for x in range(tree.v) if degree(p, x) > 0}
    assert len(used) == 1
    x = used.pop()
    cubic = tree.P(CUBIC.replace("t", tree.names[x]))
    assert any(quotient(g, cubic) is not None for g in G) or cubic in G, G
    a, b, c, d = (next((v for e, v in cubic.items() if e[x] == k), 0) for k in (3, 2, 1, 0))
    assert 18 * a * b * c * d - 4 * b ** 3 * d + b * b * c * c - 4 * a * c ** 3 - 27 * a * a * d * d < 0


CUBIC = "5*t^3 - 11*t^2 + 6*t - 1"


def order(x, y, z, minus):
    """The vertices 0, ..., 9 from the pairs (1, 1), (c, d), (e, 0)."""
    return [(minus(x[0]), minus(x[1])), (minus(y[0]), minus(y[1])), (y[0], minus(y[1])), (x[0], minus(x[1])), z,
            x, y, (minus(y[0]), y[1]), (minus(x[0]), x[1]), (minus(z[0]), z[1])]


def model():
    K = NumberField([-1, -1, 0, 1], 1, 2)
    one, e, zero = K([1]), K([0, 1]), K([0])
    two = one + one
    return order((one, one), (e * (e - one) / ((two - e) * (one + e)), e / (two - e)), (e, zero), lambda x: zero - x)


def family():
    """Triples of diagonals that are concurrent for every e, and those that are concurrent exactly when e^3 = e + 1."""
    # homogeneous coordinates; (c, d) is multiplied by w = (2 - e)(1 + e)
    minus = lambda x: {k: -v for k, v in x.items()}  # noqa: E731
    P = order(*[tuple(parse(t, "e") for t in p) for p in (("1", "1"), ("e^2-e", "e^2+e"), ("e", "0"))], minus)
    w = [parse("2+e-e^2" if i in (1, 2, 6, 7) else "1", "e") for i in range(10)]
    P = [(*p, z) for p, z in zip(P, w)]
    rho = parse("e^3-e-1", "e")
    always, only = set(), set()
    for s in combinations(range(10), 6):
        d = det(*(cross(P[a], P[b]) for a, b in diagonals(s)))
        if not d:
            always.add(s)
        elif quotient(d, rho) is not None:
            r = quotient(d, rho)
            while any(sum(k) for k in r):  # the other factors have no zero with 1 < e < 2
                r = next(t for t in (quotient(r, parse(f, "e")) for f in ("e", "e-1", "e+1", "e-2")) if t is not None)
            only.add(s)
    return always, only


def main(search=None):
    P = model()
    found, count = multiple_points(P)
    assert is_convex(P) and count == 153 and Counter(len(p) // 2 for p in found) == {3: 24, 5: 1}
    pattern = {tuple(sorted(p)) for p in found}
    always, only = family()
    assert always | only == {t for p in found for t in triples(p)} and (len(always), len(only)) == (26, 8)
    print("  16 points on 3 diagonals and the point on 5 exist in the whole family, 8 more exactly when e^3 = e + 1")
    entry = json.loads((DATA / "witnesses.json").read_text())["153-five"]
    K = NumberField(entry["polynomial"], *entry["interval"])
    assert [tuple(K(c) for c in p) for p in entry["vertices"]] == P
    print("  the decagon is convex and has 153 points, 24 on 3 diagonals and 1 on 5 diagonals")
    r = json.loads((DATA / "five-solution.json").read_text())
    poles = [tuple(p) for p in r["if"]]
    # the vertices may be numbered differently
    images = [{tuple(sorted((s * v + t) % 10 for v in p)) for p in pattern} for s in (1, -1) for t in range(10)]
    assert set(poles) in images
    tree = Solutions(10, r["certificate"])
    tree.check(poles)
    assert len(tree.found) == 1
    one_real_solution(tree, *tree.found[0])
    print("  its pattern determines it up to projective maps")
    if search:
        lines = [x for x in open(search) if x.startswith("FOUND")]
        for x in lines:
            masks = map(int, x.replace("[", " ").replace("]", " ").replace(":", " ").split()[1:])
            assert {tuple(v for v in range(10) if m >> v & 1) for m in masks} in images
        print(f"  {len(lines)} set found by the search, with this pattern")


if __name__ == "__main__":
    main(*sys.argv[1:])
