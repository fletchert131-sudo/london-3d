"""Bind local stone joints and wear to street directions, without repainting a single lane."""

import json
from collections import Counter
from math import hypot
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parents[1] / "Model"
# 2 m samples; each stores a segment index, never an interpolated angle.
W, H = 4480, 1800
X, Y = -7520, -1872


def lines():
    def read(name):
        return json.loads((root / (name + ".json")).read_bytes())["roads"]

    for i, pts, k, bridge, width, lanes in read("map"):
        if k in ("footway", "cycleway", "service", "rail", "pedestrian") or bridge:
            continue
        w = width or (
            float(lanes) * 3.1
            if lanes
            else {"trunk": 13, "primary": 10, "secondary": 8, "tertiary": 7, "unclassified": 5}.get(k, 4)
        )
        yield "City", min(9, w * 0.48), pts
    for n, pts in read("fleet"):
        yield "Fleet", 5.2 if n in ("Fleet Street", "Ludgate Hill", "New Bridge Street") else 3.3, pts
    for w, pts in read("west"):
        if w > 2:
            yield "Westminster", w, pts
    for _, _, w, _, pts in read("north"):
        if w > 2:
            yield "Fitzrovia", w, pts
    for n, w, pts in read("royal"):
        if w > 2.5:
            yield "West End", w, pts


def streets():
    rows = [(0, 0, 0, 0)]
    near = np.full((H, W), 1e6, np.float32)
    table = np.zeros((H, W), "<u2")
    counts = Counter()
    for district, r, pts in lines():
        for (x, y), (a, b) in zip(pts, pts[1:]):
            length = hypot(a - x, b - y)
            if length < 0.3:
                continue
            u, v = (a - x) / length, (b - y) / length
            margin = min(r, 10) + 6
            l = max(0, int((min(x, a) - X - margin) * 0.5))
            j = max(0, int((min(y, b) - Y - margin) * 0.5))
            e = min(W, 1 + int((max(x, a) - X + margin) * 0.5))
            t = min(H, 1 + int((max(y, b) - Y + margin) * 0.5))
            if l >= e or j >= t:
                continue
            dx = np.arange(l, e) * 2 + X + 1 - x
            dy = np.arange(j, t)[:, None] * 2 + Y + 1 - y
            along = np.clip(dx * u + dy * v, 0, length)
            score = ((dx - along * u) ** 2 + (dy - along * v) ** 2) / max(2.4, r) ** 1.4
            best = near[j:t, l:e]
            match = score < best
            if not match.any():
                continue
            best[match] = score[match]
            if u < 0:
                u, v = -u, -v
            table[j:t, l:e][match] = len(rows)
            rows.append((u, v, y * u - x * v, r))
            counts[district] += 1
    assert len(rows) < 65536
    with (root / "courses.bin").open("wb") as out:
        table.tofile(out)
        np.asarray(rows, dtype="<f4").tofile(out)
    print("Street alignment", counts, "grid", int(np.count_nonzero(table)), "segments", len(rows) - 1)


def grain():
    # Toroidal octaves. Seams, aggregate, repairs and tar age have different scales.
    rng = np.random.default_rng(37821)
    n = 1024

    def value(k):
        a = rng.standard_normal((k, k)).astype("f4")
        t = np.arange(n) * k / n
        i = t.astype(int)
        j = (i + 1) % k
        u = (t - i).astype("f4")
        u = u * u * (3 - 2 * u)
        line = a[:, i] * (1 - u) + a[:, j] * u
        return line[i] * (1 - u[:, None]) + line[j] * u[:, None]

    grain = 0.58 * value(1024) + 0.25 * value(384) + 0.18 * value(125)
    chips = np.clip((grain - 0.85) * 2, 0, 1)
    patches = 0.41 * value(6) + 0.25 * value(11) + 0.14 * value(27) + 0.09 * value(69)
    fracture = np.abs(value(8) + 0.23 * value(28) + 0.07 * value(71) + 0.025 * value(211))
    crack = np.clip(1 - fracture * 9, 0, 1) * np.clip(value(7) * 1.5 - 0.22, 0, 1)
    slab = 0.35 * value(15) + 0.21 * value(36) + 0.16 * value(84) + 0.11 * value(180)
    fields = np.stack(
        (0.47 + 0.25 * grain + 0.23 * chips, 0.5 + 0.31 * patches, crack, 0.49 + 0.34 * slab), axis=-1
    )
    (np.clip(fields, 0, 1) * 255 + 0.5).astype("u1").tofile(root / "aggregate.bin")


if __name__ == "__main__":
    streets()
    grain()
