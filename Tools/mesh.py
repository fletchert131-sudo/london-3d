"""Metre-scale mesh and identical collision faces. Z is up. River level is -6 m."""

import math, random, json, struct
from math import sin, cos, pi, sqrt
from pathlib import Path
import numpy as np
import mapbox_earcut as ear
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import get_parts, box as rectangle
from collections import Counter

root = Path(__file__).resolve().parents[1]
data = json.loads((root / "Model/map.json").read_bytes())
buf = bytearray()
stats = Counter()
pack = struct.Struct("<12f").pack


def tri(a, b, c, mat, seed):
    solid = (
        not 104 <= mat <= 113
        and (mat < 40 or mat >= 50)
        and mat not in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 22, 25, 26, 27, 28, 29)
    )
    buf.extend(pack(*a, mat, *b, int(seed) % 65521, *c, float(solid)))
    stats[mat] += 1


def quad(a, b, c, d, mat, seed):
    tri(a, b, c, mat, seed)
    tri(a, c, d, mat, seed)


def shell(bottom, top, mat, seed):
    assert len(bottom) == len(top)
    for j in range(len(top)):
        quad(bottom[j - 1], bottom[j], top[j], top[j - 1], mat, seed)


def cap(rings, mat, seed):
    pts = np.array([p for ring in rings for p in ring], dtype=np.float64)
    ends = np.cumsum([len(r) for r in rings], dtype=np.uint32)
    for a, b, c in ear.triangulate_float64(pts[:, :2], ends).reshape(-1, 3):
        tri(pts[a], pts[b], pts[c], mat, seed)


def loft(rings, mat, seed):
    for a, b in zip(rings, rings[1:]):
        shell(a, b, mat, seed)
    cap([rings[0]], mat, seed)
    cap([rings[-1]], mat, seed)


def box(x, y, z, w, d, h, mat, seed, angle=0):
    xy = [
        (x + u * w * cos(angle) - v * d * sin(angle), y + u * w * sin(angle) + v * d * cos(angle))
        for u, v in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))
    ]
    a = [(*p, z) for p in xy]
    b = [(*p, z + h) for p in xy]
    shell(a, b, mat, seed)
    quad(*a, mat, seed)
    quad(*b, mat, seed)


def beam(a, b, width, mat, seed):
    x, y, z = (b[i] - a[i] for i in range(3))
    m = math.hypot(x, y)
    L = math.hypot(x, y, z)
    if L < 0.00001:
        return
    ux, uy = (-y / m, x / m) if m > 0.00001 else (1.0, 0.0)
    vx, vy, vz = -z * uy / L, z * ux / L, (x * uy - y * ux) / L

    def ring(p):
        return [
            (p[0] + width * (u * ux + v * vx), p[1] + width * (u * uy + v * vy), p[2] + width * v * vz)
            for u, v in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))
        ]

    a, b = ring(a), ring(b)
    shell(a, b, mat, seed)
    quad(*a, mat, seed)
    quad(*b, mat, seed)


def ring(x, y, z, r, n=12):
    return [(x + r * cos(i * 2 * pi / n), y + r * sin(i * 2 * pi / n), z) for i in range(n)]


def shaft(x, y, z, h, r, mat, seed, n=12):
    loft([ring(x, y, z, r, n), ring(x, y, z + h, r, n)], mat, seed)


def plan(p, z):
    return [[(x, y, z) for x, y in list(r.coords)[:-1]] for r in [p.exterior, *p.interiors]]


def prism(p, z, h, mat, seed, top=19):
    lo, hi = plan(p, z), plan(p, h)
    for a, b in zip(lo, hi):
        shell(a, b, mat, seed)
    cap(hi, top, seed)
    if z > 0.01:
        cap(lo, 18, seed)


def poly(r):
    return Polygon(r[0], r[1:])


def pieces(p):
    return [q for q in get_parts(p) if q.geom_type == "Polygon" and q.area > 0.03]


def save():
    raw = np.frombuffer(buf, dtype="<f4").reshape(-1, 3, 4)
    assert np.isfinite(raw).all()
    a, b, c = raw[:, :, :3].transpose(1, 0, 2)
    valid = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 0.00001
    out = raw[valid]
    from backdrop import lamps

    lamps(out)
    write_indexed(out, root / "Model" / "city.bin")
    print(
        "Triangles",
        len(out),
        "solid",
        int(out[:, 2, 3].sum()),
        "bounds",
        out[:, :, :3].min((0, 1)),
        out[:, :, :3].max((0, 1)),
    )


def write_indexed(faces, path):
    """Lossless LND2. Share equal positions, including across different materials."""
    xyz = np.ascontiguousarray(faces[:, :, :3], dtype="<f4").reshape(-1, 3)
    keys = xyz.view("V12").ravel()
    _, first, ids = np.unique(keys, return_index=True, return_inverse=True)
    pos = xyz[first]
    idx = ids.astype("<u4").reshape(-1, 3)
    flags = faces[:, :, 3].astype("<u4")
    assert np.array_equal(flags, faces[:, :, 3])
    m, seed, solid = flags.T
    assert m.max() < 256 and seed.max() < 65536 and solid.max() < 2
    meta = m | (seed << 8) | (solid << 24)
    # Chunks share the same LND2 layout and validated vertex table.
    assert np.array_equal(pos[idx.ravel()].view("V12").ravel(), keys)
    v, n = len(pos), len(idx)
    assert max(16 + 12 * (v - v//2), 6 * n + 2) < 100 * 1024**2
    with open(path, "wb") as stream:
        stream.write(struct.pack("<4sIII", b"LND2", v, n, 0))
        pos[:v//2].tofile(stream)
    pos[v//2:].tofile(path.with_suffix(".xyz.bin"))
    index = idx.reshape(-1)
    # Split on a UInt32 boundary. The assembled LND2 byte stream stays unchanged.
    split = len(index) // 2
    index[:split].tofile(path.with_suffix(".faces.bin"))
    index[split:].tofile(path.with_suffix(".more.bin"))
    meta.astype("<u4").tofile(path.with_suffix(".tags.bin"))
    print("Indexed mesh:", v, "positions,", n, "triangles,", 16+12*v+16*n, "bytes")
