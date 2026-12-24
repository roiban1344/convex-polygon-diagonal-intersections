"""D8: the decagon with 154 points and the decagon with 153 points and a point on 5 diagonals share a nonagon.
Standard library only, exact arithmetic in Q(r), r^3 = r + 1.

N consists of the points (0), (1), (r), ..., (r^5) of the parabola y = x^2, its point at infinity, and the point P where the
tangents at (0) and at infinity meet.  Adding (r^6) gives the first decagon; adding W, where the tangents at (r^2) and
(r^3) meet, gives the second one.
"""
from five import model
from geometric154 import frame_coordinates
from polygon import NumberField, multiple_points


def main():
    K = NumberField([-1, -1, 0, 1], 1, 2)
    zero, one = K([0]), K([1])
    r = [one]
    for _ in range(12):
        r.append(r[-1] * K([0, 1]))
    infinity, P = (zero, one, zero), (one, zero, zero)
    on = lambda k: (r[k], r[2 * k], one)  # noqa: E731
    W = ((r[2] + r[3]) / K([2]), r[5], one)
    # W lies on the tangents y = 2ax - a^2 at a = r^2 and a = r^3
    assert all(W[1] == K([2]) * r[k] * W[0] - r[2 * k] for k in (2, 3))
    N = [infinity, P, (zero, zero, one), *map(on, range(6))]
    five = [(*p, one) for p in model()]
    # the vertices infinity, P, 0, 1, r, r^2, W, r^3, r^4, r^5 correspond to 3, 4, 5, 6, 7, 8, 9, 0, 1, 2
    assert frame_coordinates(N[:6] + [W] + N[6:]) == frame_coordinates(five[3:] + five[:3])
    assert multiple_points([p[:2] for i, p in enumerate(five) if i != 9])[1] == 97
    # the involution x -> r^2 (x - r^3) / (x - r^2) of the parabola, written for homogeneous parameters
    f = lambda x, z: (r[2] * (x - r[3] * z), x - r[2] * z)  # noqa: E731
    pairs = [((one, zero), (r[2], one)), ((zero, one), (r[3], one)), ((one, one), (r[4], one)), ((r[1], one), (r[5], one))]
    for a, b in pairs:
        for u, v in ((a, b), (b, a)):
            x = f(*u)
            assert x[0] * v[1] == x[1] * v[0]
    print("  adding W to the common nonagon (97 points) gives the decagon with a point on 5 diagonals")
    print("  the involution exchanges the end points of 4 diagonals of the nonagon")


if __name__ == "__main__":
    main()
