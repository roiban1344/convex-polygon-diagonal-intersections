# Reproducing the computations and figures

[日本語](REPRODUCIBILITY.ja.md)

Run commands from the repository root. Proof verification requires Python 3.10 or later and its standard library.

## Verify the theorems

```sh
python3 verify/run_all.py
```

This checks the data hashes, convexity and intersection counts of the witnesses, all 758 certificates, the combinatorial lower bounds, the nonagon search, the exact regular-subset spectra, the modular factorizations, and the nonagon with 96 intersection points inscribed in a circle. The claim IDs correspond to [CLAIMS.md](../CLAIMS.md). Exit status 0 means all checks passed. The `--quick` option skips some searches; use the command above for full verification.

To compute only the regular-subset spectra:

```sh
python3 verify/regular_subsets.py
```

This uses exact arithmetic with cyclotomic polynomials and takes only a few seconds for the ranges in the paper.

## Rebuild the tables, figures, and PDFs

```sh
python3 scripts/paper_data.py
python3 -m pip install numpy scipy matplotlib
python3 scripts/figures.py
scripts/build-papers.sh ja en
```

`paper_data.py` generates the coordinate and rule tables, search node counts, and hashes from the supplied data. Figures require NumPy, SciPy, and Matplotlib (tested with 2.5.4, 1.18.1, and 3.11.2, respectively). Typesetting requires Docker; `build-papers.sh` uses a TeX Live image identified by a digest. The PDFs are written to `paper/ja/main.pdf` and `paper/en/main.pdf`. Different rendering environments may produce different PDF and image bytes.

## Scope of reproducibility

`data/witnesses.json` and `data/rules.jsonl` are the inputs to the proofs. The supplied programs check these inputs and independently repeat the finite computations needed to establish the theorems. Programs for the complete discovery process (numerical searches, linear programming, and computer algebra used to find witnesses and certificates) are outside the scope of this repository. Numerical transformations used for drawing do not enter the exact proofs of intersection counts.
