"""Exact spectra of vertex subsets of a regular polygon (standard library only).

A chord with endpoints z^a,z^b on the unit circle has equation
    w + z^(a+b) conjugate(w) = z^a + z^b,
where z is a primitive m-th root of unity. Three chords concur exactly when
the determinant of their three line equations vanishes modulo Phi_m(z).
For subsets of at most nine vertices, triple concurrences and quadruple
concurrences determine the defect: D = 2*T - 3*Q, where T counts all
concurrent triples of diagonals (four triples for each quadruple point).
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb


def divide_monic(f, g):
    """Exact division of integer polynomials written in ascending powers."""
    f = list(f)
    q = [0] * (len(f) - len(g) + 1)
    for i in range(len(q) - 1, -1, -1):
        q[i] = f[i + len(g) - 1]
        for j, c in enumerate(g):
            f[i + j] -= q[i] * c
    assert not any(f)
    return tuple(q)


@lru_cache(maxsize=None)
def cyclotomic(m):
    f = (-1, *([0] * (m - 1)), 1)
    for d in range(1, m):
        if m % d == 0:
            f = divide_monic(f, cyclotomic(d))
    return f


def root_powers(m):
    """Encode the remainders of 1,z,...,z^(m-1) as integers.

    Each determinant is a signed sum of 12 of these vectors. Choose an
    integer base larger than the maximum absolute coefficient of such a
    sum. Reduction modulo the base, followed by division by it, proves
    that an encoded sum vanishes exactly when every coefficient vanishes.
    """
    f = cyclotomic(m)
    degree = len(f) - 1
    v = [1] + [0] * (degree - 1)
    powers = []
    for _ in range(m):
        powers.append(v)
        lead = v[-1]
        v = [0] + v[:-1]
        v = [a - lead * b for a, b in zip(v, f[:-1])]
    assert v == powers[0]
    base = 1 + 12 * max(abs(c) for p in powers for c in p)
    return [sum(c * base**i for i, c in enumerate(p)) for p in powers]


def triple_masks(m):
    z = root_powers(m)
    masks = set()
    def term(x, a, b):
        return z[(x + a) % m] + z[(x + b) % m]

    # Every 6-subset has a rotation containing vertex 0.
    for b, c, d, e, f in combinations(range(1, m), 5):
        s, t, u = d, b + e, c + f
        determinant = (term(s, c, f) - term(s, b, e)
                       + term(t, 0, d) - term(t, c, f)
                       + term(u, b, e) - term(u, 0, d))
        if determinant == 0:
            vertices = (0, b, c, d, e, f)
            for r in range(m):
                masks.add(sum(1 << ((i + r) % m) for i in vertices))
    return masks


def quadruple_masks(m, triples):
    """Any quadruple contains four distinct concurrent triples."""
    candidates = set()
    for mask in triples:
        unused = [i for i in range(m) if not mask >> i & 1]
        candidates.update(mask | (1 << a) | (1 << b) for a, b in combinations(unused, 2))
    out = set()
    for mask in candidates:
        v = [i for i in range(m) if mask >> i & 1]
        if all((mask ^ (1 << v[j]) ^ (1 << v[j + 4])) in triples for j in range(4)):
            out.add(mask)
    return out


def spectrum(n, m, triples, quads):
    """Exact counts without iterating over subsets with no concurrences."""
    defect = Counter()
    for masks, size, weight in ((triples, 6, 2), (quads, 8, -3)):
        if size > n:
            continue
        for mask in masks:
            # Count only n-subsets containing vertex 0, one or more per rotation orbit.
            need = n - size
            if not mask & 1:
                if need == 0:
                    continue
                mask |= 1
                need -= 1
            unused = [i for i in range(1, m) if not mask >> i & 1]
            for extra in combinations(unused, need):
                defect[mask | sum(1 << i for i in extra)] += weight
    values = {comb(n, 4) - d for d in defect.values()}
    if len(defect) < comb(m - 1, n - 1):
        values.add(comb(n, 4))
    return values


def regular_spectra():
    """Values from the ranges specified in Section 6.3 of the paper."""
    eight, nine_18, nine_25 = set(), set(), set()
    for m in range(8, 30):
        triples = triple_masks(m)
        quads = quadruple_masks(m, triples)
        eight.update(spectrum(8, m, triples, quads))
        if 9 <= m <= 25:
            values = spectrum(9, m, triples, quads)
            nine_25.update(values)
            if m <= 18:
                nine_18.update(values)
    return eight, nine_18, nine_25


if __name__ == '__main__':
    for title, values in zip(('n=8, m<=29', 'n=9, m<=18', 'n=9, m<=25'), regular_spectra()):
        print(f'{title}: {sorted(values)}')
