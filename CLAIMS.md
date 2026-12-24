# Claims

*Theorem*: a complete proof is in the paper. *Theorem (computer-assisted)*: the proof contains a finite exact computation, repeated by `verify/run_all.py`, which prints the ID. *Numerical*: observed in floating-point computations.

| ID | Claim | Status | Evidence |
|---|---|---|---|
| C1 | For every n, C(n,4) − 1 and C(n,4) − 3 do not occur. For n ≥ 9 every other value from C(n,4) − 30 to C(n,4) occurs, as does C(n,4) − 32. | Theorem; the second part uses C4 | paper, Theorem 1.1 |
| C2 | S(3), …, S(7) are {0}, {1}, {5}, {13, 15}, {29, 31, 33, 35}. | Theorem (known: Letsko and Voronina) | paper, §3; `verify` C2 |
| C3 | S(8) = {49, 52–66, 68, 70}. | Theorem (computer-assisted) | paper, §4 (weighted counting proof of the upper bound, proofs using projective geometry and inverse-radius coordinates, and exact witness for 55); `verify` C3 |
| C4 | S(9) = {94, 96–122, 124, 126}. | Theorem (computer-assisted) | paper, §5; `verify` C4, C6 |
| C5 | The bound that uses only "two lines meet at most once" is 13, 29, 49, 84 for n = 6, 7, 8, 9. It is attained for n ≤ 8 and not for n = 9. | Theorem (computer-assisted) | paper, Theorem 1.4, §§3–5 (hand proof for n ≤ 8); `verify` C5 |
| C6 | All rows of the table of rules hold in every convex octagon or nonagon. | Theorem (computer-assisted) | paper, §§2.6–2.9, Appendix B; `verify` C6 |
| C7 | Of the eight triple points of the regular octagon, any five force the other three in every convex octagon. Near the regular octagon the values 53, 55, 56, 58 do not occur. | Theorem | paper, §§4.2–4.3 (Pappus, Desargues, and convex order); independent verification `verify` C7 |
| C8 | The lattice points of x² + y² = 25 give all values for n = 6, 7, eleven values for n = 8 and sixteen for n = 9. | Theorem (computer-assisted) | paper, §6.1; `verify` C8 |
| C9 | The coordinates of the nonagons given for 96 and 97 cannot be expressed by radicals. | Theorem | paper, §6.4; modular factorizations checked by `verify` C9 |
| C10 | Exact spectra obtained by choosing vertices of regular m-gons: n = 8 up to m = 29; n = 9 up to m = 18 and 25. | Theorem (computer-assisted) | paper, §6.3; `verify` C10 |
| C11 | D(m) + D(n) ⊆ D(m+n). For r = floor(n/9) ≥ 1, the attainable defects contain 0, 2, all integers from 4 to 32r − 2, and 32r. | Theorem; the second part uses C4 | paper, §2.3; the explicit 14-gon example is checked by `verify` C11 |
| C12 | There is a convex nonagon inscribed in a circle, with coordinates in Q(√5), that has 96 intersection points: 15 triple points and no other multiple points. | Theorem (computer-assisted) | paper, §6.5 (the 15 triple points can be checked by hand); `verify` C12 |

## Decagons

| ID | Claim | Status | Evidence |
|---|---|---|---|
| D1–D7 | S(10) = {153–206, 208, 210}, and the further results on decagons and on the nonagon with 94 points. | Theorem (computer-assisted) | listed one by one in [decagon/README.md](decagon/README.md) |
