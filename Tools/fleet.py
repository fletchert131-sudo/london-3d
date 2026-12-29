"""The west steps, Ludgate Hill and Fleet Street to the Temple Bar marker."""

import json
from math import atan2
from shapely.geometry import Polygon, Point, LineString, box
from mesh import root, poly, plan, cap, pieces, prism
from bank_forms import Frame

tile = json.loads((root / "Model/fleet.json").read_bytes())
plots = tile["buildings"]
replaced = {i for i, _, _, _, detail in plots if detail}
special = {16006124, 107643576, 4076420, 99275231, 732968085, 32893368, 220259155}
way = LineString(
    [
        (-851.37, 333.76),
        (-874.51, 341.22),
        (-921.36, 357.78),
        (-953.34, 369.16),
        (-961.47, 370.55),
        (-975, 370.86),
        (-1001.44, 371.06),
        (-1012.6, 371.88),
        (-1027.19, 374.31),
        (-1044.94, 379.11),
        (-1060.36, 386.03),
        (-1070.32, 392.15),
        (-1082.97, 402.85),
        (-1091.84, 412.29),
        (-1101.45, 420.21),
        (-1107.05, 423.48),
        (-1112.28, 425.36),
        (-1125.31, 426.8),
        (-1146.09, 427.64),
        (-1157.4, 428.78),
        (-1181.89, 432.67),
        (-1235.97, 445.41),
        (-1284.86, 458.96),
        (-1307.42, 465.28),
        (-1322.71, 466.94),
        (-1359, 468.12),
        (-1380.58, 469.44),
        (-1424, 470.47),
        (-1459, 471.1),
        (-1492.37, 471.41),
        (-1609.88, 474.71),
        (-1635.44, 474.7),
        (-1664.55, 473.08),
        (-1682.18, 471.7),
        (-1721.91, 466.42),
        (-1746.92, 460.34),
        (-1768.38, 452.27),
        (-1800, 442.65),
        (-1836.64, 432.95),
        (-1852.69, 428.68),
        (-1875.34, 423.8),
        (-1903.25, 416.33),
        (-1912, 414.11),
    ]
)


def station(d):
    p = way.interpolate(d)
    q = way.interpolate(d + 0.36)
    r = way.interpolate(max(0, d - 0.36))
    return Frame(p.x, p.y, atan2(q.y - r.y, q.x - r.x), key=2310)


def locate(x):
    return next(
        way.project(Point(x, a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0])))
        for a, b in zip(way.coords, list(way.coords)[1:])
        if a[0] >= x >= b[0]
    )


def face(p, z, m):
    for r in pieces(p):
        cap(plan(r, z), m, 2310)


def rect(g, x, y, w, d):
    return Polygon(
        [g.p(x + a * w, y + b * d)[:2] for a, b in ((-0.5, -0.5), (-0.5, 0.5), (0.5, 0.5), (0.5, -0.5))]
    )


def draw():
    import press, fleet_roads, spires

    face(box(-1912, 119, -1390, 724), 0.014, 1)
    corridor = way.buffer(15.85)
    for name, pts in tile["roads"]:
        p = LineString(pts).buffer(3.2).intersection(box(-1912, 119, -1390, 724)).difference(corridor)
        if not p.is_empty:
            face(p, 0.045, 3)
    from shapely import STRtree

    # The extract contains both whole footprints and nested outlines. Drawing both
    # puts two sets of windows and fascia letters on the same plane at Old Bailey.
    shapes = [poly(r) for _, r, *_ in plots]
    obstacles = STRtree(shapes)
    active = []
    for (i, _, h, levels, detail), a in zip(plots, shapes):
        if i in special or a.area < 6:
            continue
        if detail and any(
            shapes[n].area > a.area and a.intersection(shapes[n]).area > 0.95 * a.area
            for n in obstacles.query(a)
        ):
            continue
        if not detail or a.distance(way) > 22.3 or a.centroid.x > -1090:
            prism(a, 0.0, h, 30 + i % 7, i, 23)
            continue
        active.append((i, a, h, levels))
    for i, a, h, l in active:
        press.frontage(i, a, h, l, way, obstacles)
    # Catch coincident storefronts even if the way identifiers change.
    entrances = [Point(*centre[:2]) for _, centre, _, _ in press.units]
    assert all(u.distance(v) > 1.2 for j, u in enumerate(entrances) for v in entrances[:j])
    press.salisbury()
    press.express()
    press.telegraph()
    spires.draw()
    fleet_roads.draw()
    print("Fleet frontage", len(press.units), "shops", len(press.bays), "upper windows")
