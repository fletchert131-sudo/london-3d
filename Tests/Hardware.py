"""Audit street furniture across the two district road layers, including service lanes."""

import gzip
import importlib
import json

import numpy as np
import shapely as sh
from ShopClearance import folder, root

import boroughs
import district
from verges import groups, surfaces

# The files can still load on a Mac with a mis-cased Python module.
# Check the callable entry points, not just the existing packed assets.
for section in boroughs.GROUPS:
    if section in ("fabric", "surface", "planting", "streets"):
        fn = getattr(district, section)
    else:
        module = importlib.import_module(
            "brick_lane" if section == "bricklane" else section
        )
        fn = module.run
    assert callable(fn), section
print(len(boroughs.GROUPS), "geometry generators available")
count, rows = json.load(gzip.open(root / "fittings.json.gz"))
moved = [
    (x, y, u, v)
    for i, k, x, y, u, v, shelter in rows
    if u is not None and (x, y) != (u, v)
]
held = [k for i, k, x, y, u, v, shelter in rows if u is None]
assert len({r[0] for r in rows}) == len(rows)
road = surfaces(folder)
check = []
bases = 0
for p, ix, t in groups(folder, lambda k: k == "avenues"):
    keys = (t >> 8) & 65535
    m = t & 255
    # All upright bases, including the underside of the timetable and bus
    # shelter. Ignore tactile surfaces, road studs and actual lighting beams.
    body = p[ix[((t >> 24) > 0) & (keys >= 59701) & (keys <= 59703)]]
    a = body[body[:, :, 2].min(axis=1) < 0.38]
    if len(a):
        inside = road.query(
            sh.convex_hull(sh.linestrings(a[:, :, :2])), predicate="intersects"
        )[0]
        assert len(inside) == 0, (len(inside), a[inside[0]])
        bases += len(a)
    stem = p[ix[((t >> 24) > 0) & np.isin(m, [124, 132])]]
    both = (stem[:, 0, 2] < 0.12) & (stem[:, 1, 2] < 0.12)
    check.append(stem[both, :2, :2].mean(axis=1))
trees = sh.STRtree(sh.points(np.vstack(check)))
i, _ = trees.query(
    sh.points(np.array(moved)[:, 2:]), predicate="dwithin", distance=0.165
)
assert len(np.unique(i)) == len(moved)
print(count, "input sites", len(moved), "relocated", len(held), "omitted")
print(bases, "lower faces checked against", len(road.geometries), "road triangles")
