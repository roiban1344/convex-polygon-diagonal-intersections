"""A mirror-symmetric nonagon with 96 intersection points and coordinates in Q(sqrt 5) (standard library only).

Its vertices are the points (x, x^2) with x = a + b sqrt 5 for the nine pairs (a, b) below.  A projective map sends the
parabola to a circle, so the nonagon can also be inscribed in a circle.
"""
from polygon import NumberField, is_convex, multiple_points

PARAMETERS = [(-5, -3), (-5, 1), (1, -1), (15, -7), (0, 0), (-15, 7), (-1, 1), (5, -1), (5, 3)]
OMITTED = "568 023 356 235 257 136 248 046 246 158 037 138 057 068 028".split()  # the table in the paper


def parameters():
    F = NumberField(["-5", "0", "1"], "2", "3")
    return [F(p) for p in PARAMETERS]


def concurrent(x):
    """The criterion of the paper for six points of the parabola, x increasing."""
    return ((x[1] - x[0]) * (x[3] - x[2]) * (x[5] - x[4])) == ((x[2] - x[1]) * (x[4] - x[3]) * (x[5] - x[0]))


def check_parabola():
    x = parameters()
    pts = [(a, a * a) for a in x]
    found, count = multiple_points(pts)
    expected = sorted(tuple(v for v in range(9) if str(v) not in s) for s in OMITTED)
    return (is_convex(pts) and count == 96 and found == expected
            and all(concurrent([x[i] for i in p]) for p in expected))
