# How many intersection points can the diagonals of a convex decagon have?

[日本語](README.ja.md)

**Paper** · [English PDF](paper/en/main.pdf) · [日本語 PDF](paper/ja/main.pdf)

<p align="center"><img src="figures/decagons.png" width="640" alt="Two convex decagons with 153 intersection points, one with 154 and one with 155"></p>

The numbers of intersection points that occur for the diagonals of a convex decagon are **all integers from 153 to 206, and 208 and 210: 56 values**. This directory contains the paper with the proof, the checking programs and the data. The results for polygons with at most nine vertices are on the [front page of the repository](../README.md).

## Claims

| ID | Claim | Status | Evidence |
|---|---|---|---|
| D1 | 152 or fewer points do not occur. | Theorem (computer-assisted) | paper, §3; `verify/rules.py`, `verify/search.rs` |
| D2 | All of 153–206, 208 and 210 occur. | Theorem (computer-assisted) | paper, §4.1; `verify/witnesses.py` |
| D3 | The lower bound that uses only pairwise compatibility of multiple points is 126. | Theorem (computer-assisted) | paper, §2.3; `verify/pairwise_bound.py` |
| D4 | There is a decagon with 154 points. It comes from a geometric progression with ratio ρ, where ρ³ = ρ + 1. | Theorem (computer-assisted) | paper, §§4.2–4.3; `verify/geometric154.py` |
| D5 | The convex nonagon with 94 points is unique up to projective maps and relabelling. | Theorem (computer-assisted) | paper, §5.1; `verify/nonagon94.py` |
| D6 | A convex decagon that becomes a nonagon with 94 points when a vertex is removed has at least 155 points. | Theorem (computer-assisted) | paper, §5.2; `verify/nonagon94.py` |
| D7 | The convex decagon in which 5 diagonals meet in one point and which has at most 154 points is unique up to projective maps and relabelling. It has 153 points. | Theorem (computer-assisted) | paper, §5.4; `verify/five.py`, `verify/rules.py`, `verify/search.rs` |
| D8 | After a projective map, the decagon with 154 points and the decagon with 153 points of D7 share nine vertices. | Theorem (computer-assisted) | paper, §5.5; `verify/common_nonagon.py` |

## Checks that take a few minutes

They need only Python 3.10 or later and its standard library. Run from the root of the repository:

```sh
python3 decagon/verify/run_all.py
```

This checks D2–D6, D8 and the rules that are proved by polynomial equations. D1 and D7 also need the following two long computations.

## Long computations

1. **Produce and check the certificates of the rules proved by inequalities.** Producing them needs NumPy, SciPy and python-flint. Checking them needs only the standard library. The certificates take about 400 MB and are not kept in the repository.

   ```sh
   python3 decagon/scripts/certify.py certificates.jsonl 4
   python3 decagon/verify/rules.py certificates.jsonl 4
   ```

2. **Exhaustive search.** This needs a Rust compiler. On 4 cores, defect at least 58 (D1) takes about one hour, and defect at least 56 with a point on 5 diagonals (D7) takes a few minutes.

   ```sh
   python3 decagon/scripts/prepare_rules.py rules.txt
   rustc -O -C target-cpu=native -o search decagon/verify/search.rs
   ./search rules.txt 10 58 run log58.txt 4
   WITH=1023 ./search rules.txt 10 56 run log56.txt 4 > five.txt
   ```

   The first search (D1) ends with the line `END found 0`: no candidate satisfies all rules. The second search (D7) prints exactly one candidate and ends with `END found 1`. Then `python3 decagon/verify/five.py five.txt` checks that this candidate is the pattern of the decagon with 153 points.

## Files

| Path | Content |
|---|---|
| `paper/en/`, `paper/ja/` | the paper in English and Japanese |
| `verify/` | the checking programs; `verify/run_all.py` runs those that take a few minutes |
| `data/witnesses.json` | coordinates of convex decagons with 153–180 points |
| `data/rules-lp-first.jsonl.xz`, `data/rules-nonagon.jsonl.xz`, `data/rules-lp-search.jsonl.xz`, `data/rules-equations.jsonl` | rules used in the proof of D1 |
| `data/rules-five.jsonl.xz`, `data/rules-five-equations.jsonl` | rules added in the proof of D7 |
| `data/five-solution.json` | certificate that the last candidate for D7 has only one realization |
| `data/rules-nonagon94.jsonl` | rules and certificates used in the proof of D5 |
| `data/SHA256SUMS` | hashes of the data |
| `figures/` | figures (PDF and PNG) |
| `scripts/` | figures, typesetting, production of the certificates, input of the search |

## Credits and license

The work was directed by roiban1344. Computations, proofs and drafts were developed with Claude (Anthropic). Code: [MIT License](../LICENSE). Text, figures and data: [CC BY 4.0](../LICENSE-CC-BY-4.0).
