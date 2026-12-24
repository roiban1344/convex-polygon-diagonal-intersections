"""D4 (second part): the decagon with 154 points comes from a geometric progression.  Standard library only.

Model: 7 points of the parabola y = x^2 with x = 1, q, ..., q^6, its vertex (x = 0), its point at infinity, and the
point where the tangents at the last two meet.  Which triples of diagonals pass through one point is a question about
polynomials in q.
"""
import json
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "verify"))
from certificates import triples  # noqa: E402
from poly import cross, det, parse, quotient  # noqa: E402
from polygon import NumberField, diagonals, multiple_points  # noqa: E402
from witnesses import load  # noqa: E402


def frame_coordinates(A):
    """Coordinates of all points when the points 0, 3, 5, 8 are moved to the standard frame."""
    def d(u, v, w):
        return (u[0] * (v[1] * w[2] - v[2] * w[1]) - u[1] * (v[0] * w[2] - v[2] * w[0])
                + u[2] * (v[0] * w[1] - v[1] * w[0]))
    a, b, c, e = (A[i] for i in (0, 3, 5, 8))
    out = []
    for p in A:
        v = [d(p, b, c) / d(e, b, c), d(a, p, c) / d(a, e, c), d(a, b, p) / d(a, b, e)]
        s = next(x for x in v if any(x.c))
        out.append([x / s for x in v])
    return out


def main():
    def V(*c):
        return [parse(t, "q") for t in c]
    P = [V("0", "1", "0"), V("1", "0", "0"), V("0", "0", "1")] + [V(f"q^{k}" if k else "1", f"q^{2*k}" if k else "1", "1")
                                                                  for k in range(7)]
    rho = parse("q^3-q-1", "q")
    small = [parse(t, "q") for t in ("q", "q-1", "q+1", "q^2+1", "q^2+q+1", "q^2-q+1")]  # no root q > 1
    always, only = set(), set()
    for s in combinations(range(10), 6):
        d = det(*(cross(P[a], P[b]) for a, b in diagonals(s)))
        if not d:
            always.add(s)
            continue
        r = quotient(d, rho)
        if r is not None:
            while any(sum(e) for e in r):
                r = next(t for t in (quotient(r, f) for f in small) if t is not None)
            only.add(s)
    entry = json.loads((HERE.parent / "data" / "witnesses.json").read_text())["154"]
    found, count = multiple_points(load(entry))
    T = {t for p in found for t in triples(p)}
    assert count == 154 and T == always | only and (len(always), len(only)) == (14, 20)
    K = NumberField([-1, -1, 0, 1], 1, 2)
    q = [K([1])]
    for _ in range(12):
        q.append(q[-1] * K([0, 1]))
    zero = K([0])
    model = [(zero, q[0], zero), (q[0], zero, zero), (zero, zero, q[0])] + [(q[k], q[2 * k], q[0]) for k in range(7)]
    W = [tuple(K(c) for c in p) + (q[0],) for p in entry["vertices"]]
    assert frame_coordinates(model) == frame_coordinates(W)
    print("  the model with q = rho is projectively equivalent to the decagon with 154 points")
    print("  14 triples of diagonals are concurrent for every q, 20 more exactly when q^3 = q + 1")


if __name__ == "__main__":
    main()
