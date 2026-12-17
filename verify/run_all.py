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
    W = json.loads((DATA / "witnesses.json").read_text())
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
        check("C2 C3 C4", good == S, f"n = {n}: {len(good)} values realized by exact coordinates")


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
    witnesses()
    cheap_bounds(quick)
    rules(quick)
    print("all checks agree" if not failed else f"FAILED: {sorted(set(failed))}")
    sys.exit(bool(failed))
