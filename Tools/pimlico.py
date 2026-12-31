"""Powell & Moya's Churchill Gardens, seen from Grosvenor Road and Battersea."""

from itertools import pairwise
from math import atan2, cos, dist, hypot, pi, sin, tau
from random import Random

from battersea import ANGLE, pos, view
from district import data
from frontyards import shrub
from fulham import Frame
from mesh import tri
from stockedge import casting, elevation
from trees import plane

SULLIVAN, SHERATON, WILKINS, RIPLEY, ANSON = (
    13791019,
    13790807,
    13791254,
    13791283,
    25101682,
)
PAXTON, TELFORD = 107278300, 479067333
PLOTS = (SULLIVAN, SHERATON, WILKINS, RIPLEY, ANSON, PAXTON, TELFORD)
EXCLUDE = set(PLOTS)
KEYS = (*range(60322, 60327), *range(54956, 54959))
BASE = Frame(*pos(0, 0, 0)[:2], ANGLE, KEYS[-1])
SITE = BASE.at(-16, 442)

BUFF, RENDER, PURPLE = 197, 198, 200
CLOUD, STEEL, GLASS, WHITE, IRON, BLACK, AL, DIM = (
    206,
    190,
    201,
    203,
    204,
    205,
    227,
    207,
)
SLATE, SILT, HONEY, LEAD, BLUE, WINE, GREEN = 19, 229, 212, 221, 215, 189, 224
PAVING, GRANITE, PAINT, GRATE = 105, 106, 107, 110
NAMES = ("SULLIVAN", "SHERATON", "WILKINS", "RIPLEY", "ANSON")
STEP = 2.83
# The two river-end gables at Sheraton and Anson have different post patterns.
# Upper levels are measured from the mapped edge, not from the pilotis below.
CAMERAS = [
    view("Churchill Gardens", (-53, 232, 32), (-21, 458, 14), 37),
    view("Pimlico from the jetty", (-72, 184, 4.42), (-34, 450, 15.4), 27),
    view("Grosvenor Road", (-32, 405.4, 2.06), (-8, 445, 13), 56),
    view("Paxton Terrace", (-83.41, 421.3, 2.13), (-100, 441, 4.65), 46),
    view("Telford Terrace", (21.47, 420, 2.13), (39, 440.8, 5.21), 48),
    view("Sullivan House", (-125.1, 424, 2.5), (-139, 447, 12.64), 62),
    view("Sheraton House", (-117, 455, 2.1), (-81, 479, 14.2), 57),
    view("Wilkins House", (-27.4, 432.19, 2.25), (-12.78, 463.15, 14.03), 63),
    view("Anson House", (65.72, 467.63, 2.43), (99, 469, 14.65), 56),
    view("Ripley House", (9, 456.9, 4.3), (48, 474, 14), 48),
    view("Roof drums", (-13, 403, 63), (-14, 472, 21), 54),
    view("Wilkins galleries", (16.1, 450.8, 10.5), (-10, 470, 14), 44),
    view("Paxton service court", (-88.1, 456.81, 2.15), (-101, 449.86, 3.56), 57),
    view("Telford gardens", (20.53, 438.52, 2.18), (39.51, 428.34, 1), 54),
    view("Grosvenor lamps", (-53.84, 418.721, 2.21), (-87.33, 423.5, 3.12), 46),
    view("The Thames path", (-75.1, 406.84, 2.14), (-52, 400.1, 1.11), 54),
]


def label(f, x, z, name):
    w = 0.155 * len(name) + 0.202
    f.b(x, -0.071, z, w, 0.11, 0.427, BLACK)
    f.sign(name, x, -0.138, z + 0.109, w - 0.28, 0.207, WHITE, 0.161)
    for h in (0.029, 0.383):
        f.wall(x, -0.134, z + h, w - 0.056, 0.012, AL)


def bank(f, x, z, w, h, j, split=5, fan=True):
    """A bank of timber lights, with a projecting sill and narrow casements."""
    glass = (DIM, 191, DIM, GLASS, DIM, GLASS, 191)[j % 7]
    f.wall(x, -0.014, z - 0.04, w + 0.08, h + 0.08, IRON)
    f.wall(x, -0.021, z, w, h, glass)
    if j % 3:
        # Pleats, partly lowered blinds and open lights break the reflected ribbon.
        a = x - w * 0.5
        u = w / split
        if j % 6 in (1, 2):
            f.wall(
                a + u,
                -0.032,
                z + h * (0.56 + 0.08 * (j % 4)),
                2 * u,
                h * (0.44 - 0.08 * (j % 4)),
                (AL, LEAD, CLOUD)[j % 3],
            )
        else:
            f.wall(a + u * 0.28, -0.031, z, u * 0.56, h, (STEEL, SLATE)[j % 2])
        if j % 4 == 0:
            f.wall(a + w - u * 0.53, -0.028, z, u, h, 191 if glass != 191 else DIM)
    for k in range(split + 1):
        t = x + w * (k / split - 0.5)
        f.wall(
            t,
            -0.072,
            z - 0.033,
            0.066 if k in (0, split) or k % 3 == 1 else 0.037,
            h + 0.066,
            WHITE,
        )
    if fan:
        f.wall(x, -0.076, z + h * 0.78, w, 0.04, WHITE)
    if split >= 4 and j % 5 == 1:
        # A projected opening casement gives the window a real cast shadow.
        a = x + w * ((j % split) / split - 0.5) + 0.04
        b = a + w / split - 0.082
        top = z + h * 0.763
        foot = z + 0.152
        f.plate(
            (a, -0.276, foot), (b, -0.276, foot), (b, -0.09, top), (a, -0.09, top), 191
        )
        for u in (a, b - 0.047):
            f.plate(
                (u, -0.283, foot),
                (u + 0.047, -0.283, foot),
                (u + 0.047, -0.092, top),
                (u, -0.092, top),
                AL,
            )
        f.wall((a + b) * 0.5, -0.286, foot - 0.014, b - a, 0.053, WHITE)
    f.wall(x, -0.083, z + h - 0.02, w + 0.082, 0.058, WHITE)
    f.flat(x, -0.094, z - 0.021, w + 0.115, 0.2, WHITE)
    f.wall(x, -0.194, z - 0.069, w + 0.115, 0.048, WHITE)


def rail(f, x, y, z, w, pitch=1.46, fill=True):
    if fill:
        f.wall(x, y + 0.017, z + 0.105, w, 0.783, STEEL)
        f.wall(x, y - 0.006, z + 0.107, w, 0.053, IRON)
        f.wall(x, y - 0.013, z + 0.84, w, 0.054, IRON)
    f.b(x, y, z + 0.96, w, 0.055, 0.051, IRON)
    n = max(1, round(w / pitch))
    for i in range(n + 1):
        a = x + w * (i / n - 0.5)
        f.wall(a, y - 0.024, z, 0.039, 0.96, IRON)
        f.plate(
            (a, y - 0.033, z),
            (a, y + 0.03, z),
            (a, y + 0.03, z + 0.96),
            (a, y - 0.033, z + 0.96),
            IRON,
        )


def gable(f, w, uid, n, name, river):
    h = STEP * n
    special = uid == SULLIVAN
    f.wall(w * 0.5, -0.008, STEP, w, h - STEP, RENDER if special else BUFF)
    if not special:
        # Galleries turn the corner by about a metre. The opposing edge is brick.
        turn = (uid == ANSON) == river
        g = f.at(0 if turn else w - 1.31, 0)
        g.wall(0.655, -0.024, STEP, 1.31, h - STEP, WHITE)
        for level in range(1, n):
            z = level * STEP
            f.wall(w * 0.5, -0.036, z, w, 0.137, WHITE)
            bank(g, 0.655, z + 1.097, 1.23, 1.48, level + uid, 2)
        if uid != WILKINS or river:
            x = w * (0.59 if turn else 0.41)
            f.wall(x, -0.061, STEP, 0.553, h - STEP, WHITE)
            for i in range(1, n):
                f.wall(x, -0.07, i * STEP + 0.096, 0.405, STEP - 0.166, 191)
                f.wall(x, -0.082, i * STEP + 0.91, 0.405, 0.041, AL)
                f.wall(x, -0.083, i * STEP + 2.13, 0.405, 0.04, WHITE)
    else:
        for x in (0.14, w - 0.14):
            f.b(x, -0.035, STEP, 0.115, 0.159, h - STEP, WHITE)
    if river:
        # Fixed black enamel panels at the upper underside of the pilotis.
        label(f, w * 0.725 if uid == ANSON else w * 0.282, STEP + 0.36, name + " HOUSE")
    f.wall(w * 0.5, -0.063, h - 0.14, w, 0.162, WHITE)


def deck(f, a, b, z, d, glass=True):
    w = b - a
    x = 0.5 * (a + b)
    f.b(x, -d * 0.5, z - 0.174, w, d, 0.172, WHITE)
    f.flat(x, -d * 0.5, z, w - 0.09, d - 0.062, SLATE)
    rail(f, x, -d + 0.036, z, w - 0.06, fill=glass)
    for i in (a + 0.03, b - 0.03):
        f.plate(
            (i, -d + 0.04, z + 0.114),
            (i, 0, z + 0.114),
            (i, 0, z + 0.89),
            (i, -d + 0.04, z + 0.89),
            STEEL,
        )
        f.plate(
            (i, -d + 0.04, z + 0.89),
            (i, 0, z + 0.89),
            (i, 0, z + 0.95),
            (i, -d + 0.04, z + 0.95),
            IRON,
        )


def gallery(f, length, uid, n):
    """Continuous gallery, inset doors and corner windows that oversail the columns."""
    special = uid == SULLIVAN
    side = 0 if special else 8.31 if uid == WILKINS else 7.86
    g, b = side, length - side
    count = 6 if special else 5 if uid == WILKINS else 3
    f.wall(length * 0.5, -0.007, STEP, length, STEP * (n - 1), BUFF)
    for i in range(1, n):
        z = i * STEP
        if side:
            for reverse in (0, 1):
                x = side * 0.5 - 0.48 if not reverse else length - side * 0.5 + 0.48
                bank(f, x, z + 1.097, side - 0.95, 1.48, uid + i * 13 + reverse, 9)
                transom = side - 0.445 if not reverse else length - side + 0.445
                bank(f, transom, z + 1.87, 0.868, 0.707, i + reverse, 2, False)
        f.wall(
            length * 0.5, -0.01, z, b - g, STEP - 0.21, SLATE if not special else 185
        )
        deck(f, g, b, z + 0.13, 1.096)
        for j in range(count):
            u = (b - g) / count
            x = g + (j + 0.5) * u
            door = x - u * 0.288
            f.wall(door, -0.048, z + 0.122, 1.02, 2.246, WHITE)
            f.wall(
                door,
                -0.06,
                z + 0.148,
                0.895,
                2.158,
                (WINE, GREEN, BLUE, BLACK)[(uid + j + 3 * i) % 4],
            )
            f.wall(door, -0.074, z + 1.176, 0.768, 1.024, 191)
            bank(f, x + u * 0.113, z + 1.279, u * 0.485, 1.127, 17 * j + i + uid, 4)
    f.b(length * 0.5, -0.54, n * STEP - 0.135, b - g + 0.12, 1.28, 0.13, WHITE)
    for i in (g, b):
        f.b(i, -0.14, STEP, 0.112, 0.345, (n - 1) * STEP, WHITE)


def private(f, length, uid, n):
    """The garden side has narrow, cantilevered bays and wider recessed loggias."""
    long = uid in (WILKINS, SULLIVAN)
    special = uid == SULLIVAN
    count = 6 if long else 4
    step = length / count
    f.wall(length * 0.5, -0.006, STEP, length, STEP * (n - 1), BUFF)
    for j in range(count + 1):
        f.b(j * step, -0.047, STEP, 0.115, 0.126, STEP * (n - 1), WHITE)
    for i in range(1, n):
        z = STEP * i
        f.wall(length * 0.5, -0.077, z, length, 0.162, WHITE)
        for j in range(count):
            a = j * step
            flip = j % 2 == 0 if special else j >= count / 2
            w = step * (0.294 if special else 0.336 if j in (0, count - 1) else 0.237)
            x = a + w / 2 if flip else a + step - w / 2
            l = x - w * 0.5 + 0.066
            r = x + w * 0.5 - 0.066
            u = a + step * 0.5 + (0.5 if flip else -0.5) * w
            k = uid + j * 7 + i * 13
            bank(f, u, z + 1.08, step - w - 0.27, 1.501, k, 7)
            bank(f, x, z + 0.19, w - 0.258, 2.407, k + 12, 3, False)
            f.wall(x, -0.088, z + 1.075, w - 0.29, 0.076, WHITE)
            if special or j not in (0, count - 1):
                deck(f, l, r, z + 0.168, 1.028 if special else 0.755)
            else:
                f.wall(x, -0.171, z + 0.176, w - 0.23, 0.819, BUFF)
                f.flat(x, -0.128, z + 1, w - 0.177, 0.161, WHITE)
                rail(f, x, -0.181, z + 0.154, w - 0.178, 0.97, False)
            if k % 6 == 3 and (special or j not in (0, count - 1)):
                # A few small zinc window boxes on the garden elevation.
                y = -0.935 if special else -0.671
                f.b(x, y, z + 1.033, 0.811, 0.176, 0.158, LEAD)
                for u in (-0.24, 0, 0.24):
                    f.wall(x + u, y - 0.02, z + 1.187, 0.227, 0.158, GREEN)
                    f.plate(
                        (x + u - 0.096, y - 0.118, z + 1.233),
                        (x + u + 0.046, y - 0.118, z + 1.217),
                        (x + u + 0.121, y - 0.019, z + 1.339),
                        (x + u - 0.082, y - 0.019, z + 1.34),
                        48,
                    )


def ground(f, w, l, uid):
    # The retained footway overlaps the mapped lip of Sheraton House.
    # The terrace of pilotis and recessed lobby keep this route open below.
    a = 1.74 if uid == SHERATON else 0.42
    d = l - a - 0.48
    step = d / round(d / 4.55)
    mid = a + d / 2
    f.b(
        w * 0.5,
        mid,
        0.048,
        w - 2.24,
        d,
        STEP - 0.05,
        SLATE if uid == SULLIVAN else PURPLE,
    )
    for i in range(round(d / step) + 1):
        y = a + i * step
        for x in (0.398, w - 0.398):
            f.b(x, y, 0.04, 0.312, 0.308, STEP - 0.041, WHITE)
    for face in (f.at(w - 1.11, a, pi * 0.5), f.at(1.11, l - 0.48, -pi * 0.5)):
        for i in range(round(d / step)):
            bank(face, (i + 0.5) * step, 0.626, step - 0.48, 1.842, uid + i, 4)
        x = 0.5 * d
        face.wall(x, -0.208, 0.09, 3.05, 2.523, IRON)
        for j in (-1, 1):
            face.wall(x + j * 0.55, -0.219, 0.161, 1.03, 2.254, 191)
            face.b(x + j * 0.122, -0.277, 1.01, 0.05, 0.092, 0.603, AL)
        face.b(x, -0.697, 2.619, 4.43, 1.55, 0.115, WHITE)
        face.flat(x, -1.89, 0.095, 4.422, 3.79, 105)
        face.flat(x, -0.669, 0.102, 3.23, 0.836, 110)
        face.flat(x, -0.871, 2.6, 2.17, 0.167, 214)
    f.b(w * 0.5, l * 0.5, STEP - 0.002, w, l, 0.102, WHITE)
    for g in (f.at(0, a), f.at(w, l - 0.48, pi)):
        bank(g, w * 0.5, 0.568, w - 2.675, 1.765, uid, 6)


def housetop(f, w, l, n, uid):
    z = n * STEP
    # Slim overhang, accessible railed edge and barrel-shaped white plant rooms.
    f.b(w * 0.5, l * 0.5, z - 0.14, w + 0.169, l + 0.117, 0.174, WHITE)
    f.flat(w * 0.5, l * 0.5, z + 0.042, w - 0.138, l - 0.11, SLATE)
    for face, span in (
        (f, w),
        (f.at(w, 0, pi * 0.5), l),
        (f.at(w, l, pi), w),
        (f.at(0, l, -pi * 0.5), l),
    ):
        rail(
            face,
            span * 0.5,
            0.168,
            z + 0.039,
            span - 0.411,
            2.3,
            uid != SULLIVAN and span == w,
        )
    for cy in (l * 0.5,) if l < 42 else (l * 0.325, l * 0.677):
        cast = casting(f)
        cast.lathe(
            w * 0.514,
            cy,
            [(z + 0.045, 3.29), (z + 2.16, 3.29), (z + 2.21, 3.37)],
            RENDER,
            26,
        )
        cast.lathe(w * 0.514, cy, [(z + 2.214, 3.4), (z + 2.317, 3.4)], LEAD, 26)
        for t in range(14):
            a = t * tau / 14
            f.wall(
                w * 0.514 + 3.292 * cos(a),
                cy + 3.292 * sin(a),
                z + 0.16,
                0.065,
                1.94,
                CLOUD,
            )
        f.b(w * 0.55, cy + 3.69, z + 0.06, w * 0.46, 1.27, 0.863, AL)
        for i in range(6):
            f.flat(w * 0.55, cy + 3.19 + i * 0.196, z + 0.93, w * 0.394, 0.107, IRON)


def stair(f, a, b, deep, h):
    """Glazed projections match the two separate returns in Wilkins' outline."""
    x = (a + b) * 0.5
    f.b(x, -deep * 0.5, STEP + 0.015, b - a, deep, h - STEP - 0.02, 191)
    f.b(x, -0.28, 0.035, b - a - 0.542, 0.96, STEP - 0.027, 191)
    for post in (a + 0.331, x, b - 0.331):
        f.b(post, -0.836, 0.055, 0.197, 0.197, STEP - 0.056, WHITE)
    f.b(x, -deep * 0.5, STEP - 0.156, b - a + 0.09, deep + 0.09, 0.156, WHITE)
    for i in range(round(h / STEP) - 1):
        z = (i + 1) * STEP
        f.wall(x, -deep - 0.032, z, b - a, 0.144, AL)
        f.wall(x, -deep - 0.015, z + 0.16, b - a - 0.076, 0.893, STEEL)
        f.wall(x, -deep - 0.021, z + 1.036, b - a, 0.06, IRON)
        f.wall(x, -deep - 0.023, z + 2.344, b - a, 0.04, IRON)
        for end in (a - 0.016, b + 0.016):
            f.plate(
                (end, -deep, z),
                (end, 0, z),
                (end, 0, z + 0.16),
                (end, -deep, z + 0.16),
                WHITE,
            )
            f.plate(
                (end, -deep, z + 0.17),
                (end, 0, z + 0.17),
                (end, 0, z + 0.963),
                (end, -deep, z + 0.963),
                STEEL,
            )
    for i in range(7):
        f.b(a + (b - a) * i / 6, -deep - 0.066, STEP, 0.057, 0.1, h - STEP, IRON)
    f.b(x, -deep * 0.5, h + 0.025, b - a + 0.18, deep + 0.2, 0.16, WHITE)


def slab(f, w, l, uid, n, name):
    ground(f, w, l, uid)
    for face, river in ((f, True), (f.at(w, l, pi), False)):
        gable(face, w, uid, n, name, river)
    west = f.at(0, l, -pi * 0.5)
    east = f.at(w, 0, pi * 0.5)
    walk, homes = (west, east) if uid in (SULLIVAN, ANSON) else (east, west)
    gallery(walk, l, uid, n)
    private(homes, l, uid, n)
    if uid == WILKINS:
        stair(walk, 14.72, 23.5, 2.259, n * STEP)
        stair(walk, 34.76, 43.415, 2.173, n * STEP)
    housetop(f, w, l, n, uid)


def terrace(f, w, d, uid):
    """Low three-storey river houses. Paired ribbon glazing and stock-brick fins."""
    n = 10 if uid == PAXTON else 14
    face = w / n
    g = f.at(w, d, pi)
    h = 8.39
    # Continuous flags beneath the garage aprons meet, but do not
    # resurface, the existing raised strips for pedestrian and motor access.
    f.flat(w * 0.5, d + 1.32, 0.091, w + 0.4, 2.682, PAVING)
    f.flat(w * 0.5, -0.697, 0.088, w + 0.216, 1.424, PAVING)
    for j in range(n):
        f.flat((j + 0.5) * face, d + 0.485, 0.098, face - 0.064, 0.912, 111)
        f.flat((j + 0.5) * face, -0.32, 0.099, face - 0.462, 0.606, 106)
    f.flat(w * 0.5, d * 0.5, 0.042, w, d, PURPLE)
    for wallface in (f, g):
        for index in range(n):
            wallface.wall((index + 0.5) * face, 0, 0.042, face, h - 0.043, PURPLE)
    for wallface in (f.at(w, 0, pi * 0.5), f.at(0, d, -pi * 0.5)):
        wallface.wall(d * 0.5, 0, 0.042, d, h - 0.043, PURPLE)
    f.b(w / 2, d * 0.5, h, w + 0.197, d + 0.196, 0.169, WHITE)
    f.flat(w / 2, d * 0.5, h + 0.174, w - 0.212, d - 0.15, LEAD)
    for end in (f.at(w, 0, pi * 0.5), f.at(0, d, -pi * 0.5)):
        end.wall(d * 0.5, -0.012, 0.06, d, h - 0.07, BUFF)
        end.b(0.173, -0.059, 0.055, 0.09, 0.106, h - 0.06, IRON)
        for i in range(2):
            end.wall(d * 0.752, -0.039, 6 + i * 0.5, 0.781, 0.212, IRON)
            for j in range(3):
                end.wall(d * 0.752, -0.047, 6 + i * 0.5 + j * 0.07, 0.781, 0.023, AL)
    for i in range(n):
        x = (i + 0.5) * face
        j = uid + i
        flip = (-1, 1)[i % 2]
        # The white panels above the reception room stop behind the brick fins.
        f.b(x, -0.063, 5.01, face - 0.219, 0.182, 1.766, WHITE)
        f.wall(x, -0.016, 2.743, face - 0.147, 0.232, RENDER)
        for off in (-0.27, 0, 0.27):
            f.wall(x + face * off, -0.165, 5.05, 0.029, 1.684, CLOUD)
        bank(f, x, 6.825, face - 0.339, 1.442, j, 6, False)
        bank(f, x, 3.387, face - 1.036, 1.688, j + 37, 4, i % 4 == 0)
        f.b(x, -0.256, 3.162, face - 0.797, 0.536, 0.145, WHITE)
        if i % 3 != 2:
            rail(f, x, -0.493, 3.317, face - 0.918, 0.25, False)
            f.wall(x, -0.512, 3.452, face - 0.89, 0.042, IRON)
        f.b(x + flip * (face / 2 - 0.282), -0.137, 0.055, 0.204, 0.335, 6.62, BUFF)
        f.wall(x, -0.018, 0.058, face - 0.56, 2.543, IRON)
        bank(f, x, 0.173, face - 0.834, 2.232, j + 21, 4, False)
        f.b(x, -0.201, 2.678, face - 0.212, 0.531, 0.109, WHITE)
        if i < n - 1:
            f.b(x + face * 0.5, -0.271, 0.075, 0.073, 0.094, h - 0.069, LEAD)
        if i % 2 == 0:
            f.b(x + face * 0.5, d * 0.58, h + 0.18, 0.638, 0.592, 0.653, BUFF)
            f.b(x + face * 0.5, d * 0.58, h + 0.839, 0.744, 0.68, 0.089, SLATE)
            for r in (-1, 1):
                casting(f).lathe(
                    x + face * 0.5 + 0.146 * r,
                    d * 0.58,
                    [(h + 0.92, 0.083), (h + 1.145, 0.096)],
                    AL,
                    7,
                )
        # Narrow upper casements and colour on the estate side.
        y = x + flip * 1.616
        g.wall(x, -0.012, 0.063, face - 0.014, h - 0.068, BUFF)
        for z in (2.864, 5.631):
            g.wall(x, -0.027, z, face, 0.103, WHITE)
            bank(g, x - flip * 0.811, z + 0.791, face * 0.618, 1.696, j + round(z), 3)
            bank(g, y, z + 0.735, 1.068, 1.74, j + 8, 2)
            g.wall(y, -0.03, z + 0.089, 1.072, 0.553, 191)
        g.b(x - flip * 0.76, -0.092, 0.121, 3.263, 0.204, 2.455, IRON)
        g.wall(
            x - flip * 0.76,
            -0.203,
            0.16,
            3.11,
            2.244,
            (RENDER, LEAD, WHITE, HONEY)[j % 4],
        )
        for row in range(1, 8):
            g.wall(x - flip * 0.76, -0.212, 0.165 + row * 0.282, 3.104, 0.025, STEEL)
        g.b(y, -0.104, 0.13, 1.39, 0.233, 2.433, RENDER)
        g.wall(y, -0.232, 0.14, 1.051, 2.246, (BLUE, WINE, GREEN, IRON)[j % 4])
        g.wall(y, -0.246, 1.411, 0.868, 0.809, 191)
        g.wall(y, -0.271, 1.021, 0.335, 0.049, AL)
        g.b(y + flip * 0.36, -0.293, 0.912, 0.057, 0.076, 0.325, AL)
        g.b(y, -0.436, 2.555, 1.834, 0.978, 0.119, WHITE)
        g.b(y, -0.323, 0.13, 1.558, 0.703, 0.064, SLATE)
    label(g, w - 1.39, 2.985, "PAXTON TERRACE" if uid == PAXTON else "TELFORD TERRACE")


def buildings():
    plots = {i: p[0] for i, p, *_ in data()["buildings"] if i in EXCLUDE}
    assert len(plots) == 7
    for j, uid in enumerate(PLOTS):
        ring = plots[uid]
        if uid in (RIPLEY, ANSON, WILKINS):
            ring = ring[1:] + ring[:1]
        f, w = elevation(*ring[:2], KEYS[j])
        d = dist(ring[-1], ring[0])
        assert 36 < d < 58 if j < 5 else 8 < d < 10
        if j < 5:
            if uid == SHERATON:
                f = f.at(0, 0.238)
                d -= 0.238
            slab(f, w, d, uid, (10, 11, 10, 11, 11)[j], NAMES[j])
        else:
            terrace(f, w, d, uid)


def line(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return BASE.at(*a, atan2(dy, dx)), hypot(dx, dy)


def wall(a, b):
    f, d = line(a, b)
    f.b(d * 0.5, 0, 0.028, d, 0.295, 0.638, PURPLE)
    f.b(d * 0.5, 0, 0.663, d + 0.03, 0.326, 0.104, HONEY)
    for i in range(1, round(d / 1.38)):
        f.flat(d * i / round(d / 1.38), 0, 0.771, 0.015, 0.327, GRATE)


def bed(x, y, w, d, turn):
    """Irregular kidney-shaped borders in the square south of Wilkins House."""
    f = BASE.at(x, y, turn)
    r = Random(round(x * 10))
    center = (0, 0.03, 0.073)
    crown = []
    for j in range(25):
        t = tau * j / 25
        u = cos(t)
        v = sin(t) - 0.371 * cos(t * 2) + 0.126 * u
        crown.append((u * 0.5 * w, v * 0.5 * d, 0.071))
    for j, p in enumerate(crown):
        tri(f.p(*center), f.p(*crown[j - 1]), f.p(*p), 47, f.k)

        def at(t, z, scale):
            return (t[0] * scale, t[1] * scale, z)

        a, b = crown[j - 1], p
        f.plate(a, b, at(b, 0.479, 1), at(a, 0.479, 1), 48)
        f.plate(
            at(a, 0.479, 1),
            at(b, 0.479, 1),
            at(b, 0.538, 0.878),
            at(a, 0.538, 0.878),
            49,
        )
        f.plate(
            at(a, 0.538, 0.878),
            at(b, 0.538, 0.878),
            at(b, 0.116, 0.833),
            at(a, 0.116, 0.833),
            48,
        )
    for i in range(8):
        u = sin(i * 2.4) * 0.295
        shrub(
            casting(f),
            u * w,
            d * (0.166 * cos(i * 2.4) + 0.132 - 0.634 * u * u),
            1.86,
            1.68,
            r.uniform(0.684, 1.41),
            r,
            (45, 46, 0, 0)[i % 4],
        )


def copse(x, y, dx, dy, n, key):
    rng = Random(key)
    cast = casting(BASE)
    for i in range(n):
        a = (i + 0.5) / n
        shrub(
            cast,
            x + dx * a,
            y + dy * a + rng.uniform(-0.22, 0.22),
            rng.uniform(1.535, 2.711),
            rng.uniform(1.36, 2.06),
            rng.uniform(0.884, 1.727),
            rng,
            rng.choice([0, 0, 0, 45, 46]),
        )


def gardens():
    # Estate side. Preserve both mapped paths in front of Paxton Terrace.
    for a, b in (
        ((-150.1, 423.14), (-126.74, 423.84)),
        ((-122.58, 423.95), (-97, 424.3)),
        ((-96.98, 424.3), (-89.56, 424.32)),
        ((-64, 424.37), (-32.11, 424.2)),
        ((-32.07, 424.2), (5.14, 423.9)),
        ((9.66, 423.81), (46, 422.84)),
        ((46.04, 422.84), (80.91, 421.86)),
        ((85, 421.7), (108.5, 420.972)),
    ):
        wall(a, b)
    # Low tubular rails past the hire docks. Pairs of concrete bollards stand
    # outside each mapped approach. The clear openings remain fully walkable.
    for x, y in ((-124.62, 424.1), (-65.4, 424.1), (7.22, 424.12), (82.86, 422.06)):
        for s in (-1, 1):
            casting(BASE).lathe(
                x + s * 1.529,
                y,
                [(0.047, 0.185), (0.495, 0.166), (0.57, 0.134), (0.626, 0.065)],
                HONEY,
                9,
            )
    rail(BASE, -78.847, 426.78, 0.024, 21.14, 2.3, False)
    for i in range(17):
        x = -88.1 + 1.153 * i
        BASE.b(x, 424.45, 0.047, 0.226, 0.47, 0.582, IRON)
        BASE.b(x, 424.45, 0.626, 0.234, 0.493, 0.161, BLACK)
        BASE.wall(x, 424.197, 0.629, 0.174, 0.064, WINE)
        BASE.b(x, 424.27, 0.762, 0.177, 0.084, 0.127, AL)
    BASE.flat(-78.75, 424.811, 0.072, 21.23, 3.085, 111)
    BASE.b(-89.01, 424.791, 0.05, 0.316, 0.253, 1.871, IRON)
    BASE.wall(-89.01, 424.651, 0.954, 0.264, 0.825, BLUE)
    for x, y, dx, dy, n, rng in (
        (-147.4, 425.8, 19, 0.74, 10, 31),
        (-122.04, 426.06, 31.64, 0.291, 18, 15),
        (-114.7, 432.41, 38.1, 0.214, 16, 16),
        (-89, 428.34, 20.1, 0.024, 11, 11),
        (-63.49, 426.1, 22.4, 0.36, 12, 17),
        (-20.31, 425.82, 24.13, -0.41, 12, 42),
        (10.18, 426.24, 68.3, -2.36, 34, 18),
        (11, 435.05, 67.32, -2.915, 28, 19),
        (86.1, 423.81, 17.63, -0.53, 9, 21),
    ):
        copse(x, y, dx, dy, n, rng)
    bed(-27.03, 435.916, 14.65, 5.93, -0.215)
    bed(-50.538, 455.335, 9.68, 4.646, 0.804)
    # Stock-brick raised borders and low clipped hedges divide the long
    # garden in front of Telford Terrace. Keep the margin before the path.
    for j in range(1, 14):
        x = 5.39 + 5.5 * j
        if j in (2, 6, 9, 13):
            continue
        y = 436.24 - 0.042 * x
        yard = BASE.at(x, y, 0.042 * -1)
        h = (0.69, 0.82, 0.91, 0.73)[j % 4]
        yard.b(0, -3.91, 0.05, 0.29, 5.46, h, 48)
        yard.flat(0, -3.91, h + 0.051, 0.284, 5.44, 49)
        yard.b(0, -1.06, 0.05, 0.264, 0.277, 0.677, PURPLE)
        yard.b(0, -1.048, 0.728, 0.279, 0.291, 0.063, HONEY)
    for x, y in ((-106.53, 471.92), (-92.69, 485.56), (31.7, 475.71), (75.94, 477.35)):
        bed(x, y, 8.021, 3.419, 0.45)
    # Tree spacing and species follow the surviving plane avenue. These
    # locations fill the eastern gap and leave the mapped trunks in place.
    for i, (x, y, h) in enumerate(
        (
            (-142.73, 429.4, 12.94),
            (-10.07, 430.39, 12.23),
            (18.86, 429.86, 14.48),
            (39.7, 429.6, 12.66),
            (56.95, 428.74, 13.75),
            (75.45, 428.1, 12.42),
            (97.53, 426.53, 13.0),
        )
    ):
        seed = KEYS[i]
        scale = h / Random(9912 + seed).uniform(6.5, 12.1)
        plane(*BASE.p(x, y, 0)[:2], seed, scale)


def river():
    # Three successive segments of the surveyed embankment. Preserve its
    # existing vertical wall and waterline, adding stone on the outside only.
    shore = (
        (-153, 397.445),
        (-119.98279, 399.45475),
        (43.28313, 400.60264),
        (117.5, 397.284),
    )
    for left, right in pairwise(shore):
        f, d = line(left, right)
        f.b(d * 0.5, 0.169, -0.21, d, 0.491, 0.396, 114)
        f.b(d * 0.5, 0.162, 0.18, d, 0.534, 0.121, RENDER)
        f.wall(d * 0.5, -0.017, -5.768, d, 5.57, PURPLE)
        f.wall(d * 0.5, -0.031, -5.759, d, 1.71, SILT)
        f.wall(d * 0.5, -0.043, -1.034, d, 0.134, 114)
        # Match the rail splice to every fourth bay, keeping collision
        # triangles short for skimming along the embankment.
        joints = round(d / 10)
        for j in range(joints):
            span = d / joints
            x = (j + 0.5) * span
            f.b(x, 0.137, 0.401, span - 0.003, 0.042, 0.056, IRON)
            f.b(x, 0.137, 1.425, span - 0.003, 0.067, 0.068, BLACK)
            f.b(x, 0.137, 1.242, span - 0.003, 0.042, 0.044, IRON)
        n = round(d / 2.76)
        for j in range(n):
            x = d * j / n
            f.b(x, 0.137, 0.293, 0.086, 0.086, 1.233, IRON)
            f.b(x, 0.137, 0.293, 0.145, 0.142, 0.152, BLACK)
            f.b(x, 0.137, 1.475, 0.122, 0.122, 0.073, BLACK)
            f.flat(x, 0.159, 0.31, 0.021, 0.528, GRATE)
            for i in range(1, 13):
                u = x + i * d / (13 * n)
                f.wall(u, 0.137, 0.432, 0.027, 1.01, IRON)
                f.plate(
                    (u, 0.121, 0.425),
                    (u, 0.154, 0.425),
                    (u, 0.154, 1.445),
                    (u, 0.121, 1.445),
                    IRON,
                )
            if j % 5 == 0:
                f.b(x, -0.123, -5.762, 0.423, 0.232, 5.443, LEAD)
                f.b(x, -0.124, -0.42, 0.478, 0.306, 0.274, 114)
        # Continuous dressed margin behind the ironwork. Stop clear of path.
        f.flat(d * 0.5, 1.978, 0.071, d, 3.106, 105)
    for i, (x, y) in enumerate(
        (
            (-131.83, 401.05),
            (-75.24, 402.55),
            (-38.7, 402.42),
            (3.62, 402.58),
            (55.42, 401.68),
            (91.27, 399.986),
        )
    ):
        seed = KEYS[1 + i]
        plane(
            *BASE.p(x, y, 0)[:2], seed, 10.46 / Random(9912 + seed).uniform(6.5, 12.1)
        )
        BASE.flat(x, y, 0.102, 1.42, 1.476, 111)


def lamp(x, y):
    # The swan neck and shallow circular shade on Grosvenor Road.
    f = BASE.at(x, y)
    rod = casting(f)
    rod.lathe(
        0,
        0,
        [
            (0.041, 0.162),
            (0.146, 0.177),
            (0.197, 0.114),
            (0.286, 0.092),
            (0.675, 0.087),
            (0.729, 0.064),
            (5.971, 0.049),
        ],
        IRON,
        8,
    )
    head = [
        (0, -0.529 + 0.537 * cos(t * pi / 9), 5.948 + 0.832 * sin(t * pi / 9))
        for t in range(10)
    ]
    for a, b in pairwise(head):
        f.bar(a, b, 0.052, IRON)
    rod.lathe(
        0,
        -1.066,
        [(5.724, 0.357), (5.796, 0.352), (5.9, 0.187), (5.926, 0.097), (5.99, 0.08)],
        IRON,
        12,
    )
    rod.lathe(0, -1.066, [(5.607, 0.106), (5.657, 0.239), (5.72, 0.266)], 214, 10)
    for z in (0.81, 0.975):
        rod.lathe(0, 0, [(z, 0.082), (z + 0.054, 0.081)], LEAD, 8)


def bike(f, x, y):
    def mark(a, b):
        g = f.at(x + a[0], y + a[1], atan2(b[1] - a[1], b[0] - a[0]))
        d = dist(a, b)
        g.flat(d * 0.5, 0, 0.144, d + 0.009, 0.038, PAINT)

    for u in (-0.447, 0.447):
        ring = [
            (u + 0.204 * cos(tau * j / 11), 0.204 * sin(tau * j / 11))
            for j in range(11)
        ]
        for j, b in enumerate(ring):
            mark(ring[j - 1], b)
    for a, b in pairwise(
        [(0.1, 0), (-0.447, 0), (-0.17, 0.218), (0.249, 0.251), (0.447, 0)]
    ):
        mark(a, b)
    mark((-0.17, 0.218), (0.1, 0))
    mark((-0.245, 0.229), (-0.122, 0.229))
    mark((0.213, 0.317), (0.323, 0.298))


def road():
    # The trunk shader already has lane dividers, red restrictions and drains.
    # Add the blue cycle strip outside the mapped motor surface.
    for a, b in pairwise(
        (
            (-143.6, 412.375),
            (-123.84, 413.32),
            (-80.1, 414.45),
            (-12.58, 414.52),
            (34.434, 413.995),
        )
    ):
        f, d = line(a, b)
        # Continue beneath the mapped footway to join narrow gaps between
        # separately surveyed lines. Its surface remains above this infill.
        f.flat(d * 0.5, 6.384, 0.092, d, 2.79, 105)
        f.flat(d * 0.5, 4.32, 0.131, d, 1.294, 112)
        f.flat(d * 0.5, 3.645, 0.135, d, 0.085, PAINT)
        for i in range(round(d / 26)):
            bike(f, d * (i + 0.5) / round(d / 26), 4.32)
        for i in range(1, round(d / 9)):
            f.flat(i * d / round(d / 9), 5.113, 0.133, 0.42, 0.187, GRATE)
    for x, y in (
        (-135.9, 422.94),
        (-113.14, 423.51),
        (-86.77, 423.46),
        (-61.85, 423.35),
        (-36.2, 423.32),
        (-9.11, 423.27),
        (17.22, 423.02),
        (43.95, 422.39),
        (66.15, 421.49),
        (92.528, 420.75),
    ):
        lamp(x, y)


def run():
    buildings()
    gardens()
    river()
    road()
