"""The Italian Gardens, royal park paths and waterside planting within the 1.12 footprint."""

from math import atan2, cos, pi, sin, tau
from random import Random

import bluebridge
import giardino
import park_fittings as fittings
import parkcraft
import sunken
from bank_forms import Frame
from fleet import face, rect
from lettering import letters
from mesh import pieces, poly, prism, tri
from shapely import LineString, Point, STRtree, contains_xy, prepare, unary_union
from shapely.ops import nearest_points
from trees import plane
from wren import ASH, GILT, IRON, LEAD, PANE, SHADE, TRIM, fan, figure, order

GRAVEL = 40
LAKE = 59201
court = Frame(-6316.41, 65.99, pi / 2 + 0.1429, key=59182)


def pavilion():
    # 27186037. One storey under a shallow hipped roof with a chimney disguised as a column.
    f = court.child(45.46, 0)
    f.block(0, 0, 0.06, 12.35, 12.35, 0.38, SHADE)
    f.block(0, 0, 0.435, 12.43, 12.43, 0.083, TRIM)
    f.block(0, 0, 0.51, 7.8, 7.8, 4.52, ASH)
    for i in range(4):
        g = f.child(0, 0, pi / 2 * i)
        for y in (-3.48, 0, 3.48):
            fan(g, -3.92, y, 0.54, 1.11, 2.18, 0.2, PANE, 7, True)
            for j in range(-4, 5):
                g.rail((-4.005, y + j * 0.221, 0.78), (-4.005, y + j * 0.221, 2.68), 0.043, IRON)
            g.block(-4.015, y, 0.73, 0.064, 2.18, 0.066, LEAD)
            g.block(-5.56, y, 4.10, 0.83, 3.49, 0.82, ASH)
            g.arch(-6.03, y, 2.97, 1.37, 0.235, 0.91, TRIM, 19)
            # The arch spandrel meets the neighbouring pier on both sides.
            for side in (-1, 1):
                for j in range(10):
                    t = j * pi / 20
                    u = t + pi / 20
                    a = y + side * 1.57 * cos(t)
                    b = y + side * 1.57 * cos(u)
                    g.face(
                        (-5.98, a, 2.97 + 1.57 * sin(t)),
                        (-5.98, b, 2.97 + 1.57 * sin(u)),
                        (-5.98, b, 4.73),
                        (-5.98, a, 4.73),
                        ASH,
                    )
            g.block(-6.07, y, 4.24, 0.174, 0.39, 0.47, SHADE)
        for y in (-5.22, -1.74, 1.74):
            g.block(-5.56, y, 0.51, 0.9, 0.9, 0.51, ASH)
            order(g, -5.56, y, 1.015, 1.97, 0.28, 14)
            g.block(-5.56, y, 2.96, 0.84, 0.82, 0.142, TRIM)
        for z, ext, h, mat in (
            (4.75, 0.09, 0.13, SHADE),
            (4.86, 0.2, 0.21, TRIM),
            (5.05, 0.04, 0.32, ASH),
            (5.35, 0.23, 0.15, TRIM),
            (5.49, 0.31, 0.13, LEAD),
        ):
            g.block(-5.69 - ext / 2, 0, z, 0.74 + ext, 11.47 + ext, h, mat)
        for j in range(-18, 19):
            g.block(-6.08, j * 0.304, 5.21, 0.15, 0.143, 0.17, TRIM)
        g.face((-6.41, -6.41, 5.615), (-6.41, 6.41, 5.615), (-1.24, 1.24, 7.08), (-1.24, -1.24, 7.08), LEAD)
        for j in range(-11, 12):
            g.rail((-6.41, j * 0.541, 5.64), (-1.24, j * 0.105, 7.096), 0.045, SHADE)
        g.rail((-6.39, -6.39, 5.635), (-1.23, -1.23, 7.1), 0.115, ASH)
        g.block(-6.285, 0, 5.07, 0.07, 1.22, 0.39, SHADE)
        letters(g, "V A", -6.33, 0, 5.127, 0.84, 0.25, GILT, serif=True)
    f.block(0, 0, 7.02, 2.56, 2.56, 0.25, SHADE)
    f.block(0, 0, 7.25, 1.58, 1.58, 0.92, ASH)
    order(f, 0, 0, 8.14, 3.37, 0.47, 24, True)
    f.lathe(0, 0, [(11.42, 0.67), (11.63, 0.76), (11.71, 0.71), (11.87, 0.39), (12.1, 0.28)], TRIM, 24)
    for i in range(3):
        f.block(-6.69 + i * 0.32, 0, 0.16, 0.37, 10.85, 0.115 * (i + 1), ASH)


def italian(tile):
    from royal import skin

    pavilion()
    terrace = rect(court, 0, 0, 86, 54)
    pools = [poly(r) for r in tile["water"] if 550 < poly(r).area < 580 and terrace.contains(poly(r))]
    assert len(pools) == 4
    face(terrace, 0.174, GRAVEL)
    for i, q in enumerate(pools):
        x, y = q.centroid.coords[0]
        skin(q, 0.27, 2, LAKE)
        for offset, thick, z, m in (
            (0.23, 0.21, 0.385, SHADE),
            (0.34, 0.082, 0.46, TRIM),
            (0.49, 0.11, 0.209, ASH),
        ):
            for p in pieces(q.buffer(offset, quad_segs=3).difference(q.buffer(-0.02, quad_segs=3))):
                prism(p, z - thick, z, m, 59185 + i, m)
        giardino.rosette(Frame(x, y, court.a, 0.27, 59186 + i), 2.5)
    for x in (-37.6, -0.18, 37.6):
        for y in (-22.8, -3.5, 3.5, 22.8):
            giardino.urn(court.child(x, y, 0, 0.182))
    for side in (-1, 1):
        for j in (-1, 1):
            parkcraft.parterre(court.child(j * 18.31, side * 25.75, pi / 2, 0.174), 18.2, 3.63)
        for i in (-33, -4, 4, 33):
            fittings.lamp(court.child(i, side * 23.21, 0, 0.174), True)
        for j in range(-5, 6):
            x = j * 7
            g = court.child(x, side * 28.05, 0, 0.079)
            g.block(0, 0, 0, 7, 0.81, 0.61, 48)
            g.ball(-3.5, 0, 0.65, 0.56, 0.57, 0.54, 48, 8, 5)
    # Screen the paths and the backs of Bayswater Road with mature stands
    # and layered clipped banks, leaving the axis to the Long Water open.
    for s in (-1, 1):
        for i in range(9):
            x = i * 10.86 - 42
            g = court.child(x, s * (31.5 + 1.06 * sin(i * 4.27 + s)))
            plane(g.x, g.y, 54000 + i * 7 + s, 1.54 + 0.31 * cos(i * 5.9 + s))
            if i % 2:
                parkcraft.bench(court.child(x, s * 23.03, s * pi / 2, 0.18, key=57530 + s + i * 5))
        for i in range(6):
            g = court.child(53 + 4.3 * sin(i), s * (9 + 9.7 * i))
            plane(g.x, g.y, 54070 + i * 7 + s, 1.81 + 0.28 * sin(i + s))
    giardino.tazza(court.child(-44.12, 0, 0, 0.19))
    for x, y in ((-6314.96, 20.58), (-6305.09, 21.91)):
        t = Frame(x, y, court.a, 0.197, 59189)
        t.block(0, 0, 0, 0.85, 0.85, 0.69, ASH)
        figure(t.child(0, 0, 0, 0.69), 1.46, TRIM)


def flowers(axis):
    # Two arcs framing the Victoria Memorial, clear of the carriageway.
    for s in (-1, 1):
        for j in range(6):
            a = s * (0.4495 + j * 0.1545)
            parkcraft.parterre(
                axis.child(71.58 * cos(a), 71.58 * sin(a), a, 0.281, key=59600 + 10 * s + j), 10.34, 4.69
            )
        for j in range(22):
            a = s * (0.386 + j * 0.043)
            g = axis.child(75.29 * cos(a), 75.29 * sin(a), a, 0.277)
            rosetree(g, 30 * s + j)


def edges(waters):
    # Let the existing contours set the direction of the reeds. Keep formal ponds open.
    rng = Random(119)
    for q in waters:
        if q.area < 35000:
            continue
        line = q.exterior
        for d in range(7, int(line.length) - 4, 5):
            x, y = line.interpolate(d).coords[0]
            if (x < -6040 and y > 0) or rng.random() < 0.58:
                continue
            a, b = line.interpolate(d + 1).coords[0]
            g = Frame(x, y, atan2(b - y, a - x), 0.135, key=59311 + d % 120)
            for j in range(4):
                f = g.child(j * 0.91, rng.uniform(-0.37, 0.37))
                for k in range(9):
                    az = rng.random() * tau
                    u, v = cos(az), sin(az)
                    h = rng.uniform(0.39, 0.98)
                    p = f.p(0.24 * u, 0.24 * v, -0.12)
                    tri(
                        p,
                        f.p(0.21 * u - 0.065 * v, 0.21 * v + 0.065 * u, -0.12),
                        f.p(0.64 * u, 0.64 * v, h),
                        49 if k % 2 else 42,
                        f.key,
                    )
                if j == 1:
                    f.rail((0, 0, 0), (0.11, 0.018, 1.06), 0.018, 42)
                    f.rail((0.098, 0.013, 0.91), (0.122, 0.021, 1.12), 0.047, 47)
    serpentine = max(waters, key=lambda q: q.area)
    for i, (x, y, a) in enumerate(
        [
            (-5708, -570, 0.25),
            (-5732, -569, -0.43),
            (-5670, -595, -0.28),
            (-5625, -577, 1.1),
            (-5817, -551, 0.93),
            (-5776, -554, -1),
            (-5581, -619, -0.28),
            (-5549, -612, 0.14),
        ]
    ):
        if serpentine.contains(Point(x, y).buffer(3)):
            parkcraft.lakeside(Frame(x, y, a, 0.14, 59854 + i))


def planted_plane(x, y, seed, growth):
    # A trunk inside the surveyed district can still spread branches beyond
    # its perimeter. Fit only overhanging trees, uniformly about their roots.
    from mesh import buf

    start = len(buf)
    plane(x, y, seed, growth)
    if min(x + 7490, 1710 - y, y + 1850) >= 32:
        return
    import numpy as np

    xyz = np.frombuffer(buf, dtype="<f4", offset=start).reshape(-1, 4)[:, :3]
    base = np.array([x, y, 0.015], dtype="f8")
    offset = xyz - base
    low = offset.min(axis=0)
    high = offset.max(axis=0)
    scale = min(1, (x + 7489.98) / -low[0], (1709.98 - y) / high[1], (y + 1849.98) / -low[1])
    if scale < 1:
        xyz[:] = base + scale * offset


def parkland(tile, older, points, parks, paths, street, avoid, plots):
    east = Point(-3290, -777).buffer(636).intersection(rect(Frame(-3190, -740, 0), 0, 0, 760, 810))
    royal = unary_union([parks, unary_union([poly(r).buffer(0) for r in older["parks"]]).intersection(east)])
    lakes = [poly(r).buffer(0) for r in tile["water"]]
    water = unary_union(lakes)
    # Blue Bridge, OSM way 23713786. Centre it in the surveyed water
    # opening, straddling both edges and tying into the paths on dry land.
    bridge = Frame(-3520.464, -848.66, atan2(43.158, -14.586), 0.136, 59468)
    bluebridge.blue(bridge)
    # The pond corners on mapped way 554687501 set both the axis and centre.
    court_garden = Frame(-7106.765, -473.655, atan2(8.74, 30.43), key=60041)
    sunken.sunken(court_garden)
    from wren import BRONZE

    t = court_garden.child(22.91, 0, 0, 0.14)
    t.block(0, 0, 0, 2.03, 3.36, 0.296, TRIM)
    for x, y, h in [(0.1, 0, 2.18), (-0.31, -0.916, 1.34), (-0.12, 0.94, 1.48), (0.56, 0.77, 1.18)]:
        figure(t.child(x, y, 0, 0.296), h, BRONZE)
    crossing = rect(court, 0, 0, 93, 58).union(rect(bridge, 0, 0, 48, 5.33))
    crossing = crossing.union(rect(court_garden, 0, 0, 64, 38))
    lanes = []
    for w, c in older["roads"]:
        q = LineString(c)
        if w <= 2.6 and q.intersects(east):
            lanes.append(q.buffer(min(w, 1.72), quad_segs=2))
    new_paths = unary_union(lanes).intersection(royal).difference(water)
    links = rect(bridge, 0, 0, 79, 4.11).difference(water)
    face(links, 0.115, GRAVEL)
    walks = unary_union([paths.intersection(royal), new_paths, links]).difference(crossing)
    face(walks.buffer(0.13, quad_segs=1), 0.101, 47)
    face(walks, 0.107, GRAVEL)
    prepare(royal)
    exclude = unary_union([avoid, street, walks.buffer(-0.27, quad_segs=1), crossing])
    prepare(exclude)
    rng = Random(315)
    planted = []
    for i, (x, y) in enumerate(points["trees"]):
        if not contains_xy(royal, x, y) or contains_xy(exclude, x, y):
            continue
        if len(plots.query(Point(x, y), predicate="dwithin", distance=1.42)):
            continue
        factor = rng.uniform(1.13, 2.12)
        if -3980 < x < -3060 or x < -7070:
            factor *= 0.88
        planted_plane(x, y, 9000 + i, factor)
        planted.append(Point(x, y))
    woods = STRtree(planted)
    # In areas with patchy survey coverage retain isolated trees, clear of the mapped canopy.
    prepare(parks)
    extras = 0
    for i in range(4400):
        x, y = rng.uniform(-7478, -3570), rng.uniform(-1827, 1687)
        if not contains_xy(parks, x, y) or contains_xy(exclude, x, y):
            continue
        p = Point(x, y)
        if len(woods.query(p, predicate="dwithin", distance=24)) or len(
            plots.query(p, predicate="dwithin", distance=2.2)
        ):
            continue
        planted_plane(x, y, 16300 + i, rng.uniform(0.93, 1.85))
        extras += 1
    shore = water.boundary
    bench_count = 0
    walk_tree = STRtree([b.exterior for b in pieces(walks)] + [r for b in pieces(walks) for r in b.interiors])
    for i, (x, y) in enumerate(points["benches"]):
        if not contains_xy(royal, x, y) or contains_xy(avoid, x, y) or contains_xy(crossing, x, y):
            continue
        p = Point(x, y)
        if len(woods.query(p, predicate="dwithin", distance=1.27)):
            continue
        edge = walk_tree.geometries[walk_tree.nearest(p)]
        if shore.distance(p) < 19:
            edge = shore
        else:
            if edge.distance(p) > 9:
                continue
        q = nearest_points(p, edge)[1]
        angle = atan2(y - q.y, x - q.x)
        if contains_xy(walks, x, y) and edge is not shore:
            angle += pi
        f = Frame(x, y, angle, 0.101, key=55600 + i)
        parkcraft.bench(f, i % 3 == 0 or edge is shore)
        if (
            i % 9 == 0
            and shore.distance(p) > 3
            and not len(woods.query(p, predicate="dwithin", distance=2.2))
        ):
            fittings.lamp(f.child(0, 1.652), True)
        bench_count += 1
    print(
        "Royal parks mapped trees, additional trees, benches", len(planted), extras, bench_count, flush=True
    )
    edges(lakes)
    marginal(lakes, walks)
    italian(tile)


def rosetree(f, index):
    # Tall standard geraniums among the summer bedding. Break the silhouette
    # with individual leaves and umbels instead of a single smooth sphere.
    rng = Random(6491 + index)
    h = rng.uniform(0.89, 1.17)
    f.lathe(0, 0, [(0, 0.035), (h, 0.023)], 69, 7)
    for j in range(46):
        a = j * 2.39996
        t = (j / 46) * 1.6 - 0.61
        r = (1 - t * t) ** 0.5 * rng.uniform(0.244, 0.368)
        x, y, z = r * cos(a), r * sin(a), h + 0.235 * t
        if j % 5 == 0:
            f.rail((0, 0, h - 0.173), (x, y, z), 0.021, 42)
        for k in range(4):
            angle = a + k * pi / 2
            u, v = cos(angle), sin(angle)
            tri(
                f.p(x * 0.4, y * 0.4, h),
                f.p(x - 0.089 * v, y + 0.089 * u, z - 0.052),
                f.p(x + 0.142 * u, y + 0.142 * v, z + 0.06),
                42 if k % 2 else 48,
                f.key,
            )
        if t > -0.21 and j % 2:
            for k in range(8):
                a = k * 2.39996
                u, v = cos(a), sin(a)
                tri(
                    f.p(x, y, z + 0.05),
                    f.p(x + 0.074 * u, y + 0.074 * v, z + 0.112),
                    f.p(x + 0.077 * v, y - 0.077 * u, z + 0.093 + 0.044 * (k % 3)),
                    43,
                    f.key,
                )


def willow(f, scale):
    # Long, draping outer shoots curve down from a broad open crown.
    rng = Random(f.key)
    f.lathe(0, 0, [(0, 0.59), (0.64, 0.435), (2.91, 0.238)], 69, 9)
    for i in range(11):
        theta = 2.4 * i
        reach = rng.uniform(1.5, 4.21) * scale
        x, y, z = reach * cos(theta), reach * sin(theta), rng.uniform(4.6, 7.9) * scale
        q = (x * 0.5, y * 0.5, z * 0.82)
        f.limb((0, 0, 2.71), q, 0.166, 0.116, 69, 6)
        f.limb(q, (x, y, z), 0.115, 0.042, 69, 6)
        for k in range(10):
            az = theta + 2.4 * k
            u, v = cos(az), sin(az)
            height = rng.uniform(0.86, 2.21)
            reach = rng.uniform(1.33, 2.64)
            tip = rng.uniform(0.64, 2.36)

            def shoot(t, reach=reach, x=x, y=y, u=u, v=v, z=z, tip=tip, height=height):
                length = reach * (1 - (1 - t) ** 4)
                return f.p(x + u * length, y + v * length, z + (tip - z) * t * t + height * sin(pi * t))

            for j in range(4):
                a, b = j * 0.25, (j + 1) * 0.25
                p, q = shoot(a), shoot(b)
                w = (0.15 if j == 3 else 0.36) * scale
                delta = 0.42 if j < 2 else -0.51
                for s in (-1, 1):
                    tri(
                        p,
                        (p[0] + s * v * w, p[1] - s * u * w, p[2] + delta),
                        q,
                        49 if (i + k) % 3 else 42,
                        f.key,
                    )


def marginal(lakes, walks):
    rng = Random(9301)
    prepare(walks)
    trees = 0
    for lake in lakes:
        if lake.area < 35000:
            continue
        line = lake.exterior
        prepare(lake)
        for d in range(23, int(line.length) - 13, 8):
            x, y = line.interpolate(d).coords[0]
            if (-3547 < x < -3490) or (x < -6080 and y > -81):
                continue
            p = line.interpolate(d + 1)
            a = atan2(p.y - y, p.x - x)
            g = Frame(x, y, a, 0.072, key=48220 + d)
            s = 1 if not contains_xy(lake, *g.p(0, 1)[:2]) else -1
            if rng.random() < 0.075 and not contains_xy(walks, *g.p(0, 2 * s)[:2]):
                willow(g.child(0, 2 * s), rng.uniform(0.84, 1.21))
                trees += 1
            if rng.random() < 0.365:
                for j in range(9):
                    f = g.child(j * 0.53, s * rng.uniform(0.56, 1.75))
                    if contains_xy(lake, f.x, f.y) or contains_xy(walks, f.x, f.y):
                        continue
                    f.ball(
                        0, 0, 0.34, 0.757, 0.633, 0.57 * rng.uniform(0.73, 1.33), 42 if j % 3 else 48, 7, 4
                    )
                    for k in range(18):
                        az = k * 2.39996
                        x, y = 0.51 * cos(az), 0.46 * sin(az)
                        h = rng.uniform(0.54, 0.991)
                        tri(
                            f.p(0, 0, 0.29),
                            f.p(x, y, h),
                            f.p(x + 0.15, y + 0.09, h - 0.122),
                            49 if k % 3 else 42,
                            f.key,
                        )
    print("Weeping willows", trees, flush=True)
