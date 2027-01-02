"""Test the actual North Dock triangles and the visible park approach."""

import gzip
import json
import struct
from pathlib import Path

import numpy as np
import shapely as sh

model = Path(__file__).resolve().parents[1] / "Model"
outer = model / "Outer"
manifest = {s: (v, n) for s, v, n in json.loads((outer / "index.json").read_text())}


def unpack(file):
    data = (outer / file).read_bytes()
    v, n = manifest[file]
    assert struct.unpack_from("<4sIII", data) == (b"LND2", v, n, 0)
    assert len(data) == 16 + v * 12 + n * 16
    pos = np.frombuffer(data, "<f4", v * 3, 16).reshape(-1, 3)
    idx = np.frombuffer(data, "<u4", n * 3, 16 + v * 12).reshape(-1, 3)
    flags = np.frombuffer(data, "<u4", n, 16 + v * 12 + n * 12)
    assert np.isfinite(pos).all() and idx.max() < v and (flags >> 24).max() <= 1
    return pos, idx, (flags >> 8) & 65535, flags & 255


def check_station():
    pos, idx, k, _ = unpack("fabric-00.bin")
    tri = pos[idx[k == 47446]]
    tri = tri[
        (tri[:, :, 0].min(1) > 4490)
        & (tri[:, :, 0].max(1) < 4795)
        & (tri[:, :, 1].max(1) < -385)
        & (tri[:, :, 1].min(1) > -472)
    ]
    assert len(tri) == 37 and abs(tri[:, :, 2].max() - 12.15) < 1e-4
    print("Crossrail Place deck exposed below the lattice", len(tri), "triangles")


check_station()
pos, idx, key, mat = unpack("eastbank-00.bin")
cut = 165943
tri = pos[idx[cut:]]
k = key[cut:]
assert len(tri) < 160000 and len(tri) > 100000
assert set(k[mat[cut:] == 235]) == {62486, *range(64640, 64652)}  # plant louvers and quay finishes
assert np.all(tri.min((0, 1)) > [4350, -755, -1]) and np.all(tri.max((0, 1)) < [5000, -228, 124])
canopy = tri[(k == 64647) | (k == 64648)]
assert np.ptp(canopy[:, :, 0]) > 290 and 27.99 < canopy[:, :, 2].max() < 28.2
assert 123.78 < tri[k == 64535][:, :, 2].max() < 123.82
print(
    "Roof span X, peak, lab height",
    np.ptp(canopy[:, :, 0]),
    canopy[:, :, 2].max(),
    tri[k == 64535][:, :, 2].max(),
)
# Verify no added upright faces occupy the first ten metres of the Canada Square camera ray.
ray = np.array([-1.0, 0.167, 0.446])
eye = np.array([4654.0, -582.0, 2.51])
d = tri - eye
along = (d @ ray) / np.dot(ray, ray)
assert not ((np.linalg.norm(d - along[:, :, None] * ray, axis=2) < 0.78) & (along > 0) & (along < 10)).any()
print("Open east lawn sightline")
# Check the assembled model at walking height, including access to the Skills Centre.
with gzip.open(model / "districts.json.gz") as fp:
    roads = json.load(fp)["roads"]
mask = (tri[:, :, 2].max(1) > 1.5) & (tri[:, :, 2].min(1) < 1.95) & (tri[:, :, 1].max(1) > -394)
low = sh.multipoints(tri[mask, :, :2].reshape(-1, 2))
place = sh.box(4440, -393, 4714, -238)
samples = 0
for uid, path, half, kind, *_ in roads:
    if kind not in ("service", "unclassified", "trunk", "primary", "secondary", "tertiary", "residential"):
        continue
    if not 4200 < path[0][0] < 5250 or not -815 < path[0][1] < 200:
        continue
    line = sh.LineString(path).intersection(place)
    if line.is_empty:
        continue
    margin = line.distance(low) - half
    assert margin > 0, (uid, margin)
    samples += 1
assert samples >= 5
print(samples, "road segments checked against added low vertices")
