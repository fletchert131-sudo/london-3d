"""Cheapside retail, streets and churchyards in the same map as Bank."""

from math import pi, sin, cos, atan2, hypot
from shapely.geometry import LineString, Point, Polygon, box
from mesh import poly, data, prism, pieces, cap, plan, root
from bank_forms import Frame

retail = {
    160093291,
    160093286,
    160093290,
    160093293,
    160093300,
    1313841228,
    156167685,
    156167672,
    159925755,
    156167674,
    172122692,
    93289253,
    156167673,
    320420940,
    44129340,
    517066110,
    517066123,
    33083748,
    302634013,
    356857426,
}
spine = LineString(
    [
        (-461, 410.82),
        (-481.21, 416.37),
        (-522.41, 426.53),
        (-543.52, 430.91),
        (-570, 437.6),
        (-594.6, 444.26),
        (-638.28, 455.94),
        (-669.95, 464.23),
        (-691.67, 469.93),
        (-710.94, 474.81),
        (-740, 482.24),
        (-776, 492.31),
        (-818, 504),
        (-854, 516),
    ]
)


def contains(x, y):
    return -855 < x < -459 and (spine.distance(Point(x, y)) < 16 or (-683 < x < -600 and 401 < y < 460))


# Station along Cheapside, with +y across the road to the south.
def at(s, key=2060):
    p = spine.interpolate(s)
    a = spine.interpolate(s - 0.4)
    b = spine.interpolate(s + 0.4)
    return Frame(p.x, p.y, atan2(b.y - a.y, b.x - a.x), key=key)


def surface(p, z, m):
    for part in pieces(p):
        cap(plan(part, z), m, 2060)


def rect(g, x, y, l, w):
    return Polygon(
        [g.p(x + a * l, y + b * w)[:2] for a, b in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]]
    )


def roadwork():
    from shapely.ops import unary_union
    from shapely.affinity import affine_transform
    from bank_forms import court
    from bank_street import boundary, signal, lamp, bollard
    from mesh import quad
    from wren import EDGE
    from lettering import letters

    old = affine_transform(boundary, [court.c, -court.s, court.s, court.c, court.x, court.y])
    routes = [spine.buffer(3.515, cap_style=2, join_style=1)]
    for path, r in [
        ([(-542.1, 405), (-543.52, 430.91), (-543.74, 443.87), (-541.03, 468.1)], 3.463),
        ([(-691.67, 469.93), (-700.4, 435.48)], 2.66),
        ([(-710.94, 474.81), (-704.41, 502.11)], 2.604),
        ([(-854, 516), (-872.34, 520.9)], 3.466),
    ]:
        routes.append(LineString(path).buffer(r, cap_style=2))
    history = (
        spine.buffer(17, cap_style=2)
        .union(box(-675, 403, -616, 454))
        .union(LineString([(-605.47, 441.36), (-612.38, 417), (-619, 398)]).buffer(4.6))
    )
    for r in routes[1:]:
        history = history.union(r.buffer(4.17))
    area = history.difference(old)
    road = unary_union(routes).buffer(2.97, quad_segs=5).buffer(-2.97, quad_segs=5).simplify(0.033)
    paving = area.difference(road)
    surface(area, 0.096, 104)
    surface(paving, 0.192, 105)
    kerb = road.buffer(0.294).difference(road).intersection(area)
    surface(kerb, 0.196, 106)
    surface(road.difference(road.buffer(-0.167)).intersection(area), 0.098, 113)
    for r in pieces(kerb):
        for ring in [r.exterior, *r.interiors]:
            pts = list(ring.coords)
            for a, b in zip(pts, pts[1:]):
                quad((*a, 0.095), (*b, 0.095), (*b, 0.195), (*a, 0.195), 106, 2060)
    # Buff tactile ramps and paired studs at the crossings. Break yellow lines there.
    crossings = [62.92, 103.9, 151.9, 230.5, 270.2, 336.4]
    skip = []
    for j, s in enumerate(crossings):
        g = at(s)
        skip.append(rect(g, 0, 0, 4.946, 9.1))
        for side in [-1, 1]:
            q = g.child(0, side * 3.809, pi if side > 0 else 0)
            surface(rect(q, 0, -0.582, 3.711, 1.158).intersection(paving), 0.203, 109)
            for k in range(13):
                surface(rect(g, 2.16 * side, (k - 6) * 0.497, 0.151, 0.131), 0.115, 107)
            # A bevel from the flags to the edge of the crossing table.
            q.face(
                (-1.822, 0.315, 0.198),
                (1.822, 0.315, 0.198),
                (1.822, 0.764, 0.097),
                (-1.822, 0.764, 0.097),
                106,
            )
            if j in (0, 2, 3, 5):
                signal(q.child(2.572, -0.564, pi / 2), side > 0)
            else:
                bollard(q, 2.37, -0.672)
            for k in range(6):
                for t in [-1, 1]:
                    surface(
                        rect(g, side * (5.28 + 0.344 * k), 1.691 * t, 0.212, 0.083).intersection(road),
                        0.109,
                        107,
                    )
        surface(rect(g, 0, 0, 4.051, 6.47).intersection(road), 0.102, 111)
    draw = area.difference(unary_union(skip))
    for t in (0.251, 0.401):
        surface(
            road.buffer(-t, quad_segs=4).boundary.buffer(0.036, quad_segs=3).intersection(draw), 0.112, 108
        )
    for s in range(23, 398, 8):
        g = at(s)
        if min(abs(s - c) for c in [*crossings, 84, 238, 259]) > 7:
            surface(rect(g, 0, 0, 2.217, 0.093), 0.111, 107)
    for s in [85, 239, 258]:
        g = at(s)
        limit = road.intersection(rect(g, 0, 0, 10.1, 6.01))
        surface(limit.boundary.buffer(0.046), 0.113, 108)
        for i in range(-4, 5):
            for sign in [-1, 1]:
                path = LineString([g.p(i * 2.37 + v * sign, v)[:2] for v in [-4.7, 4.7]])
                surface(path.buffer(0.045).intersection(limit), 0.114, 108)
    # Station each fitting against the kerb and reject conflicts with trees and street corners.
    busy = [(x, y, 0.534) for x, y in data["trees"]]
    busy.extend([(*at(s).p(0, side * 4.25)[:2], 3.515) for s in crossings for side in [-1, 1]])

    def free(f, x, y, r):
        u, v = f.p(x, y)[:2]
        if not paving.contains(Point(u, v).buffer(r + 0.093)):
            return False
        if any(hypot(a - u, b - v) < r + radius + 0.207 for a, b, radius in busy):
            return False
        busy.append((u, v, r))
        return True

    for side in (-1, 1):
        for i in range(21):
            g = at(23 + 18.117 * i + (side + 1) * 4.04)
            if free(g, 0, side * 4.349, 0.38):
                lamp(g, 0, side * 4.349)
            for j in range(2):
                p = g.child(4.9 + j * 7.142, side * 3.114)
                if (
                    not road.contains(rect(p, 0, 0, 0.962, 0.62))
                    or min(abs(23 + 18.117 * i + 5 + j * 7 - s) for s in crossings) < 3
                ):
                    continue
                surface(rect(p, 0, 0, 0.68, 0.3), 0.113, 113)
                for k in range(9):
                    p.block((k - 4) * 0.069, 0, 0.114, 0.033, 0.274, 0.007, EDGE)
        for s in [
            23,
            35,
            46,
            52,
            74,
            94,
            109,
            141,
            158,
            172,
            189,
            196,
            204,
            211,
            224,
            249,
            266,
            274,
            301,
            333,
            345,
        ]:
            g = at(s)
            if free(g, 0, side * 4.146, 0.172):
                bollard(g, 0, side * 4.146)
    for j in range(5):
        g = at(47 + j * 66)
        for s in [-1, 1]:
            h = g.child(0, s * 1.727, pi if s < 0 else 0)
            # Tyres are narrow painted rings, in the plane of the carriageway.
            for x in [-0.519, 0.519]:
                surface(
                    Point(*h.p(x, 0)[:2]).buffer(0.304, quad_segs=9).boundary.buffer(0.037, quad_segs=2),
                    0.113,
                    107,
                )
            for pts in [
                [(-0.519, 0), (-0.162, 0.275), (0.31, 0.267), (0.014, 0), (-0.519, 0)],
                [(-0.202, 0.39), (0.014, 0)],
                [(0.519, 0), (0.27, 0.411), (0.41, 0.411)],
            ]:
                surface(LineString([h.p(*t)[:2] for t in pts]).buffer(0.038), 0.115, 107)
    for s in (103.9, 151.9):
        for t in [-1, 1]:
            h = at(s).child(0, t * 2.611, pi if t > 0 else 0)
            letters(h, "LOOK RIGHT", 0, 0, 0.118, 2.36, 0.362, 107, road=True)
    return road, paving


def bicycle(f):
    from wren import bezel, IRON, EDGE

    for x in [-0.513, 0.513]:
        g = f.child(x, 0, pi / 2)
        bezel(g, 0, 0, 0.545, 0.334, 0.047, IRON, 22)
        bezel(g, 0.006, 0, 0.545, 0.293, 0.014, EDGE, 20)
        for j in range(9):
            g.rail((0, 0, 0.545), (0, 0.312 * cos(j * 0.698), 0.545 + 0.312 * sin(j * 0.698)), 0.009, EDGE)
    for points in [
        [(-0.513, 0.545), (-0.161, 1.027), (0.337, 1.012), (0.05, 0.562), (-0.513, 0.545)],
        [(-0.193, 1.133), (0.05, 0.562)],
        [(0.513, 0.545), (0.303, 1.221), (0.162, 1.271)],
    ]:
        for a, b in zip(points, points[1:]):
            f.limb((a[0], 0, a[1]), (b[0], 0, b[1]), 0.023, 0.023, 183, 6)
    f.block(-0.191, 0, 1.13, 0.24, 0.14, 0.053, IRON)
    f.block(0.163, 0, 1.245, 0.054, 0.522, 0.052, IRON)


def square():
    from bow import church
    from wren import ASH, TRIM, SHADE, BRONZE, IRON, figure, railings
    from bank_street import bollard
    from shops import bouquet, GREEN, CALICO

    f = church.child(-20.11, 1.71, pi, key=2056)
    # Churchyard sett border, fountain-side flower stall, benches and statue.
    for k in range(3):
        p = rect(f, 0, 0, 6.267 + k * 1.101, 7.321 + k * 1.081)
        surface(p.boundary.buffer(0.091), 0.199, 111 if k % 2 else 106)
    for z, w, h, m in [
        (0.19, 2.36, 0.194, SHADE),
        (0.38, 2.02, 0.207, ASH),
        (0.582, 1.643, 1.497, ASH),
        (2.076, 1.907, 0.146, TRIM),
    ]:
        f.block(0, 0, z, w, w, h, m)
    f.block(-0.838, 0, 0.977, 0.051, 0.871, 0.583, BRONZE)
    figure(f.child(0, 0, pi, 2.199), 2.64, BRONZE)
    f.limb((0.389, 0.286, 3.747), (0.686, 0.363, 2.224), 0.033, 0.024, BRONZE)
    f.ball(0, 0, 4.618, 0.333, 0.361, 0.087, BRONZE)
    for x, y, a in [(-19, -5.82, 0), (-21.318, -8.11, pi / 2), (-22.681, 6.19, pi / 2)]:
        g = church.child(x, y, a, key=2057)
        for i in (-1, 1):
            for j in (-1, 1):
                g.block(0.229 * i, 0.81 * j, 0.183, 0.081, 0.065, 0.454, IRON)
            g.rail((0.227, 0.81 * i, 0.607), (0.337, 0.81 * i, 1.063), 0.052, IRON)
        for j in range(5):
            g.block((j - 2) * 0.103, 0, 0.59, 0.094, 2.129, 0.058, 180)
            if j < 3:
                g.block(0.296 + j * 0.02, 0, 0.742 + j * 0.107, 0.071, 2.129, 0.098, 180)
    for j in range(2):
        g = church.child(-15.737 - j * 3.78, 13.223, -pi / 2, key=2058)
        g.lathe(0, 0, [(0.16, 0.179), (0.41, 0.181), (0.413, 0.049), (3.21, 0.043)], IRON, 9)
        for i in range(12):
            a = i * pi / 6
            b = a + pi / 6
            g.face(
                (0, 0, 3.203),
                (1.803 * cos(a), 1.803 * sin(a), 2.452),
                (1.803 * cos(b), 1.803 * sin(b), 2.452),
                (0, 0, 3.203),
                GREEN if j else CALICO,
            )
        for i in range(4):
            g.block(-0.92, (i - 1.5) * 0.522, 0.193, 0.582, 0.491, 0.391, 180)
            bouquet(g.child(-0.92, (i - 1.5) * 0.522, 0, 0.587), j + i)
    railings(church.child(-14.412, -9.318), 0, 0, 0.19, 4.998, 1.201)
    for s in (-1, 1):
        bollard(church, -15.993 + s * 1.894, 27.193)


def precinct():
    from cathedral import crossing
    from wren import railings, TRIM, SHADE
    from bank_street import lamp, bollard
    from trees import plane

    f = crossing.child(0, 0, key=2053)
    # A clear apron around the broad west steps. Two sections of fenced garden flank the transepts.
    forecourt = rect(f, -96.871, 0, 46.217, 67.841)
    surface(forecourt, 0.147, 105)
    for j in range(6):
        surface(rect(f, -96.871, 0, 42.132 - j * 1.39, 64.33 - j * 1.39).boundary.buffer(0.054), 0.149, 106)
    for s in [-1, 1]:
        for i in range(4):
            lamp(f, -112 + 7.112 * i, s * 20.031, True)
        for j in range(6):
            bollard(f, -114 + 4.117 * j, s * 24.357)
        for x, w in [(-41.907, 43.413), (44.213, 44.034)]:
            g = f.child(x, s * 32.181, -s * pi / 2)
            surface(rect(g, 0, 0, 16.573, w), 0.147, 2)
            railings(g, -8.433, 0, 0.419, w, 1.879, 0.228)
            g.block(-8.431, 0, 0.072, 0.481, w, 0.42, SHADE)
            for i in range(6):
                g.block(-8.414, (i / 5 - 0.5) * w, 0.098, 0.66, 0.685, 2.422, TRIM)
            for j in range(4):
                a, b = g.p(-3.5 + 1.89 * (j % 2), (0.5 - j / 3) * w * 0.749)[:2]
                plane(a, b, 2100 + j + int(x) * 10 + 600 * s)
        for j in range(8):
            lamp(f, -72.8 + 20 * j, s * 44.568)
        for j in range(3):
            lamp(f, 78.7, s * (4.46 + 11.8 * j))
    # The churchyard road bends to meet New Change.
    route = LineString(
        [
            (-1111, 428),
            (-1095, 421),
            (-1077, 409),
            (-1051, 398),
            (-1023, 391),
            (-978, 386),
            (-921, 371),
            (-859, 357),
        ]
    )
    wrap = LineString(
        [(-849, 355), (-838, 401), (-842, 430), (-851, 454), (-860, 472), (-859, 490), (-855, 516)]
    )
    for path in (route, wrap):
        road = path.buffer(4.671, cap_style=2)
        surface(road, 0.157, 104)
        for z, off in [(0.165, 0.239), (0.169, 0.412)]:
            surface(road.buffer(-off).boundary.buffer(0.038), z, 108)
        surface(road.buffer(0.24).difference(road), 0.187, 106)
        for i in range(4, int(path.length), 7):
            p = path.interpolate(i)
            q = path.interpolate(i + 2.874)
            surface(LineString([p, q]).buffer(0.061), 0.177, 107)
    east = rect(f, 76.991, 1.22, 18.45, 54.437)
    surface(east, 0.124, 105)


def draw():
    import json, shops

    horizon = json.loads((root / "Model/horizon.json").read_bytes())
    for source in [data, horizon]:
        for i, r, h, *_ in source["buildings"]:
            p = poly(r)
            if i in retail:
                shops.row(i, p, h, spine)
            elif i == 160621947:
                # The combined school footprint includes the tower and the raised walk
                # outside the precinct. Keep the two wings clear of the tower and road.
                road = LineString([(-849, 355), (-838, 401), (-842, 430), (-851, 454), (-860, 472)]).buffer(
                    5.35
                )
                clear = box(-876, 420, -833, 451.7).union(road)
                for wing in pieces(p.difference(clear)):
                    if wing.area > 38:
                        prism(wing, 0, h, 32, i)
    road, paved = roadwork()
    square()
    precinct()
    for s in (121.4, 123.8, 127.1, 131.6):
        g = at(s, 2059).child(0, 4.65)
        for k in [-1, 1]:
            g.limb((k * 0.432, 0, 0.19), (k * 0.432, 0, 1.049), 0.034, 0.034, 178, 8)
        g.rail((-0.432, 0, 1.038), (0.432, 0, 1.038), 0.071, 178)
        if s != 127.1:
            bicycle(g.child(0, 0.21, 0.09))
    print("Shopfronts", len(shops.entries))
