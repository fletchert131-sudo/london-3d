"""Check the actual meshes, addresses, material data and road field consumed by the renderer."""

import json
from collections import Counter
from pathlib import Path

import numpy as np

root = Path("Model")
tags = np.memmap(root / "city.tags.bin", "<u4", "r")
key = (tags >> 8) & 65535
material = tags & 255
units = json.loads((root / "fronts.json").read_bytes())
places = json.loads((root / "trades.json").read_bytes())
lookup = {node: kind for node, x, y, kind in places}
records = np.fromfile(root / "fronts.bin", "<f4").reshape(-1, 8)
assert 2200 < len(records) == len(units) < 3016
assert np.isfinite(records).all()
assert np.allclose(np.linalg.norm(records[:, 2:4], axis=1), 1)
assert (records[:, 4:6] > 0).all()
for i, u in enumerate(units):
    assert u["id"] == 62500 + i
    if u["node"]:
        assert lookup[u["node"]] == u["kind"]
    expected = [
        *u["origin"],
        *u["axis"],
        u["width"],
        u["height"],
        u["kind"] * 2 + u["variant"],
        u["depth"],
    ]
    np.testing.assert_array_equal(records[i], np.array(expected, dtype="<f4"))
glass = (material == 120) & (key >= 62500) & (key < 65516)
# Four replaced central shopfronts now live in the shared merchants
# section. Require every record to have actual glazing in the loaded city.
store = root / "Outer/merchants-00.bin"
_, v, n, _ = np.fromfile(store, "<u4", count=4).tolist()
extra = np.memmap(store, "<u4", "r", offset=16 + 12 * (v + n), shape=(n,))
merchant = (extra[(extra & 255) == 120] >> 8) & 65535
assert set(merchant) == {*range(62554, 62558), *range(64743, 64752)}
assert not set(merchant).intersection(key[glass])
ids, count = np.unique(np.concatenate((key[glass], merchant)), return_counts=True)
missing = set(range(62500, 62500 + len(units))) - set(ids)
print("Unrepresented sections", len(missing), sorted(missing)[:8])
assert len(missing) == 0 and ids.max() == 62499 + len(units) and count.min() >= 2
print(
    "Glass",
    len(ids),
    "sections,",
    int(count.sum()),
    "triangles",
    Counter(u["group"] for u in units),
)
print(
    "Trade matches", sum(bool(u["node"]) for u in units), "from", len(places), "points"
)
assert {u["kind"] for u in units if u["group"] == "Foyles"} == {1}
assert {u["kind"] for u in units if u["label"] == "SUTTONS"} == {10}
assert {u["kind"] for u in units if u["group"] == "Fitzroy Tavern"} == {3}
tex = np.memmap(root / "displays.bin", "u1", "r").reshape(22, 3, 384, 768, 4)
for unit in tex:
    assert (unit[2, :, :, 3] == 255).all()
    for layer in unit[:2]:
        a = layer[:, :, 3]
        assert a.min() == 0 and a.max() > 230
        assert (layer[:, :, :3] <= a[:, :, None]).all()
assert set(records[:, 6]) == set(range(22))
print(
    "Twenty-two interiors, three ordered depth layers each, premultiplied colour and valid alpha"
)
field = np.memmap(root / "courses.bin", "<u2", "r", shape=(1800, 4480))
axes = np.fromfile(root / "courses.bin", "<f4", offset=field.nbytes).reshape(-1, 4)
assert np.isfinite(axes).all() and 17000 < len(axes) < 65536
assert field.max() < len(axes) and np.count_nonzero(field) > 3300000
assert np.allclose(np.linalg.norm(axes[1:, :2], axis=1), 1)
assert (axes[1:, 3] > 0).all() and (axes[0] == 0).all()
tile = np.fromfile(root / "aggregate.bin", "u1").reshape(1024, 1024, 4)
assert (tile.std(axis=(0, 1)) > 5).all()
assert (key == 59200).any()
print(
    "Road alignment",
    len(axes) - 1,
    "segments,",
    np.count_nonzero(field),
    "populated cells",
)
