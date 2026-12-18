# How many points can the diagonals of a convex polygon meet in?

[日本語](README.ja.md)

**Paper** · [English PDF](paper/en/main.pdf) · [日本語 PDF](paper/ja/main.pdf)

<p align="center">
<img src="figures/octagon.png" width="820" alt="Numbers of intersection points for convex octagons: of the 22 values from 49 to 70, only 50, 51, 67 and 69 do not occur">
</p>

Draw all diagonals of a convex polygon. How many intersection points are there inside?

For an octagon there are at most $\binom84=70$. The number drops when three or more diagonals pass through one point. The figure shows every number that occurs for octagons. The first one, 49, is a lower bound that follows from a single fact: two lines meet at most once. Of the 22 values from 49 up to the upper bound 70, **only 50, 51, 67 and 69 do not occur**.

## From triangles to heptagons

<p align="center">
<img src="figures/small.png" width="820" alt="Numbers of intersection points for convex polygons with three to seven vertices">
</p>

Up to pentagons, the number is the same for every convex polygon. Hexagons are the first to split: there are 13 points if the three long diagonals meet in one point and 15 if they do not. There are never 14.

## Results

Let $S(n)$ be the set of all numbers of intersection points of convex $n$-gons.

| $n$ | cheap lower bound | values that occur, $S(n)$ | how many |
|---:|---:|---|---:|
| 3, 4, 5 | 0, 1, 5 | 0 / 1 / 5 | 1 |
| 6 | 13 | 13, 15 | 2 |
| 7 | 29 | 29, 31, 33, 35 | 4 |
| **8** | 49 | 49, 52–66, 68, 70 | **18** |
| **9** | 84 | 94, 96–122, 124, 126 | **30** |

1. **For every $n$**, one less and three less than the upper bound $\binom n4$ do not occur. If $n\ge9$, these are the only two gaps from $\binom n4$ down to $\binom n4-30$.
2. **Octagons** have exactly 18 possible values. The list in [OEIS A230503](https://oeis.org/A230503) lacks 55.
3. **Nonagons** have exactly 30 possible values. The smallest is 94, as suggested in [OEIS A230281](https://oeis.org/A230281).
4. The cheap lower bound is attained up to octagons. Nonagons are the first case where it is not.

<p align="center">
<img src="figures/nonagon.png" width="820" alt="Numbers of intersection points for convex nonagons: 30 of the 43 values from 84 to 126 occur">
</p>

## How to prove that a number does not occur

To show that a number occurs, it is enough to give coordinates. The paper lists coordinates for every value. For example, the twelve lattice points on the circle $x^2+y^2=25$ already give all values for hexagons and heptagons, 11 values for octagons and 16 for nonagons.

To show that a number does not occur, there are two steps.

1. Build a **table of rules** of the form "these multiple points cannot all occur". Each row has a **certificate**, a short calculation that proves this row.
2. **Search** exhaustively for a set of multiple points that violates no row. If no such set gives the number in question, the number does not occur.

For octagons the paper also has a proof that uses almost no computation. For nonagons the table has 758 rows.

## Checking the results

The checker needs only Python 3.10 or later and its standard library. It takes a few minutes.

```sh
python3 verify/run_all.py
```

It checks all coordinates, the 758 certificates and the search for nonagons. It also checks that the table does not exclude any polygon that exists, and that damaged certificates are rejected.

[CLAIMS.md](CLAIMS.md) lists every claim with its evidence.

| Path | Content |
|---|---|
| `paper/` | the paper |
| `verify/` | the checker |
| `data/witnesses.json` | coordinates of a polygon for each value |
| `data/rules.jsonl` | the table of rules with certificates |
| `scripts/` | figures and typesetting |
| `tools/public_lint.py` | checks of the repository itself |
| `docs/HISTORY.ja.md` | how the work developed (Japanese) |

## Credits and license

The work was directed by roiban1344. Computations, proofs and drafts were developed with Claude (Anthropic).

Code: [MIT License](LICENSE). Text, figures and data: [CC BY 4.0](LICENSE-CC-BY-4.0).
