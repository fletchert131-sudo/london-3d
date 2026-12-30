"""Kerb lines and fittings from the cathedral to Temple Bar."""

from math import pi, atan2
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from bank_forms import Frame, BLACK, IVORY, ENAMEL, RED
from bank_street import signal, bollard, lamp
from lettering import letters
from mesh import quad, pieces
from fleet import way, face, rect, locate, station
from wren import block


def stripe(g, pts, width, mat=107):
    path = LineString([g.p(*uv)[:2] for uv in pts])
    face(path.buffer(width / 2, cap_style=2, join_style=2), 0.173, mat)


def bike(g):
    for x in (-0.606, 0.606):
        face(Point(*g.p(x, 0)[:2]).buffer(0.353, quad_segs=10).boundary.buffer(0.044), 0.171, 107)
    for v in [
        [(-0.606, 0), (-0.133, 0.335), (0.361, 0.326), (0.011, 0), (-0.606, 0)],
        [(-0.235, 0.485), (0.011, 0)],
        [(0.606, 0), (0.311, 0.489), (0.436, 0.489)],
        [(-0.306, 0.488), (-0.097, 0.488)],
    ]:
        stripe(g, v, 0.076)


def kerbs(p, z=0.244, material=106):
    face(p, z, material)
    for q in pieces(p):
        for ring in (q.exterior, *q.interiors):
            pts = list(ring.coords)
            for a, b in zip(pts, pts[1:]):
                quad((*a, 0.126), (*b, 0.126), (*b, z), (*a, z), material, 2310)


def keeper(g, x):
    g.lathe(x, 0, [(0.199, 0.235), (0.347, 0.231), (0.401, 0.154), (1.041, 0.143)], 110, 10)
    g.block(x, 0, 0.564, 0.344, 0.437, 0.656, 108)
    for s in (-1, 1):
        f = g.child(x, 0, 0 if s < 0 else pi)
        f.disk(-0.184, 0, 0.928, 0.195, ENAMEL)
        f.disk(-0.191, 0, 0.928, 0.175, 185)
        f.rail((-0.221, -0.087, 1.007), (-0.221, 0.081, 0.843), 0.052, ENAMEL)
        f.rail((-0.221, 0.093, 0.982), (-0.221, 0.093, 0.843), 0.036, ENAMEL)
        f.rail((-0.221, -0.043, 0.843), (-0.221, 0.093, 0.843), 0.036, ENAMEL)


def stop_post(f, name):
    f.lathe(0, 0, [(0.174, 0.121), (0.6, 0.113), (0.64, 0.051), (4.252, 0.051)], RED, 9)
    for s in (0, pi):
        h = f.child(0, 0, s)
        h.block(0, 0, 3.021, 0.134, 0.814, 1.04, IVORY)
        h.disk(-0.082, 0, 3.691, 0.24, RED)
        h.disk(-0.092, 0, 3.691, 0.159, IVORY)
        block(h, -0.102, 0, 3.623, 0.646, 0.035, 0.143, RED)
        letters(h, "BUS STOP", -0.154, 0, 3.651, 0.534, 0.076, ENAMEL)
        block(h, -0.076, 0, 3.076, 0.82, 0.036, 0.208, RED)
        letters(h, name, -0.135, 0, 3.126, 0.72, 0.099, ENAMEL)
        h.block(0, 0, 1.148, 0.106, 0.372, 0.818, BLACK)
        h.block(-0.062, 0, 1.188, 0.116, 0.317, 0.725, IVORY)
        for j in range(8):
            block(h, -0.133, 0, 1.236 + j * 0.078, 0.21, 0.014, 0.017, BLACK)


def busstop(g, name="FLEET STREET"):
    stop_post(g.child(0, 5.849, pi), name)
    for j in range(14):
        face(rect(g, (j - 6.5) * 1.259, 1.273, 0.758, 0.127), 0.173, 108)
    for x in (-8.844, 8.844):
        face(rect(g, x, 3.111, 0.136, 3.706), 0.173, 108)
    for x, n in ((-4.104, "BUS"), (-0.214, "STOP")):
        letters(g, n, x, 3.123, 0.175, 1.746, 2.708, 108, road=True, weight=0.066)


def carriageway():
    # Surveyed centreline through the bend at the west steps. Keep the pavement
    # and road contiguous, including down both sides of the cathedral.
    from shapely.ops import substring

    def seg(start, end):
        return substring(way, locate(start), locate(end))

    routes = [
        seg(-851.37, -1122).buffer(4.73),
        seg(-1119, -1267).buffer(3.972),
        seg(-1266, -1427).buffer(5.846),
        seg(-1422, -1501).buffer(5.216),
        seg(-1495, -1912).buffer(4.698),
    ]
    streets = [
        ([(-1389.75, 550), (-1385.4, 498), (-1380.58, 469.44), (-1369.75, 404.9), (-1365.7, 357)], 7.86),
        ([(-1253.2, 450.26), (-1248, 485), (-1239, 541)], 3.62),
        ([(-1094.42, 414), (-1089.62, 453), (-1074.4, 513)], 3.813),
        ([(-1058, 384), (-1068, 355), (-1074, 316)], 2.98),
        ([(-851.37, 333.76), (-830.05, 327.59), (-791, 317)], 4.55),
        (
            [
                (-830.05, 327.59),
                (-824.7, 388),
                (-826.2, 417),
                (-830.21, 435.53),
                (-836.17, 447.57),
                (-854.48, 474.37),
                (-859.87, 495.74),
                (-858.2, 518.46),
            ],
            4.03,
        ),
        ([(-1504, 471.7), (-1511, 429), (-1514, 383)], 2.89),
        ([(-1617, 475), (-1626, 535)], 2.413),
        ([(-1750, 459), (-1750, 525)], 2.59),
    ]
    for coords, w in streets:
        routes.append(LineString(coords).buffer(w, cap_style=2))
    # Smooth projecting corners so the gutter turns continuously into each side street.
    road = unary_union(routes).buffer(3.88, quad_segs=7).buffer(-3.88, quad_segs=7).simplify(0.043)
    return road.intersection(box(-1912, 264, -780, 594))


def draw():
    road = carriageway()
    islands = []
    for x in (-1296.2, -1459.4, -1805.7, -1903.25):
        g = station(locate(x))
        length = 7.4 if x != -1903.25 else 13.92
        patch = LineString([g.p(u, 0)[:2] for u in [-length * 0.5, length * 0.5]]).buffer(
            0.844 if x != -1903.25 else 1.736, quad_segs=8
        )
        islands.append(patch)
        for s in (-1, 1):
            keeper(g, s * (length / 2 - 0.231))
        if x != -1903.25:
            lamp(g, 0, 0, True)
    road = road.difference(unary_union(islands))
    ground = road.buffer(6.16, quad_segs=5).union(way.buffer(12.42)).intersection(box(-1912, 265, -785, 598))
    paved = ground.difference(road)
    face(road, 0.152, 104)
    face(paved, 0.231, 105)
    face(road.difference(road.buffer(-0.237)), 0.158, 113)
    kerbs(road.buffer(0.293, quad_segs=5).difference(road).intersection(ground))
    busy = []

    def fit(g, x, y, r):
        p = Point(*g.p(x, y)[:2])
        if not paved.contains(p.buffer(r + 0.058)):
            return False
        if any(p.distance(q) < rr + r for q, rr in busy):
            return False
        busy.append((p, r + 1.12))
        return True

    def width(g, side):
        r = LineString([g.p(0, side * v)[:2] for v in (1.84, 11.8)])
        return 1.84 + r.intersection(road).length

    breaks = []
    # Give both arms of Ludgate Circus their own stop lines, signals and cycle markings.
    for j in (-1, 1):
        base = Frame(-1380.58, 469.44, atan2(64.54, -10.83) + (pi if j > 0 else 0), key=2310)
        g = base.child(-12.15, 0)
        for s in (1, -1):
            for n in range(-15, 16):
                face(rect(g, s * 1.923, n * 0.49, 0.152, 0.148), 0.17, 107)
            if fit(g, 2.61, s * 8.67, 0.41):
                signal(g.child(2.61, s * 8.67, 0 if s > 0 else pi), False)
            if fit(g, -6.88, s * 8.695, 0.38):
                lamp(g, -6.88, s * 8.695, True)
            face(rect(g, 0, s * 8.62, 3.65, 1.24).intersection(paved), 0.242, 109)
            letters(
                g.child(0, s * 7.18, -s * pi / 2),
                "LOOK RIGHT",
                -0.041,
                0,
                0.17,
                2.69,
                0.346,
                107,
                road=True,
                weight=0.111,
            )
        for z in (-3.04, -7.48):
            face(rect(g, z, 3.895, 0.26, 7.54).intersection(road), 0.171, 107)
        bike(g.child(-5.28, 3.892))
        for k in range(7):
            for y in (0, 3.811, 6.131):
                face(rect(g, -9.92 - k * 5.2, y, 2.209, 0.11).intersection(road), 0.171, 107)
        for t in (1.948, 4.942):
            stripe(g, [(-18.97, t), (-14.56, t)], 0.187)
            stripe(g, [(-15.93, t - 0.502), (-14.34, t), (-15.93, t + 0.502)], 0.221)
    crossing = [
        -918,
        -972.9,
        -1041.8,
        -1077.3,
        -1109,
        -1183,
        -1240,
        -1276,
        -1366,
        -1395,
        -1446,
        -1528,
        -1610,
        -1713,
        -1782,
        -1872,
    ]
    for i, x in enumerate(crossing):
        g = station(locate(x))
        breaks.append(rect(g, 0, 0, 5.111, 15.3))
        for s in (-1, 1):
            w = width(g, s)
            q = g.child(0, s * w, pi if s == -1 else 0)
            if w > 7.32:
                continue
            face(rect(q, 0, 0.961, 3.704, 1.321).intersection(paved), 0.242, 109)
            q.face(
                (-1.83, 0.303, 0.25), (1.83, 0.303, 0.25), (1.83, -0.352, 0.155), (-1.83, -0.352, 0.155), 106
            )
            if fit(q, 2.634, 0.809, 0.32):
                signal(q.child(2.634, 0.809), s > 0)
            if fit(q, -2.7, 0.668, 0.13):
                bollard(q, -2.7, 0.668)
            for v in (-1, 1):
                for k in range(int((w - 0.24) / 0.492) + 1):
                    face(rect(q, v * 2.013, -0.394 - k * 0.492, 0.154, 0.144), 0.17, 107)
            face(rect(q, -3.771, -w / 2, 0.245, w - 0.55).intersection(road), 0.171, 107)
            for j in range(6):
                face(rect(q, -3.32 - j * 0.481, -0.515, 0.23, 0.109).intersection(road), 0.17, 107)
            h = q.child(0, -0.753, -pi / 2)
            letters(h, "LOOK RIGHT", -0.035, 0, 0.171, 2.658, 0.318, 107, road=True, weight=0.107)
    for x, w in [(-1380.58, 16.55), (-1253.2, 9.723), (-1097, 10.16)]:
        g = station(locate(x))
        m = road.intersection(rect(g, 0, 0, w, 10.86 if x == -1380.58 else 7.677))
        face(m.boundary.buffer(0.065), 0.179, 108)
        for i in range(-6, 7):
            for s in (-1, 1):
                line = LineString([g.p(i * 2.768 + s * k, k)[:2] for k in (-6, 6)])
                face(line.buffer(0.051).intersection(m), 0.179, 108)
        breaks.append(rect(g, 0, 0, w + 0.7, 11.61))
    for x in [-1287, -1306, -1451, -1468, -1797, -1815, -1896]:
        breaks.append(rect(station(locate(x)), 0, 0, 12.71, 3.811))
    marks = road.difference(unary_union(breaks))
    for off in (0.328, 0.527):
        face(
            road.buffer(-off, quad_segs=6).boundary.buffer(0.039, quad_segs=3).intersection(marks), 0.17, 108
        )
    for d in range(7, int(way.length) - 3, 6):
        g = station(d)
        if marks.contains(rect(g, 0, 0, 2.411, 0.129)):
            face(rect(g, 0, 0, 2.334, 0.112), 0.168, 107)
        for s in (-1, 1):
            w = width(g, s)
            if w > 6.52:
                continue
            if d % 24 == (7 if s > 0 else 19) and fit(g, 0, s * (w + 0.82), 0.39):
                lamp(g, 0, s * (w + 0.82), g.x > -1090)
            if d % 12 == 7 and fit(g, 1.82, s * (w + 0.543), 0.138):
                bollard(g, 1.82, s * (w + 0.543))
            if d % 18 == 1 and marks.contains(rect(g, 0, s * (w - 0.283), 0.852, 0.469)):
                face(rect(g, 0, s * (w - 0.263), 0.719, 0.401), 0.18, 110)
                for k in range(9):
                    g.block((k - 4) * 0.077, s * (w - 0.263), 0.182, 0.035, 0.367, 0.007, 106)
    # Access covers, gasket, rails and paired lifting keys around the west steps.
    # Keep the markings and dropped kerbs clear.
    for x in (-888,-937,-987,-1011,-1028,-1053,-1087,-1119,-1143,-1172):
        g=station(locate(x))
        for s in (-1,1):
            t=g.child(s*1.65,s*1.438,.09*s)
            plate=rect(t,0,0,.762,.656)
            if not marks.contains(plate.buffer(.118)):
                continue
            face(plate,.165,113)
            face(rect(t,0,0,.714,.61),.167,110)
            for d in [-.268,.268]:
                face(rect(t,d,0,.068,.117),.172,113)
            for j in range(-2,3):
                face(rect(t,0,j*.107,.421,.021),.169,113)
            for k in (-1,1):
                face(rect(t,0,k*.291,.68,.014),.171,106)
    for x in (-942, -1002, -1067, -1156, -1221, -1336, -1474, -1565, -1665, -1731, -1847):
        g = station(locate(x))
        for s in (-1, 1):
            h = g.child(0, s * 2.196, pi if s < 0 else 0)
            bike(h)
            if s > 0 and x in (-942, -1002, -1156, -1221, -1565, -1847):
                letters(h, "SLOW", 2.112, 0, 0.174, 1.986, 2.673, 107, road=True, weight=0.078)
    for x in (-1323, -1431, -1684):
        busstop(station(locate(x)))
