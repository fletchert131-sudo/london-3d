"""Rebuild the Fitzrovia streets from london.osm.pbf (Greater London, 30 December 2026)."""

import osmium as o, json
from horizon import root, rings, parts, xy, number
from shapely.geometry import Polygon, LineString

out = []
fp = (
    o.FileProcessor("london.osm.pbf")
    .with_locations()
    .with_filter(o.filter.EntityFilter(o.osm.WAY))
    .with_filter(
        o.filter.KeyFilter(
            "highway",
            "building",
            "historic",
            "building:part",
            "water",
            "natural",
            "leisure",
            "amenity",
            "tourism",
            "shop",
            "landuse",
            "man_made",
            "waterway",
        )
    )
)
for e in fp:
    if not e.nodes or not e.nodes[0].location.valid():
        continue
    loc = e.nodes[0].location
    if not -0.144 < loc.lon < -0.116 or not 51.507 < loc.lat < 51.526:
        continue

    def coord(a, b):
        return [round((a + 0.0845) * 69420, 2), round((b - 51.50995) * 111260, 2)]

    pts = [coord(n.lon, n.lat) for n in e.nodes if n.location.valid()]
    props = {
        k: v
        for k, v in e.tags
        if k
        in (
            "building",
            "name",
            "height",
            "building:levels",
            "highway",
            "addr:housenumber",
            "lanes",
            "surface",
            "building:material",
            "oneway",
            "width",
            "ref",
            "roof:shape",
            "man_made",
            "historic",
            "building:part",
            "water",
            "natural",
            "leisure",
            "amenity",
            "tourism",
            "shop",
            "landuse",
            "waterway",
            "bridge",
            "layer",
            "tunnel",
        )
    }
    out.append([e.id, props, pts])

fp = (
    o.FileProcessor("london.osm.pbf")
    .with_areas(o.filter.KeyFilter("water", "natural", "building", "waterway"))
    .with_filter(o.filter.EntityFilter(o.osm.AREA))
    .with_filter(o.filter.KeyFilter("water", "natural", "building", "waterway"))
)
areas = []
for a in fp:
    if a.from_way():
        continue
    if (
        not a.tags.get("building")
        and not a.tags.get("waterway")
        and a.tags.get("natural") != "water"
        and a.tags.get("water") != "river"
    ):
        continue
    for ring in a.outer_rings():
        if not any(-0.144 < v.lon < -0.116 and 51.507 < v.lat < 51.526 for v in ring):
            continue

        def points(r):
            return [(n.lon, n.lat) for n in r]

        areas.append(
            (
                a.orig_id(),
                {
                    k: v
                    for k, v in a.tags
                    if k in "building name height building:levels natural water waterway".split()
                },
                points(ring),
                [points(inn) for inn in a.inner_rings(ring)],
            )
        )


allp = [(i, t, p, []) for i, t, p in out] + [
    (i, t, xy(p), [xy(g) for g in holes]) for i, t, p, holes in areas
]
# Clip at the same seams as the earlier Westminster neighbourhood.
from shapely.geometry import box
import shapely

edge = box(-4070, 784, -2150, 1710).union(box(-4070, 420, -3570, 784))
links, parks, candidates, stops = [], [], [], []
widths = dict(
    primary=3.72,
    secondary=3.41,
    tertiary=3.0,
    unclassified=2.74,
    residential=2.61,
    service=1.58,
    living_street=2.3,
    cycleway=0.92,
)
axes = (
    "Charing Cross Road",
    "Tottenham Court Road",
    "Goodge Street",
    "Charlotte Street",
    "Howland Street",
    "Windmill Street",
    "Maple Street",
    "Cleveland Street",
    "Fitzroy Street",
    "Whitfield Street",
    "Grafton Way",
)
detail = box(-3985, 85, -2890, 1570)
for i, t, p, holes in allp:
    if len(p) < 2 or t.get("layer", "").startswith("-") or t.get("tunnel") == "yes":
        continue
    road = t.get("highway")
    name = t.get("name", "")
    if road in widths and not t.get("bridge"):
        area = edge.union(detail) if name in axes else edge
        if road == "cycleway" and not any(x in name for x in ("Howland", "Cleveland", "Maple", "Gower")):
            continue
        line = LineString(p)
        if line.length < 0.5 or not area.intersects(line):
            continue
        radius = widths[road]
        one = t.get("oneway") == "yes"
        if road == "primary" and number(t, "lanes") >= 3:
            radius = 4.74
        if one:
            radius = min(radius, 2.59 if road == "primary" else 2.28)
        if i and name == "Howland Street" and road != "cycleway":
            radius = 2.44
        for g in shapely.get_parts(line.intersection(area)):
            if g.geom_type == "LineString" and g.length > 0.22:
                links.append(
                    [i, name if name in axes else "", radius, int(one), list(g.simplify(0.15).coords)]
                )
    if len(p) < 4 or p[0] != p[-1]:
        continue
    q = Polygon(p, holes).buffer(0)
    if not edge.intersects(q) or q.area < 10:
        continue
    if t.get("leisure") in ("garden", "park", "recreation_ground") or t.get("landuse") == "grass":
        parks.extend(rings(r.simplify(0.41)) for r in parts(q.intersection(edge)) if r.area > 25)
    if t.get("building", "no") in ("no", "underground", "construction", "roof", "bridge", "ruins", "canopy"):
        continue
    l = int(number(t, "building:levels"))
    ht = number(t, "height")
    h = ht or (
        l * 3.18 + 1.23 if l else (4.1 if q.area < 31 else min(28, 7.9 + q.area**0.37 + (i % 4) * 1.45))
    )
    if i == 230341556:
        h = 25.7
    if i == 138339524:
        h = 15.98
    if i == 194704902:
        h = 11.2
    if i == 5022282:
        h = 189
    for b in parts(q.intersection(edge)):
        if b.area > 9:
            candidates.append(
                (
                    i,
                    b.simplify(0.21),
                    round(max(3.65, h), 2),
                    l,
                    "height" if ht else "levels" if l else "estimate",
                )
            )
idx = shapely.STRtree([b for _, b, *_ in candidates])
plots = []
for j, (i, b, h, l, source) in enumerate(candidates):
    if i not in (5022282, 230341556, 138339524, 194704902) and any(
        (q.area > b.area + 0.1 or (abs(q.area - b.area) < 0.1 and k < j))
        and b.intersection(q).area > b.area * 0.975
        for k in idx.query(b)
        for q in [candidates[k][1]]
    ):
        continue
    plots.append([i, rings(b), h, l, source])

fp = (
    o.FileProcessor("london.osm.pbf")
    .with_filter(o.filter.EntityFilter(o.osm.NODE))
    .with_filter(o.filter.KeyFilter("highway", "natural"))
)
for a in fp:
    if not a.location.valid() or not (-0.144 < a.lon < -0.115 and 51.510 < a.lat < 51.526):
        continue
    kind = a.tags.get("highway")
    if kind not in ("crossing", "bus_stop", "traffic_signals", "street_lamp"):
        if a.tags.get("natural") != "tree":
            continue
        kind = "tree"
    x, y = xy([(a.lon, a.lat)])[0]
    if -4067 < x < -2150 and 82 < y < 1705:
        stops.append([a.id, kind, x, y])
city = dict(
    source="OpenStreetMap contributors, ODbL 1.0, Geofabrik Greater London extract retrieved 30 December 2026",
    land=rings(edge),
    plots=plots,
    roads=links,
    parks=parks,
    nodes=stops,
)
print({k: len(v) for k, v in city.items()})
(root / "Model/north.json").write_text(json.dumps(city, separators=(",", ":")) + "\n")
