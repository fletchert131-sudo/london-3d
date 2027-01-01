"""Mapped crossings, stops, posts and light pools for populated high streets."""

import json
from math import atan2, cos, hypot, pi, sin

import numpy as np
import shapely as sh
from bank_forms import Frame
from district import MAIN, MOTOR, data, limits
from lettering import letters
from mesh import root
from retailers import PRIORITY


def run(survey=None):
    from fixtures import Positions

    rack = survey if survey is not None else Positions()
    from kiln_road import SIGNAL_CROSSING, SIGNALS

    _, mask = limits()
    d = data()
    records = [
        (sh.LineString(p), w, k, n)
        for i, p, w, k, n, l, b, o in d["roads"]
        if k in MOTOR
    ]
    tree = sh.STRtree([a[0] for a in records])
    centres = [
        (k, x, y, u)
        for k, x, y, u, n in d["points"]
        if k in ("traffic_signals", "bus_stop", "crossing", "street_lamp")
    ]
    nearest = tree.nearest(sh.points([(x, y) for k, x, y, u in centres]))
    hot = np.zeros((4160, 4480, 2), np.uint8)
    grid = np.mgrid[-3:4, -3:4]

    def pool(x, y, c, v, span):
        X, Y = (x + 12000) * 0.2 - 0.5, (10500 - y) * 0.2 - 0.5
        u, t = int(X), int(Y)
        if u < 3 or t < 3 or u >= 4477 or t >= 4157:
            return
        samples = grid[0] + (t - Y)
        about = grid[1] + (u - X)
        q = (v * np.exp(-span * (samples * samples + about * about))).astype(np.uint8)
        tile = hot[t - 3 : t + 4, u - 3 : u + 4, c]
        np.maximum(tile, q, out=tile)

    def post(f, x, y, h, t, m):
        base = f.child(x, y)
        for theta in (0, pi / 2):
            u = base.child(0, 0, theta)
            u.face(
                (-t, 0, 0.086), (t, 0, 0.086), (0.64 * t, 0, h), (-0.64 * t, 0, h), m
            )

    def light(f, detail):
        if detail:
            # The inferred island column at Camden Lock sits under the new
            # railway deck. Leave clearance below the crossbeams at 5.22 m.
            drop = 2.55 if hypot(f.x + 4253.39, f.y - 3541.20) < 0.25 else 0.0
            f.lathe(
                0,
                0,
                [
                    (0.09, 0.148),
                    (0.39, 0.153),
                    (0.47, 0.116),
                    (1.34, 0.114),
                    (1.46, 0.078),
                    (6.87 - drop, 0.052),
                ],
                124,
                6,
            )
            f.rail((0, 0, 6.77 - drop), (0, 1.02, 7.01 - drop), 0.092, 124)
            f.block(0, 1.22, 7.01 - drop, 0.335, 0.746, 0.128, 118)
            f.block(0, 1.22, 6.978 - drop, 0.27, 0.592, 0.048, 123)
        else:
            post(f, 0, 0, 6.53, 0.082, 124)
            f.face((0, 0, 6.42), (0, 0.63, 6.69), (0, 0.63, 6.774), (0, 0, 6.53), 124)
            f.face(
                (-0.148, 0.49, 6.695),
                (0.148, 0.49, 6.695),
                (0.148, 1.09, 6.695),
                (-0.148, 1.09, 6.695),
                123,
            )
            f.face(
                (-0.18, 0.46, 6.785),
                (0.18, 0.46, 6.785),
                (0.18, 1.13, 6.785),
                (-0.18, 1.13, 6.785),
                118,
            )
        pool(*f.p(0, 1.4)[:2], 0, 230, 0.44)

    for key, x, y, a, w, r, k, t, style in json.loads(
        (root / "Model/outer-fronts.json").read_bytes()
    ):
        pool(x - 1.46 * cos(a), y - 1.46 * sin(a), 1, 247, 0.88)
    lamps = crossings = stops = signals = 0
    for (k, x, y, u), j in zip(centres, nearest):
        if sh.contains_xy(mask, x, y):
            continue
        g, w, kind, n = records[j]
        principal = kind in MAIN or n in PRIORITY
        point = sh.Point(x, y)
        t = g.project(point)
        foot = g.interpolate(t)
        diff = point.distance(foot)
        if diff > 19.0 and k != "street_lamp":
            continue
        a, b = g.interpolate(max(0, t - 1.25)), g.interpolate(min(t + 1.25, g.length))
        theta = atan2(b.y - a.y, b.x - a.x)
        focus = n in PRIORITY
        f = Frame(x, y, theta, key=59701)
        if k == "street_lamp":
            # The bracket should reach in over the carriageway even on
            # the far side of a way drawn in the opposite direction.
            if (foot.y - y) * cos(theta) - (foot.x - x) * sin(theta) < 0:
                f = f.child(0, 0, pi)
            f = rack(f, "lamp", focus)
            if f is None:
                continue
            light(f, focus)
            lamps += 1
        elif k == "bus_stop":
            if diff < w - 0.18 or diff > w + 4.5:
                continue
            canopy = focus and diff > w + 0.75 and hypot(x + 2126, y + 5306) > 14
            f = rack(f, "stop", canopy)
            if f is None:
                continue
            # Fulham Broadway. At this pinch point the mapped flag sits in
            # the walking line. Set its base just behind the built kerb.
            if (x, y) == (-7639.48, -3318.17):
                f = Frame(-7641.02, -3319.28, theta, key=f.key)
                canopy = False
            # Fit the pole beneath the flag. Both faces of the timetable
            # case clear the pole when viewed obliquely from the pavement.
            post(f, 0, 0, 2.52, 0.05, 132)
            f.block(0, 0, 2.51, 0.53, 0.022, 0.75, 128)
            f.block(0, 0, 1.07, 0.346, 0.11, 0.61, 115)
            for side in (-1, 1):
                f.face(
                    (-0.265, side * 0.014, 3.03),
                    (0.265, side * 0.014, 3.03),
                    (0.265, side * 0.014, 3.26),
                    (-0.265, side * 0.014, 3.26),
                    129,
                )
            if canopy and rack.shelter:
                f.block(1.9, 0, 2.32, 3.36, 0.97, 0.088, 124)
                f.block(1.9, 0, 2.396, 3.38, 1, 0.035, 129)
                for offset in (0.42, 3.38):
                    post(f, offset, 0, 2.45, 0.061, 124)
                f.block(1.96, 0.06, 0.56, 2.25, 0.357, 0.071, 129)
                for offset in (1.06, 2.87):
                    f.block(offset, 0, 0.13, 0.11, 0.28, 0.48, 124)
            # Give every flag a post to the top, a colour ring, the bar
            # across its centre, and a timetable in a recessed frame.
            f.face(
                (0, -0.032, 2.52),
                (0, 0.032, 2.52),
                (0, 0.032, 3.264),
                (0, -0.032, 3.264),
                132,
            )
            for sign in (-1, 1):
                g = f.child(0, sign * 0.023, -pi * 0.5 * sign)
                g.disk(-0.006, 0, 3.145, 0.091, 128, 12)
                g.disk(-0.008, 0, 3.145, 0.064, 129, 12)
                g.face(
                    (-0.011, -0.115, 3.126),
                    (-0.011, 0.115, 3.126),
                    (-0.011, 0.115, 3.164),
                    (-0.011, -0.115, 3.164),
                    128,
                )
                g.face(
                    (-0.014, -0.242, 2.773),
                    (-0.014, 0.242, 2.773),
                    (-0.014, 0.242, 2.815),
                    (-0.014, -0.242, 2.815),
                    124,
                )
                if focus:
                    letters(
                        g, "BUS STOP", -0.007, 0, 2.91, 0.396, 0.064, 124, weight=0.16
                    )
                g = f.child(0, sign * 0.057, -pi * 0.5 * sign)
                g.face(
                    (-0.012, -0.136, 1.115),
                    (-0.012, 0.136, 1.115),
                    (-0.012, 0.136, 1.642),
                    (-0.012, -0.136, 1.642),
                    132,
                )
                for r in range(4):
                    u = 1.177 + 0.106 * r
                    g.face(
                        (-0.015, -0.113, u),
                        (-0.015, 0.113, u),
                        (-0.015, 0.113, u + 0.018),
                        (-0.015, -0.113, u + 0.018),
                        124,
                    )
                g.face(
                    (-0.016, -0.136, 1.553),
                    (-0.016, 0.136, 1.553),
                    (-0.016, 0.136, 1.642),
                    (-0.016, -0.136, 1.642),
                    129,
                )
            stops += 1
        elif k == "traffic_signals":
            if not principal or (x, y) in SIGNALS:
                continue
            f = Frame(foot.x, foot.y, theta, key=59702).child(-1.62, w + 0.48)
            if sh.contains_xy(mask, f.x, f.y):
                continue
            f = rack(f, "signal", focus)
            if f is None:
                continue
            post(f, 0, 0, 3.177, 0.067, 124)
            # Recessed circular lenses in a contrast board with projecting
            # visors. The facing axis is -x. Leave the dark lenses in place.
            f.block(0, 0, 2.037, 0.192, 0.354, 0.953, 124)
            for z in (2.061, 2.973):
                f.face(
                    (-0.099, -0.189, z - 0.019),
                    (-0.099, 0.189, z - 0.019),
                    (-0.099, 0.189, z + 0.019),
                    (-0.099, -0.189, z + 0.019),
                    132,
                )
            for side in (-1, 1):
                f.face(
                    (-0.099, 0.17 * side, 2.061),
                    (-0.099, 0.189 * side, 2.061),
                    (-0.099, 0.189 * side, 2.976),
                    (-0.099, 0.17 * side, 2.976),
                    132,
                )
            for z in (2.234, 2.516, 2.798):
                live = z == (2.798 if j % 2 else 2.234)
                f.disk(
                    -0.103, 0, z, 0.097, (125 if j % 2 else 126) if live else 130, 12
                )
                # Half-cowl. The rim tucks into the dark backing plate.
                for step in range(4):
                    lo = step * pi / 4
                    hi = (step + 1) * pi / 4
                    f.face(
                        (-0.098, 0.117 * cos(lo), z + 0.117 * sin(lo)),
                        (
                            -0.184 - 0.071 * sin(lo),
                            0.117 * cos(lo),
                            z + 0.117 * sin(lo),
                        ),
                        (
                            -0.184 - 0.071 * sin(hi),
                            0.117 * cos(hi),
                            z + 0.117 * sin(hi),
                        ),
                        (-0.098, 0.117 * cos(hi), z + 0.117 * sin(hi)),
                        124,
                    )
            signals += 1
        elif k == "crossing" and (x, y) == SIGNAL_CROSSING:
            # Keep Kiln Theatre's manually positioned pair of hooded signals,
            # road studs and pads together. All other sites use crossings.py.
            crossings += 1
            for sign in (-1, 1):
                f.face(
                    (-1.56, w * sign, 0.166),
                    (1.56, w * sign, 0.166),
                    (1.56, (w + 0.87) * sign, 0.166),
                    (-1.56, (w + 0.87) * sign, 0.166),
                    109,
                )
                for r in range(-int(w / 0.71), int(w / 0.71) + 1):
                    f.face(
                        (sign * 1.69, r * 0.71 - 0.063, 0.161),
                        (sign * 1.825, r * 0.71 - 0.063, 0.161),
                        (sign * 1.825, r * 0.71 + 0.063, 0.161),
                        (sign * 1.69, r * 0.71 + 0.063, 0.161),
                        107,
                    )
    for g, w, k, n in records:
        if k not in MAIN:
            continue
        for distance in np.arange(15, g.length - 6, 32):
            p = g.interpolate(distance)
            b = g.interpolate(distance + 1)
            a = atan2(b.y - p.y, b.x - p.x)
            f = Frame(p.x, p.y, a, key=59703).child(0, -w - 0.64)
            if sh.contains_xy(mask, f.x, f.y):
                continue
            f = rack(f, "inferred", n in PRIORITY)
            if f is None:
                continue
            light(f, n in PRIORITY)
            lamps += 1
    if survey is not None:
        return
    rack.complete()
    hot.tofile(root / "Model/Outer/glow.bin")
    print(
        "Lighting columns",
        lamps,
        "crossings",
        crossings,
        "bus stops",
        stops,
        "traffic lights",
        signals,
    )
