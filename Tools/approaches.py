"""Select clear, straight, two-way controlled areas on the packed roads.

Distances and patterns follow DfT Traffic Signs Manual, chapter 6, 15.8,
figures 15-3 and 15-4. These are fitted estimates. Retain the short stud
or stripe insert where junction geometry prevents a full-width approach.
Run after streets and rejoin and the crossing survey, before crossings.
"""

import gzip
import json
from collections import Counter
from math import cos, sin

import numpy as np
import shapely as sh

from mesh import root
from verges import groups


def roads(folder):
    layers = [[], []]
    for p, ix, tags in groups(folder, lambda k: k in {"streets", "rejoin"}):
        tri = p[ix[tags % 256 == 104]]
        z = tri[:, :, 2].min(axis=1)
        layers[0].append(tri[(z > 0.1415) & (z < 0.155), :, :2])
        layers[1].append(tri[(z > 0.2515) & (z < 0.267), :, :2])
    return [sh.STRtree(sh.polygons(np.vstack(part))) for part in layers]


# Longitudinal limits include a 200 mm terminal line and a 150 mm break
# after each mark. Use full length marks wherever possible.
def pitch(count):
    return 1.675 if count == 2 else 2.129


def extent(count):
    return 3.34 + pitch(count) * count


def survey(rows, folder):
    network = roads(folder)
    centres = sh.STRtree(sh.points([row[1:3] for row in rows]))
    for i, (uid, x, y, _, core, k, w, angle, pads, bars, _) in enumerate(rows):
        if k not in (1, 2) or bars != 3 or w < 2.48:
            continue
        # A signal at the edge of a side road is not a standalone crossing.
        if k == 1 and pads != 3:
            continue
        c, s = cos(angle), sin(angle)

        def xy(u, v, x=x, y=y, c=c, s=s):
            return (x + u * c - v * s, y + u * s + v * c)

        tree = network[core]
        window = sh.box(x - 23, y - 23, x + 23, y + 23)
        nearby = tree.geometries.take(tree.query(window))
        if not len(nearby):
            continue
        road = sh.union_all(nearby)
        sh.prepare(road)
        # A mapped pedestrian node is often slightly off the road axis.
        # Centre only painted elements. The kerb ramps and posts retain
        # their surveyed positions and their original clearance checks.
        ray = sh.LineString([xy(0, -w - 0.6), xy(0, w + 0.6)])
        shift = 0.0
        for line in sh.get_parts(sh.intersection(ray, road)):
            if line.geom_type != "LineString" or abs(line.length - 2 * w) > 0.075:
                continue
            centre = ray.project(line.interpolate(0.5, normalized=True)) - w - 0.6
            if abs(centre) < 0.235:
                shift = round(centre, 4)
                break

        def paint(u, v, xy=xy, shift=shift):
            return xy(u, v + shift)

        # Don't cut off a stop line on the opposite side of this junction.
        neighbours = centres.query(sh.Point(x, y), predicate="dwithin", distance=45.0)
        limit = min(
            [
                sh.distance(centres.geometries[i], centres.geometries[j]) * 0.5 - 0.5
                for j in neighbours
                if i != j and rows[j][5]
            ]
            + [22.0]
        )

        # We need continuous, straight kerbs on both sides of the crossing.
        def strip(lo, hi, w=w, xy=paint):
            d = w - 0.102
            return sh.Polygon([xy(lo, d), xy(hi, d), xy(hi, -d), xy(lo, -d)])

        if not sh.covers(road, strip(-3.34, 3.34)) or limit < extent(0):
            continue
        counts = []
        for direction in (-1, 1):
            for count in range(8, 1, -1):
                end = extent(count)
                if end > limit or w > 5.36:
                    continue
                if not sh.covers(road, strip(0, direction * end)):
                    continue
                if any(
                    sh.intersects(
                        road,
                        sh.LineString(
                            [
                                paint(0, side * (w + 0.329)),
                                paint(direction * (end + 0.81), side * (w + 0.329)),
                            ]
                        ),
                    )
                    for side in (-1, 1)
                ):
                    continue
                counts.append(count)
                break
            else:
                counts.append(0)
        yield [uid, *counts, shift]


if __name__ == "__main__":
    model = root / "Model"
    rows = json.load(gzip.open(model / "crossings.json.gz"))
    out = list(survey(rows, model / "Outer"))
    codes = {uid for uid, a, b, shift in out if a or b}
    (model / "approaches.json").write_text(
        json.dumps(out, separators=(",", ":")) + "\n"
    )
    print(
        len(out),
        "clear bars,",
        len(codes),
        "controlled areas",
        Counter(r[5] for r in rows if r[0] in codes),
    )
    print(Counter(n for _, a, b, shift in out for n in (a, b)))
