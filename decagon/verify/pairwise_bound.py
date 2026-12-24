"""D3: the bound from "two multiple points share at most one diagonal" is exactly 126 for decagons.

Upper bound for the defect: weights on the 4-subsets of the vertices such that the 4-subsets of every possible multiple
point (the pairs of its diagonals) have total weight at least its defect.  Lower bound: an explicit compatible family."""
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "verify"))
from polygon import compatible, diagonals, poles, saving  # noqa: E402

# the weight depends only on the cyclic sequence of the four gaps, up to rotation and reflection
WEIGHT = {(1, 2, 1, 6): F(3, 2), (1, 2, 2, 5): F(4, 5), (1, 2, 3, 4): F(1, 4), (1, 3, 1, 5): F(3, 2),
          (1, 3, 2, 4): F(19, 20), (1, 3, 3, 3): F(2, 5), (1, 4, 1, 4): F(8, 5), (2, 2, 2, 4): F(1, 10),
          (2, 3, 2, 3): F(1, 5)}
FAMILY = """012347 012358 012369 012468 012479 012589 013689 014789 023457 023468 024568 024678 024689 025789 034567
035678 036789 123458 123469 134568 145678 146789 234569 245679 256789 01234579 01235789 01356789 12345679 13456789
0123456789"""


def gaps(s):
    g = [(s[(i + 1) % 4] - s[i]) % 10 for i in range(4)]
    return min(tuple(h[i:] + h[:i]) for h in (g, g[::-1]) for i in range(4))


def main():
    w = {s: WEIGHT.get(gaps(s), F(0)) for s in combinations(range(10), 4)}
    for p in poles(10):
        pairs = [tuple(sorted(d + e)) for d, e in combinations(diagonals(p), 2)]
        assert sum(w[s] for s in pairs) >= saving(p), p
    assert sum(w.values()) == 84
    T = [tuple(map(int, p)) for p in FAMILY.split()]
    assert all(compatible(p, q) for p, q in combinations(T, 2)) and sum(map(saving, T)) == 84
    print("  largest pairwise compatible defect 84, bound 126;", dict(Counter(len(p) // 2 for p in T)))


if __name__ == "__main__":
    main()
