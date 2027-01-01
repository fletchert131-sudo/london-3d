"""Verify the delivered elevations and the two entrances moved out of fabric."""

import json
import struct
from pathlib import Path

import numpy as np
import shapely as sh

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


# Check packed triangles, independent of the dimensions used in the fittings.
def plate(key, level, materials):
    a = xyz[ix[(ids == key) & np.isin(material, materials)]]
    return a[a[:, :, 2].min(axis=1) > level, :, 0:2].reshape(-1, 2)


def installed(key, roof, level):
    vents = plate(key, level, [228])
    assert len(vents) and sh.contains_xy(roof, vents[:, 0], vents[:, 1]).all(), key


# Both gables must have a low corner. Extract the real service deck and
# check the plant louvres inside its perimeter with room for the roof cap.
ends = xyz[ix[(ids == 61722) & (material == 228)]]
cuts = ends[(np.ptp(ends[:, :, 2], axis=1) > 24)]
assert len(cuts) == 2
feet = np.array([face[face[:, 2].argmin(), :2] for face in cuts])
assert np.allclose(
    feet[np.argsort(feet[:, 0])],
    [[-1076.67, -1441.07], [-1039.15, -1421.07]],
    atol=0.025,
)
deck = xyz[ix[(ids == 61722) & (material == 175)]]
deck = deck[deck[:, :, 2].min(axis=1) > 121]
ridge = sh.MultiPoint(deck[:, :, :2].reshape(-1, 2)).convex_hull
assert 100 < ridge.area < 240
installed(61722, ridge.buffer(-0.1), 121.91)
plan = json.loads((d.parent / "west.json").read_bytes())
seven = next(sh.Polygon(r[0]) for k, r, *_ in plan["plots"] if k == 535308528)
installed(61732, seven.buffer(-0.94, join_style=2), 49.37)
benches = plate(61736, 0.14, [173, 208])
for south in (True, False):
    if south:
        q = benches[benches[:, 1] < -1820]
    else:
        q = benches[(benches[:, 1] > -1820) & (benches[:, 1] < -1800)]
    bench = sh.MultiPoint(q).convex_hull
    assert bench.area > 1
    for k in range(61920, 61925):
        grate = sh.MultiPoint(plate(k, 0.14, [204])).convex_hull
        assert grate.area > 1 and grate.distance(bench) > 0.2
chosen = ix[((ids >= 61720) & (ids <= 61736))]
assert len(chosen) == len(np.unique(np.sort(chosen, axis=1), axis=0))
print("Roof equipment, bench clearances and unique architectural faces passed.")

# Keep the tower's double entrance on the exposed St Gabriel Walk elevation.
handles = xyz[ix[(ids == 61721) & (material == 227)]]
low = handles[handles[:, :, 2].max(axis=1) < 2.5]
assert len(low) and low[:, :, 0].max() < -1194.35

# Material IDs repeat across districts. In particular, two older windows
# on Stevenage Road share keys with the Shell Centre and York Road.
shader = (d.parents[1] / "Sources/Bank.metal").read_text()
bounds = "p.x> -2400. && p.x< -1000. && p.y> -2100. && p.y< -535."
assert "id>=61720u && id<=61735u && " + bounds in shader
surfaces = xyz[ix[(ids >= 61720) & (ids <= 61735)]]
assert (surfaces[:, :, :2] > [-2400, -2100]).all() and (
    surfaces[:, :, :2] < [-1000, -535]
).all()
file = d / "stevenage-00.bin"
with file.open("rb") as f:
    _, v, n, _ = struct.unpack("<4sIII", f.read(16))
    pos = np.fromfile(f, "<f4", 3 * v).reshape(-1, 3)
    ix = np.fromfile(f, "<u4", 3 * n).reshape(-1, 3)
    tags = np.fromfile(f, "<u4")
same = (tags & 255 == 207) & np.isin((tags >> 8) & 65535, [61727, 61731])
assert same.sum() == 4 and (pos[ix[same], 0] < -2400).all()
print("Four pre-existing window triangles remain outside the district finish.")
