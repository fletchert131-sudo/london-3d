"""Street elevations which frame the view of the Exchange from the junction."""

from math import atan2, hypot, pi, sin, cos, tau
from shapely.geometry import Polygon
from bank_forms import court, STONE, PALE, SLATE, BRONZE, RECESS, TRIM, PANEL, GOLD, GLASS, BLACK, BRICK
from mesh import prism
from lettering import letters


def elevation(start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    return court.child(*start, atan2(-dx, dy), key=1745), hypot(dx, dy)


def corn_hill():
    # An engaged curved drum follows the short chamfer of the mapped corner.
    cx, cy = -56.226, -25.889
    arc = [(cx + 6.71 * cos(3.24 - i * 0.39), cy + 6.71 * sin(3.24 - i * 0.39)) for i in range(6)]
    outline = arc + [
        (-22.9, -29.4),
        (-27.7, -41.3),
        (-35.7, -38.4),
        (-38.4, -43.2),
        (-30.8, -50.3),
        (-37, -57.5),
        (-63.5, -31.3),
    ]
    body = Polygon([court.p(x, y)[:2] for x, y in outline])
    prism(body, 0, 24.66, STONE, 1745, SLATE)
    prism(body.buffer(-2.7), 24.6, 26.45, BRICK, 1745, SLATE)
    for index, (a, b) in enumerate(zip(outline, outline[1:] + outline[:1])):
        f, length = elevation(a, b)
        curve = index < 5
        n = max(1, round(length / 3.96))
        w = length / n
        for z, d, h in [
            (0.19, 0.434, 0.594),
            (5.875, 0.433, 0.364),
            (6.24, 0.62, 0.314),
            (7.414, 0.427, 0.256),
            (15.16, 0.719, 0.6),
            (15.76, 0.98, 0.29),
            (19.67, 0.39, 0.35),
            (20.41, 0.693, 0.427),
            (23.44, 0.51, 0.386),
            (24.43, 0.481, 0.31),
        ]:
            f.block(-d / 2, length / 2, z, d + 0.021, length + 0.06 + curve * 0.43 * d, h, PALE)
        for j in range(n):
            y = (j + 0.5) * w
            r = min(1.23, w * 0.334)
            door = index == 2
            f.block(-0.079, y, 0.266, 0.19, 2 * r, 3.885, RECESS if door else GLASS)
            f.disk(-0.15, y, 4.146, r, GLASS)
            f.arch(-0.366, y, 4.146, r, 0.209, 0.41, PALE, 11)
            for side in [-1, 1]:
                f.block(-0.18, y + side * (r + 0.109), 0.27, 0.41, 0.186, 3.94, PALE)
                f.block(-0.189, y + side * r * 0.444, 0.38, 0.106, 0.051, 3.86, BRONZE)
            f.block(-0.208, y, 4.08, 0.129, r * 2, 0.102, BRONZE)
            for z, h in [(8.317, 3.74), (13.12, 1.354), (16.649, 2.68), (21.577, 1.53)]:
                f.block(-0.098, y, z, 0.212, r * 1.55, h, GLASS)
                f.block(-0.211, y, z, 0.077, 0.061, h, BLACK)
                f.block(-0.215, y, z + h * 0.66, 0.075, r * 1.55, 0.069, BLACK)
                for s in (-1, 1):
                    f.block(-0.143, y + s * r * 0.849, z, 0.375, 0.136, h, PALE)
                f.block(-0.253, y, z - 0.191, 0.51, r * 2.07, 0.24, PALE)
                if z < 9:
                    f.block(-0.207, y, z + h, 0.433, r * 2.14, 0.221, PALE)
                    if curve or j % 2 == 1:
                        f.gable(-0.352, y, z + h + 0.22, r * 1.12, 0.449, 0.392, PALE)
            for k in range(10):
                f.block(-0.184, y - w / 2, 0.782 + 0.499 * k, 0.433, w - 2 * r - 0.164, 0.474, STONE)
            if curve or index in (5, 11):
                f.lathe(
                    -0.337,
                    y - w / 2,
                    [
                        (7.64, 0.384),
                        (7.92, 0.405),
                        (8.067, 0.318),
                        (14.659, 0.254),
                        (14.824, 0.382),
                        (15.17, 0.423),
                    ],
                    PALE,
                    12,
                )
                f.block(-0.33, y - w / 2, 16.045, 0.691, 0.603, 3.638, STONE)
                f.block(-0.356, y - w / 2, 20.81, 0.721, 0.8, 2.824, STONE)
                f.disk(-0.771, y - w / 2, 18.813, 0.308, GOLD, 16)
                for k in range(4):
                    f.block(-0.49, y - w / 2 + k * w / 4, 15.024, 0.441, 0.217, 0.32, PALE)
        if index == 2:
            letters(f, "1", -0.133, w * 0.5, 6.586, 0.569, 0.601, GOLD, serif=True)
    t = court.child(cx, cy, key=1745)
    t.lathe(0, 0, [(24.5, 6.04), (25.06, 6.21), (25.48, 5.62), (26.81, 5.56), (27.087, 5.896)], PALE, 40)
    profile = [(27.084, 5.723)] + [
        (27.28 + 6.49 * sin(i * pi / 24), 5.611 * cos(i * pi / 24)) for i in range(12)
    ]
    t.lathe(0, 0, profile, SLATE, 48)
    for j in range(16):
        g = t.child(0, 0, tau * j / 16)
        g.block(5.664, 0, 25.446, 0.368, 0.436, 1.31, STONE)
        for (z, r), (h, R) in zip(profile, profile[1:]):
            g.rail((r + 0.024, 0, z), (R + 0.024, 0, h), 0.131, TRIM)
    t.lathe(
        0,
        0,
        [
            (33.55, 0.921),
            (33.92, 1.091),
            (34.113, 0.754),
            (34.989, 0.53),
            (35.41, 0.774),
            (36.147, 0.141),
            (38.163, 0.069),
        ],
        BRONZE,
    )
    t.ball(0, 0, 36.49, 0.287, 0.287, 0.292, GOLD)


def bank_wall():
    # Retain the mapped Bank of England mass. Face only the two walls at the junction.
    for start, end, count, gate in [
        ((-33.66, 23.33), (-73.1, 12.995), 8, 4),
        ((-73.1, 12.995), (-76.52, 13.67), 1, -1),
        ((-76.52, 13.67), (-86.17, 51.739), 8, 2),
        ((16.31, 36.268), (-33.66, 22.166), 10, 0),
    ]:
        f, l = elevation(start, end)
        step = l / count
        f.block(0.327, l / 2, 0.139, 1.13, l, 10.98, STONE)
        for z, d, h, m in [
            (0.185, 0.607, 1.212, PANEL),
            (1.387, 0.63, 0.225, PALE),
            (8.391, 0.49, 0.241, PALE),
            (9.495, 0.48, 0.32, PALE),
            (9.815, 0.857, 0.421, STONE),
            (10.237, 1.02, 0.24, PALE),
            (11.13, 0.5, 0.207, PALE),
        ]:
            f.block(-d * 0.48, l / 2, z, d, l + 0.24, h, m)
        for i in range(count):
            y = (i + 0.5) * step
            if count == 1:
                continue
            f.arch(-0.666, y, 6.587, 1.466, 0.487, 0.511, PALE, 17)
            for s in (-1, 1):
                f.block(-0.42, y + 1.742 * s, 0.239, 0.477, 0.47, 6.378, STONE)
                f.block(-0.461, y + 1.752 * s, 6.309, 0.596, 0.683, 0.271, PALE)
            for j in range(11):
                f.block(-0.362, y - step / 2, 1.622 + 0.432 * j, 0.642, step - 3.88, 0.413, STONE)
            if gate == i or i % 3 == 2:
                z = 0.215 if gate == i else 1.643
                f.block(-0.249, y, z, 0.231, 2.853, 6.586 - z, RECESS if gate == i else GLASS)
                f.disk(-0.341, y, 6.586, 1.466, GLASS)
                f.block(-0.452, y, 6.466, 0.366, 3.04, 0.211, PALE)
                for j in range(11):
                    f.block(-0.381, y + (j - 5) * 0.248, z, 0.071, 0.052, 6.574 - z, BRONZE)
            else:
                f.block(-0.29, y, 2.839, 0.157, 0.926, 3.127, GLASS)
                f.block(-0.388, y, 2.646, 0.39, 1.356, 0.2, PALE)
            for j in range(7):
                f.block(-0.716, y - step / 2 + j * step / 7, 9.372, 0.426, 0.227, 0.48, PALE)
        for j in range(count * 4):
            f.block(-0.622, (j + 0.5) * step / 4, 10.467, 0.481, 0.346, 0.673, STONE)
