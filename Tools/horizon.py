"""Simplified scenery outside the flight area, based on the same map and laser survey."""

from pathlib import Path
import json, math, logging, re
from shapely.geometry import box, Polygon, Point, LineString
from shapely.ops import unary_union
import shapely
import numpy as np
import tifffile

root = Path(__file__).resolve().parents[1]
filename = root / "Model/horizon.json"
frame = box(-1390, -1435, 1390, 1445)
surround = frame.difference(box(-740, -865, 740, 905))


def xy(line):
    return [(round((x + 0.0845) * 69420, 2), round((y - 51.50995) * 111260, 2)) for x, y in line]


def rings(p):
    return [
        [[round(x, 2), round(y, 2)] for x, y in list(ring.coords)[:-1]] for ring in [p.exterior, *p.interiors]
    ]


def parts(p):
    for q in shapely.get_parts(p):
        if q.geom_type == "Polygon" and q.area > 1:
            yield q


def number(t, k):
    m = re.match("[0-9.]+", t.get(k, ""))
    return float(m.group(0)) if m and m.group(0).count(".") <= 1 else 0


def prepare():
    logging.getLogger("tifffile").setLevel(logging.ERROR)
    dsm, dtm = (tifffile.imread(n + ".tif") for n in ["dsm", "dtm"])
    assert dsm.shape == dtm.shape == (4800, 4800)
    heights = dsm - dtm
    main = json.loads((root / "Model/map.json").read_bytes())
    known = {i: h for i, r, h, *_ in main["buildings"]}
    areas = json.loads(Path("areas.json").read_bytes())
    water = (
        unary_union(
            [
                Polygon(xy(l)).buffer(0)
                for i, t, l, h in areas
                if t.get("water") == "river" or t.get("waterway") == "dock"
            ]
        )
        .intersection(frame)
        .simplify(0.47)
    )
    land = surround.difference(water)
    ways = json.loads(Path("survey.json").read_bytes())
    ways.extend((i, t, l) for i, t, l, h in areas if "building" in t)
    holes = {i: [xy(r) for r in h] for i, t, l, h in areas if "building" in t}
    buildings = []
    trees = []
    roads = []
    parks = []
    for i, t, l in ways:
        coords = xy(l)
        if not coords:
            continue
        if len(coords) == 1:
            if t.get("natural") == "tree" and surround.contains(Point(coords[0])):
                trees.append(coords[0])
            continue
        if t.get("highway") in (
            "trunk",
            "primary",
            "secondary",
            "tertiary",
            "residential",
            "unclassified",
        ) and not t.get("tunnel"):
            width = 10 if t["highway"] in ("trunk", "primary", "secondary") else 5
            path = LineString(coords).simplify(0.8).buffer(width * 0.5, cap_style=2, join_style=3)
            roads.extend(rings(p) for p in parts(path.intersection(land)))
        if len(coords) < 4 or coords[0] != coords[-1]:
            continue
        if t.get("leisure") in ("park", "garden") or t.get("landuse") in ("grass", "recreation_ground"):
            parks.extend(rings(p) for p in parts(Polygon(coords).buffer(0).simplify(1.4).intersection(land)))
        key = t.get("building", "no")
        if (
            key in ("no", "demolition", "roof", "bridge", "proposed", "ruins", "construction")
            or t.get("layer") == "-1"
        ):
            continue
        for p in parts(Polygon(coords, holes.get(i, [])).buffer(0).intersection(surround).simplify(1.05)):
            if p.area < 21:
                continue
            h = known.get(i, number(t, "height"))
            if h < 1:
                x, y, X, Y = p.bounds
                step = max(2, math.sqrt((Y - y) * (X - x) / 220))
                yy, xx = np.mgrid[y:Y:step, x:X:step] + step * 0.5
                mask = shapely.contains_xy(p, xx, yy)
                a, b = xx[mask], yy[mask]
                if a.size:
                    h = np.percentile(
                        heights[
                            (2358.585 - b * 0.999 - a * 0.0259).astype(int),
                            (2426.13 + a * 0.999 - b * 0.0259).astype(int),
                        ],
                        68,
                    )
                if not 3 < h < 145:
                    levels = number(t, "building:levels")
                    h = 3.65 * levels + 1 if levels else min(24, 4 + math.sqrt(p.area) * 0.66)
            brick = (
                key in ("residential", "apartments", "terrace", "house")
                or t.get("building:material") == "brick"
            )
            buildings.append([i, rings(p), round(float(h), 2), brick])
    print(len(buildings), "rooflines", len(roads), "roads", len(trees), "trees")
    filename.write_text(
        json.dumps(
            dict(
                land=[rings(p) for p in parts(land)],
                water=[rings(p) for p in parts(surround.intersection(water))],
                buildings=buildings,
                roads=roads,
                parks=parks,
                trees=trees,
            ),
            separators=(",", ":"),
        )
    )


def draw():
    from mesh import poly, prism, beam, box, plan, cap

    import cheapside, fleet, railstation
    data = json.loads(filename.read_bytes())
    for r in data["land"]:
        prism(poly(r), -7, 0, 18, 6, 1)
    for r in data["water"]:
        path = LineString(poly(r).exterior)
        for k in range(0, int(path.length), 27):
            x, y = path.interpolate(k).coords[0]
            if min(abs(abs(x) - 740), abs(abs(x) - 1390)) < 2:
                continue
            # The new road bridge spans two former shoreline lamps.
            if abs(x+1373.67)<.1 and abs(y+146.85)<.1 or abs(x+1366.17)<.1 and abs(y-98.77)<.1:
                continue
            box(x, y, 0.18, 0.16, 0.16, 3.7, 14, 7)
            box(x, y, 3.88, 0.54, 0.54, 0.53, 61, 7)
        points = plan(poly(r), 0.39)[0]
        for i, end in enumerate(points):
            if abs(end[0]) < 1389 and abs(abs(end[0]) - 740) > 1:
                beam(points[i - 1], end, 0.54, 17, 7)
    for r in data["roads"]:
        cap(plan(poly(r), 0.04), 3, 11)
    for r in data["parks"]:
        cap(plan(poly(r), 0.02), 2, 7)
    from elephant import INNER
    for i, r, h, brick in data["buildings"]:
        if i in INNER:
            continue
        if i in (24642569,742635807) or i in railstation.EXCLUDE: continue  # Bespoke Arbor and Blackfriars station.
        p = poly(r)
        material = 30 if brick else (31, 32, 33, 34, 35, 36 if h > 27 else 33)[i % 6]
        if i in (369161987,160621947) or i in fleet.replaced:continue
        prism(p, 5.13 if i in cheapside.retail else 0, h, material, i, [19, 23, 24][i % 3])
        if p.area > 340:
            x, y = p.representative_point().coords[0]
            w = min(11, p.boundary.distance(Point(x, y)) * 1.18)
            if w > 2:
                box(x, y, h, w, w * 0.81, 0.88 + 0.45 * (i % 6), 18, i)
    for i, (x, y) in enumerate(data["trees"]):
        if -1391<x<-803 and 315<y<535:continue
        if -1150<x<-907 and -382<y<-166:
            from trees import plane
            plane(x,y,12003+i)
            continue
        # The other 4,452 trees are in the grove section.


if __name__ == "__main__":
    prepare()
