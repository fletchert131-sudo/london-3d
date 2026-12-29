"""Extract the Fleet Street cutout. Run next to london.osm.pbf, after the base data."""

import osmium as o, json
from horizon import root, rings, parts, xy, number
from shapely.geometry import box, Polygon, LineString
import numpy as np

out = []
fp = (
    o.FileProcessor("london.osm.pbf")
    .with_locations()
    .with_filter(o.filter.EntityFilter(o.osm.WAY))
    .with_filter(o.filter.KeyFilter("highway", "building"))
)
for e in fp:
    if not e.nodes or not e.nodes[0].location.valid():
        continue
    loc = e.nodes[0].location
    if not -0.119 < loc.lon < -0.095 or not 51.5097 < loc.lat < 51.5168:
        continue

    def coord(a, b):
        return [round((a + 0.0845) * 69420, 2), round((b - 51.50995) * 111260, 2)]

    pts = [coord(n.lon, n.lat) for n in e.nodes if n.location.valid()]
    props = {
        k: v
        for k, v in e.tags
        if k in ("building", "name", "height", "building:levels", "highway", "bridge", "layer", "tunnel")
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
        if not any(-0.119 < v.lon < -0.096 and 51.509 < v.lat < 51.517 for v in ring):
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


def prepare(out, areas):
    hdata = json.loads((root / "Model/horizon.json").read_text())
    heights = {i: h for i, r, h, b in hdata["buildings"]}
    tile = box(-1912, 119, -1390, 724)
    hmap = np.fromfile(root / "Model/backdrop.bin", dtype=np.uint8).reshape(1600, 1600, 4)[:, :, 0]
    roads = []
    buildings = []
    route = LineString(
        [
            (-1101, 420),
            (-1146, 428),
            (-1182, 432.7),
            (-1284.9, 459),
            (-1307, 465),
            (-1380.58, 469.44),
            (-1492, 471.4),
            (-1610, 474.7),
            (-1664, 473),
            (-1721.91, 466.42),
            (-1746.9, 460.3),
            (-1768.38, 452.27),
            (-1836.64, 432.95),
            (-1904, 416.4),
        ]
    )
    area = route.buffer(81)
    for i, t, path, holes in [
        *((i, t, p, []) for i, t, p in out),
        *((i, t, xy(p), [xy(r) for r in holes]) for i, t, p, holes in areas),
    ]:
        if len(path) < 2 or t.get("tunnel") or t.get("layer", "0").startswith("-"):
            continue
        name = t.get("name", "")
        if t.get("highway") in (
            "primary",
            "secondary",
            "tertiary",
            "residential",
            "unclassified",
        ) and not t.get("bridge"):
            pathroad = LineString(path)
            if tile.intersects(pathroad) or name in (
                "St Paul's Churchyard",
                "Ludgate Hill",
                "New Change",
                "Cannon Street",
                "Old Bailey",
                "Fleet Street",
                "New Bridge Street",
                "Farringdon Street",
            ):
                roads.append([name, path])
        if (
            t.get("building") in (None, "roof", "no", "canopy", "bridge")
            or len(path) < 4
            or path[0] != path[-1]
            or i == 2335557
        ):
            continue
        a = Polygon(path, holes).buffer(0)
        if a.is_empty or a.area < 14:
            continue
        detailed = a.intersects(area) and a.centroid.x < -1089 and a.centroid.x > -1904
        if not detailed and not a.intersects(tile):
            continue
        for q in parts((a.intersection(box(-1912, 119, -1080, 724) if detailed else tile)).simplify(0.28)):
            if q.area < 8:
                continue
            c = q.representative_point()
            count = int(number(t, "building:levels"))
            h = heights.get(i) or number(t, "height")
            if not h:
                z = hmap[
                    797 - round(c.y / 3) : 804 - round(c.y / 3), 797 + round(c.x / 3) : 804 + round(c.x / 3)
                ]
                h = 3.59 * count + 1.17 if count else np.percentile(z, 63) * 56 / 255 - 0.56
            if not 5 < h < 100:
                h = 13 + i % 9
            buildings.append([i, rings(q), round(float(h), 2), count, detailed])
    target = root / "Model/fleet.json"
    target.write_text(json.dumps(dict(buildings=buildings, roads=roads), separators=(",", ":")))
    print(len(buildings), "footprints,", len(roads), "street sections")


prepare(out, areas)
