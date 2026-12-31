"""Estimate roof height above local terrain at the centres of 1 m laser cells.

Run in the same disposable workspace as survey_tiles.py. The reusable table
contains only footprint IDs, robust height statistics in decimetres and counts.
Aerial coverage includes sites that have since been redeveloped. Keep the
current map's explicit height and storey tags and reject ambiguous samples.
"""

import gzip
import json
from collections import Counter, defaultdict
from functools import lru_cache

import numpy as np
import shapely as sh
from district import data
from mesh import poly, root
from survey_tiles import SIZE, project, registered, tilepath


@lru_cache(maxsize=8)
def tile(x, y):
    path = tilepath(int(x), int(y))
    if not path.exists():
        # Only used for marginal cells without a footprint anchor.
        return None
    grid = np.load(path, mmap_mode="r")
    assert grid.shape == (SIZE, SIZE) and grid.dtype == np.int16
    return grid


def profile(x, y, z, ring):
    # Fit both possible ridge directions. A shaded roof plane or a tree at
    # one end must not be mistaken for the two sides of a symmetric ridge.
    if len(z) < 20 or len(ring) != 5:
        return 0, 0, 0
    (x0, y0), (x1, y1), (x2, y2), (x3, y3), _ = ring
    if (x0 + x2 - x1 - x3) ** 2 + (y0 + y2 - y1 - y3) ** 2 > 1.8:
        return 0, 0, 0
    a, b = x1 - x0, y1 - y0
    c, d = x3 - x0, y3 - y0
    det = a * d - b * c
    if abs(det) < 21:
        return 0, 0, 0
    x = x + 0.5 - x0
    y = y + 0.5 - y0
    h = z * 0.01
    centre = h.mean()
    delta = h - centre
    variance = np.sum(delta * delta)
    if variance < 0.029 * len(z):
        return -1, 0, 0
    best, solution = 0.55, (0, 0, 0)
    for axis, t in enumerate(((x * d - y * c) / det, (y * a - x * b) / det), 1):
        if t.min() > 0.31 or t.max() < 0.69:
            continue
        roof = 1 - np.abs(2 * t - 1)
        mean = roof.mean()
        f = roof - mean
        total = np.sum(f * f)
        projection = np.sum(f * delta)
        if total < 0.19 or projection <= 0:
            continue
        r2 = projection * projection / (total * variance)
        rise = projection / total
        base = centre - rise * mean
        if r2 > best and 0.83 < rise < 4.52 and base > 3.35 and rise < 0.66 * base:
            best = r2
            solution = (axis, round(base * 10), round(rise * 10))
    return solution


def one(p, x0, y0, grid, fit):
    x, y, X, Y = p.bounds
    if min(X - x, Y - y) < 2.8 or not p.is_valid:
        return
    stride = max(1, int(np.ceil(np.sqrt((X - x) * (Y - y) / 2300))))
    a, b = np.arange(int(x), int(X) + 1, stride), np.arange(int(y), int(Y) + 1, stride)
    inside = sh.contains_xy(p, a[None, :] + 0.5, b[:, None] + 0.5)
    # Remove boundary pixels, where a road or an adjacent roof can dominate.
    if stride == 1:
        inside[1:-1, 1:-1] &= (
            inside[:-2, 1:-1] & inside[2:, 1:-1] & inside[1:-1, :-2] & inside[1:-1, 2:]
        )
        inside[[0, -1], :] = False
        inside[:, [0, -1]] = False
    j, i = np.nonzero(inside)
    if len(j) < 9:
        return
    u, v = a[i], b[j]
    if x >= x0 and X < x0 + SIZE and y >= y0 and Y < y0 + SIZE:
        samples = grid[y0 + SIZE - 1 - v, u - x0]
    else:
        samples = np.full(len(u), -2000, dtype=np.int16)
        for cx in range(int(x) // SIZE * SIZE, int(X) + 1, SIZE):
            for cy in range(int(y) // SIZE * SIZE, int(Y) + 1, SIZE):
                take = (u >= cx) & (u < cx + SIZE) & (v >= cy) & (v < cy + SIZE)
                if not take.any():
                    continue
                q = tile(cx, cy)
                if q is None:
                    return
                samples[take] = q[cy + SIZE - 1 - v[take], u[take] - cx]
    ok = samples > 0
    samples = samples[ok]
    if len(samples) < max(9, 0.86 * len(j)):
        return
    shape = (
        profile(u[ok], v[ok], samples, p.exterior.coords)
        if fit and not p.interiors
        else (0, 0, 0)
    )
    samples.sort()
    n = len(samples)
    return (
        [n]
        + [int((int(samples[(n - 1) * k // 100]) + 5) // 10) for k in (15, 40, 65, 90)]
        + list(shape)
    )


def credible(stats, kind):
    n, a, b, c, d = stats[:5]
    if (
        a < 18
        or c < 30
        or c > 1020
        or d - c > max(47, 0.33 * c)
        or c - a > max(46, 0.39 * c)
    ):
        return False
    if b < 25 or (c > 250 and n < 42) or (c > 410 and n < 126):
        return False
    if (
        kind in {"house", "detached", "terrace", "semidetached_house", "bungalow"}
        and c > 225
    ):
        return False
    return True


def extract(partial=False):
    rows = data()["buildings"]
    ids = Counter(r[0] for r in rows)
    tr = registered()
    query = defaultdict(list)
    for k in range(0, len(rows), 12000):
        batch = [r for r in rows[k : k + 12000] if not r[2] and ids[r[0]] == 1]
        shapes = [poly(r[1]) for r in batch]

        def transform(xy):
            return np.stack(project(tr, *xy.T), axis=1)

        projected = sh.transform(shapes, transform)
        for r, p in zip(batch, projected):
            x, y = p.exterior.coords[0]
            key = int(x) // SIZE * SIZE, int(y) // SIZE * SIZE
            query[key].append((r[0], r[3], r[4], p))
    results = []
    completed = 0
    tested = 0
    ambiguous = 0
    compare = []
    for (x, y), items in sorted(query.items()):
        q = tile(x, y)
        if q is None and partial:
            continue
        assert q is not None, (x, y)
        completed += 1
        for uid, levels, kind, p in items:
            z = one(p, x, y, q, not levels)
            tested += 1
            if z is None or not credible(z, kind):
                ambiguous += 1
                continue
            if levels:
                if 1 <= levels <= 12:
                    compare.append((levels, z[3] / 10))
                continue
            results.append([uid, *z])
        print("Grid", completed, x, y, "total accepted", len(results), flush=True)
    print(
        "Sampled",
        tested,
        "ambiguous",
        ambiguous,
        "withheld mapped levels",
        len(compare),
    )
    a = np.array(compare)
    for level in range(1, 11):
        z = a[a[:, 0] == level, 1]
        if len(z):
            print(
                level,
                len(z),
                "mapped floors and roof percentiles (m)",
                np.round(np.percentile(z, [10, 50, 90]), 2),
            )
    print("Roof fit", Counter(v[6] for v in results))
    return sorted(results)


if __name__ == "__main__":
    table = extract()
    dest = root / "Model/roof-survey.json.gz"
    assert len(table) > 180000 and len({r[0] for r in table}) == len(table)
    with gzip.GzipFile(str(dest), "wb", compresslevel=6, mtime=0) as f:
        f.write(json.dumps(table, separators=(",", ":")).encode())
    print("Building roof candidates", len(table))
