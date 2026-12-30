"""Match signed lane movements to the existing western street polylines."""

import json
import sys
from pathlib import Path

import osmium
import shapely as sh
from horizon import xy
from royal_map import extent, widths

root = Path(__file__).resolve().parents[1]


def directions(source):
    tile = json.loads((root / "Model/royal.json").read_bytes())
    segments = {
        (name, w, tuple(map(tuple, coords))) for name, w, coords in tile["roads"] if w >= 3.15 and name
    }
    rows = []
    ways = (
        osmium.FileProcessor(str(source))
        .with_locations()
        .with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
        .with_filter(
            osmium.filter.KeyFilter("turn:lanes", "turn:lanes:forward", "turn:lanes:backward", "lanes")
        )
    )
    for way in ways:
        t = way.tags
        width = widths.get(t.get("highway", "").replace("_link", ""), 0)
        name = t.get("name")
        if width < 3.15 or not name or t.get("tunnel") or t.get("layer", "").startswith("-"):
            continue
        coords = xy([(a.lon, a.lat) for a in way.nodes if a.location.valid()])
        if len(coords) < 2 or not extent.intersects(sh.LineString(coords)):
            continue
        one = t.get("oneway") in ("yes", "1", "true")
        if t.get("oneway") == "-1":
            continue
        for line in sh.get_parts(sh.LineString(coords).intersection(extent)):
            if line.geom_type != "LineString" or line.length < 9:
                continue
            path = tuple(line.simplify(0.43).coords)
            if (name, width, path) not in segments:
                continue
            fwd = t.get("turn:lanes:forward", t.get("turn:lanes", "") if one else "")
            rev = "" if one else t.get("turn:lanes:backward", "")
            n = t.get("lanes", "")
            if not (n.isdigit() and 1 <= int(n) <= 6):
                continue
            rows.append([way.id, name, width, path[0], path[-1], one, int(n), fwd, rev])
    return json.loads(json.dumps(dict(source=tile["source"], lanes=rows)))


if __name__ == "__main__":
    result = directions(sys.argv[1])
    (root / "Model/directions.json").write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
    print("Matched", len(result["lanes"]), "western road segments")
