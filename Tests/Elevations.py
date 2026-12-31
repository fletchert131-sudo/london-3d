"""Measure the distributed geometry independently of the generators."""

import json
from pathlib import Path

import numpy as np
import shapely as sh

d = Path("Model")
tile = json.loads((d / "royal.json").read_bytes())
ways = {i: sh.Polygon(rings[0], rings[1:]) for i, rings, _ in tile["plots"]}
sites = [
    (61600, 95307276, 23, 25, "The Lancasters"),
    (61601, 753293010, 32, 33, "Park Modern"),
    (61602, 732443283, 28, 29, "Great Western Hotel"),
    (61603, 385880916, 46, 47, "Zig Zag"),
    (61604, 385880915, 53, 54, "Kings Gate"),
    (61605, 118705197, 32, 33, "123 Victoria Street"),
]
positions = np.concatenate(
    [np.fromfile(d / f"city{s}.bin", "<f4", offset=0 if s else 16) for s in ("", ".xyz", ".end")]
).reshape(-1, 3)
tags = np.memmap(d / "city.tags.bin", "<u4", "r")
indices = np.concatenate(
    [np.fromfile(d / f"city.{s}.bin", "<u4") for s in ("faces", "more", "last")]
).reshape(-1, 3)
material, key = tags & 255, tags >> 8 & 65535
for tag, way, low, high, name in sites:
    keep = (key == tag) & (material != 41)
    vertices = positions[indices[keep]].reshape(-1, 3)
    windows = positions[indices[keep & (material == 120)]].reshape(-1, 3)
    top = vertices[:, 2].max()
    assert low <= top <= high and vertices[:, 2].min() < 0.22, (name, top)
    assert len(windows) > 100 and windows[:, 2].max() > 13
    footprint = ways[way]
    assert sh.contains_xy(footprint.buffer(3), windows[:, 0], windows[:, 1]).all(), name
    assert not np.any((tags[keep & (material == 120)] >> 24) == 0)
    print(name, way, "top", round(float(top), 2), "metres", keep.sum(), "triangles")
stop = (material == 108) & (key == 61610)
paint = positions[indices[stop]]
assert len(paint) == 29 * 140
assert np.all(np.isin(paint[:, :, 2], np.array([0.166, 0.168], dtype="f4")))
other = ((key == 2310) & (material == 108)) | (np.isin(key, [60550, 60551]) & (material == 107))
other |= (
    (material == 107)
    & (key >= 47000)
    & (key < 47000 + len(json.loads((d / "places.json").read_bytes())["crossings"]))
)
areas = sh.polygons(paint[:, :, :2].astype(float))
existing = sh.polygons(positions[indices[other]][:, :, :2].astype(float))
a, b = sh.STRtree(existing).query(areas, predicate="intersects")
overlap = sh.area(sh.intersection(areas[a], existing[b])).sum()
assert overlap < 0.001, overlap
print(
    "29 bus stop clearways. Overlap with crossings, lane lines, arrows and kerb paint",
    overlap,
    "square metres",
)

# Check against the rendered carriageway, including where the road bends.
asphalt = positions[indices[material == 104]]
asphalt = asphalt[np.all(asphalt[:, :, 2] == np.float32(0.151), axis=1)]
road = sh.polygons(asphalt[:, :, :2].astype(float))
_, hits = sh.STRtree(road).query(areas, predicate="intersects")
surface = sh.union_all(road[np.unique(hits)])
outside = sh.area(sh.difference(areas, surface)).sum()
assert outside < 0.001, outside
print("Clearway paint outside the carriageway", outside, "square metres")

# Lower edges of the tall side piers must meet the ground even where a
# pavement turns away. Exclude glazing and short shopfront fittings.
for tag in (61603, 61604):
    faces = positions[indices[(key == tag) & np.isin(material, [172, 173])]]
    z = faces[:, :, 2]
    piers = z[(z.min(axis=1) < 0.4) & (z.max(axis=1) > 7)]
    assert len(piers) > 8 and (piers.min(axis=1) < 0.005).all(), tag
    print(tag, len(piers), "pier faces reach the ground")

# Project solids in the camera's clearance band. Include vertical faces, which
# collapse to lines in plan. Closed pedestrian area outlines are not routes.
routes = [sh.LineString(c) for _, w, c in tile["roads"] if not (w == 2.8 and c[0] == c[-1])]
new_sites = (key >= 61600) & (key <= 61605)
windows = (key >= 61700) & (key <= 61952) & np.isin(material, [120, 125, 126, 127, 181])
station_keys = [r["id"] for r in json.loads((d / "fronts.json").read_bytes()) if r["group"] == "station"]
windows |= (material == 120) & np.isin(key, station_keys)
solid = (new_sites | windows) & ((tags >> 24) == 1)
faces = positions[indices[solid]]
band = (faces[:, :, 2].min(axis=1) < 3.05) & (faces[:, :, 2].max(axis=1) > 0.95)
assert band.sum() > 1000
plan = sh.convex_hull(sh.polygons(faces[band, :, :2].astype(float)))
paths, blocked = sh.STRtree(plan).query(routes, predicate="dwithin", distance=1.05)
assert not len(paths), (
    len(paths),
    routes[paths[0]].bounds,
    plan[blocked[0]].bounds,
    key[solid][band][blocked[0]],
)
print(
    len(routes),
    "road and path centre lines clear the six sites and new shop windows at eye level",
)

# Check the actual lower parts of the fixtures, including scenery that does
# not stop a camera. Keep the full width of a service drive and a 2.1 m
# corridor on every narrower path, also at the junction with the main road.
for select, name in [
    (key == 60616, "bollards"),
    (key == 60617, "planters"),
    (key == 60619, "lamps"),
    (((key >= 54500) & (key < 55600)) | ((key >= 55600) & (key < 55721) & (material == 175)), "stops, shelters, postboxes and stands"),
]:
    fittings = positions[indices[select]]
    foot = fittings[fittings[:, :, 2].min(axis=1) <= 2.4]
    assert len(foot) > 100
    footprint = sh.STRtree(sh.convex_hull(sh.polygons(foot[:, :, :2].astype(float))))
    for drive, clearance in [(True, 2.1), (False, 1.05)]:
        roads = [sh.LineString(c) for _, w, c in tile["roads"] if w <= 2.5 and (w == 2.1) == drive]
        blocked, which = footprint.query(roads, predicate="dwithin", distance=clearance)
        assert not len(blocked), (name, roads[blocked[0]].bounds, footprint.geometries[which[0]].bounds)
        print(name, len(roads), "routes clear to", clearance, "metres")
