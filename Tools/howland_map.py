"""Small fittings from the same ODbL Greater London extract used for north.json."""

import json
from pathlib import Path

import osmium as o

out = []
for e in (
    o.FileProcessor("london.osm.pbf")
    .with_filter(o.filter.EntityFilter(o.osm.NODE))
    .with_filter(o.filter.KeyFilter("highway", "barrier", "amenity", "crossing"))
):
    if not e.location.valid():
        continue
    x, y = (e.lon + 0.0845) * 69420, (e.lat - 51.50995) * 111260
    if not (-3900 < x < -3580 and 1198 < y < 1381):
        continue
    t = dict(e.tags)
    for kind in ["crossing", "traffic_signals", "bench", "post_box", "bicycle_parking", "waste_basket"]:
        if kind in t.values():
            out.append(
                [kind, round(x, 2), round(y, 2), t.get("crossing", ""), t.get("capacity", ""), e.id]
            )
            break
(Path(__file__).resolve().parents[1] / "Model/howland.json").write_text(
    json.dumps(out, separators=(",", ":")) + "\n"
)
