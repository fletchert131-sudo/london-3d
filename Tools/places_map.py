"""Recreate the small street and garden point layer from the same London extract as royal.json."""

import json
import sys
from pathlib import Path

import osmium as o


def points(path):
    reader = o.FileProcessor(str(path), o.osm.NODE)
    reader.with_filter(o.filter.KeyFilter("natural", "amenity", "shop", "highway"))
    out = {k: [] for k in ("trees", "benches", "crossings", "shops", "stops", "posts", "cycles", "shelters")}
    for p in reader:
        if not p.location.valid():
            continue
        x = round((p.location.lon + 0.0845) * 69420, 2)
        y = round((p.location.lat - 51.50995) * 111260, 2)
        if not (-7488 < x < -2770 and -1848 < y < 1707):
            continue
        a = p.tags
        if x > -3570 and not (-1150 < y < -340):
            continue
        pos = [x, y]
        if a.get("natural") == "tree":
            out["trees"].append(pos)
        elif a.get("amenity") == "bench":
            out["benches"].append(pos)
        elif x <= -3570:
            if a.get("amenity") == "post_box":
                out["posts"].append(pos)
            elif a.get("amenity") == "bicycle_parking":
                out["cycles"].append(pos)
            elif a.get("highway") == "bus_stop":
                out["stops"].append(pos)
                if a.get("shelter") == "yes":
                    out["shelters"].append(pos)
            elif a.get("highway") == "crossing":
                kind = a.get("crossing")
                if (
                    kind == "traffic_signals"
                    or kind in ("marked", "uncontrolled", "zebra")
                    and (kind == "zebra" or a.get("crossing:markings") == "zebra")
                ):
                    out["crossings"].append(pos + [int(kind == "traffic_signals")])
            elif (a.get("shop") or a.get("amenity") in ("cafe", "pub", "restaurant")) and a.get("name"):
                out["shops"].append(pos + [a["name"]])
    return out


if __name__ == "__main__":
    features = points(sys.argv[1])
    result = {
        "source": "OpenStreetMap contributors · Greater London · 28 December 2026 · ODbL 1.0",
        **features,
    }
    path = Path(__file__).resolve().parents[1] / "Model/places.json"
    path.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print({k: len(v) for k, v in features.items()})
