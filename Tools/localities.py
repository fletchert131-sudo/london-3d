"""Mare Street's theatre and civic square, plus the market canopy over Electric Avenue."""

from math import cos, pi, sin, tau

import shapely as sh
from bank_forms import Frame
from district import clean, data
from lettering import letters
from mesh import prism, tri

EXCLUDE = {3641032, 45748937}
EMP = Frame(2019, 3957.05, pi - 0.0868, key=54601)
HALL = Frame(1981.344, 3904.46, pi - 0.054, key=54602)
CLEARANCE = sh.box(1958, 3880, 1980, 3928).union(sh.box(1980, 3897, 2022, 3910))
CAMERAS = [
    ("Hackney Empire", (2036.5, 3931, 7.25), (2018.4, 3956, 11.7), 55),
    ("Mare Street", (2033.8, 3956.85, 1.96), (2017.6, 3957.01, 7.7), 68),
    ("Town Hall Square", (2021.24, 3916.5, 22.91), (1979, 3903, 7.2), 48),
    ("Hackney Town Hall", (2008.21, 3899.32, 1.91), (1980, 3903.78, 7.14), 43),
    ("Electric Avenue", (-2125.26, -5305.07, 2.26), (-2094.62, -5311.37, 5.63), 60),
    ("Brixton Market", (-2043.18, -5313.15, 1.86), (-2075, -5313, 2.34), 53),
]
STONE, CREAM, SHADE, BRONZE, GOLD, PANE, SLATE, LAMP, IRON, IVORY, RED, BRICK = (
    114,
    115,
    117,
    118,
    119,
    120,
    122,
    123,
    124,
    128,
    129,
    139,
)


def sash(f, y, z, w, h, depth, rounded=False, light=False):
    f = f.child(depth, y, z=z)
    mat = 121 if light else PANE
    f.block(-0.053, 0, 0, 0.121, w, h, SHADE)
    f.block(-0.133, 0, 0.071, 0.051, w - 0.121, h - 0.142, mat)
    for side in (-1, 1):
        f.block(-0.153, side * (w / 2 + 0.025), -0.025, 0.25, 0.163, h + 0.055, STONE)
    f.block(-0.165, 0, -0.132, 0.369, w + 0.51, 0.208, CREAM)
    for i in (-1, 0, 1):
        f.block(-0.196, i * w / 4, 0.064, 0.054, 0.041, h - 0.126, IRON)
    for i in range(1, 5):
        f.block(-0.198, 0, h * i / 5, 0.052, w - 0.102, 0.046, IRON)
    if rounded:
        r = w * 0.5
        for i in range(22):
            u, v = i * pi / 22, (i + 1) * pi / 22
            tri(
                f.p(-0.14, 0, h - 0.026),
                f.p(-0.14, r * cos(u), h + r * sin(u)),
                f.p(-0.14, r * cos(v), h + r * sin(v)),
                mat,
                f.key,
            )
        for i in range(1, 8):
            f.rail(
                (-0.202, 0, h),
                (-0.202, r * cos(pi * i / 8), h + r * sin(pi * i / 8)),
                0.044,
                IRON,
            )
        f.arch(-0.24, 0, h, r, 0.192, 0.244, CREAM, 17)
    else:
        f.block(-0.136, 0, h + 0.085, 0.302, w + 0.355, 0.213, STONE)


def balusters(f, x, y, z, w):
    for h in (0, 0.85):
        f.block(x, y, z + h, 0.324, w, 0.143, CREAM)
    for j in range(round(w / 0.309)):
        f.lathe(
            x,
            y - w / 2 + 0.155 + j * 0.309,
            [
                (z + 0.143, 0.069),
                (z + 0.24, 0.108),
                (z + 0.392, 0.081),
                (z + 0.67, 0.055),
                (z + 0.85, 0.097),
            ],
            CREAM,
            7,
        )


def hackney():
    f = EMP
    # Relief in three planes, with entrance canopy, end pavilions, broken pediment and roof statuary.
    f.block(0.332, 0, 0.11, 0.971, 29.27, 15.17, BRICK)
    for h, w, m in (
        (0.33, 0.41, BRONZE),
        (4.42, 0.32, CREAM),
        (5.07, 0.49, STONE),
        (9.37, 0.22, CREAM),
        (10.06, 0.28, STONE),
        (14.33, 0.41, CREAM),
        (14.94, 0.51, STONE),
    ):
        f.block(-0.281, 0, h, 0.63, 29.41, w, m)
    for k in range(-3, 4):
        y = k * 3.052
        sash(f, y, 0.322, 2.4, 3.67, -0.301, False, True)
        sash(f, y, 5.67, 2.052, 2.321, -0.271, True)
        sash(f, y, 10.75, 1.876, 2.18, -0.29, True)
        f.block(-0.465, y, 0.29, 0.18, 0.112, 3.882, BRONZE)
        for side in (-1, 1):
            f.block(-0.514, y + side * 0.173, 1.083, 0.116, 0.043, 0.691, GOLD)
        if k % 2 == 0:
            balusters(f, -0.824, y, 5.224, 2.68)
    for y in (-10.66, -7.64, -4.58, -1.523, 1.523, 4.58, 7.64, 10.66):
        f.block(-0.298, y, 0.152, 0.48, 0.45, 14.61, CREAM)
        for h in (4.28, 5.14, 9.4, 9.91, 13.86, 14.47):
            f.block(-0.456, y, h, 0.53, 0.847, 0.26, CREAM)
        f.lathe(
            -0.521,
            y,
            [(5.391, 0.288), (5.91, 0.218), (13.51, 0.171), (13.98, 0.355)],
            STONE,
            12,
        )
    for sign in (-1, 1):
        tower = f.child(-0.52, 12.62 * sign)
        tower.block(0.842, 0, 0.2, 3.687, 3.935, 16.93, BRICK)
        for h in (4.26, 9.67, 14.81, 16.842):
            tower.block(0.842, 0, h, 4.12, 4.17, 0.366, CREAM)
        for h in (0.43, 5.36, 10.46):
            sash(tower, 0, h, 2.1, 2.711, -1.072, True, h < 2)
        for k in (-1, 1):
            tower.block(-1.144, k * 1.697, 0.21, 0.475, 0.429, 16.774, CREAM)
            tower.lathe(
                -1.137,
                k * 1.696,
                [(17.15, 0.173), (17.77, 0.281), (18.14, 0.181), (18.65, 0.05)],
                STONE,
                9,
            )
        tower.lathe(
            0.84,
            0,
            [
                (17.1, 2.19),
                (17.35, 2.178),
                (17.761, 1.775),
                (18.51, 1.541),
                (19.5, 1.204),
                (20.1, 0.8),
                (20.56, 0.45),
                (20.92, 0.382),
            ],
            122,
            16,
        )
        for j in range(16):
            a = j * pi / 8
            for u, v, r, s in (
                (17.37, 18.514, 2.18, 1.544),
                (18.514, 20.551, 1.544, 0.461),
            ):
                tower.rail(
                    (0.84 + r * cos(a), r * sin(a), u),
                    (0.84 + s * cos(a), s * sin(a), v),
                    0.057,
                    118,
                )
        tower.lathe(
            0.84,
            0,
            [(20.8, 0.464), (21.067, 0.27), (21.36, 0.077), (22.047, 0.033)],
            GOLD,
            12,
        )
        tower.ball(0.84, 0, 21.456, 0.162, 0.162, 0.21, GOLD)
        balusters(f, -0.191, sign * 8.75, 15.33, 4.11)
        f.rail(
            (-0.294, sign * 6.69, 15.56), (-0.294, sign * 1.12, 17.361), 0.485, CREAM
        )
        for j in range(19):
            f.block(
                -0.358,
                sign * (6.38 - j * 0.274),
                15.191 + j * 0.09,
                0.501,
                0.15,
                0.18,
                CREAM,
            )
    f.gable(-0.189, 0, 15.32, 6.96, 2.11, 0.87, STONE)
    f.disk(-0.559, 0, 15.81, 0.602, BRONZE)
    for side in (-1, 1):
        for j in range(22):
            u, v = j / 22, (j + 1) / 22

            def pt(t, side=side):
                return (
                    -0.59,
                    side * (0.54 + 3.57 * t),
                    15.94 - 0.581 * sin(t * pi) - 0.37 * t,
                )

            f.rail(pt(u), pt(v), 0.141, CREAM)
    f.lathe(
        0.1,
        0,
        [(17.25, 0.521), (17.66, 0.452), (17.82, 0.238), (19.07, 0.27), (19.54, 0.117)],
        CREAM,
        10,
    )
    f.ball(0.1, 0, 19.645, 0.175, 0.171, 0.214, CREAM)
    for k in (-1, 1):
        f.limb((0.11, 0, 18.984), (0.09, k * 0.901, 19.247), 0.113, 0.062, CREAM, 8)
    f.block(-1.74, 0, 3.95, 3.47, 22.64, 0.264, BRONZE)
    f.block(-3.401, 0, 4.04, 0.217, 22.71, 0.782, 124)
    for z in (4, 4.79):
        f.block(-3.496, 0, z, 0.175, 22.72, 0.057, GOLD)
    letters(
        f,
        "HACKNEY EMPIRE",
        -3.526,
        0,
        4.19,
        11.19,
        0.479,
        123,
        weight=0.127,
        serif=True,
    )
    for j in range(-34, 35):
        f.ball(-3.54, j * 0.32, 4.048, 0.031, 0.035, 0.034, 123, 6, 3)
    for j in range(-4, 5):
        f.block(-1.87, j * 2.362, 3.899, 2.739, 0.084, 0.048, 123)
    # Tim Ronalds' infill to the south has deep red terra cotta lettering.
    side = Frame(2017.723, 3942.424, pi / 2 + 0.0222, key=54604)
    for j, c in enumerate("HACKNEY EMPIRE"[::-1]):
        if c == " ":
            continue
        letters(
            side, c, -0.206, 1.46 + j * 1.814, 6.473, 1.42, 4.406, 115, weight=0.039
        )
    for j in range(13):
        sash(side, j * 1.627 + 1.28, 0.381, 1.224, 3.32, -0.153, False, True)


def hall():
    f = HALL
    for j in range(13):
        y = (j - 6) * 3.857
        central = abs(j - 6) <= 2
        depth = -0.28 if central else -0.02 if j in (3, 9) else 0.59
        f.block(
            depth + 0.511, y, 0.12, 1.364, 3.862, 15.49 if central else 14.42, STONE
        )
        for z in (1.166, 1.83, 2.49, 3.15, 3.81, 4.47, 5.13, 5.75, 10.29, 13.88, 14.44):
            f.block(
                depth - 0.176, y, z, 0.267, 3.86, 0.11 if z < 5.66 else 0.213, CREAM
            )
        if j != 6:
            sash(f, y, 2.14, 2.11, 2.62, depth - 0.23)
        sash(f, y, 6.44, 2.244, 2.793, depth - 0.282, central)
        sash(f, y, 11.48, 2.03, 1.872, depth - 0.25)
    f.block(-0.57, 0, 14.41, 0.79, 18.71, 2.413, CREAM)
    f.gable(-1.08, 0, 16.744, 9.52, 1.132, 1.312, STONE)
    f.block(-0.801, 0, 16.632, 0.835, 19.42, 0.229, CREAM)
    for k in (-1, 1):
        f.rail((-1.18, 0, 17.944), (-1.18, 9.58 * k, 16.827), 0.196, CREAM)
        f.block(-0.659, k * 6.915, 2.24, 1.152, 0.46, 11.546, CREAM)
    f.disk(-1.27, 0, 15.423, 1.238, 118, 48)
    f.disk(-1.29, 0, 15.423, 1.148, 128, 48)
    for j in range(60):
        a = j * tau / 60
        f.rail(
            (-1.31, 0.986 * cos(a), 15.423 + 0.986 * sin(a)),
            (-1.31, 1.105 * cos(a), 15.423 + 1.105 * sin(a)),
            0.06 if j % 5 == 0 else 0.02,
            124,
        )
    f.rail((-1.325, 0, 15.423), (-1.325, 0.748, 15.871), 0.062, 124)
    f.rail((-1.331, 0, 15.423), (-1.331, -0.603, 15.71), 0.087, 124)
    for y in (-5.49, -2.2, 2.2, 5.49):
        f.block(-1.33, y, 4.997, 1.77, 0.603, 0.943, STONE)
        f.rail((-1.851, y, 5.558), (-0.5, y, 4.05), 0.417, CREAM)
    f.block(-1.52, 0, 5.62, 2.56, 12.982, 0.49, CREAM)
    f.block(-2.593, 0, 6.078, 0.362, 12.963, 0.857, STONE)
    f.block(-2.597, 0, 6.93, 0.464, 13.094, 0.173, CREAM)
    letters(f, "HACKNEY TOWN HALL", -2.792, 0, 6.318, 8.13, 0.383, 118, weight=0.115)
    for j in (-1, 0, 1):
        sash(f, j * 1.288, 1.971, 1.086, 3.059, -0.874, False, True)
    for j in range(12):
        x = -7.79 + 0.438 * j + (1.09 if j >= 6 else 0)
        f.block(x, 0, 0.093, 1.59 if j == 5 else 0.498, 16.104, 0.151 * (j + 1), CREAM)
    f.block(-1.185, 0, 0.122, 1.897, 16.29, 1.798, STONE)
    for k in (-1, 1):
        for j in range(4):
            f.block(
                -1.499 - j * 1.85,
                k * 8.46,
                0.103,
                1.901,
                0.523,
                2.329 - j * 0.41,
                STONE,
            )
        f.block(-18.35, k * 15.76, 0.07, 18.42, 12.76, 0.338, 114)
        f.block(-18.35, k * 15.76, 0.387, 17.956, 12.328, 0.131, 2)
        for j in range(4):
            f.block(-10.54 - 4.926 * j, k * 9.946, 0.374, 4.429, 0.724, 0.572, 48)
        for x in (-27.21, -8.821):
            for y in (10.017, 21.516):
                f.block(x, k * y, 0.129, 1.21, 1.192, 1.643, 114)
                f.block(x, k * y, 1.755, 1.318, 1.325, 0.187, 115)
                f.lathe(
                    x,
                    k * y,
                    [
                        (1.944, 0.25),
                        (2.04, 0.31),
                        (2.113, 0.128),
                        (2.762, 0.114),
                        (2.84, 0.255),
                    ],
                    118,
                    10,
                )
                f.ball(x, k * y, 3.215, 0.38, 0.38, 0.42, 123, 10, 6)
    for s in (-1, 1):
        flank = f.child(1.186, s * 26.557, -s * pi * 0.5)
        for i in range(13):
            y = (1.759 + i * 4.101) * s
            for z, h in ((1.954, 2.911), (6.561, 2.735), (11.28, 1.934)):
                sash(flank, y, z, 1.963, h, -0.474, z == 6.561)


def market():
    f = Frame(-2117.23, -5307.71, -0.153, key=54603)
    for s in (-1, 1):
        f.lathe(
            0,
            4.981 * s,
            [(0.086, 0.158), (0.5, 0.156), (0.61, 0.091), (5.92, 0.086), (6.27, 0.121)],
            124,
            8,
        )
    f.rail((0, -5.086, 6.188), (0, 5.086, 6.188), 0.122, 124)
    f.rail((0, -4.93, 5.105), (0, 4.93, 5.105), 0.069, 124)
    f.block(0, 0, 5.191, 0.116, 9.18, 0.883, 185)
    letters(f, "ELECTRIC AVENUE", -0.077, 0, 5.387, 7.891, 0.503, 123, weight=0.12)
    for j in range(29):
        f.ball(-0.098, j * 0.313 - 4.382, 6.032, 0.037, 0.037, 0.037, 127, 5, 3)
    # Leave an open lane through the market. Stall trays use the same enamel palette as Bank.
    for j in range(22):
        x = -2113.64 + j * 4.287
        y = -5313.06 + 0.084 * max(0, -2062 - x)
        side = -1 if j % 5 < 3 else 1
        if j == 15:
            # Keep the crossing at Electric Lane clear. Take the vacant north
            # pitch beyond the eastern kerb, opposite pitches 16 and 17.
            x, side = -2044.25, 1
        f = Frame(x, y + side * 3.41, -0.081 if x < -2062 else 0.0, key=54608 + j)
        for end in (-1, 1):
            f.block(1.948 * end, 0.02, 0.19, 0.043, 0.043, 2.281, 118)
            f.rail((1.948 * end, -1.17, 2.31), (1.948 * end, 1.17, 2.31), 0.043, 118)
        m = (185, 184, 183, 188, 129, 118, 15)[j % 7]
        for i in range(12):
            x0, x1 = -1.987 + i * 0.331, -1.987 + (i + 1) * 0.331
            for s in (-1, 1):
                f.face(
                    (x0, 0, 2.768),
                    (x1, 0, 2.768),
                    (x1, s * 1.194, 2.314),
                    (x0, s * 1.194, 2.314),
                    m if i % 2 or j % 2 else 128,
                )
                f.face(
                    (x0, s * 1.194, 2.314),
                    (x1, s * 1.194, 2.314),
                    (x1, s * 1.194, 2.144),
                    (x0, s * 1.194, 2.144),
                    m,
                )
        f.block(0, 0, 0.155, 3.684, 1.353, 0.776, m)
        # Fascia, stall legs and hanging scales give the produce a real counter edge.
        for sign in (-1, 1):
            f.block(0, sign * 0.68, 0.864, 3.694, 0.043, 0.128, 179)
            for k in (-1, 0, 1):
                f.block(k * 1.79, sign * 0.676, 0.155, 0.084, 0.048, 0.764, 118)
        if j % 3 != 1:
            f.rail((1.26, 0, 2.75), (1.26, 0, 2.029), 0.016, 118)
            f.lathe(1.26, 0, [(1.941, 0.111), (1.998, 0.228), (2.047, 0.225)], 135, 12)
        for col in range(5):
            u = (col - 2) * 0.696
            f.block(u, 0, 0.935, 0.682, 1.301, 0.143, 179)
            for k in (-1, 1):
                f.block(u, 0.623 * k, 1.075, 0.18, 0.032, 0.128, 124)
                f.block(u, 0.642 * k, 1.135, 0.132, 0.012, 0.009, 128)
                f.block(u, 0.642 * k, 1.105, 0.102, 0.012, 0.009, 128)
            for l in range(3):
                for b in range(6):
                    f.ball(
                        u - 0.21 + 0.214 * l,
                        (b - 2.5) * 0.2,
                        1.139,
                        0.108,
                        0.112,
                        0.1,
                        (43, 44, 45, 49, 15)[(j + col) % 5],
                        6,
                        3,
                    )


def run():
    for i, r, *_ in data()["buildings"]:
        if i in EXCLUDE:
            for g in sh.get_parts(clean(r)):
                prism(
                    g,
                    -0.05,
                    14.24 if i == 3641032 else 14.66,
                    114 if i == 3641032 else 139,
                    54602 if i == 3641032 else 54601,
                )
    hackney()
    hall()
    market()
