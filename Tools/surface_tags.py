"""Footway and minor street finishes from the same OSM extract as district_map.

Only restore short links if the model already contains both ends of the same
kind of way. Never infer a crossing by snapping to a nearby coordinate.
"""

import gzip
import json
import sys
from collections import Counter, defaultdict
from math import dist

import osmium as osm
from district_map import REGION, WIDTH, xy
from horizon import number, root

FINISHES = (
    ("asphalt",),
    ("paving_stones", "paving_stones:30", "paving_stones:20"),
    ("sett", "cobblestone", "unhewn_cobblestone", "cobblestone:flattened"),
    ("concrete", "concrete:plates", "concrete:lanes"),
    ("fine_gravel", "compacted", "gravel", "pebblestone"),
    ("dirt", "ground", "earth", "mud", "sand", "unpaved"),
    ("grass", "grass_paver"),
    ("wood", "wooden"),
)
TAGS = {name: i + 1 for i, names in enumerate(FINISHES) for name in names}
WALK = {"footway", "cycleway", "path"}
MINOR = {"residential", "unclassified", "living_street"}
NETWORK = WALK | MINOR | {"steps", "service", "track", "pedestrian", "bridleway"}
file = root / "Model/footways.json.gz"


def extract(path, rows):
    ids = {row[0] for row in rows}
    eligible = {row[0] for row in rows if row[3] in NETWORK}
    ends = defaultdict(set)
    for uid, p, w, k, *_ in rows:
        if k in WALK:
            ends[k].update([tuple(p[0]), tuple(p[-1])])
    surfaces = {}
    links = []
    stream = (
        osm.FileProcessor(str(path))
        .with_locations()
        .with_filter(osm.filter.EntityFilter(osm.osm.WAY))
        .with_filter(osm.filter.KeyFilter("highway"))
    )
    for way in stream:
        t = way.tags
        uid = way.id
        k = t.get("highway")
        if k not in NETWORK:
            continue
        surface = t.get("surface", "")
        if uid == 24688047 and surface == "aving_stones":
            # Truncated value on South Lambeth Road, continuing the flags of 1554766747.
            surface = "paving_stones"
        finish = TAGS.get(surface, 0)
        if uid in ids:
            if uid in eligible and finish:
                surfaces[uid] = finish
            continue
        if (
            k not in WALK
            or len(way.nodes) != 2
            or t.get("bridge", "no") != "no"
            or t.get("tunnel", "no") != "no"
            or t.get("layer", "0") != "0"
            or any(t.get(key) == "yes" for key in ("area", "indoor", "covered"))
        ):
            continue
        a, b = [tuple(xy(n.location)) for n in way.nodes]
        if a not in ends[k] or b not in ends[k] or not 0.4 <= dist(a, b) < 3.65:
            continue
        import shapely as sh

        if not REGION.covers(sh.LineString([a, b])):
            continue
        measured = number(t, "width")
        width = measured * 0.5 if 1.4 <= measured <= 21 else WIDTH[k]
        if width >= 2.5:
            continue
        links.append([uid, [list(a), list(b)], round(width, 2), k, finish])
    return [sorted([i, s] for i, s in surfaces.items()), sorted(links)]


def payload(table):
    data = json.dumps(table, separators=(",", ":")).encode()
    return gzip.compress(data, compresslevel=9, mtime=0)


def read():
    with gzip.open(file) as f:
        tags, links = json.load(f)
    return dict(tags), links


if __name__ == "__main__":
    from district import data

    table = extract(sys.argv[1], data()["roads"])
    if "--check" in sys.argv:
        tags, links = read()
        assert [sorted([i, s] for i, s in tags.items()), links] == table
    else:
        file.write_bytes(payload(table))
    print(len(table[0]), "surface tags", Counter(x[1] for x in table[0]))
    print(len(table[1]), "short connections", Counter(x[3] for x in table[1]))
