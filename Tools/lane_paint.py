"""White road paint on mapped lane centres. Positive local Y is the driver's left."""

import json
from math import pi

from bank_forms import WHITE, Frame
from fleet import rect
from mesh import cap, pieces, plan, root
from route import station
from shapely import LineString, Polygon, contains_xy, unary_union

SIGNS = {"left", "through", "right"}
LANE_KEY = 60550
ARROW_KEY = 60551


def lookup():
    rows = json.loads((root / "Model/directions.json").read_bytes())["lanes"]
    return {(name, w, tuple(a), tuple(b)): (one, count, f, r) for _, name, w, a, b, one, count, f, r in rows}


def arrow(f, turns, stretch):
    # Bull-nosed stem, swept branch and triangular head, united before packing.
    def path(coords):
        return LineString(coords).buffer(0.087, quad_segs=3, join_style="round")

    forms = []
    if "through" in turns:
        forms += [path([(-2.1, 0), (1.16, 0)]), Polygon([(2.1, 0), (0.88, 0.36), (1.08, 0), (0.88, -0.36)])]
    for s, label in [(1, "left"), (-1, "right")]:
        if label in turns:
            tip = 0.18 if "through" in turns else 1.06
            forms += [
                path(
                    [
                        (-2.1, 0),
                        (tip - 0.59, 0),
                        (tip - 0.31, 0.052 * s),
                        (tip - 0.1, 0.19 * s),
                        (tip, 0.49 * s),
                    ]
                ),
                Polygon(
                    [(tip, 1.055 * s), (tip + 0.407, 0.326 * s), (tip, 0.439 * s), (tip - 0.411, 0.326 * s)]
                ),
            ]
    for p in pieces(unary_union(forms)):
        coords = [[f.p(x, y * stretch, z) for x, y, z in ring] for ring in plan(p, 0.155)]
        cap(coords, WHITE, ARROW_KEY)


def divide(n, w, c, entry, street, gaps, counts, paint):
    one, lanes, forward, reverse = entry
    counts["matched"] += 1
    if lanes == 1:
        counts["single lane"] += 1
        return
    if 2 * w / lanes < 2.35:
        lanes, forward, reverse = 2, "", ""
    width = 2 * w / lanes
    for d in range(5, int(c.length - 3), 9):
        f = station(c, d)
        if any(contains_xy(street, *f.p(0, s * (w + 0.65))[:2]) for s in (-1, 1)):
            continue
        for j in range(1, lanes):
            y = w - j * width
            if gaps.intersects(rect(f, 0, y, 6.4, 0.21)):
                continue
            t = f.child(0, y, key=LANE_KEY)
            if not street.contains(rect(t, 0, 0, 3.2, 0.35)):
                continue
            centre = not one and 2 * j == lanes
            paint(t, 0, 0, 2.86 if centre else 2.06, 0.116 if centre else 0.098, 0.155, WHITE)
            counts["lane dashes"] += 1
    for forward_travel, order in [(True, forward), (False, reverse)]:
        if not order or one and not forward_travel:
            continue
        moves = order.split("|")
        if (one and len(moves) != lanes) or (not one and len(moves) * 2 != lanes):
            continue
        # One group before the junction. Move upstream as a group if a
        # crossing or zigzags occupy the first choice of position.
        for distance in (10, 16, 22, 28, 34, 40):
            if distance + 4 > c.length:
                break
            d = c.length - distance if forward_travel else distance
            q = station(c, d)
            f = Frame(q.x, q.y, q.a + (0 if forward_travel else pi))
            patch = rect(f, 0, 0, 5.5, 2 * w - 1.64)
            if gaps.intersects(patch) or not street.contains(patch):
                continue
            if any(contains_xy(street, *f.p(k, s * (w + 0.66))[:2]) for s in (-1, 1) for k in (-2, 0, 2)):
                continue
            for j, move in enumerate(moves):
                turns = set(move.split(";"))
                if not turns or not turns <= SIGNS:
                    continue
                # The checked patch ends 82 cm from the kerb. Keep turn
                # tips inside it and leave clearance at the lane divider.
                left = w - j * width - (0.82 if j == 0 else 0.16)
                right = w - (j + 1) * width + (0.82 if j == lanes - 1 else 0.16)
                y = (left + right) * 0.5
                t = f.child(0, y)
                arrow(t, turns, min(1.0, (left - right) / 2.13))
                counts["direction arrows"] += 1
                counts["on " + n] += 1
            break
