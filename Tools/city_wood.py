"""Tapered London planes, using the actual anchor positions in the City crown pack."""

from math import cos, dist, hypot, sin, tau

import numpy as np
from mesh import data, shell, tri
from trees import plane


class Timber:
    def __init__(self, key):
        self.key = key
        self.number = 0

    def stem(self, x, y, fork, r):
        self.root = x, y, 0.014
        previous = None
        for f, scale, flare in (
            (0, 1.76, 0.26),
            (0.075, 1.39, 0.22),
            (0.24, 1.12, 0.09),
            (0.63, 0.93, 0.053),
            (0.84, 0.94, 0.06),
            (1.0, 1.14, 0.11),
        ):
            ring = []
            for k in range(18):
                a = tau * k / 18 + self.key + 0.163 * f
                radius = (
                    r
                    * scale
                    * (1 + flare * cos(6 * a - f) + 0.068 * sin(3 * a + self.key))
                )
                ring.append(
                    (
                        x + f * (fork[0] - x) + radius * cos(a),
                        y + f * (fork[1] - y) + radius * sin(a),
                        0.014 + f * (fork[2] - 0.014),
                    )
                )
            if previous:
                shell(previous, ring, 69, self.key)
            previous = ring
        self.close(ring, fork)

    def close(self, ring, p):
        for k, v in enumerate(ring):
            tri(ring[k - 1], v, p, 69, self.key)

    def tube(self, a, b, r, s, n):
        u, v, w = ((q - p) / dist(a, b) for p, q in zip(a, b))
        h = hypot(u, v)
        c, d = u / h, v / h
        lo, hi = [], []
        for i in range(n):
            angle = tau * i / n + self.key
            f, g = cos(angle), sin(angle)
            normal = (-d * f - c * w * g, c * f - d * w * g, h * g)
            lo.append(tuple(x + r * z for x, z in zip(a, normal)))
            hi.append(tuple(x + s * z for x, z in zip(b, normal)))
        shell(lo, hi, 69, self.key)
        self.close(hi, b)

    def curve(self, a, m, b, r, s, n, steps):
        # Rings perpendicular to the local tangent share vertices across
        # each bend. The last ring encloses the next fork's centre.
        previous = None
        for i in range(steps + 1):
            f = i / steps
            p = [
                (1 - f) ** 2 * u + 2 * f * (1 - f) * v + f * f * w
                for u, v, w in zip(a, m, b)
            ]
            x, y, z = ((1 - f) * (v - u) + f * (w - v) for u, v, w in zip(a, m, b))
            h = hypot(x, y)
            c, d = x / h, y / h
            width = r * (1 - f) + s * f
            k = width / hypot(h, z)
            ring = []
            for j in range(n):
                angle = tau * j / n + self.key
                u, v = width * cos(angle), k * sin(angle)
                ring.append(
                    (p[0] - d * u - c * z * v, p[1] + c * u - d * z * v, p[2] + h * v)
                )
            if previous:
                shell(previous, ring, 69, self.key)
            previous = ring
        self.close(ring, b)

    def limb(self, fork, base, end, r):
        self.number += 1
        turn = sin(self.number * 4.302 + self.key)
        level = 0.71 + 0.027 * self.number + 0.054 * turn
        start = tuple(u + (v - u) * level for u, v in zip(self.root, fork))
        # Lower limbs reach outward first, the leader grows more vertically.
        mid = (
            base[0] + turn * 0.173,
            base[1] - turn * 0.127,
            base[2] - 0.36 + 0.39 * turn,
        )
        self.curve(start, mid, end, 0.531 * r, 0.142 * r, 7, 5)

    def shoot(self, end, tip, r):
        mid = tuple((u + v) * 0.5 for u, v in zip(end, tip))
        self.curve(end, (mid[0], mid[1], mid[2] - 0.116), tip, 0.13 * r, 0.007, 4, 2)

    def spur(self, tip, start, s):
        # s=6..11 repeat the four directions with a small angular drift.
        # All bases fit within the terminal radius of their respective twig.
        if s < 6:
            self.tube(tip, start, 0.011, 0.005, 4)


def run():
    ids = np.flatnonzero(
        (np.abs(np.asarray(data["trees"]) - [128, 320]) < 310).all(axis=1)
    )
    assert len(ids) == 84
    for j in ids:
        plane(*data["trees"][j], int(j), scaffold=Timber(int(j)))
