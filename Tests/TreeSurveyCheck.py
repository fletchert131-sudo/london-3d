"""Cross-check the independent map and roof mask against the finished trees."""

import gzip, json
import numpy as np
import shapely as sh
from ShopClearance import root
from district import data, clean
from tree_survey import evaluate, form
from canopy import shape
from verges import trunks

# A single vehicle, a flat roof or a jump across a roof edge cannot
# establish tree height. Preserve the useful part of a winter crown.
assert evaluate(np.array([90] * 18 + [1530])) == 0
assert evaluate(np.array([1652] * 22)) == 0
assert evaluate(np.array([480] * 12 + [2170] * 13)) == 0
assert (
    evaluate(
        np.array([123, 325, 490, 973, 1048, 1253, 1276, 1297, 1301, 1322, 1350, 1441])
    )
    == 132
)
assert [
    form({"species": s})
    for s in [
        "Platanus x hispanica",
        "Acer campestre",
        "Prunus avium",
        "Betula pendula",
        "Salix alba",
        "Cedrus libani",
    ]
] == list(range(1, 7))
assert form({"species": "New tree"}) == 0


def rows(filename):
    with gzip.open(root / (filename + ".json.gz")) as f:
        items = json.load(f)
    assert len({r[0] for r in items}) == len(items)
    for i, x, y, *_ in items:
        assert (x, y) == xy[i]
    return items


db = data()
xy = [(x, y) for key, x, y, *_ in db["points"] if key == "tree"]
positions = np.asarray(xy, dtype=float)
moved = rows("verges")
for i, _, _, u, v in moved:
    positions[i] = u, v
held = {i for i, *_ in rows("raised")}
assert not held.intersection(i for i, *_ in moved)
assert len(held) < len(xy) * 0.002
for i, *v in rows("canopy"):
    _, _, kind, h, source, r = v
    assert kind in range(7) and source in range(3)
    assert (not h and not source) or 24 <= h <= 335 and source
    z, w, base, tilt = shape(v, i)
    assert 3.7 < z < 23 and 0.6 < w < 7.25 and 1.75 < base < z and 0.72 < tilt < 1.22

# Packed roots include multiple edges around each tapered base. Sample
# every edge midpoint to catch a radius clipping through a wall.
pts = sh.points(trunks(root / "Outer"))
tree = sh.STRtree(pts)
mask = sh.STRtree([clean(row[1]) for row in db["buildings"]])
active = [i for i in range(len(xy)) if i not in held]
inside = mask.query(sh.points(positions[active]), predicate="intersects")
assert not inside.size, (len(inside[0]), inside[:, :4])
print(len(active), "registered locations outside mapped envelopes")
ground = mask.query(pts, predicate="intersects")
print(len(pts), "packed trunk base samples,", ground.shape[1], "inside plots")
assert not ground.size, ground[:, :4]
i, _ = tree.query(
    sh.points(positions[[r[0] for r in moved]]), predicate="dwithin", distance=0.46
)
assert len(set(i)) == len(moved)
print(
    len(moved),
    "reconciled trees in the packed model.",
    len(held),
    "kept out of the street layer",
)
