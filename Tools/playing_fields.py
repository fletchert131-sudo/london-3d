"""Tennis courts, fields, tracks, public landmarks and pitches within the new area."""

import json
import sys

import osmium as osm
import shapely as sh
from district_map import REGION, inside, rings, root, xy


def read(path):
    pitches = []
    stream = (
        osm.FileProcessor(str(path))
        .with_locations()
        .with_filter(osm.filter.EntityFilter(osm.osm.WAY))
        .with_filter(
            osm.filter.KeyFilter(
                "sport", "leisure", "bridge:structure", "bridge:name", "man_made"
            )
        )
    )
    sh.prepare(REGION)
    for w in stream:
        t = w.tags
        if (
            len(w.nodes) < 4
            or w.nodes[0].ref != w.nodes[-1].ref
            or not inside(w.nodes[0].location)
        ):
            continue
        k = t.get("sport")
        if (
            t.get("leisure")
            not in ("pitch", "track", "swimming_pool", "stadium", "sports_centre")
            and t.get("man_made") != "bridge"
        ):
            continue
        p = sh.Polygon([xy(n.location) for n in w.nodes])
        if not p.is_valid or not REGION.contains(p) or p.area < 45:
            continue
        pitches.append(
            [
                w.id,
                rings(p.simplify(0.18)),
                t.get("leisure", "bridge"),
                k,
                t.get("surface", ""),
                t.get("name", ""),
            ]
        )
    return pitches


if __name__ == "__main__":
    fields = read(sys.argv[1])
    print("Outdoor features", len(fields))
    (root / "Model/fields.json").write_text(
        json.dumps(fields, separators=(",", ":"), ensure_ascii=False) + "\n"
    )
