"""Fit street entrances to intact, previously generic walls.

Use main, public and staircase nodes from the district map's own snapshot.
Where a door isn't marked, a road-facing bay can be inferred if the
geometry and the street agree. The inferred list is explicitly separate.
"""

from pathlib import Path
from collections import Counter
from math import dist
import gzip
import json
import sys

import numpy as np
import shapely as sh

import district
import homes
from mesh import root


def mapped(path):
    from district_map import xy
    import osmium as osm

    filters = [("entrance", k) for k in ("yes", "main", "staircase", "shop")]
    source = osm.FileProcessor(str(path), osm.osm.NODE).with_filter(
        osm.filter.TagFilter(*filters)
    )
    return [(n.id, *xy(n.location), n.tags.get("entrance")) for n in source]


def plots(db):
    excluded, _ = district.limits()
    reserved = homes.addresses(db, excluded, district.MOTOR)
    excluded = excluded | district.fitted_plots()
    for rec in db["buildings"]:
        uid, rings, _, levels, kind, *_ = rec
        if uid in excluded:
            continue
        z, m, _, _, terrace, _ = district.envelope(rec)
        if (
            not (30 <= m <= 35 and 2.63 <= z < 54)
            or terrace
            or (uid in reserved and z < 15.4)
        ):
            continue
        code = district.profile(kind, levels, z)
        if code == 0 or (code >> 4) & 7 == 3 or (code < 144 and kind != "yes"):
            continue
        yield rec


def locate(ring, pt):
    """Find a wide wall whose usable middle contains the surveyed point."""
    u, v = pt
    best = None
    for j, (x, y) in enumerate(ring):
        a, b = ring[j - 1]
        dx, dy = x - a, y - b
        length = dist((a, b), (x, y))
        if length < 3.45:
            continue
        t = ((u - a) * dx + (v - b) * dy) / length
        error = abs((u - a) * dy - (v - b) * dx) / length
        if 0.84 < t < length - 0.84 and error <= 0.28:
            result = (error, j, t / length)
            if best is None or result < best:
                best = result
    return best


def fit(records, points, db):
    nodes = sh.STRtree(sh.points([(x, y) for _, x, y, _ in points]))
    roads = [r for r in db["roads"] if r[3] in district.MOTOR or r[3] == "pedestrian"]
    streets = sh.STRtree([sh.LineString(r[1]) for r in roads])
    shops = sh.STRtree(
        sh.points([(x, y) for kind, x, y, *_ in db["points"] if kind == "shop"])
    )
    rank = {"main": 0, "shop": 1, "yes": 2, "staircase": 3}
    for start in range(0, len(records), 10000):
        batch = records[start : start + 10000]
        walls = np.array([sh.Polygon(r[1][0]) for r in batch])
        tagged = set()
        hits = {}
        store = shops.query(walls, predicate="dwithin", distance=3.25)[0]
        rows, ids = nodes.query(sh.boundary(walls), predicate="dwithin", distance=0.28)
        for r, idx in zip(rows, ids):
            tagged.add(r)
            uid, x, y, kind = points[idx]
            match = locate(batch[r][1][0], (x, y))
            if match:
                err, j, f = match
                score = (rank[kind], err, uid, j, f, float(x), float(y))
                hits[r] = min(hits.get(r, score), score)
        for r, (_, _, uid, j, f, x, y) in sorted(hits.items()):
            yield [batch[r][0], int(j), round(f, 6), uid, x, y]
        candidates = np.ones(len(batch), dtype=bool)
        candidates[list(tagged)] = False
        candidates[store] = False
        index = np.flatnonzero(candidates)
        centres = sh.point_on_surface(walls[index])
        spots, links = streets.query_nearest(centres, max_distance=38)
        order = np.lexsort((links, spots))
        best = order[np.unique(spots[order], return_index=True)[1]]
        spots, links = spots[best], links[best]
        lines = sh.shortest_line(centres[spots], streets.geometries.take(links))
        landings = sh.get_coordinates(sh.get_point(lines, -1))
        for r, l, target in zip(index[spots], links, landings):
            row = batch[r]
            street = roads[l]
            # Unclassified walls need an explicit matching address.
            if row[-1] and street[4] != row[-1]:
                continue
            if row[4] == "yes" and not row[-1]:
                continue
            ring = row[1][0]
            j = homes.entrance(ring, tuple(target))
            if j < 0:
                continue
            a, b = ring[j - 1], ring[j]
            # Avoid treating a distant outer wall of a large plot as the front.
            length = dist(a, b)
            if length > 48:
                continue
            f = 0.5
            if length >= 5.5 and row[4] in (
                "house",
                "terrace",
                "residential",
                "semidetached_house",
            ):
                f = 0.21 if row[0] % 2 == 0 else 0.79
            yield [row[0], int(j), f, 0, street[0]]


def clear(entries, db):
    """Reject ambiguous nodes, shared party walls and blocked thresholds."""
    uses = Counter(r[3] for r in entries if r[3])
    houses = db["buildings"]
    look = {r[0]: r[1][0] for r in houses}
    footprints = sh.STRtree([sh.Polygon(r[1][0]) for r in houses])
    keep = []
    checks = []
    for row in entries:
        uid, j, f, point, *_ = row
        if point and uses[point] != 1:
            continue
        r = look[uid]
        a, b = r[j - 1], r[j]
        length = dist(a, b)
        u, v = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        # Reproduce the discrete mark at the end of this wall pair.
        d = round(126 * f) * length / 126
        if not (0.768 <= d <= length - 0.768):
            continue
        x, y = a[0] + u * d, a[1] + v * d
        side = 1 if sh.is_ccw(sh.LinearRing(r)) else -1
        # An outward rectangle the width of a door. This also checks
        # the return of the same building on an irregular plan.
        far = 0.87 if point else 1.61
        checks.append(
            [
                (x + i * u + j * v * side, y + i * v - j * u * side)
                for i, j in (
                    (-0.597, 0.045),
                    (0.597, 0.045),
                    (0.597, far),
                    (-0.597, far),
                )
            ]
        )
        keep.append(row)
    mask = np.ones(len(keep), dtype=bool)
    mask[footprints.query(sh.polygons(checks), predicate="intersects")[0]] = False
    return [item for item, ok in zip(keep, mask) if ok]


if __name__ == "__main__":
    db = district.data()
    points = mapped(Path(sys.argv[1]))
    print(len(points), "input nodes", flush=True)
    valid = list(plots(db))
    print(len(valid), "candidate buildings", flush=True)
    # A relation can supply multiple disconnected shells with the same
    # source ID. Exclude ambiguous assignments before joining by building.
    counts = Counter(r[0] for r in db["buildings"])
    print("duplicate ids", len([n for n, c in counts.items() if c > 1]))
    entries = sorted(fit([r for r in valid if counts[r[0]] == 1], points, db))
    entries = clear(entries, db)
    assert len(set(r[0] for r in entries)) == len(entries)
    print(
        len(entries),
        "street doors",
        Counter("mapped" if r[3] else "inferred" for r in entries),
    )
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "Model/entryways.json.gz"
    out.write_bytes(
        gzip.compress(json.dumps(entries, separators=(",", ":")).encode(), mtime=0)
    )
