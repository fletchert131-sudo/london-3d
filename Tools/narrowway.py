"""The convex terrace at 406–422 Mare Street. Historic England 1265636.

Shop returns follow the nine original plots. Above them a continuous cornice
steps around the bend, with the higher mansard reserved for the Crown.
"""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin
from random import Random

import shapely as sh
from buckley import sash, stack
from fulham import Frame
from mesh import cap, shell, tri
from stockedge import casting, disc, pane

WAYS = (
    372808116,
    372808117,
    372808118,
    372808119,
    372808120,
    372807682,
    372808122,
    372808124,
    372808123,
)
EXCLUDE = set(WAYS)
STOCK, ASHLAR, CLAY, BROWN, WINDOW, BLACK, IVORY, IRON, SLATE = range(197, 206)
PALE, AMBER, OAK, CHALK, FIR, SILL, COPING, DARK, LAMP = range(206, 215)
BLUE, TEAL, GOLD = 215, 216, 217
LEAD, WHITE, WINE, GREEN, RED, STEEL = 221, 222, 223, 224, 226, 227
NAVY, BRASS, TAR, SETTS = 185, 186, 19, 111
# Offset from the mapped chord. The Crown and 420 both clip a footway
# if traced literally at ground level.
SHOPS = {
    406: (0.45, "HOXTON FRUIT", GREEN, WHITE),
    408: (0.29, "ROYAL CASINO SLOTS", WINE, GOLD),
    410: (0.33, "KINGS", RED, WHITE),
    412: (0.30, "T4", TEAL, WHITE),
    414: (0.37, "414", FIR, IVORY),
    416: (0.73, "HALF CROWN", NAVY, CHALK),
    418: (0.99, "THE CROWN", BLACK, GOLD),
    420: (0.83, "ANCHOR CENTRE", NAVY, IVORY),
    422: (0.48, "MARINA CAFE", IVORY, WINE),
}
FRONT = 2.12
BACK = 10.36


def lots():
    from district import data

    rings = {i: r[0] for i, r, *_ in data()["buildings"] if i in EXCLUDE}
    ends = [rings[i][0] for i in WAYS] + [rings[WAYS[-1]][3]]
    for j, i in enumerate(WAYS):
        a, b = ends[j + 1], ends[j]
        f = Frame(*a, atan2(b[1] - a[1], b[0] - a[0]), 59860 + j)

        def local(r, a=a, f=f):
            return sh.Polygon(
                [
                    (
                        (x - a[0]) * f.c + (y - a[1]) * f.s,
                        (y - a[1]) * f.c - (x - a[0]) * f.s,
                    )
                    for x, y in r
                ]
            )

        plot = local(rings[i])
        if j == 4:
            plot = plot.difference(local(rings[WAYS[5]]))
        yield 406 + j * 2, f, plot


def edges(p, d):
    l, _, r, _ = p.intersection(sh.LineString([(-12, d), (14, d)])).bounds
    return l, r


def outline(f, p, z):
    return [f.p(x, y, z) for x, y in p.exterior.coords[:-1]]


def block(f, p, z, h, m, roof=None):
    top = outline(f, p, h)
    shell(outline(f, p, z), top, m, f.k)
    if roof is not None:
        cap([top], roof, f.k)


def cornice(f, w, n):
    for z, d, h, m in (
        (3.69, 0.19, 0.11, IVORY),
        (3.79, 0.14, 0.135, ASHLAR),
        (9.61, 0.21, 0.082, IVORY),
        (9.69, 0.158, 0.24, IVORY),
        (10.015, 0.33, 0.16, CHALK),
        (10.15, 0.384, 0.068, IVORY),
        (10.215, 0.092, 0.28, ASHLAR),
        (10.49, 0.147, 0.066, COPING),
    ):
        f.b(w / 2, -d * 0.44, z, w + 0.02, d, h, m)
    count = round(w / 0.305)
    for i in range(count):
        f.b((i + 0.5) * w / count, -0.113, 9.906, 0.132, 0.247, 0.15, IVORY)
    for x in (0.276, w - 0.372) if n == 406 else (0.283,):
        f.b(x, -0.073, 3.84, 0.377, 0.2, 5.89, IVORY)
        for z, d, h in (
            (3.794, 0.235, 0.168),
            (3.961, 0.215, 0.075),
            (9.361, 0.207, 0.08),
            (9.445, 0.252, 0.16),
            (9.573, 0.304, 0.084),
        ):
            f.b(x, -d * 0.4, z, 0.31 + d, d, h, CHALK)
    pipe = w - (0.779 if n == 406 else 0.105)
    f.b(pipe, -0.116, 3.69, 0.069, 0.091, 5.948, IRON)
    for z in (4.31, 5.9, 7.54, 9.12):
        f.b(pipe, -0.124, z, 0.131, 0.116, 0.044, LEAD)


def upstairs(f, w, n):
    cornice(f, w, n)
    for j, x in enumerate([w * 0.508] if n in (410, 414) else [w * 0.288, w * 0.744]):
        g = f.at(x, 0, index=10 if j else 0)
        sash(g, 0, 4.37, 1.899, True)
        sash(g, 0, 7.486, 1.61, False)
        if n in (410, 414):
            pts = [(-0.78, -0.157, 6.50), (0, -0.157, 6.88), (0.78, -0.157, 6.50)]
            tri(*(g.p(*p) for p in pts), ASHLAR, g.k)
            for p in (pts[0], pts[2]):
                g.bar(pts[1], p, 0.096, IVORY)
        for z in (9.22,) if n in (410, 414) else (6.475, 9.22):
            # Splayed rubbing-brick heads
            for i in range(-4, 5):
                x0 = i * 0.134
                x1 = x0 * 1.15
                g.plate(
                    (x0 - 0.062, -0.008, z),
                    (x0 + 0.062, -0.008, z),
                    (x1 + 0.07, -0.008, z + 0.169),
                    (x1 - 0.07, -0.008, z + 0.169),
                    BROWN if i else ASHLAR,
                )


def roof(f, p, n):
    pub = n == 418
    apex = 12.755 if pub else 11.926
    levels = (
        [
            (FRONT, 10.366),
            (3.098, 12.456),
            (6.064, apex),
            (9.44, 12.456),
            (BACK, 10.356),
        ]
        if pub
        else [(FRONT, 10.36), (5.927, apex), (BACK, 10.36)]
    )
    sections = []
    for depth, z in levels:
        l, r = edges(p, depth)
        sections.append(((l, depth, z), (r, depth, z)))
    for (a, b), (c, d) in pairwise(sections):
        f.plate(a, b, d, c, TAR)
        for u, v in ((a, c), (b, d)):
            f.plate((*u[:2], 10.28), (*v[:2], 10.28), v, u, STOCK)
        f.bar(a, c, 0.094, LEAD)
    f.bar(*sections[len(sections) // 2], 0.122, LEAD)
    l, r = edges(p, 2.48)
    for s in (0.289, 0.732) if pub or n in (406, 408, 416, 422) else (0.5,):
        x = l + s * (r - l)
        z = 11.164 if pub else 10.587
        h = 1.11 if pub else 0.895
        depth = 1.06 if pub else 3.16
        g = f.at(x, 2.474, index=10)
        g.b(0, depth / 2, z - 0.159, 1.475, depth, h + 0.295, SLATE)
        g.b(0, depth / 2 - 0.058, z + h + 0.065, 1.595, depth + 0.175, 0.107, LEAD)
        g.b(0, -0.05, z - 0.061, 1.393, 0.157, 0.085, IVORY)
        pane(g, 0, z, 1.162, h, IVORY)
        g.b(0, -0.08, z + 0.035, 0.04, 0.064, h - 0.07, IVORY)
        g.b(0, -0.072, z + h * 0.465, 1.157, 0.079, 0.047, IVORY)
    y = 6.217 if n % 4 else 7.233
    stack(f, edges(p, y)[0] + 0.388, y, 10.298, 3.16 if pub else 2.39 + (n % 3) * 0.197)


def returns(f, rear, n):
    # Simpler timber frames to the yard, an eaves gutter and a downpipe.
    left, right = edges(rear, BACK)
    g = f.at(right, BACK, pi)
    width = right - left
    g.b(width / 2, -0.052, 10.208, width - 0.18, 0.112, 0.114, IRON)
    g.b(width - 0.238, -0.082, 3.732, 0.084, 0.097, 6.542, IRON)
    for u in (0.312, 0.694) if width > 5.6 else (0.497,):
        x = u * width
        for z, h in ((4.55, 1.628), (7.54, 1.457)):
            pane(g, x, z, 0.928, h, IVORY, split=0)
            g.b(x, -0.076, z + 0.496 * h, 0.937, 0.066, 0.055, IVORY)
            g.wall(x, -0.091, z + 0.057, 0.029, h - 0.111, IVORY)
            g.b(x, -0.061, z + h, 1.196, 0.135, 0.096, ASHLAR)
    # Shallow rooflights on the longer shop wings. Keep all the upstands
    # inside the irregular returns and clear of the party-wall copings.
    if rear.bounds[3] - BACK < 6.5:
        return
    y = BACK + 0.473 * (rear.bounds[3] - BACK)
    a, b = edges(rear, y)
    x = a + (0.4 if n % 4 else 0.57) * (b - a)
    if not rear.contains(sh.box(x - 0.86, y - 1.19, x + 0.86, y + 1.19)):
        return
    f.b(x, y, 3.666, 1.344, 1.986, 0.191, LEAD)
    for side in (-1, 1):
        u = x + side * 0.582
        f.plate(
            (u, y - 0.886, 3.86),
            (u, y + 0.886, 3.86),
            (x, y + 0.886, 4.083),
            (x, y - 0.886, 4.083),
            WINDOW,
        )
        for j in range(-2, 3):
            v = y + 0.443 * j
            f.bar((u, v, 3.865), (x, v, 4.089), 0.036, LEAD)
        v = y + 0.886 * side
        tri(
            f.p(x - 0.582, v, 3.858),
            f.p(x + 0.582, v, 3.858),
            f.p(x, v, 4.087),
            IRON,
            f.k,
        )
    f.b(x, y, 4.068, 0.072, 1.837, 0.054, LEAD)


def envelope(f, p, n):
    front = SHOPS[n][0]
    l, r = edges(p, FRONT)
    lower = p.intersection(sh.box(-12, FRONT, 14, 40))
    upper = lower.intersection(sh.box(-12, 0, 14, BACK))
    block(f, lower, 0.01, 3.688, BROWN, TAR)
    block(f, upper, 3.681, 10.369, STOCK)
    upstairs(f.at(l, FRONT), r - l, n)
    roof(f, p, n)
    # Keep each rear wing and turn the downstand parapets back to the main roof.
    rear = lower.intersection(sh.box(-12, BACK, 14, 40))
    returns(f, rear, n)
    for a, b in pairwise(rear.buffer(-0.077, join_style="mitre").exterior.coords):
        if dist(a, b) > 0.15:
            f.bar((*a, 3.732), (*b, 3.732), 0.136, LEAD)
    a, b = edges(p, front)
    q = sh.Polygon([(a, front), (b, front), (r, FRONT), (l, FRONT)])
    block(f, q, 2.762, 3.695, SLATE, LEAD)
    block(f, q, 0.052, 0.148, ASHLAR, COPING)
    for s, t in ((a, l), (b, r)):
        f.plate(
            (s, front, 0.147),
            (t, FRONT, 0.147),
            (t, FRONT, 2.791),
            (s, front, 2.791),
            ASHLAR,
        )
    f.wall((l + r) / 2, FRONT - 0.012, 0.144, r - l, 2.632, BLACK)
    # Window frames stop short of skew party walls.
    x = max(a, l) + 0.051
    w = min(b, r) - 0.051 - x
    for u, v in ((a, x), (x + w, b)):
        f.b((u + v) / 2, front + 0.039, 0.128, v - u, 0.085, 2.673, IVORY)
    return f.at(x, front), w, FRONT - front


def fascia(f, w, n):
    _, name, m, ink = SHOPS[n]
    centre = w / 2
    f.b(centre, 0.018, 2.756, w, 0.226, 0.879, m)
    for z, d, h, finish in (
        (2.746, 0.283, 0.082, m),
        (2.818, 0.268, 0.027, ink),
        (3.512, 0.219, 0.033, ink),
        (3.555, 0.246, 0.08, m),
        (3.628, 0.339, 0.047, BRASS if n in (416, 418) else IVORY),
        (3.675, 0.377, 0.059, LEAD),
    ):
        f.b(centre, -0.007, z, w + 0.036, d, h, finish)
    if n == 418:
        f.sign("PUB", w * 0.152, -0.109, 3.05, 1.18, 0.23, IVORY)
        f.sign("GUESTHOUSE", w * 0.782, -0.109, 3.05, 2.346, 0.23, IVORY)
        f.sign("418", centre, -0.117, 3.036, 0.676, 0.264, GOLD)
    elif n == 410:
        f.sign(name, centre, -0.112, 3.104, 2.637, 0.33, ink)
        f.sign("MEAT   GROCERIES", centre, -0.119, 2.903, 3.181, 0.106, ink)
    elif n == 412:
        disc(f, centre - 1.034, -0.108, 3.18, 0.296, WHITE, 24)
        f.sign(name, centre - 1.034, -0.119, 3.047, 0.375, 0.266, m)
        f.sign("TEA FOR U", centre + 0.44, -0.112, 3.061, 1.944, 0.232, WHITE)
    else:
        f.sign(
            name, centre, -0.11, 2.997, min(len(name) * 0.423, w - 0.963), 0.353, ink
        )
    if n != 418:
        for s in (0.103, w - 0.103):
            for z, h, d, width, mat in (
                (0.151, 0.302, 0.238, 0.253, ASHLAR),
                (0.432, 2.129, 0.199, 0.183, m),
                (2.496, 0.13, 0.24, 0.244, m),
                (2.626, 0.125, 0.295, 0.302, m),
                (2.786, 0.611, 0.302, 0.236, m),
                (3.386, 0.114, 0.342, 0.278, m),
            ):
                f.b(s, -0.023, z, width, d, h, mat)
            f.wall(s, -0.13, 0.539, 0.092, 1.864, ink if n != 408 else BLACK)
            disc(f, s, -0.187, 3.148, 0.058, BRASS, 10)
    for x in (0.398, w - 0.398):
        f.flat(x, 0.141, 2.745, 0.178, 0.183, LAMP)


def threshold(f, w, d):
    # Channel drain and slotted brass matwell inside the shop line.
    f.b(w / 2, d / 2, 0.144, w - 0.028, d, 0.025, ASHLAR)
    f.flat(w / 2, 0.095, 0.174, w - 0.092, 0.103, SLATE)
    for j in range(13):
        f.flat(w * (0.089 + j * 0.0686), 0.09, 0.179, 0.022, 0.081, STEEL)
    f.flat(w / 2, d * 0.631, 0.177, w - 0.225, d * 0.527, IRON)
    for i in range(5):
        f.flat(w / 2, d * (0.434 + i * 0.097), 0.18, w - 0.23, 0.018, BRASS)


def door(f, w, d, m, n=None):
    threshold(f, w, d)
    g = f.at(w / 2, d)
    g.b(0, 0.033, 0.147, w, 0.086, 2.604, m)
    g.wall(0, -0.021, 0.493, w - 0.135, 1.663, AMBER)
    g.wall(0, -0.021, 2.237, w - 0.135, 0.422, WINDOW)
    g.wall(0, -0.022, 0.209, w - 0.192, 0.189, SLATE)
    for u in (-0.5, 0.5):
        g.b(u * (w - 0.067), -0.032, 0.174, 0.083, 0.078, 2.55, m)
    for z in (0.425, 2.148, 2.677):
        g.b(0, -0.058, z, w, 0.076, 0.05, m)
    if n:
        g.sign(str(n), 0, -0.034, 2.369, 0.394, 0.146, WHITE)
    handle = 0.5 * w - 0.159
    for z in (0.941, 1.296):
        g.b(handle, -0.079, z, 0.025, 0.12, 0.025, BRASS)
    g.b(handle, -0.127, 0.903, 0.026, 0.033, 0.432, BRASS)


def coronet(f, x, z, r, m):
    # The ornament is a pierced silhouette rather than a solid plaque.
    for j in range(4):
        a = x + (j * 0.5 - 1) * r
        for b in (a, a + 0.5 * r):
            f.bar(
                (a + 0.25 * r, -0.126, z + 0.27 * r),
                (b, -0.126, z + (1.04 if j in (1, 2) else 0.85) * r),
                0.104 * r,
                m,
            )
    for i in (-2, -1, 0, 1, 2):
        disc(
            f,
            x + i * 0.5 * r,
            -0.166,
            z + (0.92 if abs(i) == 2 else 1.081) * r,
            0.125 * r,
            m,
            8,
        )
    for t in (0.04, 0.221):
        f.b(x, -0.126, z + r * t, 1.691 * r, 0.045, 0.074 * r, m)


def screen(f, w):
    mid = w / 2
    for h in (3.81, 4.395):
        f.b(mid, -0.065, h, w - 0.115, 0.058, 0.038, IRON)
    for i in range(29):
        x = 0.114 + i * (w - 0.228) / 28
        height = 0.721 + 0.158 * (i % 7 == 0)
        f.b(x, -0.061, 3.679, 0.026, 0.037, height, SLATE)
        if i % 7 == 0:
            disc(f, x, -0.102, 3.718 + height, 0.048, GOLD, 9)
        if i < 7 or 21 <= i < 28:
            # Open iron C scrolls either side of the central name panel.
            for side in (-1, 1):
                prev = None
                for j in range(8):
                    t = 0.787 + j * 0.663
                    r = 0.134 - j * 0.011
                    pt = (
                        x + 0.134 + side * r * cos(t),
                        -0.078,
                        4.108 + side * (0.121 + r * sin(t)),
                    )
                    if prev:
                        f.plate(
                            (*prev[:2], prev[2] - 0.012),
                            (*pt[:2], pt[2] - 0.012),
                            (*pt[:2], pt[2] + 0.012),
                            (*prev[:2], prev[2] + 0.012),
                            IRON,
                        )
                        f.plate(
                            (prev[0] - 0.011, *prev[1:]),
                            (pt[0] - 0.011, *pt[1:]),
                            (pt[0] + 0.011, *pt[1:]),
                            (prev[0] + 0.011, *prev[1:]),
                            IRON,
                        )
                    prev = pt
    f.b(mid, -0.091, 3.817, 3.767, 0.05, 0.57, SLATE)
    f.sign("THE CROWN", mid, -0.129, 3.946, 3.42, 0.31, GOLD)
    for j in (-1, 1):
        f.bar(
            (mid + j * 1.98, -0.097, 4.41),
            (mid + j * 0.418, -0.097, 4.678),
            0.033,
            IRON,
        )
    disc(f, mid, -0.111, 4.644, 0.447, SLATE, 24)
    coronet(f, mid, 4.412, 0.377, GOLD)


def column(f, x):
    g = casting(f)
    g.lathe(
        x,
        0,
        [
            (0.14, 0.143),
            (0.281, 0.143),
            (0.337, 0.108),
            (0.808, 0.106),
            (0.841, 0.117),
            (0.937, 0.117),
            (1.013, 0.079),
            (2.383, 0.068),
            (2.412, 0.086),
            (2.493, 0.082),
            (2.604, 0.138),
            (2.676, 0.148),
        ],
        SLATE,
        11,
    )
    for z, r in ((0.334, 0.131), (0.9, 0.128), (2.409, 0.095), (2.592, 0.146)):
        g.lathe(x, 0, [(z - 0.017, r), (z + 0.014, r)], BRASS, 11)
    f.b(x, 0, 2.672, 0.332, 0.32, 0.097, IRON)


def crown(f, w):
    screen(f, w)
    for x in (0.16, 1.754, w - 1.754, w - 0.16):
        column(f, x)
    # Stall riser, bow, leaded fanlights and curved external rail.
    radius = 3.51
    pts = [
        (w * 0.5 + radius * sin(i * 0.192), -0.262 + radius * (1 - cos(i * 0.192)))
        for i in range(-4, 5)
    ]
    for i, (a, b) in enumerate(pairwise(pts)):
        span = dist(a, b)
        g = f.at(*a, atan2(b[1] - a[1], b[0] - a[0]), 10 * (i % 2))
        g.wall(span / 2, 0, 0.142, span, 2.63, SLATE)
        g.wall(span / 2, -0.012, 0.84, span - 0.052, 1.382, AMBER)
        g.wall(span / 2, -0.012, 2.278, span - 0.044, 0.396, WINDOW)
        g.wall(span / 2, -0.017, 0.279, span - 0.161, 0.426, OAK)
        g.wall(span / 2, -0.025, 0.313, span - 0.227, 0.357, BLACK)
        for z, h in ((0.159, 0.053), (0.743, 0.097), (2.204, 0.083), (2.682, 0.06)):
            g.b(span / 2, -0.023, z, span, 0.086, h, SLATE)
        g.b(0, -0.037, 0.147, 0.049, 0.082, 2.594, SLATE)
        for z in (0.852, 1.843, 2.292):
            g.wall(span / 2, -0.051, z, span, 0.022, BRASS)
        for u, v in ((0.05, 0.5), (0.5, 0.95)):
            g.bar((span * u, -0.027, 2.326), (span * v, -0.027, 2.635), 0.021, BRASS)
        g.b(span / 2, -0.113, 0.685, span + 0.017, 0.037, 0.037, BRASS)
        g.b(0.036, -0.074, 0.686, 0.026, 0.114, 0.024, BRASS)
    a, _ = pts[0]
    for x in (0.195, w - a):
        span = a - 0.195
        door(f.at(x, 0), span, 0.845, SLATE)
        for j in (1, 2):
            f.b(x + j * span / 3, 0.798, 0.486, 0.027, 0.036, 1.689, BRASS)
        f.b(x + span / 2, 0.798, 1.688, span, 0.036, 0.032, BRASS)
    for x, _ in (pts[0], pts[-1]):
        f.b(x, 0.787, 0.147, 0.091, 0.287, 2.62, SLATE)
    for x in (0.206, w - 0.206):
        f.b(x, 0.488, 0.149, 0.106, 0.917, 2.616, OAK)
        disc(f, x, 0.209, 2.255, 0.132, BRASS, 16)
    f.flat(w / 2, 0.338, 2.751, w - 0.194, 1.377, OAK)
    for x in (w * 0.207, w * 0.793):
        f.flat(x, 0.33, 2.737, 0.167, 0.165, LAMP)


def light(f, x, y, z):
    f.b(x, y, z + 0.138, 0.018, 0.018, 2.765 - z - 0.133, IRON)
    casting(f).lathe(
        x, y, [(z + 0.047, 0.159), (z + 0.193, 0.044), (z + 0.234, 0.041)], BRASS, 8
    )
    casting(f).lathe(x, y, [(z, 0.067), (z + 0.051, 0.109)], LAMP, 8)
    f.flat(x, y, z, 0.088, 0.087, LAMP)


def awning(f, w, run, edge):
    # Projected striped canvas and separate hanging valance.
    count = 2 * round(w / 0.636) + 1
    for j in range(count):
        a = 0.178 + (w - 0.356) * j / count
        b = 0.178 + (w - 0.356) * (j + 1) / count
        m = IVORY if j % 2 else edge
        f.plate(
            (a, -0.103, 2.739),
            (a, -run, 2.364),
            (b, -run, 2.364),
            (b, -0.103, 2.739),
            m,
        )
        f.wall((a + b) / 2, -run, 2.202, b - a, 0.162, m)
    for x in (0.195, w - 0.195):
        f.bar((x, -0.107, 1.987), (x, -run, 2.366), 0.033, STEEL)
        f.bar((x, -0.107, 2.725), (x, -run, 2.366), 0.031, STEEL)


def produce(f, w):
    # Open greengrocer, two levels of inclined trays, individual fruit.
    rand = Random(f.k)
    for row, (y, z) in enumerate(((-0.293, 0.532), (0.074, 0.863))):
        f.b(w / 2, y, z - 0.347, w, 0.388, 0.346, OAK)
        for i in range(5):
            x = w * (i + 0.5) / 5
            r = w / 10 - 0.014
            f.plate(
                (x - r, y - 0.181, z),
                (x + r, y - 0.181, z),
                (x + r, y + 0.181, z + 0.196),
                (x - r, y + 0.181, z + 0.196),
                FIR,
            )
            for d in (-1, 1):
                f.b(x, y + d * 0.183, z + 0.069 + d * 0.089, 2 * r, 0.036, 0.105, GREEN)
                f.bar(
                    (x + d * r, y - 0.176, z + 0.084),
                    (x + d * r, y + 0.171, z + 0.268),
                    0.039,
                    OAK,
                )
            f.wall(x, y - 0.204, z + 0.03, 0.218, 0.099, IVORY)
            m = (GOLD, RED, GREEN, CLAY, WINE)[(i + row * 3) % 5]
            for k in range(6):
                for j in (-1, 1):
                    u = x + r * ((k - 2.5) / 3.25 + rand.uniform(-0.039, 0.039))
                    v = y + 0.086 * j + rand.uniform(-0.015, 0.015)
                    h = z + 0.175 + j * 0.053 + rand.uniform(-0.011, 0.011)
                    a = rand.uniform(0.058, 0.081)
                    pts = [
                        f.p(u, v - a, h),
                        f.p(u + a, v, h),
                        f.p(u, v + a, h),
                        f.p(u - a, v, h),
                    ]
                    for t, p in enumerate(pts):
                        for side in (-1, 1):
                            tri(pts[t - 1], p, f.p(u, v, h + side * a), m, f.k)
    for x in (0.044, w - 0.044):
        f.b(x, -0.31, 0.149, 0.086, 0.347, 0.404, IRON)


def groceries(f, w, d, n):
    rng = Random(f.k)
    for x in (w * 0.25, w * 0.75):
        light(f, x, 0.689, 2.235)
    for level in range(4):
        z = 0.669 + 0.361 * level
        f.b(w * 0.5, d - 0.235, z, w - 0.084, 0.331, 0.049, OAK)
        for j in range(12):
            x = w * (j + 0.5) / 12
            h = rng.uniform(0.136, 0.276)
            width = rng.uniform(0.128, 0.183)
            mat = rng.choice((WINE, OAK, FIR, IVORY, GREEN, GOLD))
            f.b(x, d - 0.25, z + 0.049, width, 0.156, h, mat)
            f.wall(x, d - 0.335, z + 0.095, width * 0.866, h * 0.367, CHALK)
    if n == 406:
        produce(f.at(0.091, 0), w - 0.182)
    elif n == 410:
        # Inclined chilled case, individual trays, overhead rails.
        f.b(w * 0.5, 0.408, 0.173, w - 0.167, 0.634, 0.531, ASHLAR)
        for z in (0.237, 0.645):
            f.b(w * 0.5, 0.099, z, w - 0.155, 0.065, 0.049, RED)
        for j in range(7):
            u = (w - 0.23) / 7
            x = 0.115 + (j + 0.5) * u
            f.b(x, 0.441, 0.703, u - 0.03, 0.466, 0.071, WHITE)
            f.b(x, 0.449, 0.769, u - 0.111, 0.386, 0.066, WINE if j % 2 else CLAY)
            f.wall(x, 0.176, 0.767, 0.167, 0.101, CHALK)
        f.b(w * 0.5, 0.431, 1.285, w - 0.137, 0.533, 0.056, STEEL)
        for x in (0.09, w - 0.09):
            f.bar((x, 0.088, 0.664), (x, 0.214, 1.296), 0.033, STEEL)
    else:
        f.b(w / 2, 0.401, 0.193, w - 0.201, 0.583, 0.622, OAK)
        for j in range(9):
            x = (j + 0.5) * w / 9
            f.b(
                x,
                0.332,
                0.815,
                w * 0.089,
                0.223,
                0.12 + (j % 3) * 0.046,
                GREEN if j % 2 else CLAY,
            )


def drinks(f, w, d, n):
    lounge = n == 416
    light(f, w * 0.263, 0.637, 2.192)
    light(f, w * 0.765, 0.586, 2.274)
    if lounge or n == 422:
        f.b(w / 2, d - 0.195, 0.163, w - 0.119, 0.297, 1.043, OAK)
        f.b(w / 2, d - 0.36, 0.734, w - 0.182, 0.133, 0.448, GREEN if lounge else WINE)
        for j in range(3):
            x = w * (j + 0.5) / 3
            y = d - 0.838
            f.b(x, y, 0.165, 0.072, 0.072, 0.669, SLATE)
            f.b(x, y, 0.182, 0.391, 0.265, 0.058, SLATE)
            f.b(x, y, 0.789, 0.841, 0.569, 0.065, OAK)
            f.b(x - 0.114, y, 0.855, 0.129, 0.108, 0.109, IVORY)
            f.b(x + 0.118, y, 0.852, 0.072, 0.06, 0.196, GREEN if lounge else RED)
        f.wall(w * 0.51, d - 0.051, 1.326, w - 0.364, 0.912, AMBER)
        if lounge:
            for j in range(4):
                f.wall(w * (j + 0.5) / 4, d - 0.068, 1.496, 0.504, 0.533, BRASS)
                f.wall(
                    w * (j + 0.5) / 4,
                    d - 0.076,
                    1.538,
                    0.432,
                    0.456,
                    WINE if j % 2 else NAVY,
                )
    else:
        f.b(w / 2, 0.614, 0.184, w - 0.15, 0.621, 0.809, IVORY)
        f.b(w / 2, 0.621, 0.976, w - 0.131, 0.723, 0.096, OAK)
        for j in range(7):
            x = w * (j + 0.5) / 7
            casting(f).lathe(
                x,
                0.475,
                [(1.068, 0.047), (1.246, 0.072), (1.271, 0.077)],
                CHALK if j % 3 else TEAL,
                7,
            )
            f.b(x, 0.475, 1.252, 0.018, 0.018, 0.119, SLATE)
        for j in range(3):
            x = w * (j + 0.5) / 3
            f.wall(x, d - 0.038, 1.494, w * 0.301, 0.869, TEAL)
            for i in range(5):
                f.wall(
                    x,
                    d - 0.05,
                    1.594 + i * 0.141,
                    0.753 - (i % 3) * 0.078,
                    0.034,
                    WHITE,
                )


def shop(f, w, d, n):
    _, _, m, ink = SHOPS[n]
    left = n in (406, 410, 416, 420)
    doorw = 1.173 if n != 416 else 1.41
    a = 0.209 + doorw if left else 0.209
    b = w - 0.209 if left else w - 0.209 - doorw
    e = 0.209 if left else b
    if n == 416:
        # Dark entrance between the two bars.
        threshold(f.at(e, 0), doorw, 1.146)
        f.b(e + doorw - 0.078, 0.57, 0.143, 0.107, 1.165, 2.603, SLATE)
        f.wall(e + doorw / 2, 0.443, 2.312, doorw - 0.111, 0.381, NAVY)
        f.sign("PINT ALLEY", e + doorw / 2, 0.431, 2.431, 1.018, 0.111, IVORY)
        light(f, e + doorw / 2, 0.988, 2.184)
    else:
        door(f.at(e, 0), doorw, 0.462, m, n)
    g = f.at(a, 0, index=10)
    width = b - a
    for x in (0, width):
        g.b(x, 0.209, 0.143, 0.114, 0.537, 2.631, m)
        g.wall(x, -0.067, 0.274, 0.021, 2.296, BRASS)
    if n == 408:
        disc(g, width / 2, 0.304, 1.495, 0.724, BRASS, 24)
        disc(g, width / 2, 0.294, 1.495, 0.669, WINE, 24)
        coronet(g.at(width / 2, 0.365), 0, 1.277, 0.476, GOLD)
        g.wall(width / 2, 0.326, 0.214, width, 2.502, SLATE)
        for j in range(6):
            x = width * (j + 0.5) / 6
            if abs(x - width / 2) > 0.812:
                g.b(x, 0.287, 0.231, 0.408, 0.071, 2.421, WINE)
                g.wall(x, 0.233, 0.317, 0.233, 2.213, BLACK)
                for z in (0.514, 1.335, 2.139):
                    disc(g, x, 0.223, z, 0.068, BRASS, 10)
    elif n == 420:
        g.wall(width / 2, 0.617, 0.365, width, 2.297, WINDOW)
        for j in range(2):
            x = width * (j + 0.5) / 2
            g.b(x, 0.23, 1.019, 1.242, 0.088, 0.991, BRASS)
            g.wall(x, 0.174, 1.074, 1.118, 0.889, CHALK)
            for k in range(3):
                g.wall(x, 0.161, 1.183 + k * 0.317, 0.939 - 0.061 * k, 0.079, NAVY)
    elif n in (406, 410, 414):
        groceries(g, width, d, n)
    else:
        drinks(g, width, d, n)
    if n in (406, 422):
        awning(f, w, 1.06 if n == 406 else 0.68, GREEN if n == 406 else WINE)
    if n == 406:
        return
    base = {
        408: 0.571,
        410: 0.334,
        412: 0.472,
        414: 0.463,
        416: 0.816,
        420: 0.762,
        422: 0.547,
    }[n]
    g.b(width / 2, 0.057, 0.153, width, 0.193, base - 0.149, m)
    g.b(width / 2, 0.021, base - 0.015, width, 0.236, 0.054, BRASS if n == 416 else m)
    g.b(width / 2, 0.019, 2.233, width, 0.113, 0.073, m)
    bays = {408: 2, 410: 2, 412: 3, 414: 2, 416: 4, 420: 2, 422: 3}[n]
    for i in range(1, bays):
        g.b(width * i / bays, 0.015, base, 0.054, 0.106, 2.77 - base, m)
    for j in range(2 * bays):
        x = width * (j + 0.5) / (2 * bays)
        g.wall(x, 0.096, 2.306, width / (2 * bays) - 0.043, 0.444, AMBER)
        g.b(x, 0.064, 2.332, 0.022, 0.027, 0.394, ink)
        if n != 416:
            g.wall(x, -0.044, 0.209, width / (2 * bays) - 0.109, base - 0.266, ink)
            g.wall(x, -0.054, 0.233, width / (2 * bays) - 0.162, base - 0.314, m)
    if n == 416:
        for i in range(26):
            x = width * (i + 0.5) / 26
            for j in range(3):
                g.wall(
                    x,
                    -0.052,
                    0.169 + j * 0.21,
                    width / 26 - 0.009,
                    0.201,
                    BLUE if (i + j) % 2 else IVORY,
                )


def forecourt(lots):
    # Infill between the retained Mare Street / Lower Clapton Road paving
    # ribbons and the shop thresholds, below both retained street layers.
    edge = [
        (2048.25, 4369.42),
        (2050.08, 4382.94),
        (2050.91, 4386.37),
        (2052.35, 4389.69),
        (2056.77, 4395.71),
        (2057.04, 4396.36),
        (2058.12, 4396.61),
        (2063.32, 4398.51),
        (2069.35, 4402.85),
        (2070.82, 4403.5),
        (2075.09, 4406.24),
        (2075.67, 4407.4),
        (2091.27, 4418.68),
    ]
    for n, f, p in reversed(lots):
        d = SHOPS[n][0] + 0.11
        a, b = edges(p, d)
        edge.extend((f.p(a, d, 0)[:2], f.p(b, d, 0)[:2]))
    # The skewed end returns meet on party walls, retain only the outer ring.
    apron = sh.Polygon(edge).buffer(0)
    apron = apron.difference(sh.Point(2049.44, 4375.94).buffer(0.244, quad_segs=5))
    cap(
        [
            [(*pt, 0.096) for pt in ring.coords[:-1]]
            for ring in (apron.exterior, *apron.interiors)
        ],
        105,
        61115,
    )
    for n, f, p in lots:
        y = SHOPS[n][0]
        l, r = edges(p, y)
        width = r - l - 0.189
        mid = (l + r) / 2
        key = 61000 + round(360 * (f.a % pi) / pi)
        f.flat(mid, y - 0.206, 0.101, width, 0.429, 106, key)
        f.flat(mid, y - 0.438, 0.104, width, 0.039, IRON)
        if n in (408, 412, 416, 422):
            # Inset inspection cover and paired lifting slots.
            x = l + 1.716
            v = y - (0.736 if n != 422 else 0.614)
            f.flat(x, v, 0.111, 0.654, 0.313, IRON)
            f.flat(x, v, 0.116, 0.583, 0.262, LEAD)
            for u in (-0.252, 0.252):
                f.flat(x + u, v, 0.12, 0.026, 0.078, SLATE)
    # Two mapped trees stand in this pedestrian paving.
    # Flush iron segments stop clear of the existing trunks.
    for x, y, angle in ((2049.44, 4375.94, 0.234), (2045.33, 4381.75, 0.218)):
        t = Frame(x, y, -angle, 59879)
        for j in range(4):
            g = t.at(0, 0, j * pi / 2)
            g.plate(
                (-0.299, 0.299, 0.121),
                (0.299, 0.299, 0.121),
                (0.651, 0.651, 0.121),
                (-0.651, 0.651, 0.121),
                SLATE,
            )
            g.flat(0, 0.646, 0.124, 1.299, 0.043, LEAD)
            for s in range(-5, 6):
                a = s * 0.052
                g.plate(
                    (a - 0.012, 0.308, 0.128),
                    (a + 0.012, 0.308, 0.128),
                    (2 * a + 0.023, 0.607, 0.128),
                    (2 * a - 0.023, 0.607, 0.128),
                    IRON,
                )


def run():
    row = list(lots())
    forecourt(row)
    for n, f, p in row:
        g, w, d = envelope(f, p, n)
        fascia(g, w, n)
        if n == 418:
            crown(g, w)
        else:
            shop(g, w, d, n)


CAMERAS = [
    ("The Narrow Way", (2050.25, 4402.36, 2.04), (2066.56, 4398.83, 5.42), 48),
    ("Hoxton Fruit", (2042.6, 4371.7, 1.91), (2051.31, 4374.35, 2.613), 51),
    ("Kings and T4", (2046.90, 4386.34, 1.86), (2058.04, 4390.64, 3.318), 54),
    ("Pint Alley", (2066.05, 4409.62, 1.81), (2073.29, 4403.98, 3.116), 53),
    ("Crown", (2070.43, 4412.08, 1.916), (2077.02, 4407.08, 3.104), 48),
    ("Anchor and Marina", (2080.02, 4420.87, 2.51), (2085.53, 4413.73, 4.72), 52),
    ("Crown mansard", (2063.53, 4419.96, 16.01), (2075.71, 4405.10, 7.946), 42),
    ("Convex crescent", (2044.38, 4418.72, 29.63), (2068.33, 4395.49, 4.662), 48),
    ("Yards and chimney pots", (2090.53, 4377.8, 20.74), (2071.27, 4390.48, 7.21), 49),
]
