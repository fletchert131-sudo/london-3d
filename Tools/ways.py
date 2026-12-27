import osmium as o, json
from pathlib import Path

features = []
fp = (
    o.FileProcessor("london.osm.pbf")
    .with_locations()
    .with_filter(o.filter.EntityFilter(o.osm.WAY | o.osm.NODE))
    .with_filter(
        o.filter.KeyFilter(
            "building",
            "building:part",
            "highway",
            "natural",
            "amenity",
            "leisure",
            "landuse",
            "railway",
            "barrier",
            "man_made",
            "water",
            "waterway",
            "area:highway",
            "bridge",
        )
    )
)
for thing in fp:
    if thing.is_way():
        if not thing.nodes or not thing.nodes[0].location.valid():
            continue
        loc = thing.nodes[0].location
    else:
        loc = thing.location
    if not -0.106 < loc.lon < -0.063 or not 51.491 < loc.lat < 51.526:
        continue
    if thing.is_node() and thing.tags.get("natural") != "tree" and thing.tags.get("highway") != "street_lamp":
        continue
    ll = [(n.lon, n.lat) for n in thing.nodes if n.location.valid()] if thing.is_way() else [(loc.lon, loc.lat)]
    tags = {
        k: v
        for k, v in thing.tags
        if k
        in (
            "building",
            "building:part",
            "name",
            "height",
            "min_height",
            "building:levels",
            "building:min_level",
            "building:material",
            "roof:shape",
            "roof:height",
            "colour",
            "building:colour",
            "leisure",
            "highway",
            "landuse",
            "natural",
            "water",
            "waterway",
            "bridge",
            "railway",
            "barrier",
            "amenity",
            "area:highway",
            "man_made",
            "tunnel",
            "layer",
            "width",
            "lanes",
            "area",
        )
    }
    features.append((thing.id, tags, ll))
Path("survey.json").write_text(json.dumps(features, separators=(",", ":")))
print(len(features))
