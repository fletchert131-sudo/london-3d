"""Audit final post clearances and count fitted tags against drawn triangles."""

import gzip
import json
from collections import Counter
from math import cos, sin
import numpy as np
import shapely as sh
from ShopClearance import folder, root
from verges import groups, surfaces, trunks
from crossing_survey import kind

assert kind("unmarked", "no", "") == 0
assert kind("uncontrolled", "", "zebra") == 2
assert kind("uncontrolled", "zebra", "informal_zebra") == 4
assert kind("traffic_signals", "dots", "pelican") == 1
assert kind("uncontrolled", "dots", "") == 3

rows = json.load(gzip.open(root / "crossings.json.gz"))
assert len(rows) == len({r[0] for r in rows})
wanted = []
tactile = Counter()
for uid, x, y, _, core, k, w, a, pads, bars, poles in rows:
    assert 0 <= k <= 4 and (not poles or k == 2)
    assert not bars or k in (1, 2)
    assert k or pads
    assert 0 <= pads <= 3 and 0 <= bars <= 3 and 0 <= poles <= 3
    tactile[60624 if k in (1, 2) else 60625] += 2 * pads.bit_count()
    for bit, side in enumerate((-1, 1)):
        if poles & (1 << bit):
            wanted.append(
                (
                    x + side * (-1.839 * cos(a) - (w + 0.577) * sin(a)),
                    y + side * (-1.839 * sin(a) + (w + 0.577) * cos(a)),
                )
            )
points = sh.points(wanted)
tree = sh.STRtree(points)
assert tree.query(points, predicate="dwithin", distance=0.91).shape[1] == len(wanted)
network = surfaces(folder)
assert not network.query(points, predicate="dwithin", distance=0.381)[0].size
trees = sh.STRtree(sh.points(trunks(folder)))
assert not trees.query(points, predicate="dwithin", distance=1.229)[0].size
posts = []
tally = Counter()
for p, ids, t in groups(folder, lambda k: k == "crossings"):
    m = t & 255
    assert set(m.tolist()) <= {104, 107, 109, 124, 127}
    assert np.all(t[(m < 120)] >> 24 == 0)
    assert np.all(t[m == 124] >> 24 == 1)
    tally.update(((t[m == 109] >> 8) & 65535).tolist())
    q = p[ids[m == 124]]
    posts.append(q)
    assert not network.query(
        sh.polygons(q[:, :, :2]), predicate="dwithin", distance=0.225
    )[0].size
assert tally == tactile
q = np.concatenate(posts)
assert len(q) == len(points) * 56
matched = tree.query(
    sh.points(q[:, :, :2].mean(axis=1)), predicate="dwithin", distance=0.094
)[1]
assert np.all(np.bincount(matched, minlength=len(wanted)) == 56)
print(len(rows), "crossings", Counter(r[5] for r in rows))
print(len(wanted), "post footprints checked against roads, trees and one another")
print(sum(tally.values()) // 2, "tactile pads in packed mesh")

# Recalculate from the two packed road meshes. A terminal belongs only to a
# whole chain, and each approach has one centre chain plus the two edges.
from approaches import survey

registry = json.loads((root / "approaches.json").read_text())
assert list(survey(rows, folder)) == registry
arms = [n for uid, a, b, shift in registry for n in (a, b) if n]
assert all(abs(r[-1]) < 0.235 for r in registry)
assert any(r[0] == 8297022154 and r[2] >= 2 for r in registry), "Dulwich Road approach"
assert min(arms) >= 2 and max(arms) <= 8
marks = []
for p, ids, t in groups(folder, lambda k: k == "crossings"):
    white = ((t >> 8) & 65535) == 60627
    assert np.all((t[white] & 255) == 107)
    marks.append(p[ids[white]])
tri = np.concatenate(marks)
assert len(tri) == 6 * sum(n + 1 for n in arms)
pts = sh.points(tri[:, :, :2].reshape(-1, 2))
assert np.unique(network.query(pts, predicate="intersects")[0]).size == len(pts)
print(
    len(registry),
    "two-way crossing bars,",
    len(arms),
    "zig-zag approaches,",
    len(pts),
    "white vertices on the carriageway",
)
