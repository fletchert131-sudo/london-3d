"""Fine leader, bough and leaf-spray geometry for public gardens and terraces."""

from math import cos, hypot, pi, sin, tau
from random import Random

import mesh


def branch(a, b, r, top, seed, n=5):
    # Section perpendicular to the leader. This matters on the low, spreading limbs.
    x, y, z = (b[i] - a[i] for i in range(3))
    length = hypot(x, y, z)
    d = hypot(x, y)
    sx, sy = (-y / d, x / d) if d > 0.0001 else (1.0, 0.0)
    tx, ty, tz = -sy * z / length, sx * z / length, d / length

    def section(o, q):
        return [
            (
                o[0] + q * (sx * cos(k * tau / n) + tx * sin(k * tau / n)),
                o[1] + q * (sy * cos(k * tau / n) + ty * sin(k * tau / n)),
                o[2] + q * tz * sin(k * tau / n),
            )
            for k in range(n)
        ]

    mesh.shell(section(a, r), section(b, top), 69, seed)


def spray(p, direction, length, angle, roll, mat):
    # Fan the existing leaf atlas around each terminal twig. Rotating each
    # triangular support plane gives visible leaves edge-on and from overhead.
    c, s = cos(direction), sin(direction)
    h, v = cos(angle), sin(angle)
    a, b = cos(roll), sin(roll)
    mid = (p[0] + length * c * h, p[1] + length * s * h, p[2] + length * v)
    side = (c * v * b - s * a, s * v * b + c * a, -h * b)

    def edge(k):
        return tuple(mid[j] + k * length * 0.644 * side[j] for j in range(3))

    mesh.tri(p, edge(-1), edge(1), 41, mat)


def crown(x, y, z, height, radius, seed, small=False, stem_limit=None):
    rng = Random(round((x + 0.19 * y) * 533) + seed)
    h = height
    # Different habits share the same opening for pedestrian circulation.
    lean = rng.uniform(0, tau)
    lift = rng.uniform(0.313, 0.392) if small else rng.uniform(0.262, 0.346)
    broad = rng.random() < 0.37
    end = 0.845 if broad else 0.934
    scale = (0.017 if small else 0.0146) * h
    if stem_limit is not None:
        # Keep the flared foot of a tall specimen inside the verge.
        scale = min(scale, stem_limit)
    r = radius * (1.08 if broad else 0.94)
    first = (x, y, z)

    def bud(p, heading, reach, up):
        return (p[0] + cos(heading) * reach, p[1] + sin(heading) * reach, p[2] + up)

    flare = bud(first, lean, 0.005 * h, 0.051 * h)
    start = bud(flare, lean, 0.022 * h, lift * h - 0.051 * h)
    branch(first, flare, 1.59 * scale, 1.034 * scale, seed, 8)
    branch(flare, start, 1.04 * scale, 0.811 * scale, seed, 8)
    N = 7 if small else 11
    last = start
    offset = rng.uniform(-pi, pi)
    paint = (seed * 48) % 65472
    if paint == 65424:  # Keep the Kilburn shop keys out of the leaf palette.
        paint = 1344
    for k in range(N):
        theta = offset + k * 2.39996 + rng.uniform(-0.23, 0.23)
        t = (k + 0.42) / N
        root = bud(start, lean + t * 1.93, 0.057 * r * t, h * (end - lift - 0.061) * t)
        branch(
            last,
            root,
            scale * (0.84 - 0.65 * k / N),
            scale * (0.84 - 0.65 * (k + 1) / N),
            seed,
            4,
        )
        last = root
        reach = (
            r * rng.uniform(0.65, 0.91) * (1 - t ** (2.7 if broad else 1.56)) ** 0.62
        )
        crook = bud(root, theta + 0.29, reach * 0.455, h * (0.043 + 0.029 * sin(k)))
        tip = bud(
            crook, theta - 0.13, reach * 0.477, h * (0.063 + 0.053 * cos(k * 2.9))
        )
        width = scale * (0.438 - 0.197 * t)
        branch(root, crook, width, width * 0.75, seed, 4)
        branch(crook, tip, width * 0.75, width * 0.38, seed, 3)
        for n in range(3 if small else 5):
            a = theta + 2.42 * n
            base = crook if n in (1, 2) else tip
            outer = bud(
                base, a, r * rng.uniform(0.077, 0.225), h * rng.uniform(-0.058, 0.096)
            )
            branch(base, outer, width * 0.41, width * 0.103, seed, 3)
            for j in range(6 if small else 8):
                u = a + 2.4 * j + rng.uniform(-0.21, 0.211)
                angle = rng.uniform(-0.82, 1.24)
                if k == 0:
                    angle = max(angle, -0.37)
                if t > 0.7:
                    angle += 0.278
                length = r * rng.uniform(0.232, 0.486) * (1.075 - 0.241 * t)
                spray(
                    outer if j else base,
                    u,
                    length,
                    angle,
                    rng.random() * pi,
                    paint + rng.randrange(48),
                )


def understorey(x, y, z, k):
    rng = Random(k * 377 + round(x * 184 + y * 129))
    for i in range(25):
        a = i * 2.39996
        r = 0.681 * (i / 25) ** 0.5
        stem = (x + cos(a) * r, y + sin(a) * r, z)
        h = rng.uniform(0.41, 0.674)
        for j in range(5):
            spray(
                stem,
                a + j * 2.401,
                h * rng.uniform(0.61, 1.23),
                rng.uniform(0.71, 1.51),
                rng.uniform(0, pi),
                k + j + 8 * i,
            )
