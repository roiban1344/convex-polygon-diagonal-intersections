#!/usr/bin/env python3
"""Draws the figures of the paper on decagons.  Needs numpy, scipy and matplotlib.

    python3 decagon/scripts/figures.py     writes decagon/figures/{decagons,gaps,extension,progression,common}.{pdf,png}
"""
import json
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from figures import GREY, INK, LINE, near_regular, plt, points, upright  # noqa: E402
import numpy as np  # noqa: E402

OUT = HERE.parent / "figures"
MARK = {3: ("#2a78d6", "o", 26), 4: ("#eb6834", "s", 34), 5: ("#4a3aa7", "p", 80)}
RED = "#cf222e"


def load():
    W = json.loads((HERE.parent / "data" / "witnesses.json").read_text())
    out = {}
    for name, X in W.items():
        val = lambda s: (lambda a, b: float(a) / float(b))(*(s.split("/") + ["1"])[:2])  # noqa: E731
        lo, hi = map(val, X["interval"])
        r = [z.real for z in np.roots([val(c) for c in X["polynomial"]][::-1]) if abs(z.imag) < 1e-9 and lo <= z.real <= hi]
        P = np.array([[sum(val(c) * r[0] ** k for k, c in enumerate(e)) for e in p] for p in X["vertices"]])
        a = np.roll(P, -1, 0)
        if (P[:, 0] * a[:, 1] - P[:, 1] * a[:, 0]).sum() < 0:
            P = P[::-1]
        out[name] = P
    return out


def shape(X):
    Y = near_regular(X)
    Z = upright(Y)
    Y = Y if Z is None else Z
    return (Y - (Y.max(0) + Y.min(0)) / 2) / np.abs(Y - (Y.max(0) + Y.min(0)) / 2).max()


def draw(ax, X, marks=True, color=LINE):
    n = len(X)
    for i, j in combinations(range(n), 2):
        if 1 < j - i < n - 1:
            ax.plot(*X[[i, j]].T, color=color, lw=.7, zorder=1)
    ax.plot(*np.r_[X, X[:1]].T, color=INK, lw=1.4, zorder=2)
    for p, k in points(X):
        if k > 2 and marks:
            c, m, s = MARK[k]
            ax.scatter(*p, color=c, marker=m, s=s, zorder=4, lw=0)
    ax.set_aspect("equal")
    ax.axis("off")


def save(fig, name):
    for e in ("pdf", "png"):
        fig.savefig(OUT / f"{name}.{e}", dpi=200, bbox_inches="tight", metadata={"CreationDate": None} if e == "pdf" else None)
    plt.close(fig)


def decagons(W):
    fig, ax = plt.subplots(2, 2, figsize=(8.6, 9.4), gridspec_kw=dict(hspace=.28, wspace=.08))
    for a, v, t in zip(ax.flat, ("153", "153-five", "154", "155"), (r"$210-2\cdot21-5\cdot3$", r"$210-2\cdot24-9\cdot1$",
                                              r"$210-2\cdot18-5\cdot4$", r"$210-2\cdot18-5\cdot2-9\cdot1$")):
        X = shape(W[v])
        draw(a, X)
        for i, p in enumerate(X):
            a.annotate(str(i), p * 1.09, ha="center", va="center", fontsize=8, color=GREY)
        a.set_title(v[:3], fontsize=17, color=INK, y=-.13)
        a.text(.5, -.2, t, transform=a.transAxes, ha="center", fontsize=10, color=GREY)
    save(fig, "decagons")


def gaps():
    D = {6: {0, 2}, 7: {0, 2, 4, 6}, 8: {0, 2, 21} | set(range(4, 19)), 9: {0, 2, 32} | set(range(4, 31)),
         10: {0, 2} | set(range(4, 58))}
    top = {6: 2, 7: 6, 8: 21, 9: 42, 10: 84}
    fig, ax = plt.subplots(figsize=(10, 2.5))
    for r, n in enumerate(D):
        for d in range(top[n] + 1):
            m = max(D[n])
            c = "#2a78d6" if d in D[n] else RED if d < m and d not in (1, 3) else GREY if d < m else "#dfe3e8"
            ax.add_patch(plt.Rectangle((d + .08, -r + .15), .84, .7, color=c, lw=0))
        ax.text(-1, -r + .5, f"$n={n}$", ha="right", va="center", fontsize=11)
        ax.text(top[n] + 1.8, -r + .5, f"{top[n]}", ha="left", va="center", fontsize=9, color=GREY)
        if max(D[n]) < top[n]:
            ax.text(max(D[n]) + .5, -r + .9, f"{max(D[n])}", ha="center", va="bottom", fontsize=8, color="#2a78d6")
    ax.set_xlim(-7, 90)
    ax.set_ylim(-4.9, 1)
    ax.axis("off")
    save(fig, "gaps")


def extension(W):
    """The decagon with 155 points: nonagon with 94 points and the lines of the added vertex."""
    X = W["155"]
    sub = [i for i in range(10) if len(points(np.delete(X, i, 0))) == 94]
    X = shape(np.roll(X, -sub[0], 0))
    fig, ax = plt.subplots(1, 2, figsize=(8.4, 4.1))
    N = X[1:]
    draw(ax[0], N)
    ax[0].set_title("94", fontsize=17, color=INK, y=-.12)
    n = 10
    for i, j in combinations(range(1, n), 2):
        if (i, j) != (1, 9) and j - i > 1:
            ax[1].plot(*X[[i, j]].T, color=LINE, lw=.7, zorder=1)
    ax[1].plot(*X[[1, 9]].T, color=LINE, lw=.7, zorder=1)
    for j in range(2, 9):
        ax[1].plot(*X[[0, j]].T, color=RED, lw=1, zorder=2)
    ax[1].plot(*np.r_[X, X[:1]].T, color=INK, lw=1.4, zorder=2)
    for p, k in points(X):
        if k > 2:
            c, m, s = MARK[k]
            ax[1].scatter(*p, color=c, marker=m, s=s, zorder=4, lw=0)
    ax[1].scatter(*X[0], color=RED, s=45, zorder=5)
    ax[1].set_aspect("equal")
    ax[1].axis("off")
    ax[1].set_title("155", fontsize=17, color=INK, y=-.12)
    for a in ax:
        a.set_xlim(-1.12, 1.12)
        a.set_ylim(-1.12, 1.12)
    save(fig, "extension")


def progression():
    """Three concurrent lines of the model: x = q, the chord (0, q^2), the chord (1, q^4)."""
    q = 1.324717957244746
    fig, ax = plt.subplots(figsize=(6.2, 3.7))
    t = np.linspace(-.12, 3.35, 300)
    ax.plot(t, t ** 2, color=GREY, lw=1)
    f = lambda a: (a, a * a)  # noqa: E731
    for k in range(5):
        ax.scatter(*f(q ** k), color=INK, s=18, zorder=4)
        ax.annotate(["$1$", "$q$", "$q^2$", "$q^3$", "$q^4$"][k], f(q ** k), xytext=(7, -9), textcoords="offset points", fontsize=11)
    ax.scatter(0, 0, color=INK, s=18, zorder=4)
    ax.annotate("$0$", (0, 0), xytext=(-3, -14), textcoords="offset points", fontsize=11)
    ax.plot([q, q], [q * q, 7.4], color="#4a3aa7", lw=1.5)
    ax.annotate(r"$\infty$", (q, 7.4), xytext=(-5, 4), textcoords="offset points", fontsize=12)
    ax.plot(*zip(f(0), f(q ** 2)), color="#2a78d6", lw=1.5)
    ax.plot(*zip(f(1), f(q ** 4)), color="#eb6834", lw=1.5)
    ax.scatter(q, q ** 3, color=RED, s=42, zorder=5)
    ax.set_ylim(-1.2, 10.8)
    ax.axis("off")
    save(fig, "progression")


def common(W):
    """The nonagon shared by the decagon with 154 points and the decagon with 153 points and a point on 5 diagonals."""
    def projective(X, Y):
        """The projective map that takes the points X to the points Y."""
        rows = []
        for (x, y), (u, v) in zip(X, Y):
            rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]
        h = np.linalg.svd(np.array(rows))[2][-1].reshape(3, 3)

        def image(Z):
            Z = np.c_[Z, np.ones(len(Z))] @ h.T
            return Z[:, :2] / Z[:, 2:]
        assert np.abs(image(X) - Y).max() < 1e-7
        return image

    A = np.roll(W["153-five"], -3, 0)  # infinity, P, 0, 1, r, r^2, W, r^3, r^4, r^5
    B = W["154"]  # infinity, P, 0, 1, r, ..., r^6
    N = near_regular(np.delete(A, 6, 0))
    A = projective(np.delete(A, 6, 0), N)(A)
    B = projective(B[:9], N)(B)
    fig, ax = plt.subplots(1, 2, figsize=(8.8, 4.6))
    label = [r"$\infty$", "$P$", "$0$", "$1$", r"$\rho$", r"$\rho^2$", r"$\rho^3$", r"$\rho^4$", r"$\rho^5$"]
    for a, X, new, text, t in ((ax[0], A, 6, "$W$", "153"), (ax[1], B, 9, r"$\rho^6$", "154")):
        draw(a, X)
        names = label[:new] + [text] + label[new:]
        for j in range(10):
            if (j - new) % 10 not in (0, 1, 9):
                a.plot(*X[[new, j]].T, color=RED, lw=1, zorder=2)
        a.scatter(*X[new], color=RED, s=45, zorder=5)
        for p, s in zip(X, names):
            a.annotate(s, p + (.15 if s == "$W$" else .11) * (p - N.mean(0)) / np.linalg.norm(p - N.mean(0)), ha="center", va="center",
                       fontsize=11, color=RED if s == text else INK)
        a.set_title(t, fontsize=17, color=INK, y=-.13)
    lim = np.r_[A, B]
    for a in ax:
        a.set_xlim(lim[:, 0].min() - .2, lim[:, 0].max() + .2)
        a.set_ylim(lim[:, 1].min() - .2, lim[:, 1].max() + .2)
    save(fig, "common")


if __name__ == "__main__":
    W = load()
    decagons(W)
    gaps()
    extension(W)
    progression()
    common(W)
