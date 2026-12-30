"""Extract the royal parks, Knightsbridge and South Kensington from the London PBF."""

import json
import shapely as sh
from shapely.ops import unary_union
from horizon import number, rings, parts, root

extent = sh.box(-7490, -1850, -3570, 1710).difference(sh.box(-4070, 420, -3569, 1711))
widths = dict(
    trunk=6.9,
    primary=6.15,
    secondary=5.35,
    tertiary=4.45,
    residential=3.35,
    unclassified=3.15,
    living_street=2.9,
    service=2.1,
    pedestrian=2.8,
    footway=1.32,
    cycleway=1.44,
    path=1.15,
)
special = {
    5208404,
    374945234,
    24923117,
    41772567,
    24436446,
    27765411,
    25739565,
    372860405,
    29795,
    904705,
    17074208,
    177044,
    370870741,
    24642569,
    369135772,
}


def tile(items):
    water, parks, roads, buildings, forms = [], [], [], [], {}
    park_ids = {3986346, 372975520, 374960368, 863554956, 161800476, 374969316}
    for i, t, coords, holes in items:
        if len(coords) < 2:
            continue
        way = sh.LineString(coords)
        if not way.intersects(extent) and i not in special | {276130} and i not in park_ids:
            continue
        if len(coords) > 3 and coords[0] == coords[-1]:
            shape = sh.Polygon(coords, holes).buffer(0)
            # Sculptural groups and stair enclosures use the stonework in
            # arches.py and buckingham.py, not the fallback building shader.
            if t.get("tourism") == "artwork" or i in (372965957, 372965963, 372965964):
                continue
            if i in special:
                if shape.area > 0:
                    forms[i] = rings(max(parts(shape), key=lambda q: q.area))
                continue
            if t.get("natural") == "water" or t.get("water") in ("lake", "pond", "reservoir"):
                if i == 276130 or shape.area > 65 and shape.intersects(extent):
                    water.extend(
                        rings(b.simplify(0.45))
                        for b in parts(shape if i == 276130 else shape.intersection(extent))
                    )
                continue
            if (
                t.get("leisure") in ("park", "garden", "common")
                or t.get("landuse") in ("grass", "forest", "recreation_ground")
                or i in park_ids
            ):
                if shape.area > 85:
                    parks.extend(
                        rings(b.simplify(0.44))
                        for b in parts(shape if i == 374960368 else shape.intersection(extent))
                    )
            if t.get("building") not in (
                None,
                "no",
                "construction",
                "bridge",
                "roof",
                "canopy",
                "underground",
                "ruins",
            ) and not t.get("layer", "").startswith("-"):
                n = number(t, "building:levels")
                h = number(t, "height") or (
                    n * 3.36 + 1.2 if n else max(5, min(25, shape.area**0.35 + 7 + i % 5))
                )
                if (
                    not n
                    and not number(t, "height")
                    and shape.area < 122
                    and t.get("building")
                    in ("yes", "hut", "shed", "kiosk", "garages", "garage", "service", "pavilion")
                ):
                    h = min(h, 3.5 + i % 4 * 0.63)
                for b in parts(shape.intersection(extent)):
                    if b.area > 14:
                        buildings.append((i, b, round(min(138, max(3.1, h)), 2)))
        road = t.get("highway", "").replace("_link", "")
        if road not in widths or t.get("tunnel") or t.get("layer", "").startswith("-"):
            continue
        nm = t.get("name", "")
        if nm == "The Mall" or i in special:
            continue
        for line in sh.get_parts(way.intersection(extent)):
            if line.geom_type != "LineString" or line.length < 2:
                continue
            if widths[road] < 2.5 and not (
                line.length > 24 and line.intersects(sh.box(-7350, -1650, -3570, 390))
            ):
                continue
            roads.append([nm if widths[road] > 2.7 else "", widths[road], list(line.simplify(0.43).coords)])
    big = unary_union(
        [
            sh.Polygon(r[0], r[1:]).buffer(0.24)
            for i, r in forms.items()
            if i not in (17074208, 177044, 370870741)
        ]
    )
    tree = sh.STRtree([p for i, p, h in buildings])
    plots = []
    for j, (i, b, h) in enumerate(buildings):
        if big.intersects(b) and big.intersection(b).area > b.area * 0.5:
            continue
        if any(
            (other.area > b.area + 0.01 or (abs(other.area - b.area) < 0.01 and j > k))
            and other.intersection(b).area > b.area * 0.945
            for k in tree.query(b)
            for other in [buildings[k][1]]
        ):
            continue
        plots.append([i, rings(b.simplify(0.47)), h])
    obj = dict(
        source="OpenStreetMap contributors · Greater London · 28 December 2026 · ODbL 1.0",
        plots=plots,
        roads=roads,
        water=water,
        parks=parks,
        forms=forms,
        land=[rings(extent)],
    )
    print("Royal districts", [(k, len(v)) for k, v in obj.items()], sorted(forms))
    (root / "Model/royal.json").write_text(json.dumps(obj, separators=(",", ":")) + "\n")


def extract():
    import osmium as o
    from horizon import xy

    out = []
    fp = (
        o.FileProcessor("london.osm.pbf")
        .with_locations()
        .with_filter(o.filter.EntityFilter(o.osm.WAY))
        .with_filter(
            o.filter.KeyFilter(
                "highway",
                "barrier",
                "amenity",
                "area:highway",
                "surface",
                "width",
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
        if not -0.191 < loc.lon < -0.068 or not 51.492 < loc.lat < 51.534:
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
                "barrier",
                "amenity",
                "area:highway",
                "surface",
                "width",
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
        .with_areas(o.filter.KeyFilter("water", "natural", "building", "waterway", "leisure", "landuse"))
        .with_filter(o.filter.EntityFilter(o.osm.AREA))
        .with_filter(o.filter.KeyFilter("water", "natural", "building", "waterway", "leisure", "landuse"))
    )
    areas = []
    for a in fp:
        if a.from_way():
            continue
        if (
            not a.tags.get("building")
            and not a.tags.get("waterway")
            and not a.tags.get("leisure")
            and not a.tags.get("landuse")
            and a.tags.get("natural") != "water"
            and a.tags.get("water") != "river"
        ):
            continue
        for ring in a.outer_rings():
            if not any(-0.191 < v.lon < -0.068 and 51.492 < v.lat < 51.534 for v in ring):
                continue

            def points(r):
                return [(n.lon, n.lat) for n in r]

            areas.append(
                (
                    a.orig_id(),
                    {
                        k: v
                        for k, v in a.tags
                        if k
                        in "building name height building:levels natural water waterway leisure landuse tourism".split()
                    },
                    points(ring),
                    [points(inn) for inn in a.inner_rings(ring)],
                )
            )

    return [(i, t, p, []) for i, t, p in out] + [
        (i, t, xy(p), [xy(g) for g in holes]) for i, t, p, holes in areas
    ]


if __name__ == "__main__":
    tile(extract())
