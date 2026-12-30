"""Read the distributed files independently. Test the surfaces of the triangles that reach Metal."""

import json
import struct
from pathlib import Path

import numpy as np
import shapely as sh

d = Path("Model")
names = [
    "city.bin",
    "city.xyz.bin",
    "city.end.bin",
    "city.faces.bin",
    "city.more.bin",
    "city.last.bin",
    "city.tags.bin",
]
sizes = [(d / file).stat().st_size for file in names]
with (d / names[0]).open("rb") as src:
    magic, v, n, spare = struct.unpack("<4sIII", src.read(16))
assert magic == b"LND2" and spare == 0 and max(sizes) < 100 * 2**20
expected = [12 * (v * (i + 1) // 3 - v * i // 3) for i in range(3)] + [n * 4] * 4
expected[0] += 16
assert sizes == expected
pos = np.concatenate(
    [np.fromfile(d / file, "<f4", offset=16 if i == 0 else 0) for i, file in enumerate(names[:3])]
).reshape(v, 3)
assert np.isfinite(pos).all()
extent = np.stack([pos.min(axis=0), pos.max(axis=0)])
reference = np.array([[-7490.0, -1850.0, -8.2], [1392.408, 1710.0, 310.02716]], dtype="<f4")
assert np.array_equal(extent, reference), extent
print("sections", sizes, "total", sum(sizes), "extent", extent)
attr = np.memmap(d / names[6], "<u4", "r")
assert np.all((attr >> 24) <= 1)
indices = np.concatenate([np.fromfile(d / file, "<u4") for file in names[3:6]]).reshape(n, 3)
assert indices.max() < v
mat = attr & 255
seed = (attr >> 8) & 65535
cross = (
    (mat == 107)
    & (seed >= 47000)
    & (seed < 47000 + len(json.loads((d / "places.json").read_bytes())["crossings"]))
)
gold = (mat == 108) & (seed == 2310)


def paint(filter, heights):
    tris = pos[indices[filter]]
    matches = np.isin(tris[:, :, 2], np.array(heights, dtype=np.float32)).all(axis=1)
    assert not (attr[filter][matches] >> 24).any()
    return sh.polygons(tris[matches, :, :2]), seed[filter][matches]


white, keys = paint(cross, [0.155, 0.156, 0.157])
yellow, _ = paint(gold, [0.156])
assert len(yellow) > 300 and len(white) > 15000
ix, iy = sh.STRtree(yellow).query(white, predicate="intersects")
areas = sh.area(sh.intersection(white[ix], yellow[iy]))
print(
    len(np.unique(keys)), "distinct crossings", len(white), "white triangles", len(yellow), "yellow triangles"
)
print(
    "White crossing paint vs double yellow lines",
    len(ix),
    "contact pairs",
    round(areas.sum(), 6),
    "square metres overlap",
)
assert len(np.unique(keys)) == 407 and areas.sum() < 0.001

# Lane paint and arrows must survive the final pack without falling on
# either white crossing marks or yellow kerb lines.
lane, _ = paint((mat == 107) & (seed == 60550), [0.155])
arrows, _ = paint((mat == 107) & (seed == 60551), [0.155])
assert len(lane) > 11000 and len(arrows) > 140
for first, second, label in [
    (lane, white, "lane/crossing"),
    (lane, yellow, "lane/yellow"),
    (arrows, lane, "arrow/lane"),
    (arrows, white, "arrow/crossing"),
    (arrows, yellow, "arrow/yellow"),
]:
    i, j = sh.STRtree(second).query(first, predicate="intersects")
    areas = sh.area(sh.intersection(first[i], second[j]))
    print(label, len(i), "pairs", round(areas.sum(), 6), "square metres overlap")
    assert areas.sum() < 0.001

# Intersect the packed bases with the actual two levels of western pavement.
# Each post has one decagonal foot, each planter has four square feet, and
# each lamp has one square plinth. Check every bottom triangle against the
# uppermost paving layer under its centre, including the depth of the socket.
paving, _ = paint(mat == 105, [0.219, 0.228])
ground = pos[indices[mat == 105]]
heights = ground[np.isin(ground[:, :, 2], np.array([0.219, 0.228], dtype="f4")).all(axis=1), 0, 2]
tree = sh.STRtree(paving)
for tag, label, triangles_per_item, minimum in [
    (60616, "bollards", 8, 400),
    (60617, "planters", 8, 200),
    (60619, "lamps", 2, 30),
]:
    walls = pos[indices[(mat == 124) & (seed == tag)]]
    bases = walls[(walls[:, :, 2] < 0.219).all(axis=1) & (np.ptp(walls[:, :, 2], axis=1) < 0.0001)]
    count, remainder = divmod(len(bases), triangles_per_item)
    if label == "bollards":
        collars = int(np.count_nonzero((mat == 129) & (seed == tag)))
        assert collars == 36 * count, f"{collars // 36} red collars but only {count} grounded posts"
    assert not remainder and count >= minimum, (label, count, remainder)
    centres = bases.mean(axis=1)
    i, j = tree.query(sh.points(centres[:, :2]), predicate="intersects")
    tops = np.full(len(bases), -np.inf)
    np.maximum.at(tops, i, heights[j])
    depth = tops - centres[:, 2]
    print(label, count, "socket range (mm)", np.round([depth.min() * 1000, depth.max() * 1000], 2))
    assert np.all((depth > 0) & (depth < 0.03)), label
