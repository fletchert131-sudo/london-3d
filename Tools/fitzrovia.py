"""City blocks from Charing Cross Road up to the tower in Fitzrovia.

All distances are metres. Ground plots come from north_map and west_map.
The older land mesh ends on a straight seam, but the streets cross it.
"""

import json
import north_fronts as fronts
import howland
import howland_roads as local
from math import pi, atan2, hypot, cos, sin
import shapely as sh
from shapely.geometry.polygon import orient
from mesh import prism, poly, root, pieces
from bank_forms import Frame
from fleet import face, rect
from streetfront import face as shop
from wren import block, panel, TRIM, BRICK
from bank_street import lamp, signal
from fleet_roads import kerbs, stop_post, bike
from lettering import letters
from trees import plane
import tower, goodge, fitzroy, mesh

landmarks = {5022282, 138339524, 230341556, 194704902, 41117907}
avenues = {
    "Howland Street",
    "Tottenham Court Road",
    "Charing Cross Road",
    "Windmill Street",
    "Charlotte Street",
    "Goodge Street",
    "Cleveland Street",
    "Fitzroy Street",
    "Maple Street",
}
d = json.loads((root / "Model/north.json").read_text())
paths = [(i, n, r, one, sh.LineString(p)) for i, n, r, one, p in d["roads"]]


def selected(n, line):
    return n in avenues or (n == "Whitfield Street" and local.district.intersects(line))


spine = sh.union_all(
    [
        p if n in avenues else p.intersection(local.district)
        for i, n, r, o, p in paths
        if selected(n, p) and r > 1
    ]
)
zone = spine.buffer(42, quad_segs=3)
plots = d["plots"] + [
    a for a in json.loads((root / "Model/west.json").read_text())["plots"] if zone.intersects(poly(a[1]))
]
buildings = [poly(b[1]).buffer(0) for b in plots]
tree = sh.STRtree(buildings)


def sash(f, w, h, n, i, brick):
    # Upper lights are set behind the projecting sill and hood. The
    # floor count follows tagged levels where available.
    storeys = min(8, max(1, n - 1 if n else round((h - 4.5) / 3.35)))
    bays = max(1, round(w / (2.64 if brick else 3.11)))
    pace = w / bays
    dz = (h - 4.6) / storeys
    colour = 172 if brick else 240
    for z, t, dep, m in (
        (h - 0.62, 0.13, 0.18, 173),
        (h - 0.29, 0.165, 0.32, colour),
        (h + 0.37, 0.12, 0.21, colour),
    ):
        block(f, 0.006, 0, z, w, dep, t, m)
    f.block(0.06, 0, h - 0.16, 0.18, w, 0.57, BRICK if brick else 241)
    for j in range(bays):
        g = f.child(0, (j + 0.5) * pace - w * 0.5, key=(i + 17 * j) % 65520)
        if j == 0 and brick and w > 5:
            g.block(0.69, 0, h - 0.1, 0.86, 0.77, 1.79, BRICK)
            g.block(0.69, 0, h + 1.49, 0.94, 0.87, 0.17, TRIM)
            for tg in (-0.21, 0.21):
                g.lathe(0.69, tg, [(h + 1.65, 0.123), (h + 2, 0.12), (h + 2.06, 0.145)], 174, 7)
        span = pace * (0.56 if brick else 0.83)
        for k in range(storeys):
            z = 4.57 + dz * (k + 0.175)
            ht = dz * (0.593 if brick and k == storeys - 1 else 0.674)
            panel(g, -0.042, 0, z - 0.095, span + 0.206, ht + 0.19, 173)
            panel(g, -0.056, 0, z - 0.025, span + 0.05, ht + 0.05, colour)
            panel(g, -0.069, 0, z, span, ht, 201 if brick else 237)
            for y in (-span * 0.5, 0, span * 0.5):
                panel(g, -0.079, y, z, 0.039, ht, colour)
            panel(g, -0.086, 0, z + ht * 0.51, span, 0.065, colour)
            block(g, -0.014, 0, z - 0.16, span + 0.29, 0.213, 0.124, TRIM)
            if k == 0 and brick:
                block(g, -0.024, 0, z + ht + 0.07, span + 0.39, 0.245, 0.137, TRIM)
    return bays * storeys


def frontage(i, q, h, levels):
    if h < 8.1 or i in landmarks or not zone.intersects(q):
        return 0, 0
    sides = orient(q.simplify(0.18)).exterior.coords
    count = windows = 0
    brick = i % 6 not in (2, 4)
    for a, b in zip(sides, list(sides)[1:]):
        w = hypot(a[0] - b[0], a[1] - b[1])
        if i == howland.PUB and 1.5 < w < 1.8:
            f = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[0] - a[0], a[1] - b[1]), key=i % 65521)
            howland.corner(f, w, h)
            windows += 2
            count += 1
            continue
        if not 3.2 < w < 80 or abs(a[1] - 784) < 0.01 and abs(b[1] - 784) < 0.01:
            continue
        f = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[0] - a[0], a[1] - b[1]), key=i % 65521)
        # The outward ray and both corners must actually meet the street.
        ray = sh.LineString([f.p(-0.25, 0)[:2], f.p(-17, 0)[:2]])
        if not ray.intersects(spine) or len(
            tree.query(rect(f, -0.625, 0, 0.68, w * 0.88), predicate="intersects")
        ):
            continue
        if i in howland.OFFICES or i in howland.CLEVELAND or i in howland.MAPLE or i == howland.PUB:
            street = next(
                (
                    name
                    for _, name, r, _, way in paths
                    if selected(name, way) and r > 1 and ray.intersects(way)
                ),
                "",
            )
            bays = howland.draw(f, w, i, h, levels, street)
            if bays is not None:
                windows += bays
                count += 1
                continue
        if i in fronts.HEALS:
            windows += fronts.heal(f, w, i, h)
        elif i == fronts.FOYLES:
            windows += fronts.bookshop(f, w, h)
        elif i == fronts.EXCHANGE:
            windows += fronts.equipment(f, w, h)
        else:
            house = brick and 5.3 < w < 12 and f.x < -3540 and i % 3 != 0 and i != 659258969
            skin = (174, 236, 243, 174, 172)[i % 5] if brick else (243, 241, 172)[i % 3]
            panel(f, -0.012, 0, 0.2, w, h - 0.21, skin)
            if house:
                fronts.house(f, w, i)
            else:
                shop(f, w - 0.08, i, brick, west_end=True)
                fronts.hangs(f, w, i)
            windows += sash(f, w - 0.04, h, levels, i, brick)
        count += 1
    return count, windows


def blockwork():
    from adam import EXCLUDE as square
    new = len(d["plots"])
    dressed = walls = windows = 0
    for k, (item, q) in enumerate(zip(plots, buildings)):
        i, _, h, l, *_ = item
        if q.is_empty or i in (5022282, 138339524, 177044, 37909796):
            continue
        if i in square:
            # Adam House and its neighbours replace the complete old frontage.
            continue
        if k < new:
            prism(q, 0.001, h, 30 + i % 6 if i != 230341556 else BRICK, i, 23)
            if q.area > 183 and i not in (194704902, fronts.EXCHANGE):
                u = q.buffer(-1.9, join_style=2)
                for b in pieces(u):
                    if b.area > 55 and i % 3:
                        prism(b, h - 0.085, h + 1.16 + 0.33 * (i % 4), 212, i, 204)
                a = q.representative_point()
                if q.contains(a.buffer(3.7)):
                    f = Frame(a.x, a.y, 0, key=i)
                    f.block(0, 0, h - 0.03, 4.9, 3.9, 3.08, 212)
                    f.block(0, 0, h + 3.05, 5.32, 4.12, 0.15, 204)
        n, m = frontage(i, q, h, l)
        dressed += bool(n)
        walls += n
        windows += m
    print("Street plots, elevations and upper bays", dressed, walls, windows)
    fronts.roof()
    tower.draw(-3769.82, 1278.65)
    goodge.draw(Frame(-3466.98, 1180.16, pi + 0.5877, key=3398))
    fitzroy.draw(Frame(-3484.56, 959.03, 0.56335, key=3397))


def trace(way, t, key):
    a = way.interpolate(max(t - 0.18, 0))
    b = way.interpolate(t + 0.18)
    p = way.interpolate(t)
    return Frame(p.x, p.y, atan2(b.y - a.y, b.x - a.x), key=key % 65521)


def edgepaint(roads, mask):
    # Track the outer boundary of the union so paint and gutters stop at
    # side streets and wrap around each dropped kerb.
    broad = roads.intersection(mask)
    for q in pieces(broad):
        if q.area < 1:
            continue
        for depth, wd, z, m in (
            (0, 0.186, 0.155, 113),
            (0.265, 0.086, 0.16, 108),
            (0.48, 0.086, 0.16, 108),
        ):
            a = q.buffer(-depth, quad_segs=2)
            if not a.is_empty:
                face(a.difference(q.buffer(-depth - wd, quad_segs=2)), z, m)


def lid(g):
    for j in range(12):
        a, b = j * pi / 6, (j + 1) * pi / 6

        def p(r, u):
            return (r * cos(u), r * sin(u), 0.179)

        g.face(p(0.345, a), p(0.345, b), p(0.282, b), p(0.282, a), 110)
        mesh.tri(g.p(0, 0, 0.179), g.p(*p(0.282, a)), g.p(*p(0.282, b)), 113, g.key)
    for j in range(-2, 3):
        face(rect(g, 0, j * 0.086, 0.39, 0.018), 0.181, 110)


def public_realm():
    land = poly(d["land"])
    prism(land, -6.6, 0, 212, 3481, 1)
    # Include side streets at the lower end of the route in the union.
    other = [
        sh.LineString(p).buffer(w, quad_segs=2)
        for w, p in json.loads((root / "Model/west.json").read_text())["roads"]
        if zone.intersects(sh.LineString(p))
    ]
    areas = [p.buffer(r, quad_segs=3) for i, n, r, o, p in paths]
    lower = spine.buffer(18.3, quad_segs=3).intersection(sh.box(-3570, 93, -2660, 784))
    roads = (
        sh.union_all(areas + other)
        .intersection(land.union(lower))
        .buffer(0.37, quad_segs=2)
        .buffer(-0.37, quad_segs=2)
        .simplify(0.061)
    )
    greens = sh.union_all([poly(a).buffer(0) for a in d["parks"]]).difference(
        roads.buffer(0.6, quad_segs=2)
    )
    foot = (
        roads.buffer(5.9, quad_segs=2).intersection(land.union(lower)).difference(roads).difference(greens)
    )
    face(roads, 0.152, 104)
    face(foot, 0.231, 105)
    face(greens, 0.119, 2)
    margin = zone.intersection(roads)
    kerbs(margin.buffer(0.277, quad_segs=3).difference(roads).intersection(foot))
    edgepaint(roads, zone)
    for geom in (roads, foot, zone, margin):
        sh.prepare(geom)
    items = []

    def fit(pt, r, dist):
        b = pt.buffer(r, quad_segs=3)
        if (
            len(tree.query(b, predicate="intersects"))
            or not foot.contains(b)
            or any(pt.distance(o) < dist for o in items)
        ):
            return False
        items.append(pt)
        return True

    streets = [
        (i, n, r, o, line if n in avenues else line.intersection(local.district))
        for i, n, r, o, line in paths
        if selected(n, line)
    ]
    lines = [w for w in streets if w[2] > 1]
    idx = sh.STRtree([w[-1] for w in lines])
    marks = lighting = canopy = stops = 0
    for i, n, r, o, line in streets:
        if r < 1:
            for j in range(6, int(line.length) - 1, 27):
                bike(trace(line, j, i))
            continue
        for j in range(3, int(line.length) - 2, 6):
            g = trace(line, j, i)
            if not o and r > 3 and margin.contains(rect(g, 0, 0, 1.76, 0.13)):
                face(rect(g, 0, 0, 1.72, 0.117), 0.168, 107)
        for j in range(8, int(line.length) - 2, 31):
            g = trace(line, j, i)
            if margin.contains(rect(g, 0, 0.67, 0.83, 0.82)):
                lid(g.child(0, 0.67))
            for sign in (1, -1):
                # Five grating bars and a frame within the kerb channel.
                u = g.child(0, sign * (r - 0.23))
                if not roads.contains(rect(u, 0, 0, 0.62, 0.34)):
                    continue
                face(rect(u, 0, 0, 0.62, 0.34), 0.176, 110)
                for x in range(-2, 3):
                    face(rect(u, x * 0.097, 0, 0.042, 0.296), 0.179, 113)
    # Narrow cutback around service trenches. Stop each trench before
    # a crossing, a junction return or a change in carriageway width.
    for i, n, r, one, line in lines:
        if line.length < 14:
            continue
        for j in range(8 + i % 5, int(line.length) - 4, 28):
            g = trace(line, j, i)
            y = (-1 if i % 3 else 1) * r * 0.608
            sec = rect(g, 0.81, y, 3.2 + (i % 5), 0.72)
            if not roads.contains(sec):
                continue
            face(sec, 0.156, 104)
            face(sec.difference(sec.buffer(-0.035, join_style=2)), 0.161, 113)
    crossed = []
    for i, kind, x, y in sorted(d["nodes"], key=lambda a: a[1]):
        pt = sh.Point(x, y)
        if not zone.contains(pt):
            continue
        _, name, r, one, line = lines[idx.nearest(pt)]
        dist = pt.distance(line)
        j = line.project(pt)
        g = trace(line, j, i)
        if kind == "bus_stop" and dist < 10 and fit(pt, 0.438, 2.2):
            orient = 0 if (x - g.x) * -g.s + (y - g.y) * g.c > 0 else pi
            u = Frame(x, y, g.a + orient, key=i % 65521)
            stop_post(
                u,
                {
                    "Tottenham Court Road": "TOTTENHAM CT RD",
                    "Howland Street": "HOWLAND ST",
                    "Charing Cross Road": "CHARING CROSS RD",
                }.get(name, "BUS STOP"),
            )
            stops += 1
            station = g.child(0, 0, orient)
            if roads.contains(rect(station, 0, r * 0.53, 15, 2.7)):
                for k in range(-7, 8):
                    face(rect(station, k, r - 2.89, 0.65, 0.084), 0.182, 108)
                for k in (-7, 7):
                    face(rect(station, k, r - 1.53, 0.123, 2.76), 0.183, 108)
                for off, word in ((2.35, "BUS"), (-1.9, "STOP")):
                    letters(
                        station,
                        word,
                        off,
                        r - 0.02 - 1.46,
                        0.185,
                        1.99,
                        2.84,
                        108,
                        road=True,
                        weight=0.12,
                    )
        if (
            kind == "crossing"
            and i in local.cross_types
            and dist < 1.62
            and local.cross_types[i] != "traffic_signals"
        ):
            if all(pt.distance(o) > 3.8 for o in crossed):
                local.crossing(g, r, local.cross_types[i], roads, foot, fit)
                crossed.append(pt)
                marks += 1
            continue
        if kind == "crossing" and dist < 1.07 and not any(pt.distance(a) < 11.6 for a in crossed):
            if not roads.contains(rect(g, 0, 0, 3.7, 2 * r - 0.64)):
                continue
            crossed.append(pt)
            if (
                r >= 3.0
                and foot.contains(rect(g, 0, r + 1.36, 3.94, 1.74))
                and foot.contains(rect(g, 0, -r - 1.36, 3.94, 1.74))
            ):
                for sign in (-1, 1):
                    facing = g.child(0, 0, 0 if sign > 0 else pi)
                    letters(
                        facing,
                        "LOOK RIGHT",
                        0.5,
                        r + 2.026,
                        0.264,
                        2.56,
                        0.286,
                        107,
                        road=True,
                        weight=0.121,
                    )
                    face(rect(facing, -1.22, r + 1.892, 0.458, 0.048), 0.265, 107)
            for s in (-1, 1):
                f = g.child(0, 0, pi if s < 0 else 0)
                for j in range(int(2 * r)):
                    face(rect(f, -1.9, r - 0.56 - j, 0.233, 0.226), 0.184, 107)
                if roads.contains(rect(f, -3.23, r * 0.5, 0.36, r - 0.63)):
                    face(rect(f, -3.23, r * 0.5, 0.262, r - 0.63), 0.185, 107)
                if foot.contains(rect(f, 0, r + 0.889, 3.76, 1.26)):
                    face(rect(f, 0, r + 0.889, 3.76, 1.26), 0.247, 109)
                    if fit(sh.Point(f.p(-2.53, r + 0.925)[:2]), 0.37, 2.4):
                        signal(f.child(-2.53, r + 0.925), 1 if i % 3 else 2)
            marks += 1
        if kind == "street_lamp" and dist < 13 and fit(pt, 0.44, 5):
            lamp(Frame(x, y, g.a, key=i % 65521), 0, 0)
            lighting += 1
        if kind == "tree" and dist < 25 and fit(pt, 1.14, 4.9):
            plane(x, y, i % 65521)
            canopy += 1
    local.dress(lines, idx, foot, roads, fit, trace)
    # Fill only gaps without mapped furniture.
    for i, n, r, one, line in lines:
        for j in range(9, int(line.length), 29):
            g = trace(line, j, i)
            s = 1 if (i + j) % 2 == 0 else -1
            a = r + 0.987
            if fit(sh.Point(g.p(0, s * a)[:2]), 0.4, 6.3):
                lamp(g, 0, s * a)
                lighting += 1
    traffic([l for l in lines if l[1] in avenues], roads, foot, fit, crossed)
    print("Crossings, lights, trees and stops", marks, lighting, canopy, stops)


def traffic(lines, roads, foot, fit, crossed):
    from omnibuses import london_bus
    from ned_street import taxi
    from cheapside import bicycle

    # Northbound vehicles face local -x. The open lane and crossings stay clear.
    cars = []
    for y, bus in (
        (875, True),
        (1339, False),
        (1510, False),
        (264, False),
        (493, True),
        (590, False),
        (1042, False),
    ):
        for i, n, r, o, line in lines:
            if n not in ("Charing Cross Road", "Tottenham Court Road") or r < 3.3:
                continue
            lo, hi = line.bounds[1::2]
            if not lo <= y <= hi:
                continue
            length, width = (12.41, 2.88) if bus else (6.48, 2.45)
            for offset in [0, -6, 6, -11, 11, 16, -16]:
                pos = sh.Point(line.centroid.x, y + offset)
                j = line.project(pos)
                if j < length / 2 or j > line.length - length / 2:
                    continue
                f = trace(line, j, i)
                g = f.child(0, 0, pi if f.s > 0 else 0).child(0, -r * 0.55, 0, 0.158, key=32004 + len(cars))
                shape = rect(g, 0, 0, length, width)
                if not roads.contains(shape) or any(shape.distance(c) < 4.85 for c in crossed):
                    continue
                if bus:
                    london_bus(g, "24", "ROYAL FREE")
                else:
                    taxi(g)
                cars.append([n, round(g.x, 2), round(g.y, 2), bus])
                break
    # Cycle hoops and locked bikes sited on the pavement clear of doors.
    bikes = 0
    for i, n, r, o, line in lines:
        if line.length < 36 or n != "Tottenham Court Road":
            continue
        g = trace(line, line.length * 0.68, i)
        u = g.child(0, r + 2.26)
        if not fit(sh.Point(u.x, u.y), 1.47, 3.76):
            continue
        for x in (-1.04, 1.04):
            u.rail((x, -0.39, 0.23), (x, -0.39, 1.07), 0.054, 227)
            u.rail((x, 0.39, 0.23), (x, 0.39, 1.07), 0.054, 227)
            u.rail((x, -0.39, 1.07), (x, 0.39, 1.07), 0.054, 227)
        bicycle(u.child(0, 0.19, 0, 0.054))
        bikes += 1
    print("Cycle stands", bikes, "traffic", cars)


def draw():
    start = len(mesh.buf)
    blockwork()
    print("North buildings", (len(mesh.buf) - start) // 48, flush=True)
    public_realm()
    print("North tile", (len(mesh.buf) - start) // 48, flush=True)
