# How many points can the diagonals of a convex polygon meet in?

[日本語](README.ja.md)

**Papers**

- Polygons with up to nine vertices: [English PDF](paper/en/main.pdf) · [日本語 PDF](paper/ja/main.pdf)
- Decagons: [English PDF](decagon/paper/en/main.pdf) · [日本語 PDF](decagon/paper/ja/main.pdf) · [programs and data](decagon/README.md)

<p align="center">
<img src="figures/gallery.png" width="860" alt="Octagons and a nonagon with 49, 55 and 94 intersections. Cyan circles mark triple points and amber squares mark quadruple points.">
</p>

The same number of vertices, the same number of diagonals. Change the shape and the number of intersections changes. Yet some numbers never appear, however the polygon is drawn.

An octagon has at most $\binom84=70$ intersections. A regular octagon has 49. The value 55 was overlooked for years. The value 51 is impossible. With nine vertices, the ways in which intersections can merge become even more intricate.

In the drawings, a triple point (cyan circle) removes two intersections from the maximum, and a quadruple point (amber square) removes five. What restrictions on the possible numbers emerge from these simple rules?

[Print-quality figure (PDF)](figures/gallery.pdf)

## From triangles to heptagons

<p align="center">
<img src="figures/small.png" width="820" alt="Numbers of intersection points for convex polygons with three to seven vertices">
</p>

Up to pentagons, the number is the same for every convex polygon. Hexagons are the first to split: there are 13 points if the three long diagonals meet in one point and 15 if they do not. There are never 14.

## Results

Let $S(n)$ be the set of all numbers of intersection points of convex $n$-gons.

| $n$ | combinatorial lower bound | values that occur, $S(n)$ | how many |
|---:|---:|---|---:|
| 3, 4, 5 | 0, 1, 5 | 0 / 1 / 5 | 1 |
| 6 | 13 | 13, 15 | 2 |
| 7 | 29 | 29, 31, 33, 35 | 4 |
| **8** | 49 | 49, 52–66, 68, 70 | **18** |
| **9** | 84 | 94, 96–122, 124, 126 | **30** |
| **10** | 126 | 153–206, 208, 210 | **56** |

1. **For every $n$**, one less and three less than the upper bound $\binom n4$ do not occur. If $n\ge9$, these are the only two gaps from $\binom n4$ down to $\binom n4-30$. The value $\binom n4-32$ also occurs.
2. **Octagons** have exactly 18 possible values. The list in [OEIS A230503](https://oeis.org/A230503) lacks 55.
3. **Nonagons** have exactly 30 possible values. The smallest is 94, as suggested in [OEIS A230281](https://oeis.org/A230281).
4. The combinatorial lower bound is attained up to octagons. Nonagons are the first case where it is not.
5. Defects of two convex polygons can be added by combining them. For $r=\lfloor n/9\rfloor\ge1$, all values down to $\binom n4-(32r-2)$ occur except those with defect 1 or 3.

<p align="center">
<img src="figures/octagon.png" width="820" alt="Numbers of intersection points for convex octagons: of the 22 values from 49 to 70, only 50, 51, 67 and 69 do not occur">
</p>

### Why 55 occurs and 51 does not

<p align="center">
<img src="figures/fiftyfive.png" width="760" alt="The octagon with 55 intersections, its quadruple point O and five triple points. The cycle on the right has A0 joining two neighbouring slots, and B3, B4, B6 and B7 occupying one slot each.">
</p>

The five triple points and the centre of this octagon can be represented by the cycle on the right. A point of type $A$ merges two neighbouring positions, while a point of type $B$ occurs when a long diagonal passes through one position.

Here is the surprising property of an octagon: **any five of the eight type-$B$ concurrence conditions force the other three**. With a quadruple point, this rule and the constraints of the cycle exclude exactly seven triple points, so $70-5-2\cdot7=51$ is impossible. The arrangement above realizes $70-5-2\cdot5=55$.

Section 4 of the paper gives a counting proof of the upper bound on triple points, a proof by hand of how five conditions force eight using Pappus, Desargues, and convex order, and the exact rational coordinates and multiple points of the witness for 55. A projective counterexample shows why convexity is essential in the exceptional case.

### Concurrence closure and classical projective geometry

<p align="center">
<img src="figures/closure-geometry.png" width="820" alt="Pappus's and Desargues's theorems applied to an octagon, deriving the exterior points E3 and E2 from known concurrences.">
</p>

Introducing exterior auxiliary points reveals the dependencies among the eight interior concurrences. Pappus and Desargues account for four symmetry classes, while the remaining class uses the vertex order forced by convexity. [Section 4.3 of the paper](paper/en/main.pdf) contains proofs by hand and diagrams for all five classes.

### Nonagons

<p align="center">
<img src="figures/nonagon.png" width="820" alt="Numbers of intersection points for convex nonagons: 30 of the 43 values from 84 to 126 occur">
</p>

<p align="center">
<img src="figures/ninetysix.png" width="760" alt="Two convex nonagons with 96 intersection points. Left: 10 triple and 2 quadruple points. Right: inscribed in a circle, with 15 triple points.">
</p>

Polygons with the same number of intersection points need not have the same kinds of multiple points. Both nonagons above have 96. The coordinates of the left one are written with a root of a quintic equation and cannot be expressed by radicals. The right one is mirror-symmetric and inscribed in a circle, and its coordinates need only rational numbers and $\sqrt5$. Section 6.5 of the paper lists its 15 triple points in a form that can be checked by hand.

### Decagons

<p align="center">
<img src="decagon/figures/decagons.png" width="560" alt="Two convex decagons with 153 intersection points, one with 154 and one with 155. A purple pentagon marks a point on five diagonals.">
</p>

Decagons have exactly 56 possible values, and the smallest is 153. Two different decagons with 153 points are known; in one of them, five diagonals meet at the centre. Some things change at ten vertices. The nonagon with the fewest points is unique, and adding a vertex to it never gives a decagon with the fewest points. There is also no longer a missing value just above the minimum. The [paper on decagons](decagon/paper/en/main.pdf) describes these results and the search that produces its own rules.

## Combining polygons

<p align="center">
<img src="figures/composition.png" width="760" alt="Combining a hexagon and an octagon with defects 2 and 21 gives a convex 14-gon of defect 23 and 978 intersections.">
</p>

Projective transformations allow two polygons to be placed along a single convex chain while preserving their multiple points and avoiding new ones. Their defects add. The construction in Section 2 therefore extends the interval of guaranteed intersection counts linearly with the number of vertices. The 14-gon in the figure is also checked by exact rational arithmetic.

## How to prove that a number does not occur

To show that a number occurs, it is enough to give coordinates. The paper lists coordinates for every value. For example, the twelve lattice points on the circle $x^2+y^2=25$ already give all values for hexagons and heptagons, 11 values for octagons and 16 for nonagons.

To show that a number does not occur, there are two steps.

1. Build a **table of rules** of the form "these multiple points cannot all occur". Each row has a **certificate**, a short calculation that proves this row.
2. **Search** exhaustively for a set of multiple points that violates no row. If no such set gives the number in question, the number does not occur.

The octagon bound and the impossibility of 50 and 51 have proofs by hand. For nonagons the table has 758 rows. Section 5 of the paper works through a candidate for 95 which passes the pairwise compatibility test but fails a geometric order condition.

## Reproducing the computations and figures

The checker needs only Python 3.10 or later and its standard library. It takes a few minutes.

```sh
python3 verify/run_all.py
```

It checks all coordinates, the 758 certificates, the search for nonagons, the exact regular-subset spectra, and the modular factorizations. It also checks the rules against known realizations and rejects deliberately damaged certificates. The included coordinates and certificates are the inputs; the numerical searches and linear programming used to discover them do not need to be rerun. The complete discovery pipeline is not included.

For regenerating the appendix tables, figures, and papers, see [reproduction instructions](docs/REPRODUCIBILITY.md).

[CLAIMS.md](CLAIMS.md) lists every claim with its evidence.

| Path | Content |
|---|---|
| `paper/` | the paper |
| `verify/` | the checker |
| `data/witnesses.json` | coordinates of a polygon for each value |
| `data/rules.jsonl` | the table of rules with certificates |
| `figures/` | figures (PNG and PDF) |
| `scripts/` | figures and typesetting |
| `decagon/` | paper, programs and data for decagons ([README](decagon/README.md)) |
| `tools/public_lint.py` | checks of the repository itself |
| `docs/HISTORY.ja.md` | how the work developed (Japanese) |

## Credits and license

The work was directed by roiban1344. Computations, proofs and drafts were developed with Claude (Anthropic) and Codex (OpenAI).

Code: [MIT License](LICENSE). Text, figures and data: [CC BY 4.0](LICENSE-CC-BY-4.0).
