"""Verify the façade codes against the final vertical faces of ordinary plots."""

from collections import Counter

import numpy as np
from ShopClearance import folder, meshes
import district

assert district.profile("hotel", 3, 11.02) == 227
assert district.profile("apartments", 2, 3.19) == 144
assert district.profile("shop", 0, 3.6) == 192
assert district.profile("cathedral", 0, 42) == 0
assert district.profile("university", 3.2, 10) == 208
assert district.profile("commercial", 14, 47.6) == 174

codes = np.fromfile(folder / "storeys.bin", "u1")
start = 0
labels = Counter()
known = 0
walls = []
for p, ix, t in meshes("fabric"):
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
