"""Locate mapped pedestrian crossings on rendered running surfaces.

Use the same 28 December Greater London snapshot as district_map. Only
points on a drawn centreline are eligible. Keep signed, studded, stripe
and unmarked treatments distinct. Inspect the packed pavements before
adding upright fittings. Coordinates are in the model's metre grid.
"""

from pathlib import Path
from math import atan2, cos, sin
import gzip
import json
import sys
from collections import Counter
import numpy as np
import shapely as sh
import district
import rejoin
import verges
from district_map import xy
from mesh import root


def extract(path):
    import osmium as osm

    locations = {
        (x, y)
        for key, x, y, *_ in district.data()["points"] + rejoin.register()["points"]
        if key == "crossing"
    }
    points = {}
    source = osm.FileProcessor(str(path), osm.osm.NODE).with_filter(
        osm.filter.TagFilter(("highway", "crossing"))
    )
    for node in source:
        p = tuple(xy(node.location))
        if p not in locations:
            continue
        t = node.tags
        points[p] = [
            node.id,
            *p,
            t.get("crossing", ""),
            t.get("crossing:markings", ""),
            t.get("crossing_ref", ""),
            t.get("tactile_paving", ""),
            t.get("button_operated", ""),
        ]
    assert set(points) == locations
    return sorted(points.values())


def kind(mode, paint, ref):
    if paint == "no" or mode in {"no", "unmarked"}:
        return 0
    if paint == "zebra" or ref == "zebra" or mode == "zebra":
        return 4 if ref == "informal_zebra" else 2
    if mode in {"traffic_signals", "pelican", "toucan"} or ref in {
        "pelican",
        "toucan",
        "puffin",
    }:
        return 1
    return 3 if paint == "dots" else 0


def choose(lookup):
    # Preserve the individually aligned pavement and signals at the Kiln.
    from kiln_road import SIGNAL_CROSSING

    _, mask = district.limits()
    seen = set()
    result = []
    for core, db in enumerate([district.data(), rejoin.register()]):
        rows = [r for r in db["roads"] if r[3] in district.MOTOR]
        tree = sh.STRtree([sh.LineString(r[1]) for r in rows])
        points = [(x, y) for k, x, y, *_ in db["points"] if k == "crossing"]
        near = tree.nearest(sh.points(points))
        if core:
            _, walls = rejoin.approaches()
        for pos, j in zip(points, near):
            x, y = pos
            if pos == SIGNAL_CROSSING or (not core and sh.contains_xy(mask, x, y)):
                continue
            cell = round(x / 3), round(y / 3)
            if cell in seen:
                continue
            g = tree.geometries[j]
            q = sh.Point(pos)
            if q.distance(g) > (0.032 if core else 0.31):
                continue
            row = rows[j]
            w = rejoin.width(row, g, walls) if core else row[2]
            if w < 1.83:
                continue
            uid, _, _, mode, paint, ref, tactile, button = lookup[pos]
            k = kind(mode, paint, ref)
            if not k and tactile not in ["yes", "partial"]:
                continue
            a = g.project(q)
            p = g.interpolate(max(0, a - 1.7))
            b = g.interpolate(min(g.length, a + 1.7))
            if p.distance(b) < 0.53:
                continue
            theta = atan2(b.y - p.y, b.x - p.x)
            seen.add(cell)
            result.append(
                [
                    uid,
                    x,
                    y,
                    int(row[0]),
                    core,
                    k,
                    round(w, 4),
                    round(theta, 7),
                    tactile,
                    row[7],
                ]
            )
    return result


def surfaces(folder):
    running = []
    edges = []
    for p, ix, t in verges.groups(folder, lambda k: k in {"streets", "rejoin"}):
        for m, dst in [(104, running), (105, edges)]:
            q = p[ix[t % 256 == m]]
            z = q[:, :, 2].min(axis=1)
            # Retain the pavement course rather than footpaths in open space.
            q = (
                q[z > 0.1415]
                if m == 104
                else q[(abs(z - 0.121) < 0.0002) | (abs(z - 0.296) < 0.0002)]
            )
            dst.append(q[:, :, :2])
    return tuple(sh.STRtree(sh.polygons(np.vstack(rows))) for rows in [running, edges])


def resolve(rows, folder):
    road, walk = surfaces(folder)
    tests = []
    samples = []
    beacons = []
    for i, (_, x, y, _, _, k, w, a, tactile, ow) in enumerate(rows):
        c, s = cos(a), sin(a)

        def point(r, t, x=x, y=y, c=c, s=s):
            return x + c * r - s * t, y + s * r + c * t

        for side in (-1, 1):
            # Do not paint over pavement at a splayed junction or a bend.
            tests.extend(
                [(i, side, 0, point(u, side * (w - 0.244))) for u in [-1.59, 0, 1.59]]
            )
            if k in (1, 2) and not ow:
                tests.extend(
                    [
                        (i, side, 1, point(-side * 2.89, side * v))
                        for v in [w - 0.271, w * 0.5, 0.11]
                    ]
                )
            if tactile not in ("no", "incorrect") and (k or tactile):
                samples.extend(
                    [
                        (i, side, point(u, side * (w + v)))
                        for v in (0.16, 0.77)
                        for u in (-1.29, 0, 1.29)
                    ]
                )
            if k == 2:
                beacons.append((i, side, point(-1.839 * side, side * (w + 0.577))))

    def covered(tree, items):
        ok = np.zeros(len(items), bool)
        ok[tree.query(sh.points([r[-1] for r in items]), predicate="intersects")[0]] = (
            True
        )
        return ok

    miss = set(
        (i, s, k) for (i, s, k, p), ok in zip(tests, covered(road, tests)) if not ok
    )
    pads = Counter(
        (i, s)
        for (i, s, p), a, b in zip(
            samples, covered(walk, samples), covered(road, samples)
        )
        if a and not b
    )
    print(len(rows), "on road", len(beacons), "candidate posts", flush=True)
    poles = []
    if beacons:
        # These tests read the packed triangles. Ignore the older crossing
        # posts when reproducing the same survey on the finished model.
        pts = sh.points([p for i, s, p in beacons])
        ok = covered(walk, beacons)
        for tree, gap in [
            (verges.surfaces(folder), 0.382),
            (sh.STRtree(sh.points(verges.trunks(folder))), 1.23),
        ]:
            ok[tree.query(pts, predicate="dwithin", distance=gap)[0]] = False
        # Neighbouring crossing nodes sometimes describe both halves of
        # the same small refuge. Keep just one post within its footprint.
        nearby = sh.STRtree(pts)
        i, j = nearby.query(pts, predicate="dwithin", distance=0.92)
        for earlier, later in zip(i[i < j], j[i < j]):
            if ok[earlier]:
                ok[later] = False
        for p, ix, t in verges.groups(
            folder, lambda k: k not in {"streets", "rejoin", "planting", "crossings"}
        ):
            tri = p[ix[(t >> 24) > 0]]
            if not len(tri):
                continue
            tri = tri[
                (tri[:, :, 2].min(axis=1) < 2.95) & (tri[:, :, 2].max(axis=1) > 0.26),
                :,
                :2,
            ]
            if not len(tri):
                continue
            low, high = tri.min(axis=1), tri.max(axis=1)
            i, _ = nearby.query(
                sh.points((low + high) * 0.5),
                predicate="dwithin",
                distance=0.72 + 0.5 * np.linalg.norm(high - low, axis=1),
            )
            if not len(i):
                continue
            faces = sh.convex_hull(sh.linestrings(tri[np.unique(i)]))
            ok[nearby.query(faces, predicate="dwithin", distance=0.673)[1]] = False
        poles = {(i, s) for (i, s, p), yes in zip(beacons, ok) if yes}
    for i, row in enumerate(rows):
        uid, x, y, way, core, k, w, a, tactile, ow = row
        pad = bar = post = 0
        if (i, 1, 0) in miss or (i, -1, 0) in miss:
            continue
        for bit, side in enumerate((-1, 1)):
            if pads[i, side] == 6:
                pad |= 1 << bit
            if (i, side, 1) not in miss and k in (1, 2) and not ow:
                bar |= 1 << bit
            if (i, side) in poles:
                post |= 1 << bit
        if not k and not pad:
            continue
        yield [uid, x, y, way, core, k, w, a, pad, bar, post]


def save(raw, folder, path):
    rows = choose({(x, y): r for r in raw for x, y in [r[1:3]]})
    final = sorted(resolve(rows, folder))
    print(
        len(final),
        "fitted",
        Counter(q[5] for q in final),
        "inner",
        sum(q[4] for q in final),
    )
    print(
        "pads, give way or stop bars, beacons",
        [sum(row[j].bit_count() for row in final) for j in (8, 9, 10)],
    )
    with gzip.GzipFile(str(path), "wb", mtime=0) as f:
        f.write(json.dumps(final, separators=(",", ":")).encode())


if __name__ == "__main__":
    save(
        extract(Path(sys.argv[1])),
        root / "Model/Outer",
        root / "Model/crossings.json.gz",
    )
