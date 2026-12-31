"""Read-only check of the six Liberty Square paths in the packed district."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import shapely as sh

ROOT = Path(__file__).resolve().parents[1] / "Model/Outer"
C, S = np.cos(-0.186), np.sin(-0.186)
ROT = np.array([[C, -S], [S, C]])
START = 22.76
BRANCH = -5.67 + (START - 17) * 6.22 / 14.46
PATHS = [
    ((START, 0.56), (72.135, 0.56), 1.325),
    ((START, BRANCH), (31.46, 0.55), 1.14),
    ((33.7, -0.1), (66, -19.1), 1.14),
    ((24.41, 0.27), (37.2, 14.97), 1.14),
    ((57.5, 0.62), (66.5, -7.5), 1.14),
    ((66.5, -7.5), (61.29, -15.77), 1.14),
]
old = [
    ((19.865, 0.56), *PATHS[0][1:]),
    ((17, -5.67), *PATHS[1][1:]),
    ((58.44, 0.62), (67.57, -6.38), 1.14),
]


def candidates():
    """Filter by triangle bounds, including faces whose vertices lie outside."""
    for name, nv, nt in json.loads((ROOT / "index.json").read_text()):
        file = ROOT / name
        p = np.memmap(file, "<f4", "r", offset=16, shape=(nv, 3))
        idx = np.memmap(file, "<u4", "r", offset=16 + 12 * nv, shape=(nt, 3))
        tags = np.memmap(file, "<u4", "r", offset=16 + 12 * (nv + nt), shape=nt)
        for start in range(0, nt, 200000):
            part = slice(start, start + 200000)
            faces = idx[part]
            x = p[:, 0][faces]
            take = ~((x < 4920).all(1) | (x > 5010).all(1))
            if not take.any():
                continue
            tri = p[faces[take]]
            y, z = tri[:, :, 1], tri[:, :, 2]
            near = ~(
                (y < -1140).all(1)
                | (y > -1070).all(1)
                | (z < 0.08).all(1)
                | (z > 2.1).all(1)
            )
            if not near.any():
                continue
            local = tri[near].astype(float)
            local[:, :, :2] = (local[:, :, :2] - [4919, -1097]) @ ROT
            yield name, local, tags[part][take][near]


print("Eastbank", sha256((ROOT / "eastbank-00.bin").read_bytes()).hexdigest())
print("Proposed main block centre", (START + 72.135) / 2, "length", 72.135 - START)
print("Proposed south-west branch start", PATHS[1][0])
layers, triangles, labels = [], [], []
for name, tri, tags in candidates():
    layers.extend([name] * len(tri))
    triangles.append(tri)
    labels.append(tags)
tri = np.concatenate(triangles)
tags = np.concatenate(labels)
mat = tags & 255
keys = (tags >> 8) & 65535
geo = sh.convex_hull(sh.multipoints(tri[:, :, :2]))
z = tri[:, :, 2]
obstacles = (z.max(1) > 0.141) & (z.min(1) < 2.1)
paths = (
    (keys == 58470) & (mat == 105) & (np.ptp(z, axis=1) < 0.0001) & (z.min(1) > 0.108)
)
surface = sh.union_all(geo[paths])
print("Path top triangles", sum(paths), "nearby obstacle faces", sum(obstacles))
for x in [11.1, 13.7, 16.3]:
    planting = obstacles & np.isin(mat, [2, 41, 42, 45, 46, 47, 48, 49, 106, 194])
    gap = sh.distance(sh.box(x - 1.28, -12.64, x + 1.28, -12.08), geo[planting]).min()
    print(f"Bench x={x} to planting {gap:.4f} m")
    assert gap > 1.01
assert sum(paths) == 12
ok = True
for i, (a, b, width) in enumerate(old + PATHS, 1 - len(old)):
    line = sh.LineString([a, b])
    dist = sh.distance(line, geo[obstacles]) - width
    hits = np.flatnonzero(obstacles)[dist < 0]
    missing = (
        line.buffer(width, cap_style="flat").difference(surface.buffer(0.001)).area
    )
    print(
        f"Run {i:2} edge margin {dist.min():.4f} m, contacts {len(hits)}, "
        f"missing paving {missing:.5f} sqm",
        sorted({(layers[j], int(keys[j]), int(mat[j])) for j in hits}),
    )
    if i <= 0:
        assert len(hits) > 0, "Earlier path should contact the lobby or the tree"
        assert missing > 0.02, "Old route still paved in packed model"
    else:
        ok &= not len(hits) and missing < 0.002
assert ok, "Check printed margins and surface coverage"
print("All six paths fit with full-width paving and clear rounded ends.")
