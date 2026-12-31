"""Check the endpoints and finishes of the restored paths in the shipped triangle stream."""

import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools"))
import district
import surface_tags
from ShopClearance import meshes

tags, links = surface_tags.read()
endpoints = defaultdict(set)
roads = district.data()["roads"]
eligible = {row[0] for row in roads if row[3] in surface_tags.NETWORK}
ids = {row[0] for row in roads}
for uid, pts, _, kind, *rest in roads:
    if kind in surface_tags.WALK:
        endpoints[kind].update([tuple(pts[0]), tuple(pts[-1])])
assert set(tags) <= eligible and set(tags.values()) == set(range(1, 9))
assert len(tags) == 82025
assert tags[24688047] == tags[1006244086] == 2
assert len(links) == len(set(r[0] for r in links)) == 4524
assert not ids.intersection(r[0] for r in links)
assert any(i == 1554766747 and s == 2 and k == "cycleway" for i, _, _, k, s in links)

parts = []
finishes = Counter()
for vertices, idx, t in meshes("streets"):
    m = t & 255
    code = (t >> 8) & 65535
    mapped = (code >= 62500) & (code < 65388)
    assert np.all(np.isin(m[mapped], [104, 105]))
    finishes.update((code[mapped] - 62500) // 361 + 1)
    z = vertices[idx[:, 0], 2]
    # A top surface cannot alternate between different finishes from frame
    # to frame. Include untagged paths and the original road layers.
    road = (m == 104) | (m == 105)
    surface = np.where(
        mapped, (code.astype(int) - 62500) // 361 + 1, m.astype(int) - 103
    )
    pair = np.stack([np.rint(z[road] * 1e6).astype(int), surface[road]], axis=1)
    levels = np.unique(pair, axis=0)
    assert len(levels) == len(np.unique(levels[:, 0])), levels
    assert np.all((z[mapped] > 0.1079) & (z[mapped] < 0.1485))
    new = ((z > 0.10799) & (z < 0.1089)) | ((z > 0.11299) & (z < 0.1139))
    parts.append((vertices[idx[new]], m[new], code[new]))
assert set(finishes) == set(range(1, 9))
points, mat, key = [np.concatenate(p) for p in zip(*parts)]
assert len(points) == 2 * len(links)
for j, (_, coords, w, kind, s) in enumerate(links):
    a, b = coords
    assert tuple(a) in endpoints[kind] and tuple(b) in endpoints[kind]
    assert 0.4 <= math.dist(a, b) < 3.65 and 0 < w < 2.5
    u, v = points[2 * j : 2 * j + 2]
    assert abs(u[0, 2] - ((0.113 if kind == "cycleway" else 0.108) + 0.0001 * s)) < 1e-6
    assert math.dist(u[0], v[-1]) < 1e-5 and math.dist(u[2], v[0]) < 1e-5
    # A shortened link or a rotated strip can have the correct centre,
    # overall width and tagged bearing yet miss one or both mapped ends.
    # Measure the actual end faces independently along the OSM centreline.
    start = u[:2, :2].astype(float).mean(axis=0)
    stop = v[:2, :2].astype(float).mean(axis=0)
    axis = np.subtract(b, a) / math.dist(a, b)
    for tip, end, direction in ((start, a, -axis), (stop, b, axis)):
        offset = tip - end
        overrun = offset @ direction
        assert 0.0 <= overrun <= 0.307
        assert np.linalg.norm(offset - overrun * direction) < 0.002
    for face in (u, v):
        assert abs((face[0, :2] - face[1, :2]) @ axis) < 0.002
    assert abs(math.dist(u[0], u[1]) - 2 * w) < 0.002
    angle = math.atan2(b[1] - a[1], b[0] - a[0]) % math.pi
    bearing = round(360 * angle / math.pi)
    expected = (62500 + (s - 1) * 361 if s else 61000) + bearing
    assert key[2 * j] == key[2 * j + 1] == expected
    assert mat[2 * j] == mat[2 * j + 1] == (104 if kind == "cycleway" else 105)
print(
    len(tags),
    "tagged ways,",
    len(links),
    "restored links,",
    sum(finishes.values()),
    "faces with mapped finishes",
)
print(
    "Asphalt, paving, setts, concrete, gravel, earth, grass, wood",
    [int(finishes[i]) for i in range(1, 9)],
)

# Follow both lanes' outer edges through the four-to-three-lane transition.
# The red lines sit in from those edges. A cap overhanging the narrower
# section would bring back the offset double lines outside Erica Court.
packed = []
for vertices, idx, t in meshes("streets"):
    z = vertices[idx[:, 0], 2]
    bend = (np.abs(z - 0.15069) < 0.000002) | (np.abs(z - 0.15071) < 0.000002)
    assert np.all((t[bend] & 255) == 104)
    packed.extend(vertices[idx[bend]].astype(float))
assert len(packed) == 6
a, b = packed[:2]
# Height carries the paint mode. The shared edges must agree in plan.
for k, face in enumerate(packed):
    assert np.all(np.abs(face[:, 2] - (0.15069 if k < 2 else 0.15071)) < 0.000001)
for k in (0, 2):
    np.testing.assert_array_equal(packed[k + 1][:2, :2], packed[k + 2][1::-1, :2])
line = a[:2, :2].mean(axis=0)
end = b[:2, :2].mean(axis=0)
assert abs(math.dist(line, end) - 11) < 0.002
for q, w in ((a, 6.37), (b, 4.85)):
    assert abs(math.dist(q[0], q[1]) - 2 * w) < 0.002
    normal = q[1, :2] - q[0, :2]
    assert abs(normal @ (end - line)) < 0.012
print("Both kerbs join across the 11 m South Lambeth taper from 12.74 to 9.70 m")
