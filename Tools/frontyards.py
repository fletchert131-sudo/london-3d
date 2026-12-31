"""Small private forecourts fitted to the residential doors in homes.py."""

import json
import math
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from random import Random

import district
import homes
import mesh
import numpy as np
import shapely as sh
from bank_forms import Frame

# Short runs on approaches to the outer stops, then outlying streets. A name
# alone can select a different part of London (notably the two Somersets).
STREETS = {
    "Upland Road": (1117, -5864),
    "Clarence Road": (-8360, 3518),
    "Gascony Avenue": (-7833, 3564),
    "Moore Park Road": (-7403, -3397),
    "Somerset Road": (4401, 7586),
    "Offley Road": (-1921, -3271),
    "Coldharbour Lane": (-767, -4461),
    "Cann Hall Road": (6363, 4813),
    "Messina Avenue": (-7813, 3645),
    "Sherrard Road": (8755, 4024),
    "Kingsgate Road": (-7693, 3454),
    "Greenland Road": (-3929, 3272),
    "Hamilton Gardens": (-6521, 2382),
    "Argyle Street": (-2742, 2153),
    "Balfe Street": (-2529, 2465),
    "Stavordale Road": (-1397, 5005),
    "Brenthouse Road": (2060, 3705),
    "Warneford Street": (2001, 2978),
    "Wellington Row": (1026, 2047),
    "Cadogan Terrace": (3971, 3305),
    "Biggerstaff Road": (5331, 3049),
    "Mellish Street": (4501, -1434),
    "Aste Street": (5028, -1243),
    # Park Row has bespoke plots now. Include the painted doors along the
    # three north-west terraces without assuming every house has a garden.
    "Lothrop Street": (-8732, 2220),
    "Kilravock Street": (-8724, 2166),
    "Marne Street": (-8722, 2272),
    "Roan Street": (5075, -3309),
    "Stewarts Road": (-4091, -3492),
    "Baytree Road": (-2326, -5700),
    "Rymer Street": (-1334, -6332),
    "Courthope Road": (-9125, -9379),
    "Ellerslie Road": (-10240, -155),
    "Colehill Lane": (-8888, -3914),
    "Waterford Road": (-7509, -3420),
    "Nassau Road": (-11247, -3968),
    "Cheyne Row": (-5894, -2935),
    "Alderney Street": (-4224, -2200),
    "Ponsonby Place": (-3057, -2273),
    "Westbourne Park Road": (-8386, 759),
    "Wells House Road": (-11667, 1445),
    "Gladsmuir Road": (-3491, 6647),
    "Cissbury Road": (82, 7892),
    "Kingfisher Street": (9341, 791),
    "Woolacombe Road": (8070, -4853),
    "Pattenden Road": (3756, -7727),
    "Conifer Gardens": (-2759, -8611),
    "Althorp Road": (-5684, -7273),
    "Kenilworth Avenue": (-8142, -9147),
}


@dataclass
class Plot:
    uid: int
    street: str
    frame: Frame
    door: float
    half: float
    depth: float
    apron: float
    style: int
    bounds: sh.Polygon


def obstacles(db):
    # Include all neighbours, even sheds and buildings awaiting custom models.
    rings = defaultdict(list)
    for _, r, *_ in db["buildings"]:
        rings[len(r[0])].append(r[0])
    buildings = sh.STRtree(np.concatenate([sh.polygons(v) for v in rings.values()]))
    plots = [r for group in ("water", "piers", "parks") for _, r, *_ in db[group]]
    plots.extend(r for _, r, *_ in district.fields())
    plots.extend(
        r
        for _, r, k, _ in json.loads((mesh.root / "Model/grounds.json").read_bytes())
        if k != "residential"
    )
    land = sh.STRtree([sh.Polygon(r[0]) for r in plots])
    fixtures = sh.STRtree(sh.points([(x, y) for _, x, y, *_ in db["points"]]))
    # The shelter and its bench project along the kerb from a mapped bus flag.
    stops = sh.STRtree(
        sh.points([(x, y) for k, x, y, *_ in db["points"] if k == "bus_stop"])
    )
    return buildings, land, fixtures, stops


def network(db, centres):
    # Square caps protect the ends of motor and service lanes. Insist
    # that the entrance path actually meets a pavement, not its end cap.
    # Widths here match district.ribbon, including the extra paving.
    lines = [(p, w, k, n) for _, p, w, k, n, *_ in db["roads"]]
    lines.extend((p, 1.4, "rail", "") for _, p, _ in db["rails"])
    tree = sh.STRtree([sh.LineString(r[0]) for r in lines])
    near = np.unique(tree.query(centres, predicate="dwithin", distance=170)[1])
    streets, names, footways, keep = [], [], [], []
    paths = []
    for i in near:
        _, w, kind, name = lines[i]
        line = tree.geometries[i]
        if kind in district.MOTOR:
            if name in STREETS:
                streets.append(line)
                names.append(name)
                path = 1.98 if kind in district.MAIN else 1.41
                footways.append(
                    line.buffer(w + path, cap_style="flat", join_style="mitre")
                )
            else:
                w += 1.98 if kind in district.MAIN else 1.41
        elif kind in {"pedestrian", "footway", "path"}:
            # Long, mapped pavements can lie behind the road's own edging.
            if kind == "pedestrian":
                w = max(w, 2.6)
            paths.append(line.buffer(w, cap_style="flat", join_style="mitre"))
            continue
        keep.append(line.buffer(w, cap_style="square", join_style="mitre"))
    return sh.STRtree(streets), names, sh.STRtree(footways + paths), sh.STRtree(keep)


@lru_cache(None)
def plots():
    db = district.data()
    excluded, mask = district.limits()
    centres = sh.points(list(STREETS.values()))
    streets, names, walks, other = network(db, centres)
    buildings, land, fixtures, stops = obstacles(db)
    homesites = [
        r
        for r in db["buildings"]
        if r[4] in homes.HOMES and (not r[-1] or r[-1] in STREETS)
    ]
    starts = sh.points([r[1][0][0] for r in homesites])
    selected = sh.STRtree(centres).query(starts, predicate="dwithin", distance=165)[0]
    rows = [homesites[j] for j in np.unique(selected)]
    targets = homes.addresses({**db, "buildings": rows}, excluded, district.MOTOR)
    candidates = []
    for row in rows:
        uid = row[0]
        target = targets.get(uid)
        f = row[1][0]
        j = homes.entrance(f, target)
        if j < 0:
            continue
        a, b = f[j - 1], f[j]
        width = math.dist(a, b)
        if not 3.5 <= width <= 7.04:
            continue
        z, m, key, _, terrace, _ = district.envelope(row)
        if terrace or not 2.68 <= z < 15.4:
            continue
        x, y = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5
        ids = streets.query(sh.Point(target), predicate="dwithin", distance=0.001)
        if len(ids) != 1:
            continue
        link = ids[0]
        street = names[link]
        if math.dist((x, y), STREETS[street]) > 130:
            continue
        # Frame -Y faces the street. Flip the opening as well when the
        # footprint winds the other way. See dwelling() in the Metal shader.
        code = homes.finish(row, z, m, key)
        dx, dy = b[0] - a[0], b[1] - a[1]
        flip = math.copysign(1, (target[0] - x) * dy - (target[1] - y) * dx)
        angle = math.atan2(flip * dy, flip * dx)
        door = flip * width * (0.25 if code % 2 else -0.25)
        h = width / 2 - 0.06
        frame = Frame(x, y, angle, key=56800 + uid % 700)
        points = [sh.Point(frame.p(xx, 0)[:2]) for xx in (-h, 0, h)]
        # Use a normal ray to choose the first walking surface on the
        # route from the doorstep. Reject side paths crossing the garden.
        ray = sh.LineString([frame.p(0, 0)[:2], frame.p(0, -18)[:2]])
        hits = walks.query(ray, predicate="intersects")
        if link not in hits:
            continue
        edge = walks.geometries[
            min(hits, key=lambda i: (walks.geometries[i].distance(points[1]), i))
        ]
        distances = [edge.distance(p) for p in points]
        d = min(distances) - 0.073
        apron = max(distances) + 0.065
        if d < 1.78 or d > 10.5 or apron - d > 0.52:
            continue

        def rectangle(length, start=0.008, frame=frame, h=h):
            return sh.Polygon(
                [
                    frame.p(u, -v)[:2]
                    for u, v in ((-h, start), (h, start), (h, length), (-h, length))
                ]
            )

        plot = rectangle(apron)
        # Exclude corners where a second wall returns across the plot.
        if (
            len(buildings.query(plot, predicate="intersects"))
            or len(land.query(plot, predicate="intersects"))
            or len(other.query(plot, predicate="dwithin", distance=0.09))
            or len(fixtures.query(plot, predicate="dwithin", distance=1.24))
            or len(stops.query(plot, predicate="dwithin", distance=3.8))
            or mask.intersects(plot)
            or len(walks.query(rectangle(d), predicate="dwithin", distance=0.045))
            or not edge.covers(sh.LineString([frame.p(s, -apron)[:2] for s in (-h, h)]))
        ):
            continue
        candidates.append(
            Plot(
                uid, street, frame, door, h, d, apron, (code - homes.FIRST) // 50, plot
            )
        )
    index = sh.STRtree([q.bounds for q in candidates])
    chosen = set()
    for i, p in sorted(enumerate(candidates), key=lambda pair: pair[1].uid):
        if chosen.isdisjoint(index.query(p.bounds, predicate="dwithin", distance=0.02)):
            chosen.add(i)
    # Spend the triangles on groups of neighbours. Prefer the closest
    # frontages to each approach, with stable ordering along tied rows.
    groups = defaultdict(list)
    for i in sorted(chosen):
        p = candidates[i]
        groups[p.street].append(p)

    def order(q):
        return math.dist((q.frame.x, q.frame.y), STREETS[q.street]), q.uid

    return [p for name in STREETS for p in sorted(groups[name], key=order)[:20]]


# Materials from the existing street, masonry, metalwork and planting passes.
PAVING, GRANITE, CHALK, SETTS, BASALT = 105, 106, 107, 111, 113
PALE, STONE, IVORY, IRON = 115, 114, 203, 205
RED, STOCK, CLAY, DARK = 196, 197, 199, 200
SOIL, GRAVEL, LEAF, PRIVET = 47, 40, 41, 210

RAILINGS = {
    "Balfe Street",
    "Argyle Street",
    "Messina Avenue",
    "Ponsonby Place",
    "Cheyne Row",
    "Greenland Road",
    "Alderney Street",
    "Lothrop Street",
    "Kilravock Street",
    "Marne Street",
    "Hamilton Gardens",
    "Waterford Road",
    "Offley Road",
    "Westbourne Park Road",
}
HEDGES = {
    "Upland Road",
    "Sherrard Road",
    "Gascony Avenue",
    "Nassau Road",
    "Woolacombe Road",
    "Coldharbour Lane",
    "Somerset Road",
    "Kenilworth Avenue",
    "Courthope Road",
}


def tile(f, x, y, w, d, z, mat):
    a, b = x - w / 2, x + w / 2
    c, e = y - d / 2, y + d / 2
    f.face((a, c, z), (b, c, z), (b, e, z), (a, e, z), mat)


def doorstep(p, rng):
    f = p.frame.child(p.door, 0)
    # One riser from the path to the exact sill height used in dwelling().
    f.block(0, -0.274, 0.009, 1.27, 0.524, 0.164, STONE)
    f.block(0, -0.277, 0.173, 1.244, 0.53, 0.019, 204)
    f.block(0, -0.293, 0.192, 1.318, 0.566, 0.048, PALE)
    # The flat paving tail underlaps the first public walking surface.
    length = p.apron - 0.5
    centre = -0.5 - length / 2
    f.block(0, centre, 0.015, 1.171, length, 0.081, GRANITE)
    fancy = rng.random() < 0.31
    tile(f, 0, centre, 1.041, length, 0.098, CHALK if fancy else PAVING)
    for sign in (-1, 1):
        tile(f, 0.511 * sign, centre, 0.054, length, 0.1, BASALT if fancy else SETTS)
    if fancy:
        count = round((p.depth - 0.58) / 0.324)
        step = (p.depth - 0.58) / count
        for j in range(count):
            y = -0.58 - (j + 0.5) * step
            for x in (-0.32, 0, 0.32):
                f.face(
                    (x - 0.156, y, 0.101),
                    (x, y - step * 0.485, 0.101),
                    (x + 0.156, y, 0.101),
                    (x, y + step * 0.485, 0.101),
                    BASALT,
                )
    else:
        for j in range(1, round((p.depth - 0.58) / 0.604) + 1):
            tile(f, 0, -0.58 - j * 0.604 + 0.302, 0.966, 0.014, 0.102, BASALT)


def pier(f, x, top, brick, cap):
    f.block(x, 0, 0.012, 0.22, 0.232, top - 0.102, brick)
    f.block(x, 0, top - 0.09, 0.233, 0.244, 0.031, DARK)
    f.block(x, 0, top - 0.059, 0.262, 0.268, 0.059, cap)
    corners = [
        f.p(x + u, v, top)
        for u, v in ((-0.131, -0.134), (0.131, -0.134), (0.131, 0.134), (-0.131, 0.134))
    ]
    for j, c in enumerate(corners):
        mesh.tri(corners[j - 1], c, f.p(x, 0, top + 0.052), cap, f.key)


def iron(f, x, span, sill, top, gate=False):
    """Thin bars with spearheads. The two horizontal rails have square sections."""
    for z in (sill + 0.044, top - 0.128):
        f.block(x, 0, z, span, 0.037, 0.034, IRON)
    n = max(2, round(span / 0.143) + 1)
    for i in range(n):
        u = x - span / 2 + 0.036 + i * (span - 0.072) / (n - 1)
        b = sill if not gate else sill + 0.025
        f.face(
            (u - 0.013, 0, b),
            (u + 0.013, 0, b),
            (u + 0.013, 0, top - 0.043),
            (u - 0.013, 0, top - 0.043),
            IRON,
        )
        f.face(
            (u, -0.011, b),
            (u, 0.011, b),
            (u, 0.011, top - 0.043),
            (u, -0.011, top - 0.043),
            IRON,
        )
        mesh.tri(
            f.p(u - 0.028, 0, top - 0.047),
            f.p(u + 0.028, 0, top - 0.047),
            f.p(u, 0, top + 0.03),
            IRON,
            f.key,
        )


def boundary(p, rng, rails):
    gate = p.frame.child(p.door, -p.depth + 0.154)
    # A 1.07 m clear gate between the overhanging stone caps.
    cap = PALE if p.style in (2, 3) or rails else STONE
    brick = (RED, STOCK, IVORY, STOCK)[p.style]
    if not rails and rng.random() < 0.32:
        brick = rng.choice((RED, STOCK, IVORY, DARK))
    wall = 0.218 if rails else rng.choice((0.536, 0.627, 0.718, 0.809))
    top = 1.142 if rails else max(wall + 0.26, rng.choice((0.948, 1.018, 1.109)))
    for sign in (-1, 1):
        pier(gate, sign * 0.667, top, brick, cap)
        end = p.half - p.door * sign
        length = end - 0.774
        if length < 0.045:
            continue
        x = sign * (0.774 + length * 0.5)
        gate.block(x, 0, 0.012, length, 0.158, wall - 0.074, brick)
        gate.block(x, 0, wall - 0.062, length, 0.206, 0.062, cap)
        if rails and length > 0.29:
            iron(gate, x, length, wall, top - 0.064)
    # A single dividing wall, always on the same side of a street row.
    p.frame.block(
        p.half - 0.064,
        -p.depth * 0.50 + 0.087,
        0.012,
        0.096,
        p.depth - 0.354,
        0.285,
        brick,
    )
    p.frame.block(
        p.half - 0.064,
        -p.depth * 0.50 + 0.087,
        0.297,
        0.124,
        p.depth - 0.348,
        0.044,
        cap,
    )
    # Fold the iron gate inward into the planting side. Keep the walk clear.
    if p.depth > 2.11 and rng.random() < (0.72 if rails else 0.41):
        sign = -1 if p.door > 0 else 1
        hinge = gate.child(sign * 0.633, 0.117, math.pi * 0.5)
        iron(hinge, 0.499, 1.013, 0.154, top - 0.12, True)
        hinge.block(0.946, sign * 0.027, top - 0.292, 0.092, 0.045, 0.076, 208)


def shrub(f, x, y, w, d, h, rng, bloom):
    """Loose tiers of atlas sprays around the shaded centre of a shrub."""
    phase = rng.uniform(0, math.tau)
    seed = rng.randrange(1330) * 48

    def point(u, v, z):
        return f.p(x + w * u, y + d * v, 0.055 + (h - 0.055) * z)

    for u, v in ((0.018, 0), (0, 0.018)):
        mesh.quad(
            point(-u, -v, 0),
            point(u, v, 0),
            point(u * 0.45, v * 0.45, 0.45),
            point(-u * 0.45, -v * 0.45, 0.45),
            69,
            f.key,
        )
    # Only the inner canopy is opaque. The leaf texture defines the silhouette.
    core = point(0, 0, 0.09)
    peak = point(0.026, -0.034, 0.782)
    ring = []
    for i in range(7):
        a = phase + i * math.tau / 7
        r = rng.uniform(0.227, 0.299)
        ring.append(point(r * math.cos(a), r * math.sin(a), rng.uniform(0.37, 0.5)))
    for j, c in enumerate(ring):
        mesh.tri(ring[j - 1], c, peak, PRIVET, f.key)
        mesh.tri(c, ring[j - 1], core, PRIVET, f.key)
    for j in range(12):
        a = phase + j * 2.39996 + rng.uniform(-0.27, 0.27)
        t = j / 11
        root = point(0.146 * math.cos(a), 0.146 * math.sin(a), 0.075 + 0.48 * t)
        for i in range(3):
            b = a + rng.uniform(-0.96, 0.96)
            u, v = math.cos(b), math.sin(b)
            # Wide skirts give way to smaller upright shoots at the crown.
            reach = rng.uniform(0.348, 0.485) * (1 - 0.667 * t**3)
            width = rng.uniform(0.183, 0.281)
            z = 0.344 + 0.63 * t + rng.uniform(-0.081, 0.092)
            twist = rng.uniform(-0.162, 0.162)
            hi = point(reach * u - width * v, reach * v + width * u, z + twist)
            lo = point(reach * u + width * v, reach * v - width * u, z - twist)
            mesh.tri(root if i else point(0, 0, 0.226), lo, hi, LEAF, seed + j * 3 + i)
    if bloom:
        # Small clusters sit among the tips of the upper shoots.
        for j in range(3):
            a = phase + math.tau * j / 3
            u = x + 0.232 * w * math.cos(a)
            v = y + 0.229 * d * math.sin(a)
            z = h * rng.uniform(0.801, 0.932)
            for k in range(3):
                b = a + k * math.tau / 3
                c, s = math.cos(b), math.sin(b)
                mesh.tri(
                    f.p(u, v, z - 0.014),
                    f.p(
                        u + 0.042 * c - 0.023 * s, v + 0.042 * s + 0.023 * c, z + 0.028
                    ),
                    f.p(
                        u + 0.042 * c + 0.023 * s, v + 0.042 * s - 0.023 * c, z + 0.022
                    ),
                    bloom,
                    f.key,
                )


def plant(p, rng, rails):
    f = p.frame
    # Plant only on the window side. The gate swings beside the planting bed.
    sign = -1 if p.door > 0 else 1
    left = p.door * sign + 0.806
    span = p.half - left - 0.184
    x = sign * (left + span * 0.5)
    depth = p.depth - 0.36
    base = GRAVEL if rails or rng.random() < 0.38 else 2
    tile(f, 0, -p.apron / 2, 2 * p.half, p.apron - 0.018, 0.043, base)
    # Flat apron bridges the small change of direction at the pavement.
    tile(
        f,
        0,
        -(p.apron + p.depth - 0.12) * 0.5,
        2 * p.half,
        p.apron - p.depth + 0.12,
        0.071,
        PAVING,
    )
    hedge = not rails and (p.street in HEDGES or rng.random() < 0.29)
    d = min(0.96, depth * 0.51)
    y = -p.depth + 0.36 + d * 0.5
    tile(f, x, y, span, d, 0.06, SOIL)
    n = max(1, round(span / (1.09 if hedge else 1.36)))
    step = span / n
    height = (
        rng.uniform(1.16, 1.52)
        if hedge
        else rng.uniform(0.5, 0.81)
        if rails
        else rng.uniform(0.85, 1.11)
    )
    bloom = rng.choice((0, 0, 0, 45, 46, 45, 43))
    for i in range(n):
        u = x + step * (i - (n - 1) * 0.5)
        shrub(
            f,
            u,
            y,
            step * (1.02 if hedge else 0.89),
            d * 0.94,
            height * rng.uniform(0.91, 1.07),
            rng,
            bloom,
        )
    if (
        depth > 2.56
        and p.street not in {"Messina Avenue", "Gascony Avenue", "Upland Road"}
        and rng.random() < 0.59
    ):
        # A pot and a small evergreen beside the step.
        pot = f.child(p.door + sign * 1.026, -0.405)
        pot.lathe(
            0,
            0,
            [(0.044, 0.147), (0.334, 0.204), (0.358, 0.226), (0.402, 0.226)],
            CLAY,
            8,
        )
        shrub(pot.child(0, 0, z=0.346), 0, 0, 0.59, 0.56, 0.514, rng, 0)


def garden(p):
    rng = Random(p.uid)
    rails = p.street in RAILINGS or (p.street not in HEDGES and rng.random() < 0.18)
    doorstep(p, rng)
    boundary(p, rng, rails)
    plant(p, rng, rails)


def run():
    sites = plots()
    for p in sites:
        garden(p)
    print(
        len(sites),
        "forecourts on",
        len({p.street for p in sites}),
        "streets",
        flush=True,
    )
