"""Hackney central library and cinema. The Mare and Paragon legs follow 142371471."""

from math import atan2, cos, pi, sin, tau

from bank_forms import Frame
from lettering import letters
from localities import BRICK, CREAM, IRON, SHADE, SLATE, STONE, sash
from mesh import quad, tri

FRONT = Frame(2036.34, 3885.74, atan2(-5.34, 53.06), key=55705)
WING = Frame(2054.38, 3853.44, pi / 2 + atan2(6.41, 29.05), key=55705)
CAMERAS = [
    ("Hackney Picturehouse", (2018.5, 3859.8, 2.61), (2036.2, 3877.54, 7.02), 59),
    ("Paragon Road", (2032.23, 3836.1, 3.6), (2043.97, 3856.81, 6.88), 61),
]
PATINA = 181


def gut(f, width, height):
    f.block(0.423, 0, 0, 1.12, width, height, STONE)
    for z, d, h in [
        (0.13, 0.187, 0.349),
        (4.233, 0.25, 0.166),
        (4.497, 0.312, 0.159),
        (height - 0.737, 0.243, 0.157),
        (height - 0.312, 0.37, 0.283),
        (height, 0.452, 0.168),
    ]:
        f.block(-0.122 - d * 0.5, 0, z, d, width + 0.34, h, CREAM)
    n = round(width / 0.434)
    for i in range(n):
        f.block(
            -0.369,
            ((i + 0.5) / n - 0.5) * width,
            height - 0.511,
            0.187,
            0.154,
            0.179,
            STONE,
        )


def dome(y):
    f = FRONT.child(2.354, y)
    profile = [(14.761, 2.089), (15.251, 2.146)]
    for i in range(1, 11):
        t = i * pi / 21
        profile.append((15.251 + 2.035 * sin(t), 2.146 * cos(t)))
    f.block(0, 0, 12.61, 4.421, 4.413, 2.229, BRICK)
    f.lathe(0, 0, profile, PATINA, 32)
    for j in range(8):
        a = j * tau / 8

        def xyz(point, a=a):
            h, r = point
            return r * cos(a), r * sin(a), h

        for p, q in zip(profile, profile[1:]):
            f.rail(xyz(p), xyz(q), 0.072, PATINA)
    f.lathe(
        0,
        0,
        [(17.13, 0.28), (17.329, 0.286), (17.478, 0.108), (17.908, 0.044)],
        PATINA,
        14,
    )
    f.ball(0, 0, 17.59, 0.25, 0.25, 0.239, PATINA)


def oculus(g):
    for j in range(32):
        first = j * tau / 32
        last = first + tau / 32

        def at(r, t, g=g):
            return g.p(-0.383, r * cos(t), 8.37 + r * sin(t))

        tri(at(0, first), at(0.697, first), at(0.697, last), 121, g.key)
        quad(
            at(0.697, first),
            at(0.697, last),
            at(0.909, last),
            at(0.909, first),
            CREAM,
            g.key,
        )
    for j in (-0.282, 0, 0.282):
        g.rail((-0.405, j, 7.762), (-0.405, j, 8.98), 0.026, IRON)
        g.rail((-0.406, -0.609, 8.37 + j), (-0.406, 0.609, 8.37 + j), 0.026, IRON)


def cinema():
    f = FRONT
    gut(f, 45.45, 14.68)
    g = f.child(3.6, 0)
    for side in (-1, 1):
        g.face(
            (3.54 * side, -17.89, 14.73),
            (3.54 * side, 17.89, 14.73),
            (0, 17.89, 18.935),
            (0, -17.89, 18.935),
            SLATE,
        )
        for i in range(19):
            g.rail(
                (3.54 * side, -17.88 + 1.986 * i, 14.73),
                (0, -17.88 + 1.986 * i, 18.935),
                0.054,
                SLATE,
            )
        tri(
            g.p(-3.54, 17.89 * side, 14.73),
            g.p(3.54, 17.89 * side, 14.73),
            g.p(0, 17.89 * side, 18.935),
            SLATE,
            g.key,
        )
        dome(20.381 * side)
    step = 6.48
    for i in range(-3, 4):
        g = f.child(0, i * step)
        sash(g, 0, 5.37, 2.313, 3.337, -0.145, light=True)
        sash(g, 0, 10.004, 2.311, 2.645, -0.145, rounded=True)
        for side in (-1, 1):
            x = side * 1.248
            g.block(-0.287, x, 5.035, 0.336, 0.226, 8.002, CREAM)
            g.block(-0.26, 2.643 * side, 0.133, 0.322, 0.571, 4.168, STONE)
            for z in (
                0.42,
                1.13,
                1.84,
                2.55,
                3.26,
                3.97,
                6.064,
                7.073,
                8.086,
                9.092,
                10.103,
                11.109,
                12.117,
                13.124,
            ):
                g.block(-0.41, 2.64 * side, z, 0.052, 0.565, 0.036, SHADE)
        g.block(-0.331, 0, 8.746, 0.317, 2.96, 0.171, CREAM)
        g.ball(-0.39, 0, 9.301, 0.106, 0.235, 0.206, IRON)
        for j in range(13):
            g.block(-0.422, 0, 10.137 + j * 0.191, 0.055, 2.171, 0.038, 227)
        g.block(-0.223, 0, 0.149, 0.147, 4.61, 3.996, IRON)
        for j in range(4):
            g.block(
                -0.329,
                (j - 1.5) * 1.122,
                0.229,
                0.065,
                1.054,
                3.663,
                121 if i in (-3, 0, 3) else 120,
            )
        g.block(-0.423, 0, 2.596, 0.101, 4.659, 0.105, IRON)
        if i == -3:
            g.block(-0.39, 0, 2.657, 0.155, 4.625, 1.45, 124)
            letters(g, "CINEMA", -0.521, 0, 2.857, 4.383, 1.052, 247, weight=0.24)
        elif i in (-2, 1):
            letters(
                g,
                "BAR" if i == -2 else "CAFE",
                -0.397,
                0,
                2.949,
                1.39,
                0.426,
                IRON,
                weight=0.2,
            )
        if i in (-3, 0):
            for j in (-1, 1):
                g.block(-0.43, j * 0.13, 1.115, 0.079, 0.077, 0.685, 119)
        for j in (-1, 1):
            if i not in (-3, -1) and j == 1:
                g.block(-0.389, 2.691, 0.52, 0.162, 0.884, 1.284, 124)
                g.block(
                    -0.49, 2.691, 0.59, 0.039, 0.729, 1.127, [185, 184, 119, 183][i % 4]
                )
        if i in (1, 2, -3):
            for k in range(4):
                r = g.child(-2.292, 1.385 * k - 2)
                for side in (-1, 1):
                    r.rail(
                        (0, 0.421 * side, 0.152), (0, 0.421 * side, 0.822), 0.046, IRON
                    )
                for j in range(12):
                    a, b = j * pi / 12, (j + 1) * pi / 12
                    r.rail(
                        (0, 0.421 * cos(a), 0.822 + 0.251 * sin(a)),
                        (0, 0.421 * cos(b), 0.822 + 0.251 * sin(b)),
                        0.046,
                        IRON,
                    )


def library():
    f = WING
    for face, w in [(f, 29.65), (FRONT.child(0, -26.236), 6.964)]:
        gut(face, w, 12.909)
        face.block(-0.174, 0, 7.251, 0.239, w - 0.418, 4.458, BRICK)
        for j in range(round(w / 2.4)):
            sash(
                face,
                2.412 * (j - (round(w / 2.4) - 1) / 2),
                2.407,
                1.274,
                4.203,
                -0.184,
            )
        face.block(-0.297, 0, 6.842, 0.231, w, 0.417, CREAM)
        for y in (0,) if w < 8 else (-12.405, 12.405):
            g = face.child(0, y)
            g.block(-0.231, 0, 0.117, 0.246, 3.621, 12.418, STONE)
            sash(g, 0, 2.338, 1.455, 4.538, -0.373)
            oculus(g)
            g.block(-0.442, 0, 12, 0.21, 3.713, 0.439, CREAM)
    for title, z in [("HACKNEY", 9.49), ("PICTUREHOUSE", 7.647)]:
        letters(f, title, -0.398, 0, z, 1.17 * len(title), 1.477, 247, weight=0.208)
    # Rusticated returns where the curved older library meets the two wings.
    for x, y, a in [(2033.45, 3853.41, 0.34), (2037.52, 3849.41, 1.567)]:
        jamb = Frame(x, y, a, key=55705)
        jamb.block(0.453, 0, 0, 1.741, 3.041, 12.92, STONE)
        for j in range(25):
            jamb.block(-0.407, 0, 0.23 + j * 0.492, 0.061, 3.022, 0.038, 117)
        jamb.block(-0.489, 0, 12.574, 0.404, 3.082, 0.336, CREAM)
    portico = Frame(2034.42, 3849.8, 0.807, key=55705)
    gut(portico, 6.1, 13.055)
    g = portico
    for i in range(6):
        g.block(
            -2.07 + 0.203 * i, 0, 0.122 + 0.157 * i, 3.71 - 0.402 * i, 6.322, 0.164, 114
        )
    sash(g, 0, 1.121, 3.804, 6.973, -0.165, rounded=True)
    for y in (-1.835, 1.835):
        g.lathe(
            -2.109,
            y,
            [
                (0.824, 0.314),
                (1.23, 0.341),
                (1.32, 0.242),
                (6.145, 0.206),
                (6.274, 0.336),
                (6.614, 0.36),
            ],
            CREAM,
            20,
        )
    for z, w, h in [
        (6.47, 6.198, 0.49),
        (6.968, 6.426, 0.152),
        (7.136, 6.126, 0.608),
        (7.768, 6.238, 0.152),
    ]:
        g.block(-1.107, 0, z, 3.323, w, h, STONE)
    g.block(-0.263, 0, 12.531, 0.583, 4.523, 1.452, STONE)
    g.block(-0.284, 0, 13.932, 0.746, 4.856, 0.198, CREAM)


def run():
    cinema()
    library()
