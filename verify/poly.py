"""Polynomials with integer coefficients in several variables: {exponent tuple: coefficient}.  Standard library only."""
import re


def parse(text, names):
    """Read a sum of monomials such as '-3*a4^2*b5 + a4 - 7'."""
    idx, n, out = {v: i for i, v in enumerate(names)}, len(names), {}
    for sign, body in re.findall(r"([+-]?)\s*([^+\-\s]+)", text):
        c, e = (-1 if sign == "-" else 1), [0] * n
        for f in body.split("*"):
            if f[0].isdigit():
                c *= int(f)
            else:
                v, _, k = f.partition("^")
                e[idx[v]] += int(k or 1)
        out[tuple(e)] = out.get(tuple(e), 0) + c
    return {e: c for e, c in out.items() if c}


def const(c, n):
    return {(0,) * n: c} if c else {}


def add(p, q, k=1):
    r = dict(p)
    for e, c in q.items():
        v = r.get(e, 0) + k * c
        if v:
            r[e] = v
        else:
            r.pop(e, None)
    return r


def mul(p, q):
    if len(p) > len(q):
        p, q = q, p
    r = {}
    for e, c in p.items():
        for f, d in q.items():
            g = tuple([x + y for x, y in zip(e, f)])
            r[g] = r.get(g, 0) + c * d
    return {e: c for e, c in r.items() if c}


def power(p, k, n):
    r = const(1, n)
    for _ in range(k):
        r = mul(r, p)
    return r


def is_constant(p):
    return all(not any(e) for e in p)


def degree(p, x):
    return max((e[x] for e in p), default=0)


def coefficients(p, x):
    """p as a polynomial in the variable number x: {power: coefficient}."""
    out = {}
    for e, c in p.items():
        out.setdefault(e[x], {})[e[:x] + (0,) + e[x + 1:]] = c
    return out


def quotient(g, f):
    """g / f if f divides g in Z[...], otherwise None (division with respect to the lexicographic leading term)."""
    lead = max(f)
    lc, rest, g, q = f[lead], [(e, c) for e, c in f.items() if e != lead], dict(g), {}
    import heapq
    heap = [tuple(-x for x in e) for e in g]
    heapq.heapify(heap)
    while heap:
        e = tuple(-x for x in heapq.heappop(heap))
        c = g.pop(e, 0)
        if not c:
            continue
        d = tuple([x - y for x, y in zip(e, lead)])
        if min(d) < 0 or c % lc:
            return None
        k = q[d] = c // lc
        for h, b in rest:
            t = tuple([x + y for x, y in zip(d, h)])
            if t not in g:
                g[t] = 0
                heapq.heappush(heap, tuple(-x for x in t))
            g[t] -= k * b
    return q


def substitute(p, x, a, b, d, n, cache):
    """a^d * p(x = -b/a), for d >= degree of p in x."""
    out = {}
    for k, c in coefficients(p, x).items():
        key = (k, d - k)
        if key not in cache:
            cache[key] = mul(power({e: -v for e, v in b.items()}, k, n), power(a, d - k, n))
        out = add(out, mul(c, cache[key]))
    return out


def resultant(g, h, x, n):
    """The determinant of the Sylvester matrix of g and h in the variable x (fraction-free elimination)."""
    G, H, dg, dh = coefficients(g, x), coefficients(h, x), degree(g, x), degree(h, x)
    N = dg + dh
    M = [[{}] * i + [G.get(dg - j, {}) for j in range(dg + 1)] + [{}] * (dh - 1 - i) for i in range(dh)]
    M += [[{}] * i + [H.get(dh - j, {}) for j in range(dh + 1)] + [{}] * (dg - 1 - i) for i in range(dg)]
    sign, prev = 1, const(1, n)
    for k in range(N - 1):
        p = min((r for r in range(k, N) if M[r][k]), key=lambda r: len(M[r][k]), default=None)
        if p is None:
            return {}
        if p != k:
            M[k], M[p], sign = M[p], M[k], -sign
        for i in range(k + 1, N):
            for j in range(k + 1, N):
                t = mul(M[k][k], M[i][j])
                if M[i][k] and M[k][j]:
                    t = add(t, mul(M[i][k], M[k][j]), -1)
                M[i][j] = quotient(t, prev)
                assert M[i][j] is not None
        prev = M[k][k]
    return {e: sign * c for e, c in M[-1][-1].items()}


def cross(u, v):
    return [add(mul(u[1], v[2]), mul(u[2], v[1]), -1), add(mul(u[2], v[0]), mul(u[0], v[2]), -1),
            add(mul(u[0], v[1]), mul(u[1], v[0]), -1)]


def det(u, v, w):
    c = cross(v, w)
    return add(add(mul(u[0], c[0]), mul(u[1], c[1])), mul(u[2], c[2]))
