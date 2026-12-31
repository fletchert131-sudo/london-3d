"""Surrey's Kennington ground, with the open iron guide frame of Gasholder No. 1.

Local north looks along the wicket to the Vauxhall End. Angles increase
anticlockwise from the Galadari Stand. Heights in metres above the city plane.
"""

from math import cos, hypot, pi, radians, sin, tau

from arsenal import label, strip
from bank_forms import Frame
from lettering import letters
from mesh import tri
from pancras import adjacent, band, camera, course, disk, front, panel, ribbon
from shapely.geometry import Point, Polygon

EXCLUDE = {5002639, 23940674, 119723635, 119723636, 185752884, 15904007, 1228899479}
OVAL = Frame(-2110.811, -2918.814, radians(40.55), key=55104)
GAS = Frame(-2049.38, -2759.21, 0, key=55290)
CAMERAS = [
    camera(OVAL, "The Oval", (-128, -205, 173), (3, 4, 7), 46),
    camera(OVAL, "Oval Pavilion End", (-0.49, -14.02, 1.811), (0.31, 15.28, 3.163), 53),
    camera(OVAL, "Micky Stewart Members’ Pavilion", (13, -31, 7.31), (0, -83, 12.31), 43),
    camera(OVAL, "Vauxhall End", (-38.42, 25.39, 10.6), (-6, 87, 15), 39),
    camera(OVAL, "Surrey’s clock", (3, -65, 21), (0, -84, 24), 41),
    camera(OVAL, "Galadari Stand", (-51, 44, 9.6), (88, 14, 12.1), 48),
    camera(OVAL, "The gasworks from the stands", (-5.4, -77, 21.2), (98, 54, 18), 39),
    camera(GAS, "Kennington gasholder", (42, -64, 31), (0, 0, 18), 58),
]
GREEN, DARKGREEN, METAL, IRON, STEEL, WHITE, LIME, STONE = 213, 183, 181, 130, 232, 172, 114, 173
RED, BRICK, BROWN, LEAD, SLATE, GLASS, DARK, LAMP = 158, 174, 139, 175, 122, 121, 179, 128
LINE, NAVY, STRAW, INK, SCARLET, GOLD, CHALK, ROOF = 107, 133, 211, 138, 129, 119, 171, 191
TURF = 0.31

# Measured at the toe and back of each stand. Keep the straight edge in
# front of the old pavilion and the taper of the boundary by Harleyford Road.
TOE = [
    (0, 73.1),
    (14, 71.6),
    (39, 71.82),
    (62, 72.46),
    (85, 73),
    (96, 73.75),
    (113, 74.4),
    (138, 75.45),
    (157, 75.21),
    (168, 74),
    (180, 72.54),
    (196, 74.64),
    (212, 74.2),
    (236, 71.1),
    (249, 71.7),
    (256, 73),
    (298, 79.45),
    (317, 76.14),
    (337, 73.8),
    (348, 73.63),
    (360, 73.1),
]
BACK = [
    (0, 95.1),
    (23, 92.36),
    (47, 96.7),
    (62, 108.19),
    (78, 112.3),
    (90, 113.5),
    (106, 115.1),
    (119, 114.04),
    (138, 107.4),
    (147, 105.14),
    (158, 100.23),
    (178, 91.97),
    (196, 87.12),
    (204, 85.48),
    (216, 87.23),
    (233, 94.61),
    (253, 103.56),
    (270, 99.1),
    (287, 104.26),
    (305, 107.02),
    (319, 111.5),
    (325, 111.18),
    (331, 102.18),
    (341, 100.46),
    (360, 95.1),
]


def radius(t, table=TOE):
    t = t % 360
    if table == TOE and 256 < t < 298:
        return -70.68 / sin(radians(t))
    if table == BACK and 253 < t < 287:
        return -99.44 / sin(radians(t))
    for (a, p), (b, q) in adjacent(table):
        if a <= t <= b:
            return p + (q - p) * (t - a) / (b - a)
    raise ValueError(t)


def polar(t, r, z=0):
    return r * cos(radians(t)), r * sin(radians(t)), z


def view(t, r, key):
    return OVAL.child(*polar(t, r)[:2], radians(t - 90), key=key)


def face(f, a, b, c, d, m):
    f.face(a, b, c, d, m)


def slope(f, a, b, lo, hi, z, h, m):
    f.face(polar(a, lo(a), z), polar(b, lo(b), z), polar(b, hi(b), h), polar(a, hi(a), h), m)


def wall(f, a, b, r, z, h, m):
    slope(f, a, b, r, r, z, h, m)


def rim(t):
    return radius(t, BACK)


CLEARANCE = Polygon([OVAL.p(*polar(i, rim(i) + 0.67))[:2] for i in range(0, 360, 3)]).union(
    Point(GAS.x, GAS.y).buffer(32.56)
)


def pitch():
    # Clip each cut of the outfield to the irregular stand radius.
    from mesh import cap
    from shapely.geometry import box

    f = OVAL
    grass = Polygon([polar(i, radius(i) + 0.62)[:2] for i in range(0, 360, 2)])
    for i in range(-14, 14):
        p = grass.intersection(box(i * 5.81, -90, (i + 1) * 5.81, 90))
        if p.area > 0.05:
            cap([[f.p(x, y, TURF) for x, y in list(p.exterior.coords)[:-1]]], 194, 55100 + i % 2)
    for i in range(-6, 7):
        g = f.child(0, 0, key=55102 if i in (-5, -4, 0, 3) else 55103)
        strip(g, 3.254 * i, 0, TURF + 0.014, 3.243, 25.34 if not i else 25.082, 194)
    z = TURF + 0.029
    for s in [-1, 1]:
        g = f.child(0, s * 10.0584, pi if s < 0 else 0, key=55105)
        strip(g, 0, 0.025, z, 2.64, 0.05, LINE)
        strip(g, 0, -1.194, z, 4.574, 0.05, LINE)
        for x in [-1.345, 1.345]:
            strip(g, x, 0, z + 0.006, 0.05, 2.438, LINE)
        # Nine inches across three 28-inch stumps. The two bails rest on top.
        for i in [-1, 0, 1]:
            u = i * 0.095
            g.lathe(u, 0, [(z, 0.0196), (z + 0.711, 0.0196)], STRAW, 12)
            for h in [0.138, 0.318, 0.581]:
                g.lathe(u, 0, [(z + h, 0.02), (z + h + 0.068, 0.02)], NAVY, 9)
        for i in [-1, 1]:
            g.rail((0, 0, z + 0.716), (0.104 * i, 0, z + 0.716), 0.009, STRAW)
            g.limb((0.018 * i, 0, z + 0.719), (0.079 * i, 0, z + 0.719), 0.014, 0.014, STRAW, 8)
    for i in range(144):
        a, b = i * 2.5, (i + 1) * 2.5
        r = lambda t: radius(t) - 3.54
        u = lambda t: radius(t) - 3.161
        slope(f, a, b, r, u, 0.337, 0.505, NAVY if i % 9 else WHITE)
        wall(f, a, b, u, 0.33, 0.505, WHITE)
        girder(f, polar(a, r(a), 0.356), polar(b, r(b), 0.356), 0.08, WHITE)
        # The picket rail and low hoardings separate the public from the boundary.
        r = lambda t: radius(t) - 0.322
        wall(f, a, b, r, 0.282, 1.262, [GREEN, NAVY, WHITE, IRON][(i // 6) % 4])
        girder(f, polar(a, r(a), 1.278), polar(b, r(b), 1.278), 0.119, WHITE)
        for j in range(4):
            t = a + (b - a) * j / 4
            c = lambda v: radius(v) - 0.38
            wall(f, t, t + 0.038, c, 0.36, 1.341, WHITE)
        if i % 4 == 0:
            g = view(a + 1.25, r(a + 1.25) - 0.105, 55106)
            label(
                g,
                "SURREY" if i % 8 else "THE OVAL",
                0,
                0,
                0.584,
                2.343,
                0.331,
                IRON if (i // 6) % 4 == 2 else LAMP,
            )


def seating(f, a, b, seat0, z, rows, step, rise, mat, gate=False, paired=False):
    """Stepped concrete, centre aisle breaks, folded seats and terrace handrails."""

    def p(t, k, h):
        return polar(t, seat0(t) + k, h)

    for j in range(rows):
        d = j * step
        h = z + j * rise
        # Full risers and treads are visible between and behind the seats.
        f.face(p(a, d, h - rise), p(b, d, h - rise), p(b, d, h), p(a, d, h), STONE)
        f.face(p(a, d, h), p(b, d, h), p(b, d + step, h), p(a, d + step, h), LIME)
        if gate and j >= rows - 5:
            edge = b - 1.73
        else:
            edge = b - 0.367
        l = a + 0.357
        if edge - l < 0.2:
            continue
        f.face(
            p(l, d + 0.22, h + 0.298),
            p(edge, d + 0.22, h + 0.298),
            p(edge, d + step * 0.87, h + 0.321),
            p(l, d + step * 0.87, h + 0.321),
            mat,
        )
        # The front eighteen rows carry the slim side plates of the folding seats.
        # Each back is a separately edged plate. One wider plate serves two seats in upper decks.
        count = max(3, round(radians(edge - l) * (seat0((a + b) / 2) + d) / (0.979 if paired else 0.508)))
        for k in range(count):
            u = l + (edge - l) * (k + 0.039) / count
            v = l + (edge - l) * (k + 0.961) / count
            if not paired and j < 18:
                f.face(
                    p(u, d + 0.22, h + 0.302),
                    p(u, d + step * 0.71, h + 0.311),
                    p(u, d + step * 0.846, h + 0.472),
                    p(u, d + 0.22, h + 0.382),
                    DARKGREEN,
                )
            f.face(
                p(u, d + step * 0.71, h + 0.188),
                p(v, d + step * 0.71, h + 0.188),
                p(v, d + step * 0.91, h + 0.697),
                p(u, d + step * 0.91, h + 0.697),
                mat,
            )
        f.face(
            p(a, d, h + 0.014),
            p(l, d, h + 0.014),
            p(l, d + 0.064, h + 0.014),
            p(a, d + 0.064, h + 0.014),
            WHITE,
        )
    h = z + rows * rise
    d = step * rows
    if gate:
        x, y = b - 1.73, b
        f.face(
            p(x, d - 4.99 * step, h - 5 * rise),
            p(y, d - 4.99 * step, h - 5 * rise),
            p(y, d + 0.07, h + 0.28),
            p(x, d + 0.07, h + 0.28),
            IRON,
        )
        for t in [x, y]:
            f.rail(p(t, d - 5 * step, h - 5 * rise + 0.79), p(t, d, h + 0.79), 0.069, STEEL)
            for k in (0, 5):
                f.rail(
                    p(t, d - k * step, h - k * rise - 0.19),
                    p(t, d - k * step, h - k * rise + 0.79),
                    0.061,
                    STEEL,
                )
        f.rail(p(x, d, h + 0.79), p(y, d, h + 0.79), 0.062, STEEL)
    f.rail(p(a, d, h + 0.56), p(b, d, h + 0.56), 0.065, STEEL)
    f.rail(p(a, d, h - 0.19), p(a, d, h + 0.56), 0.071, STEEL)
    return h, d


def terraces():
    r = lambda u: radius(u) + 0.127
    for i in range(48):
        a, b = 7.5 * i, 7.5 * (i + 1)
        t = (a + b) / 2
        f = OVAL.child(0, 0, key=55111 + i)
        pavilion = 255 < t < 285
        rows = 9 if pavilion else (17 if 175 < t < 204 else 22)
        limit = min(rim(k) - r(k) - 1.604 for k in (a, b, (a + b) / 2))
        step = min(0.79, limit / rows)
        sight = 82.5 < t < 97.5
        m = GREEN if not (330 < t or t < 17 or pavilion) else WHITE
        if not sight:
            h, d = seating(
                f, a, b, r, 0.568, rows, step, 0.355 if rows > 12 else 0.32, m, not pavilion and i % 2 == 1
            )
        else:
            h, d = 0.568 + rows * 0.355, rows * step
            slope(f, a, b, r, lambda u, d=d: r(u) + d, 0.454, h, 130)
            wall(f, a, b, lambda u: r(u) + 1.54, 0.319, h - 0.533, 115)
            for j in range(6):
                wall(f, a, b, lambda u: r(u) + 1.482, 1.24 + 0.904 * j, 1.28 + 0.904 * j, STONE)
        end = lambda u, d=d: r(u) + d
        wall(f, a, b, end, 0.08, h, BRICK)
        wall(f, a, b, r, 0.084, 0.569, STONE)
        # External concourses and dressed brick service walls.
        z = h - 0.154
        slope(f, a, b, end, rim, z, z, STONE)
        wall(f, a, b, rim, 0.113, z, BRICK if i % 4 else BROWN)
        wall(f, a, b, lambda u: rim(u) + 0.136, z - 0.42, z + 0.246, LIME)
        for t0 in (a, (a + b) / 2):
            t1 = t0 + 3.75
            v, w = front(f, polar(t0, rim(t0)), polar(t1, rim(t1)))
            if pavilion:
                continue
            course(v, w / 2, 0, 0.21, w * 0.737, 0.14, 3.022, IRON)
            panel(v, w / 2, -0.162, 0.378, w * 0.615, 2.656, DARK)
            for q in [0.236, 0.5, 0.764]:
                panel(v, w * q, -0.183, 0.361, 0.107, 2.688, STEEL)
            panel(v, w / 2, -0.203, 2.419, w * 0.719, 0.098, STEEL)
            course(v, w * 0.5, -0.11, 3.267, w * 0.78, 0.58, 0.16, LEAD)
            panel(v, w * 0.5, -0.12, 3.529, w * 0.51, 0.164, LAMP)
            if z > 5:
                course(v, w / 2, 0, z - 2.357, w * 0.884, 0.082, 1.458, GLASS)
                for j in range(6):
                    panel(v, w * (j + 0.5) / 6, -0.098, z - 2.378, 0.047, 1.48, LIME)
            course(v, w * 0.02, 0, 0.08, 0.352, 0.243, z - 0.021, RED)
        if not pavilion:
            f.rail(polar(a, rim(a), z + 1.12), polar(b, rim(b), z + 1.12), 0.09, STEEL)
            f.rail(polar(a, rim(a), z), polar(a, rim(a), z + 1.166), 0.091, STEEL)


def suites(f, a, b, inner, outer, z, high, base, levels, m, last=0):
    """A glazed hospitality bay, external spandrels and a cantilevered terrace."""

    def add(r, d):
        return lambda t: r(t) + d

    slope(f, a, b, inner, outer, z, z, STONE)
    slope(f, a, b, inner, outer, high, high, LEAD)
    for t in [a, b]:
        if t == b and b != last:
            continue
        f.face(
            polar(t, inner(t), z),
            polar(t, outer(t), z),
            polar(t, outer(t), high),
            polar(t, inner(t), high),
            LIME,
        )
    for i in range(levels):
        level = z + (high - z) * i / levels
        height = (high - z) / levels
        wall(f, a, b, inner, level, level + height, DARK if not i else GLASS)
        wall(f, a, b, outer, level, level + height, m)
        for j in range(6):
            t = a + (b - a) * j / 6
            k = t + (b - a) * 0.142
            wall(f, t, t + 0.073, add(inner, -0.047), level, level + height, WHITE)
            wall(f, t, k, add(outer, 0.092), level + 0.488, level + height - 0.674, GLASS)
        wall(f, a, b, add(inner, -0.086), level + height - 0.5, level + height, WHITE)
    # Slim seating gallery in front of the hospitality level.
    d = base
    slope(f, a, b, d, inner, z - 0.71, z - 0.71, STONE)
    slope(f, a, b, d, inner, z - 0.183, z - 0.183, LIME)
    wall(f, a, b, d, z - 0.72, z + 0.238, NAVY)
    wall(f, a, b, add(d, -0.038), z + 0.23, z + 0.327, WHITE)
    f.rail(polar(a, d(a), z + 0.96), polar(b, d(b), z + 0.96), 0.07, STEEL)
    for j in range(3):
        t = a + (b - a) * j / 3
        f.rail(polar(t, d(t), z + 0.117), polar(t, d(t), z + 0.967), 0.062, STEEL)
    seating(f, a, b, add(d, 0.32), z + 0.181, 4, 0.752, 0.374, GREEN, paired=True)


def vauxhall():
    # The light roof curves both around the ground and up over the central boxes.
    def canopy(t, u):
        c = (t - 102.5) / 55
        r = 73.15 + 13 * c * c + u * (rim(t) + 1.418 - 73.15 - 13 * c * c)
        h = 27.9 - 15.2 * c * c + 2.213 * u + 1.382 * sin(pi * u)
        return polar(t, r, h)

    shelf = lambda v: 82.42 + 2.05 * ((v - 99) / 49) ** 2
    edge = lambda v: min(rim(v) - 3.16, shelf(v) + 6.529)
    inner = lambda v: edge(v) + 1.863
    outer = lambda v: rim(v) - 0.84
    for i in range(22):
        a, b = 47.5 + 5 * i, 52.5 + 5 * i
        t = (a + b) / 2
        f = OVAL.child(0, 0, key=55160 + i)
        if 1 <= i <= 20:
            exposed = i in [1, 2, 19, 20]
            suites(f, a, b, edge, rim, 10.36, 13.727, shelf, 1, STONE, 152.5)
            if not exposed:
                suites(f, a, b, inner, outer, 14.218, 18.468, lambda v: shelf(v) + 1.709, 1, LIME, 142.5)
                if 5 <= i <= 16:
                    suites(
                        f,
                        a,
                        b,
                        lambda v: inner(v) + 1.948,
                        lambda v: outer(v) - 1.277,
                        18.566,
                        22.611,
                        lambda v: shelf(v) + 3.672,
                        1,
                        STONE,
                        132.5,
                    )
            f.rail(
                polar(t, rim(t) - 1.164, 8.052),
                polar(t, rim(t) - 1.164, canopy(t, 1)[2] - 0.91),
                0.475,
                WHITE,
            )
            f.rail(polar(t, shelf(t) + 5.897, 4.141), polar(t, shelf(t) + 5.897, 10.132), 0.405, STONE)
        for j in range(6):
            u, v = j / 6, (j + 1) / 6
            f.face(canopy(a, u), canopy(b, u), canopy(b, v), canopy(a, v), ROOF if j < 3 else LEAD)
            f.rail(canopy(a, u), canopy(b, u), 0.598 if j == 0 else 0.208, WHITE)
            f.rail(canopy(a, u), canopy(a, v), 0.288, WHITE)
            if i == 21:
                f.rail(canopy(b, u), canopy(b, v), 0.288, WHITE)
        f.rail(canopy(a, 1), canopy(b, 1), 0.389, WHITE)
        # Y forks and their diagonal stay back to the rear supports.
        rise = canopy(t, 0)[2]
        base = polar(t, 84.415 + 4.815 * ((t - 102.5) / 55) ** 2, rise - 4.152)
        f.rail(polar(t, hypot(*base[:2]), 7.255), base, 0.399, WHITE)
        for q in (a, b):
            f.rail(base, canopy(q, 0), 0.275, WHITE)
            f.rail(base, canopy(q, 0.5), 0.218, WHITE)
            if q == a or i == 21:
                f.rail(canopy(q, 0), canopy(q, 0.344), 0.263, WHITE)
        f.rail(base, canopy(t, 1), 0.364, WHITE)
        previous = None
        for j in range(5):
            u = j / 5
            j0 = canopy(t, u)
            j1 = canopy(t, u + 0.2)
            j2 = (*canopy(t, u + 0.1)[:2], canopy(t, u + 0.1)[2] - 0.998)
            f.rail(j0, j2, 0.109, WHITE)
            f.rail(j2, j1, 0.109, WHITE)
            if previous is not None:
                f.rail(previous, j2, 0.149, WHITE)
            previous = j2
        if i in (4, 7, 10, 13, 16, 19):
            tri(*[f.p(*p) for p in [canopy(a, 0), canopy(b, 0), base]], NAVY, f.key)
    f = view(101.4, 82.115, 55186)
    course(f, 0, 0.87, 9.597, 23.72, 0.968, 0.981, NAVY)
    label(f, "JM FINN STAND", 0, -0.153, 9.771, 11.765, 0.642, LAMP)


def sash(f, x, z, w, h, n=3, y=0, m=GLASS):
    course(f, x, y, z - 0.087, w + 0.194, 0.219, h + 0.196, LIME)
    panel(f, x, y - 0.23, z, w, h, m)
    for i in range(1, n):
        panel(f, x + w * (i / n - 0.5), y - 0.249, z, 0.059, h, WHITE)
    panel(f, x, y - 0.258, z + 0.746 * h, w, 0.072, WHITE)
    course(f, x, y - 0.182, z - 0.119, w + 0.369, 0.208, 0.141, WHITE)


def balustrade(f, x, y, z, w):
    f.block(x, y, z + 0.937, w, 0.087, 0.084, STEEL)
    f.block(x, y, z + 0.426, w, 0.058, 0.06, IRON)
    n = round(w / 0.185)
    for i in range(n):
        panel(f, x + w * ((i + 0.5) / n - 0.5), y, z, 0.038, 0.948, IRON)
    for i in range(0, n, 11):
        f.block(x + w * (i / n - 0.5), y, z, 0.064, 0.063, 0.973, IRON)


def balcony(f, x, y, z, w, d):
    course(f, x, y, z - 0.469, w, d, 0.512, LIME)
    course(f, x, y - d, z - 0.376, w + 0.144, 0.118, 0.235, WHITE)
    balustrade(f, x, y - d, z, w)
    for i in [-1, 1]:
        u = x + i * w / 2
        g = f.child(u, y - d, pi / 2)
        balustrade(g, d / 2, 0, z, d)


def clock(f):
    for i, (r, m) in enumerate([(1.722, LIME), (1.61, WHITE), (1.289, IRON), (1.192, LAMP)]):
        disk(f, 0, -0.115 - i * 0.068, 0, r, m, 40)

    def p(t, r):
        return sin(t * tau / 60) * r, -0.429, cos(t * tau / 60) * r

    for i in range(60):
        ribbon(f, p(i, 1.022 if not i % 5 else 1.082), p(i, 1.135), 0.026, IRON)
        if not i % 5:
            x, y, z = p(i, 0.897)
            letters(
                f.child(x, y, pi / 2),
                str(i // 5 or 12),
                0,
                0,
                z - 0.113,
                0.159 if i < 50 and i else 0.284,
                0.226,
                IRON,
                weight=0.14,
            )
    for i, r in [(50, 0.935), (16, 0.672)]:
        ribbon(f, (0, -0.474, 0), (p(i, r)[0], -0.474, p(i, r)[2]), 0.082, IRON)
    disk(f, 0, -0.508, 0, 0.099, GOLD)
    for i in [-1, 1]:
        f.block(1.367 * i, 0.018, -0.684, 0.48, 0.64, 0.98, LIME)
        disk(f, i * 1.324, -0.362, -0.682, 0.253, WHITE)


def hipped(f, x, y, z, w, d, h):
    p = [
        (x - w / 2, y - d / 2, z),
        (x + w / 2, y - d / 2, z),
        (x + w / 2, y + d / 2, z),
        (x - w / 2, y + d / 2, z),
    ]
    u = max(0, w - d) / 2
    v = max(0, d - w) / 2
    q = [(x + i * u, y + j * v, z + h) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    for i in range(4):
        if q[i] == q[i - 1]:
            tri(f.p(*p[i - 1]), f.p(*p[i]), f.p(*q[i]), BROWN, f.key)
        else:
            f.face(p[i - 1], p[i], q[i], q[i - 1], BROWN)
        f.rail(p[i], q[i], 0.109, RED)
    for j in range(1, 23):
        t = j / 23
        for i in range(4):

            def course_at(k, t=t):
                return tuple(a + (b - a) * t for a, b in zip(p[k], q[k]))

            girder(f, course_at(i - 1), course_at(i), 0.054, BRICK)
    f.rail(q[0], q[2], 0.136, LEAD)


def cupola(f, x, y):
    f.lathe(
        x, y, [(18.121, 0.924), (21.84, 0.893), (21.92, 1.023), (22.157, 0.84), (24.022, 0.821)], BRICK, 12
    )
    for h, m in [(21.782, LIME), (23.656, WHITE), (25.439, LIME)]:
        f.lathe(x, y, [(h, 0.944), (h + 0.173, 1.067), (h + 0.234, 1.069)], m, 12)
    for j in range(8):
        a = tau * j / 8
        u, v = x + 0.765 * sin(a), y + 0.765 * cos(a)
        f.lathe(u, v, [(23.773, 0.159), (24.058, 0.116), (25.263, 0.104), (25.482, 0.163)], WHITE, 7)
    f.lathe(
        x, y, [(25.511, 1.031), (25.78, 1.024), (26.267, 0.781), (26.694, 0.286), (26.734, 0.134)], LEAD, 16
    )
    f.lathe(x, y, [(26.718, 0.08), (27.854, 0.032)], GOLD, 7)


def pavilion():
    f = OVAL.child(0, -82.94, pi, key=55206)
    f.block(0, 8.156, 2.693, 46.39, 15.941, 10.214, BRICK)
    f.block(0, 12.64, 16.96, 29.132, 7.141, 5.339, BRICK)
    balcony(f, 0, 0.398, 5.379, 46.37, 8.384)
    # The main balcony, protected sight screen, seating steps and arch gallery.
    for i in range(9):
        u = -18.68 + 4.672 * i
        f.block(u, -6.124, 3.172, 0.253, 0.473, 1.896, STEEL)
        for s in [-1, 1]:
            f.rail((u, -6.124, 4.032), (u + s * 1.052, -6.124, 4.935), 0.137, WHITE)
    course(f, 0, -10.63, 0.485, 21.73, 0.57, 4.261, 130)
    for z in [0.472, 4.677]:
        course(f, 0, -10.712, z, 21.816, 0.536, 0.139, STEEL)
    for j in [-1, 1]:
        label(f, "SURREY", 16.606 * j, -8.199, 4.987, 5.44, 0.278, IRON)
    for i in range(5):
        x = 4.916 * (i - 2)
        y = -0.088
        panel(f, x, y, 8.23, 4.129, 2.42, GLASS)
        edge = band(f, x, 0.021, 10.607, 2.067, 1.523, 0.212, 0.402, LIME, False, 9)
        for p, q in adjacent(edge):
            tri(f.p(x, y, 10.607), f.p(p[0], y, p[1]), f.p(q[0], y, q[1]), GLASS, f.key)
        for s in [-1, 1]:
            course(f, x + s * 2.185, 0.122, 8.091, 0.333, 0.499, 2.542, LIME)
            panel(f, x + s * 0.689, y - 0.035, 8.237, 0.082, 2.368, WHITE)
        panel(f, x, y - 0.031, 10.548, 4.19, 0.092, WHITE)
        sash(f, x, 5.417, 3.503, 2.131)
    balcony(f, 0, 0.026, 8.191, 26.14, 1.776)
    balcony(f, 0, 0.057, 12.918, 26.813, 1.878)
    for j in range(6):
        u = (j - 2.5) * 4.913
        f.lathe(
            u,
            -0.426,
            [
                (8.115, 0.231),
                (8.397, 0.22),
                (8.626, 0.143),
                (11.874, 0.135),
                (12.047, 0.245),
                (12.501, 0.256),
            ],
            LIME,
            12,
        )
        f.rail((u, -0.399, 11.78), (u, -1.662, 12.557), 0.109, WHITE)
    # Slender timber balusters and side returns to the gallery seats.
    for k in [-1, 1]:
        for x in [k * 11.962, k * 7.288, k * 2.592]:
            f.rail((x, 4.293, 16.277), (x, 4.293, 22.106), 0.117, WHITE)
    # Central upper gallery recessed behind the eaves.
    f.block(0, 7.911, 12.817, 26.564, 2.708, 4.479, IRON)
    f.block(0, 12.49, 12.879, 26.684, 7.113, 4.409, BRICK)
    for j in range(5):
        sash(f, (j - 2) * 4.732, 17.642, 4.52, 3.781, 4, 9, GLASS)
    for k in range(2):
        lower = 5.531 if not k else 13.182
        rows = 7 if not k else 10
        y = -7.452 if not k else -1.546
        span = 45.559 if not k else 25.696
        for i in range(rows):
            xlim = span / 2
            h = lower + i * 0.371
            f.block(0, y + 0.81 * i, h - 0.407, span, 0.819, 0.406, LIME)
            n = round(span / 0.55)
            for j in range(n):
                x = (j + 0.5) * span / n - xlim
                if abs(x) < 0.579 or (not k and abs(abs(x) - 13) < 0.649):
                    continue
                panel(f, x, y + 0.81 * i + 0.171, h + 0.166, 0.479, 0.521, NAVY)
                f.face(
                    (x - 0.241, y + 0.81 * i - 0.155, h + 0.311),
                    (x + 0.241, y + 0.81 * i - 0.155, h + 0.311),
                    (x + 0.241, y + 0.81 * i + 0.169, h + 0.311),
                    (x - 0.241, y + 0.81 * i + 0.169, h + 0.311),
                    NAVY,
                )
    for z, text in [(8.011, "SURREY COUNTY CRICKET CLUB"), (12.642, "MICKY STEWART MEMBERS PAVILION")]:
        course(f, 0, -1.827, z - 0.284, 23.64, 0.175, 0.571, STRAW)
        label(f, text, 0, -2.041, z - 0.184, 18.765, 0.349, IRON)
    f.block(0, 7.802, 21.949, 29.821, 18.453, 0.462, INK)
    hipped(f, 0, 7.8, 22.369, 30.068, 18.525, 3.402)
    clock(f.child(0, -1.41, z=22.984))
    for i in [-1, 0, 1]:
        x = i * 5.168
        f.lathe(x, 7.88, [(25.739, 0.072), (30.77, 0.032)], WHITE, 7)
        for j in range(4):
            a, b = j * 0.65, (j + 1) * 0.65

            def corner(t, h, x=x):
                return x + t, 7.86 + 0.219 * sin(t * 3), h - 0.18 * t / 2.6 + 0.095 * cos(t * 3)

            f.face(
                corner(a, 29.053), corner(b, 29.053), corner(b, 30.66), corner(a, 30.66), NAVY if i else WHITE
            )
    for s in [-1, 1]:
        x = 18.14 * s
        g = f.child(x, -1.618)
        g.block(0, 8.789, 5.266, 9.454, 17.594, 16.104, BRICK)
        hipped(g, 0, 8.753, 21.419, 9.714, 17.943, 3.508)
        cupola(g, -s * 4.524, 0.48)
        for u in [-3.859, 3.859]:
            course(g, u, 0, 8.214, 0.581, 0.572, 13.041, RED)
            g.lathe(u, -0.417, [(21.21, 0.297), (21.851, 0.217), (22.156, 0.154), (22.724, 0.074)], LIME, 8)
        for z in [8.254, 12.457, 16.533, 20.897]:
            course(g, 0, 0, z, 9.658, 0.686, 0.215, LIME)
            course(g, 0, -0.07, z + 0.215, 9.767, 0.656, 0.089, WHITE)
        for j in range(3):
            z = 8.731 + 4.041 * j
            for u in [-1.553, 1.553]:
                sash(g, u, z, 2.855, 1.569, 3, -0.024)
            z += 1.83
            if j == 2:
                for u in [-2.045, 0, 2.045]:
                    sash(g, u, z, 1.45, 1.316, 2)
            else:
                course(g, 0, 0, z, 6.501, 0.442, 1.525, NAVY)
                label(
                    g,
                    "SURREY" if not j else "1845",
                    0,
                    -0.49,
                    z + 0.439,
                    4.891 if not j else 2.49,
                    0.714,
                    LAMP,
                )
        balcony(g, 0, 0.035, 8.166, 8.545, 1.277)
        h = g.child(s * 4.729, 8.764, s * pi / 2)
        for j in range(4):
            for z in [9.28, 13.46, 17.532]:
                sash(h, (j - 1.5) * 3.696, z, 2.551, 1.991)
    # Street face, upper sash bands, central members' entrance and bridge to each wing.
    g = f.child(0, 16.283, pi, key=55207)
    course(g, 0, 0.114, 0.092, 46.287, 0.199, 8.553, BRICK)
    for i in range(11):
        x = (i - 5) * 4.104
        course(g, x + 1.831, -0.12, 0.269, 0.291, 0.249, 20.548, RED)
        for z in [1.263, 5.375, 9.263, 13.44, 17.537]:
            if z < 5 and abs(x) < 5:
                continue
            sash(g, x, z, 2.446, 2.414, 3, -0.123)
    for z in [4.381, 8.621, 12.993, 16.941, 20.674]:
        course(g, 0, 0.02, z, 46.446, 0.432, 0.226, LIME)
    for j in [-1, 0, 1]:
        sash(g, 3.267 * j, 0.284, 2.763, 3.411, 3, -0.126, DARK)
    course(g, 0, -0.116, 4.091, 12.16, 1.676, 0.661, LIME)
    for j in [-3, -1, 1, 3]:
        g.lathe(
            1.765 * j,
            -1.311,
            [(0.162, 0.374), (0.454, 0.335), (0.597, 0.226), (3.694, 0.213), (3.934, 0.37), (4.157, 0.388)],
            LIME,
            11,
        )
    label(g, "MEMBERS ENTRANCE", 0, -1.854, 4.235, 8.085, 0.388, IRON)


def wings():
    r = lambda t: radius(t) + 5.19
    inner = lambda t: min(rim(t) - 1.05, r(t) + 6.777)
    for q, start, n in [(0, 210, 6), (1, 285, 9)]:
        for i in range(n):
            a = start + i * 7.5
            b = a + 7.5
            f = OVAL.child(0, 0, key=55208 + i + 10 * q)
            h = 16.47 if q else 14.66
            suites(f, a, b, inner, rim, 9.14, h, r, 2, BRICK, start + n * 7.5)
            if q:
                suites(
                    f,
                    a,
                    b,
                    lambda t: inner(t) + 0.68,
                    lambda t: rim(t) - 0.215,
                    h + 0.064,
                    20.291,
                    lambda t: r(t) + 0.534,
                    1,
                    BRICK,
                    start + n * 7.5,
                )
                seating(f, a, b, lambda t: inner(t) + 0.81, 20.619, 5, 0.734, 0.369, GREEN, paired=True)
            else:
                slope(f, a, b, lambda t: r(t) - 1.957, rim, h + 0.274, h + 1.32, WHITE)
                f.rail(polar(a, r(a) - 1.871, h + 0.249), polar(b, r(b) - 1.871, h + 0.249), 0.282, STEEL)
                f.rail(polar(a, inner(a), 8.83), polar(a, inner(a), h + 1.11), 0.213, WHITE)
            for j in (0, 1):
                t = a + (j + 0.111) * 3.77
                f.rail(polar(t, r(t) + 3, 3.84), polar(t, r(t) + 3, 9.146), 0.352, LIME)
                f.rail(polar(t, r(t) + 3, 7.406), polar(t, r(t) + 0.278, 8.655), 0.181, WHITE)
    for t in [25.8, 177.5]:
        f = view(t, rim(t) - 1.81, 55227)
        for x in [-8.252, 8.252]:
            f.block(x, 0, 3.516, 0.367, 0.413, 12.084, STEEL)
        course(f, 0, 0.316, 9.57, 18.97, 0.893, 7.599, IRON)
        panel(f, 0, -0.631, 10.044, 18.212, 6.586, DARK)
        label(f, "THE OVAL", 0, -0.715, 13.758, 12.517, 1.576, LAMP)
        label(f, "SURREY CCC", 0, -0.721, 11.017, 8.117, 0.967, WHITE)
    # Separate reception facade along the rear of the sweeping stand.
    for i in range(12):
        a = 71 + i * 5.65
        b = a + 5.65
        g, w = front(OVAL, polar(a, rim(a) + 1.24), polar(b, rim(b) + 1.24), 55228)
        course(g, w / 2, 2.21, 0.104, w, 2.309, 10.749, STONE)
        for z in [0.223, 4.518]:
            sash(g, w / 2, z + 0.106, w - 0.627, 3.694, 6, -0.149, GLASS)
        course(g, w / 2, -0.152, 8.678, w, 0.186, 1.945, NAVY)
        if i in (4, 5, 6):
            label(g, ["THE", "KIA", "OVAL"][i - 4], w * 0.5, -0.427, 9.014, 5.293, 1.163, LAMP)
        for x in [0.331, w - 0.331]:
            g.rail((x, -0.522, 0.148), (x, -0.494, 11.246), 0.212, WHITE)
        course(g, w / 2, 0.144, 4.177, w, 1.369, 0.377, WHITE)


def floodlights():
    for i, t in enumerate((38, 153, 233, 322)):
        f = view(t, rim(t) - 0.932, 55236 + i)
        f.lathe(
            0,
            0,
            [
                (0.128, 0.897),
                (10.37, 0.866),
                (10.626, 0.726),
                (25.019, 0.71),
                (25.459, 0.539),
                (42.793, 0.478),
            ],
            LEAD,
            13,
        )
        for z, r in [(10.39, 0.92), (25.044, 0.761), (38.24, 0.612), (41.79, 0.606)]:
            f.lathe(0, 0, [(z, r), (z + 0.169, r)], WHITE, 12)
        f.block(0, 0.788, 41.328, 9.203, 1.22, 0.122, IRON)
        for j in [-1, 1]:
            f.rail((0, 0.012, 38.415), (j * 3.797, 0.227, 41.454), 0.238, LEAD)
            f.rail((0, 0.019, 41.696), (j * 4.41, 0.029, 46.922), 0.156, STEEL)
        for x in [-4.456, -2.251, 0, 2.251, 4.456]:
            f.block(x, 0.219, 41.414, 0.099, 0.102, 5.916, IRON)
        for j in range(7):
            z = 41.927 + j * 0.819
            f.block(0, 0, z, 9.224, 0.282, 0.155, STEEL)
            for k in range(12):
                x = (k - 5.5) * 0.756
                course(f, x, 0.069, z - 0.314, 0.693, 0.522, 0.673, INK)
                disk(f, x, -0.465, z, 0.31, STEEL, 9)
                disk(f, x, -0.489, z, 0.253, LAMP, 9)


def girder(f, p, q, width, m):
    """Two intersecting webs for the narrowest wrought-iron lattice bars."""
    _x, _y, _z = p
    dx, dy, dz = (b - a for a, b in zip(p, q))
    r = hypot(dx, dy)
    h = hypot(r, dz)
    u = (-dy / r, dx / r, 0) if r else (1, 0, 0)
    v = (-u[1] * dz / h, u[0] * dz / h, r / h)
    for d in (u, v):

        def k(pt, a, d=d):
            return tuple(b + a * c * width * 0.5 for b, c in zip(pt, d))

        f.face(k(p, -1), k(q, -1), k(q, 1), k(p, 1), m)


def gasholder():
    f = GAS
    # Historic open guide frame with the four lifts telescoped down at the base.
    f.lathe(0, 0, [(0.096, 32.294), (0.546, 32.294), (0.828, 31.683), (1.211, 31.619)], BROWN, 72)
    for i in range(4):
        r = 31.117 - i * 0.314
        h = 1.435 + 0.332 * i
        f.lathe(0, 0, [(0.873, r), (h, r), (h + 0.141, r + 0.092)], METAL, 72)
    f.lathe(
        0,
        0,
        [(2.557, 29.881), (2.981, 29.732), (3.647, 24.863), (4.559, 17.419), (4.934, 8.725), (5.051, 0.682)],
        183,
        72,
    )
    for i in range(24):
        a, b = i * 15, (i + 1) * 15
        g = f.child(*polar(a, 31.79)[:2], radians(a - 90), key=55251 + i)
        g.block(0, 0, 0.185, 1.198, 2.308, 0.929, IRON)
        for sign in [-1, 1]:
            for y in [-0.853, -0.437, 0, 0.437, 0.853]:
                g.block(sign * 0.481, y, 1.103, 0.084, 0.086, 0.137, STEEL)

        def span(z):
            return 0.909 - (min(z, 13.64) * 0.018) - max(z - 27.217, 0) * 0.0218

        # The inserted middle section is untapered. A T of three continuous chords
        # carries the paired St Andrew's crosses in each shrinking lattice panel.
        for j, (lo, hi, n) in enumerate([(1.101, 13.64, 7), (13.64, 27.217, 9), (27.217, 40.032, 11)]):

            def node(k, d, s=0, lo=lo, hi=hi, n=n):
                z = lo + (hi - lo) * k / n
                return s * span(z) * 0.428, d * span(z), z

            for d, s in [(1, -1), (1, 1), (-1, 0)]:
                g.rail(node(0, d, s), node(n, d, s), 0.181, METAL)
            for k in range(n):
                for t in [-1, 0]:
                    girder(g, node(k, -1 if t else 1), node(k + 1, 1 if t else -1), 0.101, METAL)
                girder(g, node(k, 1, -1), node(k + 1, 1, 1), 0.083, METAL)
                girder(g, node(k, 1, 1), node(k + 1, 1, -1), 0.078, METAL)
                girder(g, node(k, -1), node(k, 1), 0.122, METAL)
            g.block(0, 0, hi - 0.39, 0.552, span(hi) * 2.41, 0.692, METAL)

            # Three hoops with cross-braced girders. Each hoop has two main panels.
            def point(k, h, a=a, b=b):
                return tuple(v + (w - v) * k for v, w in zip(polar(a, 31.83, h), polar(b, 31.83, h)))

            for h in [hi - 0.724, hi - 0.035]:
                f.rail(point(0, h), point(1, h), 0.169, METAL)
            for k in range(5):
                v = k / 5
                girder(f, point(v, hi - 0.73), point(v, hi), 0.114, METAL)
            div = 4 if j == 1 else 2
            for k in range(div):
                for h0, h1 in [(-0.704, -0.056), (-0.056, -0.704)]:
                    girder(f, point(k / div, hi + h0), point((k + 1) / div, hi + h1), 0.112, METAL)
            for k in range(2):
                h0, h1 = lo + k * (hi - lo) / 2, lo + (k + 1) * (hi - lo) / 2
                for h, t in [(h0, h1), (h1, h0)]:
                    girder(f, point(0, h - 0.12), point(1, t - 0.12), 0.105, IRON)
                girder(
                    f, point(0.482, (h0 + h1) / 2 - 0.12), point(0.518, (h0 + h1) / 2 - 0.12), 0.155, METAL
                )
        g.rail((0, -0.399, 39.96), (0, -0.618, 40.99), 0.123, IRON)
        g.rail((0, 0.394, 39.917), (0, -0.599, 40.927), 0.118, METAL)
        girder(f, polar(a, 29.677, 3.041), polar(a, 16.94, 4.666), 0.084, METAL)
        girder(f, polar(a, 16.94, 4.666), polar(a, 0.676, 5.161), 0.083, METAL)
        for h in [0.298, 0.768, 1.313]:
            f.rail(polar(a, 32.944, h), polar(b, 32.944, h), 0.055, IRON)
        for j in range(12):
            t = a + (b - a) * j / 12
            girder(f, polar(t, 32.924, 0.161), polar(t, 32.924, 1.427), 0.049, IRON)


def run():
    pitch()
    terraces()
    vauxhall()
    pavilion()
    wings()
    floodlights()
    gasholder()
