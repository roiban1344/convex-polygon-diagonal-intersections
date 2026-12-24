#!/usr/bin/env python3
"""Finds the certificates (integer exponents) of the rules proved by inequalities.  Needs numpy, scipy, python-flint.

    python3 decagon/scripts/certify.py OUTPUT.jsonl [processes]     about 1.5 hours on 4 cores; can be resumed

A floating-point linear program chooses which inequalities and equations are used; the exponents are then an exact
integer null vector.  Every certificate is checked by verify/certificates.py before it is written.
"""
import json
import sys
from itertools import combinations
from math import gcd
from multiprocessing import Pool
from pathlib import Path

import flint
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "verify"), str(ROOT / "decagon" / "verify")]
from certificates import check_inequality, concurrence_relation, larger_smaller, triples  # noqa: E402
from rules import TABLES, key, table  # noqa: E402

_gp = {}


def vector(n, plus, minus):
    index = _index(n)
    v = np.zeros(len(index), int)
    for t in plus:
        v[index[t]] += 1
    for t in minus:
        v[index[t]] -= 1
    return v


def _index(n):
    return _gp.setdefault(("index", n), {t: i for i, t in enumerate(combinations(range(n), 3))})


def inequalities(n):
    if n not in _gp:
        names = [(a, q, k) for a in range(n) for q in combinations([v for v in range(n) if v != a], 4) for k in (0, 1)]
        _gp[n] = names, np.array([vector(n, *larger_smaller(*x)) for x in names])
    return _gp[n]


def certify(r):
    n, poles = r["n"], [tuple(p) for p in r["if"]]
    names, G = inequalities(n)
    labels = [(t, k) for t in sorted({t for p in poles for t in triples(p)}) for k in range(3)]
    A = np.array([vector(n, *concurrence_relation(t, k)) for t, k in labels])
    m, e = len(G), len(A)
    M = np.hstack([G.T, A.T, -A.T])
    x = linprog(np.r_[np.ones(m), np.full(2 * e, 1e-3)], A_eq=np.vstack([M, np.r_[np.ones(m), np.zeros(2 * e)]]),
                b_eq=np.r_[np.zeros(len(M)), 1], bounds=(0, None), method="highs-ds").x
    J = [j for j in range(m + 2 * e) if x[j] > 1e-10]
    X, rank = flint.fmpz_mat([[int(v) for v in row] for row in M[:, J]]).nullspace()
    if rank != 1:
        return r, None
    y = [int(X[i, 0]) for i in range(len(J))]
    d = gcd(*y) * (1 if y[0] > 0 else -1)
    c = dict(inequalities=[], equations=[])
    for j, v in zip(J, y):
        if j < m:
            a, q, k = names[j]
            c["inequalities"].append([a, list(q), k, v // d])
        else:
            t, k = labels[(j - m) % e]
            c["equations"].append([list(t), k, v // d * (1 if j < m + e else -1)])
    return r, c if check_inequality(poles, c) else None


def main():
    out, processes = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 4
    done = {key(json.loads(x)) for x in out.open()} if out.exists() else set()
    todo = [r for name in TABLES for r in table(name) if r["id"] != "T" and key(r) not in done]
    bad = 0
    with Pool(processes) as pool, out.open("a") as f:
        for i, (r, c) in enumerate(pool.imap_unordered(certify, todo, chunksize=16), 1):
            if c is None:
                bad += 1
                print("no certificate:", r["if"])
            else:
                f.write(json.dumps({"n": r["n"], "if": r["if"], "then": None, "certificate": c}, separators=(",", ":")) + "\n")
            if i % 5000 == 0:
                f.flush()
                print(i, "/", len(todo), flush=True)
    print(len(done) + len(todo) - bad, "certificates,", bad, "rules without one")


if __name__ == "__main__":
    main()
