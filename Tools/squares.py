"""Restore the missing garden squares, courts, churchyards and play surfaces.

The open spaces and approach lines come from the same survey as the atlas.
Keep the older paths and trees where they exist. The register distinguishes
mapped planting from the inferred planting on the western squares.
"""

import gzip
import json
from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

import shapely as sh

import mesh
from fulham import Frame
from rejoin import fill, polygon, register
from riverside import crown, understorey
from stockedge import bench, elevation, fence

INNER, MIDDLE, FITZROY = 4969746, 128200292, 8382251
LEXHAM, PRINCE, LEINSTER = 25742457, 45559443, 45559444
MARY, STONE, GREYFRIARS = 31172752, 100010903, 240129730
RAILED = {FITZROY, MARY, PRINCE, LEXHAM, LEINSTER, STONE}
DRIVES = {INNER, MIDDLE, FITZROY, LEXHAM, PRINCE, LEINSTER, STONE, MARY, GREYFRIARS}
Z = 0.228
BED, FLOWER, IRON, STONEWORK = 60521, 60522, 204, 182
WALK, SOIL = 40, 47


def source():
    with gzip.open(mesh.root / "Model/squares.json.gz", "rt") as f:
        return json.load(f)


def union(seq):
    return sh.union_all(list(seq), grid_size=0.003)


def paths(k, area, lines):
    # Walks within the gardens only. Keep the street and its dropped kerb clear.
    rows = lines.query(area, predicate="intersects")
    axes = lines.geometries[rows]
    w = 1.231 if k in (INNER, MIDDLE, MARY) else 0.932
    network = [s.buffer(w, quad_segs=3) for s in axes]
    if k in (FITZROY, LEXHAM, PRINCE, LEINSTER):
        # Recess the circuit inside a perimeter of plane trees and mixed shrubbery.
        inset = 5.15 if k == FITZROY else 3.55
        circuit = area.buffer(-inset, quad_segs=4)
        network.append(circuit.boundary.buffer(1.106, quad_segs=3))
    if k == MIDDLE:
        # Gravel walk below the broad lawn and terrace, continuing around the beds.
        network.append(
            sh.LineString(
                [(-1894, 153), (-1834, 153), (-1834, 167), (-1852, 174), (-1860, 209)]
            ).buffer(1.4)
        )
    return union(network).intersection(area)


def rails(area, walk, z):
    # Plant the feet of the railings on a dressed stone sill. Break the
    # run on each mapped walk heading out to the surrounding pavement.
    edge = area.buffer(-0.161, quad_segs=3).simplify(0.12).boundary
    edge = edge.difference(walk.buffer(0.168))
    for part in sh.get_parts(edge):
        for a, b in pairwise(part.coords):
            f, length = elevation(a, b, 60524)
            if length < 0.23:
                continue
            f.b(length / 2, 0, z - 0.16, length, 0.263, 0.315, STONEWORK)
            fence(f, 0, length, 1.307, z + 0.153)
            count = max(1, round(length / 2.27))
            for n in range(count):
                u = length * n / count
                f.b(u, 0, z + 0.122, 0.081, 0.086, 1.487, IRON)
                f.b(u, 0, z + 1.501, 0.129, 0.129, 0.053, IRON)
                f.b(u, 0, z + 1.623, 0.081, 0.081, 0.074, IRON)


def drift(x, y, z, s, rng):
    # Perennial clumps: a low, shaded centre, individual folded leaves and
    # flower heads in groups of the same cultivar, not one noisy colour field.
    p = (x, y, z)
    angle = rng.uniform(0, tau)
    plant = rng.choice([42, 48, 49])
    h = rng.uniform(0.34, 0.71) * s
    for k in range(7):
        a = angle + 2.4 * k
        dx, dy = cos(a), sin(a)
        length = s * rng.uniform(0.34, 0.61)
        lift = h * rng.uniform(0.5, 1.3)
        width = rng.uniform(0.126, 0.231) * s
        u, v = x + dx * length * 0.484, y + dy * length * 0.484
        peak = (x + length * dx, y + length * dy, z + lift)
        ridge = (u, v, z + lift * 0.912)
        for side in (-width, width):
            q = (u - side * dy, v + side * dx, z + lift * 0.632)
            mesh.tri(p, ridge, q, plant, BED)
            mesh.tri(q, ridge, peak, plant, BED)
    if rng.random() < 0.45:
        colour = rng.choice([43, 44, 45, 45, 46])
        for k in range(4):
            a = angle + 2.4 * k
            u, v = x + 0.212 * s * cos(a), y + 0.212 * s * sin(a)
            lift = z + h * rng.uniform(1.1, 1.68)
            mesh.tri((x - 0.018, y, z), (x + 0.018, y, z), (u, v, lift), 49, BED)
            r = s * rng.uniform(0.073, 0.119)
            mesh.shell(
                mesh.ring(u, v, lift - 0.069, 0.018, 5),
                mesh.ring(u, v, lift, r, 5),
                colour,
                FLOWER,
            )
            mesh.cap([mesh.ring(u, v, lift, r, 5)], colour, FLOWER)


def borders(k, g, walk):
    width = 1.92 if k in (INNER, MIDDLE, LEXHAM) else 1.27
    band = g.difference(g.buffer(-width)).difference(walk.buffer(0.165))
    if k == INNER:
        # High borders flank the main walkway, with clear lawn below.
        side = walk.buffer(1.45).difference(walk.buffer(0.173)).intersection(g)
        side = side.intersection(sh.box(-1803, 194, -1661, 279))
        band = union([band, side])
    if k == GREYFRIARS:
        # Long rose beds either side of the central aisle.
        band = union(
            [band, walk.buffer(1.12).difference(walk.buffer(0.14)).intersection(g)]
        )
    fill(band, Z + 0.012, SOIL, 60520)
    rng = Random(k)
    for part in mesh.pieces(band):
        left, low, right, high = part.bounds
        sh.prepare(part)
        for _ in range(round((right - left) * (high - low) * 0.78)):
            x, y = rng.uniform(left, right), rng.uniform(low, high)
            if sh.contains_xy(part, x, y):
                drift(x, y, Z + 0.018, rng.uniform(0.64, 1.29), rng)


def circle(x, y, r, material, key):
    mesh.cap([mesh.ring(x, y, Z + 0.032, r, 42)], material, key)


def pool():
    x, y = -1743, 196
    key = 60525
    circle(x, y, 6.7, 40, key)
    for z, r, h, m in [
        (Z + 0.033, 4.51, 0.116, STONEWORK),
        (Z + 0.15, 4.14, 0.123, 228),
    ]:
        bottom = mesh.ring(x, y, z, r, 44)
        top = mesh.ring(x, y, z + h, r, 44)
        mesh.shell(bottom, top, m, key)
        mesh.cap([top], m, key)
    # A dark circular reflecting basin. The smaller pale lip catches the light.
    top = mesh.ring(x, y, Z + 0.32, 4.31, 44)
    mesh.shell(mesh.ring(x, y, Z + 0.15, 4.31, 44), top, 182, key)
    inner = mesh.ring(x, y, Z + 0.32, 3.93, 44)
    mesh.shell(top, inner, 182, key)
    mesh.shell(inner, mesh.ring(x, y, Z + 0.265, 3.93, 44), 182, key)
    mesh.cap([mesh.ring(x, y, Z + 0.28, 3.931, 44)], 188, key)


def dial():
    x, y = -1867, 170
    key = 60526
    circle(x, y, 4.9, 40, key)
    mesh.cap([mesh.ring(x, y, Z + 0.04, 3.8, 42)], 47, key)
    rng = Random(key)
    for n in range(37):
        a = 2.4 * n
        r = rng.uniform(1.26, 3.58)
        drift(x + r * cos(a), y + r * sin(a), Z + 0.055, 1, rng)
    for z, r, h in [
        (0.041, 0.83, 0.15),
        (0.19, 0.56, 0.18),
        (0.37, 0.28, 0.98),
        (1.34, 0.46, 0.124),
    ]:
        mesh.shaft(x, y, Z + z, h, r, STONEWORK, key, 15)
    mesh.shaft(x, y, Z + 1.465, 0.036, 0.351, 186, key, 20)
    f = Frame(x, y, 0, key)
    f.plate(
        (-0.011, -0.22, Z + 1.5),
        (-0.011, 0.18, Z + 1.5),
        (-0.011, 0.18, Z + 1.83),
        (-0.011, 0.16, Z + 1.83),
        186,
    )


def seating(area, walk):
    edge = walk.buffer(0.613, quad_segs=3).intersection(area.buffer(-1.12)).boundary
    along = 0
    for line in sh.get_parts(edge):
        if line.length < 6:
            continue
        for a, b in pairwise(line.coords):
            f, length = elevation(a, b, 60527)
            if length < 5.5:
                continue
            g = f.at(length * 0.51, 0)
            x, y, _ = g.p(0, 0, 0)
            if area.boundary.distance(sh.Point(x, y)) < 2.21:
                continue
            if walk.contains(sh.Point(g.p(0, 0.5, 0)[:2])):
                g = g.at(0, 0, pi)
            bench(g, 0, 0, Z, 1.67)
            for u in (-0.67, 0.67):
                g.b(u, 0.181, Z + 0.411, 0.059, 0.048, 0.505, IRON)
            for j in range(4):
                g.b(0, 0.183, Z + 0.582 + 0.088 * j, 1.66, 0.064, 0.069, 180)
            along += 1
            if along >= 5:
                return


def run():
    db = source()
    whole = {}
    for row in db["parks"]:
        i = row[0]
        whole.setdefault(i, []).append(polygon(row))
    walls = [polygon(r) for r in db["fronts"] + db["wet"]]
    walls.extend(polygon(r) for _, r in register()["plots"])
    walls.extend(polygon(r) for r in register()["mapped"])
    car, walks = [], []
    for i, r, w, k, *_ in db["roads"] + register()["roads"]:
        line = sh.LineString(r)
        if k in ("footway", "path", "pedestrian", "steps", "cycleway"):
            walks.append(line)
        else:
            car.append(line.buffer(w + 0.21, cap_style="flat", join_style="mitre"))
    lines = sh.STRtree(walks)
    fixed = sh.STRtree([*walls, *car])
    reserved = []
    settled = []
    green = 0.0
    for i, parts in whole.items():
        original = union(parts)
        block = union(fixed.geometries[fixed.query(original, predicate="intersects")])
        grounds = original.difference(block).buffer(-0.03)
        playing = any(r[0] == i and r[2] == "playground" for r in db["parks"])
        for area in mesh.pieces(grounds):
            if area.area < 3:
                continue
            walk = paths(i, area, lines)
            fill(area, Z, 40 if playing else 2, 60520)
            green += area.area
            fill(walk, Z + 0.016, WALK, 60520)
            if i not in DRIVES:
                continue
            reserved.append(walk)
            if i in RAILED:
                rails(area, walk, Z)
            borders(i, area, walk)
            seating(area, walk)
            if i in (LEXHAM, PRINCE, LEINSTER):
                # No surveyed stems here. Fit pollarded perimeter planes to
                # the full square, including the part west of the old seam.
                for edge in sh.get_parts(area.buffer(-1.98).boundary):
                    for j in range(int(edge.length / 14.8)):
                        xy = edge.interpolate(7.1 + j * 14.8)
                        if walk.distance(xy) > 0.33:
                            settled.append((xy.x, xy.y, True))
    pool()
    dial()
    path = union(reserved)
    stems = []
    for x, y, estimated in [(x, y, False) for x, y in db["trees"]] + settled:
        pt = sh.Point(x, y)
        if (
            len(fixed.query(pt, predicate="dwithin", distance=0.44))
            or path.distance(pt) < 0.24
        ):
            continue
        if any(pt.distance(p) < 2.15 for p in stems):
            continue
        j = len(stems)
        close = fixed.query(pt, predicate="dwithin", distance=8.8)
        gap = min(
            [8.8] + [pt.distance(fixed.geometries[a]) for a in close if a < len(walls)]
        )
        radius = min(0.81 * gap, 4.1 + (j % 13) * 0.28)
        if radius < 1.36:
            continue
        h = min(17 + (j % 6) * 1.28, 6.21 + radius * 2.63)
        crown(x, y, 0.019, h, radius, 6099 + j * 3, small=h < 11)
        if estimated or radius > 5.54:
            understorey(x, y, Z, 32100 + j * 30)
        stems.append(pt)
    print(
        "Open space",
        len(whole),
        "ways",
        round(green),
        "square metres",
        len(stems),
        "trees",
    )


CAMERAS = [
    ("Temple Garden terrace", (-1892, 141, 2.12), (-1844, 184, 4.2), 58),
    ("Inner Temple lawn", (-1796, 182, 2.18), (-1727, 234, 6), 52),
    ("The circular pool", (-1745, 185, 1.83), (-1743, 199, 1.85), 56),
    ("The High Border", (-1770, 260, 2.41), (-1722, 215, 4.3), 55),
    ("Temple from the river", (-1740, 106, 2.15), (-1754, 155, 6.21), 50),
    ("Middle Temple sundial", (-1858, 175, 1.92), (-1868, 169, 1.91), 52),
    ("Fitzroy Square railings", (-3825, 1443, 2.28), (-3851, 1449, 5.7), 59),
    ("Fitzroy Square gate", (-3881, 1482, 2.16), (-3870, 1467, 3), 56),
    ("Inside Fitzroy Square", (-3868, 1453, 2.32), (-3842, 1440, 6), 55),
    ("Lexham east", (-7281, -1544, 2.42), (-7320, -1538, 4.65), 52),
    ("Lexham west", (-7400, -1558, 2.08), (-7369, -1548, 4), 52),
    ("Bermondsey churchyard", (272, -1354, 2.43), (293, -1316, 5), 58),
    ("St Mary Magdalen", (216, -1321, 1.99), (298, -1297, 4), 51),
    ("Prince’s Square gardens", (-7406, 369, 2.08), (-7435, 354, 5), 52),
    ("Stone Hall Gardens", (-7430, -1379, 2.12), (-7408, -1380, 4), 45),
    ("Leinster Square garden", (-7459, 473, 2.54), (-7455, 439, 6), 55),
    ("Greyfriars rose garden", (-1075, 661, 2.2), (-1044, 660, 3.42), 62),
]
