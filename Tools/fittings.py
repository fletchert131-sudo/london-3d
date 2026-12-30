"""Carriageway furniture on existing road alignments. All lengths in metres."""

from math import cos, sin, pi, atan2
from shapely.geometry import Point, Polygon
from bank_forms import Frame
from mesh import cap, plan, pieces, tri
from lettering import letters

# Way and local station. The road centre remains clear for walking and flying.
GRACE = {44829971, 1554689569}
TOOLEY = {171784230, 902848242, 902848243, 902848244, 1164042494, 1164042495, 1164042498}
FENCHURCH = {1458837938, 686373529, 141368177, 23276035}
STREETS = GRACE | TOOLEY | FENCHURCH


def onroad(line, d, i):
    x, y = line.interpolate(d).coords[0]
    a, b = line.interpolate(max(0, d - 0.12)).coords[0]
    return Frame(x, y, atan2(y - b, x - a), key=i)


def patch(g, x0, x1, y0, y1, h, m):
    g.face((x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h), m)


def cover(g):
    # Cast double ring. The grooves and lifting eyes are separate so the
    # lid stays flush and doesn't get in the way of a wheel or a camera.
    for j in range(16):
        a, b = pi * j / 8, pi * (j + 1) / 8

        def point(a, r, z=0.066):
            return r * cos(a), r * sin(a), z

        g.face(point(a, 0.394), point(b, 0.394), point(b, 0.343), point(a, 0.343), 113)
        tri(g.p(0, 0, 0.07), g.p(*point(a, 0.343, 0.07)), g.p(*point(b, 0.343, 0.07)), 110, g.key)
    for s in (-1, 1):
        patch(g, -0.06, 0.06, s * 0.214 - 0.028, s * 0.214 + 0.028, 0.076, 113)


def island(g, r):
    for s in (-1, 1):
        q = g.child(0, s * r * 0.494, 0 if s == 1 else pi)
        # Lane arrows point with the left-hand traffic.
        patch(q, -1.82, 0.31, -0.082, 0.082, 0.078, 107)
        for v in (-1, 1):
            q.face((0.212, 0, 0.078), (0.001, v * 0.467, 0.078), (0.308, v * 0.467, 0.078), (1.31, 0, 0.078), 107)


def waymark(line, r, i):
    from fleet_roads import bike

    if i in (44829971, 1458837938, 1554689569, 686373529, 902848243, 1164042498):
        d = {44829971: 38, 1458837938: 49, 1554689569: 10, 686373529: 21, 902848243: 10, 1164042498: 14}[i]
        g = onroad(line, d, i)
        if i in (1554689569, 902848243, 1458837938):
            island(g, r)
        else:
            for s in (-1, 1):
                f = g.child(0, s * (r - 1.149), 0 if s == 1 else pi)
                bike(f)
                for j in range(-2, 3):
                    patch(f, j * 2 - 0.532, j * 2 + 0.532, -0.817, -0.711, 0.073, 107)
    if i == 44829971:
        g = onroad(line, 65, i)
        # A narrow kerb-side bus marking with dashed cage and two lines of type.
        f = g.child(0, r * 0.521)
        for j in range(-7, 8):
            patch(f, j * 1.48 - 0.289, j * 1.48 + 0.289, -1.148, -1.033, 0.069, 108)
        for x in (-11.08, 11.08):
            patch(f, x - 0.058, x + 0.058, -1.15, 1.136, 0.069, 108)
        for x, word in [(-2.765, "BUS"), (0.186, "STOP")]:
            letters(f, word, x, 0, 0.079, 1.613, 1.82, 108, road=True, weight=0.074)
        from fleet_roads import stop_post

        stop_post(g.child(4.86, r + 0.67, pi), "GRACECHURCH ST")


def lane(line, r, i, kind, surface):
    major = i in STREETS
    if major:
        waymark(line, r, i)
    count = 0
    for d in range(8 + i % 8, int(line.length) - 3, 26 + (i % 17)):
        g = onroad(line, d, i)
        s = 1 if (i + d) % 2 else -1
        y = 0.79 * s
        q = g.child(0, y)
        if surface.contains(Point(q.x, q.y).buffer(0.624, quad_segs=3)):
            cover(q)
            count += 1
    # A narrow dark seam between the wearing course and the gutter.
    if r > 0.93 and line.length > 2.11:
        band = line.buffer(r - 0.101, cap_style=2, join_style=3).difference(
            line.buffer(r - 0.181, cap_style=2, join_style=3)
        )
        for part in pieces(surface.intersection(band)):
            cap(plan(part, 0.055), 113, i)
    # Saw cuts through resurfaced tarmac. Clip every mark to the same
    # junction cutouts used for the yellow lines and dashed centre.
    if (major or i % 7 == 0) and line.length > 12:
        for d in range(6, int(line.length) - 4, 19 + i % 9):
            f = onroad(line, d, i)
            y = 0.462 * r * (1 if d % 2 else -1)
            wid = 0.416 + 0.12 * (i % 3)
            ends = [
                (-1.54, y - wid),
                (-1.17, y - wid - 0.09),
                (2.03, y - wid),
                (2.05, y + wid),
                (-1.533, y + wid),
            ]
            p = Polygon([f.p(x, y)[:2] for x, y in ends])
            if surface.contains(p):
                cap(plan(p, 0.054), 104, 65518)
                for q in pieces(p.difference(p.buffer(-0.029, join_style=2))):
                    cap(plan(q, 0.056), 113, i)
    return count


def mast(x, y, a, i):
    f = Frame(x, y, a, key=i)
    f.block(0, 0, 0.026, 0.303, 0.303, 0.328, 178)
    f.lathe(
        0,
        0,
        [
            (0.343, 0.172),
            (0.416, 0.179),
            (0.507, 0.13),
            (1.138, 0.111),
            (1.221, 0.153),
            (1.305, 0.085),
            (6.126, 0.066),
            (6.238, 0.108),
        ],
        178,
        7,
    )
    for z in (1.255, 5.667, 6.143):
        f.block(0, 0, z, 0.199, 0.199, 0.056, 227)
    f.rail((0, 0, 5.475), (0.812, 0, 6.081), 0.068, 178)
    f.rail((0, 0, 6.133), (1.703, 0, 6.133), 0.106, 178)
    f.block(1.708, 0, 6.052, 1.182, 0.418, 0.179, 178)
    f.block(1.709, 0, 6.001, 1.031, 0.379, 0.066, 26)
    f.block(1.713, 0, 6.212, 0.736, 0.347, 0.096, 228)


def join_ways(roads, markings, board, river):
    # Square line caps that meet on a bend leave two triangular holes which
    # become kerbs across the lanes. Fuse shared nodes before extracting the
    # pavement. Keep each way for the paint pass and add only missing asphalt.
    from collections import defaultdict
    from mesh import unary_union

    nodes = defaultdict(list)
    for j, (line, r, _, _) in enumerate(markings):
        for xy in (line.coords[0], line.coords[-1]):
            nodes[xy].append((j, r))
    joins = []
    for xy, arms in nodes.items():
        if len(arms) < 2:
            continue
        r = min(w for _, w in arms)
        disc = Point(xy).buffer(r, quad_segs=5)
        plug = disc.difference(unary_union([roads[j] for j, _ in arms]))
        if plug.area > 0.001 and not plug.is_empty:
            for q in pieces(plug.intersection(board).difference(river)):
                cap(plan(q, 0.047), 104, 65516)
        joins.append(disc)
    print("Joined carriageway ends", len(joins))
    return roads + [unary_union(joins).intersection(board).difference(river)]
