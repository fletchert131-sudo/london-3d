"""Reconcile mapped street trees with the road edges and building footprints.

Run in the geometry environment after rebuilding the streets and fabric.
The adjustment file is consumed by district.planting. It carries both the
original point and the nearest suitable planting position. A second register
keeps roof gardens and positions without safe ground space out of the street layer.
It never edits the OpenStreetMap snapshot or moves a building.
"""

import gzip
import json
from math import ceil, dist
from pathlib import Path

import numpy as np
import shapely as sh

from mesh import root


def groups(folder, choose):
    for name, nv, nt in json.loads((folder / "index.json").read_bytes()):
        if not choose(name.split("-")[0]):
            continue
        path = folder / name
        p = np.memmap(path, "<f4", "r", 16, shape=(nv, 3))
        ids = np.memmap(path, "<u4", "r", 16 + nv * 12, shape=(nt, 3))
        t = np.memmap(path, "<u4", "r", 16 + nv * 12 + nt * 12, shape=(nt,))
        for offset in range(0, nt, 300000):
            s = slice(offset, offset + 300000)
            yield p, ids[s], t[s]


def surfaces(folder):
    rows = []
    for p, ids, t in groups(folder, lambda k: k in {"streets", "rejoin"}):
        pavement = p[ids[(t & 255) == 104]]
        # Low tracks, footways and rail ballast do not represent vehicle strips.
        rows.append(pavement[pavement[:, :, 2].min(axis=1) > 0.137, :, :2])
    return sh.STRtree(sh.polygons(np.vstack(rows)))


def trunks(folder):
    batches = []
    for p, ids, t in groups(folder, lambda k: k == "planting"):
        stems = p[ids[(t & 255) == 69]]
        # Trunks either use tapering crossed faces or a ring at the foot.
        # Measure each foot, not the centre of the entire tilted branch.
        base = stems[(stems[:, 0, 2] < 0.038) & (stems[:, 1, 2] < 0.038)]
        batches.append(base[:, :2, :2].mean(axis=1))
    return np.vstack(batches)


def obstacles(folder, pins, skip=frozenset()):
    # Keep all existing street furniture, doorstep walls, shop overhangs,
    # facades and garden fences clear, including angled and one-sided faces.
    nearby = sh.STRtree(sh.points(pins))
    parts = []
    for p, ids, t in groups(
        folder, lambda k: k not in {"streets", "rejoin", "planting"} and k not in skip
    ):
        block = p[ids[t >> 24 > 0]]
        if not len(block):
            continue
        z = block[:, :, 2]
        valid = (z.min(axis=1) < 3.45) & (z.max(axis=1) > 0.23)
        faces = block[valid, :, :2]
        if len(faces):
            # Reject distant faces before constructing the projected hulls.
            lo, hi = faces.min(axis=1), faces.max(axis=1)
            ids, _ = nearby.query(
                sh.points((lo + hi) * 0.5),
                predicate="dwithin",
                distance=10 + 0.5 * np.linalg.norm(hi - lo, axis=1),
            )
            if len(ids):
                parts.append(faces[np.unique(ids)])
    return sh.STRtree(sh.convex_hull(sh.linestrings(np.vstack(parts))))


def occupied(tree, point, offset):
    return len(tree.query(point, predicate="dwithin", distance=offset)) > 0


def raised():
    path = root / "Model/raised.json.gz"
    if not path.exists():
        return {}
    with gzip.open(path, "rt") as f:
        return {j: (x, y, why) for j, x, y, why in json.load(f)}


def schedule(folder, withheld):
    import district

    original = np.array(
        [(x, y) for k, x, y, *_ in district.data()["points"] if k == "tree"]
    )
    roads = surfaces(folder)
    points = sh.points(original)
    stems = sh.STRtree(sh.points(trunks(folder)))
    lots = district.data()["buildings"]
    footprints = sh.STRtree([district.clean(b[1]) for b in lots])
    changed, _ = roads.query(points, predicate="dwithin", distance=0.402)
    along_road = set(changed)
    facades, _ = footprints.query(points, predicate="dwithin", distance=0.364)
    changed = np.union1d(changed, facades)

    present, _ = stems.query(points, predicate="dwithin", distance=0.54)
    moved = previous()
    # Repeatable when the current pack already includes a registration fix.
    work = np.intersect1d(
        changed, np.union1d(present, list(moved) + list(raised()))
    ).astype(int)
    print(
        len(original),
        "tree locations",
        len(work),
        "near running surfaces or inside facades",
        flush=True,
    )
    built = obstacles(folder, original[work])
    neighbours = sh.STRtree(points)
    records = []
    positions = {}
    skipped = 0
    for index in work:
        point = points[index]
        plots = footprints.query(point, predicate="intersects")
        # Planting over the turbine halls and boiler house already has its
        # own beds at roof level. Do not repeat their crowns at street level.
        if any(lots[i][0] == 4965216 for i in plots):
            withheld.append([int(index), point.x, point.y, "Battersea roof"])
            continue
        extent = roads.geometries[roads.query(point, predicate="dwithin", distance=13)]
        if index not in along_road:
            # If the stem starts behind a wall search along the nearest
            # exterior edge of that group of buildings instead of the road.
            extent = footprints.geometries[
                footprints.query(point, predicate="dwithin", distance=13)
            ]
        mask = sh.union_all(extent, grid_size=0.001)
        # The nearest point on the outer edge of a buffered lane gives a
        # short, perpendicular correction. At a corner search the same
        # boundary in both directions to clear doorsteps and adjacent stems.
        edge = mask.buffer(0.681, quad_segs=4).boundary
        segments = sorted(sh.get_parts(edge), key=lambda line: line.distance(point))
        nearest, score = None, 15
        # In the few narrow pavement pockets try a shorter setback and
        # a wider search along the kerb. Keep physical clearance throughout.
        for distance, span, steps, front, tree_space in (
            (0.681, 7.81, 19, 0.893, 1.81),
            (0.538, 10.4, 43, 0.629, 1.52),
            (0.487, 11.8, 51, 0.56, 1.38),
            # Multi-stem thickets in the survey have sub-metre spacing.
            # Keep them as groups and try a deeper planting strip.
            (0.604, 11.8, 49, 0.56, 0.91),
            (1.436, 11.8, 49, 0.57, 0.81),
            (2.318, 11.8, 49, 0.58, 0.83),
        ):
            if nearest is not None:
                break
            if distance != 0.681:
                edge = mask.buffer(distance, quad_segs=4).boundary
                segments = sorted(
                    sh.get_parts(edge), key=lambda line: line.distance(point)
                )
            for line in segments:
                if line.distance(point) > min(span, score):
                    continue
                start = line.project(point)
                for j in range(steps):
                    walk = ceil(j / 2) * (0.484 if j % 2 else -0.484)
                    q = line.interpolate((start + walk) % line.length)
                    gap = point.distance(q)
                    if index not in along_road and gap > 6.25:
                        continue
                    if gap > span or gap + 0.42 * abs(walk) > score:
                        continue
                    if occupied(footprints, q, 0.417):
                        continue
                    if occupied(roads, q, min(0.644, distance - 0.037)) or occupied(
                        built, q, front
                    ):
                        continue
                    others = neighbours.query(
                        q, predicate="dwithin", distance=tree_space
                    )
                    if any(other != index for other in others):
                        continue
                    xy = (round(q.x, 3), round(q.y, 3))
                    c = tuple(round(v / 2) for v in xy)
                    if any(
                        dist(xy, p) < tree_space
                        for a in [-1, 0, 1]
                        for b in [-1, 0, 1]
                        for p in positions.get((c[0] + a, c[1] + b), ())
                    ):
                        continue
                    nearest, score = (xy, c), gap + 0.42 * abs(walk)
                    break
        if nearest is None:
            # The survey also contains newer podiums and inaccessible
            # internal courts. Retain the source record for later review.
            withheld.append(
                [
                    int(index),
                    point.x,
                    point.y,
                    "road clearance" if index in along_road else "covered plot",
                ]
            )
            skipped += 1
            continue
        xy, c = nearest
        positions.setdefault(c, []).append(xy)
        records.append([int(index), *original[index].tolist(), *xy])
    print(len(records), "reconciled", skipped, "without a clear verge")
    return records


def previous():
    path = root / "Model/verges.json.gz"
    if not path.exists():
        return {}
    with gzip.open(path, "rt") as f:
        return {j: (x, y, u, v) for j, x, y, u, v in json.load(f)}


def update(folder):
    held = []
    records = schedule(Path(folder), held)
    with gzip.GzipFile(root / "Model/raised.json.gz", "wb", mtime=0) as f:
        f.write(json.dumps(held, separators=(",", ":")).encode())
    path = root / "Model/verges.json.gz"
    with gzip.GzipFile(path, "wb", mtime=0) as f:
        f.write(json.dumps(records, separators=(",", ":")).encode())


if __name__ == "__main__":
    update(root / "Model/Outer")
