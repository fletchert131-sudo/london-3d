"""Local frames for the stonework, castings and vehicles at Bank. Units are metres."""

from math import atan2, cos, sin, pi, hypot, tau
from mesh import box, beam, quad, tri, loft, shell

# Original materials 0–103 are unchanged. The flat ground treatments are non-solid.
ROAD, PAVING, GRANITE, WHITE, YELLOW, TACTILE, IRONWORK, SETTS, CYCLE, GUTTER = range(104, 114)
STONE, PALE, FLUTE, RECESS, BRONZE, GOLD, GLASS, ROOF, SLATE, LANTERN, BLACK, RUBY, GREEN, AMBER, IVORY = (
    range(114, 129)
)
RED, RUBBER, BUS_GLASS, ENAMEL, SEAT, HUB, TRIM, DISPLAY, LETTER, PANEL, BRICK = range(129, 140)


class Frame:
    def __init__(self, x, y, a, z=0, key=1610):
        self.x, self.y, self.z, self.a, self.key = x, y, z, a, key
        self.c, self.s = cos(a), sin(a)

    def p(self, x, y, z=0):
        return self.x + x * self.c - y * self.s, self.y + x * self.s + y * self.c, z + self.z

    def child(self, x, y, a=0, z=0, key=None):
        u, v, w = self.p(x, y, z)
        return Frame(u, v, self.a + a, w, self.key if key is None else key)

    def block(self, x, y, z, l, w, h, m=STONE, a=0):
        box(*self.p(x, y, z), l, w, h, m, self.key, self.a + a)

    def rail(self, start, end, width, m=STONE):
        beam(self.p(*start), self.p(*end), width, m, self.key)

    def face(self, a, b, c, d, m):
        quad(self.p(*a), self.p(*b), self.p(*c), self.p(*d), m, self.key)

    def lathe(self, x, y, profile, m=STONE, n=16, phase=0):
        rows = [
            [self.p(x + r * cos(phase + tau * i / n), y + r * sin(phase + tau * i / n), z) for i in range(n)]
            for z, r in profile
        ]
        loft(rows, m, self.key)

    def ball(self, x, y, z, w, d, h, m, n=10, rings=6):
        rows = []
        for i in range(rings + 1):
            a = pi * (i / rings - 0.5)
            rows.append(
                [
                    self.p(
                        x + w * cos(a) * cos(j * tau / n), y + d * cos(a) * sin(j * tau / n), z + h * sin(a)
                    )
                    for j in range(n)
                ]
            )
        for a, b in zip(rows, rows[1:]):
            shell(a, b, m, self.key)

    def limb(self, start, end, r, s, m, n=7):
        """A tapered casting between two joints, with an orthogonal circular section."""
        a, b = [self.p(*p) for p in (start, end)]
        x, y, z = [v - u for u, v in zip(a, b)]
        l = hypot(x, y, z)
        if l < 0.0001:
            return
        t = atan2(y, x)
        u = (-sin(t), cos(t), 0)
        v = (-cos(t) * z / l, -sin(t) * z / l, hypot(x, y) / l)

        def loop(p, width):
            return [
                tuple(p[j] + width * (u[j] * cos(i * tau / n) + v[j] * sin(i * tau / n)) for j in range(3))
                for i in range(n)
            ]

        loft([loop(a, r), loop(b, s)], m, self.key)

    def gable(self, x, y, z, half, rise, depth, m):
        sides = []
        for a in [x, x + depth]:
            row = [self.p(a, y - half, z), self.p(a, y + half, z), self.p(a, y, z + rise)]
            tri(*row, m, self.key)
            sides.append(row)
        shell(*sides, m, self.key)

    def arch(self, x, y, z, r, w, depth, m=STONE, n=19):
        def pt(a, s, u):
            return self.p(x + u, y + s * cos(a), z + s * sin(a))

        for i in range(n):
            a, b = pi * (i + 0.01) / n, pi * (i + 0.99) / n
            R = r + w * (1.44 if i == n // 2 else 1)
            offset = -0.09 if i == n // 2 else 0
            rows = [[pt(a, r, t), pt(b, r, t), pt(b, R, t), pt(a, R, t)] for t in (offset, depth)]
            quad(*rows[0], m, self.key)
            shell(*rows, m, self.key)

    def disk(self, x, y, z, r, m, n=24):
        pole = self.p(x, y, z)
        edge = [self.p(x, y + r * cos(tau * i / n), z + r * sin(tau * i / n)) for i in range(n)]
        for i, pt in enumerate(edge):
            tri(pole, pt, edge[i - 1], m, self.key)


court = Frame(-227.81, 401.035, atan2(6.56, 36.03))
