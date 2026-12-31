"""Geographic join from Whitehall to Kensington. Road surfaces are separate from the collision mesh."""

import json
from functools import lru_cache
from math import atan2, cos, pi, sin

import arches
import brompton
import brompton_road
import buckingham
import collections_london
import gardens
import knightsbridge
import lanes
import mesh
import park_edge
import praed
import station_rows
import terraces
import west_towers
import western_forms
from bank_forms import Frame
from bank_street import lamp
from fleet import face, rect
from horse import chimney
from lettering import letters
from mesh import cap, pieces, plan, poly, prism, root
from omnibuses import london_bus
from route import station
from shapely import LineString, Point, STRtree, contains_xy, prepare, unary_union
from trees import plane
from wren import ASH, BRICK, GILT, IRON, LEAD, TRIM

axis = buckingham.axis
marble = Frame(-5165.26, 359.83, pi / 2 + 0.205, key=58170)
wellington = Frame(-4603.82, -824.88, 0.04, key=58180)
harrods = Frame(-5491, -1155, atan2(87, 98) - pi / 2, key=58190)
va = Frame(-6099.35, -1539.3, pi / 2 + 0.247, key=58220)
science = Frame(-6226.24, -1381.10, pi + 0.12, key=58270)
kensington = Frame(-7138, -540, pi + 0.24, key=58290)
tile = json.loads((root / "Model/royal.json").read_bytes())
forms = {int(i): poly(r).buffer(0) for i, r in tile["forms"].items()}


@lru_cache(None)
def clearings():
    return unary_union(
        [poly(r).buffer(2) for r in tile["water"]] + [rect(axis, 526, 0, 962, 42), forms[17074208].buffer(2)]
    )


def skin(q, z, m, key):
    for p in pieces(q):
        cap(plan(p, z), m, key)


def frontage(i, f, height, width, material):
    cut = forms[i].difference(rect(f, -2, 0, 10, width + 1))

    def front(t):
        u, v = t.x - f.x, t.y - f.y
        return abs(v * f.c - u * f.s) < width * 0.52 and abs(u * f.c + v * f.s) < 6

    for p in pieces(cut):
        prism(p, 0, height, material, f.key, LEAD)
        if i != 25739565:
            arches.bays(p, height, f.key, 5.1, 4.85, skip=front)
    f.block(1.6, 0, 0.01, 3.2, width, height - 0.01, material)


def museums():
    frontage(25739565, harrods, 28, 130, BRICK)
    knightsbridge.harrods(harrods)
    brompton.elevation(harrods)
    brompton.returns(forms[25739565])
    brompton.roof(harrods)
    frontage(29795, va, 21.8, 154, BRICK)
    knightsbridge.victoria_albert(va)
    f = science
    frontage(27765411, f, 23.6, 66, ASH)
    for j in range(-7, 8):
        t = f.child(0, j * 4.26, key=f.key + j)
        for z in [1, 7.24, 12.37, 17.47]:
            t.block(-0.05, 0, z, 0.28, 3.43, 4.12, 120)
            for s in (-1, 1):
                t.block(-0.24, s * 0.62, z, 0.12, 0.074, 4.14, IRON)
            for k in range(1, 5):
                t.block(-0.24, 0, z + k * 0.819, 0.13, 3.52, 0.077, IRON)
        for s in (-1, 1):
            t.block(-0.48, s * 1.945, 0.22, 1.08, 0.42, 21.16, TRIM)
    for z in [5.36, 21.56, 23.33]:
        f.block(-0.8, 0, z, 1.86, 66.5, 0.36, TRIM)
    f.block(-1.82, 0, 4.73, 4.2, 22.09, 1.26, IRON)
    letters(f, "SCIENCE MUSEUM", -3.96, 0, 5.04, 14.63, 0.64, 132)
    p = forms[904705]
    prism(p, 0, 15.8, BRICK, 58290, LEAD)
    arches.bays(p, 15.8, 58290, 3.26, 4.32, 0.98)
    from shapely.geometry.polygon import orient

    pts = list(orient(p.simplify(1.33)).exterior.coords)
    for a, b in zip(pts, pts[1:]):
        w = LineString([a, b]).length
        if w < 9:
            continue
        t = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[0] - a[0], a[1] - b[1]), key=58295)
        for s in (-1, 1):
            t.block(-0.14, s * (w / 2 - 0.34), 0.23, 0.48, 0.48, 15.62, TRIM)
        for j in range(int(w / 14)):
            chimney(t, 3.24, (j + 0.5) * 14 - w * 0.5, 15.74, 3.66)


def avenue():
    # The two openings flanking the closed central vault are the carriageways.
    ring = Point(axis.x, axis.y)
    road = ring.buffer(57, quad_segs=48).difference(ring.buffer(41.92, quad_segs=48))
    road = road.union(rect(axis, 523, 0, 946, 17.4)).union(rect(axis, 974, 0, 64, 24.36))
    walk = road.buffer(4.67, quad_segs=4).difference(ring.buffer(41.92, quad_segs=48))
    apron = rect(axis, -74.4, 1.06, 61.4, 141)
    road = road.difference(apron)
    face(walk.difference(apron), 0.252, 105)
    skin(road, 0.267, 104, 59200)
    face(road.difference(road.buffer(-0.239)), 0.273, 113)
    for x in range(62, 935, 8):
        for y in (-4, 0, 4):
            face(rect(axis, x, y, 2.9, 0.124), 0.278, 107)
    for s in (-1, 1):
        for y in (7.98, 8.26):
            face(rect(axis, 500, s * y, 880, 0.107), 0.278, 108)
        for x in range(72, 937, 25):
            t = axis.child(x, s * 10.1, pi if s > 0 else 0, 0.13, key=59113 + x)
            lamp(t, 0, 0, True)
            if x % 50 == 22:
                t.lathe(3.1, 0.11, [(0, 0.168), (1.2, 0.112), (12.6, 0.076)], IRON, 8)
                t.ball(3.1, 0.11, 12.69, 0.157, 0.157, 0.23, GILT)
                buckingham.standard(t.child(3.1, 0.11, 0, 10.31), 4.12, 2.26)
        for j in range(73):
            x = 64 + 12.34 * j
            plane(*axis.p(x, 16.46 * s)[:2], 4500 + j + s * 82)
        for y in (4.42, 12.6):
            face(rect(axis, 980, s * y, 42, 1.08), 0.314, 106)
            for x in [960, 963, 966, 969, 972, 975, 978]:
                t = axis.child(x, y * s)
                t.lathe(
                    0, 0, [(0.31, 0.171), (0.44, 0.14), (1.07, 0.086), (1.18, 0.13), (1.25, 0.047)], IRON, 8
                )
        for x in (113, 417, 798, 946):
            for k in range(17):
                face(rect(axis, x + 1.8 * s, s * (k * 0.468 + 0.33), 0.198, 0.191), 0.279, 107)
            face(rect(axis, x, s * 9.53, 3.6, 1.22), 0.282, 109)
        for j in range(6):
            a = s * (0.384 + j * 0.355)
            g = axis.child(59.3 * cos(a), 59.3 * sin(a), a, 0.12)
            lamp(g, 0, 0, True)
    gardens.flowers(axis)
    for s in (-1, 1):
        face(
            LineString(
                [axis.p(71.4 * cos(i * 0.026), s * 71.4 * sin(i * 0.026))[:2] for i in range(14, 51)]
            ).buffer(4.55),
            0.278,
            2,
        )
        for j in range(21):
            t = axis.child(-49 - j * 6.7, s * 83.2)
            plane(t.x, t.y, j + 5645 + 47 * s)


def district():
    from lexham import ROYAL as lexham_terraces
    land = poly(tile["land"][0])
    parks = unary_union([poly(r).buffer(0) for r in tile["parks"]])
    water = unary_union([poly(r).buffer(0) for r in tile["water"]])
    face(land, 0, 1)
    face(parks, 0.078, 2)
    skin(water, 0.136, 2, 59201)
    lines = [(name, w, LineString(coords)) for name, w, coords in tile["roads"]]
    points = json.loads((root / "Model/places.json").read_bytes())
    lines = brompton_road.road(harrods, lines, points)
    # Angela Hooper Place is a paved pedestrian passage, not a traffic lane.
    lines = [(n, 2.47 if n == "Angela Hooper Place" else w, c) for n, w, c in lines]
    street = unary_union([q.buffer(w, quad_segs=3) for _, w, q in lines if w > 2.5]).intersection(land)
    paths = unary_union([q.buffer(w, quad_segs=2) for _, w, q in lines if w <= 2.5]).intersection(land)
    pavement = street.buffer(2.06, quad_segs=2).intersection(land)
    # The main shopping streets have deeper flagstone aprons. Carry them
    # up to the shop thresholds without paving park grass or lakes.
    aprons = unary_union(
        [
            c.buffer(w + 5.15, quad_segs=2)
            for name, w, c in lines
            if w > 2.5 and name in terraces.SHOPS | station_rows.RETAIL | {"Bayswater Road"}
        ]
    )
    pavement = pavement.union(aprons.intersection(land).difference(parks).difference(water))
    for n, _, c in lines:
        if n == "Angela Hooper Place":
            pavement = pavement.union(c.buffer(3.75, quad_segs=2))
    face(paths, 0.098, 105)
    # Connect the recessed shop entrances and the columns at the edges
    # of the paved court, including where the footway widens at either end.
    forecourts = unary_union(
        [
            poly(r).buffer(2.2, quad_segs=2)
            for i, r, _ in tile["plots"]
            if i in (385880915, 385880916, 118705197, 732443283, 753293010)
        ]
    )
    surface = pavement.union(forecourts.intersection(land).difference(parks).difference(water))
    face(surface.difference(street), 0.219, 105)
    face(street, 0.151, 104)
    face(street.difference(street.buffer(-0.21, quad_segs=1)), 0.157, 113)
    # Water takes precedence over paths except at actual crossings.
    for name, w, q in lines:
        if w <= 2.5 and q.intersects(water) and q.length > 6 and not water.contains(q):
            face(q.buffer(w, quad_segs=2).intersection(water.buffer(0.18)), 0.144, 105)
    major = {
        "Piccadilly",
        "Knightsbridge",
        "Brompton Road",
        "Cromwell Road",
        "Exhibition Road",
        "Kensington Gore",
        "Kensington Road",
        "Park Lane",
        "Hyde Park Corner",
        "Constitution Hill",
        "Pall Mall",
        "Regent Street",
        "Grosvenor Place",
    }
    plots = [poly(r).buffer(0) for i, r, h in tile["plots"]]
    tree = STRtree(plots)
    prepare(street)
    buses = set()
    lights = []
    for name, w, q in lines:
        if w < 3.3 or q.length < 11:
            continue
        if name not in major:
            continue
        for s in (-1, 1):
            for d in range(16, int(q.length - 13), 42):
                f = station(q, d)
                x, y, _ = f.p(0, s * (w + 1.13))
                if not contains_xy(street, x, y) and not len(tree.query(Point(x, y).buffer(0.58))):
                    lights.append((x, y, f.a))
        if (
            name not in buses
            and q.length > 56
            and q.distance(Point(harrods.x, harrods.y)) > 135
            and name in {"Brompton Road", "Piccadilly", "Kensington Gore", "Cromwell Road"}
        ):
            t = station(q, q.length * 0.5)
            london_bus(
                t.child(0, -w * 0.46, 0, 0.15),
                "14" if name in ("Piccadilly", "Brompton Road") else "74",
                "PUTNEY",
            )
            buses.add(name)
    for j, (x, y, a) in enumerate(lights[::3]):
        lamp(Frame(x, y, a, key=52341 + j), 0, 0)
    print("Royal roads", len(mesh.buf) // 48, flush=True)
    avoid = unary_union(
        [
            clearings(),
            rect(axis, -26, 0, 194, 175),
            forms[372860405].buffer(4),
            Point(-6468, -842).buffer(26),
            LineString([(-6436, -916), (-6473, -849)]).buffer(12),
            forms[904705],
            forms[5208404],
        ]
    )
    older = json.loads((root / "Model/west.json").read_bytes())
    clearways = brompton_road.frontage(harrods, lines)
    lanes.detail(lines, street, pavement, tree, points, clearways)
    gardens.parkland(tile, older, points, parks, paths, street, avoid, tree)
    terraces.frontages(tile, plots, lines, points)
    station_rows.draw(tile, plots, lines, points)
    praed.pavement()
    for (i, r, h), q in zip(tile["plots"], plots):
        if i == 27186037 or i in lexham_terraces:
            continue
        detail = i in {54478457, 4266524, 120316250, 211484721, 26706806, 3848545}
        for p in pieces(q):
            # Brick and stucco predominate in the low terraces of the West End.
            if i in praed.SITES:
                praed.shop_house(i, p, h)
                continue
            if i in praed.NEIGHBOURS:
                praed.neighbour(i, p, h)
                continue
            if i in park_edge.SITES:
                park_edge.SITES[i](p, h)
                continue
            if i == west_towers.QUEEN:
                west_towers.queens_tower(p, h)
                continue
            if i in western_forms.SITES:
                build = western_forms.SITES[i]
                build(p, h)
                west_towers.counts[build.__name__] += 1
                continue
            west_towers.skyline(p, h, i)
            if i == 16409717:
                park_edge.city_hall_drive(p, h, lines)
                continue
            period = h < 29 and i % 8 < 7
            prism(p, 0.001, h, ASH if detail else 30 + i % (3 if period else 7), 12500 + i % 30000, 23)
            if period and p.area > 130 and h > 9 and i % 4 == 0:
                for q0 in pieces(p.buffer(-1.16, join_style="mitre").simplify(0.48)):
                    prism(q0, h - 0.035, h + 1.19, 174 if i % 3 == 0 else ASH, i % 30000 + 15100, LEAD)
            if detail:
                arches.bays(p, h, 34500 + i % 2600)
    print("West towers", dict(west_towers.counts), flush=True)
    print("Royal streetscape", len(mesh.buf) // 48, flush=True)


def draw(full=True):
    if full:
        collections_london.draw()
        buckingham.palace(forms[5208404])
        buckingham.memorial()
    arches.admiralty(forms[17074208])
    arches.park_arch(marble.child(-4.575, 0), True)
    arches.park_arch(wellington.child(-8.19, 0), False)
    arches.albert_memorial()
    museums()
    # Keep the museum forecourt free of inherited service lane ends.
    f = collections_london.museum
    face(rect(f, -135, 0, 26, 86), 0.252, 105)
    for s in (-1, 1):
        face(rect(f, -137, s * 32, 14, 20), 0.274, 2)
        for j in [-1, 1]:
            plane(*f.p(-138, 32 * s + 6 * j)[:2], 14410 + 7 * j + s)
            lamp(f, -141, s * (17 + j * 3.48), True)
    # Small plinths below the arch, kept out of the three vaults.
    face(rect(marble, 0, 0, 21.86, 29.77), 0.264, 105)
    for s in (-1, 1):
        for k in (-1, 1):
            lamp(marble, 8.95 * k, 12.86 * s)
            lamp(wellington, 10.27 * k, 13.48 * s)
    park_gate = Frame(-6468.2, -842.6, pi / 2 + 0.16, key=58350)
    for s in [-1, 1]:
        for k in [-1, 1]:
            lamp(park_gate, 19.4 * s, k * 19.4)
            t = park_gate.child(18 * s, 18 * k)
            t.block(0, 0, 0.12, 4.69, 4.69, 0.77, ASH)
            t.block(0, 0, 0.88, 4.18, 4.18, 1.56, TRIM)
            t.block(0, 0, 2.43, 4.48, 4.48, 0.268, ASH)
            from wren import figure

            for j in [-1, 0, 1]:
                figure(t.child(j, 0.74 * j, 0, 2.66), 2.54 + (j == 0), TRIM)
    avenue()
    print("Royal landmarks", len(mesh.buf) // 48, flush=True)
    district()
    import quadrant

    older = json.loads((root / "Model/west.json").read_bytes())
    quadrant.details([(i, poly(r), h) for i, r, h, *_ in older["plots"] + tile["plots"]])
