#!/usr/bin/env python3
"""Checks the computer-assisted parts of the paper with the Python standard library only.

    python3 verify/run_all.py            all checks, a few minutes
    python3 verify/run_all.py --quick    without the long searches

Exit status 0 means that every check agrees with the paper.  The first column names the claim in CLAIMS.md.
"""
import hashlib
import json
import sys
import time
from fractions import Fraction
from itertools import combinations
from math import comb, lcm
from pathlib import Path

from certificates import Tree, check_inequality
from polygon import NumberField, compatible, heaviest_compatible_set, is_convex, multiple_points, poles, saving
from search import Rules
from regular_subsets import regular_spectra
from composition import composed_example
from finite_field import check_factorizations
from parabola import check_parabola

DATA = Path(__file__).resolve().parent.parent / "data"
SPECTRUM = {3: {0}, 4: {1}, 5: {5}, 6: {13, 15}, 7: {29, 31, 33, 35},
            8: {49, *range(52, 67), 68, 70}, 9: {94, *range(96, 123), 124, 126}}
CHEAP = {6: 13, 7: 29, 8: 49, 9: 84}
failed = []
start = time.time()


def check(claim, ok, text):
    print(f"[{claim}] {'ok  ' if ok else 'FAIL'} {text}  ({time.time() - start:.0f} s)", flush=True)
    if not ok:
        failed.append(claim)


def irreducible_mod_2(c):
    """Trial division over the field with two elements; the polynomial must have odd leading coefficient."""
    c = [Fraction(x) for x in c]
    den = lcm(*(x.denominator for x in c))
    c = [int(x * den) for x in c]
    f, d = sum((x & 1) << i for i, x in enumerate(c)), len(c) - 1
    if not f >> d & 1:
        return False
    for g in range(2, 1 << (d // 2 + 1)):
        r, dg = f, g.bit_length() - 1
        while r.bit_length() > dg:
            r ^= g << (r.bit_length() - 1 - dg)
        if r == 0:
            return False
    return True


def witnesses():
    """Returns the sets of multiple points of all realizations, for use in `controls`."""
    W, patterns = json.loads((DATA / "witnesses.json").read_text()), {}
    for n, S in SPECTRUM.items():
        good = set()
        for I, X in W[str(n)].items():
            if isinstance(X, dict):
                assert irreducible_mod_2(X["polynomial"]) or X["polynomial"] == ["-2", "0", "1"]
                F = NumberField(X["polynomial"], *X["interval"])
                X = [(F(x), F(y)) for x, y in X["vertices"]]
            X = [tuple(p) for p in X]
            found, count = multiple_points(X)
            if len(X) == n and is_convex(X) and count == int(I) == comb(n, 4) - sum(map(saving, found)):
                good.add(int(I))
                patterns[n, int(I)] = found
        check("C2 C3 C4", good == S, f"n = {n}: {len(good)} values realized by exact coordinates")
    return patterns


def cheap_bounds(quick):
    for n, L in CHEAP.items():
        if n == 9 and quick:
            continue
        got = comb(n, 4) - heaviest_compatible_set(poles(n))
        check("C5", got == L, f"n = {n}: compatible points lose at most {comb(n, 4) - got}, so at least {got} remain")


def rules(quick):
    rows = [json.loads(x) for x in (DATA / "rules.jsonl").open()]
    ok = 0
    for r in rows:
        P = [tuple(p) for p in r["if"]]
        if r["kind"] == "inequality":
            assert r["then"] is None
            ok += check_inequality(P, r["certificate"])
        else:
            ok += Tree(r["n"], r["certificate"]).check(P, tuple(r["then"]) if r["then"] else None)
    check("C6", ok == len(rows), f"{ok} of {len(rows)} rows of the table have correct certificates")
    tri8 = [p for p in poles(8) if len(p) == 6]
    check("C3", heaviest_compatible_set(tri8) == 2 * 9, "n = 8: at most nine compatible points on three diagonals")
    eight = Rules(8, [r for r in rows if r["n"] == 8])
    full = tuple(range(8))
    tri = [p for p in poles(8) if len(p) == 6 and compatible(p, full)]
    left = [T for T in combinations(tri, 7) if all(compatible(p, q) for p, q in combinations(T, 2)) and allowed(eight, [full, *T])]
    check("C3", not left, "n = 8: a point on four diagonals never comes with exactly seven points on three")
    R = Rules(9, rows)
    without = lambda *u: [tuple(v for v in range(9) if v != x) for x in u]
    for four, need in ((without(0, 3, 6), 8), (without(0, 3), 12), (without(0, 4), 12), (without(), 17), (without(0), 13)):
        if quick and len(four) < 2:
            continue
        found, nodes = R.exists(four, need)
        check("C4", found is None, f"n = 9: no set with {len(four)} points on four diagonals {'(' + ', '.join('without ' + str(next(v for v in range(9) if v not in p)) for p in four) + ') ' if four else ''}and at least {need} on three ({nodes} nodes)")


def circle():
    """The convex n-gons whose vertices are lattice points of the circle x^2 + y^2 = 25."""
    C = [(5, 0), (4, 3), (3, 4), (0, 5), (-3, 4), (-4, 3), (-5, 0), (-4, -3), (-3, -4), (0, -5), (3, -4), (4, -3)]
    paper = {6: {13, 15}, 7: {29, 31, 33, 35}, 8: {56, 57, 58, 60, 61, 62, 64, 65, 66, 68, 70},
             9: {98, *range(100, 105), *range(106, 109), *range(110, 115), 116, 121}}
    for n, S in paper.items():
        check("C8", {multiple_points(T)[1] for T in combinations(C, n)} == S, f"n = {n}: lattice points of x^2 + y^2 = 25 give {len(S)} values")


def closure_of_eight():
    """The eight triple points X_k of the regular octagon: any five of them force the other three."""
    R = Rules(8, [r for r in map(json.loads, (DATA / "rules.jsonl").open()) if r["n"] == 8])
    X = [R.id[tuple(sorted((k + d) % 8 for d in (0, 1, 2, 3, 4, 6)))] for k in range(8)]
    ok = 0
    for T in combinations(X, 5):
        have, old = sum(1 << i for i in T), 0
        while have != old:
            old = have
            for L in R.then:
                for m, q in L:
                    if not m & ~have:
                        have |= 1 << q
        ok += all(have >> i & 1 for i in X)
    check("C7", ok == 56, f"n = 8: {ok} of 56 choices of five of the eight points X_k force the other three")



def geometric_closure_controls():
    """Check the finite propagation steps and the nonconvex counterexample in Section 4.3."""
    rules = [{i, (i + 1) % 8, (i + 2) % 8, 8 + (i + 3) % 4} for i in range(8)]
    rules += [{i, i + 4, 8 + i, 8 + (i + 2) % 4} for i in range(4)]
    direct = 0
    for initial in combinations(range(8), 5):
        have = set(initial)
        while True:
            old = set(have)
            for rule in rules:
                if len(rule & have) >= 3:
                    have.update(rule)
            if old == have:
                break
        direct += set(range(8)) <= have
    check("C7", direct == 48, "Pappus and Desargues propagation alone covers 48 of the 56 choices")

    pts = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1),
           (1, -2, 2), (-3, 1, 3), (2, 4, 3), (1, -1, 3)]

    def cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

    def determinant(a, b, c):
        return sum(x * y for x, y in zip(a, cross(b, c)))

    def line(i, j):
        return cross(pts[i % 8], pts[j % 8])

    def occurs(k):
        return determinant(line(k, k + 3), line(k + 1, k + 4), line(k + 2, k + 6)) == 0

    minima = [min(abs(determinant(pts[i], pts[j], pts[k]))
                  for j, k in combinations(range(i + 1, 8), 2)) for i in range(6)]
    check("C7", minima == [1, 1, 1, 4, 9, 66]
          and all(occurs(k) for k in (0, 2, 4, 5, 7)) and not occurs(6),
          "the exceptional projective configuration has five concurrences but not eight")


def controls(patterns):
    """The table must not exclude anything that exists, and damaged certificates must be rejected."""
    rows = [json.loads(x) for x in (DATA / "rules.jsonl").open()]
    R = {8: Rules(8, [r for r in rows if r["n"] == 8]), 9: Rules(9, rows)}
    good = [allowed(R[n], T) for (n, _), T in patterns.items() if n >= 8]
    check("C6", all(good), f"control: the {len(good)} realized octagons and nonagons violate no row of the table")
    caught = tried = 0
    for r in rows[::7]:
        c, P = json.loads(json.dumps(r["certificate"])), [tuple(p) for p in r["if"]]
        if r["kind"] == "inequality":
            c["inequalities"][0][3] += 1
        else:
            node = c["root"]
            while not node.get("clean") and node.get("children"):
                node = node["children"][0]
            if not node.get("clean"):
                continue
            node["clean"][0]["c"] = str(int(node["clean"][0]["c"]) * 2)
        tried += 1
        try:
            fine = check_inequality(P, c) if r["kind"] == "inequality" else Tree(r["n"], c).check(P, tuple(r["then"]) if r["then"] else None)
        except AssertionError:
            fine = False
        caught += not fine
    check("C6", caught == tried > 50, f"control: {caught} of {tried} deliberately damaged certificates are rejected")


def allowed(R, points):
    """Does the complete set of multiple points satisfy all rules?"""
    have = 0
    for p in points:
        have |= 1 << R.id[p] | R.inside[R.id[p]]
    return (not any(not m & ~have for L in R.by for m in L)
            and all(m & ~have or have >> q & 1 for L in R.then for m, q in L))


def hashes():
    lines = [x.split() for x in (DATA / "SHA256SUMS").read_text().splitlines()]
    check("data", all(hashlib.sha256((DATA / f).read_bytes()).hexdigest() == h for h, f in lines), f"{len(lines)} data files have the hashes printed in the paper")


if __name__ == "__main__":
    quick = "--quick" in sys.argv
    hashes()
    patterns = witnesses()
    closure_of_eight()
    geometric_closure_controls()
    circle()
    eight, nine_18, nine_25 = regular_spectra()
    expected_nine = set(range(101, 123)) | {124, 126}
    check("C10", eight == {49, 57, 60, 61, 62, 64, 65, 66, 68, 70}, "n = 8: exact regular-subset spectrum up to m = 29")
    check("C10", nine_18 == nine_25 == expected_nine, "n = 9: exact regular-subset spectra up to m = 18 and 25")
    W = json.loads((DATA / "witnesses.json").read_text())
    check("C9", check_factorizations(W), "irreducible modular factors and cycle types for 96 and 97")
    check("C12", check_parabola(), "n = 9: 96 points and exactly 15 triple points for nine points of a parabola over Q(sqrt 5)")
    vertices = composed_example(W)
    multiple, count = multiple_points(vertices)
    check("C11", is_convex(vertices) and count == comb(14, 4) - 23
          and all(max(p) < 6 or min(p) >= 6 for p in multiple),
          "6 + 8 vertices: exact defect 2 + 21 = 23, with no mixed multiple points")
    controls(patterns)
    cheap_bounds(quick)
    rules(quick)
    print("all checks agree" if not failed else f"FAILED: {sorted(set(failed))}")
    sys.exit(bool(failed))
