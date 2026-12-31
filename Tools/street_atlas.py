"""Compact north-up map, in the same east/north coordinates as the pilot.

Recreate from the same Greater London extract as districts.json.gz. Rings and
lines are quantised to half metres. The map and pilot share the same origin.
"""

import gzip
import json
import math
import sys
from collections import defaultdict
from struct import pack

import district_map
import shapely as sh
from mesh import root


def inner(pbf):
    old = district_map.REGION
    try:
        district_map.REGION = district_map.INNER
        return district_map.extract(pbf)
    finally:
        district_map.REGION = old


def build(centre, dest):
    with gzip.open(root / "Model/districts.json.gz", "rt") as f:
        outer = json.load(f)
    groups = defaultdict(bytearray)
    count = defaultdict(int)
    names = defaultdict(list)
    text = []

    def put(k, line):
        coords = []
        for x, y in line:
            a = (round(x * 2), round(y * 2))
            if not coords or a != coords[-1]:
                coords.append(a)
        if len(coords) < 2:
            return
        if k <= 5 and len(coords) < 3:
            return
        assert len(coords) < 65536
        xs, ys = zip(*coords)
        groups[k].extend(
            pack("<hhhhH", min(xs), min(ys), max(xs), max(ys), len(coords))
        )
        groups[k].extend(
            pack("<" + "hh" * len(coords), *(v for pt in coords for v in pt))
        )
        count[k] += 1

    for full in (outer, centre):
        for kind, index in [("parks", 0), ("water", 1), ("buildings", 2), ("piers", 5)]:
            for record in full[kind]:
                rings = record[1]
                if not rings:
                    continue
                loop = rings[0]
                if len(loop) < 3:
                    continue
                area = (
                    abs(
                        sum(
                            x * b - y * a
                            for (x, y), (a, b) in zip(loop, loop[1:] + loop[:1])
                        )
                    )
                    / 2
                )
                if kind == "buildings":
                    layer = 2 if area > 2400 else 3 if area > 340 else 4
                else:
                    layer = index
                for part in rings:
                    put(layer, part)
                if (
                    kind == "parks"
                    and area > 23000
                    and record[3]
                    and len(record[3]) < 37
                ):
                    q = sh.Polygon(loop).representative_point()
                    text.append(
                        (
                            0,
                            round(q.x),
                            round(q.y),
                            0,
                            round(math.sqrt(area)),
                            record[3],
                        )
                    )
        for _, line, bridge in full["rails"]:
            put(6, line)
        for _, line, _, kind, name, _, bridge, _ in full["roads"]:
            if kind in ("motorway", "trunk", "primary"):
                k = 11
            elif kind == "secondary":
                k = 10
            elif kind == "tertiary":
                k = 9
            elif kind in ("residential", "living_street", "unclassified", "pedestrian"):
                k = 8
            elif kind in (
                "footway",
                "path",
                "steps",
                "cycleway",
                "service",
                "bridleway",
                "track",
            ):
                k = 7
            else:
                continue
            put(k, line)
            if k >= 8 and name and len(name) < 40:
                names[k, name].append(line)
    for (k, name), road in sorted(
        names.items(), key=lambda item: (-item[0][0], item[0][1])
    ):
        merged = sh.line_merge(sh.MultiLineString(road))
        for segment in sh.get_parts(merged):
            n = segment.length
            if n < 36:
                continue
            sections = math.ceil(n / 640)
            for i in range(sections):
                mid = n * (i + 0.5) / sections
                step = min(120, n / sections * 0.48)
                a = segment.interpolate(mid - step)
                b = segment.interpolate(mid + step)
                p = segment.interpolate(mid)
                if a.distance(b) < step * 1.8:
                    continue
                angle = math.degrees(math.atan2(a.y - b.y, b.x - a.x))
                angle = (angle + 90) % 180 - 90
                text.append(
                    (k, round(p.x), round(p.y), round(angle), round(n / sections), name)
                )
    with open(dest, "wb") as f:
        f.write(b"LMA1")
        for k in range(12):
            f.write(pack("<II", count[k], len(groups[k])))
            f.write(groups[k])
        f.write(
            json.dumps(
                sorted(text, key=lambda row: -row[4]),
                separators=(",", ":"),
                ensure_ascii=False,
            ).encode()
        )
    print(
        "Map paths by layer",
        sorted(count.items()),
        "labels",
        len(text),
        "bytes",
        dest.stat().st_size,
    )


if __name__ == "__main__":
    build(inner(sys.argv[1]), root / "Model/atlas.bin")
