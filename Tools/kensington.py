"""Linked hotels at the south end of Wrights Lane and Scarsdale Place.

The 2022 Environment Agency 1 m DSM and DTM fix the stepped roof profile.
See Tests/Elevations.md for the images, interpretation and material dates.
"""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin, tau
from random import Random

from fulham import Frame
from mesh import prism, shaft, tri
from stockedge import casting, elevation
from trees import plane

EXCLUDE = {33202299, 33202307}
HOTEL = Frame(-7466.84, -1299.15, 0.44734913383100794, 60350)
TARA = Frame(-7385.75, -1306.19, 0.5371930111441441, 60352)
# Inn street face, bedroom wings, Tara slabs, lobby and the screened plant
# use independent material seeds. The pair of street keys remains separate.
INN, WINGS, SLABS, LOBBY, PLANT = range(60350, 60355)
WRIGHTS, SCARSDALE = 54970, 54971
PALE, RED, STOCK, ASHLAR, BLACK = 222, 196, 197, 198, 205
IRON, ALLOY, FRAME, NAVY, TILE = 204, 227, 228, 185, 171
RAIN, SKY, ROOM, LIT, STORE = 191, 188, 201, 207, 214
SLATE, GREY, KERB, OLIVE, GOLD = 175, 173, 114, 224, 208
CAMERAS = [
    HOTEL.view("Wrights Lane", (23.746, 79.764, 2.251), (28.277, 55.74, 10.143), 55),
    TARA.view("Scarsdale Place", (-5.921, 108.667, 2.231), (16.231, 78.73, 15.541), 61),
    HOTEL.view("Kensington hotels", (-72, -68, 112), (48, 19, 13), 47),
]
STUDY = [
    HOTEL.view("Inn approach", (46.839, 72.48, 2.101), (26.344, 55.821, 9.344), 56),
    HOTEL.view("Holiday Inn emblem", (2.976, 67.912, 6.113), (13.943, 58.517, 12.74), 37),
    HOTEL.view("Wrights Lane doors", (36.684, 64.79, 1.983), (32.492, 56.005, 2.797), 48),
    HOTEL.view("West garden", (6.231, -2.722, 2.431), (6.813, -28.776, 1.98), 60),
    TARA.view("Tara arrival", (1.717, 89.144, 2.059), (9.362, 70.978, 4.129), 43),
    TARA.view("Tara planter", (2.172, 102.761, 2.969), (11.48, 90.667, 5.568), 47),
    TARA.view("Tara arch", (10.713, 111.688, 1.952), (31.901, 107.705, 2.329), 49),
    TARA.view("District line", (73.732, 87.156, 34.981), (28.537, 51.719, 20.324), 58),
    TARA.view("Tara high plant", (1.67, 85.32, 69.21), (33.057, 53.212, 43.285), 51),
    HOTEL.view("Courtyard wings", (-17.6, -6.23, 41.442), (30.5, 7.612, 15.64), 55),
    HOTEL.view("Rear corner", (3.49, -52.11, 3.422), (44.515, -36.71, 12.741), 54),
    TARA.view("Clockwise circuit", (-4.393, 35.151, 2.151), (1.126, 64.257, 4.571), 55),
    HOTEL.view("Scarsdale terraces", (78.39, 125.268, 108.811), (51.35, 15.876, 10.997), 48),
    ("Wrights Lane gap", (-7410.2, -1371.7, 99.6), (-7446, -1281, 4), 51),
    ("Tara gap", (-7359.2, -1328.2, 96.9), (-7394, -1240, 4), 51),
]


def rect(f, x1, x2, y1, y2, base, z, mat, cap=SLATE):
    prism(f.outline([(x1, y1), (x2, y1), (x2, y2), (x1, y2)]), base, z, mat, f.k, cap)


def faces(f, left, right, bottom, top):
    """Frames face outwards. Room counts start on the southern edge."""
    yield f.at((left + right) * 0.5, bottom), right - left
    yield f.at(right, (bottom + top) * 0.5, pi * 0.5), top - bottom
    yield f.at((left + right) * 0.5, top, pi), right - left
    yield f.at(left, (bottom + top) * 0.5, -pi * 0.5), top - bottom


def fan(f, x, y, z, w, d, n):
    f.b(x, y, z, w, d, 0.795, 190)
    f.b(x, y, z + 0.798, w + 0.063, d + 0.061, 0.075, 227)
    c = casting(f)
    for j in range(n):
        u = x + w * ((j + 0.5) / n - 0.5)
        r = min(w / n, d) * 0.397
        c.lathe(u, y, [(z + 0.861, r), (z + 0.96, r * 0.985)], FRAME, 14)
        for k in range(7):
            a = k * tau / 7
            tri(
                f.p(u, y, z + 0.968),
                f.p(u + 0.903 * r * cos(a), y + 0.903 * r * sin(a), z + 0.963),
                f.p(u + 0.758 * r * cos(a + 0.479), y + 0.758 * r * sin(a + 0.479), z + 0.98),
                ALLOY,
                f.k,
            )
        c.lathe(u, y, [(z + 0.966, r * 0.171), (z + 0.996, r * 0.165)], 190, 10)


def light_room(j, k):
    h = (j * 37 + k * 71 + j * k * 13) % 29
    return 193 if h == 7 else LIT if h < 15 else ROOM if h < 23 else RAIN


def room(g, x, z, w, h, j, k, close=False):
    # White or silver frames, black reveals, an opening vent in alternating heads.
    g.wall(x, -0.038, z - 0.089, w + 0.18, h + 0.197, 202)
    g.wall(x, -0.077, z - 0.041, w + 0.081, h + 0.091, 203)
    g.wall(x, -0.092, z, w - 0.062, h - 0.033, light_room(j, k))
    u = x + (0.106 if j % 3 == 1 else -0.069) * w
    g.wall(u, -0.108, z, 0.047, h, PALE)
    if close:
        g.plate(
            (x - w * 0.5, -0.137, z),
            (x - w * 0.5, -0.031, z),
            (x - w * 0.5, -0.031, z + h),
            (x - w * 0.5, -0.137, z + h),
            203,
        )
        g.plate(
            (x + w * 0.5, -0.137, z + h),
            (x + w * 0.5, -0.031, z + h),
            (x + w * 0.5, -0.031, z),
            (x + w * 0.5, -0.137, z),
            203,
        )
        g.b(x, -0.128, z - 0.078, w + 0.203, 0.228, 0.073, 203)
        a = h * 0.789
        if j % 4 == 2:
            g.wall(x, -0.12, z + a, w + 0.01, h - a, PALE)
            for direction in (-1, 1):
                g.wall(x + direction * w * 0.258, -0.139, z + a + 0.086, 0.141, 0.058, GREY)
        else:
            g.wall((x - w * 0.5 + u) * 0.5, -0.123, z + a, u - x + w * 0.5, 0.052, 203)
        if (j + 3 * k) % 4 == 1:
            g.wall(x + w * 0.301, -0.111, z + 0.048, w * 0.23, h - 0.087, 190)
        if (k + j * 7) % 6 == 2:
            g.wall(x, -0.114, z + h * 0.692, w * 0.967, h * 0.3, 171)
    else:
        g.wall(x, -0.129, z - 0.104, w + 0.193, 0.071, 203)
        g.wall(x, -0.127, z + h * 0.76, w, 0.044, 203)


def inn_wing(bounds, base, z, rows, counts, material=RED):
    f = HOTEL.at(0, 0, 0, 1)
    rect(f, *bounds, base, z, material)
    left, right, bottom, top = bounds
    for side, ((g, w), count) in enumerate(zip(faces(f, *bounds), counts)):
        if not count:
            continue
        h = (z - base - 0.4) / rows
        for j in range(count):
            x = ((j + 0.5) / count - 0.5) * w
            for k in range(rows):
                if right - left < 12 and top - bottom > 57 and side in (1, 3):
                    y = (bottom + top) * 0.5 + x * (1 if side == 1 else -1)
                    overlap = k < 4 or side == 1 or y > 0 and y < 21
                    if overlap and any(
                        a < y < b for a, b in ((-20.52, -9.48), (1.812, 13.373), (22.373, 33.315))
                    ):
                        continue
                room(g, x, base + 0.655 + k * h, min(1.532, w / count * 0.572), h * 0.61, j + side, k)
        g.b(0, -0.102, z - 0.251, w + 0.164, 0.287, 0.214, 198)
        g.b(0, -0.049, z, w + 0.052, 0.203, 0.109, 190)
        for s in (-1, 1):
            g.b(s * (w * 0.5 - 0.234), -0.086, base + 0.139, 0.093, 0.142, z - base - 0.113, ALLOY)
    f.b(
        (left + right) * 0.5,
        (bottom + top) * 0.5,
        z + 0.007,
        right - left - 0.239,
        top - bottom - 0.219,
        0.099,
        176,
    )


def inn_rear():
    # A low transfer deck above ground-level functions. Five roof fingers
    # and a taller spine account for the saw-tooth profile in the survey.
    f = HOTEL.at(0, 0, 0, 1)
    deck = [
        (0.19, 0.13),
        (27.43, 0.14),
        (27.38, -8.926),
        (13.31, -9.39),
        (13.36, -20.9),
        (27.69, -20.72),
        (28.134, -29.52),
        (12.68, -30.12),
        (12.732, -42.26),
        (50.62, -40.41),
        (50.591, -39.11),
        (52.918, -38.341),
        (52.93, -33.631),
        (50.56, -33.431),
        (49.51, 1.262),
        (55.863, 1.538),
        (55.214, 14.17),
        (49.441, 14.072),
        (48.41, 46.88),
        (3.11, 46.731),
    ]
    prism(f.outline(deck), 0.073, 5.553, 200, f.k, 176)
    for i, (a, b) in enumerate(pairwise(deck + [deck[0]])):
        if i in (19, 20):
            continue
        w = dist(a, b)
        g = f.at((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, atan2(b[1] - a[1], b[0] - a[0]))
        g.b(0, -0.065, 5.36, w, 0.164, 0.199, 114)
        g.wall(0, -0.042, 0.159, w, 0.286, IRON)
        for j in range(int(w / 3.19)):
            m = int(w / 3.19)
            x = ((j + 0.5) / m - 0.5) * w
            if i in (0, 4, 8, 14, 18) and j % 7 == 0:
                g.wall(x, -0.071, 0.116, 2.318, 3.003, FRAME)
                for k in range(7):
                    g.wall(x, -0.088, 0.449 + k * 0.347, 2.166, 0.049, 190)
            else:
                g.wall(x, -0.059, 1.778, 2.77, 2.367, IRON)
                g.wall(x, -0.078, 1.907, 2.632, 2.137, RAIN)
                g.wall(x, -0.091, 1.869, 0.068, 2.313, 190)
    outside = f.at(1.651, 26.381, -1.621)
    for j in (1, 4, 5):
        u = 7.352 * (j - 2.5)
        outside.b(u, -0.054, 0.089, 0.316, 0.541, 5.591, 171)
    for y in (13.841, 37.417):
        g = f.at(0.19 + (y - 0.13) * 0.0626664, y, -1.63338)
        g.wall(0, -0.033, 0.151, 4.332, 3.021, 204)
        for i in range(4):
            x = (i - 1.5) * 1.064
            g.wall(x, -0.054, 0.231, 1.005, 2.761, 191)
            g.wall(x, -0.066, 1.279, 1.013, 0.061, 203)
        g.b(0, -0.381, 3.146, 4.646, 0.884, 0.193, 173)
        g.flat(0, -0.431, 3.126, 2.683, 0.119, 214)
    # The rear elevations step from four upper levels to seven.
    inn_wing((28.29, 39.35, -29.638, 45.562), 5.565, 28.341, 7, (0, 25, 0, 25), 196)
    inn_wing((13.26, 50.435, -40.293, -29.574), 5.541, 28.595, 7, (12, 3, 11, 3))
    inn_wing((13.797, 28.285, -20.518, -9.48), 5.535, 17.839, 4, (5, 0, 5, 3), 199)
    inn_wing((39.229, 49.299, -20.569, -9.478), 5.569, 26.574, 7, (3, 4, 3, 0), 199)
    inn_wing((18.686, 28.146, 1.798, 12.942), 5.569, 26.332, 7, (3, 0, 3, 3))
    inn_wing((39.271, 55.131, 1.821, 13.379), 5.523, 27.633, 7, (5, 4, 5, 0))
    inn_wing((12.382, 28.264, 22.293, 33.231), 5.57, 17.222, 4, (5, 0, 5, 3), 199)
    inn_wing((39.275, 48.481, 22.481, 33.792), 5.55, 25.649, 7, (3, 4, 3, 0), 199)
    for y in (-26.33, -6.031, 14.652, 36.57):
        fan(f, 43.142, y + 1.81, 5.563, 3.81, 2.387, 2)
        f.b(39.614, y, 5.574, 6.034, 0.448, 0.387, ALLOY)
        if y > 0:
            f.b(16.42, y + 1.728, 5.567, 3.468, 1.747, 0.744, 190)
    for y in (-23.61, -12.601, 12.918, 31.284):
        f.b(34.413, y, 28.465, 6.012, 7.716, 0.479, ALLOY)
    f.b(35.71, 6.186, 28.417, 5.635, 5.358, 2.094, 171)
    f.b(35.71, 6.186, 30.517, 6.012, 5.569, 0.147, 176)
    fan(f, 34.695, 6.338, 30.665, 3.124, 1.668, 2)
    f.b(51.679, -35.881, 0.11, 2.602, 4.756, 28.813, 171)
    for i in range(7):
        f.at(52.998, -35.883, pi * 0.5).wall(0, -0.041, 7.283 + 2.96 * i, 1.693, 1.138, 191)
    # One longitudinal insulated duct and the cross-connections to the stacks.
    f.b(29.248, 6.594, 28.458, 0.729, 65.81, 0.359, ALLOY)
    for y in (-34.775, -15.531, 6.579, 28.186):
        f.b(34.374, y, 28.626, 10.914, 0.671, 0.344, 190)
        f.b(39.589, y, 26.506, 0.367, 0.562, 2.449, 227)
    # Inset strip lights, edge kerbs and walkways over the two low function rooms.
    for y in (23.491, 29.553, 35.698):
        f.b(6.946, y, 5.554, 4.162, 4.023, 0.393, 173)
        for i in range(4):
            f.flat(6.955 + (i - 1.5) * 0.964, y, 5.949, 0.867, 3.849, 206)
    for y in (3.187, 9.014):
        f.b(11.251, y, 5.558, 8.214, 2.737, 0.507, 173)
        for j in range(7):
            f.b(11.249, y - 1.122 + j * 0.349, 6.072, 7.937, 0.206, 0.077, 190)
    for y in (-15.037, 27.328):
        f.b(16.262, y, 17.952 if y < 0 else 17.335, 4.238, 4.331, 0.621, 173)
    for x in (19.114, 43.568):
        fan(f, x, -35.591, 28.707, 4.797, 2.533, 2)


def tuft(f, x, y, z, w, d, h, phase, red=False):
    """Dense opaque centre, just twelve masked leaf sprays to finish the outline."""
    rng = Random(phase * 307 + 131)
    for j in range(9):
        a = tau * j / 9
        b = a + tau / 9

        def q(t):
            return f.p(x + w * 0.312 * cos(t), y + d * 0.29 * sin(t), z + h * 0.43)

        tri(f.p(x, y, z + 0.08 * h), q(b), q(a), 48, f.k)
        tri(f.p(x, y, z + 0.801 * h), q(a), q(b), 48, f.k)
    for j in range(12):
        a = j * 2.39996 + 0.136 * phase
        r = rng.uniform(0.131, 0.331)
        u, v = x + w * r * cos(a), y + d * r * sin(a)
        height = h * (0.373 + 0.409 * j / 12)
        end = f.p(u + w * 0.197 * cos(a), v + d * 0.197 * sin(a), z + height + h * 0.25)
        tip = f.p(u - w * 0.16 * sin(a), v + d * 0.16 * cos(a), z + height + h * 0.144)
        base = f.p(u - w * 0.11 * cos(a), v - d * 0.11 * sin(a), z + h * rng.uniform(0.14, 0.31))
        if red:
            tri(base, end, tip, 223 if j % 3 else 184, f.k)
        else:
            tri(base, end, tip, 41, (phase % 1200) * 48 + (j * 17) % 48)


def h_mark(g, x, y, z, w):
    # Split leaf and two crossing downstrokes of the sloping letterform.
    g.b(x, y, z, w, 0.174, w, 224)
    k = g.at(x, y - 0.103)
    for a, b, c, d in [
        ((-0.384, 0.197), (-0.279, 0.185), (-0.102, 0.793), (-0.209, 0.781)),
        ((-0.036, 0.147), (0.078, 0.161), (0.352, 0.862), (0.231, 0.822)),
        ((-0.481, 0.329), (-0.429, 0.27), (0.384, 0.583), (0.243, 0.612)),
        ((-0.338, 0.234), (-0.196, 0.102), (0.123, 0.14), (0.095, 0.191)),
    ]:

        def p(t):
            return t[0] * w, -0.006, z + t[1] * w

        k.plate(p(a), p(b), p(c), p(d), 222)


def kiosk(g, x, y):
    # K6 telephone box tucked beside the lobby.
    p = g.at(x, y)
    p.b(0, 0, 0.146, 0.889, 0.889, 0.117, 204)
    p.b(0, 0, 0.264, 0.832, 0.832, 2.111, 225)
    for i in range(4):
        f = p.at(0, 0, i * pi * 0.5)
        f.wall(0, -0.427, 0.498, 0.674, 1.458, 205)
        for d in (-1, 1):
            f.b(0.208 * d, -0.443, 0.501, 0.024, 0.037, 1.484, 225)
        for j in range(8):
            f.wall(0, -0.469, 0.503 + 0.204 * j, 0.678, 0.022, 225)
        f.wall(0, -0.438, 2.087, 0.739, 0.169, 222)
        if i != 2:
            f.sign("TELEPHONE", 0, -0.45, 2.141, 0.662, 0.079, IRON, 0.135)
    p.b(0, 0, 2.351, 0.931, 0.931, 0.07, 225)
    for j in range(8):
        x = (j - 3.5) * 0.107
        p.b(x, 0, 2.418, 0.108, 0.934, 0.169 - 0.837 * x * x, 225)


def mast(f, x, y, z, h, w, ink, phase):
    shaft(*f.p(x, y, z), h, 0.042, 190, f.k, 7)
    for j in range(9):

        def point(a, b):
            s = a / 9
            return (
                x + s * w,
                y + 0.119 * sin(phase + 6 * s),
                z + h - 0.116 - 0.177 * s + 0.069 * sin(4 * s) - b * w * 0.526,
            )

        f.plate(point(j, 0), point(j + 1, 0), point(j + 1, 1), point(j, 1), ink)


def inn_arrival():
    h = HOTEL
    # The front has two projecting pavilions. The right-hand neighbour
    # steps down a floor and sets back behind the main hotel sign.
    units = [
        (2.966, 10.18, 46.692, 57.982, 13.029, 3, 2),
        (10.141, 18.219, 46.464, 58.453, 21.291, 6, 3),
        (18.181, 43.517, 45.219, 55.371, 21.392, 6, 8),
        (43.487, 53.59, 46.579, 59.395, 21.563, 6, 3),
    ]
    for index, (a, b, c, d, z, rows, n) in enumerate(units):
        anchor = (a + b) * 0.5
        g = h.at(anchor, d, pi)
        span = b - a
        rect(h, a, b, c, d, 0.121, z, 196 if index else 200)
        for j in range(n):
            x = ((j + 0.5) / n - 0.5) * span
            for r in range(rows):
                height = (z - 4.25) / rows
                room(g, x, 4.634 + r * height, 1.365 if index else 1.441, height * 0.647, j + index, r, True)
        for drift, level, height, mat in [
            (0.207, z - 0.129, 0.219, 198),
            (0.139, z - 0.493, 0.147, 171),
            (0.167, z - 3.279, 0.437, 203),
            (0.116, z - 3.436, 0.082, 114),
            (0.341, z - 3.509, 0.117, 198),
        ]:
            g.b(0, -drift * 0.5, level, span + 0.129, drift + 0.082, height, mat)
        g.b(0, 0.231, z + 0.106, span + 0.195, 0.779, 0.348, 196)
        g.b(0, 0.206, z + 0.458, span + 0.287, 0.901, 0.086, 190)
        for k in range(round(span / 0.372)):
            g.wall((k + 0.5 - round(span / 0.372) * 0.5) * 0.372, -0.178, z - 0.357, 0.189, 0.11, 203)
        if index != 2:
            g.b(0, -0.102, 0.131, span + 0.084, 0.397, 3.986, 198)
            g.b(0, -0.249, 4.026, span + 0.127, 0.359, 0.17, 203)
            for s in (-1, 1):
                x = s * span * 0.244
                g.wall(x, -0.331, 0.147, span * 0.401, 2.913, 204)
                if s == 1 and index == 1:
                    for q in range(24):
                        g.wall(x, -0.35, 0.21 + 0.113 * q, span * 0.39, 0.093, 190)
                else:
                    g.wall(x, -0.361, 0.177, span * 0.378, 2.692, 191)
                    g.wall(x, -0.397, 0.165, 0.077, 2.717, IRON)
                    g.wall(x, -0.409, 2.456, span * 0.397, 0.087, IRON)
        if index == 1:
            h_mark(g, 0, -0.251, 13.225, 1.446)
            g.sign("HOLIDAY INN", 0.027, -0.069, 12.414, 3.24, 0.381, 204, 0.217)
            g.sign("HOLIDAY INN", 0, -0.114, 12.462, 3.24, 0.381, 222, 0.152)
            g.b(-2.728, -0.381, 0.179, 1.431, 0.472, 3.407, 48)
            for k in range(5):
                tuft(g, -2.699, -0.54, 0.159 + 0.561 * k, 1.573, 0.659, 1.118, 426 + k)
        if index in [0, 3]:
            u = h.at(a if index == 0 else b, (c + d) * 0.5, -pi * 0.5 if index == 0 else pi * 0.5)
            for j in range(3):
                for r in range(rows):
                    height = (z - 4.25) / rows
                    room(u, (j - 1) * (d - c) * 0.284, 4.642 + r * height, 1.319, height * 0.636, j, r)
            for v in (z - 0.124, z - 3.279):
                u.b(0, -0.109, v, d - c + 0.157, 0.352, 0.219, 198)
        if index in [1, 3]:
            u = h.at(b if index == 1 else a, 55.39, pi * 0.5 if index == 1 else -pi * 0.5)
            side = (d - 55.39) * (0.5 if index == 1 else -0.5)
            for v in (z - 0.139, z - 3.278, z - 3.492):
                u.b(side, -0.103, v, d - 55.387, 0.321, 0.192, 198)
        for j in range(max(1, round(span / 3.019))):
            for k in range(rows):
                room(
                    h.at(anchor, c),
                    ((j + 0.5) / max(1, round(span / 3.019)) - 0.5) * span,
                    4.644 + 2.811 * k,
                    1.329,
                    1.796,
                    j,
                    k,
                )
    # On the western return the top floor steps back behind a lower parapet.
    rect(h, 3.351, 10.145, 46.871, 54.329, 13.036, 16.491, 200)
    g = h.at(6.739, 54.329, pi)
    g.b(0, -0.079, 16.263, 6.961, 0.297, 0.183, 198)
    for x in (-1.654, 1.654):
        room(g, x, 13.821, 1.427, 1.787, 1, 3)
    # Flat roof behind the brick cornice carries the plant screens and paired flags.
    h.b(34.767, 48.477, 21.406, 19.268, 5.444, 2.48, 173)
    h.b(34.789, 48.473, 23.889, 19.497, 5.562, 0.158, 190)
    for j in range(6):
        h.at(34.768, 51.215, pi).wall(0, -0.062, 21.795 + 0.317 * j, 19.12, 0.119, 228)
    for u in (22.551, 47.838):
        fan(h, u, 49.838, 21.591, 3.661, 2.048, 2)
    mast(h, 29.581, 54.39, 21.39, 3.133, 1.429, 185, 0.4)
    mast(h, 31.411, 54.29, 21.39, 3.194, 1.571, 224, 1.31)
    f = Frame(*h.p(30.847, 55.371, 0)[:2], h.a + pi, WRIGHTS)
    f.flat(0, -5.342, 0.117, 44.661, 10.464, 104)
    f.flat(-1.651, -4.746, 0.118, 33.461, 9.288, 111)
    f.flat(0, -4.647, 0.128, 25.06, 8.562, 105)
    # Small mirror-plated ground storey with narrow dark mullions and a clear canopy.
    f.b(0, -0.243, 0.137, 25.213, 0.682, 4.031, 204)
    for j in range(21):
        x = (j - 10) * 1.193
        f.wall(x, -0.601, 0.247, 1.138, 3.761, 188 if j % 5 else 191)
        f.wall(x, -0.613, 1.914, 1.157, 1.218, 206 if j % 3 else 190)
        if abs(x) > 2.234:
            f.wall(x, -0.622, 1.39, 1.109, 0.042, ALLOY)
            f.wall(x, -0.627, 2.66, 0.781, 0.212, 227)
            f.wall(x, -0.628, 0.97, 0.491, 1.693, 190)
            f.wall(x, -0.635, 1.13, 0.375, 1.391, 206)
            for r in (-1, 1):
                f.wall(x + r * 0.104, -0.644, 1.28, 0.109, 0.534, 191)
                f.wall(x + r * 0.104, -0.644, 1.917, 0.109, 0.542, 188)
            f.wall(x, -0.647, 2.51, 0.442, 0.037, 203)
        f.wall(x, -0.617, 3.188, 1.16, 0.722, 227)
        f.b(x + 0.582, -0.638, 0.183, 0.048, 0.077, 3.888, ALLOY)
    f.b(0, -0.691, 3.861, 25.413, 0.524, 0.213, 190)
    f.b(0, -1.318, 0.145, 5.013, 1.551, 3.589, IRON)
    for j in range(6):
        x = (j - 2.5) * 0.799
        f.wall(x, -2.124, 0.186, 0.743, 3.081, 191)
        f.wall(x, -2.133, 1.325, 0.747, 0.047, 187)
        f.b(x + 0.374, -2.214, 0.157, 0.038, 0.152, 3.14, ALLOY)
    for s in (-1, 1):
        f.b(s * 0.068, -2.298, 0.897, 0.044, 0.066, 0.885, 211)
        f.b(s * 2.632, -3.787, 0.145, 0.168, 0.161, 3.788, 204)
        f.bar((s * 2.643, -3.751, 3.933), (s * 2.643, -0.163, 4.932), 0.045, 227)
    f.b(0, -2.424, 3.694, 6.973, 3.792, 0.106, 206)
    for k in range(7):
        f.b((k - 3) * 1.128, -2.428, 3.69, 0.052, 3.856, 0.157, 190)
    f.b(0, -4.316, 3.009, 4.197, 0.291, 0.704, 224)
    f.sign("HOLIDAY INN", 0.275, -4.491, 3.174, 3.047, 0.311, 222, 0.137)
    h_mark(f, -1.686, -4.464, 3.112, 0.484)
    for j in range(7):
        f.flat(0.797 * (j - 3), -3.364, 3.684, 0.11, 0.094, STORE)
    for s in (-1, 1):
        for j in range(4):
            x = (4.24 + j * 2.044) * s
            f.b(x, -2.369, 0.145, 1.825, 0.685, 0.571, 198)
            f.b(x, -2.372, 0.718, 1.834, 0.713, 0.061, 203)
            tuft(f, x, -2.349, 0.784, 2.343, 0.876, 0.844, 401 + j + 4 * s)
        f.wall(6.09 * s, -0.637, 1.131, 1.353, 0.858, 222)
        for k in range(4):
            f.wall(6.09 * s, -0.651, 1.33 + 0.146 * k, 0.905, 0.034, 190)
    kiosk(f, -11.979, -4.347)
    f.flat(0, -6.591, 0.137, 24.213, 0.098, 106)
    for j in range(13):
        f.flat((j - 6) * 1.767, -7.923, 0.133, 1.759, 0.146, 106)
        f.flat((j - 6) * 1.762, -8.087, 0.132, 1.745, 0.031, 107)
    f.flat(0, -10.27, 0.126, 21.226, 0.118, 107)
    f.b(15.244, -4.838, 0.145, 0.103, 0.106, 3.624, 204)
    f.b(15.244, -4.829, 3.121, 1.267, 0.102, 0.678, 204)
    f.wall(15.244, -4.914, 3.16, 1.135, 0.591, 222)
    f.sign("WRIGHTS", 15.244, -4.942, 3.52, 0.963, 0.134, 204)
    f.sign("LANE", 15.244, -4.945, 3.28, 0.708, 0.126, 204)
    for x in (-12.412, -2.024, 2.299, 10.567):
        f.flat(x, -6.593, 0.143, 0.694, 0.111, 204)
        for i in range(9):
            f.flat(x + (i - 4) * 0.07, -6.592, 0.148, 0.027, 0.098, 190)


def tara_rooms(g, width, count, side, close=False):
    # Every double room bay is separated by one folded dark blade.
    # The paired ventilators immediately below the glazing cast short shadows.
    span = width / count
    for k in range(10):
        z = 7.679 + k * 2.796
        g.b(0, -0.089, z - 0.223, width, 0.263, 0.184, 171)
        g.wall(0, -0.027, z + 0.188, width, 1.75, FRAME)
        g.wall(0, -0.068, z + 2.23, width, 0.048, 193 if k == 9 else 173)
        for j in range(count):
            x = span * (j + 0.5 - count * 0.5)
            for s in (-1, 1):
                u = x + s * 0.228 * span
                m = light_room(2 * j + int(s > 0) + side, k)
                g.wall(u, -0.087, z + 0.225, span * 0.448, 1.631, m)
                g.wall(u + s * span * 0.136, -0.104, z + 0.23, 0.043, 1.639, 227)
                if close or k < 3:
                    g.b(x + s * 0.476, -0.148, z - 0.226, 0.347, 0.295, 0.221, 171)
                    g.wall(x + s * 0.476, -0.301, z - 0.194, 0.228, 0.064, 173)
                if (2 * j + side + 3 * k * (1 if s > 0 else 2)) % 4:
                    g.wall(u + s * 0.17 * span, -0.107, z + 0.231, 0.14 * span, 1.601, 206 if j % 3 else 190)
                if close and (j + side + k) % 5 == 1:
                    for i in range(3):
                        g.wall(u + s * 0.17 * span + 0.089 * (i - 1), -0.116, z + 0.234, 0.024, 1.589, 227)
            g.wall(x, -0.143, z + 0.217, 0.096, 1.661, ALLOY)
        if close:
            for i in range(4):
                g.wall(0, -0.033, z + 1.985 + 0.109 * i, width, 0.017, 187)
    for j in range(count + 1):
        x = (j - count * 0.5) * span
        g.b(x, -0.197, 7.327, 0.36, 0.558, 28.177, 228)
        g.b(x - 0.093, -0.471, 7.514, 0.124, 0.082, 27.882, 204)
        g.b(x + 0.107, -0.499, 7.639, 0.086, 0.084, 27.547, 229)
    # Aluminium enclosure above the last regular guest level.
    g.b(0, -0.478, 35.354, width + 0.46, 0.637, 0.419, 173)
    g.b(0, -0.458, 35.823, width + 0.486, 0.511, 0.123, 227)
    g.wall(0, -0.31, 35.798, width + 0.261, 3.405, 190)
    for i in range(count * 5):
        u = (i + 0.5 - count * 2.5) * span * 0.2
        g.wall(u, -0.361, 35.917, 0.829, 3.251, 227)
        if (i * 7 + side) % 11 < 4:
            g.wall(u, -0.409, 36.7 + (i % 4) * 0.311, 0.609, 0.372, 204)
        g.b(u + span * 0.1, -0.519, 35.821, 0.055, 0.541, 3.715, 227)
    g.b(0, -0.341, 39.167, width + 0.309, 0.858, 0.126, 203)


def tara_end(g, w, phase):
    # Mostly closed gables, rather than more bays of the long continuous glazing.
    g.wall(0, -0.067, 6.398, w - 0.163, 29.011, 171)
    for x in (-w * 0.273, w * 0.273):
        g.b(x, -0.167, 6.331, 0.413, 0.481, 29.344, 228)
    for j in range(10):
        g.wall(0, -0.082, 7.11 + 2.796 * j, w, 0.081, 173)
        g.wall(0, -0.124, 7.78 + 2.796 * j, 2.433, 1.491, FRAME)
        g.wall(0, -0.151, 7.832 + 2.796 * j, 2.32, 1.39, light_room(phase, j))
        g.wall(0, -0.167, 7.822 + 2.796 * j, 0.087, 1.407, 227)
    g.b(0, -0.128, 35.207, w + 0.413, 0.71, 0.524, 173)
    for i in range(12):
        g.b((i - 5.5) * w / 12, -0.147, 35.769, 0.082, 0.387, 3.728, 227)


def tara_towers():
    t = TARA
    # Offset bars behind a much lower podium. Keep the through route open
    # from the taxi court to the railway face beneath the northern bar.
    skin = [
        (19.368, 118.736),
        (19.368, 39.382),
        (28.814, 39.382),
        (28.814, -3.744),
        (31.735, -3.744),
        (31.735, -7.072),
        (42.347, -7.072),
        (43.082, -6.088),
        (43.082, 67.091),
        (34.58, 67.091),
        (34.58, 118.736),
    ]
    prism(t.outline(skin), 6.514, 35.593, 171, t.k, 190)
    prism(t.outline(skin).buffer(0.092, join_style=2), 35.617, 39.134, 190, t.k, 175)
    rect(t, 21.681, 33.013, 118.71, 121.719, 6.49, 39.826, 173)
    for a, b, lo, hi, m in [
        (19.414, 34.533, 114.193, 118.641, 171),
        (19.411, 34.558, 68.762, 107.545, 204),
        (19.381, 43.056, 39.39, 68.671, 196),
        (28.93, 43.041, -3.73, 39.495, 196),
    ]:
        rect(t, a, b, lo, hi, 0.084, 6.516, m)
    # A short covered loading bay occupies the notch beside the south bar.
    t.b(26.506, -1.545, 5.173, 4.861, 3.478, 0.362, 173)
    for x in (24.431, 28.469):
        t.b(x, -2.752, 0.118, 0.201, 0.238, 5.08, 204)
        t.flat(x, -1.846, 5.162, 0.134, 0.946, 214)
    # Two colonnades carry the slab above the break between mapped access roads.
    through, length = elevation((-7426.14, -1200.84), (-7412.43, -1193.63), SCARSDALE)
    through.flat(length * 0.5, 0, 0.1385, length + 0.072, 4.02, 104)
    for s in (-1, 1):
        through.b(length * 0.5, s * 2.881, 0.101, length - 0.201, 0.187, 6.43, 171)
        through.flat(length * 0.5, s * 2.434, 0.144, length + 0.169, 0.842, 105)
        through.flat(length * 0.5, s * 2.051, 0.147, length + 0.168, 0.08, 106)
        for j in range(6):
            through.b((j + 0.5) * length / 6, s * 2.71, 0.097, 0.352, 0.309, 6.294, 198)
            through.flat((j + 0.5) * length / 6, s * 1.074, 6.492, 0.639, 0.123, 214)
    g = t.at(19.368, 79.059, -pi * 0.5)
    tara_rooms(g, 79.354, 13, 7, True)
    tara_rooms(t.at(28.814, 17.819, -pi * 0.5), 43.117, 7, 14)
    tara_rooms(t.at(34.58, 92.913, pi * 0.5), 51.62, 9, 20)
    tara_rooms(t.at(43.082, 30.464, pi * 0.5), 73.242, 12, 8)
    tara_end(t.at(27.347, 121.719, pi), 11.332, 11)
    tara_end(t.at(37.041, -7.072), 10.61, 12)
    for x, y, w, a in [(24.089, 39.382, 9.414, 0), (38.831, 67.091, 8.496, pi)]:
        g = t.at(x, y, a)
        g.wall(0, -0.081, 7.358, 3.671, 27.892, 228)
        for i in range(10):
            g.wall(0, -0.102, 7.84 + i * 2.796, 3.447, 1.407, 191)
            g.wall(0, -0.114, 7.84 + i * 2.796, 0.073, 1.415, 227)
            g.wall(0, -0.128, 7.37 + i * 2.796, w, 0.054, 114)
    for u, n, w, ang, x in [
        (89.102, 6, 36.671, -pi * 0.5, 19.368),
        (87.273, 7, 39.51, pi * 0.5, 34.58),
        (32.514, 12, 66.116, pi * 0.5, 43.082),
    ]:
        g = t.at(x, u, ang)
        for i in range(n):
            a = (i + 0.5 - n * 0.5) * w / n
            for k in range(4):
                j = a + (k - 1.5) * w / n * 0.25
                g.wall(j, -0.089, 3.634, w / n * 0.25 - 0.074, 2.423, RAIN)
                g.wall(j, -0.091, 0.56, w / n * 0.25 - 0.077, 2.456, 191)
                g.wall(j, -0.122, 3.055, w / n * 0.25, 0.361, 197)
                g.wall(j, -0.099, 4.092, w / n * 0.25, 0.071, 227)
            g.b(a + w / n * 0.5, -0.162, 0.099, 0.539, 0.709, 6.741, TILE)
        g.b(0, -0.131, 6.176, w + 0.179, 0.678, 1.088, 171)
    for y in (107.933, 113.994):
        t.b(19.488, y, 0.112, 0.622, 0.551, 6.391, 171)
        t.b(34.377, y, 0.111, 0.612, 0.506, 6.373, 171)
    # Service face below the southern cantilever, with louvres and ventilation grilles.
    g = t.at(35.994, -3.73)
    for j in range(4):
        x = (j - 1.5) * 3.316
        g.b(x, -0.109, 0.177, 3.036, 0.131, 4.855, 204)
        for i in range(19):
            g.wall(x, -0.197, 0.421 + i * 0.231, 2.866, 0.139, 190)
        g.b(x, -0.274, 5.163, 1.73, 0.241, 0.099, 227)
        g.wall(x, -0.408, 5.18, 1.662, 0.053, 214)
    g.b(0, -0.109, 5.717, 14.062, 0.463, 0.624, 173)
    g = t.at(19.366, 104.636, -pi * 0.5)
    g.b(0, -0.543, 2.375, 3.009, 0.221, 3.788, 203)
    for i, (name, ink) in enumerate([("TARA", 185), ("BRASSERIE", 223), ("BUGIS", 185)]):
        z = 5.091 - i * 1.15
        g.wall(0, -0.683, z, 2.769, 1.017, ink)
        g.sign(name, 0, -0.703, z + 0.357, 2.104, 0.282, 222, 0.126)


def tara_plant():
    # Heights follow the local DSM. The tallest screen is around the broad
    # overlap with the uppermost ventilation deck just above 47 metres.
    t = Frame(TARA.x, TARA.y, TARA.a, PLANT)
    for x1, x2, y1, y2, z, h in [
        (20.135, 42.65, 40.392, 66.823, 39.124, 44.787),
        (29.553, 42.671, -3.398, 40.35, 39.138, 41.821),
        (26.573, 38.497, 45.382, 59.902, 44.793, 46.134),
    ]:
        rect(t, x1, x2, y1, y2, z, h, 190)
        for g, w in faces(t, x1, x2, y1, y2):
            g.b(0, -0.056, h - 0.172, w + 0.095, 0.247, 0.179, 227)
            n = int(w / 1.139)
            for j in range(n):
                g.wall((j + 0.5 - n * 0.5) * w / n, -0.127, z + 0.022, 0.108, h - z - 0.188, ALLOY)
            for k in range(int((h - z) / 0.386)):
                g.wall(0, -0.103, z + 0.168 + 0.373 * k, w, 0.139, 228)
    for a in (23.221, 40.394):
        for y in (44.753, 51.931, 59.337):
            fan(t, a, y, 44.802, 3.416, 3.366, 1)
    for y in (49.286, 55.716):
        fan(t, 32.531, y, 46.143, 9.266, 5.034, 3)
    for y in (7.894, 17.471, 24.83, 32.339):
        t.b(35.77, y, 41.836, 8.526, 1.363, 0.672, 175)
        t.b(35.639, y + 0.583, 42.514, 8.648, 0.257, 0.269, 227)
    for y in (72.15, 85.309, 98.994, 106.225, 116.316):
        fan(t, 23.047, y, 39.136, 3.459, 2.331, 2)
    for x in (21.314, 32.743):
        t.b(x, 91.396, 39.171, 0.668, 48.565, 0.381, ALLOY)
        for y in (76.129, 88.454, 108.597):
            t.b(x, y, 39.561, 1.679, 3.68, 0.95, 176)
            t.b(x, y, 40.527, 1.743, 3.754, 0.093, 190)
    for x, y, z in [(21.524, 43.239, 44.835), (32.557, 119.723, 39.833), (39.477, 1.47, 41.824)]:
        shaft(*t.p(x, y, z), 3.07, 0.057, ALLOY, t.k, 8)
        shaft(*t.p(x, y, z + 3.08), 0.168, 0.077, 220, t.k, 8)


def tara_arrival():
    t = Frame(TARA.x, TARA.y, TARA.a, LOBBY)
    # Two-storey front lobby has an entirely different rhythm to the curtain
    # walls above. Its soffit projects over the revolving entrance doors.
    rect(t, 0.072, 19.473, 0.152, 70.853, 0.112, 8.429, 190)
    rect(t, 19.417, 28.837, 0.171, 39.487, 0.113, 7.732, 190)
    rect(t, 0.461, 20.421, 0.594, 30.833, 8.43, 10.652, 173)
    for (g, w), n in zip(faces(t, 0.072, 19.473, 0.152, 70.853), (12, 21, 12, 42)):
        for i in range(n):
            x = (i + 0.5 - n * 0.5) * w / n
            g.b(x + w / n * 0.5, -0.114, 0.201, 0.085, 0.261, 8.269, 206)
            for j in range(4):
                z = 0.195 + 2.036 * j
                g.wall(x, -0.091, z, w / n - 0.077, 1.989, 191 if not j or (j * 7 + i) % 11 == 1 else 188)
                if j == 2 and i % 6 in (2, 3):
                    g.wall(x, -0.109, z + 0.18, w / n - 0.087, 0.821, 190)
                if j == 0:
                    g.wall(x, -0.121, 1.677, w / n, 0.069, 206)
        for j in range(1, 5):
            g.b(0, -0.149, 0.125 + 2.038 * j, w + 0.147, 0.179, 0.074, 206)
        g.b(0, -0.124, 8.404, w + 0.213, 0.318, 0.123, 227)
    for y in (12.478, 21.567, 35.634, 43.785, 51.617):
        z = 10.671 if y < 31 else 8.44
        fan(t, 4.387, y, z, 4.735, 2.168, 2)
        t.b(14.437, y, z, 9.812, 2.655, 0.422, 227)
    for y in (8.737, 56.288):
        t.b(11.571, y, 10.661 if y < 31 else 8.443, 12.73, 0.522, 0.536, 190)
    g = t.at(10.692, 70.86, pi)
    g.b(0, -0.413, 0.158, 11.143, 0.669, 3.527, 205)
    for j in range(8):
        x = (j - 3.5) * 1.377
        g.wall(x, -0.769, 0.228, 1.342, 2.833, 191)
        g.b(x + 0.663, -0.802, 0.192, 0.058, 0.149, 2.811, 187)
        g.wall(x, -0.804, 1.167, 1.341, 0.051, 187)
        g.wall(x, -0.798, 2.226, 1.346, 0.073, 206)
    for x in (-2.71, 2.71):
        for i in range(9):
            a = pi + i * pi / 9
            b = a + pi / 9

            def p(t, z, x=x):
                return x + 1.433 * cos(t), -0.817 + 1.447 * sin(t), z

            g.plate(p(a, 0.21), p(b, 0.21), p(b, 2.951), p(a, 2.951), 191)
            g.bar(p(a, 0.21), p(a, 2.923), 0.035, 187)
            g.plate(p(a, 1.167), p(b, 1.167), p(b, 1.224), p(a, 1.224), 187)
    g.b(0, -1.801, 2.933, 11.691, 3.594, 0.238, 204)
    g.b(0, -1.856, 3.173, 11.901, 3.539, 1.344, 48)
    g.b(0, -3.601, 3.023, 11.344, 0.314, 0.656, 185)
    g.sign("COPTHORNE TARA HOTEL", 0.083, -3.792, 3.167, 8.043, 0.399, 222, 0.141)
    for i in range(14):
        tuft(g, (i - 6.5) * 0.814, -3.429, 3.682, 0.991, 0.731, 0.912, 909 + i)
        g.flat((i - 6.5) * 0.778, -3.072, 2.924, 0.361, 0.182, STORE)
    for i in (-1, 1):
        g.b(i * 5.491, -3.219, 0.143, 0.171, 0.183, 3.026, 187)
        g.b(i * 5.478, -1.13, 0.153, 0.632, 2.073, 0.487, 171)
        for j in range(3):
            tuft(g, i * 5.469, -0.562 - j * 0.632, 0.616, 1.01, 0.993, 1.388, 700 + 4 * i + j)
    g.flat(0, -4.03, 0.148, 17.32, 7.714, 105)
    g.flat(0, -5.218, 0.152, 7.41, 4.814, 111)
    for i in range(9):
        g.flat((i - 4) * 1.847, -7.736, 0.157, 1.818, 0.152, 106)
    # Scarsdale return wall and roof louvres above the conference rooms.
    t.b(9.893, 30.061, 10.627, 13.468, 1.447, 1.164, 173)
    for i in range(6):
        t.b(9.893, 30.899, 10.787 + 0.173 * i, 13.501, 0.179, 0.095, 190)
    for j in range(8):
        t.b(20.004, 5.04 + j * 3.408, 8.121, 2.372, 0.892, 0.574, 173)


def copthorne_sign(f):
    g = f.at(10.046, 91.733, pi * 0.812)
    for x in (-1.528, 1.528):
        g.b(x, 0, 0.501, 0.131, 0.223, 9.294, 204)
        g.b(x, -0.114, 5.419, 0.073, 0.067, 4.321, 187)
    g.b(0, 0, 5.372, 3.024, 0.356, 4.423, 187)
    g.wall(0, -0.199, 5.457, 2.864, 4.239, 190)
    for j, (name, w) in enumerate(
        [("COPTHORNE", 2.577), ("TARA", 1.334), ("HOTEL", 1.539), ("LONDON", 1.439)]
    ):
        g.sign(name, 0, -0.246, 8.383 - j * 0.717, w, 0.381, 185, 0.139)
        g.sign(name, -0.022, -0.216, 8.403 - j * 0.717, w, 0.382, STORE, 0.127)
    g.b(0, -0.083, 2.593, 3.615, 0.364, 1.472, 186)
    g.sign("EVENTS", 0, -0.281, 3.322, 2.624, 0.314, 222)
    g.wall(0, -0.283, 2.828, 2.232, 0.096, 187)


def tara_court():
    t = Frame(TARA.x, TARA.y, TARA.a, SCARSDALE)
    t.flat(8.943, 90.116, 0.101, 20.493, 38.452, 104)
    t.flat(18.125, 92.553, 0.117, 2.211, 30.912, 105)

    t.flat(9.912, 115.386, 0.113, 18.24, 2.394, 105)
    t.flat(3.73, 35.427, 0.102, 10.239, 70.658, 105)
    t.flat(-0.613, 35.571, 0.116, 0.141, 70.677, 106)
    for i in range(6):
        x = 1.694 + i * 2.619
        t.flat(x, 104.913, 0.118, 0.099, 4.439, 107)
        t.flat(x + 1.138, 107.112, 0.121, 2.388, 0.089, 107)
    # A rounded raised island between the forecourt and the drop-off, with
    # three flagpoles, dark cordyline clumps and a taller freestanding sign.
    g = t.at(10.079, 91.311)

    def island(r):
        return [(r * cos(tau * i / 30), r * 1.918 * sin(tau * i / 30)) for i in range(30)]

    prism(g.outline(island(3.281)), 0.113, 0.738, 171, g.k, 198)
    prism(g.outline(island(3.326)), 0.739, 0.856, 204, g.k, 190)
    prism(g.outline(island(3.069)), 0.861, 0.904, 210, g.k, 210)
    for j in range(20):
        a = j * tau / 20
        tuft(
            g,
            2.326 * cos(a),
            4.721 * sin(a),
            0.911,
            1.631,
            1.61,
            1.135 + 0.433 * cos(3 * a),
            604 + j,
            j % 4 != 3,
        )
    for i in range(3):
        mast(g, 1.267, 2.691 - i * 3.584, 0.878, 9.935, 1.691, (185, 222, 223)[i], i)
        tuft(g, 1.235, 2.681 - i * 3.54, 0.97, 1.927, 1.583, 2.541, 800 - i)
    copthorne_sign(t)
    for y in (85.263, 89.251, 97.64, 102.787):
        for u in (-0.386, 0.386):
            t.flat(3.113 + u, y, 0.127, 0.186, 0.697, 107)
    for x, y in [(16.922, 97.42), (16.942, 92.72), (16.926, 88.145), (16.922, 82.97)]:
        t.b(x, y, 0.143, 0.656, 0.983, 0.509, 173)
        tuft(t, x, y, 0.659, 1.364, 1.731, 1.461, int(121 + y))
    for y in (78.7, 85.914, 98.17, 104.622):
        for i in range(3):
            x = 17.364 + i * 0.327
            t.flat(x, y, 0.129, 0.286, 0.137, 106)
            for j in range(3):
                t.flat(x + (j - 1) * 0.07, y, 0.132, 0.026, 0.126, 202)


def garden():
    # Inferred position of the private terraced garden in the open western strip.
    # The long water rill, wood-clad bar, trellis and parasols follow the event photos.
    f = Frame(HOTEL.x, HOTEL.y, HOTEL.a, WRIGHTS)
    f.flat(6.451, -20.168, 0.113, 12.014, 39.95, 111)
    f.b(0.563, -19.794, 0.118, 0.273, 39.039, 2.626, 180)
    for i in range(16):
        f.b(0.645, -19.818, 0.238 + i * 0.137, 0.226, 38.89, 0.108, 204)
    for j in range(16):
        f.b(0.686, -1.452 - j * 2.461, 0.127, 0.282, 0.144, 2.552, 202)
        for i in range(6):
            y = -1.451 - j * 2.461 - i * 0.404
            f.bar(
                (0.581, y, 2.483 + 0.27 * sin(i * pi / 6)),
                (0.581, y - 0.404, 2.484 + 0.27 * sin((i + 1) * pi / 6)),
                0.057,
                IRON,
            )
    f.b(4.675, -19.317, 0.114, 1.861, 22.749, 0.311, 173)
    f.flat(4.675, -19.317, 0.438, 1.591, 22.457, 188)
    for j in range(7):
        y = -10.312 - j * 3.161
        casting(f).lathe(4.678, y, [(0.446, 0.109), (0.771, 0.049), (0.876, 0.024)], 206, 8)
    for s in (-1, 1):
        f.b(4.673 + s * 0.924, -19.317, 0.394, 0.106, 22.954, 0.149, 203)
        for y in (-25.574, -13.029):
            f.b(4.67 + s * 0.952, y, 1.131, 0.042, 10.171, 0.044, 204)
            for j in range(24):
                f.b(4.673 + s * 0.947, y - 0.205 + (j - 11.5) * 0.399, 0.533, 0.019, 0.021, 0.603, 204)
        for j in range(11):
            y = -29.789 + j * 2.072
            f.b(4.665 + s * 0.949, y, 0.428, 0.054, 0.081, 0.734, 204)
            f.wall(4.641, -30.538 + 22.453 * ((s + 1) * 0.5), 0.458 + j * 0.063, 1.771, 0.023, 204)
    f.b(4.674, -19.69, 0.437, 2.563, 1.851, 0.123, 180)
    for j in range(13):
        f.flat(4.675, -20.548 + j * 0.136, 0.568, 2.525, 0.018, 204)
    for j in range(4):
        y = -6.573 - j * 7.129
        x = 8.795
        c = casting(f)
        c.lathe(x, y, [(0.158, 0.284), (0.311, 0.286), (0.344, 0.042), (3.014, 0.042)], 180, 8)
        for i in range(8):
            a, b = tau * i / 8, tau * (i + 1) / 8

            def rim(t, x=x, y=y):
                return x + 1.838 * cos(t), y + 1.838 * sin(t), 2.548

            tri(f.p(x, y, 3.015), f.p(*rim(a)), f.p(*rim(b)), 222 if i % 2 else 203, f.k)
            f.bar((x, y, 2.921), rim(a), 0.038, 180)
        f.b(x, y, 0.763, 1.79, 0.83, 0.116, 180)
        for d in (-1, 1):
            f.b(x + d * 0.5, y, 0.132, 0.121, 0.138, 0.664, 180)
            for k in (-1, 1):
                f.b(x + d * 0.569, y + k * 0.829, 0.163, 0.774, 0.669, 0.419, 200)
                f.b(x + d * 0.571, y + k * 1.023, 0.528, 0.791, 0.161, 0.478, 180)
                f.b(x + d * 0.576, y + k * 0.812, 0.565, 0.696, 0.516, 0.109, 203)
    for x, y in [(2.392, -5.017), (2.713, -17.948), (2.672, -27.813), (10.539, -10.341), (10.523, -24.613)]:
        f.b(x, y, 0.129, 1.133, 1.178, 0.612, 173)
        tuft(f, x, y, 0.754, 1.738, 1.801, 1.439, int(-y * 10))
    f.b(5.328, -33.214, 0.137, 5.893, 1.457, 1.083, 180)
    f.b(5.341, -33.216, 1.206, 6.06, 1.572, 0.115, 204)
    for i in range(9):
        f.wall(5.348, -33.969, 0.261 + i * 0.099, 5.822, 0.059, 208)
    for i in range(7):
        x = 1.976 + i * 1.513
        tuft(f, x, -37.331, 0.129, 3.592, 3.016, 3.311 + sin(i), 378 + i)
    f.b(6.179, -38.482, 0.113, 11.288, 0.292, 2.783, 197)
    for i in range(4):
        y = -5.975 - i * 7.323
        f.b(2.112, y, 0.14, 0.772, 1.777, 0.418, 200)
        f.b(1.816, y, 0.511, 0.18, 1.834, 0.482, 180)
        f.b(2.071, y, 0.587, 0.643, 1.668, 0.122, 203)
        f.b(3.117, y, 0.161, 0.487, 0.596, 0.61, 180)
        casting(f).lathe(3.117, y, [(0.766, 0.092), (0.92, 0.136)], 199, 7)
        tuft(f, 3.117, y, 0.926, 0.279, 0.287, 0.34, 373 + i)
    for x, y, k in [
        (2.339, -36.012, 0.474),
        (9.731, -35.422, 0.726),
        (11.613, -16.437, 0.472),
        (11.814, -6.019, 0.574),
    ]:
        plane(*f.p(x, y, 0)[:2], f.k, k)
    f.b(11.989, -20.511, 0.108, 0.458, 39.611, 2.012, 48)
    for i in range(12):
        tuft(f, 11.985, -1.991 - 3.276 * i, 0.293, 1.299, 4.353, 2.395, 79 + i)


def run():
    inn_rear()
    inn_arrival()
    garden()
    tara_towers()
    tara_plant()
    tara_arrival()
    tara_court()
