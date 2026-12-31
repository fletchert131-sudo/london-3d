"""Two residential approaches to Stevenage Road, in the frame of each parking lane."""

from math import atan2, ceil, cos, pi, sin

import numpy as np
from district import data
from fulham import GROUND, Frame
from mesh import cap, tri

PAINT, YELLOW, STONE, IRON, SLOT = 107, 108, 106, 228, 205
HALF = 3.31
CAMERAS = [
    GROUND.view("The Finlay Street junction", (89, -59, 2.1), (50, -69, 6.2), 42),
    GROUND.view("Greswell Street crossing", (81, 26, 3.3), (69, 27, 1.21), 64),
]


def strip(f, path, z, h, material):
    for (a, b), (c, d) in zip(path, path[1:]):
        f.plate((*a, z), (*b, z), (*d, z), (*c, z), material)
        if h:
            f.plate((*a, h), (*a, z), (*c, z), (*c, h), material)


def fan(f, centre, angles, inner, outer, z, m, bottom=None):
    radii = [np.array([cos(t), sin(t)]) for t in angles]
    strip(f, [(centre + inner * r, centre + outer * r) for r in radii], z, bottom, m)


def drain(f, x, s):
    g = f.at(x, s * (HALF - 0.25))
    g.flat(0, 0, 0.165, 0.585, 0.388, IRON)
    for j in range(8):
        for k in [-1, 1]:
            g.flat((j - 3.5) * 0.063, k * 0.076, 0.168, 0.035, 0.113, SLOT)
    for j in [-1, 1]:
        g.flat(0, j * 0.178, 0.167, 0.562, 0.018, 227)


def edge(f, x0, s, length):
    # Stone units ramp down on each side of the dropped crossing.
    for j in range(ceil(length - x0)):
        x = x0 + j
        width = min(0.988, length - x)
        if width < 0.02:
            continue
        height = 0.157 + 0.037 * min(1, max(0, (j - 1) / 2))
        f.b(
            x + width / 2,
            s * (HALF + 0.092),
            0.128,
            width,
            0.177,
            height - 0.128,
            STONE,
        )
        f.flat(x + width / 2, s * (HALF + 0.247), 0.151, width, 0.131, 105)
        # Short flush slab joints at the pavement edge.
        f.flat(x + width / 2, s * (HALF + 0.85), 0.138, width, 1.053, 105)
    for x in np.arange(x0 + 5.8, length - 0.5, 28.8):
        drain(f, x, s)
    for x in np.arange(x0 + 3.5, length - 0.6, 15.1):
        g = f.at(x, s * (HALF + 0.69))
        g.flat(0, 0, 0.141, 0.644, 0.555, 204)
        g.flat(0, 0, 0.143, 0.594, 0.49, 228)
        for j in range(-4, 5):
            g.flat(j * 0.06, 0, 0.145, 0.009, 0.44, 204)
    # Restriction terminates where the parking bay starts.
    first = x0 + 5.5
    for y in (0.164, 0.333):
        f.flat((first + x0) / 2, s * (HALF - y), 0.155, first - x0, 0.088, YELLOW)
    f.flat(first + 0.026, s * (HALF - 0.25), 0.155, 0.052, 0.368, YELLOW)
    start = first + 0.41
    f.flat(start, s * (HALF - 0.954), 0.155, 0.082, 1.794, PAINT)
    for x in np.arange(start + 0.36, length - 0.42, 1.23):
        f.flat(x, s * (HALF - 1.851), 0.155, 0.587, 0.078, PAINT)


def mouth(pts, axis, length, finlay):
    # The straight parts of both street centrelines meet at the local origin.
    start, end = np.asarray(pts[-2:]) if not finlay else np.asarray(pts[:2])
    u = end - start
    u = u / np.linalg.norm(u)
    A, B = np.asarray(axis)
    t = B - A
    t = t / np.linalg.norm(t)
    origin = start + u * np.linalg.solve(np.stack([u, -t], axis=1), A - start)[0]
    angle = atan2(u[1], u[0])
    f = Frame(*origin, angle, 61000 + round(360 * (angle % pi) / pi))
    normal = np.array([t[1], -t[0]])
    n = np.array([np.dot(u, normal), u[0] * normal[1] - u[1] * normal[0]])
    assert 0.91 < n[0] <= 1.0001
    tangent = np.array([-n[1], n[0]])
    cross = atan2(tangent[1], tangent[0])
    # Each kerb return is tangent to both approaches. Keep road paint on
    # the carriageway side of the stone lip, including at the fillets.
    ends = []
    for side in [-1, 1]:
        radius = 1.79 if finlay else 1.44

        def meet(d, side=side):
            return np.array([d * (1 - side * n[1]) / n[0], side * d])

        centre = meet(HALF + radius)
        point = meet(HALF)
        angles = np.linspace(
            -side * pi / 2,
            atan2(-n[1], -n[0]) % (2 * pi) - (2 * pi if side == 1 else 0),
            13,
        )
        points = [point] + [
            centre + radius * np.array([cos(a), sin(a)]) for a in angles
        ]
        cap([[f.p(*v, 0.151) for v in points]], 104, f.k)
        fan(f, centre, angles, radius - 0.185, radius, 0.176, STONE, 0.13)
        along = centre - radius * n
        for offset in (0.164, 0.333):
            fan(
                f,
                centre,
                angles,
                radius + offset - 0.044,
                radius + offset + 0.044,
                0.155,
                YELLOW,
            )
            g = f.at(*(along - n * offset + tangent * side * 2.04), cross)
            g.flat(0, 0, 0.155, 4.08, 0.088, YELLOW)
            ends.append(
                (g.p(side * 2.04, -0.044, 0.155), g.p(side * 2.04, 0.044, 0.155))
            )
        edge(f, centre[0], side, length)
        # Give way on the outbound half only. A lighter broken line spans
        # the receiving half of the junction.
        for j in range(5):
            v = side * (j + 0.5) * HALF / 5
            for inset in (0.176, 0.529) if side < 0 else (0.176,):
                q = np.array([0.0, v])
                q[0] = (inset + HALF - n[1] * v) / n[0]
                g = f.at(*q, cross)
                g.flat(
                    0,
                    0,
                    0.156,
                    0.382 if side < 0 else 0.293,
                    0.172 if side < 0 else 0.096,
                    PAINT,
                )
    for j in range(4 if finlay else 1):
        f.flat((HALF + 0.722) / n[0] + 0.979 + j * 3.36, 0, 0.155, 1.958, 0.101, PAINT)
    return ends


def cottage_gable():
    # White painted lettering on the dark, street-facing end above the turnstiles.
    cottage = GROUND.at(46.67, -70.58, pi + 0.918, 83)
    g = cottage.at(-7.87, 1, -pi / 2)
    # Follow the pitch of the existing roof and keep the three courses
    # of type within its sloping edges.
    tri(
        g.p(-6.79, -0.066, 6.54),
        g.p(6.79, -0.066, 6.54),
        g.p(0, -0.066, 10.47),
        205,
        g.k,
    )
    for side in (-1, 1):
        g.bar((0, -0.088, 10.48), (side * 6.823, -0.088, 6.528), 0.157, 228)
        g.bar((0, -0.135, 10.437), (side * 6.78, -0.135, 6.504), 0.047, 222)
    for word, level, width in (
        ("THE", 9.012, 1.74),
        ("FULHAM", 8.234, 4.84),
        ("FOOTBALL", 7.449, 7.43),
        ("CLUB", 6.724, 4.12),
    ):
        g.sign(word, 0, -0.107, level, width, 0.536, 222, 0.16)
    for x in (-3.6, -1.91, 1.91, 3.6):
        g.b(x, -0.048, 4.371, 1.193, 0.27, 1.648, 182)
        g.wall(x, -0.203, 4.434, 1.03, 1.453, 191)
        for j in (-1, 0, 1):
            g.b(x + j * 0.483, -0.226, 4.43, 0.061, 0.057, 1.483, 222)
        g.b(x, -0.238, 5.321, 1.04, 0.066, 0.055, 222)
        g.b(x, -0.172, 4.327, 1.34, 0.394, 0.108, 182)


def run():
    cottage_gable()
    roads = {
        uid: pts
        for uid, pts, *_ in data()["roads"]
        if uid in (15221138, 3997470, 3997471)
    }
    main = roads[15221138]
    south = mouth(roads[3997470], main[1:3], 131, True)
    north = mouth(roads[3997471], main[3:5], 139, False)
    from matchday import paint

    paint(south + north)
