"""Fit ground floors to the public sides of smaller mapped plots."""

import retail
from functools import lru_cache
from math import hypot
from shapely import STRtree
from shapely.geometry import LineString
from mesh import data, poly
from bishopsgate import elevations
from wren import block, panel, ASH, TRIM, BRONZE, LEAD

districts = [(70, 315, 132), (365, 265, 99), (75, -591, 174), (289, 503, 132), (-50, 383, 115)]
visible = set()
counts = [0, 0]


@lru_cache(None)
def index():
    streets = STRtree(
        [
            LineString(r)
            for i, r, k, *_ in data["roads"]
            if k in ("primary", "tertiary", "secondary", "unclassified", "trunk")
        ]
    )
    plots = STRtree([poly(r) for i, r, *_ in data["buildings"]])
    return streets, plots


def face(g, w, i, classic, *, west_end=False):
    # Recess the transoms and display windows behind the pier noses. Avoid
    # unseen box faces on fine beads and glazing bars.
    n = max(1, round(w / (3.46 if classic else 4.21)))
    width = w / n
    counts[0] += 1
    counts[1] += n
    visible.add(i)
    paint = [224, 228, 178, 223, 180, 215][i % 6] if classic else [227, 228, 229, 178][i % 4]
    reveal = ASH if classic else 228
    line = BRONZE if classic else 227
    panel(g, -0.042, 0, 0.043, w, 4.535, reveal)
    for z, h, d, m in [
        (0.04, 0.273, 0.247, LEAD),
        (3.343, 0.644, 0.273, paint),
        (4.065, 0.094, 0.333, line),
        (4.216, 0.268, 0.397, TRIM if classic else 228),
    ]:
        block(g, 0.011, 0, z, w + 0.016, d, h, m)
    for j in range(n):
        y = width * (j + 0.5 - n / 2)
        f = g.child(0, y, key=(i + 7 * j) % 65521)
        span = width - 0.322
        entry = j == i % n
        glazing = 237 if not classic or entry else 231
        if west_end and not entry:
            if classic and i % 9 in (1, 5):
                glazing = 235
            elif not classic and i % 7 == 3:
                glazing = 231
            elif classic and i % 5 == 3:
                glazing = 201
        # Leave unconfirmed commercial lobbies alone. Use a mapped trade or an existing display.
        if not entry and (glazing in (231,235) or retail.nearby(f,span)[0]):
            window=retail.room(f,span,"West End" if west_end else "City and river")
            panel(window, -.076,0,.227,span,3.214,120)
            retail.bead(f,-.076,0,.227,span,3.214,BRONZE,paint)
            # Integrated brass channel near the stall riser, dark reveal and lintel.
            block(f,-.147,0,.325,span,.15,.116,paint)
            block(f,-.213,0,.391,span,.051,.022,BRONZE)
            block(f,-.151,0,3.269,span,.132,.061,BRONZE)
        else:
            panel(f, -0.076, 0, 0.227, span, 3.214, glazing)
        if west_end and not entry and i % 4 == 0:
            # Vertical rails and backlit transoms on the narrower shop units.
            panel(f, -0.174, 0, 2.687, span, 0.44, 235)
            for mullion in range(-4, 5):
                panel(f, -0.182, span * mullion / 9, 2.68, 0.032, 0.493, paint)
        for s in (-1, 1):
            block(f, -0.042, s * (span / 2 + 0.064), 0.257, 0.126, 0.236, 3.183, paint)
            panel(f, -0.163, s * span * 0.242, 0.373, 0.064, 2.96, paint)
        for z in (0.424, 2.654, 3.187):
            panel(f, -0.193, 0, z, span, 0.078, line)
        if entry:
            panel(f, -0.219, 0, 0.233, 0.053, 2.427, paint)
            for s in (-1, 1):
                block(f, -0.243, s * 0.13, 0.885, 0.037, 0.131, 0.944, line)
            block(f, -0.046, 0, 0.028, span, 0.421, 0.217, ASH)
            if i % 3 == 1:
                block(f, -0.102, 0, 3.094, span + 0.23, 1.087, 0.091, paint)
                panel(f, -1.195, 0, 3.061, span + 0.221, 0.144, paint)
        else:
            panel(f, -0.154, 0, 0.463, span, 0.272, paint)
            if classic and (j + i) % 4 == 0:
                # A sloping awning with a pale sewn edge.
                f.face(
                    (-0.303, -span / 2, 3.583),
                    (-0.303, span / 2, 3.583),
                    (-1.233, span / 2, 2.932),
                    (-1.233, -span / 2, 2.932),
                    paint,
                )
                panel(f, -1.239, 0, 2.71, span, 0.227, paint)
                panel(f, -1.242, 0, 2.757, span, 0.029, TRIM)
    if classic:
        for z in (3.426, 3.872):
            panel(g, -0.277, 0, z, w - 0.167, 0.03, 217)
    if w > 6 and i % 3 != 1:
        # Abstract brass shop emblem. Never put an assumed tenant on a plot.
        block(g, -0.27, 0, 3.458, 0.276, 0.09, 0.358, line)
        for s in (-1, 1):
            panel(g, -0.289, s * 0.671, 3.614, 0.911, 0.04, line)


def draw(i, p, h, k, mat):
    if not (9 < h <= 31 and p.area > 48 and mat in (30, 31, 32, 33, 34, 35, 36)):
        return False
    x, y = p.centroid.coords[0]
    if not any(hypot(x - a, y - b) < r + 36 for a, b, r in districts):
        return False
    roads, buildings = index()
    for g, w in elevations(p, i):
        if w < 4.5 or not any(hypot(g.x - a, g.y - b) < r for a, b, r in districts):
            continue
        outward = LineString([g.p(-1, 0)[:2], g.p(-17, 0)[:2]])
        if not len(roads.query(outward, predicate="intersects")):
            continue
        apron = LineString([g.p(-0.736, j * w)[:2] for j in [-0.442, 0, 0.442]])
        if len(buildings.query(apron, predicate="intersects")):
            continue
        face(g, w, i, mat in (30, 31, 32))
    return i in visible
