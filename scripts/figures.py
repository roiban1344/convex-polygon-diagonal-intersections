#!/usr/bin/env python3
"""Draws the figures of the README and the paper from data/witnesses.json.  Needs numpy, scipy and matplotlib.

    python3 scripts/figures.py            writes figures/{small,octagon,nonagon,slots,order,fiftyfive,gallery,composition,ninetysix,closure-geometry,closure-order}.{png,pdf}
"""
import json
import sys
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"
INK, LINE, GREY, RED = "#24292f", "#c9ced6", "#8b949e", "#cf222e"
MARK = {3: ("#2a78d6", "o", 70), 4: ("#eb6834", "s", 62)}
plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "cm", "pdf.fonttype": 42})


def load():
    W = json.loads((ROOT / "data" / "witnesses.json").read_text())
    out = {}
    for n, D in W.items():
        for I, X in D.items():
            if isinstance(X, dict):
                val = lambda s: (lambda a, b: float(a) / float(b))(*(s.split("/") + ["1"])[:2])
                lo, hi = map(val, X["interval"])
                r = [z.real for z in np.roots([val(c) for c in X["polynomial"]][::-1]) if abs(z.imag) < 1e-9 and lo <= z.real <= hi]
                X = [[sum(val(c) * r[0] ** k for k, c in enumerate(e)) for e in p] for p in X["vertices"]]
            out[int(n), int(I)] = np.array(X, float)
    return out


def symmetric(X):
    """Is the polygon invariant under x -> -x (up to a translation)?"""
    Y = X - [(X[:, 0].max() + X[:, 0].min()) / 2, 0]
    S = {tuple(np.round(p, 9)) for p in Y}
    return all((round(-a, 9) + 0.0, b) in S for a, b in S)


def regular(n, phase=None):
    a = np.pi / 2 + (np.pi / n if phase is None else phase) + 2 * np.pi * np.arange(n) / n
    return np.c_[np.cos(a), np.sin(a)]


def near_regular(X):
    """Move the polygon close to a regular one by a projective map (this does not change which diagonals meet)."""
    n = len(X)
    X = (X - X.mean(0)) / np.sqrt(((X - X.mean(0)) ** 2).sum(1).mean())
    ph = np.angle(np.exp(1j * (np.arctan2(X[:, 1], X[:, 0]) - 2 * np.pi * np.arange(n) / n)).mean())
    R = np.c_[np.cos(ph + 2 * np.pi * np.arange(n) / n), np.sin(ph + 2 * np.pi * np.arange(n) / n)]

    def image(h):
        Y = np.c_[X, np.ones(n)] @ np.append(h, 1).reshape(3, 3).T
        return Y[:, :2] / Y[:, 2:]

    Y = image(least_squares(lambda h: (image(h) - R).ravel(), np.eye(3).ravel()[:8]).x)
    area = [np.linalg.det(np.c_[Y[list(t)], np.ones(3)]) for t in combinations(range(n), 3)]
    return Y if min(area) > 0 else X


def upright(X):
    """Turn a polygon with a mirror axis through a vertex or an edge so that the axis is vertical."""
    n, best = len(X), None
    Y = X - X.mean(0)
    for t in range(n):
        for sh in (0, 1):
            m = [(2 * t + sh - i) % n for i in range(n)]
            mid = (Y + Y[m]) / 2
            u = np.linalg.svd(mid)[2][0]
            M = 2 * np.outer(u, u) - np.eye(2)
            e = np.abs(Y @ M - Y[m]).max()
            if best is None or e < best[0]:
                best = (e, u)
    if best[0] > 1e-9:
        return None
    u = best[1]
    return Y @ np.array([[u[1], u[0]], [-u[0], u[1]]])


def prepare(n, I, X):
    if (n, I) in ((3, 0), (4, 1), (5, 5), (6, 13)):
        X = regular(n)
        if n == 6:
            X = regular(6, 0)
        if n == 3 or n == 5:
            X = regular(n, 0)
    elif symmetric(X):
        X = X / np.ptp(X, axis=0)
    else:
        Y = upright(X)
        X = near_regular(X) if Y is None else Y
    X = X - (X.max(0) + X.min(0)) / 2
    return X / np.abs(X).max()


def points(X):
    P = []
    for a, b, c, d in combinations(range(len(X)), 4):
        u, v, w = X[c] - X[a], X[d] - X[b], X[b] - X[a]
        P.append(X[a] + (w[0] * v[1] - w[1] * v[0]) / (u[0] * v[1] - u[1] * v[0]) * u)
    out, left = [], np.array(P).reshape(-1, 2)
    while len(left):
        same = np.abs(left - left[0]).sum(1) < 1e-7
        out.append((left[0], round((1 + (1 + 8 * same.sum()) ** 0.5) / 2)))
        left = left[~same]
    return out


def cell(ax, X, I, size=1.0, font=13):
    P, n = points(X), len(X)
    assert len(P) == I, (n, I, len(P))
    for i, j in combinations(range(n), 2):
        if 1 < j - i < n - 1:
            ax.plot(*X[[i, j]].T, color=LINE, lw=0.8 * size, zorder=1)
    ax.fill(*X.T, fc="none", ec=INK, lw=1.7 * size, zorder=2)
    for k, (c, m, s) in {2: (GREY, "o", 5), **MARK}.items():
        q = np.array([p for p, kk in P if kk == k])
        if len(q):
            ax.scatter(*q.T, s=s * size ** 2, color=c, marker=m, ec="white" if k > 2 else "none", lw=size if k > 2 else 0, zorder=2 + k)
    frame(ax, I, font, INK)


def cross(ax, I, size=1.0, font=13):
    for s in (1, -1):
        ax.plot([-0.42, 0.42], [-0.42 * s, 0.42 * s], color=RED, lw=3 * size, alpha=0.75, solid_capstyle="round")
    frame(ax, I, font, "#9aa0a8", weight="normal")


def frame(ax, I, font, color, weight="bold"):
    ax.set_xlim(-1.08, 1.08)
    ax.set_ylim(-1.08, 1.08)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(str(I), fontsize=font, color=color, fontweight=weight, fontfamily="DejaVu Serif", pad=3)


def legend(fig, x, y, ks, font):
    h = [Line2D([], [], ls="", marker="o", color=GREY, ms=4)]
    h += [Line2D([], [], ls="", marker=MARK[k][1], color=MARK[k][0], mec="white", ms=10) for k in ks]
    h += [Line2D([], [], ls="", marker="x", color=RED, mew=2.5, ms=9)]
    fig.legend(h, ["2 diagonals"] + [f"{k} diagonals" for k in ks] + ["impossible"], loc="center", bbox_to_anchor=(x, y),
               frameon=False, fontsize=font, labelspacing=0.7)


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=110, facecolor="white")
    fig.savefig(OUT / f"{name}.pdf")
    plt.close(fig)


def small(W):
    w0, h0 = 13.4, 5.0
    fig = plt.figure(figsize=(w0, h0))

    def put(x, y, n, I):
        ax = fig.add_axes([x / w0, y / h0, 1.62 / w0, 1.62 / h0])
        cell(ax, prepare(n, I, W[n, I]), I) if (n, I) in W else cross(ax, I)

    def rule(*c):
        fig.add_artist(Line2D([c[0] / w0, c[2] / w0], [c[1] / h0, c[3] / h0], color="#d0d7de", lw=1.4))

    x = 0.15
    for n, values in ((3, [0]), (4, [1]), (5, [5]), (6, [13, 14, 15])):
        fig.text((x + 0.05) / w0, 4.78 / h0, f"$n={n}$", fontsize=15, color="#57606a", va="center")
        for I in values:
            put(x, 2.75, n, I)
            x += 1.8
        if n < 6:
            rule(x + 0.02, 2.73, x + 0.02, 4.9)
            x += 0.2
    rule(0.1, 2.5, w0 - 0.1, 2.5)
    fig.text(0.2 / w0, 2.27 / h0, "$n=7$", fontsize=15, color="#57606a", va="center")
    for k in range(7):
        put(0.15 + 1.87 * k, 0.2, 7, 29 + k)
    legend(fig, (w0 - 1) / w0, 3.5 / h0, (3,), 10)
    save(fig, "small")


def grid(W, n, first, last, rows, cols, figsize, margins, size, font, at, name):
    fig, axs = plt.subplots(rows, cols, figsize=figsize)
    for k, ax in enumerate(axs.ravel()):
        I = first + k
        if I > last:
            ax.axis("off")
        elif (n, I) in W:
            cell(ax, prepare(n, I, W[n, I]), I, size, font)
        else:
            cross(ax, I, size, font)
    fig.subplots_adjust(*margins)
    legend(fig, *at, (3, 4), 12)
    save(fig, name)


def line(ax, p, q, **kw):
    ax.plot([p[0], q[0]], [p[1], q[1]], **kw)


def meet(X, a, b, c, d):
    u, v, w = X[b] - X[a], X[d] - X[c], X[c] - X[a]
    return X[a] + (w[0] * v[1] - w[1] * v[0]) / (u[0] * v[1] - u[1] * v[0]) * u


def order():
    """Two points on a common diagonal of a nonagon whose other diagonals demand opposite orders."""
    X = regular(9, 0)
    fig, axs = plt.subplots(1, 2, figsize=(8.2, 4.1))
    for ax, (d, e) in zip(axs, (((0, 3), (3, 7)), ((2, 5), (2, 6)))):
        ax.fill(*X.T, fc="none", ec=LINE, lw=1.2)
        line(ax, X[1], X[4], color=INK, lw=2)
        line(ax, X[d[0]], X[d[1]], color=MARK[3][0], lw=1.8)
        line(ax, X[e[0]], X[e[1]], color=MARK[4][0], lw=1.8)
        for dd, name, col in ((d, "$X$", MARK[3][0]), (e, "$Y$", MARK[4][0])):
            p = meet(X, 1, 4, *dd)
            ax.scatter(*p, s=45, color=col, zorder=5, ec="white")
            ax.annotate(name, p, textcoords="offset points", xytext=(7, 6), fontsize=13, color=col)
        for i in range(9):
            ax.annotate(str(i), X[i] * 1.13, ha="center", va="center", fontsize=11)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_xlim(-1.25, 1.25)
        ax.set_ylim(-1.2, 1.25)
    fig.tight_layout()
    save(fig, "order")


def slots(W):
    X = regular(8)
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 4.3))
    ax = axs[0]
    ax.fill(*X.T, fc="none", ec=INK, lw=1.5)
    for i in range(4):
        line(ax, X[i], X[i + 4], color=MARK[4][0], lw=1.6)
    for i in range(8):
        line(ax, X[i], X[(i + 3) % 8], color=MARK[3][0], lw=1)
        p = meet(X, i, (i + 3) % 8, (i + 1) % 8, (i + 4) % 8)
        ax.scatter(*p, s=16, color=INK, zorder=4)
        ax.annotate(f"$X_{i}$", p * 1.3, ha="center", va="center", fontsize=9, bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.9))
        ax.annotate(f"$v_{i}$", X[i] * 1.12, ha="center", va="center", fontsize=11)
    ax.scatter(0, 0, s=45, marker="s", color=MARK[4][0], zorder=5, ec="white")
    ax.annotate("$O$", (0.07, -0.12), fontsize=11)
    ax.set_aspect("equal")
    ax.axis("off")
    cell(axs[1], prepare(8, 55, W[8, 55]), 55, 1.1, 13)
    fig.tight_layout()
    save(fig, "slots")


def fiftyfive(W):
    """The rational witness in the paper, and the eight-slot cycle of its triple points."""
    X = W[8, 55] / 1392300
    fig, (ax, cycle) = plt.subplots(1, 2, figsize=(9.6, 4.8), gridspec_kw={"width_ratios": [1.15, 1]})
    ax.fill(*X.T, fc="none", ec=INK, lw=1.7)
    for i, j in combinations(range(8), 2):
        if 1 < j - i < 7:
            length = min(j - i, 8 - j + i)
            color = LINE if length == 2 else MARK[3][0] if length == 3 else MARK[4][0]
            ax.plot(*X[[i, j]].T, color=color, lw=0.65 if length == 2 else 1.15, alpha=0.9, zorder=1)
    centre = X.mean(axis=0)
    for i, p in enumerate(X):
        offset = (p - centre) / np.linalg.norm(p - centre) * 11
        ax.annotate(str(i), p, xytext=offset, textcoords="offset points", ha="center", va="center", fontsize=10)
        ax.scatter(*p, s=13, color=INK, zorder=4)
    labels = {"$O$": ((1/5, 4/5), (10, -9)), "$A_0$": ((11/20, 1), (4, 12)),
              "$B_3$": ((5/58, 53/58), (-21, 8)), "$B_4$": ((0, 3/4), (-18, -12)),
              "$B_6$": ((3/23, 12/23), (-17, -9)), "$B_7$": ((11/31, 20/31), (14, 6))}
    for name, (p, offset) in labels.items():
        color = MARK[4][0] if name == "$O$" else MARK[3][0]
        marker = "s" if name == "$O$" else "o"
        ax.scatter(*p, s=55, marker=marker, color=color, ec="white", lw=0.9, zorder=5)
        ax.annotate(name, p, xytext=offset, textcoords="offset points", ha="center", va="center",
                    fontsize=12, color=INK, zorder=6,
                    bbox=dict(fc="white", ec="none", alpha=0.92, pad=0.5))
    assert len(points(X)) == 55
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(X[:, 0].min() - 0.17, X[:, 0].max() + 0.17)
    ax.set_ylim(-0.13, X[:, 1].max() + 0.16)
    ax.set_title(r"$70-5-2\cdot5=55$", fontsize=18, color=INK, pad=12)

    ring = regular(8, 0)
    for i in range(8):
        j = (i + 1) % 8
        line(cycle, ring[i], ring[j], color=LINE, lw=1.3, zorder=1)
    line(cycle, ring[0], ring[1], color=MARK[3][0], lw=5, solid_capstyle="round", zorder=2)
    for i, p in enumerate(ring):
        occupied = i in (3, 4, 6, 7)
        merged = i in (0, 1)
        cycle.scatter(*p, s=127, fc=MARK[3][0] if occupied else "white",
                      ec=MARK[3][0] if occupied or merged else GREY, lw=2, zorder=4)
        cycle.text(*(p * 1.23), rf"$X_{i}$", fontsize=13, ha="center", va="center", color=INK)
        if occupied:
            cycle.text(*(p * 0.73), rf"$B_{i}$", fontsize=12, ha="center", va="center", color=MARK[3][0])
    cycle.text(*((ring[0] + ring[1]) * 0.37), "$A_0$", fontsize=14, color=MARK[3][0], ha="center", va="center")
    cycle.scatter(0, 0, s=95, marker="s", color=MARK[4][0], ec="white", lw=1, zorder=4)
    cycle.text(0, -0.16, "$O$", fontsize=12, ha="center", color=INK)
    cycle.set_aspect("equal")
    cycle.axis("off")
    cycle.set_xlim(-1.42, 1.42)
    cycle.set_ylim(-1.42, 1.42)
    fig.tight_layout(pad=1.2)
    save(fig, "fiftyfive")


def gallery(W):
    """Three exact witnesses presented as a geometric triptych for the project entrance."""
    background, ink, thin, accent = "#101d2a", "#f7f0e4", "#67808e", "#fac070"
    fig, axs = plt.subplots(1, 3, figsize=(12.8, 5.0), facecolor=background)
    for ax, (n, I) in zip(axs, ((8, 49), (8, 55), (9, 94))):
        X = prepare(n, I, W[n, I])
        P = points(X)
        assert len(P) == I
        s1 = sum(k == 3 for _, k in P)
        s2 = sum(k == 4 for _, k in P)
        for i, j in combinations(range(n), 2):
            is_side = j - i in (1, n - 1)
            ax.plot(*X[[i, j]].T, color=ink if is_side else thin,
                    lw=1.6 if is_side else 0.75, alpha=1 if is_side else 0.72, zorder=1)
        for p, k in P:
            size, c, marker = {2: (5, thin, "o"), 3: (33, "#8bcbe0", "o"), 4: (65, accent, "s")}[k]
            ax.scatter(*p, s=size, color=c, marker=marker, ec=background if k > 2 else "none", lw=0.7, zorder=3)
        ax.scatter(*X.T, color=ink, s=16, zorder=4)
        ax.set_xlim(-1.14, 1.14)
        ax.set_ylim(-1.14, 1.14)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.text(0.5, 1.08, rf"$n={n}$", transform=ax.transAxes, ha="center", color="#aec1ca", fontsize=13)
        ax.text(0.5, -0.08, str(I), transform=ax.transAxes, ha="center", va="top", color=ink,
                fontsize=44, fontfamily="DejaVu Serif")
        ax.text(0.5, -0.31, rf"${n*(n-1)*(n-2)*(n-3)//24}-2\cdot{s1}-5\cdot{s2}$",
                transform=ax.transAxes, ha="center", color="#aec1ca", fontsize=14)
    fig.subplots_adjust(left=0.035, right=0.965, bottom=0.26, top=0.88, wspace=0.14)
    for x in (0.344, 0.656):
        fig.add_artist(Line2D([x, x], [0.10, 0.92], transform=fig.transFigure, color="#334858", lw=0.8))
    fig.savefig(OUT / "gallery.png", dpi=150, facecolor=background)
    fig.savefig(OUT / "gallery.pdf", facecolor=background)
    plt.close(fig)


def composition(W):
    """Two polygonal chains joined without creating any mixed multiple points."""
    sys.path.insert(0, str(ROOT / "verify"))
    from composition import composed_example
    X = np.array(composed_example(json.loads((ROOT / "data" / "witnesses.json").read_text())), dtype=float)
    # The separate witnesses retain their projective incidence structure.
    fig = plt.figure(figsize=(9, 5.3))
    for n, I, left, D in ((6, 13, 0.13, 2), (8, 49, 0.65, 21)):
        ax = fig.add_axes([left, 0.55, 0.22, 0.37])
        cell(ax, prepare(n, I, W[n, I]), I, size=1.0, font=14)
        ax.set_title(rf"$D={D}$", fontsize=14, color=INK, pad=3)
    ax = fig.add_axes([0.06, 0.08, 0.88, 0.40])
    # Show the inherited diagonals only. Ordinary mixed crossings are omitted.
    ax.fill(*X.T, fc="none", ec=INK, lw=1.5)
    for block in (X[:6], X[6:]):
        n = len(block)
        for i, j in combinations(range(n), 2):
            ax.plot(*block[[i, j]].T, color=INK if j-i in (1, n-1) else LINE,
                    lw=1.2 if j-i in (1, n-1) else 0.7, zorder=2)
        ax.scatter(*block.T, s=16, color=INK, zorder=5)
    for x in (0.5, 2.5):
        ax.annotate("", xy=(x, 0.025), xytext=(x, 0.25),
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    ax.text(1.5, -0.66, r"$D=2+21=23\qquad I=\binom{14}{4}-23=978$", color=INK,
            ha="center", va="top", fontsize=16)
    ax.set_aspect("equal")
    ax.set_xlim(-0.10, 3.10)
    ax.set_ylim(-0.87, 0.26)
    ax.axis("off")
    save(fig, "composition")


def ninetysix(W):
    """Two nonagons with 96 intersection points: the witness of the appendix, and one inscribed in a circle."""
    sys.path.insert(0, str(ROOT / "verify"))
    from parabola import PARAMETERS
    x = np.array([a + b * 5 ** 0.5 for a, b in PARAMETERS])
    Y = np.c_[4 * x, 4 - x * x] / (4 + x * x)[:, None]  # the map of the paper, with the mirror axis vertical
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.9))
    for ax, X, title in zip(axs, (prepare(9, 96, W[9, 96]), Y),
                            (r"$126-2\cdot10-5\cdot2=96$", r"$126-2\cdot15=96$")):
        cell(ax, X, 96, size=1.15)
        ax.set_title(title, fontsize=16, color=INK, pad=6)
    axs[1].add_patch(plt.Circle((0, 0), 1, fc="none", ec=GREY, lw=0.9, ls="--", zorder=0))
    fig.subplots_adjust(0.01, 0.01, 0.99, 0.92, 0.06)
    save(fig, "ninetysix")


def closure_geometry(W):
    """First rows of the Pappus and Desargues tables, using the witness for 49."""
    # The projective map sends E_0, E_2 and E_3 to finite exterior points.
    V = W[8, 49]
    V = (V - V.mean(axis=0)) / 3
    V = V / (1 - 0.4 * V.sum(axis=1))[:, None]
    X = {i: meet(V, i, (i + 3) % 8, (i + 1) % 8, (i + 4) % 8) for i in (0, 1, 2, 4)}
    E = {i: meet(V, (i + 1) % 8, (i + 3) % 8, (i + 5) % 8, (i + 7) % 8) for i in (0, 2, 3)}
    for i, point in X.items():
        assert abs(np.linalg.det([V[(i + 6) % 8] - V[(i + 2) % 8], point - V[(i + 2) % 8]])) < 1e-9
    for i, point in E.items():
        assert abs(np.linalg.det([V[i + 4] - V[i], point - V[i]])) < 1e-9

    blue, teal, amber = MARK[3][0], '#287d75', MARK[4][0]
    fig, (pappus, desargues) = plt.subplots(1, 2, figsize=(11.8, 5.8))

    def span(ax, a, b, crossing, **kw):
        """Draw a side and its continuation as far as its marked crossing."""
        direction = b - a
        t = np.dot(crossing - a, direction) / np.dot(direction, direction)
        lo, hi = min(0, t), max(1, t)
        line(ax, a + lo * direction, a + hi * direction, **kw)

    def label(ax, name, xy, offset, color=INK, size=13):
        ax.annotate(name, xy, xytext=offset, textcoords='offset points', ha='center', va='center',
                    fontsize=size, color=color, zorder=12,
                    bbox=dict(fc='white', ec='none', alpha=0.94, pad=0.25))

    def vertices(ax, accented):
        ax.fill(*V.T, fc='none', ec=LINE, lw=1.25, zorder=0)
        centre = V.mean(axis=0)
        for i, pt in enumerate(V):
            offset = (pt - centre) / np.linalg.norm(pt - centre) * 11
            ax.scatter(*pt, s=26, fc='white' if i in accented else INK,
                       ec=amber if i in accented else 'white', lw=1.4 if i in accented else 0.6, zorder=9)
            label(ax, str(i), pt, offset, amber if i in accented else INK, 12)
        ax.set_aspect('equal')
        ax.axis('off')

    # Pappus: two bases, six cross-joins, and their three collinear crossings.
    vertices(pappus, {4, 6})
    for a, b in ((0, 4), (1, 4), (3, 6), (2, 6)):
        line(pappus, V[a], V[b], color=GREY, lw=1.15, zorder=2)
    for a, b in ((0, 2), (3, 7)):
        span(pappus, V[a], V[b], E[3], color=GREY, lw=1.15, zorder=2)
    line(pappus, V[0], V[3], color=blue, lw=2.2, zorder=3)
    line(pappus, V[2], V[5], color=teal, lw=2.2, zorder=3)
    span(pappus, V[4], V[6], E[3], color=amber, lw=2, zorder=4)
    for i, offset in ((0, (2, -13)), (1, (14, 6)), (2, (-14, 6))):
        pappus.scatter(*X[i], s=47, color=blue, ec='white', lw=0.8, zorder=10)
        label(pappus, rf'$X_{i}$', X[i], offset, blue)
    pappus.scatter(*E[3], s=75, fc='white', ec=amber, lw=2, zorder=10)
    label(pappus, '$E_3$', E[3], (-10, -12), amber, 15)
    pappus.set_xlim(-1.52, 1.97)
    pappus.set_ylim(-1.52, 1.97)
    pappus.set_title('Pappus', fontsize=15, color=INK, fontfamily='DejaVu Serif', pad=10)
    pappus.text(0.5, -0.035, r'$X_0,\ X_1,\ X_2\ \Longrightarrow\ E_3$', transform=pappus.transAxes,
                ha='center', va='top', fontsize=16, color=INK)

    # Desargues: the two triangles are in perspective from vertex 0.
    vertices(desargues, {1, 7})
    span(desargues, V[0], V[4], E[0], color=LINE, lw=1.35, ls='--', zorder=1)
    for end in (3, 5):
        line(desargues, V[0], V[end], color=LINE, lw=1.35, ls='--', zorder=1)
    A = (V[4], X[0], X[4])
    B = (E[0], V[3], V[5])
    for (i, j), q in zip(((0, 1), (0, 2), (1, 2)), (V[1], V[7], E[2])):
        for triangle, color in ((A, blue), (B, teal)):
            span(desargues, triangle[i], triangle[j], q, color=color, lw=0.9, alpha=0.7, ls=':', zorder=2)
            line(desargues, triangle[i], triangle[j], color=color, lw=1.8, zorder=3)
    span(desargues, V[1], V[7], E[2], color=amber, lw=2, zorder=5)
    for i, offset in ((0, (8, 9)), (4, (-7, -13))):
        desargues.scatter(*X[i], s=50, color=blue, ec='white', lw=0.8, zorder=10)
        label(desargues, rf'$X_{i}$', X[i], offset, blue)
    desargues.scatter(*E[0], s=66, fc='white', ec=teal, lw=1.7, zorder=10)
    label(desargues, '$E_0$', E[0], (16, 1), teal)
    desargues.scatter(*E[2], s=75, fc='white', ec=amber, lw=2, zorder=10)
    label(desargues, '$E_2$', E[2], (0, -14), amber, 15)
    desargues.set_xlim(-2.80, 1.97)
    desargues.set_ylim(-2.80, 1.97)
    desargues.set_title('Desargues', fontsize=15, color=INK, fontfamily='DejaVu Serif', pad=10)
    desargues.text(0.5, -0.035, r'$E_0,\ X_0,\ X_4\ \Longrightarrow\ E_2$', transform=desargues.transAxes,
                   ha='center', va='top', fontsize=16, color=INK)
    fig.subplots_adjust(left=0.035, right=0.965, bottom=0.14, top=0.90, wspace=0.12)
    save(fig, 'closure-geometry')


def closure_order(W):
    """The affine chart in the exceptional orbit, again drawn from the witness for 49."""
    H = np.c_[W[8, 49], np.ones(8)]
    frame = np.linalg.inv(H[:3].T)
    transform = np.diag(1 / (frame @ H[3])) @ frame
    P = H @ transform.T
    assert np.allclose(P[:2, 2], 0)
    V = P[2:, :2] / P[2:, 2:]
    a, b = V[2]
    c, d = V[3]
    af, f = V[4]
    ch, h = V[5]
    assert 1 < b < d < f < h and np.isclose(c * b, af) and np.isclose(a * f, af) and np.isclose(c * h, ch)
    fig, ax = plt.subplots(figsize=(9.8, 5.4))
    blue, amber = MARK[3][0], MARK[4][0]
    # Lines through vertices 0 and 1 become horizontal and vertical, respectively.
    for y, text in ((0, '$0$'), (1, '$1$'), (b, '$b$'), (d, '$d$'), (f, '$f$'), (h, '$h$')):
        ax.axhline(y, color=LINE, lw=0.75, ls=':' if y not in (0, 1, d) else '-', zorder=0)
        ax.text(-0.065, y, text, ha='right', va='center', fontsize=13, color=INK,
                bbox=dict(fc='white', ec='none', pad=0.5), zorder=6)
    for x, text in ((a, '$a$'), (c, '$c$'), (af, '$af$')):
        ax.axvline(x, color=LINE, lw=0.75, zorder=0)
        ax.text(x, -0.12, text, ha='center', va='top', fontsize=13, color=INK,
                bbox=dict(fc='white', ec='none', pad=0.5), zorder=6)
    for i, j in ((2, 5), (2, 6), (3, 6), (4, 7), (3, 7)):
        line(ax, V[i - 2], V[j - 2], color=GREY, lw=1.0, zorder=1)
    ax.plot(*V.T, color=INK, lw=2.1, zorder=3)
    # The conclusion X_6 is the concurrence of 04, 16 and 27.
    ax.axhline(b, color=amber, lw=1.8, zorder=2)
    ax.axvline(af, color=amber, lw=1.8, zorder=2)
    line(ax, V[0], V[5], color=amber, lw=1.8, zorder=2)
    for m, pt in enumerate(V, 2):
        ax.scatter(*pt, s=35, color=INK, ec='white', lw=0.7, zorder=6)
        ax.annotate(str(m), pt, xytext=(0, 12), textcoords='offset points', fontsize=12, ha='center', va='center')
    known = ((0, (a, 1), (6, -14)), (2, (c*b/d, b), (-6, 13)), (4, (a*d, d), (-13, 13)),
             (5, (af, d), (15, -4)), (7, (c, 1), (0, -14)))
    for k, pt, offset in known:
        ax.scatter(*pt, s=42, color=blue, ec='white', lw=0.8, zorder=7)
        ax.annotate(rf'$X_{k}$', pt, xytext=offset, textcoords='offset points', ha='center', va='center',
                    fontsize=13, color=blue, bbox=dict(fc='white', ec='none', alpha=0.95, pad=0.2), zorder=8)
    ax.scatter(af, b, s=73, fc='white', ec=amber, lw=2, zorder=8)
    ax.annotate('$X_6$', (af, b), xytext=(15, 8), textcoords='offset points', ha='left', va='center',
                fontsize=14, color=amber, bbox=dict(fc='white', ec='none', alpha=0.95, pad=0.2), zorder=9)
    ax.text(4.13, b, '$04$', color=amber, fontsize=13, ha='left', va='bottom')
    ax.text(af, 2.19, '$16$', color=amber, fontsize=13, ha='center', va='bottom')
    ax.text(3.60, 1.80, '$27$', color=amber, fontsize=13, ha='left', va='top')
    ax.set_xlim(-0.2, 4.47)
    ax.set_ylim(-0.25, 2.35)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title(r'$1<b<d<f<h\qquad bc=af$', fontsize=17, color=INK, pad=11)
    fig.tight_layout(pad=1.1)
    save(fig, 'closure-order')


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    W = load()
    small(W)
    grid(W, 8, 49, 70, 4, 6, (12, 8.9), (0.01, 0.01, 0.99, 0.96, 0.04, 0.16), 1.0, 14, (0.84, 0.115), "octagon")
    grid(W, 9, 84, 126, 5, 9, (16, 9.6), (0.01, 0.01, 0.99, 0.965, 0.04, 0.15), 0.82, 13, (0.89, 0.09), "nonagon")
    order()
    slots(W)
    fiftyfive(W)
    gallery(W)
    composition(W)
    ninetysix(W)
    closure_geometry(W)
    closure_order(W)
    sys.exit(0)
