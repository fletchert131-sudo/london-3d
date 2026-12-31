"""Additional mapped habitat, club grounds and ornamental planting."""

import json
import sys

import osmium as osm
import shapely as sh
from district_map import REGION, inside, rings, root, xy


def extract(path):
    sh.prepare(REGION)
    land = []
    keys = ("landuse", "natural", "landcover", "leisure", "golf")
    stream = (
        osm.FileProcessor(str(path))
        .with_areas(osm.filter.KeyFilter(*keys))
        .with_filter(osm.filter.EntityFilter(osm.osm.AREA))
        .with_filter(osm.filter.KeyFilter(*keys))
    )
    for a in stream:
        t = a.tags
        tag = next(
            (
                t.get(k)
                for k in keys
                if t.get(k)
                in (
                    "scrub",
                    "wood",
                    "forest",
                    "trees",
                    "orchard",
                    "golf_course",
                    "nature_reserve",
                    "village_green",
                    "allotments",
                    "cemetery",
                    "grassland",
                    "meadow",
                    "fairway",
                    "green",
                    "bunker",
                    "heath",
                    "common",
                    "grass",
                    "recreation_ground",
                    "sand",
                    "wetland",
                    "garden",
                    "park",
                    "sports_centre",
                    "residential",
                )
            ),
            None,
        )
        if not tag:
            continue
        for r in a.outer_rings():
            if not r or not inside(r[0].location):
                continue
            g = sh.Polygon(
                [xy(n.location) for n in r],
                [[xy(n.location) for n in q] for q in a.inner_rings(r)],
            )
            if not REGION.intersects(g):
                continue
            for p in sh.get_parts(g.buffer(0).intersection(REGION)):
                if p.geom_type != "Polygon" or p.area < 125:
                    continue
                if tag == "sports_centre" and p.area < 12500:
                    continue
                land.append(
                    [a.orig_id(), rings(p.simplify(0.44)), tag, t.get("name", "")]
                )
    return land


if __name__ == "__main__":
    q = extract(sys.argv[1])
    print(len(q), "garden records")
    (root / "Model/grounds.json").write_text(
        json.dumps(q, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
