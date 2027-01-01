"""Run from the repository root after regenerating the city."""

import json
import struct
import sys
from pathlib import Path

import numpy as np
import shapely as sh

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "Tools"))
import boroughs
import district
import viewpoints
from district_map import BOARD, REGION

model = root / "Model"
extra = model / "Outer"
manifest = json.loads((extra / "index.json").read_text())
groups = {item[0].split("-")[0] for item in manifest}
assert groups == set(boroughs.GROUPS)
assert len({item[0] for item in manifest}) == len(manifest)
assert {item[0] for item in manifest} | {"index.json", "glow.bin", "rooms.bin", "storeys.bin"} == {
    f.name for f in extra.iterdir() if f.is_file()
}
total = 0
stock = np.fromfile(extra / "rooms.bin", dtype="<f4").reshape(-1, 8)
units = json.loads((model / "outer-fronts.json").read_text())
assert 14000 < len(units) == len(stock) < 22000
assert np.all(np.isfinite(stock))
assert np.all(
    (stock[:, 6] >= 0) & (stock[:, 6] < 22) & (stock[:, 6] == np.floor(stock[:, 6]))
)
assert np.all(np.abs(np.linalg.norm(stock[:, 2:4], axis=1) - 1) < 1e-5)
assert np.all(np.abs(stock[:, :2] - np.array([row[1:3] for row in units])) < 0.0013)
assert all(
    item[0] == 26000 + i and item[8] == stock[i, 6] for i, item in enumerate(units)
)
assert (extra / "glow.bin").stat().st_size == 4480 * 4160 * 2
flags = set()
for name, v, n in manifest:
    path = extra / name
    with path.open("rb") as stream:
        assert struct.unpack("<4sIII", stream.read(16)) == (b"LND2", v, n, 0)
    assert path.stat().st_size == 16 + v * 12 + n * 16 < 100 * 1024**2
    tags = np.memmap(path, "<u4", "r", offset=16 + v * 12 + n * 12)
    material = tags & 255
    keys = (tags >> 8) & 65535
    assert (tags >> 24).max() <= 1
    if name.split("-")[0] in {"wardian", "vauxhall", "marsh", "bankquay"}:
        assert not np.any(material == 131), "Vehicle windows in a tower"
    if name.startswith("retailers-"):
        flags.update(np.unique(keys[material == 88]).tolist())
    if name.startswith("streets-"):
        assert np.all(tags >> 24 == 0) or np.all(
            np.isin(material[(tags >> 24) > 0], [19, 13])
        )
        assert (material == 104).sum() > 250000
    total += n
assert flags == set(range(26000, 26000 + len(stock)))
print(
    "Verified",
    len(manifest),
    "complete sections,",
    total,
    "faces,",
    len(flags),
    "mapped window records",
)
groups = viewpoints.directory()
assert len(groups) == 47 and len({name for name, _ in groups}) == 47
names = [shot[0] for _, points in groups for shot in points]
fulham = {"Fulham Broadway", "Walham Green", "Fulham Broadway Station", "Fulham Town Hall"}
assert fulham <= {v[0] for v in dict(groups)["Stamford Bridge"]}
camden = {'Hawley Wharf', 'Camden Lock', 'Camden Town Station', 'Camden Market Hall', 'The Camden Eye', 'Camden Town Bank'}
assert camden <= {v[0] for v in dict(groups)["Camden Town"]}
elephant = {'UNCLE Elephant and Castle', 'One The Elephant', 'The Castle Centre', 'St Gabriel Walk', 'Draper House', 'Lumina House', 'Two Fifty One', 'Southwark Bridge Road', 'Conquest Tower', 'The Perspective Building', 'Urbanest Westminster Bridge', 'Casson Square', 'Southbank Place', 'Shell Centre'}
assert elephant <= {v[0] for v in dict(groups)["Elephant & Castle"]}
assert len(names) == len(set(names)) == 629 + len(fulham) + len(camden) + len(elephant), "Missing or ambiguous named opening"
for name, points in groups:
    assert points and all(q[0] != "Pending" for q in points)
    for title, p, t, fov in points:
        assert np.linalg.norm(np.subtract(p, t)) > 1
        assert BOARD.covers(sh.Point(*p[:2])), (title, p)
        assert 15 <= fov <= 85
        assert 1.75 <= p[2] <= 700
assert all(
    REGION.covers(sh.Point(*p))
    for p in [
        (-8992, -8478),
        (-9510, -3900),
        (-11305, -4057),
        (-8012, 3700),
        (4511, -558),
        (2018, 3957),
        (-2100, -5304),
        (-1522, -6327),
    ]
)
print(
    "Footprint contains the requested destinations and",
    sum(len(x[1]) for x in groups),
    "camera positions",
)
data = district.data()
ids = {x[0] for x in data["buildings"]}
assert len(ids) > 430000
for uid in (
    1642397,
    1664157,
    10266378,
    45748937,
    3641032,
    106358858,
    30104578,
    229259441,
    5986754,
    184057015,
    532616070,
    499615258,
    365809829,
    381545886,
    142296525,
    140144145,
    128134877,
    140129371,
    140129369,
    140129374,
    142242662,
    142242665,
    450809557,
    450809554,
    183241875,
    140235068,
    5986929,
    183241873,
    373827544,
    887532529,
    887532530,
    140235964,
    193407939,
    24095725,
    24598776,
    107005576,
    107005592,
    166869011,
    421558176,
    53099372,
    187814232,
    187814233,
    95213606,
    239099490,
    123704048,
    123704057,
    123704067,
    123704054,
    171299017,
    *range(1007068980, 1007068987),
):
    assert uid in ids and uid in district.limits()[0], uid
assert len(data["roads"]) > 170000
assert sum(1 for x in data["points"] if x[0] == "tree") > 110000
print(
    "Overlapping generic stadium and civic masses excluded. Source counts",
    [(k, len(v)) for k, v in data.items() if type(v) == list],
)
