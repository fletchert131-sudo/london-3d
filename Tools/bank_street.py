"""Bank junction at pavement height, aligned to the approaches in map.json.
The City of London's All Change at Bank plan and its March 2024 street photo
guide the layout. Paving, lights and paint are an interpretation, not travel data.
"""

from math import cos, sin, pi, tau, atan2, dist
from shapely import LineString, Point, Polygon, box, unary_union
from shapely.ops import substring
from mesh import cap, pieces
from bank_forms import (
    Frame,
    court,
    ROAD,
    PAVING,
    GRANITE,
    WHITE,
    YELLOW,
    TACTILE,
    IRONWORK,
    SETTS,
    CYCLE,
    GUTTER,
    GOLD,
    LANTERN,
    BLACK,
    RUBY,
    GREEN,
    AMBER,
    RED,
    ENAMEL,
    TRIM,
    SEAT,
)
from lettering import letters
import walbrook
import poultry_street
import ned_street

# Local x points towards the Exchange. The two restricted arms carry cycles.
east = walbrook.points((-4.88, -41.63), (-5.33, -32.49), (-7.41, -16.72)) + [
    (-107.6, -3.1),
    (-99.6, -3.6),
    (-90.7, -2.9),
    (-82.5, -1.8),
    (-74.7, -3.08),
    (-66.1, -5.1),
    (-55.1, -9.5),
    (-36.9, -14),
    (-28, -16.9),
    (-19, -19.99),
    (-6.7, -24.1),
    (18.3, -29.5),
    (58, -34.25),
]
north = [
    (-99.1, 72.39),
    (-96.7, 61.5),
    (-90.7, 35.6),
    (-85.8, 18.8),
    (-84.4, 12.2),
    (-82.5, -1.8),
    (-79, -11.5),
    (-76.5, -22.7),
    (-73.2, -30.9),
    (-66.6, -43),
    (-56, -67.5),
]
thread = [
    (-73, -3.82),
    (-66.1, -1.06),
    (-52.6, 7.9),
    (-47, 11.1),
    (16.9, 27.3),
    (29.1, 32.1),
    (40.1, 36.4),
    (43.6, 33.9),
    (82.4, 36.4),
]
queen = [(-107.2, -3.13), (-111.64, -7.31), (-118.17, -5.87), (-125, -4.5)] + walbrook.cycle


def curve(path):
    # Round bends using two local corner cuts without moving the line ends.
    for _ in range(2):
        pts = [path[0]]
        for a, b in zip(path, path[1:]):
            t = min(0.22, 2.3 / dist(a, b))
            pts.extend([(a[0] + w * (b[0] - a[0]), a[1] + w * (b[1] - a[1])) for w in (t, 1 - t)])
        path = pts + [path[-1]]
    return path


east, north, thread, queen = map(curve, [east, north, thread, queen])
asphalt = unary_union(
    [
        LineString(route).buffer(w, cap_style=2, join_style=1)
        for route, w in [
            (east, 3.56),
            *((curve(r), w) for r, w in poultry_street.links),
            (curve(ned_street.east), 1.788),
            (curve(ned_street.west), 2.137),
            (north, 3.42),
            (thread, 1.93),
            (queen, 1.59),
            (curve(walbrook.lane), 2.28),
            (curve(walbrook.mews), 1.81),
            ([(36.819, 49.81), (40.1, 36.4)], 2.98),
        ]
    ]
)
asphalt = asphalt.buffer(4.15, quad_segs=18).buffer(-4.15, quad_segs=18).simplify(0.009)
boundary = unary_union(
    [
        walbrook.patch,
        poultry_street.patch,
        ned_street.patch,
        box(-115, -39, 8, 31),
        box(-104, 15, -72, 51),
        box(-94, -51, -57, -21),
        Polygon([(-120, -20), (-102, -20), (-102, 6), (-120, 9)]),
        Polygon([(4, -21), (28, -25.4), (28, -37), (4, -39)]),
        Polygon([(3, 12), (44, 24), (50, 30), (50, 40), (43, 45), (33, 44), (3, 32)]),
    ]
)


# The station aperture cuts through the two detailed surfaces and the base terrain.
def opening(frame):
    return Polygon(
        [frame.p(x, y)[:2] for x, y in ((-2.60, -1.143), (-2.60, 1.143), (2.60, 1.143), (2.60, -1.143))]
    )


station = court.child(-69.047, 8.919, 0.528, key=1743)
station_cut = opening(station)
pavement_cut = opening(Frame(-69.047, 8.919, 0.528))
base = 0.093
walk = 0.184
paint = 0.103
crossings = [
    (-95.2, -3.25, 0.078, 3.56),
    (-62.09, -6.71, -0.354, 3.56),
    (-84.98, 14.91, -1.35, 3.42),
    (-78.35, -14.9, 1.86, 3.42),
    *poultry_street.crossings,
]


def in_patch(x, y):
    x, y = x - court.x, y - court.y
    a, b = x * court.c + y * court.s, y * court.c - x * court.s
    return -288 < a < 55 and -90 < b < 93 and boundary.distance(Point(a, b)) < 1.8


def surface(poly, z, mat):
    for p in pieces(poly):
        rings = [[court.p(x, y, z) for x, y in list(r.coords)[:-1]] for r in [p.exterior, *p.interiors]]
        cap(rings, mat, 1740)


def linework(path, width, z, m):
    surface(path.buffer(width * 0.5, cap_style=2, join_style=1, quad_segs=3), z, m)


def rim(poly, z, zd, m):
    # Vertical reveals on the edge of the pavement.
    for p in pieces(poly):
        for line in [p.exterior, *p.interiors]:
            for a, b in zip(line.coords, list(line.coords)[1:]):
                court.face((*a, z), (*b, z), (*b, zd), (*a, zd), m)


def signal(f, enabled):
    f.lathe(0, 0, [(0.16, 0.095), (0.54, 0.096), (0.6, 0.067), (3.73, 0.061)], BLACK, 10)
    # A narrow reflective edge, a black backing board and stacked lamp barrels.
    f.block(-0.103, 0, 1.91, 0.226, 0.521, 1.471, BLACK)
    f.block(-0.232, 0, 1.961, 0.031, 0.507, 1.376, ENAMEL)
    f.block(-0.253, 0, 1.994, 0.114, 0.465, 1.304, BLACK)
    for z in (2.192, 2.578, 2.974):
        f.block(0.035, 0, z, 0.131, 0.388, 0.328, BLACK)
        f.block(0.114, 0, z + 0.146, 0.045, 0.433, 0.036, TRIM)
    for i in range(3):
        z = 3.036 - i * 0.392
        f.disk(-0.316, 0, z, 0.171, TRIM, 20)
        f.disk(-0.32, 0, z, 0.157, BLACK, 20)
        f.disk(-0.327, 0, z, 0.133, (RUBY, AMBER, GREEN)[i] if enabled == i else SEAT, 20)
        for j in range(10):
            a, b = (j * 0.12 - 0.1) * pi, ((j + 1) * 0.12 - 0.1) * pi

            def at(x, t):
                return (x, 0.163 * cos(t), z + 0.163 * sin(t))

            f.face(at(-0.29, a), at(-0.29, b), at(-0.512, b), at(-0.512, a), BLACK)
    f.block(0.024, 0.114, 0.976, 0.182, 0.131, 0.33, GOLD)
    f.block(0.019, 0.183, 1.011, 0.151, 0.041, 0.26, BLACK)
    f.block(0.016, 0.207, 1.145, 0.116, 0.012, 0.069, AMBER)
    f.block(0, 0.161, 1.68, 0.286, 0.21, 0.35, BLACK)
    f.block(0, 0.279, 1.701, 0.241, 0.028, 0.303, BLACK)
    # The pedestrian display faces across the pavement at right angles to traffic.
    m = RUBY if enabled == 2 else GREEN
    f.ball(0, 0.304, 1.937, 0.022, 0.009, 0.023, m, 8, 4)
    f.rail((0, 0.304, 1.899), (0, 0.304, 1.817), 0.028, m)
    for s in (-1, 1):
        f.rail((0, 0.304, 1.823), (s * (0.021 if enabled == 2 else 0.058), 0.304, 1.741), 0.015, m)
        f.rail((0, 0.304, 1.888), (s * (0.042 if enabled == 2 else 0.07), 0.304, 1.828), 0.014, m)


def crossing(x, y, a, w):
    f = court.child(x, y, a)
    # Two shallow ramps and a level plateau with inset tactile slabs on either side.
    z = walk + 0.001
    f.face((-2.42, -w, z), (2.42, -w, z), (2.42, w, z), (-2.42, w, z), ROAD)
    for side in (-1, 1):
        f.face(
            (side * 2.42, -w, z), (side * 2.995, -w, base), (side * 2.995, w, base), (side * 2.42, w, z), ROAD
        )
        f.face(
            (-2.42, w * side, z),
            (-2.42, w * side, base),
            (2.42, w * side, base),
            (2.42, w * side, z),
            GRANITE,
        )
        f.block(0, side * (w + 0.602), walk + 0.002, 4.6, 1.16, 0.008, TACTILE)
        for i in range(23):
            for j in range(5):
                f.lathe(
                    -2.18 + i * 0.198,
                    side * (w + 0.178 + j * 0.205),
                    [(walk + 0.01, 0.022), (walk + 0.021, 0.019)],
                    TACTILE,
                    6,
                )
        f.block(-3.17 * side, side * w * 0.49, paint, w * 0.074, w * 0.956, 0.005, WHITE)
        for j in range(-int((w - 0.22) / 0.444), int((w - 0.22) / 0.444) + 1):
            f.block(2.27 * side, j * 0.444, z + 0.004, 0.108, 0.09, 0.004, WHITE)
        g = f.child(0, side * (w - 0.438), -side * pi / 2)
        letters(g, "LOOK RIGHT", 0, 0, z + 0.006, 2.49, 0.478, WHITE, road=True, weight=0.143)
        signal(f.child(-side * 2.51, side * (w + 0.51), 0 if side == 1 else pi), 0 if abs(a) < 0.66 else 2)
        # Rain channel and cast slots on the uphill side.
        f.block(side * 4.1, side * (w - 0.234), paint, 0.582, 0.366, 0.01, IRONWORK)
        for k in range(8):
            f.block(
                side * 4.1 + 0.064 * (k - 3.5), side * (w - 0.234), paint + 0.011, 0.027, 0.284, 0.004, GUTTER
            )


def bollard(f, x, y):
    f.lathe(
        x,
        y,
        [
            (0.09, 0.091),
            (0.24, 0.126),
            (0.32, 0.112),
            (0.39, 0.087),
            (0.93, 0.062),
            (1.034, 0.088),
            (1.12, 0.082),
        ],
        BLACK,
        10,
    )
    f.lathe(x, y, [(1.12, 0.083), (1.184, 0.085)], ENAMEL, 10)
    f.lathe(x, y, [(1.181, 0.086), (1.226, 0.083)], RED, 10)
    f.lathe(x, y, [(1.226, 0.086), (1.274, 0.075), (1.304, 0.041)], ENAMEL, 10)


def lamp(f, x, y, twin=False):
    f = f.child(x, y)
    # Square plinth, moulded base and a flared, ribbed cast-iron shaft.
    f.block(0, 0, 0.17, 0.583, 0.583, 0.225, BLACK)
    f.lathe(
        0,
        0,
        [
            (0.38, 0.276),
            (0.44, 0.29),
            (0.51, 0.259),
            (0.56, 0.218),
            (0.642, 0.22),
            (0.69, 0.189),
            (1.05, 0.165),
            (1.12, 0.203),
            (1.215, 0.186),
            (1.244, 0.133),
            (3.82, 0.084),
            (3.91, 0.144),
            (3.99, 0.142),
            (4.07, 0.105),
            (4.41, 0.142),
            (4.53, 0.271),
        ],
        BLACK,
        12,
    )
    for j in range(10):
        a = tau * j / 10
        f.limb(
            (0.137 * cos(a), 0.137 * sin(a), 1.22),
            (0.086 * cos(a), 0.086 * sin(a), 3.84),
            0.014,
            0.009,
            TRIM,
            5,
        )
    for z, r in [(0.57, 0.227), (1.105, 0.204), (3.94, 0.153), (4.42, 0.191)]:
        f.lathe(0, 0, [(z, r), (z + 0.036, r + 0.002)], GOLD, 14)
    for u in ([-0.71, 0.71] if twin else [0]):
        if twin:
            f.rail((0, 0, 4.26), (0, u, 4.26), 0.098, BLACK)
            f.rail((0, 0, 3.71), (0, u, 4.26), 0.068, BLACK)
            f.lathe(0, u, [(4.22, 0.091), (4.44, 0.179)], BLACK, 10)
        f.lathe(0, u, [(4.42, 0.162), (4.55, 0.296), (4.62, 0.266)], BLACK, 8)
        f.lathe(0, u, [(4.62, 0.21), (4.97, 0.371), (5.31, 0.237)], LANTERN, 8)
        for j in range(8):
            a = tau * j / 8
            path = [(r * cos(a), u + r * sin(a), z) for z, r in [(4.61, 0.22), (4.973, 0.38), (5.34, 0.259)]]
            for a, b in zip(path, path[1:]):
                f.rail(a, b, 0.031, BLACK)
        f.lathe(
            0,
            u,
            [(5.309, 0.265), (5.38, 0.315), (5.43, 0.251), (5.56, 0.164), (5.62, 0.092), (5.71, 0.048)],
            BLACK,
            8,
        )
        f.lathe(0, u, [(5.708, 0.052), (5.783, 0.084), (5.895, 0.018)], GOLD, 8)


def cycle_mark(x, y, a):
    f = court.child(x, y, a)

    def edge(u, v):
        l = dist(u, v)
        f.block(
            (u[0] + v[0]) / 2,
            (u[1] + v[1]) / 2,
            paint + 0.002,
            l,
            0.062,
            0.004,
            WHITE,
            atan2(v[1] - u[1], v[0] - u[0]),
        )

    for y in [-0.56, 0.56]:
        for j in range(16):
            a, b = tau * j / 16, tau * (j + 1) / 16
            edge((0.386 * cos(a), y + 0.332 * sin(a)), (0.386 * cos(b), y + 0.332 * sin(b)))
    for u, v in [
        ((0, -0.56), (0.43, -0.23)),
        ((0.43, -0.23), (0.03, 0.035)),
        ((0.03, 0.035), (0, -0.56)),
        ((0.03, 0.035), (0.42, 0.412)),
        ((0, 0.56), (0.58, 0.39)),
        ((0.43, -0.23), (0.42, 0.412)),
        ((0.59, 0.35), (0.545, 0.57)),
    ]:
        edge(u, v)


def carriageway():
    stops = [Point(x, y).buffer(6.41) for x, y, a, w in crossings]
    paved = boundary.difference(asphalt)
    # Raise the road at crossing tables. The kerb cap, channel and treads
    # remain distinct geometry from the asphalt, also in the triangle view.
    surface(boundary.difference(pavement_cut), base, ROAD)
    surface(paved.difference(pavement_cut), walk, PAVING)
    rim(paved, base, walk - 0.018, GRANITE)
    for p in pieces(paved):
        for line in [p.exterior, *p.interiors]:
            for a, b in zip(line.coords, list(line.coords)[1:]):
                if dist(a, b) < 0.002:
                    continue
                k = 0.017 / dist(a, b)
                u, v = -(b[1] - a[1]) * k, (b[0] - a[0]) * k
                if not paved.contains(Point((a[0] + b[0]) * 0.5 + u, (a[1] + b[1]) * 0.5 + v)):
                    u, v = -u, -v
                court.face(
                    (*a, walk - 0.018),
                    (*b, walk - 0.018),
                    (b[0] + u, b[1] + v, walk),
                    (a[0] + u, a[1] + v, walk),
                    GRANITE,
                )
    band = asphalt.buffer(0.269).difference(asphalt).intersection(boundary)
    surface(band, walk + 0.004, GRANITE)
    drain = asphalt.difference(asphalt.buffer(-0.207)).intersection(boundary)
    surface(drain, base + 0.003, GUTTER)
    # The cycle-only link is darker basalt with an inset pale edge.
    axis = LineString(thread)
    link = substring(axis, 5.45, axis.length - 44.72)
    path = link.buffer(1.86, cap_style=1).intersection(asphalt.buffer(-0.02)).intersection(boundary)
    surface(path, base + 0.004, CYCLE)
    linework(substring(axis, 10.57, axis.length - 44.63), 0.069, paint, WHITE)
    for i in range(0, 8):
        cycle_mark(-49 + 10 * i, 10.61 + i * 2.524 + (0.713 if i % 2 else -0.73), 0.249 + (i % 2) * pi)
    cycle_mark(-60.5, 1.91, 0.579 + pi)
    cycle_mark(-116.25, -6.166, 2.965)
    # Give-way dashes and a pair of removable bollards at the cycle filter.
    for i in range(8):
        t = 5.7 + i * 0.715
        linework(substring(axis, t, t + 0.398), 0.114, paint, WHITE)
    for d in (8.56, 10.43):
        pt = axis.interpolate(d)
        bollard(court, pt.x, pt.y)
    # Double yellows follow the continuous kerb. They stop at crossings and mouths.
    avoid = unary_union(
        stops
        + [
            Point(-82.5, -1.8).buffer(12.4),
            Point(-108, -3).buffer(7.3),
            LineString(thread).buffer(4.44),
            LineString(queen).buffer(3),
            LineString(walbrook.mews).buffer(3.6),
            walbrook.gaps,
            LineString(poultry_street.bikes).buffer(2.61),
        ]
    )
    for offs in (0.269, 0.418):
        edge = asphalt.buffer(-offs).boundary.intersection(boundary.buffer(-0.23)).difference(avoid)
        linework(edge, 0.079, paint, YELLOW)
    walbrook.dress(paved, asphalt, surface, lamp, bollard)
    poultry_street.draw(paved, asphalt, surface, linework, lamp, bollard, cycle_mark, avoid)
    ned_street.details(asphalt, paved, surface, linework, lamp, bollard)
    for route in (east, north):
        centre = LineString(route)
        for i in range(0, int(centre.length - 1.88), 5):
            dash = (
                LineString([centre.interpolate(i), centre.interpolate(i + 1.82)])
                .intersection(boundary)
                .difference(avoid)
            )
            if dash.length > 0.15:
                linework(dash, 0.105, paint, WHITE)
    for x, y, a, w in crossings:
        crossing(x, y, a, w)
    # Expansion joints in the kerb stones and short white studs at the mouths.
    for edge in (
        asphalt.boundary.geoms if asphalt.boundary.geom_type == "MultiLineString" else [asphalt.boundary]
    ):
        for i in range(1, int(edge.length / 0.86)):
            p = edge.interpolate(i * 0.86)
            if not boundary.buffer(-0.4).contains(p):
                continue
            q = edge.interpolate(i * 0.86 + 0.023)
            a = atan2(q.y - p.y, q.x - p.x)
            x, y = sin(a) * 0.136, -cos(a) * 0.136
            if asphalt.contains(Point(p.x + x, p.y + y)):
                x, y = -x, -y
            court.block(p.x + x, p.y + y, walk + 0.005, 0.009, 0.253, 0.003, GUTTER, a)
    for x, y, a in [(-53, -10, -0.24), (-91, 30, -1.346), (-80, -26, 1.93), (-103, -5, 0), (-14, -21, -0.34)]:
        f = court.child(x, y, a)
        f.block(0, 0, paint, 0.698, 0.698, 0.005, IRONWORK)
        for side in [-1, 1]:
            f.block(0, side * 0.338, paint + 0.006, 0.684, 0.032, 0.006, GUTTER)
    # Granite setts and a band of paving on the forecourt.
    for r in (4.37, 4.69, 8.43, 8.77):
        band = Point(-45.04, -1.529).buffer(r, quad_segs=36).boundary.buffer(0.083)
        surface(band.intersection(paved.buffer(-0.3)), walk + 0.003, SETTS)
    for y in [-9.735, 9.735]:
        surface(box(-36, y - 0.17, -15, y + 0.17).intersection(paved), walk + 0.004, SETTS)
    for x, y in [
        (-99, -8.66),
        (-95.18, 2.29),
        (-80, 10.46),
        (-87, 22.31),
        (-59.11, -13.62),
        (-40, -7.86),
        (-36, -2 + 19.45),
        (-17.94, 11.63),
        (-17.94, -11.63),
        (-26.73, 6.64),
        (-26.73, -6.64),
        (-12, -28.7),
        (-85.47, -19.43),
        (-77.67, -32.21),
        (-92.73, 24.99),
    ]:
        if asphalt.distance(Point(x, y)) > 0.36:
            lamp(court, x, y, x in (-95.18, -40))
    for x, y, a, count in [
        (-88.6, 2.97, 0.047, 5),
        (-103.66, 1.63, 0.025, 5),
        (-76.85, 4.31, 0.517, 3),
        (-73.8, -11.91, -0.244, 5),
        (-53.1, -3.12, -0.275, 5),
        (-58.6, 8.39, 0.487, 5),
        (-87.42, -9.021, 0.066, 4),
        (-16.47, -15.41, -0.33, 6),
        (-53, -14.923, -0.247, 8),
    ]:
        for j in range(count):
            px, py = x + j * 1.962 * cos(a), y + j * 1.962 * sin(a)
            if asphalt.distance(Point(px, py)) > 0.34:
                bollard(court, px, py)
