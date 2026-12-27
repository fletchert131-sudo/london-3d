"""Convert open geography and laser survey to a small local, metre-based model input."""

from pathlib import Path
import json, re, math, logging
import numpy as np, tifffile
import shapely as s
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from pyproj import Transformer
from collections import Counter

logging.getLogger("tifffile").setLevel(logging.ERROR)
root = Path(__file__).resolve().parents[1]
clip = box(-740, -865, 740, 905)


def xy(ll):
    return [(round((x + 0.0845) * 69420, 2), round((y - 51.50995) * 111260, 2)) for x, y in ll]


tr = Transformer.from_crs(4326, 27700, always_xy=True)

O = np.array(tr.transform(-0.0845, 51.50995))
U = (np.array(tr.transform(-0.0845 + 1000 / 69420, 51.50995)) - O) / 1000
V = (np.array(tr.transform(-0.0845, 51.50995 + 1000 / 111260)) - O) / 1000
dsm, dtm = [tifffile.imread(k + ".tif") for k in ["dsm", "dtm"]]
assert dsm.shape == dtm.shape == (2100, 1800)


def samples(p):
    x, y, X, Y = p.bounds
    d = max(1.5, ((X - x) * (Y - y) / 2000) ** 0.5)
    zz, xx = np.mgrid[y:Y:d, x:X:d] + d * 0.5
    inside = s.contains_xy(p, xx, zz)
    if not inside.any():
        return 0
    a = xx[inside]
    b = zz[inside]
    j = (O[0] - 532100 + U[0] * a + V[0] * b).astype(int)
    i = (181800 - O[1] - U[1] * a - V[1] * b).astype(int)
    return np.percentile(dsm[i, j] - dtm[i, j], 68)


def num(t, k):
    m = re.match(r"([0-9.]+)", t.get(k, ""))
    try:
        return float(m[1]) if m else 0
    except ValueError:
        return 0


def polys(p):
    if p.is_empty:
        return
    if p.geom_type == "Polygon":
        if p.area > 1:
            yield p
    elif hasattr(p, "geoms"):
        for f in p.geoms:
            yield from polys(f)


def row(p):
    return [[round(x, 2), round(y, 2)] for x, y in p.coords]


def rings(p):
    return [row(p.exterior)] + [row(r) for r in p.interiors]


areas = json.load(open("areas.json"))
river = (
    unary_union(
        [
            Polygon(xy(l)).buffer(0)
            for i, t, l, h in areas
            if t.get("water") == "river" or t.get("waterway") == "dock"
        ]
    )
    .intersection(clip)
    .simplify(0.6)
)
features = json.load(open("survey.json")) + [(i, t, l) for i, t, l, h in areas if "building" in t]
holes = {i: [xy(r) for r in h] for i, t, l, h in areas if "building" in t}
build = []
roads = []
trees = []
parks = []
bridges = []
parts = []
for i, t, l in features:
    a = xy(l)
    if not a or not any(abs(x) < 980 and abs(y) < 1150 for x, y in a):
        continue
    if len(a) == 1:
        if t.get("natural") == "tree" and clip.contains(Point(a[0])):
            trees.append(a[0])
        continue
    closed = a[0] == a[-1] and len(a) > 3
    if closed:
        q = Polygon(a, holes.get(i, [])).buffer(0).intersection(clip).simplify(0.29)
        for p in polys(q):
            key = t.get("building", "")
            if (
                key
                and key not in ("no", "demolition", "roof", "bridge", "proposed", "ruins", "construction")
                and num(t, "building:levels") >= 0
                and t.get("layer", "") != "-1"
            ):
                if p.area < 7:
                    continue
                source = "tag"
                h = num(t, "height")
                if h < 1:
                    h = samples(p)
                    source = "laser"
                    if not 3 < h < 100:
                        lv = num(t, "building:levels")
                        source = "levels" if lv else "estimate"
                        h = (3.65 * lv + 1.3) if lv else min(25, 3 + math.sqrt(p.area) * 0.74)
                build.append(
                    [
                        i,
                        rings(p),
                        round(float(h), 2),
                        key,
                        t.get("name", ""),
                        source,
                        t.get("building:material", ""),
                    ]
                )
            elif t.get("building:part", "no") != "no" and num(t, "height") > 50:
                parts.append([i, rings(p), num(t, "height"), num(t, "min_height")])
            elif t.get("man_made") == "bridge":
                bridges.append([i, rings(p), t.get("name", "")])
            elif (
                t.get("leisure") in ("park", "garden", "recreation_ground")
                or t.get("landuse") in ("grass", "village_green", "cemetery")
                or t.get("natural") in ("wood", "grassland", "scrub")
            ):
                parks.append(rings(p))
    if (
        ("highway" in t or t.get("railway") == "rail")
        and not t.get("tunnel")
        and t.get("layer") not in ("-1", "-2", "-3")
        and t.get("area") != "yes"
    ):
        k = t.get("highway", "rail")
        if k not in (
            "rail",
            "motorway",
            "trunk",
            "primary",
            "secondary",
            "tertiary",
            "trunk_link",
            "primary_link",
            "unclassified",
            "residential",
            "living_street",
            "service",
            "pedestrian",
            "footway",
            "cycleway",
        ):
            continue
        line = LineString(a).intersection(clip).simplify(0.25)
        for seg in s.get_parts(line):
            if seg.geom_type != "LineString" or seg.length < 1:
                continue
            roads.append([i, row(seg), k, t.get("bridge", ""), num(t, "width"), num(t, "lanes")])
data = dict(
    bounds=clip.bounds,
    river=[rings(p) for p in polys(river)],
    buildings=build,
    parts=parts,
    roads=roads,
    trees=trees,
    green=parks,
    bridges=bridges,
)
print({k: len(v) for k, v in data.items()}, Counter(b[5] for b in build))
(root / "Model" / "map.json").write_text(json.dumps(data, separators=(",", ":")))
