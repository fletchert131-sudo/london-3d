"""Carriageway edges, kerb returns, stops and crossings on the existing West End road network."""

from collections import Counter
from math import atan2, hypot, pi

import brompton_road
from bank_forms import BLACK, ENAMEL, PAVING, RED, TACTILE, WHITE, YELLOW, Frame
from bank_street import signal
from fleet import face, rect
from fleet_roads import kerbs
from lettering import letters
from mesh import cap, pieces, plan
from park_fittings import lamp
from route import station
from shapely import Point, STRtree, contains_xy, prepare, unary_union
from wren import GILT, IRON, LEAD, TRIM

MAIN = {
    "Brompton Road",
    "Baker Street",
    "Oxford Street",
    "Park Lane",
    "Edgware Road",
    "Knightsbridge",
    "Kensington Gore",
    "Kensington Road",
    "Park Street",
    "Sloane Street",
    "Piccadilly",
    "Constitution Hill",
    "Marble Arch",
    "Hyde Park Corner",
    "Cromwell Road",
    "Exhibition Road",
    "Bayswater Road",
    "Pall Mall",
    "Grosvenor Place",
    "Marylebone Road",
    "Grosvenor Street",
    "Gloucester Road",
    "Buckingham Palace Road",
    "Gloucester Place",
    "South Audley Street",
    "Park Road",
    "Regent Street",
    "South Carriage Drive",
}


def panel(f, x, y, w, d, z, m):
    a, b = x - w / 2, x + w / 2
    c, e = y - d / 2, y + d / 2
    f.face((a, c, z), (a, e, z), (b, e, z), (b, c, z), m)


def gully(f):
    panel(f, 0, 0, 0.59, 0.384, 0.175, 110)
    panel(f, 0, 0, 0.53, 0.32, 0.177, 113)
    for i in range(-4, 5):
        panel(f, i * 0.055, 0, 0.024, 0.285, 0.179, 110)
    panel(f, 0, 0, 0.51, 0.036, 0.181, 106)


def postbox(f):
    f.lathe(0, 0, [(0, 0.273), (0.09, 0.286), (0.28, 0.261), (0.301, 0.233)], BLACK, 12)
    f.lathe(
        0,
        0,
        [
            (0.29, 0.239),
            (1.206, 0.239),
            (1.241, 0.283),
            (1.27, 0.283),
            (1.288, 0.24),
            (1.317, 0.263),
            (1.37, 0.265),
            (1.403, 0.122),
            (1.408, 0.019),
        ],
        RED,
        16,
    )
    f.block(-0.245, 0, 1.048, 0.026, 0.299, 0.08, BLACK)
    f.block(-0.259, 0, 1.127, 0.064, 0.335, 0.024, RED)
    f.block(-0.244, 0, 0.791, 0.026, 0.149, 0.198, ENAMEL)
    f.block(-0.253, 0, 0.914, 0.017, 0.13, 0.043, 185)
    for j in range(4):
        f.block(-0.258, 0, 0.813 + j * 0.017, 0.006, 0.106, 0.007, LEAD)
    letters(f, "ER", -0.249, 0, 0.469, 0.195, 0.112, GILT, serif=True)


def stop(f):
    f.block(0, 0, 0, 0.071, 0.081, 3.52, IRON)
    f.block(0, 0, 1.98, 0.098, 0.504, 1.28, ENAMEL)
    f.block(0, 0, 2.24, 0.099, 0.515, 0.336, RED)
    f.block(0, 0, 2.59, 0.102, 0.51, 0.037, BLACK)
    f.block(0, 0, 0.746, 0.115, 0.322, 0.751, TRIM)
    for s in (0, pi):
        t = f.child(0, 0, s)
        t.disk(-0.056, 0, 2.922, 0.196, RED, 20)
        t.disk(-0.061, 0, 2.922, 0.129, ENAMEL, 20)
        t.block(-0.063, 0, 2.883, 0.012, 0.476, 0.076, RED)
        letters(t, "BUS", -0.059, 0, 2.376, 0.23, 0.087, ENAMEL)
        letters(t, "STOP", -0.059, 0, 2.277, 0.28, 0.079, ENAMEL)
        for i in range(6):
            t.block(-0.053, 0, 2.11 - i * 0.09, 0.012, 0.381, 0.018, IRON)
        t.block(-0.064, 0, 0.8, 0.018, 0.276, 0.193, RED)
        t.block(-0.066, 0, 1.015, 0.018, 0.271, 0.401, ENAMEL)
    f.disk(-0.05, 0, 3.372, 0.142, RED, 16)
    f.disk(0.05, 0, 3.372, 0.142, RED, 16)


def hoops(f):
    for x in (-0.884, 0, 0.884):
        for y in (-0.392, 0.392):
            f.rail((x, y, 0.01), (x, y, 0.677), 0.055, LEAD)
            f.rail((x, y, 0.677), (x, y * 0.77, 0.772), 0.055, LEAD)
        f.rail((x, -0.311, 0.772), (x, 0.311, 0.772), 0.055, LEAD)


def beacons(f):
    for j in range(8):
        f.block(0, 0, j * 0.294, 0.105, 0.105, 0.295, BLACK if j % 2 == 0 else ENAMEL)
    f.block(0, 0, 2.345, 0.204, 0.204, 0.105, BLACK)
    f.ball(0, 0, 2.592, 0.155, 0.155, 0.155, 127, 10, 6)


def crosswalk(f, w, lights, index, fit):
    # Studs bracket the pedestrian path. The left lane approaches from negative X.
    for s in (-1, 1):
        t = f.child(0, 0, 0 if s == 1 else pi)
        if lights:
            panel(t, -2.997, w * 0.5, 0.203, w - 0.54, 0.155, WHITE)
            for j in range(int((w - 0.38) / 0.413) + 1):
                for k in (-1.88, 1.88):
                    panel(t, k, 0.203 + j * 0.413, 0.122, 0.124, 0.157, WHITE)
        else:
            for i in range(int(w)):
                panel(t, 0, i + 0.459, 3.91, 0.49, 0.155, WHITE)
            n = max(3, round(w / 0.62))
            for i in range(n):
                panel(t, -3.0, (i + 0.5) * w / n, 0.20, w / n * 0.54, 0.155, WHITE)
        # Short, splayed entry kerbs around the dropped section of footway.
        panel(t, 0, w + 0.739, 3.72, 1.236, 0.245, TACTILE)
        t.face(
            (-1.84, w - 0.207, 0.156),
            (1.84, w - 0.207, 0.156),
            (1.84, w + 0.157, 0.246),
            (-1.84, w + 0.157, 0.246),
            106,
        )
        pole = t.child(-2.28, w + 0.693, 0, 0.065)
        if fit(pole, 0.495):
            if lights:
                signal(pole, 2 if index % 4 else 0)
            else:
                beacons(pole.child(0, 0, 0, 0.169))


def approaches(crossings, street, islands, counts):
    # Both ends are independent. A bend, side street or another stop can
    # shorten the run. Keep paint, gullies and parking out of this strip.
    occupied = []
    for f, w in crossings:
        for angle in (0, pi):
            a = f.child(0, 0, angle)
            extent = 0
            for i in range(1, 9):
                x = 3.2 + i * 2
                if any(
                    not contains_xy(street, *a.p(x, s * (w - 0.19))[:2])
                    or contains_xy(street, *a.p(x, s * (w + 0.39))[:2])
                    for s in (-1, 1)
                ):
                    break
                box = rect(a, (x + 3.19) * 0.5, 0, x - 3.03, 2 * w + 0.1)
                if islands.intersects(box) or any(p.intersects(box) for p in occupied):
                    break
                extent = i
            if extent < 2:
                continue
            stop = 3.2 + 2 * extent
            # Keep the entire terminal bar clear, including its half width.
            occupied.append(rect(a, (stop + 3.1) * 0.5, 0, stop - 2.86, 2 * w + 0.1))
            for y, side in ((w - 0.30, -1), (-w + 0.30, 1), (-0.25, 1)):
                for j in range(extent):
                    x = 3.20 + 2 * j
                    y0 = y + side * 0.50 * (j % 2)
                    y1 = y + side * 0.50 * (1 - j % 2)
                    a.face(
                        (x, y0 - 0.05, 0.155),
                        (x, y0 + 0.05, 0.155),
                        (x + 2, y1 + 0.05, 0.155),
                        (x + 2, y1 - 0.05, 0.155),
                        WHITE,
                    )
                panel(a, stop, y + side * 0.25, 0.106, 0.6, 0.156, WHITE)
            counts["zigzag approaches"] += 1
    return occupied


def detail(lines, street, pavement, plots, points, clearways):
    transit = [(n, w, c) for n, w, c in lines if w > 2.5 and c.length > 1]
    index = STRtree([c for n, w, c in transit])
    counts = Counter()
    busy = {}

    def fit(f, r):
        p = Point(f.x, f.y)
        if (
            not pavement.contains(p)
            or street.contains(p)
            or len(plots.query(p, predicate="dwithin", distance=r + 0.29))
        ):
            return False
        x, y = int(p.x // 5), int(p.y // 5)
        for i in range(x - 1, x + 2):
            for j in range(y - 1, y + 2):
                for a, b, k in busy.get((i, j), []):
                    if hypot(a - f.x, b - f.y) < k + r + 0.22:
                        return False
        busy.setdefault((x, y), []).append((p.x, p.y, r))
        return True

    prepare(pavement)
    prepare(street)
    quiet = {
        "Mount Street",
        "Chiltern Street",
        "Queen's Gate Terrace",
        "Montagu Square",
        "Ennismore Gardens",
        "Charles Street",
        "Upper Brook Street",
        "Connaught Street",
        "Beaufort Gardens",
        "Beauchamp Place",
    }
    # Filter unmapped split carriageways and keep sightlines clear of side roads.
    reservations = []
    crossings = []
    for j, (x, y, lights) in enumerate(points["crossings"]):
        p = Point(x, y)
        n, w, c = transit[index.nearest(p)]
        if (
            not (-7478 < x < -3578 and -1840 < y < 1700)
            or c.distance(p) > 0.62
            or w < 3
            or c.length < 5
            or n in ("Regent Street", "Pall Mall")
        ):
            continue
        mid = station(c, c.project(p))
        f = Frame(mid.x, mid.y, mid.a, key=47000 + j)
        if any(contains_xy(street, *f.p(k, s * (w + 0.69))[:2]) for k in (-2.2, 0, 2.2) for s in (-1, 1)):
            continue
        if any(t.distance(p) < 4.28 for t in reservations):
            continue
        if not all(contains_xy(street, *f.p(0, s * (w - 0.1))[:2]) for s in (-1, 1)):
            continue
        crosswalk(f, w, lights, j, fit)
        reservations.append(rect(f, 0, 0, 4.88, 2 * w + 0.7))
        crossings.append((f, w))
        counts["signalised" if lights else "zebra"] += 1
    gaps = unary_union(reservations)
    prepare(gaps)
    kerb = street.buffer(0.247, quad_segs=1).difference(street).intersection(pavement).difference(gaps)
    kerbs(kerb, 0.241)
    clear = [rect(f, 0, 0, 6.56, 2 * w + 0.7) for f, w in crossings]
    gaps = unary_union(clear + approaches(crossings, street, gaps, counts))
    prepare(gaps)
    # The entire surface follows junction returns. Limit no-parking paint to
    # prominent roads and use the real edge through bends and bell mouths.
    primary = unary_union(
        [
            c.buffer(w + 0.016, quad_segs=1)
            for n, w, c in transit
            if n in MAIN | quiet and n not in ("Regent Street", "Pall Mall")
        ]
    )
    bays = []
    from ned_street import taxi

    for n, w, c in transit:
        if c.length < 12 or n in ("Regent Street", "Pall Mall"):
            continue
        if w >= 3.3:
            for d in range(5, int(c.length - 3), 9):
                f = station(c, d)
                if not gaps.intersects(rect(f, 0, 0, 6.4, 0.16)) and not any(
                    contains_xy(street, *f.p(0, s * (w + 0.65))[:2]) for s in (-1, 1)
                ):
                    panel(f, 0, 0, 2.86, 0.116, 0.155, WHITE)
        if n not in MAIN | quiet:
            continue
        for d in range(13, int(c.length - 5), 29):
            f = station(c, d)
            for s in (-1, 1):
                g = f.child(0, s * (w - 0.227))
                if contains_xy(street, *f.p(0, s * (w + 0.42))[:2]) or gaps.intersects(Point(g.x, g.y)):
                    continue
                gully(g)
                counts["gullies"] += 1
        # Give the stone courses beside the longest straight runs their street bearing.
        for a, b in zip(c.coords, list(c.coords)[1:]):
            length = hypot(b[0] - a[0], b[1] - a[1])
            if length < 9:
                continue
            theta = atan2(b[1] - a[1], b[0] - a[0])
            f = Frame(
                (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, theta, key=61000 + round((theta % pi) * 360 / pi)
            )
            for s in (-1, 1):
                slab = rect(f, 0, s * (w + 1.06), length - 0.03, 2.0)
                if street.intersects(slab) or not pavement.contains(slab):
                    slab = slab.intersection(pavement).difference(street)
                for strip in pieces(slab):
                    cap(plan(strip, 0.228), PAVING, f.key)
        if n in quiet and c.length > 39 and w >= 3.3:
            for d in range(15, int(c.length - 9), 16):
                f = station(c, d)
                s = 1 if int(c.length) % 2 else -1
                if contains_xy(street, *f.p(0, s * (w + 1.06))[:2]) or gaps.intersects(
                    rect(f, 0, s * (w - 1), 14, 2)
                ):
                    continue
                # Short, broken white dividers for a pair of bays.
                for i in range(12):
                    panel(f, i - 5.5, s * (w - 2.12), 0.566, 0.079, 0.155, WHITE)
                for x in (-6, 0, 6):
                    panel(f, x, s * (w - 1.43), 0.08, 1.38, 0.155, WHITE)
                bays.append(rect(f, 0, s * (w - 1.07), 12.19, 2.21))
                if w > 3.3 and counts["bays"] % 14 == 0:
                    taxi(f.child(3.1, s * (w - 1.13), 0 if s == 1 else pi, 0.152, key=53123 + counts["bays"]))
                    counts["cabs"] += 1
                counts["bays"] += 2
    breaks = unary_union([gaps, *bays, *clearways])
    for inset in (0.369, 0.568):
        channel = street.buffer(-inset, quad_segs=2)
        edge = channel.difference(channel.buffer(-0.091, quad_segs=2))
        face(edge.intersection(primary).difference(breaks), 0.156, YELLOW)

    covered = {tuple(p) for p in points["shelters"]}
    for label, build, radius in [("stops", stop, 0.46), ("posts", postbox, 0.41), ("cycles", hoops, 1.38)]:
        for i, (x, y) in enumerate(points[label]):
            p = Point(x, y)
            n, w, c = transit[index.nearest(p)]
            if c.distance(p) > w + 4.4 or n not in MAIN | quiet and label == "cycles":
                continue
            q = station(c, c.project(p))
            s = 1 if (y - q.y) * q.c - (x - q.x) * q.s > 0 else -1
            f = q.child(
                0, s * max(w + 0.81, min(w + 1.48, c.distance(p))), 0 if s == 1 else pi, 0.224, key=54500 + i
            )
            if label == "posts":
                f = f.child(0, 0, pi / 2)
            if fit(f, radius):
                build(f)
                counts[label] += 1
                if label == "stops" and (x, y) in covered:
                    for dx in (-3.2, 3.2):
                        t = f.child(dx, 0.38)
                        shelter = rect(t, 0, 0, 4.47, 1.96)
                        if (
                            not pavement.covers(shelter)
                            or street.intersects(shelter)
                            or len(plots.query(shelter, predicate="dwithin", distance=1.43))
                            or gaps.intersects(shelter)
                            or not fit(t, 2.22)
                        ):
                            continue
                        brompton_road.shelter(t)
                        counts["shelters"] += 1
                        break
    for n, w, c in transit:
        if n in quiet:
            for d in range(14, int(c.length - 5), 28):
                f = station(c, d)
                s = 1 if d % 56 == 14 else -1
                t = f.child(0, s * (w + 0.84), 0, 0.221, key=44245 + d)
                if fit(t, 0.44):
                    lamp(t)
    print("Kerbs and crossings", dict(counts), flush=True)
