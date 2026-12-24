"""Runs the checks of the paper on decagons that take a few minutes.  Standard library only.

    python3 decagon/verify/run_all.py

The two long computations (certificates of the rules proved by inequalities, exhaustive search) are described in README.md.
"""
import hashlib
import time
from pathlib import Path

import common_nonagon
import five
import geometric154
import nonagon94
import pairwise_bound
import rules
import witnesses

DATA = Path(__file__).resolve().parent.parent / "data"


def hashes():
    for line in (DATA / "SHA256SUMS").read_text().splitlines():
        value, name = line.split()
        assert hashlib.sha256((DATA / name).read_bytes()).hexdigest() == value, name
    print("  data files unchanged")


if __name__ == "__main__":
    for title, f in (("Data", hashes), ("Values that occur", witnesses.main), ("Pairwise compatibility", pairwise_bound.main),
                     ("The decagon with 154 points", geometric154.main), ("Nonagons with 94 points", nonagon94.main),
                     ("A point on 5 diagonals", five.main), ("The common nonagon", common_nonagon.main),
                     ("Rules proved by equations", rules.main)):
        t = time.time()
        print(title, flush=True)
        f()
        print(f"  ok, {time.time() - t:.0f} s", flush=True)
