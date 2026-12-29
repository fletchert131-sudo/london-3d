"""Rebuild the Westminster tile beside london.osm.pbf (Greater London, 28 December 2026)."""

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
    if not -0.149 < loc.lon < -0.099 or not 51.492 < loc.lat < 51.52:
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
        if not any(-0.149 < v.lon < -0.099 and 51.492 < v.lat < 51.52 for v in ring):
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
from route import edge, roads, special
import shapely

water = next(Polygon(p).buffer(0).intersection(edge).simplify(0.51) for i, t, p, h in allp if i == 28934)
land = edge.difference(water)
# A kerb on one-way sections can depart from a simplified street centreline.
# Set back the ordinary blocks that would otherwise intersect passing traffic.
hold = special().union(roads.buffer(1.33, quad_segs=3))
skip = {
    1789966,
    367642700,
    367642706,
    367642724,
    1425352825,
    162513945,
    372841787,
    2335557,
    25904232,
    25904245,
    23096607,
    95199889,
    27163672,
    4372002,
    150920358,
    30734422,
    133153176,
    140470549,
    1222922473,
    1879842,
    1084667003,
    105957600,
    37743391,
    1567699,
    367642704,
    123557148,
    123557145,
    367642689,
    204068874,
    364313092,
    54486345,
    256497249,
    17074208,
}
grass = []
frames = []
ways = []
for i, t, p, h in allp:
    if len(p) < 2 or i in skip:
        continue
    if (
        "highway" in t
        and t["highway"]
        in (
            "primary",
            "primary_link",
            "tertiary",
            "secondary",
            "trunk",
            "residential",
            "unclassified",
            "living_street",
            "service",
        )
        and t.get("tunnel", "no") == "no"
        and t.get("layer", "0")[0] != "-"
    ):
        a = LineString(p).intersection(land)
        for g in shapely.get_parts(a):
            if g.geom_type == "LineString" and g.length > 5:
                ways.append(
                    [
                        round(
                            (
                                2.11
                                if t["highway"] == "service"
                                else 3.52 if t["highway"] in ("primary", "secondary", "trunk") else 2.85
                            ),
                            2,
                        ),
                        list(g.simplify(0.61).coords),
                    ]
                )
    if len(p) < 4 or p[0] != p[-1]:
        continue
    if t.get("leisure") in ("park", "garden", "common", "recreation_ground") or t.get("landuse") == "grass":
        grass.extend(
            rings(v.simplify(0.6)) for v in parts(Polygon(p).buffer(0).intersection(land)) if v.area > 85
        )
        continue
    if t.get("building", "no") in (
        "no",
        "roof",
        "construction",
        "canopy",
        "underground",
        "bridge",
        "ruins",
    ) or t.get("layer", "0").startswith("-"):
        continue
    q = Polygon(p, h).buffer(0)
    if not q.intersects(land) or q.area < 13:
        continue
    l = int(number(t, "building:levels"))
    height = number(t, "height") or (l * 3.355 + 1 if l else min(29, 10 + min(11, q.area**0.366) + i % 6))
    if i == 27038418:
        height = 27
    for b in parts(q.intersection(land).difference(hold)):
        if b.area < 15 or b.area < 0.055 * q.area:
            continue
        if b.area < 90 and roads.contains(b.centroid):
            continue
        frames.append(
            (
                i,
                b.simplify(0.22 if b.distance(roads) < 35 else 0.71),
                round(min(165, max(3.8, height)), 2),
                l,
            )
        )
arr = [q for i, q, *_ in frames]
idx = shapely.STRtree(arr)
plots = []
for j, (i, q, y, l) in enumerate(frames):
    if any(
        (r.area > q.area + 0.1 or (abs(r.area - q.area) <= 0.1 and k < j))
        and r.intersection(q).area > 0.963 * q.area
        for k in idx.query(q)
        for r in [arr[k]]
    ):
        continue
    plots.append([i, rings(q), y, l])
city = {
    "source": "OpenStreetMap contributors • 2026-12-28 • ODbL 1.0",
    "land": [rings(b) for b in parts(land)],
    "water": [rings(b) for b in parts(water)],
    "plots": plots,
    "parks": grass,
    "roads": ways,
}
print({k: len(v) for k, v in city.items()})
(root / "Model/west.json").write_text(json.dumps(city, separators=(",", ":")) + "\n")
