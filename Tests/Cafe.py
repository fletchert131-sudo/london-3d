"""Check the paved entrance from the actual packed Holland Park footpath."""

import sys
from pathlib import Path

import numpy as np
import shapely as sh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools"))
from dutch import SITE
from ShopClearance import meshes


def local(xyz):
    points = xyz[:, :, :2].astype(float) - [SITE.x, SITE.y]
    return points @ np.array([[SITE.c, -SITE.s], [SITE.s, SITE.c]])


xyz, idx, tags = next(meshes("dutch"))
assert len(idx) == 62206 and np.count_nonzero(tags >> 24) == 58566
assert np.isfinite(xyz).all()
assert len(np.unique(np.sort(idx, axis=1), axis=0)) == len(idx)
triangles = xyz[idx].astype(float)
normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
assert np.all(np.linalg.norm(normals, axis=1) > 1e-6)
height = triangles[:, :, 2]
blocks = (height.max(axis=1) > 0.14) & (height.min(axis=1) < 2.3)
approach = sh.box(23.09, -21.38, 25.79, -17.41)
overlaps = sh.intersects(approach, sh.polygons(local(triangles[blocks])))
# Some masked leaves overhang the left side. Keep 2.4 m unobstructed
# even if the complete leaf cards are treated as solid.
contact = tags[blocks][overlaps]
assert np.all((contact & 255) == 41) and np.all((contact >> 24) == 0)
corridor = sh.box(23.24, -21.38, 25.64, -17.41)
assert not sh.intersects(corridor, sh.polygons(local(triangles[blocks]))).any()
print(len(contact), "masked leaf cards brush the edge. Centre clear for 2.40 m")
floor = (height.min(axis=1) > 0.1) & (height.max(axis=1) < 0.111)
flags = sh.union_all(sh.polygons(local(triangles[floor])))
crossings = []
for p, i, _ in meshes("streets"):
    a = p[i[:, 0]]
    nearby = (np.abs(a[:, 0] - SITE.x) < 60) & (np.abs(a[:, 1] - SITE.y) < 60)
    paths = p[i[nearby & (np.abs(a[:, 2] - 0.10923) < 1e-6)]]
    crossings.extend(sh.polygons(local(paths)))
path = sh.union_all(crossings)
assert path.covers(sh.LineString([(23.09, -17.41), (25.79, -17.41)]))
unsupported = approach.difference(flags.union(path))
assert unsupported.area < 0.0001, unsupported.area
print("Holland Park café", len(idx), "faces,", len(xyz), "distinct positions")
print("2.70 m wide paved landing between railings joins asphalt across both edges")
print("Unpaved approach", unsupported.area, "m²")
