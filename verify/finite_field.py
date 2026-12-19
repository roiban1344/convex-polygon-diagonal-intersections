"""Check the modular factorizations used in the Galois group proof."""
from fractions import Fraction
from math import lcm


def trim(f, p):
    f = [c % p for c in f]
    while f and f[-1] == 0:
        f.pop()
    return f


def multiply(f, g, p):
    h = [0] * (len(f) + len(g) - 1)
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            h[i + j] += a * b
    return trim(h, p)


def remainder(f, g, p):
    f, g = trim(f, p), trim(g, p)
    inv = pow(g[-1], -1, p)
    while len(f) >= len(g):
        shift = len(f) - len(g)
        a = f[-1] * inv % p
        for j, b in enumerate(g):
            f[j + shift] -= a * b
        f = trim(f, p)
    return f


def gcd(f, g, p):
    while g:
        f, g = g, remainder(f, g, p)
    return f


def power_mod(f, k, g, p):
    h = [1]
    while k:
        if k & 1:
            h = remainder(multiply(h, f, p), g, p)
        f = remainder(multiply(f, f, p), g, p)
        k //= 2
    return h


def irreducible(g, p):
    """Frobenius criterion used in Section 6.4."""
    d = len(g) - 1
    if d < 1:
        return False
    x = remainder([0, 1], g, p)
    powers = [x]
    for _ in range(d):
        powers.append(power_mod(powers[-1], p, g, p))
    if powers[d] != x:
        return False
    for q in range(2, d + 1):
        if d % q or any(q % k == 0 for k in range(2, q)):
            continue
        f = powers[d // q][:]
        f += [0] * max(0, 2 - len(f))
        f[1] -= 1
        if len(gcd(trim(g, p), trim(f, p), p)) != 1:
            return False
    return True


def check_factorizations(witnesses):
    cases = [
        ('96', 3, -1, [[0, 1], [-1, 1, 0, 0, 1]]),
        ('96', 11, -2, [[-5, 2, 1], [-3, 0, -1, 1]]),
        ('97', 13, -6, [[0, 1], [-2, 5, -5, -1, 0, 1]]),
        ('97', 47, 10, [[16, 1], [-11, 4, 1], [23, 0, -14, 1]]),
    ]
    for value, p, leading, factors in cases:
        coefficients = [Fraction(c) for c in witnesses['9'][value]['polynomial']]
        den = lcm(*(c.denominator for c in coefficients))
        polynomial = [int(c * den) for c in coefficients]
        product = [leading]
        for factor in factors:
            if not irreducible(factor, p):
                return False
            product = multiply(product, factor, p)
        if (not polynomial[-1] % p or product != trim(polynomial, p)
                or len({tuple(trim(g, p)) for g in factors}) != len(factors)):
            return False
    return True
