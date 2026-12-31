"""Rejoin the old survey extents with streets on the atlas centre lines.

The original street layers meet at different heights. Keep the joints
above legacy paving. The two end sections of each ribbon retain their
cross-road edges so Street.metal can recover the local bearing and width.
"""

import gzip
import json
from collections import Counter
from functools import lru_cache
from itertools import pairwise
from math import atan2, cos, pi, sin, tau

import churchcourt
import district
import mesh
import shapely as sh
from fulham import Frame
from stockedge import elevation

# Match the original overpass to Scarsdale Place. The hotel supplies the
# missing 15.5 m undercroft through the conference wing.
DRIVES = {33202305, 673482585, 10235429}
CABLE = 226429029
CYCLE = 630093164
ASPHALT = 0.2557
EDGE = 0.305
WALK = 0.296
TRACK = 0.272
SERVICE = 0.251
OBSTACLES = {33202299, 33202307}


@lru_cache(None)
def register():
    with gzip.open(mesh.root / "Model/infill.json.gz", "rt") as f:
        db = json.load(f)
    # Carry both sides of the Cromwell Road median across the boundary.
    # Complete the bend into Commercial St and two links on the Embankment.
    join = {
        58523667,
        400909508,
        624681923,
        650975474,
        691832449,
        821523181,
        827537931,
        1245587677,
        1527223828,
        1527223829,
        1527223830,
        1527223831,
        1527223835,
    }
    more = [r for r in db["near"] if r[0] in join]
    assert len(more) == len(join)
    db["roads"].extend(more)
    db["roads"].append(churchcourt.court())
    db["near"] = [r for r in db["near"] if r[0] not in join]
    return db


def polygon(rec):
    return sh.set_precision(mesh.poly(rec[1]).buffer(0), 0.001)


def fill(geom, h, m, k):
    # Submillimetre slivers have no stable representation in metre coordinates.
    district.fill(sh.set_precision(geom, 0.001), h, m, k)


def bearing(a, b):
    return round((atan2(b[1] - a[1], b[0] - a[0]) % pi) * 1800 / pi) % 1800


def approaches():
    db = register()
    nodes = Counter()
    for _, r, w, k, *_ in db["roads"] + db["near"]:
        if k in district.MOTOR or k == "service":
            nodes.update([tuple(r[0]), tuple(r[-1])])
    masks = [
        churchcourt.span(a) if a[0] == churchcourt.PLOT else polygon(a)
        for _, a in db["plots"]
    ]
    masks.extend(polygon(a) for a in db["mapped"] if a[0] not in OBSTACLES)
    walls = sh.STRtree(masks)
    return nodes, walls


def width(row, line, walls):
    uid, _, w, k, *_ = row
    if uid == CABLE:
        return 1.884
    if uid in DRIVES:
        return w
    ids = walls.query(line, predicate="dwithin", distance=w + 0.18)
    limit = min([line.distance(walls.geometries[i]) for i in ids] + [w + 0.18])
    # In the narrow mews do not paint a centre line through a doorway.
    return min(w, max(1.12 if k == "service" else 1.26, limit - 0.115))


def surfaced(row, nodes, walls):
    uid, r, _, k, name, lanes, _, one = row
    line = sh.LineString(r)
    w = width(row, line, walls)
    major = k in district.MAIN
    paved = 1.98 if major else 1.41
    level = (
        3
        if k in ("trunk", "primary")
        else 2
        if major
        else 1
        if k == "unclassified"
        else 0
    )
    style = 0
    if major:
        style = min(4, lanes or (1 if one or w < 2.8 else 2))
        if k == "trunk":
            style += 5
    elif w >= 3.8:
        style = 5
    normals = [district.normal(a, b) for a, b in pairwise(r)]
    joins = [
        normals[0],
        *[district.join(a, b) for a, b in pairwise(normals)],
        normals[-1],
    ]
    segments = []
    all_paving = []
    for j, (a, b) in enumerate(pairwise(r)):
        nx, ny = normals[j]
        if nx * nx + ny * ny < 0.7:
            continue
        start, last = j == 0, j == len(r) - 2
        pad = 0.15 if uid in DRIVES else min(0.72 * w, 1.65)
        # An overlapping stub is enough to seal the joint to an existing lane.
        pa = pad if start else 0
        pb = pad if last else 0
        left, right = joins[j : j + 2]

        def point(p, n, sign, extension, nx=nx, ny=ny):
            return p[0] + sign * w * n[0] + ny * extension, p[1] + sign * w * n[
                1
            ] - nx * extension

        A, B = point(a, left, -1, -pa), point(a, left, 1, -pa)
        C, D = point(b, right, 1, pb), point(b, right, -1, pb)
        surface = sh.Polygon((A, B, C, D)).buffer(0)
        if surface.area < 0.05:
            continue
        obstacles = walls.query(surface, predicate="intersects")
        if len(obstacles):
            surface = surface.difference(
                sh.union_all(walls.geometries[obstacles]).buffer(0.035)
            )
        if uid in (10578679, 113746557):
            # Narrow both mouths to the surveyed opening before the piers.
            surface = surface.difference(churchcourt.shoulders())
            obstacles = [True]
        segments.append(surface)
        theta = bearing(a, b)
        key = 61000 + round(theta / 5)
        if uid in (churchcourt.WAY, 113746557):
            fill(surface, 0.2536 if uid == churchcourt.WAY else 0.2533, 104, key + 2222)
            continue
        if k == "service":
            # Drives through terraced blocks use the same stone joints as the forecourt.
            z = 0.139 if uid in DRIVES else SERVICE
            fill(surface, z, 104, key)
            continue
        all_paving.append((sh.LineString((A, D)).buffer(paved + 0.2, quad_segs=2), key))
        all_paving.append((sh.LineString((B, C)).buffer(paved + 0.2, quad_segs=2), key))
        first = start and nodes[tuple(a)] >= 3
        final = last and nodes[tuple(b)] >= 3
        paint = 21000 + theta + 1800 * style + 18000 * (first or final)
        z = ASPHALT + 0.0017 * level
        if first != final and style:
            q = theta * pi / 1800
            forward = ny * cos(q) - nx * sin(q) > 0
            z += 0.00018 if forward == first else 0.00044
        if len(obstacles):
            # Irregular caps must not be treated as full transverse edges.
            fill(surface, z, 104, key)
        else:
            mesh.tri((*A, z), (*B, z), (*C, z), 104, paint)
            mesh.tri((*C, z), (*D, z), (*A, z), 104, paint)
    return sh.union_all(segments, grid_size=0.001), all_paving


def axis(line, q, k=60979):
    a = line.interpolate(max(0, q - 0.08)).coords[0]
    b = line.interpolate(min(line.length, q + 0.08)).coords[0]
    return Frame(*line.interpolate(q).coords[0], atan2(b[1] - a[1], b[0] - a[0]), k)


def emblem(f):
    # A two-way cycle marking, facing the approaching rider on each side.
    for x in (-0.375, 0.375):
        for j in range(12):
            q = tau * j / 12
            f.flat(x + 0.178 * cos(q), 0.178 * sin(q), TRACK + 0.009, 0.036, 0.036, 107)
            a, b = q, q + tau / 12
            f.plate(
                *[
                    (x + rad * cos(t), rad * sin(t), TRACK + 0.009)
                    for t, rad in ((a, 0.194), (b, 0.194), (b, 0.159), (a, 0.159))
                ],
                107,
            )
    for a, b in [
        ((-0.375, 0), (-0.11, -0.17)),
        ((-0.375, 0), (0.001, 0.02)),
        ((-0.11, -0.17), (0.001, 0.02)),
        ((0.001, 0.02), (0.24, -0.18)),
        ((0.24, -0.18), (0.375, 0)),
        ((-0.11, -0.17), (0.24, -0.18)),
        ((0.24, -0.18), (0.195, -0.29)),
        ((0.18, -0.29), (0.319, -0.29)),
        ((-0.175, -0.19), (-0.051, -0.19)),
    ]:
        g, w = elevation(f.p(*a, 0)[:2], f.p(*b, 0)[:2], f.k)
        g.flat(w * 0.5, 0, TRACK + 0.01, w, 0.038, 107)


def cycle_track(db, road):
    row = next(r for r in db["tracks"] if r[0] == CYCLE)
    line = sh.LineString(row[1])
    # Cable Street is one-way beside a segregated two-way track. Keep its
    # smaller junctions open and replace the kerb with crossing studs there.
    track = line.buffer(1.3, join_style="mitre", cap_style="flat")
    fill(track, TRACK, 104, 60979)
    junctions = []
    for x, y in (r[1:3] for r in db["points"] if r[0] == "crossing"):
        p = sh.Point(x, y)
        if line.distance(p) < 0.7:
            # The viaduct passages on Leman and Back Church Lane take
            # full-width vehicles. A dropped return is needed on both sides.
            radius = 3.85 if x < 1108 else 3.65 if abs(x - 1225.02) < 0.02 else 2.02
            junctions.append(p.buffer(radius))
    gaps = sh.union_all(junctions)
    side = (
        track.buffer(0.195, join_style="mitre")
        .difference(track.union(gaps))
        .difference(road)
    )
    fill(side, EDGE + 0.004, 106, 60978)
    for i in range(1, int(line.length / 2.65)):
        pos = i * 2.65
        f = axis(line, pos)
        f.flat(0, 0, TRACK + 0.008, 1.04, 0.063, 107)
        for sign in (-1, 1):
            if gaps.contains(line.interpolate(pos)):
                for t in (-0.75, 0, 0.75):
                    f.flat(t, sign * 1.204, TRACK + 0.009, 0.306, 0.126, 107)
            else:
                f.flat(0, sign * 1.23, TRACK + 0.008, 2.657, 0.051, 107)
            if i % 15 == 6:
                emblem(f.at(0, sign * 0.633, pi if sign > 0 else 0))
    return track


def run():
    db = register()
    nodes, walls = approaches()
    lanes = []
    paving = []
    for row in db["roads"]:
        surface, edge = surfaced(row, nodes, walls)
        lanes.append(surface)
        paving.extend(edge)
    asphalt = sh.union_all(lanes, grid_size=0.001)
    # Clip the pavement and kerbs on the return at every junction instead of
    # letting each separate carriageway terminate in its own transverse kerb.
    near = [
        sh.LineString(p).buffer(w + 0.04, cap_style="flat", join_style="mitre")
        for _, p, w, k, *_ in db["near"]
        if k in district.MOTOR or k == "service"
    ]
    # A dropped return across the mouth of Back Church Lane. The
    # viaduct approach carries the low surface under the track.
    near.append(
        sh.Polygon(
            [(1221.89, 111.38), (1228.12, 111.74), (1228.15, 114.57), (1221.89, 113.46)]
        )
    )
    track = cycle_track(db, asphalt)
    occupied = sh.union_all([asphalt, track, *near], grid_size=0.001)
    surface = sh.union_all([g for g, k in paving], grid_size=0.001)
    rim = surface.intersection(asphalt.buffer(0.228, quad_segs=3))
    notches = []
    for tag, x, y, detail, _ in db["points"]:
        if tag == "crossing" and asphalt.distance(sh.Point(x, y)) < 1.2:
            notches.append(sh.Point(x, y).buffer(1.21, quad_segs=4))
    obstacles = sh.union_all(
        walls.geometries[walls.query(surface, predicate="intersects")], grid_size=0.001
    )
    allowed = surface.difference(occupied).difference(obstacles)
    fill(allowed.intersection(rim).difference(sh.union_all(notches)), EDGE, 106, 60977)
    directions = sh.STRtree([a for a, k in paving])
    sent = []
    for i, (g, key) in enumerate(paving):
        ids = directions.query(g, predicate="intersects")
        previous = directions.geometries[ids[ids < i]]
        strip = (
            g.difference(sh.union_all(previous, grid_size=0.001), grid_size=0.001)
            if len(previous)
            else g
        )
        if strip.is_empty:
            continue
        sent.append((strip, key))
    paving_index = sh.STRtree([a for a, k in sent])
    for piece in mesh.pieces(allowed):
        for i in paving_index.query(piece, predicate="intersects"):
            strip, key = sent[i]
            fill(piece.intersection(strip, grid_size=0.001), WALK, 105, key)
    print(
        "Survey repairs",
        len(lanes),
        "roads",
        round(asphalt.area, 1),
        "m² running surface",
        round(allowed.area, 1),
        "m² kerbs and paving",
    )
