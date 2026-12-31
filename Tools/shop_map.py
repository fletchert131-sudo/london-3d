"""Extract retail use, never private contact details. Same London OSM extract as royal.json."""

import json
import sys
from pathlib import Path

import osmium as o

USES = {
    0: "cafe coffee tea ice_cream",
    1: "books stationery newsagent music records",
    2: "boutique clothes fashion shoes tailor bag leather fabric",
    3: "bar pub wine alcohol brewery",
    4: "bakery confectionery chocolate pastry deli",
    5: "perfumery beauty chemist pharmacy cosmetics optician jewellery watches",
    6: "florist garden_centre",
    7: "restaurant fast_food bistro food_court",
}
TRADE = {s: k for k, v in USES.items() for s in v.split()}


def survey(path):
    reader = o.FileProcessor(str(path), o.osm.NODE)
    reader.with_filter(o.filter.KeyFilter("shop", "amenity"))
    rows = []
    for n in reader:
        if not n.location.valid():
            continue
        x = round((n.location.lon + 0.0845) * 69420, 2)
        y = round((n.location.lat - 51.50995) * 111260, 2)
        if not (-7490 < x < 1392 and -1850 < y < 1710):
            continue
        use = n.tags.get("shop") or n.tags.get("amenity")
        if use in TRADE:
            rows.append((n.id, x, y, TRADE[use]))
    return sorted(rows)


if __name__ == "__main__":
    rows = survey(sys.argv[1])
    dst = Path(__file__).resolve().parents[1] / "Model/trades.json"
    dst.write_text(json.dumps(rows, separators=(",", ":")) + "\n")
    print(len(rows), "mapped points of known trade in extent")
