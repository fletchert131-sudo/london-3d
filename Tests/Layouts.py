"""Verify the façade codes against the final vertical faces of ordinary plots."""

from collections import Counter
import json
import gzip

import numpy as np
from ShopClearance import folder, meshes
import district
import entryways

assert district.profile("hotel", 3, 11.02) == 227
assert district.profile("apartments", 2, 3.19) == 144
assert district.profile("shop", 0, 3.6) == 192
assert district.profile("cathedral", 0, 42) == 0
assert district.profile("university", 3.2, 10) == 208
assert district.profile("commercial", 14, 47.6) == 174

db = district.data()
entries = json.load(gzip.open(folder.parent / "entryways.json.gz"))
assert entries == entryways.clear(entries, db)
assert len(entries) == len(set(row[0] for row in entries))
points = [r[3] for r in entries if r[3]]
assert len(points) == len(set(points))
plots = {r[0]: r for r in db["buildings"]}
roads = {r[0] for r in db["roads"] if r[3] in district.MOTOR or r[3] == "pedestrian"}
expected = Counter()
for uid, edge, f, point, *extra in entries:
    record = plots[uid]
    ring = record[1][0]
    if point:
        err, j, along = entryways.locate(ring, extra)
        assert err <= 0.28 and edge == j and abs(f - along) < 0.000001
    else:
        assert extra[0] in roads
    expected[
        (*np.float32(ring[edge - 1]), *np.float32(ring[edge]), 1 + round(126 * f))
    ] += 1

codes = np.fromfile(folder / "storeys.bin", "u1")
doors = np.flatnonzero((codes > 0) & (codes < 128))
assert np.all(doors >= 1)
assert np.all(codes[doors - 1] >= 128)
assert np.all((codes[doors - 1] >> 4) & 7 != 3)
second = codes[doors].copy()
codes[doors] = codes[doors - 1]
actual = Counter()
# Each recorded position must be on the second triangle of a whole
# upright pair. Check its coordinates against the actual building plan.
active = np.flatnonzero(codes > 0)
assert np.all(active[::2] + 1 == active[1::2])
assert np.all(np.isin(doors, active[1::2]))

start = 0
labels = Counter()
known = 0
walls = []
for p, ix, t in meshes("fabric"):
    lo, hi = np.searchsorted(doors, [start, start + len(t)])
    for edge, number in zip(p[ix[doors[lo:hi] - start, :2], :2], second[lo:hi]):
        actual[(*edge[0], *edge[1], number)] += 1
    signs = codes[start : start + len(t)]
    start += len(t)
    assert len(signs) == len(t)
    bound = signs > 0
    code = signs[bound]
    assert code.min() >= 128 and code.max() < 240
    assert np.all(((t[bound] & 255) >= 30) & ((t[bound] & 255) <= 35))
    assert np.all((t[bound] >> 24) == 1)
    layer = p[ix[bound]]
    assert np.all(np.abs(layer[:, 0, 2] + 0.05) < 1e-5)
    z = layer[:, 2, 2]
    assert z.min() >= 2.1499 and z.max() <= 54.0001
    assert np.all(np.maximum(layer[:, 1, 2], layer[:, 2, 2]) == z)
    levels = code % 16
    assert ((levels == 0) | ((2.419 * levels <= z) & (5.831 * levels >= z))).all()
    known += int((levels > 0).sum())
    labels.update(((code >> 4) & 7).tolist())
    walls.append(np.column_stack((layer[:, :2, :2].reshape(-1, 4), z, code)))
assert start == len(codes)
paired = np.concatenate(walls)
assert np.array_equal(paired[0::2], paired[1::2])
print(len(paired) // 2, "wall edges", known // 2, "with usable recorded floor counts")
print("Wall edges by use", {k: n // 2 for k, n in labels.items()})

assert actual == expected, (len(actual - expected), len(expected - actual))
print(
    len(doors),
    "entrance-bearing walls,",
    len(points),
    "mapped,",
    len(doors) - len(points),
    "inferred",
)
