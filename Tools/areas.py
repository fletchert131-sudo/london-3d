import osmium as o, json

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
        if not any(-0.096 < v.lon < -0.073 and 51.5005 < v.lat < 51.5195 for v in ring):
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
print(len(areas))
json.dump(areas, open("areas.json", "w"))
