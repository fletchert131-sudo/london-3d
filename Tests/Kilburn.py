"""Replay Kilburn from source, including its joins to the previous city."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "Tools"))
import kiln_road
import kilnrow
import mesh

d = root / "Model/Outer"
spec = json.loads((d / "index.json").read_text())
assert len(kilnrow.CAMERAS) == 37
assert (
    len(kilnrow.EXCLUDE)
    == sum(len(getattr(g, "EXCLUDE", ())) for g in kilnrow.SECTIONS)
    == 13
)
p = d / "kilnrow-00.bin"
_, v, n = next(rec for rec in spec if rec[0] == p.name)
assert n == 55414 + 2  # The continuous first-floor lid.


def shape(t):
    return sh.convex_hull(sh.linestrings(t[:, :, :2]))


def data(file, v, n):
    vertices = np.memmap(file, "<f4", "r", 16, shape=(v, 3))
    idx = np.memmap(file, "<u4", "r", 16 + 12 * v, shape=(n, 3))
    tag = np.memmap(file, "<u4", "r", 16 + 12 * (v + n), shape=(n,))
    return vertices, idx, tag


pt, ix, tags = data(p, v, n)
assert np.isfinite(pt).all() and np.max(ix) < v
assert len(np.unique(np.sort(ix, axis=1), axis=0)) == n
a = pt[ix].copy()
size = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1)
assert size.min() > 1e-5
print("Combined pack records", v, n, "minimum cross", size.min(), "no duplicates")
for step in range(2):
    mesh.buf.clear()
    offsets = [0]
    for module in kilnrow.SECTIONS:
        module.run()
        offsets.append(len(mesh.buf) // 48)
    t = np.frombuffer(bytes(mesh.buf), "<f4").reshape(-1, 3, 4)
    assert np.array_equal(t[:, :, :3], a)
    assert np.array_equal(
        t[:, :, 3], np.array([tags & 255, tags >> 8 & 65535, tags >> 24]).T
    )
    print(
        "Exact packed replay",
        step + 1,
        offsets,
        hashlib.sha256(p.read_bytes()).hexdigest(),
    )
mat = tags & 255
keys = (tags >> 8) & 65535
assert np.array_equal(tags >> 24 == 0, np.isin(mat, [41, 48, *range(104, 114)]))
areas = {}
for label, lo, hi in [
    ("Kiln pair", 61528, 61669),
    ("Corner", 65400, 65429),
    ("Medical", 62484, 62488),
    ("Pub", 65388, 65397),
    ("268", 65430, 65437),
    ("262", 65438, 65445),
    ("260", 65446, 65452),
    ("258", 65453, 65459),
]:
    rows = a[(keys >= lo) & (keys <= hi)]
    if label == "Kiln pair":
        rows = a[: offsets[1]]
    if label == "Corner":
        rows = a[offsets[1] : offsets[2]]
    if label == "Medical":
        rows = rows[rows[:, :, 2].min(axis=1) < 3.51]
    assert len(rows)
    areas[label] = sh.union_all(shape(rows))
extras = {}
for name, v, n in spec:
    if name == p.name:
        continue
    file = d / name
    q, ii, ti = data(file, v, n)
    k = (ti >> 8) & 65535
    assert not np.any((k >= 65430) & (k <= 65459)), name
    if name.startswith("retailers-") and (k == 30825).any():
        fit = q[ii[k == 30825]]
        assert len(fit) == 284
        assert (
            hashlib.sha256(fit.tobytes()).hexdigest()
            == "2f994d21cecebcbba3ec08ec3ca4b95309ede470821a6e19cd6a24e2fde51c2d"
        )
    group = name.split("-")[0]
    if group not in ["streets", "fabric", "retailers", "avenues", "kilburn"]:
        continue
    near = np.max(abs(q[:, :2] - [kiln_road.f.x, kiln_road.f.y]), axis=1) < 70
    if not near.any():
        continue
    mask = near[ii].any(axis=1)
    if group == "streets":
        mask &= (ti & 255) == 104
    if group == "avenues":
        mask &= (ti >> 24) > 0
    if mask.any():
        extras.setdefault(group, []).extend(q[ii[mask]])
# No. 256 keeps its fitted ground floor. Check the tapered upper work separately.
end = a[offsets[-2] :]
assert end[8:, :, 2].min() > fit[:, :, 2].max()
# The continuous lid shares all four edges with the retained ground shell.
# It must stay entirely within that shell including the rear taper.
lid = end[-2:]
assert np.all(lid[:, :, 2] == np.float32(4.389)) and np.all(mat[-2:] == 221)
shell = sh.convex_hull(sh.MultiPoint(end[:8, :, :2].reshape(-1, 2)))
assert sh.union_all(shape(lid)).equals(shell)
next_site = sh.union_all(shape(a[: offsets[-2]]))
assert shell.intersection(next_site).area == 0
print("Closed salon plan", shell.area, "m², gap to adjacent plots", shell.distance(next_site))
end_site = sh.union_all(shape(end[8:-2]))
assert end_site.distance(sh.union_all(shape(a[: offsets[-2]]))) > 0.11
road = a[(mat == 104)]
extras["streets"].extend(road)
extras["avenues"].extend(a[(keys == 59702) & ((tags >> 24) > 0)])
other = {k: sh.union_all(shape(np.asarray(x))) for k, x in extras.items() if x}
assert sh.union_all(shape(end)).distance(other["streets"]) > 0.16
bad = []
for label, site in areas.items():
    distances = {
        name: round(sh.distance(site, otherSite), 4)
        for name, otherSite in {**areas, **other}.items()
        if name != label
    }
    print(label, "clearances in plan, metres", distances)
    bad.extend((label, r) for r, v in distances.items() if v < 0.002)
assert not bad, bad
print(
    "Plot spacing, street equipment, retained buildings and paved carriageway clear. Medical tested below 3.51 m."
)
