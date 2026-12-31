"""Prima Road 5 and 7–11. The east terrace of Offley Road, 1–19.

The footprint, floor count or roof survey and five existing forecourts
anchor each elevation. No. 5 follows the statutory listing. Individual
doors, bay layouts, back rooms, parapets and gardens are interpretations
of local street photographs. Local minus Y faces out.
"""

from functools import lru_cache
from itertools import pairwise
from math import atan2, cos, dist, pi, sin

import homes
import mapbox_earcut as ear
import numpy as np
import shapely as sh
from district import data, envelope
from fulham import Frame
from mesh import cap, quad, tri
from shrubs import shrub
from stockedge import casting, disc

PRIMA = {
    5: 299851889,
    7: 299851890,
    8: 299851891,
    9: 297010815,
    10: 297010821,
    11: 297010845,
}
OFFLEY = {
    1: 297010824,
    3: 297010822,
    5: 297010818,
    7: 297010843,
    9: 297010839,
    11: 297010830,
    13: 297010835,
    15: 297010826,
    17: 297010827,
    19: 297010823,
}
EXCLUDE = set(PRIMA.values()) | set(OFFLEY.values())
# Retain the five existing front gardens, gate swings, tiled walks and pots.
# Replace the generic projecting hoods and ledges on these plots only.
JOINERY = {OFFLEY[n] for n in (7, 11, 15, 17, 19)}
SLATE, PAVING, SETTS, BASALT = 19, 105, 111, 113
RED, STOCK, STONE, CLAY, BROWN, GLASS, SHADE, PALE, IRON, BLACK = range(196, 206)
DUSK, BRASS, CREAM, BLUE, GOLD, WHITE, WINE, GREEN = (
    207,
    208,
    209,
    185,
    217,
    222,
    223,
    224,
)
CAMERAS = [
    ("Severn House", (-1899.65, -3221.08, 2.1), (-1893.41, -3237.1, 5.18), 51),
    ("The Ionic porch", (-1890.32, -3229.88, 1.79), (-1893.96, -3235.66, 2.91), 57),
    ("Church Row", (-1910, -3215.1, 3.44), (-1898.2, -3232.52, 5.24), 56),
    ("Prima west", (-1927.5, -3214.6, 2.21), (-1934.33, -3230.14, 4.99), 54),
    ("Nine to eleven", (-1918.05, -3224.19, 2.36), (-1931.78, -3229.92, 3.9), 57),
    ("At Offley Road", (-1917.17, -3231.61, 1.88), (-1912, -3240, 3.19), 63),
    ("Along the bays", (-1920.72, -3252.54, 2.15), (-1918.14, -3268.6, 3.34), 58),
    ("Offley entry", (-1927.74, -3269.83, 1.86), (-1921.01, -3271.21, 2.11), 57),
    ("Offley Road", (-1937.8592, -3284.7539, 1.88), (-1935.492, -3291.9493, 2.12), 57),
    ("Raised terraces", (-1942.95, -3283.9, 2.1), (-1931.97, -3287.9, 4.42), 57),
    ("Garden railings", (-1941.87, -3292.26, 1.81), (-1933.7, -3287.54, 1.92), 57),
    ("Across the roofs", (-1951, -3271, 22), (-1928, -3280, 8.41), 49),
]


def drive_masks():
    # Keep both mapped service routes in place. Only take back the edge
    # against each original rear wall. Clear the survey by 90 mm.
    footprints = {
        r[0]: r[1][0] for r in data()["buildings"] if r[0] in (PRIMA[11], OFFLEY[1])
    }
    return {
        route: sh.Polygon(footprints[plot]).buffer(0.09, join_style="mitre")
        for route, plot in ((1112746664, OFFLEY[1]), (1112746665, PRIMA[11]))
    }


def frontage(rec, n, prima):
    ring = rec[1][0]
    j = {9: 0, 10: 0, 11: 5}.get(n, len(ring) - 1) if prima else 0
    a, b = ring[j - 1], ring[j]
    key = (59720 if prima else 59735) + n
    return (
        Frame(
            (a[0] + b[0]) * 0.5,
            (a[1] + b[1]) * 0.5,
            atan2(b[1] - a[1], b[0] - a[0]),
            key,
        ),
        dist(a, b),
        j,
    )


def back(rec, front, f, w):
    # The original rear elevations use the domestic shader. Keep them
    # along with the measured outline, including every short rear return.
    ring = rec[1][0]
    z, m, k, roof, terrace, _ = envelope(rec)
    assert not terrace
    seed = homes.finish(rec, z, m, k)
    for i, b in enumerate(ring):
        if i != front:
            a = ring[i - 1]
            quad((*a, -0.05), (*b, -0.05), (*b, z), (*a, z), homes.WALL, seed)
    cap([[(*p, z) for p in ring]], SLATE, f.k)
    # The pitched roof on the two-storey end property follows its original ridge.
    if roof:
        a, b, c, d, rise = roof
        A, B, C, D = ((*v, z) for v in (a, b, c, d))
        u = (*(0.5 * (np.array(a) + b)), z + rise)
        v = (*(0.5 * (np.array(c) + d)), z + rise)
        quad(A, D, v, u, SLATE, f.k)
        quad(C, B, u, v, SLATE, f.k)
        tri(A, B, u, STOCK, f.k)
        tri(C, D, v, STOCK, f.k)
        f.bar((*fxy(f, u), u[2]), (*fxy(f, v), v[2]), 0.085, SLATE)
    else:
        f.b(0, 0.12, z, w - 0.028, 0.245, 0.173, STOCK)
        f.b(0, 0.12, z + 0.172, w - 0.009, 0.301, 0.074, STONE)
    return z


def fxy(f, q):
    return (np.array(q[:2]) - [f.x, f.y]) @ np.array([[f.c, -f.s], [f.s, f.c]])


def chimney(f, x, z, count=2):
    span = 0.223 * count + 0.136
    f.b(x, 3.36, z - 0.017, 0.457, span, 1.042, STOCK if f.k % 3 else BROWN)
    for height, width in ((0.871, 0.523), (0.978, 0.594)):
        f.b(x, 3.36, z + height, width, span + width - 0.46, 0.119, RED)
    for i in range(count):
        y = 3.36 + 0.226 * (i - (count - 1) * 0.5)
        h = z + 1.085
        top = h + 0.294 + 0.056 * ((f.k + i) % 3)
        casting(f).lathe(
            x,
            y,
            [(h, 0.098), (top - 0.05, 0.069), (top - 0.048, 0.093), (top, 0.093)],
            CLAY,
            8,
        )
        f.flat(x, y, top + 0.002, 0.109, 0.109, SHADE)


def skin(f, lo, hi, z, top, material, holes):
    """Triangulate only the wall around the apertures. Deep reveals expose the returns."""
    rects = [(lo, z, hi, top)]
    for x, b, w, h in holes:
        assert lo < x - w * 0.5 < x + w * 0.5 < hi and z < b < b + h < top
        rects.append((x - w * 0.5, b, x + w * 0.5, b + h))
        corners = [
            (x - w * 0.5, b),
            (x + w * 0.5, b),
            (x + w * 0.5, b + h),
            (x - w * 0.5, b + h),
        ]
        for (a, l), (c, r) in pairwise([*corners, corners[0]]):
            f.plate(
                (a, 0, l),
                (c, 0, r),
                (c, 0.145, r),
                (a, 0.145, l),
                STONE if l == r else material,
            )
    xy = np.array(
        [p for a, b, c, d in rects for p in [(a, b), (c, b), (c, d), (a, d)]], float
    )
    idx = ear.triangulate_float64(
        xy, np.arange(4, len(xy) + 1, 4, dtype="uint32")
    ).reshape(-1, 3)
    for t in idx:
        tri(*(f.p(x, 0, h) for x, h in xy[t]), material, f.k)


def sash(f, x, b, w, h, split=2, deep=0.124, paint=WHITE):
    # Operable halves overlap at the meeting rail. The lower sash faces inwards.
    s = f.at(x, deep)
    s.wall(0, 0.018, b, w, h, SHADE)
    s.wall(
        0, 0.011, b + 0.038, w - 0.074, h - 0.079, DUSK if s.k % 5 in (1, 3) else GLASS
    )
    if (s.k + round(x * 2) + round(b)) % 4 == 0:
        length = 0.145 + 0.057 * ((round(b) + s.k) % 4)
        s.wall(0, 0.005, b + h - length, w - 0.098, length - 0.039, PALE)
        s.wall(0, 0.0, b + h - length, w - 0.074, 0.014, IRON)
    for side in (-1, 1):
        s.b(side * (w * 0.5 - 0.031), -0.008, b, 0.062, 0.069, h, paint)
    for j in (0, 0.47, 0.968):
        s.wall(0, -0.033, b + j * h, w - 0.032, min(0.058, h * 0.032), paint)
    for j in range(1, split):
        s.wall(w * (j / split - 0.5), -0.021, b + 0.03, 0.025, h - 0.06, paint)
    if h > 1.42:
        for z in (0.24, 0.726):
            s.wall(0, -0.019, b + z * h, w - 0.058, 0.021, paint)
    f.b(x, -0.014, b - 0.088, w + 0.175, 0.357, 0.084, PALE)
    f.wall(x, -0.181, b - 0.106, w + 0.112, 0.018, SHADE)


def header(f, x, z, w, arch=False):
    if not arch:
        f.b(x, -0.068, z + 0.014, w + 0.186, 0.161, 0.149, PALE)
        f.b(x, -0.091, z + 0.16, w + 0.264, 0.217, 0.061, WHITE)
        for side in (-1, 1):
            f.b(
                x + side * (w * 0.5 - 0.096),
                -0.123,
                z + 0.018,
                0.105,
                0.074,
                0.097,
                WHITE,
            )
        return
    # Gauged flat arch with radiating joints. Alternating voussoirs keep
    # a legible rhythm without procedural imposts over the glass.
    n = 11 if w > 2 else 7
    for i in range(n):
        a, b = (i + 0.02) / n - 0.5, (i + 0.98) / n - 0.5
        f.plate(
            (x + w * a, -0.019, z),
            (x + w * b, -0.019, z),
            (x + (w + 0.29) * b, -0.019, z + 0.219),
            (x + (w + 0.29) * a, -0.019, z + 0.219),
            BROWN if i % 3 else RED,
        )
    f.b(x, -0.05, z - 0.011, 0.143, 0.106, 0.263, PALE)


def door(f, x, base, paint, number, grand=False):
    g = f.at(x, 0)
    w = 1.26 if grand else 0.966
    h = 2.27 if grand else 2.084
    g.wall(0, 0.136, base, w + 0.103, h + 0.41, SHADE)
    g.b(0, 0.094, base, w, 0.062, h, paint)
    for s in (-1, 1):
        u = s * w * 0.225
        for bottom, high in ((0.153, 0.578), (0.865, 0.441), (1.434, h - 1.568)):
            g.wall(u, 0.061, base + bottom, 0.342 * w, high, BLACK)
            g.b(u, 0.048, base + bottom + 0.023, 0.312 * w, 0.028, high - 0.046, paint)
        g.b(s * (w * 0.5 + 0.052), -0.043, base, 0.087, 0.158, h + 0.403, WHITE)
    g.b(0, -0.045, base + h, w + 0.148, 0.167, 0.075, WHITE)
    g.wall(0, -0.052, base + h + 0.075, w + 0.059, 0.286, GLASS)
    for j in (-1, 0, 1):
        g.wall(w * j * 0.249, -0.066, base + h + 0.074, 0.023, 0.286, WHITE)
    g.b(0, -0.079, base + h + 0.359, w + 0.354, 0.289, 0.086, PALE)
    g.b(0, 0.037, base + 0.744, 0.322, 0.051, 0.073, BRASS)
    g.wall(0, 0.009, base + 0.768, 0.257, 0.016, SHADE)
    disc(g, w * 0.374, 0.014, base + 0.999, 0.051, BRASS, 10)
    g.sign(
        str(number),
        0,
        0.023,
        base + 1.335,
        0.086 * len(str(number)),
        0.081,
        GOLD,
        0.142,
    )
    return w, h


def flight(f, x, z, count, run, retained=False):
    # Land exactly on any existing garden's centre and preserve the tiled path.
    tread = run / count
    rise = (z - 0.103) / count
    for j in range(count):
        y = -(j + 0.5) * tread
        top = z - j * rise
        g = f.at(x, y)
        # For a fitted front garden the inner two stairs sit over the
        # original 24 cm stone doorstep. Its chamfer remains exposed.
        underside = 0.24 if retained and j < 2 else 0.102
        g.b(0, 0, underside, 1.15, tread, top - underside - 0.031, STONE)
        g.b(0, -0.007, top - 0.036, 1.188, tread + 0.019, 0.036, PALE)
    for s in (-1, 1):
        u = x + s * 0.559
        for j in range(count):
            level = z - j * rise
            f.b(u, -(j + 0.5) * tread, level, 0.032, 0.033, 0.857, IRON)
        f.bar(
            (u, -0.5 * tread, z + 0.85),
            (u, -run + 0.5 * tread, z + 0.85 - (count - 1) * rise),
            0.045,
            BLACK,
        )


def return_wall(f, x, from_y, to_y, z, h, m):
    f.plate((x, from_y, z), (x, to_y, z), (x, to_y, z + h), (x, from_y, z + h), m)


def triplet(f, x, z, w, h, deep=0.124):
    centre = w * 0.443
    side = (w - centre) * 0.5
    sash(f, x, z, centre, h, 2, deep)
    for s in (-1, 1):
        u = x + s * (centre + side) * 0.5
        sash(f, u, z, side, h, 1, deep)
        f.b(x + s * centre * 0.5, -0.012, z, 0.074, 0.206, h, PALE)


def canted(f, x, w, base, top, depth, paint):
    points = [
        (-w * 0.5, 0.013),
        (-w * 0.284, -depth),
        (w * 0.284, -depth),
        (w * 0.5, 0.013),
    ]
    for i, (a, b) in enumerate(pairwise(points)):
        u, v = (np.array(a) + b) * 0.5
        q = f.at(x + u, v, atan2(b[1] - a[1], b[0] - a[0]))
        width = dist(a, b)
        q.b(0, 0.053, 0.026, width + 0.023, 0.139, base - 0.024, paint)
        q.b(0, 0.065, base, width + 0.015, 0.156, top - base, SHADE)
        sash(q, 0, base, width - 0.084, top - base, 2 if i == 1 else 1, -0.056)
        for sign in (-1, 1):
            q.b(
                sign * (width * 0.5 - 0.026),
                -0.059,
                base - 0.071,
                0.059,
                0.128,
                top - base + 0.113,
                PALE,
            )
        if i == 1:
            q.wall(0, -0.021, 0.246, width * 0.669, 0.652, SHADE)
            q.wall(0, -0.026, 0.274, width * 0.632, 0.592, DUSK)
            for u in (-0.21, 0, 0.21):
                q.wall(u, -0.031, 0.274, 0.034, 0.592, WHITE)
            q.b(0, -0.044, 0.184, width * 0.71, 0.095, 0.068, PALE)
        q.b(0, -0.026, top, width + 0.048, 0.179, 0.156, PALE)
        q.b(0, -0.052, top + 0.152, width + 0.103, 0.246, 0.07, WHITE)
        q.b(0, -0.073, top + 0.222, width + 0.125, 0.297, 0.03, SLATE)
    topfaces = [f.p(x + u, v, top + 0.251) for u, v in points]
    quad(*topfaces, SLATE, f.k)


def pipe(f, x, z):
    f.b(x, -0.073, 0.161, 0.073, 0.088, z - 0.226, IRON)
    f.b(x, -0.107, 0.106, 0.094, 0.136, 0.114, BLACK)
    for j in range(1, round(z / 1.7)):
        f.b(x, -0.066, 1.66 * j, 0.112, 0.135, 0.048, BLACK)
    f.b(x, -0.092, z - 0.407, 0.202, 0.182, 0.204, IRON)


def street_house(f, w, z, n, prima):
    existing = not prima and OFFLEY[n] in JOINERY
    between = bool(prima and n in (9, 10, 11))
    high = bool(prima and n == 7)
    low = bool(prima and n == 8)
    left = existing or (n in (7, 8, 10) if prima else n in (3, 9, 13))
    door_x = w * (-0.25 if left else 0.25)
    bay_x = -door_x * (0.879 if existing else 0.869)
    colour = (WINE, BLACK, BLUE, GREEN, BLACK, BLUE)[
        ((2 * n + 1) if prima else n // 2) % 6
    ]
    light = bool(prima and n in (8, 10))
    texture = STOCK if n not in (3, 13, 17) or prima else BROWN
    base = 0.718 if between or low else 1.004 if high else 0.834
    split = 3.73 if between or low else 4.13 if high else 3.866
    canted_ground = not prima or n in (7, 10)
    openings = [(door_x, base, 1.069, 2.494)]
    if not canted_ground:
        openings.append((bay_x, base + 0.465, 1.554, 1.921))
    skin(f, -w / 2, w / 2, -0.05, split, PALE if prima else texture, openings)
    upper = []
    levels = 1 if low else 2
    for j in range(levels):
        step = (z - 0.341 - split) / levels
        base_sash = split + step * j + 0.291
        height = step * (0.622 if j == 0 else 0.548)
        for x in (-w * 0.247, w * 0.247):
            span = 1.249 if prima else 1.09
            upper.append((x, base_sash, span, height))
            sash(
                f,
                x,
                base_sash,
                span,
                height,
                3 if between else 2,
                paint=CREAM if light else WHITE,
            )
            header(f, x, base_sash + height, span, between or n in (3, 9, 17))
    skin(f, -w * 0.5, w * 0.5, split, z, texture, upper)
    if canted_ground:
        canted(
            f,
            bay_x,
            w * (0.379 if existing else 0.443),
            base + 0.432,
            split - 0.371,
            0.537 if existing else 0.621 if n in (1, 7) else 0.742,
            STONE if n % 4 == 1 else STOCK,
        )
    else:
        sash(f, bay_x, base + 0.465, 1.554, 1.921, 3)
        header(f, bay_x, base + 2.386, 1.554)
    door(f, door_x, base, colour, n)
    if not prima:
        for s in (-1, 1):
            u = door_x + s * 0.642
            f.b(u, -0.131, base, 0.107, 0.242, 2.612, PALE)
            f.b(u, -0.154, base + 2.447, 0.156, 0.304, 0.167, WHITE)
        f.b(door_x, -0.204, base + 2.609, 1.564, 0.467, 0.132, PALE)
        f.b(door_x, -0.217, base + 2.735, 1.63, 0.518, 0.054, WHITE)
    flight(
        f,
        door_x,
        base,
        5 if high else 4,
        1.154 if existing else 1.179 if high else 1.087,
        existing,
    )
    for h, d, t, paint in (
        (split - 0.137, 0.099, 0.132, PALE),
        (split - 0.022, 0.155, 0.066, WHITE),
        (z - 0.37, 0.095, 0.199, PALE),
        (z - 0.173, 0.193, 0.083, STONE),
        (z - 0.088, 0.224, 0.087, WHITE),
    ):
        f.b(0, -d * 0.468, h, w - 0.008, d, t, paint)
    if n in (3, 7, 9, 11, 15, 19):
        for i in range(12):
            f.b(
                w * ((i + 0.5) / 12 - 0.5),
                -0.125,
                z - 0.277,
                0.124,
                0.102,
                0.103,
                WHITE,
            )
    pipe(f, (w * 0.5 - 0.128) * (-1 if existing or not left else 1), z)
    if not low:
        chimney(
            f, (w * 0.5 - 0.391) * (1 if left else -1), z, 3 if n in (7, 13, 15) else 2
        )
    if not existing:
        depth = (
            {7: 4.747, 8: 4.373, 9: 4.659, 10: 4.699, 11: 4.55}
            if prima
            else {1: 2.62, 3: 2.585, 5: 2.195, 9: 2.824, 13: 3.419}
        )[n]
        garden(f, w, door_x, depth, n, prima)


def railing(f, a, b, h=1.08):
    if b - a < 0.27:
        return
    w = b - a
    f.b((a + b) * 0.5, 0, 0.023, w, 0.169, 0.294, STOCK)
    f.b((a + b) * 0.5, 0, 0.317, w, 0.198, 0.059, STONE)
    for z in (0.47, h - 0.086):
        f.b((a + b) * 0.5, 0, z, w, 0.043, 0.043, BLACK)
    for x in (a + 0.055, b - 0.055):
        f.b(x, 0, 0.049, 0.093, 0.094, h - 0.013, IRON)
        f.b(x, 0, h + 0.023, 0.134, 0.124, 0.045, BLACK)
    count = round(w / 0.137)
    for i in range(1, count):
        x = a + w * i / count
        f.wall(x, 0, 0.358, 0.027, h - 0.359, BLACK)
        f.plate(
            (x, -0.013, 0.358), (x, 0.013, 0.358), (x, 0.013, h), (x, -0.013, h), BLACK
        )
        tri(
            f.p(x - 0.034, 0, h - 0.015),
            f.p(x + 0.034, 0, h - 0.015),
            f.p(x, 0, h + 0.064),
            IRON,
            f.k,
        )


@lru_cache(maxsize=2)
def pavement(uid):
    # Match the mitred outer edge used by district.ribbon on these minor streets.
    pts, w = next((r[1], r[2]) for r in data()["roads"] if r[0] == uid)
    return sh.LineString(pts).buffer(w + 1.41, join_style="mitre")


def link(f, x, d, uid, half=0.583):
    # Width varies along the curve, so project each side of the tiled
    # approach separately. Tuck its end below the first public flags.
    sides = []
    for u in (x - half, x + half):
        start = f.p(u, 0, 0)[:2]
        ray = sh.LineString([start, f.p(u, -16, 0)[:2]])
        reach = sh.Point(start).distance(ray.intersection(pavement(uid)))
        assert d - 0.23 < reach < d + 1.3
        sides.append([(u, -d, 0.094), (u, -reach - 0.104, 0.094)])
    f.plate(*sides[0], *sides[1][::-1], PAVING)


def garden(f, w, x, d, n, prima):
    # Clip the terminal plots before the private drives at both ends.
    u = -w * 0.5 + 0.161
    v = w * 0.5 - 0.161
    if prima and n == 8:
        v = 1.221
    if prima and n == 11:
        v = 1.308
    if not prima and n == 1:
        u = -0.847
    g = f.at(0, -d)
    if prima and n == 9:
        u = -1.779
    if not prima and n == 3:
        v = 1.989
    link(f, x, d, 5001040 if prima else 5001041)
    railing(g, u, x - 0.676)
    railing(g, x + 0.676, v)
    f.flat(x, -0.5 * (d + 0.91), 0.097, 1.166, d - 0.91 + 0.304, PAVING)
    for s in (-1, 1):
        f.flat(x + 0.539 * s, -0.5 * (d + 0.91), 0.103, 0.075, d - 0.91 + 0.304, BASALT)
    # A tiled border and an open walk to the street.
    for j in range(round((d - 0.98) / 0.314)):
        f.flat(x, -1.086 - j * 0.314, 0.098, 1.002, 0.017, BASALT)
    centre = -1.17 if x > 0 else 1.17
    if not prima and n == 1:
        centre = -0.174
    if prima and n == 8:
        centre = 0.384
    if centre < u + 0.266 or centre > v - 0.266:
        return
    span = min(1.86, 2 * min(centre - u, v - centre))
    f.flat(centre, -d + 0.504, 0.058, span, 0.732, 47)
    for s in (-1, 1):
        shrub(
            f,
            centre + s * 0.205 * span,
            -d + 0.514,
            0.059,
            0.5 * span,
            0.629,
            0.563 + 0.089 * ((n + s) % 4),
        )


def ionic(f, x, z):
    """Moulded stone foot, fluted shaft and two opposed volutes."""
    g = f.at(x, -1.362)
    c = casting(g)
    c.lathe(
        0,
        0,
        [
            (z, 0.201),
            (z + 0.118, 0.201),
            (z + 0.144, 0.171),
            (z + 0.187, 0.193),
            (z + 0.222, 0.158),
            (z + 0.294, 0.148),
            (z + 2.584, 0.123),
            (z + 2.617, 0.144),
            (z + 2.698, 0.164),
        ],
        PALE,
        16,
    )
    for j in range(12):
        a = j * pi / 6
        g.at(0, 0, a).plate(
            (-0.009, -0.148, z + 0.302),
            (0.009, -0.148, z + 0.302),
            (0.008, -0.124, z + 2.554),
            (-0.008, -0.124, z + 2.554),
            STONE,
        )
    g.b(0, 0, z + 2.711, 0.423, 0.394, 0.066, WHITE)
    g.b(0, 0, z + 2.769, 0.459, 0.428, 0.06, PALE)
    for s in (-1, 1):
        disc(g, s * 0.141, -0.179, z + 2.659, 0.09, STONE, 14)
        disc(g, s * 0.141, -0.184, z + 2.659, 0.069, WHITE, 14)
        disc(g, s * 0.141, -0.19, z + 2.659, 0.023, STONE, 12)
        g.b(s * 0.149, -0.007, z + 2.623, 0.115, 0.316, 0.088, PALE)


def porch(g, z):
    # The projected porch shelters the centre opening. Both front posts
    # stand on the platform, flanked by shallow pilaster returns.
    g.b(0, -0.801, 0.033, 2.716, 1.694, z - 0.116, STONE)
    g.b(0, -0.819, z - 0.085, 2.817, 1.774, 0.084, PALE)
    for s in (-1, 1):
        ionic(g, s * 0.991, z)
        g.b(s * 1.002, -0.102, z, 0.301, 0.214, 2.801, PALE)
        for level in (0.094, 2.638):
            g.b(s * 1.002, -0.148, z + level, 0.407, 0.338, 0.133, WHITE)
    for top, w, d, h, m in (
        (2.801, 2.64, 1.622, 0.121, PALE),
        (2.916, 2.568, 1.59, 0.244, STONE),
        (3.149, 2.698, 1.712, 0.089, WHITE),
        (3.238, 2.821, 1.824, 0.066, PALE),
        (3.301, 2.83, 1.831, 0.044, SLATE),
    ):
        g.b(0, -d * 0.5, z + top, w, d, h, m)
    # A fan of five raised leaves in each repeat of the anthemion frieze.
    for x in np.linspace(-1.135, 1.135, 11):
        for a in (-0.94, -0.45, 0, 0.45, 0.94):
            b = z + 2.964
            r = 0.157 - 0.03 * abs(a)
            tri(
                g.p(x, -1.635, b),
                g.p(x + sin(a - 0.187) * r, -1.596, b + cos(a - 0.187) * r),
                g.p(x + sin(a + 0.187) * r, -1.596, b + cos(a + 0.187) * r),
                WHITE,
                g.k,
            )
    flight(g.at(0, -1.638), 0, z, 5, 1.371)


def severn(f, w, z):
    """No. 5, formerly Severn House. Historic England listing 1122617."""
    recess = 0.28
    centre = 1.681
    mid = f.at(0, recess)
    # Deep central reveal, three bays. Side bays take three sash frames.
    for s in (-1, 0, 1):
        x = s * 3.991
        g = f if s else mid
        bounds = (
            (centre, w * 0.5)
            if s > 0
            else (-w * 0.5, -centre)
            if s < 0
            else (-centre, centre)
        )
        width = 2.809 if s else 1.324
        ground = (
            [(x, 0.969, 1.363, 2.683)]
            if not s
            else [(x, 0.177, 2.298, 0.663), (x, 1.416, width, 2.087)]
        )
        upper = [(x, 4.455, width, 2.082), (x, 7.437, width, 1.637)]
        skin(g, *bounds, -0.05, 4.367, PALE, ground)
        skin(g, *bounds, 4.367, z, STOCK, upper)
        a, b = bounds
        if s:
            return_wall(f, centre * s, 0, recess, -0.05, z + 0.05, STONE)
            triplet(g, x, 1.416, width, 2.087)
            sash(g, x, 0.177, 2.298, 0.663, 5)
            header(g, x, 3.503, width)
            # Relief on the key stones, with a darker eye line.
            g.b(x, -0.151, 3.436, 0.194, 0.109, 0.338, STONE)
            g.b(x, -0.201, 3.472, 0.132, 0.053, 0.212, PALE)
            for side in (-1, 1):
                g.wall(x + side * 0.034, -0.232, 3.582, 0.033, 0.025, SHADE)
            g.b(x, -0.235, 3.511, 0.031, 0.029, 0.067, STONE)
        else:
            door(g, 0, 0.969, BLACK, 5, True)
        for _, base, span, height in upper:
            if s:
                triplet(g, x, base, span, height)
            else:
                sash(g, x, base, span, height, 3)
            header(g, x, base + height, span, True)
        # The ground storey is rusticated. Stop every joint at its opening.
        for level in np.arange(0.265, 4.263, 0.262):
            left, right = a, b
            for hole_x, base, width, height in ground:
                if base <= level <= base + height:
                    u = hole_x - width * 0.5
                    g.wall((u + a) * 0.5, -0.008, level, u - a, 0.017, STONE)
                    left = hole_x + width * 0.5
            g.wall((left + right) * 0.5, -0.008, level, right - left, 0.017, STONE)
        for height, depth, rise, m in (
            (4.181, 0.097, 0.091, WHITE),
            (4.266, 0.188, 0.099, PALE),
            (9.53, 0.058, 0.301, PALE),
            (9.826, 0.137, 0.071, WHITE),
            (9.89, 0.224, 0.107, STONE),
            (9.997, 0.278, 0.077, WHITE),
            (10.069, 0.084, 0.531, PALE),
            (10.581, 0.153, 0.086, WHITE),
        ):
            g.b((a + b) * 0.5, -depth * 0.471, height, b - a - 0.007, depth, rise, m)
    porch(mid, 0.969)
    link(f, 0, 10.147, 5001040, 0.747)
    for s in (-1, 1):
        pipe(f, s * (w / 2 - 0.137), z)
        chimney(f, s * (w / 2 - 0.53), z, 3)
        # Side walls project towards Prima Road. Short rendered piers
        # interrupt the stock wall without closing the carriage entrance.
        g = f.at(s * (w / 2 - 0.164), 0)
        g.b(0, -4.523, 0.023, 0.231, 9.062, 1.232, STOCK)
        g.b(0, -4.523, 1.254, 0.286, 9.062, 0.107, PALE)
        for d in (1.441, 4.511, 8.955):
            g.b(0, -d, 0.034, 0.336, 0.346, 1.52, STONE)
            g.b(0, -d, 1.541, 0.405, 0.424, 0.114, WHITE)
    f.flat(0, -5.112, 0.088, w - 0.434, 10.223, SETTS)
    for s in (-1, 1):
        f.flat(s * 0.666, -5.9, 0.096, 0.106, 8.629, BASALT)
        f.flat(s * 4.608, -5.039, 0.093, 2.443, 8.763, 47)
        for i in range(6):
            shrub(
                f,
                s * 4.861,
                -1.344 - i * 1.364,
                0.095,
                1.074,
                1.282,
                0.631 + 0.149 * ((i + s) % 3),
            )


def run():
    rows = {r[0]: r for r in data()["buildings"] if r[0] in EXCLUDE}
    assert len(rows) == len(EXCLUDE)
    for prima, group in ((True, PRIMA), (False, OFFLEY)):
        for n, uid in group.items():
            rec = rows[uid]
            f, w, j = frontage(rec, n, prima)
            z = back(rec, j, f, w)
            if prima and n == 5:
                severn(f, w, z)
            else:
                street_house(f, w, z, n, prima)
