"""Station, river and low contextual silhouettes. No additional map area."""

from mesh import *
from belfast import belfast


def watercraft():

    belfast()
    for x, y, f in [
        (-512, -116, -0.14),
        (-133, -273, -0.24),
        (92, -327, -0.32),
        (417, -314, -0.43),
        (-665, -167, -0.29),
    ]:
        box(x, y, -6, 24, 5, 1.1, 14, 0, f)
        box(x, y, -4.9, 18, 4.8, 2.1, 35, 0, f)
        box(x, y, -2.8, 18.8, 5.2, 0.24, 13, 0, f)
        box(x, y, -2.56, 8, 3.8, 0.6, 17, 0, f)


def station():

    for j in range(12):
        prev = None
        for x in range(0, 581, 10):
            X = -86 + 3 * j + x
            Y = -521 - j * 11.55 - 0.285 * x - 0.00019 * x * x
            if Y < -855:
                break
            if prev:
                a, b = prev
                u = 0.285 + 0.00038 * x
                if x < 263:

                    def section(t, k):
                        return [
                            (t, k + 5.8 * math.cos(m * pi / 7), 14.5 + 3.5 * math.sin(m * pi / 7))
                            for m in range(8)
                        ]

                    r, s = section(a, b), section(X, Y)
                    for m in range(7):
                        quad(r[m], r[m + 1], s[m + 1], s[m], 13 if m not in (2, 3) else 12, 881)
                        beam(r[m], s[m], 0.11, 18, 7)
                        beam(r[m], r[m + 1], 0.135, 14, 7)
                    beam(r[0], s[0], 0.48, 14, 1)
                else:
                    for sign in (-1, 1):
                        t = sign * 4
                        beam((a, b + t, 13.9), (X, Y + t, 13.9), 1.24, 18, 6)
                    for t in (-1, 1):
                        beam((a, b + t, 14.15), (X, Y + t, 14.15), 0.17, 13, 1)
                quad((a, b + 5.9, 13.85), (a, b - 5.9, 13.85), (X, Y - 5.9, 13.85), (X, Y + 5.9, 13.85), 14, 8)
                if x == 10 or x % 50 == 0:
                    box(a, b, 0, 0.61, 0.6, 14, 13, 1)
            prev = (X, Y)
