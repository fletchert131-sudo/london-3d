"""Check the delivered Praed Street geometry without running the street generator."""

import json
from pathlib import Path

import numpy as np
import shapely as sh

d = Path("Model")
ways = {
    i: sh.Polygon(p[0], p[1:])
    for i, p, _ in json.loads((d / "royal.json").read_bytes())["plots"]
}
sites = [155494890, 155494954, 155494914, 155494926]
others = [344153537, 1317078048, 155488598, 155494904, 155488587]
tags = np.memmap(d / "city.tags.bin", "<u4", "r")
key = (tags >> 8) & 65535
keep = (key >= 62310) & (key <= 62320)
ids, mat = key[keep], tags[keep] & 255
xyz = np.concatenate(
    [
        np.fromfile(d / f"city{s}.bin", "<f4", offset=0 if s else 16)
        for s in ("", ".xyz", ".end")
    ]
).reshape(-1, 3)
ix = np.concatenate(
    [np.fromfile(d / f"city.{s}.bin", "<u4") for s in ("faces", "more", "last")]
).reshape(-1, 3)[keep]
faces = xyz[ix]
assert np.isfinite(faces).all()
# Distant props also use these seeds. Check only the shader's local palette.
local = (np.abs(faces[:, 0, 0] + 6250) < 70) & (np.abs(faces[:, 0, 1] - 683) < 70)
ids, mat, faces = ids[local], mat[local], faces[local]
assert (np.abs(faces[:, :, 0] + 6250) < 70).all()
assert (np.abs(faces[:, :, 1] - 683) < 70).all()
for tag, way in [*enumerate(sites, 62310), *enumerate(others, 62316)]:
    select = ids == tag
    v = faces[select].reshape(-1, 3)
    print(way, select.sum(), "faces, top", round(float(v[:, 2].max()), 2), "m")
    assert sh.contains_xy(ways[way].buffer(3), v[:, 0], v[:, 1]).all(), way
    assert v[:, 2].min() < 0.26 and v[:, 2].max() > 10
    if tag > 62313:
        continue
    glass = faces[select & (mat == 221)].reshape(-1, 3)
    if tag == 62312:  # Open serving hatch
        assert not len(glass)
    else:
        assert len(glass) and glass[:, 2].max() >= 2.4
    assert (faces[select & (mat == 220), :, 2] > 11).any()
    # Project only below-lintel furniture onto the normal of the street.
    stock = faces[select & (mat >= 200) & (mat < 215)].reshape(-1, 3)
    stock = stock[(stock[:, 2] > 0.35) & (stock[:, 2] < 2.5)]
    def inward(points):
        return points[:, 0] * 0.6696 - points[:, 1] * 0.7427

    datum = inward(glass).min() if len(glass) else inward(np.array(ways[way].exterior.coords)).min()
    depth = inward(stock) - datum
    print(
        "   display vertices",
        (depth > 0.35).sum(),
        "inside principal frontage, depth",
        round(depth.max(), 2),
    )
    assert (depth > 0.35).sum() > 300 and depth.max() > 3.1

path = sh.LineString([(-6260.928, 675.585), (-6243.474, 691.321)])
band = faces[(faces[:, :, 2].max(axis=1) > 0.84) & (faces[:, :, 2].min(axis=1) < 2.94)]
nearest = sh.distance(
    path, sh.convex_hull(sh.polygons(band[:, :, :2].astype(float)))
).min()
print(
    "Pavement length",
    round(path.length, 2),
    "m, nearest projected obstacle",
    round(nearest, 2),
    "m",
)
assert nearest > 0.70
assert (ids == 62314).sum() > 3000 and ((ids == 62314) & (mat == 234)).sum() > 400
