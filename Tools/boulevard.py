"""Electric Boulevard. Site coordinates in metres along the shopping street to the Tube."""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin
from random import Random

import shapely as sh
from shapely.geometry.polygon import orient

import mesh
from bank_forms import Frame as Sign
from battersea import ANGLE, pos
from district import data
from fulham import Frame
from lettering import letters
from riverside import crown, understorey, spray

GARDENS, EAST, WEST, OFFICE = 943640613, 943640614, 943640615, 1289648053
EXCLUDE = {GARDENS, EAST, WEST, OFFICE}
F = Frame(*pos(-28, -133, 0)[:2], ANGLE - 0.837, 60400)
GLASS, DARK, IRON, SILVER, WHITE = 207, 228, 204, 227, 222
PEARL, TIN, LAMP, GILT, TEAL = 206, 229, 214, 217, 216
STONE, PAVING, SHOP, WOOD, ROOF = 212, 105, 231, 208, 19
BASE, WALK, STREET = 10.57, 4.82, 0.132
CAMERAS = [
    F.view("Battersea Roof Gardens", (85, -242, 128), (78, -1, 24), 34),
    F.view("JOIA rooftop", (-3, -41, 76), (-14, 4, 52), 44),
    F.view("Electric Boulevard shops", (71, 9, 1.89), (30, 2, 4.24), 64),
    F.view("Prospect Place", (177, 29, 39), (53, 40, 23), 44),
    F.view("Upper promenade", (99, 6.12, 6.62), (121, 0.95, 7.15), 66),
    F.view("50 Electric Boulevard", (109, 46, 18), (182, 17, 18), 55),
    F.view("The roof walk", (47, -10.32, 55.37), (19, -11, 53.45), 61),
    F.view("Zara at Prospect Place", (27, 16, 2), (44, 26, 7.5), 57),
]


def local(p):
    x, y = p[0] - F.x, p[1] - F.y
    return (x * F.c + y * F.s, -x * F.s + y * F.c)


def sites():
    return {
        i: sh.Polygon([local(q) for q in r[0]])
        for i, r, *_ in data()["buildings"]
        if i in EXCLUDE
    }


def edge(a, b, k):
    return F.at(*a, atan2(b[1] - a[1], b[0] - a[0]), k), dist(a, b)


def perimeter(p):
    return list(orient(p, sign=1).exterior.coords)[:-1]


def skin(xy, z):
    return [F.p(*p, z) for p in xy]


def ring(p, z, m, key):
    for t in sh.get_parts(p):
        if t.is_empty or t.area < 0.003:
            continue
        mesh.cap(
            [skin(list(r.coords)[:-1], z) for r in (t.exterior, *t.interiors)],
            m,
            F.k + key,
        )


def cut(p, z, h, m, key, top=None):
    for t in sh.get_parts(p):
        if t.is_empty or t.area < 0.003:
            continue
        for r in (t.exterior, *t.interiors):
            xy = list(r.coords)[:-1]
            mesh.shell(skin(xy, z), skin(xy, h), m, F.k + key)
    if top is not None:
        ring(p, h, top, key)


def label(f, s, x, y, z, width, h, mat):
    u, v, _ = f.p(x, y, z)
    letters(Sign(u, v, f.a + pi / 2, key=f.k), s, 0, 0, z, width, h, mat, weight=0.105)


def driveways():
    # Footway and carriageway under the north cantilever. The retail mapping
    # also puts the southern station stairs underneath the office return.
    offsets = {
        985461096: 1.44,
        1464005055: 1.29,
        1278291935: 3.89,
        1278291936: 1.49,
        1319920845: 2.73,
        1464005048: 1.5,
        1464005050: 1.5,
        1464005051: 1.5,
        1464005049: 1.45,
    }
    return sh.union_all(
        [
            sh.LineString([local(q) for q in p]).buffer(offsets[i], quad_segs=4)
            for i, p, *_ in data()["roads"]
            if i in offsets
        ]
    )


def podium(p, key, mask):
    # Existing shop fittings rise to 4.31 m. Retain their displays and avoid
    # opaque-wall intersections with awnings, door recesses and lettering.
    shadow = p.buffer(-0.075, join_style=2, mitre_limit=1.08)
    if key == 2:
        shadow = shadow.difference(sh.box(201.4, 15.86, 219, 48))
    ground = shadow.difference(mask)
    cut(ground, -0.049, WALK - 0.34, SHOP, key, DARK)
    cut(shadow, WALK - 0.34, WALK, IRON, key, TIN)
    cut(shadow, WALK, BASE - 0.52, GLASS, key)
    cut(shadow, BASE - 0.52, BASE - 0.04, IRON, key, IRON)
    ring(shadow, WALK - 0.342, DARK, key)
    for t in sh.get_parts(shadow):
        for a, b in pairwise(list(orient(t).exterior.coords)):
            f, w = edge(a, b, key)
            if w < 0.62:
                continue
            # Continuous shadow lines, brushed aluminium frames and frit bands.
            f.b(w / 2, -0.095, WALK + 0.05, w, 0.192, 0.128, TIN)
            f.wall(w / 2, -0.042, 8.9, w, 0.095, SILVER)
            n = max(1, round(w / 1.79))
            for j in range(n):
                f.b(
                    (j + 0.5) * w / n,
                    -0.084,
                    WALK + 0.178,
                    0.077,
                    0.173,
                    BASE - WALK - 0.58,
                    DARK,
                )
    for t in sh.get_parts(ground):
        for a, b in pairwise(list(orient(t).exterior.coords)):
            f, w = edge(a, b, key)
            if w < 0.49:
                continue
            f.wall(w / 2, -0.016, 0.091, w, 0.261, TIN)
            f.wall(w / 2, -0.022, 3.86, w, 0.61, IRON)
            n = max(1, round(w / 1.75))
            for j in range(n):
                f.wall(j * w / n, -0.046, 0.179, 0.069, 3.81, SILVER)
            if w > 2.2:
                f.wall(w / 2, -0.042, 3.68, w, 0.059, DARK)


def shop(a, b, title, key, paint, sign=LAMP, door=0.78, upper=False):
    f, w = edge(a, b, key)
    z = WALK if upper else 0.133
    # Full-depth returns at entrance jambs with transom, push plates and paired pulls.
    x = door * w
    f.b(x, -0.116, z + 0.01, 2.36, 0.197, 3.27, DARK)
    for s in (-1, 1):
        f.wall(x + s * 0.537, -0.246, z + 0.111, 0.976, 2.954, 235)
        f.b(x + s * 0.123, -0.305, z + 0.811, 0.042, 0.104, 0.78, SILVER)
        f.b(x + s * 1.12, -0.188, z, 0.151, 0.197, 3.19, paint)
    f.b(w / 2, -0.117, z + 3.155, w, 0.31, 0.922, paint)
    f.b(w / 2, -0.331, z + 3.027, w, 0.659, 0.132, DARK)
    f.flat(w / 2, -0.542, z + 3.016, w * 0.9, 0.062, LAMP)
    label(
        f,
        title,
        w / 2,
        -0.284,
        z + 3.394,
        min(w - 0.51, len(title) * 0.51),
        0.456,
        sign,
    )
    for q in (0.08, w - 0.08):
        f.b(q, -0.129, z, 0.154, 0.286, 3.157, paint)
    # Narrow projecting return signs, legible in either direction.
    post = 0.70 if x > w * 0.5 else w - 0.69
    for dz in (2.62, 2.958):
        f.b(post, -0.552, z + dz, 0.054, 0.921, 0.042, IRON)
    f.b(post, -0.93, z + 2.47, 0.101, 0.62, 0.606, paint)
    for a in (-pi / 2, pi / 2):
        label(f.at(post, -0.93, a), title[0], 0, -0.059, z + 2.592, 0.24, 0.335, sign)


def stores(s):
    r = perimeter(s[GARDENS])
    for j, name, k, mat in (
        (52, "BOOTS", 10, 215),
        (38, "MASSIMO DUTTI", 11, DARK),
        (35, "OSEYO", 12, IRON),
        (33, "LEON", 13, 223),
        (31, "DAVID CLULOW", 14, DARK),
    ):
        shop(r[j], r[j + 1], name, k, mat)
    shop(r[24], r[25], "KOA", 15, IRON, GILT, 0.26, True)
    g = perimeter(s[EAST])
    shop(g[37], g[38], "TASHAS", 16, 203, DARK)
    # Keep the original eight named retailers and the shop light-pool coordinates.
    # Extend Zara's double-height front up to the first crease of the white veil.
    f, w = edge(*perimeter(s[WEST])[:2], 17)
    f.b(w / 2, -0.194, WALK, w, 0.479, 4.92, 203)
    for x in (w * 0.16, w * 0.84):
        f.wall(x, -0.46, WALK + 0.31, 2.57, 4.23, 235)
        f.wall(x, -0.47, WALK + 0.31, 0.08, 4.23, DARK)
    label(f, "ZARA", w / 2, -0.456, WALK + 1.651, 4.17, 1.24, DARK)
    # The office rises over a bank of public steps at the south end.
    f, w = edge(*perimeter(s[OFFICE])[12:14], 18)
    f.b(w / 2, -0.05, 0, w - 0.27, 0.14, 4.036, DARK)
    label(f, "50", w / 2, -0.146, 1.04, 2.13, 1.65, LAMP)


def rounded(p):
    r = perimeter(p)
    out = []
    for i, b in enumerate(r):
        a, c = r[i - 1], r[(i + 1) % len(r)]

        def blend(x, y, t):
            return tuple(x[j] * (1 - t) + y[j] * t for j in (0, 1))

        u, v = blend(a, b, 0.5), blend(b, c, 0.5)
        n = max(2, round((dist(a, b) + dist(b, c)) / 6.32))
        for k in range(n):
            t = k / n
            out.append(blend(blend(u, b, t), blend(b, v, t), t))
    return out


def serpentine(p, office=False):
    # A continuous winter garden skin below a rolling, projecting balcony lip.
    k = 2 if office else 0
    steps = 11 if office else 13
    step = (54.8 - BASE) / steps if office else 3.17
    top = BASE + steps * step
    r = rounded(p)
    n = len(r)
    normal = []
    depth = []
    for j, (x, y) in enumerate(r):
        a, b = r[j - 1], r[(j + 1) % n]
        normal.append(((b[1] - a[1]) / dist(a, b), (a[0] - b[0]) / dist(a, b)))
        if office:
            d = 0.39 + 1.23 * (0.5 + 0.5 * sin(0.134 * x + 0.047 * y)) ** 3
            if x > 210:
                d = 0.31
        else:
            d = 0.326 + 1.31 * (0.5 + 0.5 * cos(0.108 * x - 0.049 * y)) ** 2
            if x < 8 and y > -10:
                d = 0.37
        depth.append(d)

    def rim(j, d):
        a, b = r[j]
        u, v = normal[j]
        return (a + u * d, b + v * d)

    def line(s):
        return [rim(j, d) for j, d in enumerate(s)]

    def band(r0, z0, r1, z1, mat):
        mesh.shell(skin(r0, z0), skin(r1, z1), mat, F.k + k)

    inner = line([-0.41 for _ in r])
    outer = line(depth)
    winter = line([0.116 for _ in r])
    band(inner, BASE - 0.11, inner, top, GLASS)
    mesh.cap([skin(inner, BASE - 0.13)], IRON, F.k + k)
    for j, b in enumerate(inner):
        a = inner[j - 1]
        f, w = edge(a, b, k)
        mat = DARK if office else IRON
        # Full-height glazing beads give a continuous cadence in the long views.
        f.wall(w / 2, -0.045, BASE, 0.069, top - BASE, mat)
        f.b(0.011, -0.058, BASE, 0.097, 0.126, top - BASE, mat)
    for m in range(steps):
        z = BASE + m * step
        active = office or 2 <= m <= 10
        lip = outer if active else winter
        band(inner, z - 0.179, lip, z - 0.179, DARK)
        band(lip, z - 0.179, lip, z + 0.176, PEARL if active else SILVER)
        band(lip, z + 0.176, inner, z + 0.176, TIN)
        if active:
            # Smoked guard, upper slot and a bright return at the nosing.
            band(lip, z + 0.176, lip, z + 1.049, 191)
            band(lip, z + 1.049, lip, z + 1.119, SILVER)
    # Lift plant & sky lounge sit behind a deeper top band.
    band(inner, top - 0.57, winter, top - 0.57, DARK)
    band(winter, top - 0.57, winter, top, PEARL)
    mesh.cap([skin(winter, top)], ROOF if office else STONE, F.k + k)
    band(winter, top, winter, top + 0.165, TIN)
    band(winter, top + 1.02, winter, top + 1.104, SILVER)
    for j, (x, y) in enumerate(winter):
        mesh.shaft(*F.p(x, y, top), 1.055, 0.035, IRON, F.k + k, 4)
    return sh.Polygon(winter), top


def roof_garden(p, z):
    f = F.at(0, 0, index=5)
    rng = Random(577)
    # The light well separates the hotel's pool terrace from the longer residential walk.
    pool = f.at(-17.05, -1.71, pi / 2)
    pool.b(0, 0, z, 16.8, 5.85, 0.47, 203)
    pool.flat(0, 0, z + 0.483, 16.16, 5.3, 216)
    for x in (-8.27, 8.27):
        pool.b(x, 0, z + 0.474, 0.23, 5.74, 0.11, STONE)
        for y in (-0.28, 0.28):
            pool.bar((x, y, z + 0.5), (x, y, z + 1.18), 0.045, SILVER)
    for j in range(6):
        a = pool.at(-5.4 + j * 2.23, 4.74, 0.07)
        a.b(0, 0, z + 0.098, 0.75, 1.95, 0.19, WOOD)
        a.b(0, 0, z + 0.287, 0.72, 1.88, 0.136, WHITE)
        a.b(0, 0.69, z + 0.426, 0.624, 0.409, 0.105, 203)
    cafe = f.at(-3, 13.94, 0.49)
    cafe.b(0, 0, z, 10.98, 6.16, 2.87, GLASS)
    cafe.b(0, 0, z + 2.87, 12.36, 7.11, 0.37, PEARL)
    label(cafe, "JOIA", 0, -3.11, z + 1.05, 3.75, 0.9, LAMP)
    for i in range(5):
        cafe.b(-4.4 + i * 2.2, -3.107, z, 0.084, 0.127, 2.87, SILVER)

    # Fifty-five small multi-stem crowns, planted on alternating sides of a meandering walk.
    def axis(x):
        q = p.intersection(sh.LineString([(x, -35), (x, 18)])).bounds
        return (q[1] + q[3]) * 0.5 + 1.51 * sin(0.179 * x)

    centre = [(x, axis(x)) for x in range(11, 137, 2)]
    way = sh.LineString(centre)
    beds = (
        p.buffer(-1.03, quad_segs=2)
        .intersection(sh.box(7, -32, 142, 15))
        .difference(way.buffer(2.25, quad_segs=3))
    )
    cut(beds, z, z + 0.423, WOOD, 5, 47)
    ring(way.buffer(1.64, quad_segs=4), z + 0.029, 203, 5)
    for j in range(55):
        x = 11 + 2.287 * j + rng.uniform(-0.35, 0.35)
        y = axis(x) + (-1 if j % 2 else 1) * rng.uniform(3.93, 5.59)
        assert beds.contains(sh.Point(x, y))
        x0, y0, z0 = f.p(x, y, z + 0.427)
        h = rng.uniform(2.22, 4.05)
        crown(x0, y0, z0, h, 0.32 * h, f.k + j % 4, True)
        for a in range(20):
            stem = f.p(x + cos(a * 2.4) * 0.84, y + sin(a * 2.4) * 0.88, z + 0.423)
            spray(stem, a * 0.72, 0.58, 0.75, a * 0.29, 2048 + j * 24 + a)
    for j in range(1, len(centre) - 2, 3):
        a, b = centre[j : j + 2]
        g, w = edge(a, b, 6)
        g.b(0.1, -1.75, z, 0.105, 0.105, 0.57, IRON)
        g.b(0.1, -1.75, z + 0.57, 0.111, 0.112, 0.094, LAMP)
        if j % 2:
            for n in range(5):
                g.b(w / 2, 1.66 + n * 0.108, z + 0.419, 2.17, 0.096, 0.074, WOOD)
            for x in (0.25, w - 0.25):
                g.b(x, 1.87, z, 0.164, 0.482, 0.42, DARK)


def crease(p, key):
    # Each building has an independent folded silhouette. Fit the thin white
    # reveals to the ends of each glass pane, including where the wall leans.
    inset = p.buffer(-0.77, join_style=2, mitre_limit=1.28).simplify(0.79)
    floor = perimeter(inset)
    n = 12 if key == 3 else 11
    top = 49.6 if key == 3 else 46.6
    pitch = (top - BASE) / n
    points = []
    normals = []
    for i, b in enumerate(floor):
        a, c = floor[i - 1], floor[(i + 1) % len(floor)]
        m = max(1, round(dist(a, b) / 3.01))
        for j in range(m):
            u = j / m
            v = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            normals.append(((b[1] - a[1]) / dist(a, b), (a[0] - b[0]) / dist(a, b)))
            points.append(v)

    def displace(j, l):
        x, y = points[j]
        nx, ny = normals[j]
        ax, ay = normals[j - 1]
        s = (
            0.29
            + 0.55 * sin(0.096 * x + 0.23 * y + 0.53 * l)
            + 0.475 * cos(0.276 * x - 0.138 * y - 0.29 * l)
        )
        s *= min(
            1,
            dist(points[j - 1], points[j]) * 0.57,
            dist(points[(j + 1) % len(points)], points[j]) * 0.57,
        )
        return (x + 0.5 * (ax + nx) * s, y + 0.5 * (ay + ny) * s)

    def level(l):
        xy = [displace(j, l) for j in range(len(points))]
        assert sh.Polygon(xy).is_valid
        return xy

    low = level(0)
    cut(sh.Polygon(low), BASE - 0.21, BASE, DARK, key)
    for l in range(n):
        high = level(l + 1)
        z = BASE + l * pitch
        for j, b in enumerate(low):
            a, d, c = low[j - 1], high[j - 1], high[j]
            nx, ny = (b[1] - a[1]) / dist(a, b), (a[0] - b[0]) / dist(a, b)

            def pt(u, v, t=0, a=a, b=b, c=c, d=d, nx=nx, ny=ny, z=z):
                q = tuple(
                    ((1 - u) * a[k] + u * b[k]) * (1 - v)
                    + ((1 - u) * d[k] + u * c[k]) * v
                    for k in (0, 1)
                )
                return F.p(q[0] + nx * t, q[1] + ny * t, z + v * pitch)

            def plate(a, b, c, d, m, pt=pt):
                mesh.quad(pt(*a), pt(*b), pt(*c), pt(*d), m, F.k + key)

            base = 0.15 + 0.09 * cos(0.66 * j + 0.91 * l)
            cap = 0.89 + 0.043 * sin(2.7 * j + 0.83 * l)
            side = 0.12 + 0.09 * sin(0.81 * j + 0.41 * l)
            end = 0.904 + 0.042 * cos(0.47 * j + 0.51 * l)
            a1 = (side, base)
            a2 = (end, base)
            a3 = (end, cap)
            a4 = (side, cap)
            plate((0, 0), (1, 0), a2, a1, WHITE)
            plate((1, 0), (1, 1), a3, a2, 203)
            plate((1, 1), (0, 1), a4, a3, WHITE)
            plate((0, 1), (0, 0), a1, a4, PEARL)
            for u, v in ((a1, a2), (a2, a3), (a3, a4), (a4, a1)):
                plate(u, v, (*v, -0.218), (*u, -0.218), TIN)
            plate(
                (*a1, -0.218),
                (*a2, -0.218),
                (*a3, -0.218),
                (*a4, -0.218),
                235 if (l + 3 * j) % 7 == 3 else GLASS,
            )
            if dist(a, b) > 2.16:
                q = 0.48 + 0.06 * sin(0.34 * j + l)
                plate(
                    (q, base, -0.19),
                    (q + 0.028, base, -0.19),
                    (q + 0.028, cap, -0.19),
                    (q, cap, -0.19),
                    DARK,
                )
        low = high
    capline = sh.Polygon(low)
    ring(capline, top, TIN, key)
    cut(capline, top, top + 0.55, WHITE, key)
    # Taller folds end at different heights toward the roof garden.
    for i, t in enumerate(sh.get_parts(capline.buffer(-3.15, join_style=2))):
        cut(t, top, top + 1.96, GLASS, key, PEARL)
        cut(t.buffer(-2.57), top + 1.96, top + 2.45, TIN, key, ROOF)
        for j in range(4):
            x, y = t.representative_point().coords[0]
            f = F.at(x + j * 1.17 - 1.76, y, index=key)
            f.b(0, 0, top + 1.94, 1.04, 2.14, 1.23, SILVER)
            f.flat(0, 0, top + 3.18, 0.816, 1.82, DARK)
            for l in range(7):
                f.flat(0, -0.78 + l * 0.26, top + 3.21, 0.81, 0.074, SILVER)


def promenade(p):
    # Preserve the eight previously mapped shopfronts. Keep handrails back
    # from the drop at the curved upper deck, with an opening to the steps.
    r = perimeter(p)
    trace = sh.LineString(r[21:41]).reverse()
    outer = trace.offset_curve(4.27, quad_segs=4)
    inner = trace.offset_curve(-0.077, quad_segs=4)
    balcony = sh.Polygon(list(outer.coords) + list(inner.coords)[::-1])
    # A smooth junction at the head of the stair with a break in the guard.
    a, b = (13.31, 25.08), (21.65, 20.84)
    g, length = edge(a, b, 8)
    aa, bb = [local(g.p(length, s * 1.315, 0)) for s in (-1, 1)]
    landing = sh.Polygon(
        [aa, (20.41, 16.71), (21.02, 5.52), (24.82, 6.23), (24.98, 19.36), bb]
    )
    full = balcony.union(landing)
    cut(full, WALK - 0.346, WALK, PEARL, 7, PAVING)
    ring(full, WALK - 0.347, TIN, 7)
    for j, (u, v) in enumerate(pairwise(outer.coords)):
        f, w = edge(u, v, 7)
        if w >= 3.8 and not (19 < 0.5 * (u[0] + v[0]) < 25):
            pt = f.p(w / 2, -0.72, 0)
            mesh.shaft(*pt, WALK - 0.329, 0.158, IRON, f.k, 9)
            f.flat(w / 2, -1.69, WALK - 0.36, w * 0.47, 0.072, LAMP)
    for u, v in pairwise(perimeter(full) + perimeter(full)[:1]):
        m = sh.Point((u[0] + v[0]) * 0.5, (u[1] + v[1]) * 0.5)
        if trace.distance(m) < 0.24 or m.distance(sh.Point(b)) < 0.1:
            continue
        f, w = edge(u, v, 7)
        if w < 0.06:
            continue
        f.wall(w / 2, 0.04, WALK, w, 1.01, 191)
        f.b(w / 2, 0.041, WALK + 1.01, w, 0.075, 0.067, SILVER)
        n = max(1, round(w / 1.83))
        for i in range(n):
            f.b(i * w / n, 0.045, WALK, 0.058, 0.082, 1.01, SILVER)
    f, w = edge(a, b, 8)
    n = 28
    for x in (23.93,):
        mesh.shaft(*F.p(x, 15.52, 0), WALK - 0.32, 0.184, IRON, f.k, 9)
    for i in range(n):
        z = STREET + (i + 1) * (WALK - STREET) / n
        f.b((i + 0.5) * w / n, 0, STREET, w / n, 2.63, z - STREET, STONE)
    for s in (-1, 1):
        f.bar((0, s * 1.27, 1.12), (w, s * 1.27, WALK + 1.02), 0.071, SILVER)
        for i in range(0, n, 4):
            f.b(
                (i + 0.52) * w / n,
                s * 1.27,
                STREET + i * (WALK - STREET) / n,
                0.068,
                0.068,
                1.127,
                IRON,
            )


def run():
    s = sites()
    mask = driveways()
    for uid, key in ((GARDENS, 0), (OFFICE, 2), (EAST, 3), (WEST, 4)):
        podium(s[uid], key, mask)
    stores(s)
    roof_garden(*serpentine(s[GARDENS]))
    office_roof(*serpentine(s[OFFICE], True))
    crease(s[EAST], 3)
    crease(s[WEST], 4)
    promenade(s[GARDENS])
    street(s)


def office_roof(p, z):
    # Retain the existing surveyed lift plant toward the centre and keep
    # the lit rooflights to each side of the service route.
    f = F.at(0, 0, index=19)
    terrace = sh.box(157, 4, 183, 19).intersection(p.buffer(-0.9, quad_segs=2))
    ring(terrace, z + 0.02, 203, 19)
    for x, y in [(160, 7), (173, 5), (176, 12), (163, 11)]:
        f.b(x, y, z + 0.021, 2.27, 2.26, 0.59, IRON)
        f.flat(x, y, z + 0.62, 2.09, 2.08, 47)
        understorey(*f.p(x, y, z + 0.62), f.k)
        crown(*f.p(x, y, z + 0.62), 3.04, 1.15, f.k, True)
    for x in (169.4, 181, 190, 198.5):
        g = f.at(x, -0.85, 0.135)
        g.b(0, 0, z, 6.12, 3.57, 0.54, SILVER)
        g.flat(0, 0, z + 0.56, 5.89, 3.34, 191)
        for j in range(7):
            g.b(j * 0.93 - 2.79, 0, z + 0.56, 0.07, 3.42, 0.08, IRON)
    g = f.at(206, 20, -0.114)
    g.b(0, 0, z, 8.69, 24.22, 1.18, TIN)
    for j in range(12):
        g.flat(0, -10.88 + j * 1.97, z + 1.21, 8.1, 1.72, DARK)
        g.flat(0, -10.88 + j * 1.97, z + 1.223, 0.062, 1.72, SILVER)


def street(s):
    # The pedestrian surface follows the four footprints and stops short of
    # Circus Road South, Prospect Park and the Battersea Park Road track.
    area = sh.Polygon(
        [
            (0, 21),
            (9, 32),
            (27, 56),
            (42, 48),
            (91, 39),
            (112, 31),
            (154, 33),
            (185, 43),
            (207, 54),
            (212.6, 52),
            (213, 39),
            (208, 10),
            (164, 5),
            (143, -2),
            (90, -4),
            (45, -9),
            (6, -8),
        ]
    )
    paved = area.difference(sh.union_all(list(s.values())))
    ring(paved, STREET, PAVING, 20)
    centre = sh.LineString(
        [
            (8.9, 30.5),
            (42, 11),
            (59, 7.12),
            (76, 12),
            (91, 12.8),
            (119, 11.21),
            (130, 14.9),
            (144, 20.7),
            (171, 23.23),
            (181, 25.75),
            (200, 42.1),
            (211, 48.3),
        ]
    )
    for sign in (-1, 1):
        stripe = centre.offset_curve(sign * 1.8, quad_segs=5)
        ring(
            stripe.buffer(0.098, quad_segs=1).intersection(paved),
            STREET + 0.008,
            106,
            20,
        )
    # Seats, grilles and shrub collars surround the existing five mapped street trees.
    for j, (x, y, a) in enumerate(
        (
            (39.16, 21.52, -0.46),
            (56.15, 14.03, 0.21),
            (68.20, 18.58, 0.34),
            (79.55, 17.62, -0.04),
            (97.86, 21.42, -0.18),
        )
    ):
        if j in (1, 3):
            # Two mapped trunks are close to the nominal pedestrian band.
            # A flush grille preserves the useful walking width on either side.
            F.at(x, y, a, 21).flat(0, 0, 0.149, 1.54, 1.34, 110)
            continue
        f = F.at(x, y + 0.36, a + pi, 21)
        f.b(0, 0, 0.124, 3.82, 1.43, 0.283, STONE)
        f.flat(0, 0, 0.419, 3.54, 1.26, 47)
        for sign in (-1, 1):
            understorey(*f.p(1.09 * sign, 0, 0.43), f.k + j)
            f.b(1.46 * sign, -0.788, STREET, 0.115, 0.456, 0.39, IRON)
        for i in range(5):
            f.b(0, -0.665 - 0.098 * i, 0.519, 3.66, 0.091, 0.075, WOOD)
        f.wall(0, -0.731, 0.298, 3.11, 0.045, LAMP)
    for x, y in [
        (10, 8),
        (29, 9.01),
        (48, 4.61),
        (59, 1.39),
        (72, 4.7),
        (91, 9.65),
        (114, 4.28),
        (135, 11.96),
        (147, 17.02),
        (170, 19.24),
        (183, 35.88),
    ]:
        f = F.at(x, y, 0.15, 26)
        mesh.shaft(*f.p(0, 0, STREET), 5.58, 0.081, IRON, f.k, 8)
        mesh.shaft(*f.p(0, 0, STREET), 0.409, 0.174, TIN, f.k, 8)
        f.b(0, 0, 5.64, 0.257, 0.914, 0.095, DARK)
        for side in (-1, 1):
            f.flat(0, 0.275 * side, 5.626, 0.19, 0.294, LAMP)
