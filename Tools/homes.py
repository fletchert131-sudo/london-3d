"""Fit residential openings to the actual wall quads without adding geometry."""

from math import hypot

import numpy as np
import shapely as sh

FIRST = 49204
LAST = FIRST + 400
# Material 33 also serves unrelated buildings. The 200 identifiers between
# LAST and ROW are occupied by other structures in the original city.
ROW = FIRST + 600
ROW_END = ROW + 200
MIN_ROW = 30.0
WALL = 33
HOMES = {
    "house",
    "detached",
    "semidetached_house",
    "bungalow",
    "residential",
    "terrace",
}


def addresses(db, exclude, motor):
    """Assign at most one street side. Leave mixed/shop plots to the retail system."""
    shops = sh.STRtree(
        sh.points([(x, y) for k, x, y, *_ in db["points"] if k == "shop"])
    )
    paths = [r for r in db["roads"] if r[3] in motor or r[3] == "pedestrian"]
    roads = sh.STRtree([sh.LineString(r[1]) for r in paths])
    rows = [
        r
        for r in db["buildings"]
        if r[4] in HOMES
        and not r[5]
        and r[0] not in exclude
        and r[6]
        in (
            "",
            "brick",
            "brickwork",
            "stone",
            "sandstone",
            "limestone",
            "plaster",
            "stucco",
        )
    ]
    result = {}
    for start in range(0, len(rows), 12000):
        batch = rows[start : start + 12000]
        plots = np.array([sh.Polygon(r[1][0]) for r in batch])
        retail = np.zeros(len(batch), dtype=bool)
        retail[shops.query(plots, predicate="dwithin", distance=3.25)[0]] = True
        ids = np.flatnonzero(~retail)
        centres = sh.point_on_surface(plots[ids])
        # Stable at intersections even if STRtree changes its traversal order.
        points, links = roads.query_nearest(centres, max_distance=40)
        order = np.lexsort((links, points))
        chosen = order[np.unique(points[order], return_index=True)[1]]
        point, link = points[chosen], links[chosen]
        lines = sh.shortest_line(centres[point], roads.geometries[link])
        positions = sh.get_coordinates(sh.get_point(lines, -1))
        for j in ids:
            result[batch[j][0]] = None
        for j, road, (x, y) in zip(ids[point], link, positions):
            row = batch[j]
            if row[-1] and paths[road][4] and paths[road][4] != row[-1]:
                continue
            result[row[0]] = (float(x), float(y))
    return result


def entrance(f, target):
    """Return the wall ending at vertex j, or -1 for no convincing frontage."""
    if not target:
        return -1
    x, y = target
    winding = sum(f[j - 1][0] * b[1] - b[0] * f[j - 1][1] for j, b in enumerate(f))
    best, index = 40.0, -1
    for j, (u, v) in enumerate(f):
        a, b = f[j - 1]
        dx, dy = u - a, v - b
        w = hypot(dx, dy)
        if w < 3.5:
            continue
        along = (dx * (x - a) + dy * (y - b)) / w
        depth = (dy * (x - a) - dx * (y - b)) / w * (1 if winding > 0 else -1)
        offset = abs(along - w * 0.5)
        score = depth + 0.84 * offset
        if (
            1.9 < depth < 32
            and offset < min(0.72 * depth + 0.6, 0.5 * w + 1.0)
            and score < best
        ):
            index, best = j, score
    return index


def finish(row, z, material, key):
    # 4 finishes x 5 storey counts x 10 seeds x street/back. Alternate
    # door colours within a street. The two 200-key banks share the same palette.
    _, _, _, levels, _, _, mat, _, _ = row
    floors = max(
        1, min(5, round(levels if levels and z / levels >= 2.62 else z / 3.12))
    )
    if material in (31, 32):
        palette = 2
    elif mat in ("brick", "brickwork"):
        palette = key % 2
    else:
        palette = (0, 1, 1, 0, 1, 3, 1)[key % 7]
    return FIRST + (palette * 5 + floors - 1) * 10 + key % 10


def walls(f, z, seed, front, quad, terrace=False):
    for j, b in enumerate(f):
        a = f[j - 1]
        ident = seed
        if j == front:
            # Long front elevations on a mapped terrace can span many doors.
            # Rear walls, single houses and gardens keep their existing tags.
            grouped = terrace and hypot(b[0] - a[0], b[1] - a[1]) >= MIN_ROW
            ident += ROW - FIRST if grouped else 200
        quad((*a, -0.05), (*b, -0.05), (*b, z), (*a, z), WALL, ident)
