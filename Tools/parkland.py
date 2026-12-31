"""Restore the green setting of the outer city without growing trees through pitches or rails."""

import json
import math
import random

import numpy as np
import shapely as sh
from district import MOTOR, clean, data, fields, fill, limits, sapling, shore
from mesh import root
from trees import plane


def run():
    db = data()
    _, reserved = limits()
    wet = sh.union_all(shore())
    sh.prepare(wet)
    canopy = []
    rng = random.Random(34246)
    for i, r, k, n in json.loads((root / "Model/grounds.json").read_bytes()):
        p = clean(r)
        if wet.intersects(p):
            p = p.difference(wet)
        if p.is_empty:
            continue
        lawn = k in (
            "golf_course",
            "sports_centre",
            "fairway",
            "green",
            "allotments",
            "heath",
            "grassland",
            "wetland",
            "common",
        )
        if k == "residential":
            fill(p, 0.019, 2, 59615)
            continue
        if lawn:
            fill(p, 0.041 if k != "green" else 0.067, 2, 59602)
        elif k in ("bunker", "sand"):
            fill(p, 0.068, 40, 59603)
        elif k in ("wood", "scrub", "forest", "trees"):
            fill(p, 0.048, 48, 59603)
        tennis = i == 4268203
        spacing = {
            "trees": 38,
            "forest": 72,
            "scrub": 92,
            "wood": 57,
            "heath": 146,
            "orchard": 67,
            "golf_course": 575,
            "nature_reserve": 223,
            "cemetery": 248,
            "park": 450,
            "recreation_ground": 766,
        }.get(k)
        if n in (
            "Brockwell Park",
            "Bishops Park",
            "Battersea Park",
            "London Fields",
            "Wimbledon Park",
            "Kilburn Grange Park",
        ):
            spacing = 290
        if tennis:
            spacing = 362
        if not spacing:
            continue
        if not tennis and k not in ("park", "golf_course", "garden"):
            spacing *= 1.92
        if p.area < 190:
            continue
        x0, y0, x1, y1 = p.bounds
        sh.prepare(p)
        for j in range(round((x1 - x0) * (y1 - y0) / spacing)):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if not sh.contains_xy(p, x, y):
                continue
            if k in ("park", "recreation_ground", "golf_course") and (
                math.sin(x * 0.033) + math.sin(y * 0.055) < -0.18
            ):
                continue
            canopy.append((x, y))
    print("Candidate trees", len(canopy), flush=True)
    # Protect the road and path alignments, stadiums, court runbacks and building walls.
    points = sh.points(canopy)
    forbidden = np.zeros(len(canopy), dtype=bool)

    def avoid(geoms, radius):
        tree = sh.STRtree(geoms)
        forbidden[tree.query(points, predicate="dwithin", distance=radius)[0]] = True

    avoid([sh.Point(x, y) for k, x, y, *_ in db["points"] if k == "tree"], 5.8)
    avoid([reserved] + [clean(r) for i, r, k, *_ in fields() if k != "bridge"], 5.1)
    avoid([sh.LineString(p) for i, p, b in db["rails"]], 2.8)
    for major in (True, False):
        avoid(
            [
                sh.LineString(p)
                for i, p, w, k, *_ in db["roads"]
                if (k in MOTOR) == major
            ],
            7.5 if major else 2.42,
        )
    avoid([sh.Polygon(r[0]) for _, r, *_ in db["buildings"]], 2.65)
    taken = set()
    detailed = 0
    for j, (x, y) in enumerate(canopy):
        cell = round(x / 5), round(y / 5)
        if forbidden[j] or cell in taken:
            continue
        taken.add(cell)
        feature = (
            min(
                math.hypot(x + 9000, y + 8460),
                math.hypot(x + 9490, y + 3910),
                math.hypot(x + 1510, y + 6550),
            )
            < 335
        )
        if feature or j % 77 == 0:
            plane(x, y, j % 47107, 1.29 if feature else 1.05)
            detailed += 1
        else:
            sapling(x, y, j % 43000)
    print("Supplementary trees", len(taken), detailed, "full crowns", flush=True)
