"""Place district furniture relative to the carriageways that were actually built.

Read the packed model to survey new offsets. The normal city generator
only reads the fitted coordinates. Keys follow the source point order and
then the inferred intermediate lamps. A missing point never leaves a light
texture at its old position.
"""

from collections import Counter, defaultdict
import json
import gzip
from math import cos, sin, pi, hypot

import numpy as np
import shapely as sh

from bank_forms import Frame
from mesh import root
import verges


class Positions:
    def __init__(self):
        with gzip.open(root / "Model/fittings.json.gz") as f:
            size, edits = json.load(f)
        self.size = size
        self.edits = {n: row for n, *row in edits}
        self.count = 0

    def __call__(self, f, kind, detail):
        self.shelter = True
        entry = self.edits.get(self.count)
        self.count += 1
        if not entry:
            return f
        k, x, y, u, v, self.shelter = entry
        assert (kind, round(f.x, 3), round(f.y, 3)) == (k, x, y)
        if u is None:
            return None
        return Frame(u, v, f.a, key=f.key)

    def complete(self):
        assert self.count == self.size


def point_list():
    from avenues import run

    rows = []

    def record(f, kind, detail):
        rows.append((f, kind, detail))

    run(record)
    return rows


def fit(folder):
    rows = point_list()
    xy = np.array([(f.x, f.y) for f, k, t in rows])
    road = verges.surfaces(folder)
    radius = {"signal": 0.384, "lamp": 0.229, "inferred": 0.229, "stop": 0.39}
    profile = np.array([radius[k] for _, k, _ in rows])
    i, _ = road.query(sh.points(xy), predicate="dwithin", distance=profile)
    conflict = set(map(int, i))
    print(
        len(rows), Counter(rows[n][1] for n in conflict), "near road edges", flush=True
    )

    # The larger cast bases at Kilburn and other named parades, the tilting
    # signal heads and the projecting timetable boxes must all fit. Prefer
    # the existing verge. A secondary road at a corner can invalidate it.
    desired = np.zeros((len(rows), 2))
    masks = np.zeros(len(rows), bool)
    for n, (f, k, t) in enumerate(rows):
        s, c = sin(f.a), cos(f.a)
        if k in ("signal", "inferred"):
            desired[n] = np.array([-s, c]) * (1 if k == "signal" else -1)
        if k == "stop" and t:
            masks[n] = True
    walk = []
    for p, ids, tag in verges.groups(folder, lambda k: k in {"streets", "rejoin"}):
        part = p[ids[(tag & 255) == 105]]
        z = part[:, 0, 2]
        walk.append(part[(abs(z - 0.121) < 0.0002) | (abs(z - 0.296) < 0.0002), :, :2])
    pavement = sh.STRtree(sh.polygons(np.vstack(walk)))

    def candidates(n):
        f, kind, _ = rows[n]
        nominal = np.arange(0.12, 4.25 if kind != "inferred" else 2.24, 0.214)
        if kind == "signal":
            nominal = np.arange(0.12, 5.39, 0.214)
        dxy = np.array(
            [(cos(f.a + i * pi / 8), sin(f.a + i * pi / 8)) for i in range(16)]
        )
        cost = 1.22 - 0.22 * dxy @ desired[n]
        order = np.argsort((nominal[:, None] * cost).ravel(), kind="stable")
        return (xy[n] + nominal[:, None, None] * dxy).reshape(-1, 2)[order].round(3)

    # Honour low obstacles in the packed park and shop meshes, including
    # transparent awnings, and preserve room for previously placed trees.
    pts = xy[sorted(conflict | set(np.nonzero(masks)[0]))]
    tree = sh.STRtree(sh.points(verges.trunks(folder)))
    solids = verges.obstacles(folder, pts, skip={"avenues"})
    print(len(solids.geometries), "nearby walls", flush=True)
    fixed = sh.STRtree(sh.points(xy[[n not in conflict for n in range(len(rows))]]))
    occupied = defaultdict(list)

    def grid(u, v):
        return int(u // 2), int(v // 2)

    def room(u, v):
        h, j = grid(u, v)
        return all(
            hypot(u - a, v - b) > 0.981
            for i in range(h - 1, h + 2)
            for k in range(j - 1, j + 2)
            for a, b in occupied.get((i, k), ())
        )

    moved = {}
    for n in sorted(conflict):
        f, k, t = rows[n]
        q = candidates(n)
        sample = sh.points(q)
        ok = np.zeros(len(q), bool)
        ok[pavement.query(sample, predicate="intersects")[0]] = True
        for mask, gap in [
            (road, profile[n] + 0.031),
            (tree, 0.816),
            (solids, 0.498),
            (fixed, 0.913),
        ]:
            js = np.nonzero(ok)[0]
            if not len(js):
                break
            ok[js[mask.query(sample[js], predicate="dwithin", distance=gap)[0]]] = False
        moved[n] = None
        for u, v in q[ok]:
            if room(u, v):
                moved[n] = [float(u), float(v)]
                occupied[grid(u, v)].append((u, v))
                break
    edits = []
    lost = Counter()
    changed = Counter()
    distances = []
    for n, (f, k, t) in enumerate(rows):
        target = moved.get(n, xy[n])
        shelter = True
        if target is None:
            lost[k] += 1
            u = v = None
        else:
            u, v = map(float, target)
            if n in moved:
                changed[k] += 1
                distances.append(hypot(u - f.x, v - f.y))
            if k == "stop" and t:
                base = Frame(u, v, f.a)
                sites = [
                    base.p(l, w)[:2]
                    for l, w in ((0.207, -0.5), (3.61, -0.5), (3.61, 0.5), (0.207, 0.5))
                ]
                outline = sh.Polygon(sites)
                if any(
                    len(mask.query(outline, predicate="dwithin", distance=edge))
                    for mask, edge in [(road, 0.029), (solids, 0.119), (tree, 0.36)]
                ):
                    lost["shelter"] += 1
                    shelter = False
        if not shelter or n in moved:
            edits.append([n, k, round(f.x, 3), round(f.y, 3), u, v, shelter])
    print(
        "repositioned",
        changed,
        "omitted",
        lost,
        "distance",
        np.percentile(distances, [0, 50, 95, 100]),
        flush=True,
    )
    return len(rows), edits


def save(folder, path):
    rows = fit(folder)
    with gzip.GzipFile(str(path), "wb", mtime=0) as f:
        f.write(json.dumps(rows, separators=(",", ":")).encode())


if __name__ == "__main__":
    save(root / "Model/Outer", root / "Model/fittings.json.gz")
