"""The Strand and the ceremonial spine. Build one joined carriageway and offset
its boundary for the curb, drainage channels and inset yellow paint."""

from math import pi
from shapely import prepare
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from bank_forms import Frame, RED, ENAMEL
from bank_street import lamp, bollard, signal
from mesh import poly
from fleet import face, rect
from fleet_roads import kerbs, busstop, keeper
from route import (
    roads,
    routes,
    edge,
    strand,
    courts,
    east,
    south,
    bank,
    park,
    side,
    square,
    cross,
    green,
    downing,
    aldwych,
    station,
    mall,
    roundel,
)
from omnibuses import london_bus
from lettering import letters
from wren import IRON, BRONZE, GILT, block, around, figure
from trees import plane


def boxphone(g):
    g.block(0, 0, 0.217, 0.972, 0.972, 0.14, 202)
    g.block(0, 0, 0.354, 0.833, 0.833, 2.01, 207)
    for s in around(g, 4, 0.43):
        for t in [-1, 1]:
            block(s, 0, 0.393 * t, 0.37, 0.085, 0.055, 2.04, RED)
            block(s, -0.012, 0.182 * t, 0.58, 0.038, 0.027, 1.544, RED)
        for j in range(9):
            block(s, 0, 0, 0.56 + j * 0.195, 0.742, 0.039, 0.035, RED)
        block(s, 0.03, 0, 0.366, 0.794, 0.078, 0.193, RED)
        block(s, 0.03, 0, 2.112, 0.879, 0.081, 0.298, RED)
        block(s, -0.056, 0, 2.156, 0.763, 0.013, 0.139, ENAMEL)
        letters(s, "TELEPHONE", -0.074, 0, 2.181, 0.683, 0.088, IRON)
        s.disk(-0.055, 0, 2.356, 0.046, GILT, 10)
    g.block(0, 0, 2.398, 0.982, 0.982, 0.058, RED)
    g.ball(0, 0, 2.421, 0.485, 0.485, 0.197, RED, 12, 4)


def arrow(g, x, y):
    face(rect(g, x, y, 3.94, 0.169), 0.18, 107)
    for s in (-1, 1):
        face(rect(g.child(x + 1.26, y + 0.352 * s, -s * 0.523), 0, 0, 1.603, 0.175), 0.181, 107)


def memorial(g, h):
    g.block(0, 0, 0.17, h * 0.97, h * 0.85, 0.38, 212)
    g.block(0, 0, 0.49, h * 0.772, h * 0.689, 0.28, 171)
    g.block(0, 0, 0.766, h * 0.61, h * 0.53, h * 0.672, 212)
    g.block(0, 0, h * 0.672 + 0.75, h * 0.698, h * 0.584, 0.268, 171)
    figure(g.child(0, 0, 0, h * 0.672 + 1), h, BRONZE)


def streets(data, land, buildings):
    # Paved footways meet side streets at the back of each return.
    import strand_road as local

    margin = roads.buffer(6.9, quad_segs=4)
    deck = rect(station(cross, cross.project(Point(-2588, -1012))), 0, 0, 271, 25.48)
    board = land.union(deck)
    area = (
        margin.intersection(board)
        .union(rect(square, 44, 0, 123, 106))
        .union(park)
        .union(
            unary_union(
                [
                    box(-2993, -620, -2916, -531),
                    box(-2913, -1107, -2740, -1016),
                    box(-3045, -761, -2901, -736),
                    rect(Frame(-2301.45, 191.2, -pi / 2 + 0.432), 36, 0, 101, 81),
                ]
            )
        )
    )
    area = area.intersection(edge)
    minor = unary_union([LineString(p).buffer(w, quad_segs=2) for w, p in data["roads"]]).difference(margin)
    face(minor, 0.052, 3)
    gardens = unary_union(
        [land.intersection(p.buffer(0)) for p in (poly(q) for q in data["parks"])]
    ).difference(margin)
    face(gardens, 0.075, 2)
    paved = area.difference(roads)
    face(paved, 0.231, 105)
    # Width of an actual stone unit and a road channel on either side.
    face(roads, 0.152, 104)
    face(roads.difference(roads.buffer(-0.225)), 0.157, 113)
    kerbs(roads.buffer(0.294, quad_segs=4).difference(roads).intersection(area))
    bus_zones = unary_union(local.exclusions())
    for n in (0.312, 0.512):
        a = roads.buffer(-n, quad_segs=4)
        face(a.difference(a.buffer(-0.092, quad_segs=4)).difference(bus_zones), 0.166, 108)
    prepare(roads)
    prepare(paved)
    busy = []

    def fit(g, x, y, r=0.43):
        p = Point(g.p(x, y)[:2])
        if (
            not paved.contains(p.buffer(r))
            or any(p.distance(q) < rn + r for q, rn in busy)
            or any(buildings.geometries[n].distance(p) < r + 0.12 for n in buildings.query(p.buffer(r + 1)))
        ):
            return False
        busy.append((p, r + 1.1))
        return True

    local.channels(paved)
    local.furnishings(paved, fit, boxphone)
    for p, w in routes:
        if p == mall:
            continue
        for j in range(5, int(p.length) - 4, 8):
            if local.here(p, j) and min(abs(j - v) for v in local.CROSS) < 15:
                continue
            g = station(p, j)
            for y in [0, -3.42, 3.42] if w > 7 else [0] if w > 4.12 else []:
                slab = rect(g, 0, y, 2.66, 0.146)
                if roads.contains(slab.buffer(0.69)):
                    face(slab, 0.171, 107)
        if p in (roundel, downing):
            continue
        for s in [-1, 1]:
            for j in range(
                16 if s == 1 else 9,
                int(p.length) - 2,
                31 if p in (strand, south, aldwych, courts, cross, side, east, green) else 53,
            ):
                if p == cross and -2725 < station(p, j).x < -2449:
                    continue
                g = station(p, j)
                y = s * (w + 0.827)
                if not fit(g, 0, y, 0.427):
                    continue
                lamp(g, 0, y, w > 7.8)
                if fit(g, 3.551, y, 0.32):
                    bollard(g, 3.551, y)
                face(rect(g, 0, w * s - 0.24 * s, 0.605, 0.399), 0.174, 110)
                if (
                    p in (bank, mall, green, aldwych, south)
                    and not (-610 < g.y < -528 and p == south)
                    and fit(g, 10, s * (w + 3.761), 1.494)
                ):
                    plane(*g.p(10, s * (w + 3.761))[:2], 1821 + j)
        if p in (bank, mall):
            continue
        for j in range(38, int(p.length) - 9, 123):
            if local.here(p, j):
                continue
            g = station(p, j)
            if not all(paved.contains(Point(g.p(0, s * (w + 0.96))[:2])) for s in [-1, 1]):
                continue
            for s in (-1, 1):
                u = g.child(0, 0, 0 if s == 1 else pi)
                y = w + 0.83
                if fit(u, -2.58, y, 0.32):
                    signal(u.child(-2.58, y), 1 if p == south else 2)
                face(rect(u, 0, y, 4, 1.04), 0.248, 109)
                face(rect(u, -4.5, w / 2, 0.266, w - 0.78), 0.175, 107)
                for i in range(0, int(2 * w)):
                    face(rect(u, -1.931, w - i - 0.537, 0.205, 0.219), 0.174, 107)
                if roads.contains(rect(u, -14.1, 2, 6, 3)):
                    arrow(u, -14.1, 2)
                if w > 7 and roads.contains(rect(u, -14.1, 5.32, 6, 3)):
                    arrow(u, -14.1, 5.32)
    traffic = []
    for p, a, b, s, num, name in [
        (strand, -1964, 386, 1, "15", "TRAFALGAR SQ"),
        (strand, -2116, 299, -1, "15", "TOWER HILL"),
        (strand, -2415, 145, 1, "9", "HAMMERSMITH"),
        (strand, -2591, 38, -1, "15", "TOWER HILL"),
        (strand, -2780, -101, 1, "11", "VICTORIA"),
        (aldwych, -2334, 332, 1, "6", "VICTORIA"),
        (south, -2970, -375, -1, "24", "HAMPSTEAD"),
        (south, -2922, -506, 1, "24", "PIMLICO"),
        (south, -2892, -688, -1, "11", "WATERLOO"),
        (south, -2896, -902, 1, "88", "CLAPHAM"),
        (cross, -2826, -999, 1, "12", "DULWICH"),
        (cross, -2672, -1007, -1, "159", "OXFORD CIRCUS"),
        (cross, -2546, -1015, 1, "148", "CAMBERWELL"),
        (green, -2951, -1076, 1, "11", "WATERLOO"),
        (side, -3092, -210, -1, "9", "ALDWYCH"),
    ]:
        d = p.project(Point(a, b))
        g = station(p, d).child(0, s * (2.81 if p == strand else 5.41), 0 if s == 1 else pi, 0.159)
        if roads.contains(rect(g, 0, 0, 11.8, 2.85)):
            traffic.append(rect(g, 0, 0, 12.5, 3.2))
            london_bus(g, num, name)
    from ned_street import taxi
    from cheapside import bicycle

    # Avoid stops, through junctions and other lane users.
    cabs = 0
    for p, d, s in [
        (strand, 50, -1),
        (strand, 149, 1),
        (strand, 339, -1),
        (strand, 533, 1),
        (strand, 573, 1),
        (strand, 683, -1),
        (strand, 825, 1),
        (strand, 956, -1),
        (strand, 1037, 1),
        (strand, 1112, 1),
        (aldwych, 238, 1),
        (aldwych, 131, -1),
        (south, 63, 1),
        (south, 85, 1),
        (south, 139, -1),
        (south, 310, 1),
        (south, 460, -1),
        (south, 558, 1),
        (south, 670, -1),
        (cross, 181, -1),
        (cross, 352, 1),
        (cross, 521, -1),
        (cross, 601, 1),
        (mall, 37, -1),
        (side, 97, 1),
        (east, 117, -1),
    ]:
        g = station(p, d).child(
            0,
            s * (2.59 if p == strand else 2.37 if p in (south, cross) else 3.07),
            0 if s == 1 else pi,
            0.156,
            key=30100 + cabs,
        )
        r = rect(g, 0, 0, 6.13, 2.437)
        if roads.contains(r) and not any(r.intersects(t) for t in traffic):
            taxi(g)
            cabs += 1
            traffic.append(r)
    print("West black cabs", cabs)
    for p, w in routes[:9]:
        for j in range(13, int(p.length), 47):
            if local.here(p, j):
                continue
            g = station(p, j)
            s = 1 if j % 2 else -1
            r = rect(g, 0, s * (w - 0.334), 0.701, 0.447)
            if roads.contains(r):
                face(r, 0.177, 110)
                for k in range(-4, 5):
                    face(rect(g, 0.068 * k, s * (w - 0.334), 0.022, 0.364), 0.179, 106)
            if j % 4 == 0 and fit(g, 6, s * (w + 1.297), 1.15):
                t = g.child(6, s * (w + 1.297))
                for x in (-0.41, 0.41):
                    t.rail((x, 0, 0.22), (x, 0, 1.05), 0.065, IRON)
                t.rail((-0.41, 0, 1.05), (0.41, 0, 1.05), 0.065, IRON)
                bicycle(t.child(0, 0.138, 0.083))
            if j % 3 == 1 and fit(g, 11, s * (w + 1.898), 1.3):
                t = g.child(11, s * (w + 1.898))
                for x in (-0.717, 0.717):
                    t.block(x, 0, 0.225, 0.122, 0.52, 0.43, IRON)
                    t.rail((x, s * 0.178, 0.413), (x, s * 0.282, 1.091), 0.073, IRON)
                for n in range(-2, 3):
                    t.block(0, 0.102 * n, 0.661, 1.95, 0.086, 0.066, 208)
                for z in [0.83, 0.941, 1.056]:
                    t.block(0, s * 0.267, z, 1.965, 0.064, 0.091, 208)
    for p, stops in (
        (strand, [92, 384, 655, 748, 918, 1080]),
        (south, [106, 379, 581]),
        (cross, [261]),
        (green, [93]),
        (courts, [71]),
    ):
        for v in stops:
            if local.here(p, v):
                continue
            g = station(p, v)
            w = next(w for q, w in routes if q == p)
            if fit(g, 0, w + 2.12, 0.72):
                boxphone(g.child(0, w + 2.12, pi / 2))
            if fit(g, 1.39, w + 2.12, 0.66):
                boxphone(g.child(1.39, w + 2.12, pi / 2))
            if fit(g, 21, -w - 0.866, 0.43) and w > 4.6:
                busstop(
                    g.child(21, -w + 4.983, pi),
                    "STRAND" if p == strand else "WHITEHALL" if p == south else "WESTMINSTER",
                )
    for d in [1, -1]:
        keeper(Frame(-2887, -809, pi / 2), d * 12.9)
        for j in range(6):
            bollard(Frame(-2887, -809, pi / 2), j * 3.5 - 8.75, 2.53 * d)
    face(park, 0.244, 2)
    for j in range(5):
        memorial(Frame(-2967, -1004 - j * 13.8, 0), 2.39 + j * 0.16)
        if j < 4:
            plane(-2962, -1010 - 13.8 * j, 790 + j)
    for j in range(6):
        plane(-2950 + j * 7.89, -1058, 807 + j)
    memorial(Frame(-2913, -1012, 2.9), 3.67)
    memorial(Frame(-2992, -286, 2.96), 4.7)
    for j, g in enumerate(around(Frame(-2992, -286, 0), 16, 11.7)):
        bollard(g, 0, 0)
    print("Kerb fittings", len(busy))
    return gardens
