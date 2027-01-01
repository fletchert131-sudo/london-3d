"""Read the actual packed model. Check preserved landmarks and the Borough additions."""

import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh

root = Path(__file__).resolve().parents[1]
model = root / "Model"
pack = model / "Outer" / "heightstudy-00.bin"
data = np.fromfile(pack, "<u4")
v, n = map(int, data[1:3])
xyz = data[4 : 4 + 3 * v].view("<f4").reshape(-1, 3)
ix = data[4 + 3 * v : -n].reshape(-1, 3)
t = data[-n:]
assert ix.max() < v and len(ix) == n
# Hash only the prior triangle positions, order, solid flags and materials.
# Vertex numbers themselves may change during de-duplication.
prior = 336559
assert (
    hashlib.sha256(xyz[ix[:prior]].tobytes() + t[:prior].tobytes()).hexdigest()
    == "f98b781337ea8d23d8c9c0dc815ec1dce60f6cd62b3ed3b66e9ea602b2add75b"
)
ix = ix[prior:]
t = t[prior:]
print(prior, "original faces unchanged including Two Fifty One")
assert len(np.unique(np.sort(ix, axis=1), axis=0)) == len(t)
p = xyz[ix]
assert np.isfinite(p).all()
assert np.all(p.min(axis=(0, 1)) > [-1070, -1700, -0.002])
# Preserve the district limit. Only the steeple and western Empire Square
# stack can rise above the former 39 m local ceiling.
assert np.all(p[:, :, :2].max(axis=(0, 1)) < [-140, -720])
keys = (t >> 8) & 65535
tall = p[:, :, 2].max(axis=1) >= 39
assert set(keys[tall]) == {62132, 62682}
for tag, low_bound, high_bound in [
    (62132, [-587, -970, 0], [-566, -945, 49]),
    (62682, [-504, -1021, 26], [-470, -990, 73]),
]:
    points = p[tall & (keys == tag)]
    assert np.all(points.min(axis=(0, 1)) > low_bound)
    assert np.all(points.max(axis=(0, 1)) < high_bound)
    print("Skyline exception", tag, "top", float(points[:, :, 2].max()))
assert (
    np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-5
).all()
key = (t >> 8) & 65535
mat = t & 255
assert not np.isin(key, np.arange(61720, 61736)).any()
assert ((mat[(key >= 62700) & (key < 62957)]) == 235).all()
assert (mat < 248).all()  # 248–255 belong to Fitzrovia and the Strand.
for m in range(167, 171):
    assert (mat == m).sum() > 1000
assert ((mat >= 167) & (mat <= 170) & (key < 61800)).sum() == 0
assert set(key[(62100 <= key) & (key < 62400)]) == set(range(62100, 62344))
assert np.sum((mat == 235) & (key >= 62700)) > 20000
print(len(p), "new triangles in the study area, no duplicates or degenerate faces")
# The court is already a separate bespoke model. Neither a replacement
# shell nor added streets belong inside its outer ring, including the wells.
assert (
    hashlib.sha256((model / "Outer/sessions-00.bin").read_bytes()).hexdigest()
    == "d0d46ea4c95b16f9c7f012ec8db4b5d480e1b2dfb94fd71c1c8c0465b68bc1c4"
)
rings = json.loads((model / "borough-depth.json").read_bytes())["court"]
court = sh.Polygon(rings[0]).buffer(-0.08)
lo, hi = p[:, :, :2].min(1), p[:, :, :2].max(1)
sel = (lo < [-790, -1250]).all(1) & (hi > [-927, -1356]).all(1)
assert not sh.intersects(court, sh.convex_hull(sh.polygons(p[sel, :, :2]))).any()
print("Original Sessions House retained without any new triangles inside the footprint")
for k in [62135, 62140, 62156, 62170, 62171, 62211]:
    subset = key == k
    assert p[subset, :, 2].max() > 10 and p[subset, :, 2].min() < 0.3
    assert sum(subset) > 1200 and np.unique(mat[subset]).size >= 7
print(
    "Works, chapel, Collinson Court, The Ship, David Bomberg House and police station verified"
)
for k in (62025, 62026):
    assert (key == k).sum() > 300
assert (key == 62027).sum() > 600
for m in (107, 108, 129, 110):
    assert ((key == 61801) & (mat == m)).sum() > 120
    assert ((key == 61802) & (mat == m)).sum() > 0
print("Two games courts, site perimeter, street markings and gratings verified")


# No change to unrelated materials sharing a key in a different tile.
def check(tag, pts, idx):
    sel = (tag >> 8) & 65535
    m = tag & 255
    hit = ((sel >= 62700) & (sel < 62957) & (m == 235)) | (
        (sel >= 61800) & (sel < 63000) & (m >= 167) & (m <= 170)
    )
    if hit.any():
        r = pts[idx[hit], :2]
        assert not (
            (r.max(1) > [-1150, -1700]).all(1) & (r.min(1) < [-140, -720]).all(1)
        ).any()


for f, _, _ in json.loads((model / "Outer/index.json").read_bytes()):
    arr = np.memmap(model / "Outer" / f, dtype="<u4", mode="r")
    nv, nf = map(int, arr[1:3])
    last = prior if f == pack.name else nf
    check(
        arr[-nf:][:last],
        arr[4 : 4 + nv * 3].view("<f4").reshape(-1, 3),
        arr[4 + nv * 3 : -nf].reshape(-1, 3)[:last],
    )
check(
    np.fromfile(model / "city.tags.bin", "<u4"),
    np.concatenate(
        [
            np.fromfile(model / f"city{f}.bin", "<f4", offset=16 if not f else 0)
            for f in ("", ".xyz", ".end")
        ]
    ).reshape(-1, 3),
    np.concatenate(
        [np.fromfile(model / f"city.{f}.bin", "<u4") for f in ("faces", "more", "last")]
    ).reshape(-1, 3),
)
print("Neither local shader applies to an earlier face in the packed city")

# The core paint audit cannot see streets in this outer section.
roads = json.loads((model / "horizon.json").read_bytes())["roads"]
region = sh.box(-1100, -1440, -139, -810)
lanes = sh.union_all(
    [s for r in roads if (s := sh.Polygon(r[0], r[1:])).intersects(region)]
)


def paint(m):
    return sh.union_all(
        sh.polygons(p[np.isin(key, [61801, 61802, 61805]) & (mat == m), :, :2])
    )


marks = paint(107)
grates = paint(110)
for code in [108, 129]:
    stripe = paint(code)
    assert stripe.area > (650 if code == 108 else 320)
    assert not stripe.intersects(marks) and not stripe.intersects(grates)
    assert stripe.difference(lanes).area < 0.0001
    print(
        code, round(stripe.area, 2), "square metres, no clash with crosswalks or drains"
    )
assert not paint(108).intersects(paint(129))
assert marks.area > 50 and grates.area > 27
assert marks.difference(lanes).area < 0.001
sh.prepare(lanes)
low = (t >> 24 == 1) & (p[:, :, 2].min(1) < 3.05) & (p[:, :, 2].max(1) > 0.21)
assert not sh.intersects(lanes, sh.convex_hull(sh.polygons(p[low, :, :2]))).any()
high = (t >> 24 == 1) & (p[:, :, 2].min(1) < 5.5) & (p[:, :, 2].max(1) > 0.21)
assert not sh.intersects(lanes, sh.convex_hull(sh.polygons(p[high, :, :2]))).any()
assert {61802, 61803, 61804} <= set(key)
assert set(key[(key >= 62400) & (key < 62600)]) == set(range(62400, 62470))
for tag in [62132, 62682, 62400, 62410]:
    assert (key == tag).sum() > 300 and len(set(mat[key == tag])) >= 6
print("All new solids in the pedestrian band clear the surveyed horizon roads")

# Eye-height access passes can miss kerbs and yellow or red paint that
# trace a seam across a bend. Inspect the packed top surface independently,
# leaving the deliberate stop box and crossing bars out of the edge test.
streets = json.loads((model / "trinity.json").read_bytes())["streets"]
assert len(streets) == 52
centre = sh.union_all(
    [
        sh.LineString(path).buffer(3.88 if name == "Great Dover Street" else 1.61)
        for _, name, path in streets
    ]
).intersection(sh.box(-681.88, -1430.91, -179.09, -948.09))
asphalt = sh.union_all(sh.polygons(p[(key == 61802) & (mat == 104), :, :2]))
assert centre.area > 10400
assert centre.difference(asphalt).area < 0.001
for code in [105, 106, 108, 110, 113, 129]:
    top = sh.polygons(p[(key == 61802) & (mat == code), :, :2])
    assert len(top) and not sh.intersects(top, centre).any(), code
assert ((key == 61805) & (mat == 108)).sum() > 30
print(len(streets), "way sections clear of kerbs, paving, drains and edge paint")

# Trunks live in a separate packed section. Their bottom edges can intersect
# asphalt even when all the vehicle-height probes at the centre are clear.
grove = np.fromfile(model / "Outer" / "grove-00.bin", "<u4")
gv, gn = map(int, grove[1:3])
trees = grove[4 : 4 + 3 * gv].view("<f4").reshape(-1, 3)
faces = grove[4 + 3 * gv : -gn].reshape(-1, 3)
tags = grove[-gn:]
bases = trees[faces[(tags & 255) == 69]]
bases = bases[(bases[:, :, 2] < 0.05).sum(axis=1) >= 2]
assert len(bases) > 6000
feet = sh.convex_hull(sh.polygons(bases[:, :, :2]))
kerb = sh.union_all(sh.polygons(p[(key == 61802) & (mat == 106), :, :2]))
for material in [asphalt, kerb, paint(129), paint(108)]:
    sh.prepare(material)
    assert not sh.intersects(material, feet).any()
print(len(feet), "grove trunk faces clear of new asphalt, kerbs and edge paint")
