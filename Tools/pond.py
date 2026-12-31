"""Barnes Pond. Local metres from Church Road, positive y towards the village."""

from math import atan2, cos, hypot, sin, tau
from random import Random

from mesh import beam, loft, ring, tri


def willow(f, x, y, h, seed):
    """Long shoots fan out over a fork and trail down from the outer twigs."""
    rng = Random(seed)
    g = f.at(x, y)
    fork = (0.31, -0.14, h * 0.27)
    loft(
        [
            ring(*g.p(0, 0, -0.09), 0.45, 9),
            ring(*g.p(0.1, -0.08, 1.16), 0.31, 9),
            ring(*g.p(*fork), 0.275, 9),
        ],
        69,
        seed,
    )
    for j in range(11):
        a = 2.39996 * j + seed
        r = h * (0.39 - 0.027 * j)
        z = h * (0.58 + 0.036 * j) + rng.uniform(-0.52, 0.42)
        ux, uy = cos(a), sin(a)
        elbow = (r * 0.46 * ux, r * 0.46 * uy, z * 0.84)
        crown = (r * ux, r * uy, z)
        g.bar(fork, elbow, 0.231, 69)
        g.bar(elbow, crown, 0.149, 69)
        for k in range(9):
            s = a + k * 2.4
            rad = rng.uniform(0.64, 1.85)
            px, py = crown[0] + rad * cos(s), crown[1] + rad * sin(s)
            pz = z + rng.uniform(-0.65, 0.93)
            beam(g.p(*crown), g.p(px, py, pz), 0.05, 69, seed)
            # Fill the upper surface, then run several independently curving
            # sprays from each end. Their triangles use the existing leaf atlas.
            for n in range(7):
                t = s + 2.39996 * n
                u, v = cos(t), sin(t)
                w = rng.uniform(0.57, 1.06)
                tx, ty = px + u * w, py + v * w
                tz = pz + rng.uniform(-0.55, 0.73)
                tri(
                    g.p(px, py, pz),
                    g.p(tx - v * 0.68, ty + u * 0.68, tz),
                    g.p(tx + v * 0.68, ty - u * 0.68, tz),
                    41,
                    seed + n + j,
                )
                drop = min(tz - 1.28, rng.uniform(1.6, 5.91) * (1.17 - 0.06 * j))
                # Keep the promenade open below the boughs.
                if y > -29 or x < 0:
                    drop = min(drop, tz - 2.55)
                for m in range(3):
                    q = m / 3
                    dx, dy = tx + u * q * 0.33, ty + v * q * 0.33
                    size = rng.uniform(0.29, 0.47)
                    bottom = tz - (q + 0.46) * drop
                    tri(
                        g.p(dx, dy, tz - drop * q),
                        g.p(dx + 0.13 * u - v * size, dy + 0.13 * v + u * size, bottom),
                        g.p(
                            dx + 0.13 * u + v * size,
                            dy + 0.13 * v - u * size,
                            bottom + 0.12,
                        ),
                        41,
                        seed + n + j + k + m,
                    )


def margin(f, edge):
    rng = Random(25701067)
    for j, ((x, y), (u, v)) in enumerate(zip(edge, edge[1:])):
        d = hypot(u - x, v - y)
        g = f.at(x, y, atan2(v - y, u - x))
        if j in (3, 4, 5, 9, 15, 20):
            continue
        for i in range(int(d * 4.7)):
            a = rng.uniform(0.02, d)
            if j == 2 and a > 8:
                continue
            density = 0.63 + 0.39 * sin(1.34 * a) + 0.22 * cos(j * 2.11 + a * 0.43)
            if density < 0.36:
                continue
            b = rng.uniform(0.82, 1.71)
            h = rng.uniform(0.55, 1.53) * density
            for t in range(6):
                angle = t * 2.4 + a
                tx = a + 0.23 * cos(angle)
                ty = b + 0.18 * sin(angle)
                tri(
                    g.p(tx - 0.028, ty, -0.32),
                    g.p(tx + 0.027, ty + 0.039, -0.32),
                    g.p(
                        tx + 0.25 * cos(angle),
                        ty + 0.23 * sin(angle),
                        h * rng.uniform(0.62, 1.31),
                    ),
                    (48, 49, 48, 186)[(t + i) % 4],
                    g.k,
                )
            if i % 3 == 0:
                # Dark seed heads above the sedge.
                g.bar((a, b, -0.29), (a + 0.08, b, h + 0.31), 0.019, 49)
                g.b(a + 0.08, b, h + 0.18, 0.042, 0.046, 0.18, 47)
    # Woodland edge on the island. Set leaf sprays at irregular heights so
    # the trees reach the water without a circular wall of solid bushes.
    for i in range(170):
        t = i * tau / 170
        x = 35 + 6.7 * cos(t)
        y = -62 + 10.56 * sin(t)
        for j in range(13):
            a = j * 2.4 + i
            u, v = cos(a), sin(a)
            r = rng.uniform(0.61, 1.62)
            h = rng.uniform(0.36, 2.4) + 0.42 * cos(7 * t)
            tri(
                f.p(x, y, -0.19),
                f.p(x + u * r - v * 0.62, y + v * r + u * 0.62, h),
                f.p(x + u * r + v * 0.62, y + v * r - u * 0.62, h + 0.14),
                41,
                55410 + i + j,
            )
    # West side of the footway. A narrow worn shoulder and joints around
    # the seats, following the distance between bends on way 382232589.
    pts = [
        (-13.5, -63.2),
        (-13, -50.4),
        (-10.1, -41.7),
        (-3.4, -31),
        (1.2, -26.5),
        (16.5, -22.9),
        (25.6, -19.8),
        (41.6, -19.3),
        (62.2, -20.8),
    ]
    for (x, y), (u, v) in zip(pts, pts[1:]):
        g = f.at(x, y, atan2(v - y, u - x))
        d = hypot(u - x, v - y)
        for sign in (-1, 1):
            g.flat(d / 2, sign * 1.25, 0.073, d + 0.06, 0.21, 47)
        for i in range(round(d)):
            a = (i + 0.5) * d / round(d)
            g.flat(a, 1.145, 0.112, d / round(d) - 0.014, 0.092, 106)
    for i, (x, y, h) in enumerate(
        [
            (-4.7, -45.8, 11.1),
            (39, -24, 12.6),
            (32, -61, 13.9),
            (64.7, -39.1, 10.4),
            (53.7, -105.3, 12.5),
        ]
    ):
        willow(f, x, y, h, 55410 + 17 * i)


def verge(f):
    rng = Random(382232589)
    # The raised flares should meet the grass at the exposed roots, including
    # on the older plane tree just beside the west bench.
    for x, y, size in [
        (-9, -60, 0.62),
        (-4.7, -45.8, 1.03),
        (39, -24, 1.13),
        (64.7, -39.1, 0.94),
        (53.7, -105.3, 1.06),
    ]:
        g = f.at(x, y)
        for j in range(8):
            a = j * tau / 8 + rng.uniform(-0.3, 0.3)
            u, v = cos(a) * size, sin(a) * size
            w = rng.uniform(0.78, 1.37)
            loft(
                [
                    ring(*g.p(u * w, v * w, -0.03), 0.108 * size, 5),
                    ring(*g.p(u * 0.46, v * 0.46, 0.16), 0.192 * size, 5),
                    ring(*g.p(u * 0.13, v * 0.13, 0.51 * size), 0.153 * size, 5),
                ],
                69,
                g.k,
            )
        for j in range(98):
            t = j * 2.4
            r = rng.uniform(0.42, 1.52) * size
            u, v = cos(t) * r, sin(t) * r
            sedge(g, rng, u, v, 0.051 + 0.06 * cos(4 * t) ** 2)
    # Break up the grass line beside the reeds, always on the landward side
    # and below the bench seats, leaving the paved walk clear.
    for (x, y), (u, v) in [
        ((-2.4, -48.7), (3.4, -88.2)),
        ((0.6, -39.2), (-2.4, -48.7)),
        ((59.8, -32.6), (41.6, -28.8)),
        ((41.6, -28.8), (25.4, -29)),
    ]:
        g = f.at(x, y, atan2(v - y, u - x))
        for j in range(round(hypot(u - x, v - y) * 11)):
            a = j / 11
            falloff = rng.uniform(0.12, 1.32)
            sedge(
                g,
                rng,
                a,
                -falloff,
                (0.26 - falloff * 0.115) * (1 + 0.4 * sin(1.33 * a)),
            )
    # Gradual fall toward the shallows. Stagger the board joints.
    for j in range(4):
        for k in range(4):
            y = -29.67 - j * 0.71 - k * 0.172
            offset = (-1) ** (j + k) * 1.13
            z = 0.257 - j * 0.106
            for a, b in [(-3.751, offset), (offset, 3.751)]:
                g = f.at(12.49 + (a + b) / 2, y)
                g.b(0, 0, -0.34, b - a - 0.009, 0.166, z + 0.34, 47)
                for end in (-1, 1):
                    g.flat(
                        end * ((b - a) * 0.5 - 0.071), 0, z + 0.003, 0.028, 0.028, 113
                    )


def sedge(f, rng, x, y, h):
    for j in range(6):
        t = j * 2.4 + x
        u, v = cos(t), sin(t)
        z = h * rng.uniform(0.57, 1.16)
        tri(
            f.p(x - u * 0.021, y - v * 0.021, 0.033),
            f.p(x + u * 0.027, y + v * 0.027, 0.033),
            f.p(x - v * z * 0.82, y + u * z * 0.82, z + 0.04),
            48 if j % 4 else 49,
            f.k,
        )
