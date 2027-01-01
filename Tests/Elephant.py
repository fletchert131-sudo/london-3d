"""Verify the delivered elevations and the two entrances moved out of fabric."""

import struct
from pathlib import Path

import numpy as np

d = Path(__file__).resolve().parents[1] / "Model" / "Outer"
path = d / "heightstudy-00.bin"
with path.open("rb") as f:
    magic, v, n, _ = struct.unpack("<4sIII", f.read(16))
    assert magic == b"LND2"
    xyz = np.fromfile(f, "<f4", v * 3).reshape(-1, 3)
    ix = np.fromfile(f, "<u4", n * 3).reshape(-1, 3)
    tags = np.fromfile(f, "<u4")
ids = (tags >> 8) & 65535
assert len(ids) == n and ix.max() < v
material = tags & 255
for k, x, y, z in [
    (61720, -1255, -1938, 142),
    (61721, -1182, -1831, 124),
    (61722, -1058, -1431, 125),
    (61723, -1078, -1753, 104.72),
    (61724, -1374, -1171, 87.32),
    (61725, -1824, -1245, 71.45),
    (61726, -2187, -1077, 68.1),
    (61727, -2243, -687, 107),
    (61728, -2131, -629, 122),
    (61729, -2168, -607, 105.4),
    (61730, -2153, -661, 100),
    (61731, -2182, -693, 81),
    (61732, -2202, -606, 50),
    (61733, -1090, -1910, 78.1),
    (61734, -1166, -1811, 14.41),
    (61735, -1241, -1837, 17.79),
]:
    mask = ids == k
    assert mask.sum() > 1500
    p = xyz[ix[mask]]
    assert np.all(np.abs(p[:, :, :2] - [x, y]) < 42), k
    assert p[:, :, 2].min() <= 0
    roof = p[material[mask] != 229, :, 2].max()
    assert abs(roof - z) < 0.47, (k, roof)
    assert (material[mask] == 235).any()
    print(k, mask.sum(), "faces, roof", round(float(roof), 2))
# Ensure the folded screen extends over the exact survey join with no wall inside.
tower = xyz[ix[ids == 61722]]
assert not np.any(np.all(tower[:, :, 1] == -1435, axis=1))
for y in [-1444, -1423]:
    assert (abs(tower[:, :, 1] - y) < 1).any()
for k, x, y in [(61734, -1145.14, -1804.72), (61735, -1211.58, -1850.29)]:
    # The two handle plates and their kick rails must straddle the survey point.
    doors = xyz[ix[(ids == k) & (material == 177)]].reshape(-1, 3)
    local = doors[
        (np.linalg.norm(doors[:, :2] - [x, y], axis=1) < 2) & (doors[:, 2] < 2)
    ]
    assert len(local) > 10 and abs(local[:, 1].mean() - y) < 0.3, k
    assert local[:, 1].min() < y - 0.8 and local[:, 1].max() > y + 0.8
print("Sixteen exterior studies, paired doors and continuous diagonal crown passed.")
