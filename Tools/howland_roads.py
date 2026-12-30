"""Carriageway finishes and small fittings around the BT Tower.
Paint and furniture are a visual interpretation, never a traffic plan.
"""

import json
from math import pi
import shapely as sh

from bank_forms import Frame, RED
from bank_street import bollard
from cheapside import bicycle
from fleet import face, rect
from mesh import root
from lettering import letters
from wren import block

items = json.loads((root / "Model/howland.json").read_text())
cross_types = {i: t for kind, x, y, t, _, i in items if kind == "crossing"}
district = sh.box(-3900, 1198, -3580, 1381)


def postbox(f):
    # Cast-iron foot, pillar, overhanging cap, brass flap and timetable.
    f.lathe(0, 0, [(0.216, 0.313), (0.273, 0.315), (0.319, 0.28), (0.493, 0.28), (0.519, 0.264)], 178, 18)
    f.lathe(
        0,
        0,
        [
            (0.51, 0.269),
            (1.548, 0.269),
            (1.579, 0.277),
            (1.643, 0.285),
            (1.679, 0.322),
            (1.726, 0.322),
            (1.747, 0.284),
            (1.788, 0.252),
            (1.845, 0.057),
            (1.846, 0),
        ],
        RED,
        24,
    )
    for z, r, h in [(0.564, 0.277, 0.042), (1.523, 0.276, 0.033), (1.655, 0.322, 0.033)]:
        f.lathe(0, 0, [(z, r - 0.015), (z + 0.009, r), (z + h, r), (z + h + 0.011, r - 0.022)], RED, 24)
    block(f, -0.223, 0, 1.32, 0.38, 0.062, 0.169, RED)
    block(f, -0.29, 0, 1.372, 0.329, 0.014, 0.063, 178)
    block(f, -0.283, 0, 1.436, 0.36, 0.063, 0.023, RED)
    block(f, -0.257, 0, 0.967, 0.201, 0.026, 0.261, 255)
    for k in range(7):
        block(f, -0.285, 0, 1.01 + 0.026 * k, 0.143, 0.006, 0.006, 178)
    letters(f, "POST", -0.287, 0, 1.225, 0.173, 0.054, 254)
    letters(f, "ER", -0.278, 0, 0.729, 0.147, 0.124, 254, serif=True)


def bench(g):
    for x in (-0.684, 0.684):
        for y in (-0.211, 0.211):
            g.rail((x, y, 0.22), (x, y, 0.679), 0.051, 178)
        g.rail((x, -0.246, 0.663), (x, 0.244, 0.663), 0.06, 178)
        g.rail((x, 0.19, 0.652), (x, 0.286, 1.082), 0.046, 178)
        g.rail((x, -0.107, 0.654), (x, -0.107, 0.841), 0.037, 178)
        g.rail((x, -0.12, 0.84), (x, 0.215, 0.84), 0.041, 178)
    for k in range(5):
        g.block(0, -0.19 + k * 0.095, 0.676, 1.818, 0.078, 0.044, 179)
    for k in range(3):
        g.block(0, 0.215 + k * 0.021, 0.796 + k * 0.109, 1.818, 0.041, 0.082, 179)


def stand(g):
    for dx in [-0.42, 0.42]:
        g.rail((dx, 0, 0.224), (dx, 0, 0.928), 0.048, 227)
        g.rail((dx, 0, 0.928), (dx * 0.82, 0, 1.012), 0.048, 227)
    g.rail((-0.345, 0, 1.012), (0.345, 0, 1.012), 0.048, 227)
    g.rail((-0.42, 0, 0.628), (0.42, 0, 0.628), 0.041, 228)


def fittings(lines, idx, foot, fit, trace):
    count = {}
    for kind, x, y, _, capacity, i in items:
        if kind not in ("post_box", "bench", "bicycle_parking", "waste_basket"):
            continue
        pt = sh.Point(x, y)
        _, n, r, _, line = lines[idx.nearest(pt)]
        g = trace(line, line.project(pt), i)
        side = 1 if g.c * (y - g.y) - g.s * (x - g.x) > 0 else -1
        f = Frame(x, y, g.a + (pi if side < 0 else 0), key=i % 65521)
        # Test the actual footprint. Slide only along a short kerb normal when a
        # mapped fitting coincides with the simplified edge of the carriageway.
        installed = False
        for shift in (0, 0.45, 0.91, 1.36, -0.44, -0.94):
            if installed:
                break
            h = f.child(0, shift)
            length, width = (
                (1.87, 0.75)
                if kind == "bench"
                else (1.85, 1.71)
                if kind == "bicycle_parking"
                else (0.73, 0.73)
            )
            if not foot.contains(rect(h, 0, 0, length, width)) or not fit(
                sh.Point(h.x, h.y), width * 0.51, 1.44
            ):
                continue
            if kind == "post_box":
                postbox(h.child(0, 0, pi / 2))
            if kind == "bench":
                bench(h)
            if kind == "waste_basket":
                h.lathe(
                    0,
                    0,
                    [(0.217, 0.269), (0.299, 0.316), (0.92, 0.316), (1.021, 0.319), (1.065, 0.228)],
                    178,
                    12,
                )
                h.lathe(0, 0, [(0.852, 0.321), (0.889, 0.321)], 254, 12)
                h.lathe(0, 0, [(1.057, 0.229), (1.028, 0.158), (0.92, 0.157)], 178, 12)
            if kind == "bicycle_parking":
                stands = min(4, max(1, int(capacity or 4) // 2))
                for j in range(stands):
                    s = h.child((j - (stands - 1) / 2) * 0.889, 0, 1.16)
                    if not foot.contains(rect(s, 0, 0, 1.73, 0.72)):
                        continue
                    stand(s)
                    if j % 2 == 0:
                        bicycle(s.child(0, -0.159, 0, 0.23))
            installed = True
            count[kind] = count.get(kind, 0) + 1
    print("Mapped street fittings", count)


def arrows(f):
    # Direction follows the one-way line. Paint is a few millimetres
    # above the aggregate. Two tapering cuts along the arrow head.
    face(rect(f, -0.39, 0, 2.68, 0.165), 0.186, 107)
    face(
        sh.Polygon(
            [
                f.p(x, y)[:2]
                for x, y in [(1.77, 0), (0.366, 0.466), (0.726, 0.044), (0.726, -0.044), (0.366, -0.466)]
            ]
        ),
        0.187,
        107,
    )


def dress(lines, idx, foot, roads, fit, trace):
    fittings(lines, idx, foot, fit, trace)
    paint = grates = posts = 0
    names = {
        "Fitzroy Street",
        "Howland Street",
        "Cleveland Street",
        "Charlotte Street",
        "Whitfield Street",
        "Maple Street",
    }
    avoid = [sh.Point(x, y) for kind, x, y, *_ in items if kind == "crossing"]
    routes = {n: sh.line_merge(sh.union_all([l for _, k, _, _, l in lines if n == k])) for n in names}
    junc = []
    for t, n in enumerate(sorted(names)):
        for k in sorted(names)[t + 1 :]:
            junc.extend(sh.get_parts(routes[n].intersection(routes[k])))
    # Keep white arrows away from mapped crossings. Place gully frames and
    # individual curb joints along both sides of each real road segment.
    painted = []
    for i, n, r, one, line in lines:
        if n not in names or not line.intersects(district):
            continue
        for j in range(11, int(line.length) - 6, 39):
            pt = line.interpolate(j)
            if not district.contains(pt) or any(pt.distance(p) < 8.4 for p in avoid + junc):
                continue
            g = trace(line, j, i)
            if not roads.contains(rect(g, 0, 0, 4.5, 2 * r - 0.51)):
                continue
            if one and all(pt.distance(p) > 25 for p in painted):
                arrows(g)
                paint += 1
                painted.append(pt)
        for j in range(1, int(line.length), 1):
            pt = line.interpolate(j)
            if not district.contains(pt) or any(pt.distance(p) < 4.2 for p in junc):
                continue
            g = trace(line, j, i)
            for side in [-1, 1]:
                f = g.child(0, 0, pi if side < 0 else 0)
                joint = rect(f, 0, r + 0.128, 0.018, 0.233)
                if not foot.contains(joint):
                    continue
                face(joint, 0.246, 110)
                if j % 13 == 4:
                    # Tapered scupper mouth in the gutter with seven bars.
                    if not roads.contains(rect(f, 0, r - 0.265, 0.706, 0.48)):
                        continue
                    face(rect(f, 0, r - 0.185, 0.702, 0.302), 0.171, 110)
                    for a in range(7):
                        face(rect(f, (a - 3) * 0.088, r - 0.173, 0.038, 0.233), 0.174, 113)
                    grates += 1
                if j % 16 == 3:
                    a = rect(f, 0, r + 1.34, 1.03, 0.62)
                    if foot.contains(a):
                        face(a, 0.237, 110)
                        for z in [-0.251, 0.251]:
                            face(rect(f, z, r + 1.34, 0.461, 0.535), 0.239, 106)
                if j % 24 == 8 and not any(pt.distance(p) < 4.7 for p in avoid):
                    for a in (-1, 1):
                        o = sh.Point(f.p(a * 0.96, r + 0.661)[:2])
                        if fit(o, 0.193, 1.62):
                            bollard(f, a * 0.96, r + 0.661)
                            posts += 1
    print("Tower quarter arrows, scuppers, bollards", paint, grates, posts)


def crossing(g, r, kind, roads, foot, fit):
    # Unmarked crossings have flush contrasting stone, tactile pads and
    # small kerbside posts. Keep the carriageway free of crossing paint.
    for k in (0, pi):
        f = g.child(0, 0, k)
        if foot.contains(rect(f, 0, r + 1.033, 2.716, 1.416)):
            face(rect(f, 0, r + 1.015, 2.698, 1.334), 0.242, 109)
            face(rect(f, 0, r + 0.15, 2.66, 0.24), 0.248, 106)
            for side in [-1, 1]:
                pt = sh.Point(f.p(side * 1.597, r + 0.651)[:2])
                if fit(pt, 0.199, 1.27):
                    bollard(f, side * 1.597, r + 0.651)
    if kind == "marked":
        for edge in [-1, 1]:
            for t in range(7):
                x = edge * 1.697
                s = rect(g, x, (t - 3) * 0.562, 0.173, 0.18)
                if roads.contains(s):
                    face(s, 0.188, 107)
        for s in (-1, 1):
            f = g.child(0, 0, pi if s == -1 else 0)
            if roads.contains(rect(f, -2.45, 0, 0.222, 2 * r - 0.44)):
                face(rect(f, -2.45, 0, 0.212, 2 * r - 0.55), 0.184, 107)
            if roads.contains(rect(f, 0, r - 0.76, 2.757, 0.407)):
                t = f.child(0, r - 0.76, -pi / 2)
                letters(t, "LOOK RIGHT", -0.183, 0, 0.188, 2.411, 0.382, 107, road=True, weight=0.12)
