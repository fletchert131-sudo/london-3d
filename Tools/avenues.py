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


def run():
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
            f.lathe(
                0,
                0,
                [
                    (0.09, 0.148),
                    (0.39, 0.153),
                    (0.47, 0.116),
                    (1.34, 0.114),
                    (1.46, 0.078),
                    (6.87, 0.052),
                ],
                124,
                6,
            )
            f.rail((0, 0, 6.77), (0, 1.02, 7.01), 0.092, 124)
            f.block(0, 1.22, 7.01, 0.335, 0.746, 0.128, 118)
            f.block(0, 1.22, 6.978, 0.27, 0.592, 0.048, 123)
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
    used = set()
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
            light(f, focus)
            lamps += 1
        elif k == "bus_stop":
            if diff < w - 0.18 or diff > w + 4.5:
                continue
            # Fit the pole beneath the flag. Both faces of the timetable
            # case clear the pole when viewed obliquely from the pavement.
            post(f, 0, 0, 2.52, 0.05, 124)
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
            if focus and diff > w + 0.75 and hypot(x + 2126, y + 5306) > 14:
                f.block(1.9, 0, 2.32, 3.36, 0.97, 0.088, 124)
                f.block(1.9, 0, 2.396, 3.38, 1, 0.035, 129)
                for offset in (0.42, 3.38):
                    post(f, offset, 0, 2.45, 0.061, 124)
                f.block(1.96, 0.06, 0.56, 2.25, 0.357, 0.071, 129)
                for offset in (1.06, 2.87):
                    f.block(offset, 0, 0.13, 0.11, 0.28, 0.48, 124)
            if focus:
                for sign in (-1, 1):
                    g = f.child(0, sign * 0.023, -pi * 0.5 * sign)
                    g.disk(-0.006, 0, 3.145, 0.091, 128, 12)
                    g.disk(-0.008, 0, 3.145, 0.064, 129, 12)
                    g.block(-0.011, 0, 3.127, 0.012, 0.231, 0.038, 128)
                    letters(
                        g, "BUS STOP", -0.007, 0, 2.91, 0.396, 0.064, 124, weight=0.16
                    )
                    g.block(-0.014, 0, 2.794, 0.015, 0.485, 0.042, 124)
                    g = f.child(0, sign * 0.057, -pi * 0.5 * sign)
                    for r in range(4):
                        for k in (-1, 1):
                            g.block(
                                -0.012,
                                k * 0.076,
                                1.186 + 0.106 * r,
                                0.012,
                                0.106,
                                0.011,
                                124,
                            )
                            g.block(
                                -0.012,
                                k * 0.076,
                                1.155 + 0.106 * r,
                                0.012,
                                0.126,
                                0.009,
                                118,
                            )
            stops += 1
        elif k == "traffic_signals":
            if not principal or (x, y) in SIGNALS:
                continue
            f = Frame(foot.x, foot.y, theta, key=59702).child(-1.62, w + 0.48)
            if sh.contains_xy(mask, f.x, f.y):
                continue
            post(f, 0, 0, 3.22, 0.064, 124)
            f.block(0, 0, 2.08, 0.188, 0.291, 0.846, 124)
            for z in (2.24, 2.51, 2.78):
                mat = (125 if j % 2 else 126) if z == (2.78 if j % 2 else 2.24) else 124
                f.face(
                    (-0.107, -0.072, z - 0.073),
                    (-0.107, 0.072, z - 0.073),
                    (-0.107, 0.072, z + 0.073),
                    (-0.107, -0.072, z + 0.073),
                    mat,
                )
            signals += 1
        elif k == "crossing" and diff < 0.56 and w >= 2.15:
            cell = (round(x / 3), round(y / 3))
            if cell in used:
                continue
            used.add(cell)
            crossings += 1
            for sign in (-1, 1):
                f.face(
                    (-1.56, w * sign, 0.166),
                    (1.56, w * sign, 0.166),
                    (1.56, (w + 0.87) * sign, 0.166),
                    (-1.56, (w + 0.87) * sign, 0.166),
                    109,
                )
                # Kiln Theatre keeps the mapped studs and tactile pads. Its
                # two hooded signals and opposing stop bars follow the taper.
                if (
                    u in ("traffic_signals", "pelican", "toucan")
                    and (x, y) != SIGNAL_CROSSING
                ):
                    f.face(
                        (sign * 2.46, 0, 0.169),
                        (sign * 2.69, 0, 0.169),
                        (sign * 2.69, sign * w, 0.169),
                        (sign * 2.46, sign * w, 0.169),
                        107,
                    )
            if u == "zebra":
                for r in range(-int(w / 0.94), int(w / 0.94) + 1):
                    f.face(
                        (-1.8, r * 0.94 - 0.221, 0.163),
                        (1.8, r * 0.94 - 0.221, 0.163),
                        (1.8, r * 0.94 + 0.221, 0.163),
                        (-1.8, r * 0.94 + 0.221, 0.163),
                        107,
                    )
                for s in (-1, 1):
                    f.block(-1.68 * s, (w + 0.47) * s, 0.09, 0.089, 0.089, 2.31, 124)
                    f.ball(
                        -1.68 * s, (w + 0.47) * s, 2.5, 0.125, 0.125, 0.125, 127, 6, 3
                    )
            elif principal:
                for s in (-1, 1):
                    for r in range(-int(w / 0.71), int(w / 0.71) + 1):
                        f.face(
                            (s * 1.69, r * 0.71 - 0.063, 0.161),
                            (s * 1.825, r * 0.71 - 0.063, 0.161),
                            (s * 1.825, r * 0.71 + 0.063, 0.161),
                            (s * 1.69, r * 0.71 + 0.063, 0.161),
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
            light(f, n in PRIORITY)
            lamps += 1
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
