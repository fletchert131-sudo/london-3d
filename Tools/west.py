"""Westward extension. Landmark facades replace, rather than overdraw, the
base map. Reserve detailed shop interiors for the closely viewed streets."""

import json
from math import hypot, atan2
from random import Random
from shapely import STRtree, prepare
from shapely.geometry import Point, MultiLineString, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import mesh, press, procession
from mesh import root, prism, poly, pieces
from bank_forms import Frame
from wren import block, SHADE, TRIM, ASH, LEAD
from trees import plane
from route import roads, south, strand, courts, green, cross, aldwych, bank, downing, east, side, mall


def offices(i, q, h, lines):
    # Sash rows with continuous cills and rustic basement below a parapet.
    h = min(42, max(h, 14.5))
    prism(q, 0.01, h, 198 if i % 5 else 212, i, LEAD)
    levels = min(8, max(3, round(h / 4.15)))
    p = list(orient(q.simplify(0.62)).exterior.coords)
    for a, b in zip(p, p[1:]):
        w = hypot(a[0] - b[0], a[1] - b[1])
        if w < 3.23:
            continue
        g = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[0] - a[0], a[1] - b[1]), key=3124 + i % 841)
        mid = Point(g.p(0, 0)[:2])
        other = lines.interpolate(lines.project(mid))
        d = mid.distance(other)
        if d > 52 or g.c * (other.x - g.x) + g.s * (other.y - g.y) > -0.23 * d:
            continue
        n = max(1, int(w / 3.43))
        for z, dz, l, m in [
            (0.03, 0.19, 0.89, 212),
            (3.6, 0.34, 0.364, SHADE),
            (4.06, 0.401, 0.214, TRIM),
            (h - 0.833, 0.36, 0.227, TRIM),
            (h - 0.633, 0.562, 0.233, ASH),
            (h - 0.41, 0.34, 0.819, 212),
            (h + 0.397, 0.426, 0.125, TRIM),
        ]:
            block(g, 0.09, 0, z, w, dz, l, m)
        for k in range(n):
            y = (k + 0.5) * w / n - w / 2
            t = g.child(0, y)
            if k % 5 == 2:
                t.block(0.972, 0, h, 1.44, 1.878, 1.42, 212)
            if i % 2 and w > 19:
                block(t, 0.11, w * 0.5 / n, 4.18, 0.55, 0.51, h - 5.04, 212)
            for l in range(levels):
                z = 1.065 if l == 0 else 4.884 + (l - 1) * (h - 5.15) / (levels - 1)
                ht = 2.22 if l == 0 else (h - 5.25) / (levels - 1) * 0.617
                u = t.child(0, 0, 0, 0, key=(i + 43 * l + 29 * k) % 65520)
                block(u, 0.182, 0, z - 0.109, 1.766, 0.295, ht + 0.266, 212)
                block(u, -0.116, 0, z, 1.394, 0.046, ht, 201)
                block(u, -0.14, 0, z + ht * 0.526, 1.42, 0.066, 0.082, TRIM)
                block(u, -0.148, 0, z, 0.069, 0.055, ht, TRIM)
                if l < 3:
                    block(u, -0.128, 0, z + ht + 0.12, 1.858, 0.362, 0.168, TRIM)


def plots(data, polys, tree):
    shops = MultiLineString([strand, courts, aldwych, east])
    government = MultiLineString([south, green, cross, downing, side, mall, bank])
    start = len(press.units)
    count = len(press.bays)
    original = press.shoptypes
    press.shoptypes = original + [
        ("PLAYBILL", press.CLARET, 0),
        ("THE STRAND", press.NAVY, 7),
        ("ANTIQUE MAPS", press.IRON, 0),
        ("GALLERY", press.GREEN, 5),
        ("TEA ROOMS", press.BOTTLE, 2),
        ("FINE BOOKS", press.NAVY, 0),
        ("BRASSERIE", press.CLARET, 7),
    ]
    import strand_blocks, river_stages

    from elephant import INNER
    for (i, r, h, l), q in zip(data["plots"], polys):
        if i in INNER:
            continue
        # River studies in blackfriars.py and wharf.py supersede these prisms.
        if i in (389881291,389881294,659501771,28815418,25298098,28967337,121558828,77739560):
            continue
        if i == 5987419:
            river_stages.draw_hall(river_stages.festival,q)
            continue
        if i == 2023676:
            river_stages.draw_theatre(river_stages.national,q)
            continue
        if i == 153661809:
            river_stages.lights(q)
            continue
        if i in (374945234, 17074208, 583928480):
            continue
        if strand_blocks.theatre(i, q, h):
            continue
        if i == 41117907:
            import point
            point.draw()
            continue
        if q.area < 6:
            continue
        if q.distance(shops) < 16.2 and q.area > 36 and h > 7 and i != 27038418:
            press.frontage(i, q, h, l, shops, tree)
        elif (q.distance(government) < 25 or q.distance(shops) < 23) and q.area > 100 and h > 8:
            offices(i, q, h, government if q.distance(government) < q.distance(shops) else shops)
        else:
            prism(q, 0.001, h, 30 + i % 7, i, 23)
            if q.area > 215 and h > 9 and q.distance(roads) < 269:
                u = q.buffer(-2.072, join_style="mitre").simplify(0.519)
                t = q.representative_point()
                if i % 3 and u.area > 65:
                    for k in pieces(u):
                        prism(k, h - 0.12, h + 1.517 + i % 5 * 0.422, 212 if i % 2 else 204, i, 204)
                if q.contains(box(t.x - 4, t.y - 4, t.x + 4, t.y + 4)):
                    g = Frame(t.x, t.y, 0, key=2811 + i % 777)
                    g.block(0, 0, h - 0.06, 4.87, 5.92, 3.83, 212)
                    g.block(0, 0, h + 3.77, 5.11, 6.14, 0.166, 204)
                    for j in [-1, 1]:
                        g.lathe(0, j * 1.476, [(h + 3.9, 1.14), (h + 4.42, 0.957)], 204, 8)
    press.shoptypes = original
    print("Strand frontage", len(press.units) - start, "shops", len(press.bays) - count, "upper windows")


def draw():
    data = json.loads((root / "Model/west.json").read_bytes())
    polys = [poly(r).buffer(0) for i, r, h, l in data["plots"]]
    tree = STRtree(polys)
    land = unary_union([poly(r) for r in data["land"]])
    for p in pieces(land):
        prism(p, -6.62, 0, 212, 2735, 1)
    gardens = procession.streets(data, land, tree)
    print("surfaces", len(mesh.buf) // 48, flush=True)
    rng = Random(82764)
    from royal import clearings
    clear = clearings()
    prepare(clear)
    prepare(gardens)
    j = 0
    for b in pieces(gardens):
        a, c, d, e = b.bounds
        for _ in range(min(1150, int(b.area / 174))):
            x, y = rng.uniform(a, d), rng.uniform(c, e)
            if not gardens.contains(Point(x, y)) or len(tree.query(Point(x, y).buffer(1.0))):
                continue
            if not clear.contains(Point(x, y)) and not (-3570 <= x <= -2810 and -1145 < y < -335):
                plane(x, y, 3020 + j)
            j += 1
    print("park trees", j)
    plots(data, polys, tree)
    print("urban fabric", len(mesh.buf) // 48, flush=True)
    import courts as justice, aldwych as theatres, trafalgar, horse, elizabeth, abbey, thames, temple, palace, precinct

    for site in [justice, theatres, trafalgar, horse, elizabeth, abbey, thames, temple, palace, precinct]:
        site.draw()
        print(site.__name__, len(mesh.buf) // 48, flush=True)
