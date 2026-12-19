"""A rational example of the addition of defects in the paper.

The input hexagon has defect 2, the input octagon defect 21. A projective
map puts each on a lower convex chain; a shear and translation join the
chains. The combined 14-gon has exactly the inherited multiple points.
"""
from fractions import Fraction


def lower_chain(vertices, epsilon):
    """Use the closing edge as the base and apply the map in the proof."""
    a, b = vertices[0], vertices[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    norm = dx * dx + dy * dy
    chain = []
    for x, y in vertices:
        u = Fraction((x - a[0]) * dx + (y - a[1]) * dy, norm)
        v = Fraction((x - a[0]) * dy - (y - a[1]) * dx, norm)
        chain.append(((u - Fraction(1, 2)) / (v + epsilon), 1 / (v + epsilon)))
    chain.sort()
    lo, hi = chain[0][0], chain[-1][0]
    return [((x - lo) / (hi - lo), (y - chain[0][1]) / (hi - lo)) for x, y in chain]


def composed_example(witnesses):
    p = lower_chain(witnesses['6']['13'], Fraction(1, 7))
    q = lower_chain(witnesses['8']['49'], Fraction(1, 8))
    # The joining segment has slope 47/15, strictly between the final
    # slope 14/5 of p and the first slope of q after the shear 407/65.
    q = [(x + 2, y + Fraction(407, 65) * x + Fraction(47, 15)) for x, y in q]
    # A final affine map makes the combined chain easier to display.
    return [(x, y / 6 - Fraction(1832, 3510) * x) for x, y in p + q]
