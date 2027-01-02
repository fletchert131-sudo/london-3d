"""Read the distributed core and docklands data independently of the modelling tools."""

import json
import struct
from pathlib import Path

import numpy as np

model = Path(__file__).resolve().parents[1] / "Model"
with (model / "city.bin").open("rb") as fh:
    magic, vertices, faces, pad = struct.unpack("<4sIII", fh.read(16))
assert magic == b"LND2" and pad == 0
# Trinity's retained vertex IDs are used by other studies. Its former County Hall
# interval is removed. All new central elevations live in the final segment.
n = faces - (25811714 - 50094)
v = vertices - 22055905
assert 200000 < n < 250000 and 150000 < v < 200000
xyz = np.memmap(model / "city.end.bin", "<f4", "r").reshape(-1, 3)[-v:]
indices = np.memmap(model / "city.last.bin", "<u4", "r").reshape(-1, 3)[-n:] - 22055905
tags = np.memmap(model / "city.tags.bin", "<u4", "r")[-n:]
assert indices.min() == 0 and indices.max() == v - 1 and np.isfinite(xyz).all()
key = (tags >> 8) & 65535
material = tags & 255
assert set(key[material == 235]) == set(range(62480, 62488))
assert ((key == 61312) & (material == 168)).any()
assert ((key == 61323) & (material == 1)).any()
assert ((key == 61324) & (material == 1)).any()
for k, minimum in [
    (61310, 49.1),
    (61314, 58),
    (61315, 45),
    (61316, 29),
    (61317, 140),
    (61320, 288),
    (61321, 21),
]:
    assert xyz[indices[key == k], 2].max() > minimum, k


def surface(top, xy):
    # Project onto both sides of the triangle. Ignore vertical (zero-area) walls.
    a, b, c = (top[:, :, :2] - xy).transpose(1, 0, 2)

    def cross(u, v):
        return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]

    test = np.array([cross(a, b), cross(b, c), cross(c, a)])
    return ((test.min(0) >= 0) | (test.max(0) <= 0)) & (np.abs(test.sum(0)) > 1e-6)


hall = xyz[indices[:67350]]
s, c = np.sin(-0.129), np.cos(-0.129)
for sign in (-1, 1):
    for u, low, high in [(45, 5, 7), (79, 28, 31)]:
        w = sign * 63.0
        height = hall[surface(hall, (-2432.5 + c * u - s * w, -882.46 + s * u + c * w)), :, 2].max()
        assert low < height < high, (sign, u, height)
assert np.count_nonzero((material == 235) & (key == 62480)) >= 50
print("Both courts open above low skylights. High tiled ranges stand on the street side.")
parts = json.loads((model.parent / "Tools/tower_hotel.json").read_text())
assert len({row[0] for row in parts}) == 96 and max(row[2] for row in parts) == 49.2
outer = model / "Outer"
rows = json.loads((outer / "index.json").read_text())
name, nv, nt = next(row for row in rows if row[0] == "eastbank-00.bin")
data = (outer / name).read_bytes()
assert struct.unpack_from("<4sIII", data) == (b"LND2", nv, nt, 0)
verts = np.frombuffer(data, "<f4", nv * 3, 16).reshape(-1, 3)
ix = np.frombuffer(data, "<u4", nt * 3, 16 + nv * 12).reshape(-1, 3)
extension = verts[ix[155623:]]
assert len(rows) <= 96 and len(extension) > 10000 and extension[:, :, 0].min() > 4000
assert extension[:, :, 2].max() > 210
print(
    "Tower Hotel massing, two banks, dome setting, bridge and Shard approaches and East Bank additions passed."
)
