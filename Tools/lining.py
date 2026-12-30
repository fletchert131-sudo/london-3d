"""Line the combined road surface. Don't carry kerb paint across side roads."""

from shapely import STRtree
from shapely.ops import substring
from mesh import cap, plan, pieces, unary_union


def paint(roads, markings):
    def lay(strip, m, z):
        for part in pieces(strip):
            if part.area > 0.003:
                cap(plan(part, z), m, road)

    from fittings import lane

    covers = 0
    index = STRtree(roads)
    dashes = edges = 0
    for j, (line, r, k, road) in enumerate(markings):
        if r < 1.74 or line.length < 1.2 or roads[j].is_empty:
            continue
        near = index.query(roads[j], predicate="intersects")
        surface = roads[j]
        # The other carriageways punch holes for the intersection.
        if len(near) > 1:
            other = unary_union([roads[n] for n in near if n != j])
            surface = surface.difference(other.buffer(0.35, quad_segs=2))
        if road in GATE:
            surface = surface.difference(table(line, r, road))
        if surface.is_empty:
            continue
        covers += lane(line, r, road, k, surface)
        if r < 2.1 and road not in AXE:
            continue
        offsets = (0.278,) if r < 2.88 and road not in AXE else (0.241, 0.434)
        for offset in offsets:
            band = line.buffer(r - offset + 0.046, cap_style=2, join_style=3).difference(
                line.buffer(r - offset - 0.046, cap_style=2, join_style=3)
            )
            strip = band.intersection(surface)
            edges += strip.area / 0.092
            if road in RED_ROUTE:
                for part in pieces(strip):
                    cap(plan(part, 0.059), 8, 65520)
            else:
                lay(strip, 8, 0.059)
        if r < 2.88:
            continue
        for a in range(0, int(line.length), 7):
            b = min(a + 2.7, line.length)
            if b - a < 0.44:
                continue
            dash = substring(line, a, b).buffer(0.064, cap_style=2).intersection(surface)
            if dash.area > 0.095:
                lay(dash, 4, 0.062)
                dashes += 1
    print("Flush access covers",covers)
    print("City carriageways", len(roads), "dashes", dashes, "metres of edge paint", round(edges))


# Local metre stations on the retained OpenStreetMap ways.
# Use fitted geometry, not labels implying current traffic restrictions.
GATE = {44829971: 8, 1458837938: 18, 171784230: 14, 902848244: 7, 331069828: 36, 1377594995: 22, 939580167: 8, 1054959912: 22, 4066358: 8, 1138013453: 22}
AXE = {4066358, 1138013453, 1138013448, 1054959908, 4479192, 4066359}
RED_ROUTE = {44829971,1554689569,331069828, 1377594995, 1377594986, 1068540399, 1068540400}


def table(line, r, i):
    from math import atan2, pi
    from bank_forms import Frame
    from bank_street import signal, bollard
    from lettering import letters
    from shapely.geometry import Polygon

    d = GATE[i]
    x, y = line.interpolate(d).coords[0]
    a, b = line.interpolate(d - 0.15).coords[0]
    g = Frame(x, y, atan2(y - b, x - a), key=i)
    width = 1.732

    def strip(x, y, z, l, w, m):
        g.face(
            (x - l / 2, y - w / 2, z),
            (x + l / 2, y - w / 2, z),
            (x + l / 2, y + w / 2, z),
            (x - l / 2, y + w / 2, z),
            m,
        )

    for s in (-1, 1):
        # Level access and tactile paving from pavement to carriageway.
        strip(0, s * (r + 0.809), 0.171, 3.413, 1.449, 109)
        g.face(
            (-width, s * (r + 0.159), 0.176),
            (width, s * (r + 0.159), 0.176),
            (width, s * (r - 0.469), 0.052),
            (-width, s * (r - 0.469), 0.052),
            106,
        )
        strip(-2.63 * s, r * 0.496 * s, 0.073, 0.199, r * 0.942, 107)
        for j in range(-int((r - 0.42) / 0.446), int((r - 0.42) / 0.446) + 1):
            strip(s * width, j * 0.446, 0.076, 0.117, 0.095, 107)
        h = g.child(0, s * (r - 0.866), -s * pi / 2)
        letters(h, "LOOK RIGHT", -0.12, 0, 0.078, 2.269, 0.322, 107, road=True, weight=0.125)
        if i not in AXE:
            signal(g.child(-s * 2.08, s * (r + 0.612), 0 if s == 1 else pi), s > 0)
        else:
            bollard(g, -s * 2.067, s * (r + 0.42))
        strip(s * 4.114, s * (r - 0.303), 0.078, 0.789, 0.361, 110)
        for k in range(8):
            strip(s * 4.114 + 0.09 * (k - 3.5), s * (r - 0.303), 0.087, 0.032, 0.325, 113)
    return Polygon([g.p(u, v)[:2] for u, v in [(-3, -r - 1), (3, -r - 1), (3, r + 1), (-3, r + 1)]])
