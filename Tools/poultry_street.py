"""The fork outside the clock tower. All the carriageways share Bank's
kerb and pavement mesh, including the channel through to Queen Victoria St."""

from math import atan2, pi, cos, sin
from shapely import Polygon, Point, LineString
from shapely.ops import substring
from poultry import site, BRASS, COPPER, GRIT, BUFF, TILE, LIME, LAWN, MOSS
from bank_forms import court, BLACK, TRIM, WHITE, IVORY, RED, SETTS, GUTTER, GRANITE, IRONWORK, CYCLE
from lettering import letters
from walbrook import cycle_stand


def path(*line):
    pts = []
    for x, y in line:
        a, b, _ = site.p(x, y)
        u, v = a - court.x, b - court.y
        pts.append((u * court.c + v * court.s, v * court.c - u * court.s))
    return pts


patch = Polygon(
    path(
        (-35, -11),
        (-15, -15),
        (33, -31),
        (45, -35),
        (83, -48),
        (88, -34),
        (86, -23),
        (95, 24),
        (99, 46),
        (85, 48),
        (45, 36),
        (32, 37),
        (-16, 22),
        (-39, 13),
    )
)
north = path(
    (-20.37, -2.86),
    (-14.73, -4.93),
    (-2.59, -9.42),
    (15.78, -15.25),
    (29.57, -20.53),
    (72.58, -35.53),
    (98, -43.44),
)
south = path(
    (-20.52, 10.1),
    (-16.86, 11.38),
    (-14.88, 13.2),
    (-11.69, 14.14),
    (-1.28, 17.33),
    (4.94, 17.8),
    (21.84, 22.7),
    (36.08, 26.82),
    (59.32, 33.56),
    (84.29, 40.54),
    (107, 48.05),
)
bikes = path((-23.32, -1.78), (-20.32, 3.37), (-17.1, 7.1), (-8.48, 8.01), (2.37, 12.26), (4.94, 17.8))
links = [
    (north, 3.56),
    (south, 2.56),
    (bikes, 1.64),
    (path((-23.32, -1.78), (-23.44, -12.09), (-28.27, -23.99)), 2.45),
    (path((39.73, -23.92), (37.73, -29.93), (33.81, -38.6)), 2.57),
    (path((72.58, -35.53), (68, -49)), 2.17),
    (path((36.08, 26.82), (31, 40)), 1.98),
]


def stripe(route, i, t, w):
    (x, y), (a, b) = route[i : i + 2]
    return x + (a - x) * t, y + (b - y) * t, atan2(b - y, a - x), w


crossings = [stripe(north, 2, 0.596, 3.56), stripe(north, 4, 0.56, 3.56), stripe(south, 5, 0.44, 2.56)]


def enamel(g, name, width):
    g.block(0, 0, 2.976, 0.119, width, 0.69, BLACK)
    g.block(-0.061, 0, 3.006, 0.041, width - 0.054, 0.623, IVORY)
    letters(g, name, -0.093, 0, 3.269, width - 0.23, 0.233, BLACK, weight=0.142)
    letters(g, "EC2" if name == "POULTRY" else "EC4", -0.092, 0, 3.082, 0.439, 0.127, RED, weight=0.154)
    for s in [-1, 1]:
        for z in (3.079, 3.547):
            g.disk(-0.093, s * (width / 2 - 0.103), z, 0.019, COPPER, 8)


def wayfinder(f):
    # Double-sided pedestrian map. The miniature relief repeats this very
    # fork and the three routes through Bank on a recessed enamel plate.
    f.block(0, 0, 0.151, 0.342, 0.972, 0.206, GRIT)
    f.block(0, 0, 0.348, 0.218, 0.889, 2.786, BLACK)
    f.block(0, 0, 3.121, 0.219, 0.893, 0.157, LIME)
    f.block(0, 0, 3.278, 0.24, 0.906, 0.047, COPPER)
    for s in [-1, 1]:
        g = f.child(0, 0, 0 if s == 1 else pi)
        letters(g, "BANK", -0.119, 0, 2.816, 0.605, 0.174, IVORY, weight=0.135)
        for i, (place, dirn) in enumerate([("POULTRY", 1), ("WALBROOK", -1), ("EXCHANGE", -1)]):
            z = 2.588 - 0.178 * i
            g.block(-0.115, 0, z - 0.027, 0.009, 0.701, 0.008, TRIM)
            letters(g, place, -0.125, 0.085, z, 0.478, 0.087, IVORY, weight=0.118)
            for k in [-1, 1]:
                g.rail(
                    (-0.126, -0.303 + dirn * 0.032, z + 0.036),
                    (-0.125, -0.303 - dirn * 0.032, z + 0.036 + 0.036 * k),
                    0.012,
                    LIME,
                )
        g.block(-0.114, 0, 0.892, 0.036, 0.771, 1.193, TILE)
        for j in range(2):
            z = 1.212 + j * 0.561
            for i in [-1, 1]:
                g.rail((-0.138, -0.364, z + 0.211 * i), (-0.138, 0.36, z - 0.174 * i), 0.022, IVORY)
                g.rail((-0.138, 0.036, z), (-0.138, -0.084 * i, z + 0.24 * i), 0.016, IVORY)
            g.disk(-0.166, 0.031, z, 0.049, LIME, 10)
        g.block(-0.117, 0, 0.779, 0.013, 0.713, 0.021, TRIM)
        for d in [-1, 1]:
            g.block(-0.115, 0.417 * d, 0.354, 0.016, 0.016, 2.752, TRIM)


def planter(f):
    # Granite planter with a slatted timber seat and protected root zone.
    for y in [-0.734, 0.734]:
        f.block(0, y, 0.182, 1.334, 0.166, 0.291, GRIT)
    for i in range(-4, 5):
        f.block(0.066 * i, 0, 0.467, 0.058, 2.123, 0.079, BRASS)
    f.block(0.733, 0, 0.179, 0.894, 2.062, 0.581, GRIT)
    f.block(0.733, 0, 0.742, 0.979, 2.14, 0.094, BUFF)
    f.block(0.733, 0, 0.817, 0.837, 1.964, 0.052, COPPER)
    for i in range(9):
        y = -0.896 + i * 0.221
        for j in [-1, 1]:
            f.ball(
                0.733 + 0.199 * j,
                y,
                0.924,
                0.233,
                0.174,
                0.249 + 0.072 * sin(i),
                MOSS if i % 3 else LAWN,
                11,
                6,
            )


def access_cover(g):
    # Paired triangular utility covers, lifting keys and edge rivets.
    g.block(0, 0, 0.096, 0.883, 0.658, 0.013, GUTTER)
    g.block(0, 0, 0.109, 0.826, 0.609, 0.004, IRONWORK)
    for t in [-1, 1]:
        g.rail((-0.396, -0.281 * t, 0.117), (0.396, 0.281 * t, 0.117), 0.013, TRIM)
        g.block(0, 0.202 * t, 0.114, 0.123, 0.042, 0.009, BLACK)
        for s in [-1, 1]:
            g.lathe(0.361 * s, t * 0.248, [(0.112, 0.022), (0.119, 0.022)], TRIM, 7)


def draw(paved, asphalt, surface, linework, lamp, bollard, cycle_mark, avoid):
    f = site.child(0, 0, key=1886)
    g = court.child(0, 0, key=1886)
    # Lay the two arms separately, leaving the bus and cycle filter clear.
    for route in (north, south):
        axis = LineString(route)
        for i in range(4, int(axis.length) - 2, 6):
            d = substring(axis, i, i + 1.924).intersection(patch.buffer(-0.28)).difference(avoid)
            if d.length > 0.5:
                linework(d, 0.115, 0.104, WHITE)
        for i in range(13, int(axis.length) - 2, 17):
            p = axis.interpolate(i)
            if not patch.contains(p) or avoid.contains(p):
                continue
            q = axis.interpolate(i + 0.21)
            g0 = g.child(p.x, p.y, atan2(q.y - p.y, q.x - p.x))
            for j in [-1, 1]:
                g0.block(0, 0.142 * j, 0.101, 0.106, 0.091, 0.016, GUTTER)
                g0.block(-0.007, 0.142 * j, 0.117, 0.063, 0.06, 0.008, WHITE)
    for x, y, a, w in crossings:
        for s in [-1, 1]:
            h = g.child(x, y, a if s > 0 else a + pi)
            for i in range(6):
                h.block(3.731 + i * 0.451, w - 0.683, 0.105, 0.261, 0.067, 0.003, WHITE)
            h.block(2.849, w + 0.882, 0.178, 0.51, 0.53, 0.048, GRANITE)
    track = LineString(bikes)
    surface(track.buffer(1.55).intersection(asphalt.buffer(-0.105)), 0.098, CYCLE)
    for offset in [2.72, 12.186, 23.617]:
        p = track.interpolate(offset)
        q = track.interpolate(offset + 0.25)
        cycle_mark(p.x, p.y, atan2(q.y - p.y, q.x - p.x) + pi / 2)
    for i in range(-3, 4):
        f.block(-8.836 + i * 0.398, 7.88 + 0.155 * i, 0.104, 0.23, 0.151, 0.006, WHITE, 0.37)
    # Granite apron, sawn paving joints and concentric bronze lines at the prow.
    entry = Point(path((1.43, 0))[0])
    for r, w, m in [
        (2.58, 0.133, SETTS),
        (2.786, 0.036, GUTTER),
        (4.641, 0.294, SETTS),
        (4.91, 0.056, GRANITE),
    ]:
        ring = entry.buffer(r, quad_segs=45).boundary.buffer(w)
        surface(ring.intersection(paved.buffer(-0.303)), 0.191, m)
    for i in range(-12, 13):
        a = i * pi / 27
        u, v = -cos(a), sin(a)
        marks = LineString(path((1.43 + 2.88 * u, 2.88 * v), (1.43 + 4.31 * u, 4.31 * v)))
        surface(marks.buffer(0.015).intersection(paved), 0.192, GUTTER)
    for s in [-1, 1]:
        a = 0.327 * s
        enamel(
            f.child(4.723, s * 4.824, a - s * pi / 2),
            "POULTRY" if s < 0 else "QUEEN VICTORIA STREET",
            2.109 if s < 0 else 3.237,
        )
        y = 1.951 if s > 0 else -1.951
        for j in range(7):
            if (s > 0 and j in (3, 4)) or (s < 0 and j == 1):
                continue
            x = -5.061 + 0.85 * j
            v = y + s * (0.698 + 0.426 * j)
            if asphalt.distance(Point(path((x, v))[0])) > 0.383:
                bollard(f, x, v)
    # Sample each local kerb. Pole feet, grilles and inspection covers sit
    # on the correct side of the granite and avoid crossing tables.
    for route, w in [(north, 3.56), (south, 2.56)]:
        axis = LineString(route)
        for i in range(18, int(axis.length) - 4, 7):
            q = axis.interpolate(i)
            r = axis.interpolate(i + 0.17)
            a = atan2(r.y - q.y, r.x - q.x)
            if avoid.distance(q) < 0.92 or not patch.buffer(-5.34).contains(q):
                continue
            h = g.child(q.x, q.y, a)
            if i % 2:
                access_cover(h.child(0, -0.653))
            for s in (-1, 1):
                x, y = q.x - s * (w + 0.736) * sin(a), q.y + s * (w + 0.736) * cos(a)
                pt = Point(x, y)
                if not paved.buffer(-0.451).contains(pt):
                    continue
                if (i // 7 + (s == 1)) % 3 == 0:
                    lamp(g, x, y)
                elif i > 31:
                    bollard(g, x, y)
                grate = h.child(0, s * (w - 0.113))
                grate.block(0, 0, 0.095, 0.637, 0.184, 0.013, IRONWORK)
                for j in range(-6, 7):
                    grate.block(j * 0.044, 0, 0.109, 0.021, 0.16, 0.005, BLACK)
    for x, y in [(-5.63, 3.578), (-4.409, -3.221), (-7.718, -12.116), (-2.84, 12.681), (19.41, 18.64)]:
        if paved.buffer(-0.346).contains(Point(path((x, y))[0])):
            lamp(f, x, y)
    wayfinder(f.child(-2.15, 4.6, 0.331))
    for i in range(4):
        cycle_stand(f.child(17.951 + i * 1.158, 14.194 + i * 0.348, 1.457), i != 1, i % 2)
    for x in [7.3, 25.176, 53.19]:
        planter(f.child(x, 9.26 + 0.311 * x, -1.269))
