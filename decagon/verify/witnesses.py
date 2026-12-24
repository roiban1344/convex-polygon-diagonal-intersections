"""D1, D2: every value from 153 to 206, 208 and 210 occurs.  Standard library only, exact arithmetic.

153-180 come from the coordinates in data/witnesses.json ("153-five" is the second decagon with 153 points).  From 181 on, a vertex is added to a nonagon with the same
defect (Proposition 2.2); the nonagons are those of the first paper.  207 and 209 have defects 3 and 1, which are not sums of 2, 5 and 9.
"""
import json
import sys
from collections import Counter
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "verify"))
from polygon import NumberField, is_convex, multiple_points, saving  # noqa: E402


def load(entry):
    """Vertices of one entry, counterclockwise."""
    if isinstance(entry, dict):
        K = NumberField(entry["polynomial"], *entry["interval"])
        pts = [tuple(K(c) for c in p) for p in entry["vertices"]]
    else:
        from fractions import Fraction
        pts = [tuple(map(Fraction, p)) for p in entry]
    return pts if is_convex(pts) else pts[::-1]


def main():
    W = json.loads((HERE.parent / "data" / "witnesses.json").read_text())
    values = set()
    for name, entry in W.items():
        P = load(entry)
        assert len(P) == 10 and is_convex(P), name
        found, count = multiple_points(P)
        assert count == int(name.split("-")[0]) == 210 - sum(map(saving, found)), name
        values.add(count)
        if count < 157:
            sizes = Counter(len(p) // 2 for p in found)
            subs = sorted(multiple_points(P[:i] + P[i + 1:])[1] for i in range(10))
            print(f"  {count}: points on 3, 4, 5 diagonals {[sizes[k] for k in (3, 4, 5)]}, nonagons {subs}")
    assert values == set(range(153, 181))
    old = json.loads((HERE.parents[1] / "data" / "witnesses.json").read_text())["9"]
    for name, entry in old.items():
        P = load(entry)
        assert is_convex(P) and multiple_points(P)[1] == int(name)
        values.add(comb(10, 4) - comb(9, 4) + int(name))
    assert values == set(range(153, 207)) | {208, 210}
    print(f"  {len(values)} values occur")


if __name__ == "__main__":
    main()
