"""The continuous outer city. Same Greater London PBF and local projection as royal.json."""

import gzip
import json
import sys

import osmium as osm
import shapely as sh
from horizon import number, rings, root

# A loose outline, with an apron for views towards the perimeter.
OUTLINE = [
    (-11980, -5030),
    (-11980, 1660),
    (-10340, 4380),
    (-7700, 5450),
    (-5130, 5890),
    (-2010, 7800),
    (2680, 9840),
    (5790, 10440),
    (8770, 9530),
    (10340, 6680),
    (10340, -3790),
    (8270, -6020),
    (3850, -8170),
    (-2120, -9870),
    (-8840, -9970),
    (-10220, -8730),
    (-11440, -6370),
]
BOARD = sh.Polygon(OUTLINE)
BOUNDS = BOARD.bounds
INNER = sh.unary_union(
    [
        sh.box(*b)
        for b in [
            (-7490, -1850, -3570, 1710),
            (-4070, 420, -2150, 1710),
            (-3570, -1660, -1390, 784),
            (-1390, -1435, 1390, 1445),
        ]
    ]
)
REGION = BOARD.difference(INNER)
WIDTH = dict(
    motorway=5.7,
    trunk=5.8,
    primary=5.35,
    secondary=4.9,
    tertiary=4.1,
    residential=3.31,
    living_street=2.7,
    unclassified=3.08,
    service=2.01,
    pedestrian=2.55,
    footway=1.19,
    cycleway=1.3,
    path=1.04,
    steps=1.18,
    bridleway=1.51,
    track=1.7,
)


def xy(loc):
    return [
        round((loc.lon + 0.0845) * 69420, 2),
        round((loc.lat - 51.50995) * 111260, 2),
    ]


def inside(loc):
    return loc.valid() and -0.265 < loc.lon < 0.075 and 51.414 < loc.lat < 51.612


def extract(path):
    data = dict(
        source="© OpenStreetMap contributors, Greater London extract 28 December 2026. ODbL 1.0.",
        buildings=[],
        parks=[],
        water=[],
        roads=[],
        points=[],
        rails=[],
        piers=[],
    )
    sh.prepare(REGION)
    stream = (
        osm.FileProcessor(str(path))
        .with_areas(
            osm.filter.KeyFilter(
                "building",
                "natural",
                "leisure",
                "landuse",
                "water",
                "waterway",
                "man_made",
            )
        )
        .with_filter(osm.filter.EntityFilter(osm.osm.AREA))
        .with_filter(
            osm.filter.KeyFilter(
                "building",
                "natural",
                "leisure",
                "landuse",
                "water",
                "waterway",
                "man_made",
            )
        )
    )
    for a in stream:
        t = a.tags
        i = a.orig_id()
        b = t.get("building", "")
        place = t.get("name", "")[:82]
        if b and b not in (
            "no",
            "ruins",
            "construction",
            "roof",
            "greenhouse",
            "shed",
            "garage",
            "garages",
            "carport",
            "hut",
            "outbuilding",
        ):
            kind = "buildings"
        elif (
            t.get("natural") == "water"
            or t.get("water")
            or t.get("waterway") in ("riverbank", "dock")
        ):
            kind = "water"
        elif (
            t.get("leisure")
            in (
                "garden",
                "park",
                "recreation_ground",
                "pitch",
                "common",
                "playground",
                "nature_reserve",
            )
            or t.get("landuse")
            in (
                "meadow",
                "grass",
                "forest",
                "recreation_ground",
                "village_green",
                "cemetery",
            )
            or t.get("natural") in ("wood", "grassland", "scrub")
        ):
            kind = "parks"
        elif t.get("man_made") in ("pier", "jetty"):
            kind = "piers"
        else:
            continue
        for ring in a.outer_rings():
            if not ring or not (
                inside(ring[0].location)
                or kind == "water"
                and any(inside(x.location) for x in ring)
            ):
                continue
            poly = sh.Polygon(
                [xy(x.location) for x in ring],
                [[xy(x.location) for x in hole] for hole in a.inner_rings(ring)],
            )
            if not REGION.intersects(poly):
                continue
            if not poly.is_valid:
                poly = poly.buffer(0)
            q = poly if REGION.covers(poly) else poly.intersection(REGION)
            for part in sh.get_parts(q):
                if part.geom_type != "Polygon" or part.area < (
                    24 if kind == "buildings" else 40
                ):
                    continue
                bare = part.simplify(0.235 if kind == "buildings" else 0.48)
                if bare.is_empty or bare.geom_type != "Polygon":
                    continue
                f = rings(bare)
                if kind == "buildings":
                    data[kind].append(
                        [
                            i,
                            f,
                            round(number(t, "height"), 2),
                            number(t, "building:levels"),
                            b,
                            place,
                            t.get("building:material", ""),
                            t.get("roof:shape", ""),
                            t.get("addr:street", ""),
                        ]
                    )
                else:
                    data[kind].append(
                        [i, f, t.get("water", "") or t.get("leisure", ""), place]
                    )
    print("Areas", [(k, len(v)) for k, v in data.items()], flush=True)
    stream = (
        osm.FileProcessor(str(path))
        .with_locations()
        .with_filter(osm.filter.EntityFilter(osm.osm.WAY))
        .with_filter(osm.filter.KeyFilter("highway", "railway"))
    )
    for w in stream:
        if len(w.nodes) < 2 or not any(
            inside(n.location)
            for n in (w.nodes[0], w.nodes[len(w.nodes) // 2], w.nodes[-1])
        ):
            continue
        t = w.tags
        if (
            t.get("tunnel") not in (None, "no")
            or t.get("layer", "0").startswith("-")
            or t.get("area") == "yes"
            or t.get("indoor") == "yes"
            or t.get("covered") == "yes"
        ):
            continue
        rail = t.get("railway") in ("rail", "light_rail", "narrow_gauge")
        k = t.get("highway", "").replace("_link", "")
        if not rail and k not in WIDTH:
            continue
        if k == "service" and t.get("service") in ("driveway", "parking_aisle"):
            continue
        g = sh.LineString([xy(n.location) for n in w.nodes])
        if not REGION.intersects(g):
            continue
        divided = t.get("oneway") in ("yes", "1", "-1")
        lanes = int(min(6, number(t, "lanes")))
        width = WIDTH.get(k, 1.5)
        if width > 2.8:
            width = (
                min(10.7, max(2.45, lanes * 1.52 + 0.29))
                if lanes
                else width * (0.71 if divided else 1)
            )
        if 1.4 <= number(t, "width") <= 21:
            width = number(t, "width") / 2
        bridge = int(t.get("bridge", "no") != "no")
        for part in sh.get_parts(g.intersection(REGION)):
            if part.geom_type != "LineString" or part.length < (
                3.65 if width < 2.5 else 0.38
            ):
                continue
            pts = [[round(x, 2), round(y, 2)] for x, y in part.simplify(0.245).coords]
            if rail:
                data["rails"].append([w.id, pts, bridge])
            else:
                data["roads"].append(
                    [
                        w.id,
                        pts,
                        round(width, 2),
                        k,
                        t.get("name", ""),
                        lanes,
                        bridge,
                        int(divided),
                    ]
                )
    stream = osm.FileProcessor(str(path), osm.osm.NODE).with_filter(
        osm.filter.KeyFilter("highway", "natural", "shop", "amenity")
    )
    for n in stream:
        if not inside(n.location):
            continue
        t = n.tags
        if t.get("natural") == "tree":
            k = "tree"
        elif t.get("highway") in (
            "crossing",
            "bus_stop",
            "street_lamp",
            "traffic_signals",
        ):
            k = t["highway"]
        elif t.get("shop") or t.get("amenity") in (
            "restaurant",
            "pub",
            "cafe",
            "bar",
            "fast_food",
        ):
            if not t.get("name"):
                continue
            k = "shop"
        else:
            continue
        x, y = xy(n.location)
        if sh.contains_xy(REGION, x, y):
            typ = t.get("shop") or t.get("amenity") or t.get("crossing") or ""
            data["points"].append(
                [k, x, y, typ, t.get("name", "")[:60] if k == "shop" else ""]
            )
    return data


if __name__ == "__main__":
    data = extract(sys.argv[1])
    print("Districts", [(k, len(v)) for k, v in data.items()])
    with gzip.GzipFile(
        str(root / "Model/districts.json.gz"), "wb", compresslevel=5, mtime=0
    ) as f:
        f.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode())
