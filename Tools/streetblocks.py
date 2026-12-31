"""Infill homes and shops in Kensington, Bayswater, Paddington and Holborn.

Placement follows the surveyed plot, not a rectilinear grid. An address is
matched to its own road, and joinery is placed only on an unobstructed wall
facing the pavement. These are district studies, not surveyed shop interiors.
"""

from itertools import pairwise
from math import ceil, cos, floor, pi, sin
from random import Random

import shapely as sh
from shapely.geometry.polygon import orient

import churchcourt
import district
import mesh
from warwick import INFILL as ESTATES
from stockrooms import counter
from rejoin import polygon, register, width
from stockedge import elevation

STONE, WHITE, STOCK, RED, GLASS, SOOT, CREAM, IRON, JET, BRASS = (
    115,
    222,
    197,
    196,
    201,
    202,
    203,
    204,
    205,
    208,
)
SLATE, WOOD, BEER, OLIVE, AZURE = 19, 145, 223, 224, 215

PORTLAND = {
    "Leinster Square",
    "Palace Gardens Terrace",
    "Sutherland Avenue",
    "Durham Terrace",
    "Prince's Square",
    "Westbourne Gardens",
    "St Petersburgh Place",
    "Newton Road",
    "Vicarage Gate",
    "Kensington Palace Gardens",
    "Westbourne Park Road",
}
TRADE = {
    "Kensington Church Street",
    "Kenway Road",
    "Westbourne Grove",
    "High Holborn",
    "Theobalds Road",
    "Gray's Inn Road",
}
LOW = {
    "Chapel Side",
    "Alexander Mews",
    "Pennant Mews",
    "Gregory Place",
    "Cornwall Gardens Walk",
}


def street_level():
    db = register()
    plots = [polygon(r) for _, r in db["plots"]]
    plots.extend(polygon(r) for r in db["mapped"])
    sites = sh.STRtree(plots)
    paths = [
        r
        for r in db["roads"] + db["near"]
        if r[3] in district.MOTOR or r[3] == "service"
    ]
    lines = [sh.LineString(r[1]) for r in paths]
    ways = sh.STRtree(lines)
    curbs = sh.STRtree(
        [
            line.buffer(width(row, line, sites) + 0.2, join_style="mitre")
            for row, line in zip(paths, lines)
        ]
    )
    shop = [r for r in db["points"] if r[0] == "shop"]
    points = sh.STRtree([sh.Point(x, y) for _, x, y, *_ in shop])
    return sites, paths, ways, curbs, shop, points


def frontage(i, rec, poly, context):
    sites, paths, ways, curbs, shops, points = context
    uid, _, _, _, kind, _, _, _, street = rec
    key = 1100 + (uid * 131) % 40700
    opts = []
    for a, b in pairwise(poly.exterior.coords):
        f, w = elevation(a, b, key)
        if w < 3.23:
            continue
        middle = sh.Point(f.p(w / 2, 0, 0)[:2])
        # The masonry is on the left of a counterclockwise ring. Only
        # consider a street on the right, excluding passage through a neighbour.
        for j in ways.query(middle, predicate="dwithin", distance=29):
            row = paths[j]
            line = ways.geometries[j]
            closest = line.interpolate(line.project(middle))
            dx, dy = closest.x - middle.x, closest.y - middle.y
            across = dx * f.s - dy * f.c
            d = middle.distance(closest)
            if across < 1.3 or across < 0.726 * d:
                continue
            ray = sh.LineString([f.p(w / 2, -0.09, 0)[:2], closest.coords[0]])
            if any(int(u) != i for u in sites.query(ray, predicate="intersects")):
                continue
            at = 0 if row[4] == street and street else 1
            behind = 1 if row[3] == "service" and street not in LOW else 0
            score = (
                d
                + 0.86 * abs(dx * f.c + dy * f.s)
                - 0.44 * min(w, 16)
                + at * 16
                + behind * 7
            )
            opts.append((score, int(j), a, b))
    if not opts:
        return None
    _, j, a, b = min(opts)
    f, w = elevation(a, b, key)
    edge = sh.LineString([f.p(u, 0, 0)[:2] for u in (0.145, w - 0.145)])
    clearance = min(
        [
            edge.distance(curbs.geometries[t])
            for t in curbs.query(edge, predicate="dwithin", distance=1.0)
        ]
        + [1.0]
    )
    # Respect shared party walls and any existing projection on a complex plot.
    for depth in (0.695, 0.44, 0.25, 0.125, 0.065):
        if depth >= clearance:
            continue
        guard = sh.Polygon(
            [
                f.p(u, v, 0)[:2]
                for u, v in (
                    (0.06, -0.014),
                    (w - 0.06, -0.014),
                    (w - 0.06, -depth),
                    (0.06, -depth),
                )
            ]
        )
        if not len(sites.query(guard, predicate="intersects")):
            break
    else:
        return None
    names = []
    for k in points.query(edge, predicate="dwithin", distance=3.84):
        point = points.geometries[k]
        candidates = sites.query(point, predicate="dwithin", distance=1.5)
        if (
            not len(candidates)
            or min(
                candidates, key=lambda q: (sites.geometries[q].distance(point), int(q))
            )
            != i
        ):
            continue
        name = shops[k][4]
        if name:
            names.append((edge.project(point), name))
    return f, w, depth, paths[j][4], sorted(names)


def windows(f, x, z, w, h, typ, level, seed, depth):
    # Shadow gap, reveals, woodwork, meeting rail, two panes and a set-back blind.
    paint = WHITE if typ != "loft" else IRON
    frame = f.at(x, 0, index=(seed % 937))
    f.wall(x, -0.011, z - 0.043, w + 0.102, h + 0.108, SOOT)
    frame.wall(0, -0.018, z, w, h, 207 if seed % 8 in (1, 2) else GLASS)
    if seed % 3 == 0:
        shade = h * (0.13 + (seed % 13) * 0.026)
        f.wall(x, -0.026, z + h - shade, w, shade - 0.021, STONE if seed % 4 else 173)
    for s in (-1, 1):
        f.wall(x + s * (w / 2 - 0.038), -0.045, z, 0.076, h, paint)
    for q in (0, 0.485, 0.968):
        f.wall(x, -0.047, z + h * q, w, 0.061, paint)
    f.wall(x, -0.052, z + 0.06, 0.032, h - 0.105, paint)
    if typ == "stock":
        for q in (0.257, 0.73):
            f.wall(x, -0.054, z + h * q, w, 0.024, paint)
    if depth > 0.105:
        f.b(x, -0.054, z - 0.113, w + 0.214, 0.125, 0.093, CREAM)
    if typ == "stucco":
        for side in (-1, 1):
            f.wall(
                x + side * (w / 2 + 0.056), -0.057, z - 0.031, 0.107, h + 0.106, STONE
            )
        f.wall(x, -0.054, z + h, w + 0.235, 0.101, STONE)
        if depth > 0.2 and level in (0, 1, 2):
            f.b(x, -0.082, z + h + 0.09, w + 0.322, 0.208, 0.076, CREAM)
            for s in (-1, 1):
                f.wall(x + s * 0.39 * w, -0.106, z + h + 0.018, 0.086, 0.085, CREAM)
    else:
        f.wall(
            x, -0.042, z + h + 0.019, w + 0.188, 0.167, RED if typ == "stock" else CREAM
        )


def entry(f, x, width, style, depth, key):
    c = (JET, BEER, OLIVE, AZURE, WOOD)[key % 5]
    w = min(1.108, width * 0.706)
    z = 0.306
    f.wall(x, -0.017, z, w + 0.216, 2.326, SOOT)
    f.wall(x, -0.021, z + 0.032, w, 1.974, c)
    for side in (-1, 1):
        for b, h in ((0.183, 0.482), (0.762, 0.317), (1.164, 0.717)):
            f.wall(x + side * w * 0.214, -0.031, z + b, w * 0.348, h, SOOT)
            f.wall(x + side * w * 0.214, -0.035, z + b + 0.033, w * 0.307, h - 0.061, c)
        f.wall(x + side * (w * 0.5 + 0.062), -0.046, z, 0.11, 2.323, CREAM)
    f.wall(x, -0.049, z + 0.721, 0.302, 0.067, BRASS)
    f.wall(x + w * 0.369, -0.052, z + 0.93, 0.054, 0.088, BRASS)
    f.wall(x, -0.051, z + 2.109, w, 0.256, GLASS)
    for u in (-0.256, 0, 0.256):
        f.wall(x + u * w, -0.053, z + 2.099, 0.031, 0.281, WHITE)
    f.wall(x, -0.062, z + 2.017, w + 0.214, 0.086, WHITE)
    if depth >= 0.25:
        f.b(x, -0.096, z + 2.415, w + 0.481, 0.247, 0.086, CREAM)
        f.b(x, -depth * 0.45, 0.147, w + 0.319, depth * 0.88, 0.162, STONE)
    if style == "stock":
        # Brick arch and radial fanlight, kept within the next string course.
        for j in range(12):
            a, b = pi * j / 12 + 0.008, pi * (j + 1) / 12 - 0.008
            f.plate(
                *[
                    (x + cos(t) * w * r, -0.056, z + 2.101 + sin(t) * 0.63 * r)
                    for r, t in ((0.551, a), (0.688, a), (0.688, b), (0.551, b))
                ],
                RED if j not in (5, 6) else CREAM,
            )


def detail(f, w, depth, street, names, row, region, height, floors, style):
    uid = row[0]
    rng = Random(uid)
    h = (height - 0.28) / floors
    units = (
        max(1, round(w / 6.73))
        if row[4] == "terrace" or street in PORTLAND or street in TRADE
        else 1
    )
    if street in TRADE and names:
        units = min(max(1, int(w // 3.8)), max(units, len(names)))
    span = w / units
    shopfront = (
        street in TRADE and row[4] not in {"school", "hospital", "government"}
    ) or (names and row[4] in ("yes", "retail", "commercial"))
    tags = {
        name: kind
        for typ, x, y, kind, name in register()["points"]
        if typ == "shop" and name
    }
    slots = {}
    for u, name in names:
        if len(slots) == units:
            break
        index = min(
            (q for q in range(units) if q not in slots),
            key=lambda j: abs((j + 0.5) * span - u),
        )
        slots[index] = name
    for i in range(units):
        g = f.at(span * i, 0, index=7 * i)
        n = min(14, max(2, int(span / 2.372 + 0.47)))
        if style == "loft":
            n = max(2, min(21, round(span / 2.8)))
        pitch = span / n
        if shopfront:
            name = slots.get(i, "")
            counter(g, span, min(3.68, h + 0.18), uid + i, name, tags.get(name, ""))
        for col in range(n):
            for level in range(1 if shopfront else 0, floors):
                x = (col + 0.5) * pitch
                if level == 0 and col == (0 if (uid + i) % 2 else n - 1) and h > 2.64:
                    entry(g, x, pitch, style, depth, uid + i)
                    continue
                scale = 0.565 if level == floors - 1 else 0.644
                height1 = h * scale
                z = 0.238 + h * level + h * (0.709 - scale) + 0.237
                width1 = min(1.485 if style == "loft" else 1.286, pitch * 0.564)
                windows(
                    g,
                    x,
                    z,
                    width1,
                    height1,
                    style,
                    level,
                    rng.randrange(1000000),
                    depth,
                )
        if depth > 0.125:
            g.b(span * 0.5, -0.078, height - 0.289, span - 0.089, 0.164, 0.142, STONE)
            g.b(span - 0.14, -0.062, 0.25, 0.078, 0.084, height - 0.418, IRON)
        if floors >= 3 and depth > 0.25 and style in ("stucco", "red"):
            bottom = h + 0.298
            ledge = min(depth - 0.022, 0.605)
            length = span - 0.144
            g.b(span / 2, -ledge / 2, bottom, length, ledge, 0.107, CREAM)
            g.b(span / 2, -ledge + 0.031, bottom + 1.025, length, 0.064, 0.034, JET)
            g.wall(span / 2, -ledge + 0.046, bottom + 0.253, length, 0.035, IRON)
            for j in range(ceil(length / 0.18)):
                g.wall(
                    0.084 + j * 0.18, -ledge + 0.037, bottom + 0.104, 0.027, 0.934, IRON
                )
        if not shopfront and floors >= 3 and style == "stucco":
            for j in range(1, 6):
                g.wall(
                    span / 2,
                    -0.007,
                    0.305 + j * (h - 0.421) / 6,
                    span - 0.087,
                    0.019,
                    115,
                )
    return int(bool(shopfront))


def roof(g, height, f, w, uid, style):
    rng = Random(uid)
    # A slate return behind a raised coping, and flanking chimney stacks.
    if height < 4.8:
        return
    inset = g.buffer(-0.412, join_style="mitre")
    for q in mesh.pieces(inset):
        if q.area < 4:
            continue
        mesh.prism(q, height - 0.005, height + 0.218, 204, uid % 37899 + 1050, SLATE)
    if style == "loft":
        p = g.representative_point()
        if p.distance(g.boundary) > 1.68 and height > 11:
            u, v = p.coords[0]
            mesh.box(u, v, height + 0.216, 1.927, 1.366, 0.783, 204, f.k, f.a)
            mesh.box(u, v, height + 0.997, 2.109, 1.495, 0.089, SLATE, f.k, f.a)
        return
    plot_count = max(1, round(w / 7.35))
    depth = min(6.61, max(1.85, g.area / max(w, 4) * 0.36))
    for i in range(plot_count):
        u = (i + 0.102) * w / plot_count
        p = sh.Point(f.p(u, depth, 0)[:2])
        if not g.covers(p) or g.boundary.distance(p) < 0.61:
            continue
        k = f.at(u, depth)
        z = height + rng.uniform(0.91, 1.48)
        k.b(0, 0, height, 0.465, 0.89, z - height, RED if style == "red" else STOCK)
        k.b(0, 0, z - 0.016, 0.551, 0.993, 0.117, STONE)
        for a in (-0.296, 0, 0.296):
            k.b(0, a, z + 0.093, 0.189, 0.189, 0.423, 199)


def run():
    db = register()
    ctx = street_level()
    count = found = shops = survey = 0
    for j, (zone, row) in enumerate(db["plots"]):
        uid, _, tagged, levels, kind, _, _, _, address = row
        if uid == churchcourt.PLOT:
            churchcourt.build(row)
            count += 1
            continue
        if uid in ESTATES or uid == 33267604:  # Lexham House is in lexham.py.
            continue
        g = orient(polygon(row), sign=1.0)
        props = db["survey"].get(str(uid))
        if props and not tagged and not levels:
            survey += 1
        if tagged:
            z = tagged
        elif levels:
            z = (
                levels * (3.12 if kind in ("house", "terrace", "residential") else 3.39)
                + 0.674
            )
        elif props:
            z = props[3] * 0.1
        else:
            z = district.mass(row)[0]
        z = max(2.54, z)
        floors = max(
            1,
            min(
                round(levels) if levels else round(z / 3.31), floor((z - 0.23) / 2.596)
            ),
        )
        style = (
            "stock"
            if zone == "north"
            else "stucco"
            if address in PORTLAND
            else "red"
            if address in ("Palace Court", "Kensington Church Street")
            else "stock"
            if z < 12
            else "stucco"
        )
        if kind in ("school", "hospital", "government", "office") or z > 20.1:
            style = "loft"
        fit = frontage(j, row, g, ctx) if z > 3.1 else None
        material = {"stucco": 203, "stock": 197, "red": 196, "loft": 199}[style]
        rid = 1100 + (uid * 131) % 40700
        m = district.mass(row)[1]
        count += 1
        front = None
        if fit:
            f, w, depth, street, names = fit
            front = sh.LineString([f.p(0, 0, 0)[:2], f.p(w, 0, 0)[:2]])
        for ring in mesh.plan(g, z):
            for a, b in zip(ring[-1:] + ring[:-1], ring):
                face = (
                    material
                    if front is not None
                    and front.hausdorff_distance(sh.LineString([a[:2], b[:2]])) < 0.003
                    else m
                )
                mesh.quad((*a[:2], -0.05), (*b[:2], -0.05), b, a, face, rid)
        mesh.cap(mesh.plan(g, z), SLATE, rid)
        if fit:
            found += 1
            shops += detail(f, w, depth, street, names, row, zone, z, floors, style)
            roof(g, z, f, w, uid, style)
    print(
        count,
        "plots",
        found,
        "street walls",
        shops,
        "retail plots",
        survey,
        "terrain heights",
    )
