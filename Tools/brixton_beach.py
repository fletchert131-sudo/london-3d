"""Brockwell Lido after the 2007 works. Frames here face out, into negative Y.

The two footprint rings come directly from the London extract. Roof heights,
the glazing divisions, paths through the forecourt and planting are estimates.
"""

from itertools import pairwise
from math import atan2, cos, hypot, pi, sin, tau
from random import Random

import district
import mesh
import numpy as np
import shapely as sh
from bridges import stroke, taper, tube
from brockwell import LIDO as F
from fulham import Frame
from stockedge import casting
from wardian import tree

WING, CAFE, SLOPE = 229259441, 229259648, 893571358
BRICK, LINTEL, CREAM, PAVING, LEAD, STEEL, INK = 196, 199, 222, 212, 221, 227, 228
BLUE, PINE, TIMBER, JADE, GLAZE, LIGHT, PLASTER = 185, 183, 186, 213, 191, 193, 172
IRON, STAIN, SKY, SOIL, LEAF = 204, 180, 188, 47, 48
CAMERAS = [
    F.view("East reception", (56.14, -8.02, 1.76), (45.89, -10.85, 1.72), 43),
    F.view("Brockwell lettering", (51.05, -12.24, 1.79), (45.83, -10.69, 1.57), 51),
    F.view("The swimmers’ clock", (8.17, -5.2, 1.77), (0.12, -17.71, 2.39), 39),
    F.view("Across the pool", (-5.76, 17.34, 3.77), (0.26, -18.22, 1.33), 50),
    F.view("The café terrace", (13.4, 16.62, 2.34), (1.04, 27.63, 2.48), 46),
    F.view("Under the shades", (-1.5, 25.25, 1.79), (4.365, 28.919, 1.564), 60),
    F.view("Dulwich Road steps", (-0.19, 48.4, 2.31), (-0.39, 35.45, 2.18), 43),
    F.view("Sun terraces", (-31.8, -14.5, 1.875), (-37.46, 3.31, 1.87), 51),
    F.view("Wildflower Slope", (21.7, -44.54, 1.86), (4.34, -36.12, 2.12), 47),
    F.view("Lido and park", (65.05, 70.77, 76.59), (0.62, -1.11, 0.9), 54),
]


def plate(f, xs, m):
    mesh.tri(*(f.p(*p) for p in xs), m, f.k)


def along(a, b, idx=3):
    x, y = a
    u, v = b
    return Frame((x + u) * 0.5, (y + v) * 0.5, atan2(v - y, u - x), F.k + idx), hypot(
        u - x, v - y
    )


def edge(r, i, idx=3):
    return along(r[i], r[(i + 1) % len(r)], idx)


def on_site(p, z, h, m, key, top):
    rings = mesh.plan(p, z)
    up = mesh.plan(p, h)
    for a, b in zip(rings, up):
        mesh.shell(a, b, m, key)
    mesh.cap(up, top, key)


def shell(r, k, notch=None):
    p = sh.Polygon(r)
    assert p.is_valid and p.exterior.is_ccw
    ground = p.difference(notch) if notch is not None else p
    on_site(ground, 0.062, 0.42, CREAM, k, PLASTER)
    # A real recess beneath reception's common head. The reveals are brick.
    if notch is not None:
        mesh.shell(*[mesh.plan(ground, z)[0] for z in (0.419, 2.899)], BRICK, k)
        cut = p.intersection(notch)
        mesh.cap(mesh.plan(cut, 2.899), PLASTER, k)
    mesh.shell(
        *[mesh.plan(p, z)[0] for z in ((0.419 if notch is None else 2.899), 3.493)],
        BRICK,
        k,
    )
    on_site(p, 3.493, 3.685, LINTEL, k, LEAD)
    on_site(p.buffer(0.058, join_style="mitre"), 3.655, 3.768, CREAM, k, CREAM)
    on_site(p.buffer(-0.184, join_style="mitre"), 3.742, 3.78, LEAD, k, LEAD)


def light(f, x, z, side=0):
    f.b(x, -0.105, z, 0.263, 0.201, 0.216, INK)
    f.b(x, -0.152, z + 0.042, 0.213, 0.18, 0.12, LIGHT)
    if side:
        f.b(x, -0.105, z + 0.213, 0.332, 0.284, 0.037, STEEL)


def hopper(f, x, w, z=2.118, h=0.773, n=4, rows=3, ajar=False):
    # The high bands sit behind white metal profiles with a projected sill.
    f.wall(x, -0.015, z - 0.044, w + 0.117, h + 0.112, INK)
    f.wall(x, -0.027, z, w, h, GLAZE)
    for j in range(n + 1):
        f.wall(
            x + w * (j / n - 0.5),
            -0.069,
            z - 0.033,
            0.061 if j in (0, n) else 0.032,
            h + 0.061,
            CREAM,
        )
    for j in range(rows + 1):
        f.wall(x, -0.074, z + h * j / rows - 0.016, w + 0.052, 0.036, CREAM)
    f.b(x, -0.087, z - 0.081, w + 0.185, 0.217, 0.084, CREAM)
    f.b(x, -0.052, z + h + 0.024, w + 0.182, 0.13, 0.064, PLASTER)
    if ajar:
        # One outward opening steel vent catches a different part of the sky.
        a, b = x - w / 2, x - w / 2 + w / n
        f.plate(
            (a, -0.207, z + h - h / rows),
            (b, -0.207, z + h - h / rows),
            (b, -0.078, z + h),
            (a, -0.078, z + h),
            SKY,
        )
        f.wall((a + b) / 2, -0.212, z + h - h / rows, b - a, 0.036, CREAM)


def door(f, x, w, z=0.222, h=2.417, colour=CREAM, glass=GLAZE, paired=True):
    f.b(x, -0.046, z, w + 0.27, 0.126, h + 0.122, PLASTER)
    f.wall(x, -0.123, z + 0.021, w + 0.05, h - 0.011, INK)
    f.wall(x, -0.134, z + 0.057, w - 0.012, h - 0.096, glass)
    f.b(x, -0.103, z + h + 0.104, w + 0.455, 0.276, 0.099, CREAM)
    f.b(x, -0.162, z - 0.074, w + 0.41, 0.364, 0.096, PAVING)
    for side in (-1, 1):
        f.b(x + side * (w * 0.5 - 0.022), -0.117, z, 0.064, 0.131, h, colour)
    if paired:
        f.b(x, -0.124, z, 0.074, 0.119, h, colour)
    for u in (z + 0.099, z + h - 0.39, z + h - 0.049):
        f.wall(x, -0.175, u - 0.026, w, 0.066, colour)
    for s in (-1, 1) if paired else (1,):
        u = x + (s * 0.141 if paired else w * 0.38)
        f.b(u, -0.224, z + 0.77, 0.028, 0.035, 0.373, STEEL)
        for c in (0.779, 1.131):
            f.b(u, -0.186, z + c, 0.029, 0.102, 0.029, STEEL)


def downpipe(f, x):
    f.b(x, -0.089, 0.125, 0.078, 0.096, 3.53, INK)
    f.b(x, -0.077, 3.338, 0.174, 0.17, 0.241, IRON)
    for z in (0.55, 1.895, 3.23):
        f.b(x, -0.092, z, 0.126, 0.13, 0.045, STEEL)


def clock(f):
    # A square rendered case rises above the triple Crittall entrance.
    f.b(0, -0.077, 2.83, 1.26, 0.27, 1.39, CREAM)
    f.wall(0, -0.226, 2.941, 1.026, 1.132, INK)
    f.wall(0, -0.237, 2.982, 0.954, 1.051, 214)
    for i in range(60):
        a = tau * i / 60
        r = 0.338 if i % 5 == 0 else 0.39
        stroke(
            f,
            r * sin(a),
            -0.261,
            3.508 + r * cos(a),
            0.427 * sin(a),
            3.508 + 0.427 * cos(a),
            0.029 if i % 5 == 0 else 0.011,
            INK,
        )
    for x, z, t, m, y in [
        (-0.213, 3.715, 0.054, INK, -0.183),
        (0.356, 3.668, 0.031, INK, -0.193),
        (0.124, 3.168, 0.016, 184, -0.201),
    ]:
        stroke(f, 0, y - 0.096, 3.508, x, z, t, m)
    f.b(0, -0.306, 3.462, 0.085, 0.06, 0.092, INK)


def bars(f, w, n, high=False):
    d = w / n
    for i in range(n):
        x = (i + 0.5) * d - w / 2
        hopper(
            f,
            x,
            d - 0.486,
            1.033 if high else 2.156,
            1.781 if high else 0.708,
            5,
            5 if high else 3,
            i % 3 == 1,
        )
    for x in (-w * 0.5 + 0.102, w * 0.5 - 0.105):
        downpipe(f, x)


def canopy(f, centre=0):
    f.b(centre, -0.721, 3.016, 8.712, 1.637, 0.072, LEAD)
    f.b(centre, -1.534, 2.981, 8.814, 0.105, 0.106, STEEL)
    for x in (-4.05, -1.382, 1.383, 4.052):
        tube(f, centre + x, -1.145, 0.11, 0.036, 2.917, STEEL, 7)
        f.b(centre + x, -0.694, 2.94, 0.062, 1.417, 0.081, STEEL)
        f.b(centre + x, -1.239, 2.884, 0.228, 0.257, 0.073, INK)
        f.flat(centre + x, -1.239, 2.877, 0.184, 0.217, LIGHT)


def reception(g):
    # Two access doors, full-height central name panel, window transoms
    # and canopy as seen from the car park in the Lido Users photograph.
    outer = g
    g = g.at(0, 0.463)
    g.b(0, -0.014, 0.081, 7.512, 1.132, 0.087, PAVING)
    g.b(0, 0.597, 1.023, 6.89, 0.216, 1.857, BLUE)
    g.b(0, 0.42, 0.127, 6.874, 0.439, 0.086, PAVING)
    g.b(0, 0.225, 2.883, 7.667, 0.961, 0.091, CREAM)
    for u in (-1.428, 1.428):
        g.b(u, 0.252, 0.112, 0.372, 0.549, 2.859, BRICK)
        g.b(u, 0.231, 0.114, 0.53, 0.626, 0.268, CREAM)
        g.b(u, 0.257, 2.193, 0.381, 0.611, 0.079, CREAM)
    for x in (-2.651, 0, 2.651):
        q = g.at(x, 0.49)
        if x:
            door(q, 0, 2.045, 0.182, 2.544, STEEL, GLAZE)
            q.wall(0, -0.194, 0.916, 2.04, 0.053, PLASTER)
        else:
            q.wall(0, -0.144, 0.179, 2.488, 2.617, GLAZE)
            for s in (-1, 1):
                q.b(s * 1.215, -0.143, 0.17, 0.058, 0.097, 2.688, STEEL)
            q.sign("BROCKWELL", 0, -0.189, 1.395, 1.527, 0.16, CREAM, 0.111)
            q.sign("LIDO", 0, -0.19, 0.908, 1.647, 0.34, CREAM, 0.093)
            q.wall(0, -0.211, 1.642, 1.587, 0.016, CREAM)
    g = outer
    canopy(g)
    # Side benches, threshold rail, angled enamel notice.
    for x in (-5.8, 5.99):
        bench(g, x, -0.467, 0.122)
    for x in (-3.75, 3.75):
        for y in (-0.46, -1.126):
            g.b(x, y, 0.134, 0.051, 0.063, 0.848, STEEL)
        for z in (0.6, 0.98):
            g.b(x, -0.792, z, 0.052, 0.782, 0.048, STEEL)
    light(g, -4.236, 2.144)
    g.b(-4.387, -0.09, 1.181, 0.583, 0.121, 0.617, CREAM)
    for i in range(5):
        g.wall(-4.387, -0.16, 1.308 + i * 0.068, 0.339 if i != 4 else 0.46, 0.022, BLUE)


def bench(f, x, y, z):
    for i in range(5):
        f.b(x, y - 0.202 + i * 0.088, z + 0.418, 1.75, 0.075, 0.051, PLASTER)
        f.wall(x, y + 0.222, z + 0.544 + i * 0.066, 1.75, 0.056, CREAM)
    for s in (-1, 1):
        f.b(x + 0.701 * s, y, z, 0.064, 0.336, 0.432, IRON)
        f.b(x + 0.701 * s, y + 0.255, z + 0.422, 0.063, 0.056, 0.454, IRON)


def entrance(r):
    g, _ = edge(r, 13, 4)
    return g.at(-0.942, 0)


def rooflight(f, x, y, w, d, high=3.788):
    f.b(x, y, high - 0.03, w, d, 0.186, INK)
    f.b(x, y, high + 0.144, w - 0.103, d - 0.104, 0.092, STEEL)
    for s in (-1, 1):
        a = x + s * (w - 0.158) * 0.5
        lo, hi = y - d * 0.5 + 0.075, y + d * 0.5 - 0.075
        f.plate(
            (x, lo, high + 0.49),
            (a, lo, high + 0.236),
            (a, hi, high + 0.236),
            (x, hi, high + 0.49),
            SKY,
        )
        for b in (lo, hi):
            plate(
                f,
                [(x, b, high + 0.49), (x, b, high + 0.231), (a, b, high + 0.231)],
                STEEL,
            )
        for b in (lo, (lo + hi) / 2, hi):
            f.plate(
                (x, b - 0.021, high + 0.499),
                (a, b - 0.021, high + 0.245),
                (a, b + 0.021, high + 0.245),
                (x, b + 0.021, high + 0.499),
                STEEL,
            )
    f.b(x, y, high + 0.463, 0.098, d - 0.016, 0.042, STEEL)


def narrow_trim(g, start, ratio):
    # The west bend and the café rail are very close to the shared public path.
    # Compress only the small projecting profiles, leaving each wall in place.
    faces = np.frombuffer(mesh.buf[start:], "<f4").reshape(-1, 3, 4)
    normal = np.array([-g.s, g.c])
    p = faces[:, :, :2].astype(float)
    depth = np.einsum("ijk,k->ij", p - [g.x, g.y], normal)
    faces[:, :, :2] = p + (ratio - 1) * depth[:, :, None] * normal
    mesh.buf[start:] = faces.tobytes()


def pavilions(r):
    e = entrance(r)
    # Lintel spans the original mapped wall, with a rebate behind its front.
    shell(
        r,
        F.k + 1,
        e.outline([(-3.755, -0.1), (3.755, -0.1), (3.755, 0.953), (-3.755, 0.953)]),
    )
    reception(e)
    for i in (22, 30):
        g, w = edge(r, i, 5)
        bars(g, w, 7)
        g.b(0.98, -0.072, 1.26, 5.11, 0.12, 0.091, PLASTER)
        for x in (-4.24, 5.49):
            light(g, x, 2.993)
    for i in (24, 28):
        g, w = edge(r, i, 6)
        g.b(0, 4.85, 3.68, w - 0.094, 9.569, 0.478, BRICK)
        g.b(0, 4.85, 4.149, w + 0.028, 9.69, 0.087, CREAM)
        g.flat(0, 4.85, 4.243, w - 0.419, 9.17, LEAD)
        for x in (-4.035, 4.035):
            hopper(g, x, 2.694, h=0.697, n=5)
        door(g, 0, 1.786, 0.222, 2.579, CREAM, GLAZE)
        for x in (-1.063, 1.063):
            g.b(x, -0.093, 0.217, 0.336, 0.211, 2.719, CREAM)
        for x in (-w / 2 + 0.119, w / 2 - 0.135):
            downpipe(g, x)
        rooflight(g, 0, 4.515, 2.418, 3.41, 4.238)
    g, w = edge(r, 26, 7)
    g.b(0, 4.462, 3.661, w - 0.053, 8.92, 0.667, BRICK)
    g.b(0, 4.453, 4.285, w + 0.096, 9.058, 0.101, CREAM)
    g.flat(0, 4.452, 4.397, w - 0.334, 8.692, LEAD)
    for x in (-1.327, 0, 1.327):
        door(g, x, 1.088, 0.225, 2.451, CREAM, GLAZE, False)
    g.b(0, -0.065, 2.826, 4.179, 0.22, 0.091, CREAM)
    for x in (-2.628, 2.628):
        hopper(g, x, 0.822, n=2)
        light(g, x, 1.864)
    clock(g)
    for i in (17, 19, 21, 31, 33, 35):
        g, w = edge(r, i, 8)
        if i in (19, 33):
            bars(g, w, 5, True)
            g.b(0, 3.942, 3.73, w - 0.306, 7.825, 0.557, BRICK)
            g.b(0, 3.936, 4.273, w - 0.112, 7.906, 0.119, CREAM)
            g.flat(0, 3.956, 4.402, w - 0.481, 7.543, LEAD)
        elif i == 21:
            for x in (-2.15, 0, 2.15):
                door(g, x, 1.69)
            for x in (-5.041, 5.041):
                hopper(g, x, 2.15, n=4)
        else:
            n = 1 if w < 8 else 2
            for s in (-1, 1):
                for j in range(n):
                    hopper(
                        g,
                        s * (1.336 + (w * 0.5 - 1.554) * (j + 0.5) / n),
                        (w * 0.5 - 1.571) / n - 0.28,
                        n=3,
                    )
            door(g, 0, 1.293, colour=CREAM, glass=CREAM, paired=False)
            light(g, 0, 3)
    for i, n in ((2, 8), (4, 2), (8, 2), (10, 8), (39, 2), (41, 4), (43, 4), (45, 2)):
        g, w = edge(r, i, 9)
        start = len(mesh.buf)
        if i == 41:
            bars(g.at(0.894, 0), w - 1.788, n)
            narrow_trim(g, start, 0.325)
        else:
            bars(g, w, n)
    g, w = edge(r, 6, 10)
    for x in (-3.069, 0, 3.069):
        hopper(g, x, 2.356, 1.096, 1.726, 4, 5)
    g.b(0, -0.083, 2.965, 9.435, 0.211, 0.082, CREAM)
    for i in (-6, -5, -4, -3, -2, 2, 3, 4, 5, 6):
        hopper(e, i * 3.553, 2.976, n=5)
    for x in (-19.604, -8.925, 8.915, 19.543):
        downpipe(e, x)
    # Glazed lights, zinc ridges and louvred rooftop intakes.
    roof = F.at(0, 0, index=11)
    for s in (-1, 1):
        for x in (18.83, 25.56, 32.129):
            rooflight(roof, x * s, -26.31, 2.64, 3.11)
        rooflight(roof, 41.33 * s, -15.28, 2.827, 4.719)
        rooflight(roof, 41.11 * s, 1.038, 2.613, 5.056, 4.391)
        g = roof.at(41.996 * s, -27.566)
        g.b(0, 0, 3.754, 4.28, 6.263, 0.162, INK)
        for x in (-0.961, 0.984):
            g.b(x, 0, 3.91, 1.681, 4.99, 0.812, STEEL)
            for j in range(7):
                g.wall(x, -2.508, 4.017 + j * 0.086, 1.547, 0.055, INK)
            for y in (-1.231, 1.047):
                tube(g, x, y, 4.703, 0.689, 0.071, INK, 12)
                tube(g, x, y, 4.757, 0.491, 0.048, LEAD, 12)
    for x in (-1.82, 1.82):
        rooflight(roof, x, -30.83, 2.516, 5.147)


def fabric(f, x, y, w, h, round_top=False):
    g = f.at(x, y)
    tube(g, 0, 0, 0.262, 0.039, h - 0.301, STAIN, 6)
    tube(g, 0, 0, h - 0.549, 0.076, 0.14, STEEL, 6)
    # The square shade has a folded hip and a straight hanging valance.
    if not round_top:
        for j in range(4):
            a = g.at(0, 0, pi * j * 0.5)
            a.plate(
                (-w, -w, h - 0.415),
                (w, -w, h - 0.415),
                (0.39, -0.39, h),
                (-0.39, -0.39, h),
                CREAM,
            )
            a.wall(0, -w, h - 0.608, 2 * w, 0.199, CREAM)
            a.bar((0, 0, h - 0.57), (-w, -w, h - 0.434), 0.029, STAIN)
        g.flat(0, 0, h + 0.002, 0.782, 0.782, PLASTER)
    else:
        for j in range(8):
            a = g.at(0, 0, tau * j / 8)
            plate(
                a,
                [
                    (0, 0, h),
                    (-0.3827 * w, -0.9239 * w, h - 0.377),
                    (0.3827 * w, -0.9239 * w, h - 0.377),
                ],
                PLASTER if j % 2 else CREAM,
            )
            a.bar((0, 0, h - 0.467), (0.3827 * w, -0.9239 * w, h - 0.397), 0.024, STAIN)
    tube(g, 0, 0, h - 0.03, 0.057, 0.082, STAIN, 6)


def palm(f, x, y, h):
    g = f.at(x, y)
    taper(g, 0, 0, 0.243, 0.808, 0.216, 0.353, LINTEL, 9)
    tube(g, 0, 0, 0.769, 0.371, 0.082, 199, 9)
    tube(g, 0, 0, 0.841, 0.31, 0.02, SOIL, 9)
    tube(g, 0, 0, 0.853, 0.065, h - 0.813, STAIN, 6)
    for j in range(14):
        q = g.at(0, 0, j * 2.4 + x)
        d = 0.488 + 0.211 * sin(j * 3.761)
        z = h + 0.259 + 0.135 * cos(j * 4.129)
        tip = (d, 0, z + 0.364 * cos(j * 7.213))
        for s in (-1, 1):
            plate(q, [(0, 0, h), (d * 0.53, s * 0.079, z), tip], 48 if j % 3 else 194)
            if j % 2:
                plate(
                    q,
                    [(d * 0.332, 0, z - 0.093), (d * 0.72, s * 0.153, z - 0.09), tip],
                    194,
                )


def table(f, x, y, r):
    # Narrow planks on a folding trestle and two crossed-leg slat chairs.
    g = f.at(x, y, r)
    for side in (-1, 1):
        for sign in (-1, 1):
            dx = side * 0.316 + sign * 0.017
            g.bar((dx, -sign * 0.304, 0.253), (dx, sign * 0.27, 0.958), 0.032, IRON)
        g.b(side * 0.316, 0, 0.918, 0.061, 0.627, 0.031, IRON)
    g.bar((-0.34, 0, 0.601), (0.34, 0, 0.601), 0.029, IRON)
    g.b(0, 0, 0.948, 0.902, 0.763, 0.047, TIMBER)
    for i in range(6):
        g.flat(-0.376 + i * 0.151, 0, 0.998, 0.012, 0.759, STAIN)
    for i, side in enumerate((-1, 1)):
        a = g.at(0, side * 0.679, 0 if i else pi)
        for s in (-1, 1):
            u = 0.203 * s
            a.plate(
                (u, -0.246, 0.256),
                (u, -0.202, 0.256),
                (u, 0.244, 0.742),
                (u, 0.201, 0.742),
                INK,
            )
            a.plate(
                (u, 0.197, 0.256),
                (u, 0.241, 0.256),
                (u, -0.192, 0.742),
                (u, -0.236, 0.742),
                INK,
            )
            a.wall(u, 0.211, 0.674, 0.038, 0.522, IRON)
        a.b(0, 0, 0.688, 0.468, 0.412, 0.041, TIMBER)
        for j in range(4):
            a.wall(0, 0.212, 0.813 + j * 0.101, 0.471, 0.082, TIMBER if i else STAIN)


def terrace(r):
    shell(r, F.k + 12)
    g, w = edge(r, 2, 13)
    # The staggered limb to the west is part of the six-point café outline.
    g.b(0, 3.139, 3.689, w - 0.144, 6.207, 1.031, BRICK)
    g.b(0, 3.128, 4.697, w - 0.053, 6.322, 0.079, CREAM)
    g.flat(0, 3.128, 4.787, w - 0.392, 5.931, LEAD)
    for x in (-3.648, 2.916):
        rooflight(g, x, 3.41, 1.87, 2.361, 4.779)
    back, wb = edge(r, 4, 14)
    start = len(mesh.buf)
    north_front(back, wb)
    narrow_trim(back, start, 0.304)
    for face, width in ((g, w),):
        face.b(0, -0.121, 3.034, width - 0.119, 0.394, 0.166, CREAM)
        for x in (-4.817, -3.034, 3.034, 4.817):
            hopper(face, x, 1.467, 0.423, 2.438, 3, 5)
        for x in (-1.081, 1.081):
            door(face, x, 1.88, 0.215, 2.591, CREAM, GLAZE)
            for y in (1.023, 1.715):
                face.wall(x, -0.207, y, 1.821, 0.035, CREAM)
        for x in (-5.687, 5.687):
            downpipe(face, x)
        for z in (3.345, 3.619):
            face.b(0, -0.064, z, width - 0.071, 0.139, 0.061, CREAM)
    for z in (3.949, 4.483):
        g.b(0, -0.049, z, 4.477, 0.111, 0.042, CREAM)
    g.b(0, -0.062, 3.859, 2.42, 0.165, 0.671, CREAM)
    g.sign("CAFE", 0, -0.153, 4.038, 1.894, 0.328, INK, 0.081)
    for x in (-2.987, 2.987):
        light(g, x, 3.833, True)
    bay, _ = edge(r, 0, 15)
    door(bay, 0, 1.591, 0.223, 2.487, CREAM, GLAZE)
    # Low red paving, pale rail and fabric panels, with a circulation aisle.
    g.b(0.213, -3.338, 0.19, 12.051, 6.583, 0.08, 189)
    for s in (-1, 1):
        side = g.at(0.213 + 5.938 * s, -4.549, pi / 2)
        side.b(0, 0, 1.185, 4.123, 0.051, 0.05, STEEL)
        for x in (-2, 0, 2):
            side.b(x, 0, 0.26, 0.043, 0.043, 0.982, STEEL)
        side.wall(0, 0.012, 0.311, 4.064, 0.732, PLASTER)
    g.b(0.216, -6.509, 1.255, 11.931, 0.059, 0.062, STEEL)
    for i in range(7):
        u = 0.216 + (i - 3) * 1.97
        g.b(u, -6.508, 0.245, 0.064, 0.057, 1.079, STEEL)
        if i < 6:
            g.wall(u + 0.985, -6.51, 0.387, 1.908, 0.722, PLASTER)
            g.b(u + 0.985, -6.511, 0.328, 1.912, 0.058, 0.047, STEEL)
        if i % 2 == 0:
            palm(g, u, -6.882, 1.227 + 0.087 * i)
    for i, x in enumerate((-4.414, -1.452, 1.519, 4.538)):
        table(g, x, -4.971, 0.032 * sin(i * 3.421))
        table(g, x, -1.382, -0.05 * cos(i * 2.411))
        fabric(g, x, -4.976, 1.229, 2.993 + 0.059 * sin(i), True)
        fabric(g, x, -1.457, 1.358, 3.04)
    # Weathered leaf screens along the two return walls.
    rng = Random(137)
    parts = [
        [
            (45.56, 15.45),
            (44.249, 23.548),
            (42.038, 28.334),
            (36.187, 33.381),
            (6.923, 34.291),
        ],
        [
            (-45.173, 16.224),
            (-44.759, 23.527),
            (-42.033, 29.661),
            (-35.228, 33.967),
            (-7.488, 34.36),
        ],
    ]
    for j, run in enumerate(parts):
        for k, (a, b) in enumerate(pairwise(run)):
            q, d = along(F.p(*a, 0)[:2], F.p(*b, 0)[:2], 16 + j)
            q.b(0, 0, 0.129, d + 0.151, 0.315, 2.929, BRICK)
            q.b(0, 0, 3.045, d + 0.141, 0.371, 0.182, LINTEL)
            for i in range(round(d / 3.83)):
                x = d * (i / round(d / 3.83) - 0.5)
                q.b(x, 0, 0.143, 0.471, 0.472, 3.142, BRICK)
            if k < 2:
                continue
            for m in range(round(d * 1.91)):
                x = rng.uniform(-d / 2 + 0.5, d / 2 - 0.5)
                u = (-1 if j else 1) * rng.uniform(0.226, 0.339)
                top = 3.071 + rng.uniform(-0.105, 0.245)
                q.wall(x, u, top - 0.743, 0.813, 0.749, 194)
                for b in range(4):
                    v = x + rng.uniform(-0.349, 0.367)
                    q.plate(
                        (v - 0.251, u, top - 0.394),
                        (v + 0.193, u, top - 0.186),
                        (v + 0.17, u * 1.236, top - 0.767),
                        (v - 0.168, u * 1.155, top - rng.uniform(0.816, 1.876)),
                        48 if b % 2 else 194,
                    )


def chair(f, x, y):
    g = f.at(x, y)
    for s in (-1, 1):
        u = s * 0.37
        g.bar((u, 0.631, 0.232), (u, -0.146, 2.134), 0.045, STEEL)
        g.bar((u, -0.502, 0.235), (u, -0.131, 2.65), 0.042, STEEL)
        g.bar((u, -0.118, 2.646), (u, 0.248, 2.476), 0.047, STEEL)
    for i in range(6):
        g.b(0, 0.641 - 0.132 * i, 0.316 + 0.318 * i, 0.739, 0.089, 0.042, STEEL)
    g.b(0, -0.153, 2.104, 0.878, 0.676, 0.067, 184)
    g.b(0, 0.159, 2.248, 0.74, 0.069, 0.344, BLUE)


def ladder(x, side):
    g = F.at(x, side * 13.5, index=20)
    for u in (-0.31, 0.31):
        g.b(u, 0.634 * side, 0.314, 0.085, 0.085, 0.593, STEEL)
        g.b(u, -0.195 * side, 0.215, 0.064, 0.067, 0.713, STEEL)
        for i in range(7):
            a, b = i * pi / 7, (i + 1) * pi / 7
            g.bar(
                (u, side * (0.219 + 0.414 * cos(a)), 0.905 + 0.302 * sin(a)),
                (u, side * (0.219 + 0.414 * cos(b)), 0.905 + 0.302 * sin(b)),
                0.059,
                STEEL,
            )
        tube(g, u, 0.634 * side, 0.311, 0.087, 0.067, STEEL, 6)
    g.b(0, -0.195 * side, 0.241, 0.64, 0.119, 0.046, STEEL)
    g.b(0, 1.012 * side, 0.256, 0.823, 0.383, 0.028, INK)
    for i in range(9):
        g.flat((i - 4) * 0.082, 1.012 * side, 0.287, 0.032, 0.363, STEEL)


def pool():
    # Keep the water seed used by the renderer for pool reflections and ripples.
    s = [
        (-46.29, -34.32),
        (45.31, -34.52),
        (45.48, 15.53),
        (44.26, 23.49),
        (42.04, 28.37),
        (36.19, 33.44),
        (-35.23, 33.93),
        (-42.02, 29.64),
        (-44.66, 23.52),
        (-45.13, 16.12),
    ]
    on_site(F.outline(s), 0.057, 0.235, 173, F.k + 18, PAVING)
    F.flat(0, 0, 0.257, 50, 27, 2)
    # Green and red glazed edge, alternating paving courses, stainless ladders.
    g = F.at(0, 0, index=19)
    for side in (-1, 1):
        for a, u, w in ((0, 13.5, 50), (pi / 2, 25, 27)):
            q = g.at(0, 0, a)
            q.b(
                0,
                side * (u + 0.263),
                0.213,
                w + 1.055 if a == 0 else w - 0.008,
                0.531,
                0.115,
                CREAM,
            )
            q.b(
                0,
                side * (u + 0.071),
                0.311,
                w if a == 0 else w - 0.033,
                0.151,
                0.035,
                188,
            )
            q.flat(0, side * (u + 0.478), 0.332, w, 0.057, INK)
            for j in range(round(w / 0.655)):
                q.flat(
                    w * ((j + 0.5) / round(w / 0.655) - 0.5),
                    side * (u + 0.303),
                    0.331,
                    0.014,
                    0.307,
                    173,
                )
        for x in (-16.67, 16.67):
            ladder(x, side)
        for x in (-9.225, 10.31):
            ladder(x, side)
        # Low spectator stairs on a broken rhythm with a wide central crossing.
        for i in range(3):
            for y in (-8.491, 8.803):
                x = side * (29.661 + i * 1.42)
                g.b(x, y, 0.217, 1.427, 13.869, 0.135 + i * 0.121, 173)
                g.b(x - 0.671 * side, y, 0.342 + i * 0.121, 0.081, 13.862, 0.029, CREAM)
            for y in (-14.714, -2.271, 2.314, 14.526):
                g.flat(side * (26.495 + 0.784 * i), y, 0.251, 0.698, 1.182, PLASTER)
        for j in range(8):
            g.flat(
                side * (27.669 + 1.441 * (j % 2)),
                (j - 3.5) * 3.014,
                0.247,
                1.319,
                1.396,
                173,
            )
    # Discrete strips keep the racing lines slender while banking.
    for i, y in enumerate((-8.34, -5.566, -2.788, 2.788, 5.566, 8.34)):
        g.flat(0, y, 0.272, 50, 0.044, CREAM)
        for j in range(45):
            x = (j - 22) * 1.109
            g.b(x, y, 0.251, 0.294, 0.083, 0.082, 184 if j < 5 or j >= 40 else BLUE)
    for x in (-6.063, 18.45):
        chair(g, x, 15.769)
    for j in range(9):
        x = (j - 4) * 1.651
        g.flat(x, 19.388, 0.241, 1.399, 5.912, PLASTER)
    for j in range(5):
        g.flat(0, 16.652 + j * 1.244, 0.247, 14.725, 0.429, 173)
    for s in (-1, 1):
        for i in range(5):
            x = s * (10.626 + i * 2.112)
            g.flat(x, 18.983, 0.242, 1.446, 6.859, PLASTER)


def north_front(g, w):
    # Brixton Buzz, August 2014. A screened triplet faces the public steps.
    g.sign("BROCKWELL LIDO", 0, -0.156, 3.011, 7.043, 0.507, CREAM, 0.152)
    for x, d, n in ((-3.91, 3.246, 8), (0, 2.153, 6), (3.91, 3.246, 8)):
        hopper(g, x, d, 0.682, 2.177, n // 2, 3)
        for i in range(n + 1):
            a = x + (i / n - 0.5) * d
            g.wall(a, -0.18, 0.615, 0.028, 2.299, CREAM)
        for i in range(n):
            a = x + ((i + 0.5) / n - 0.5) * d
            for j in range(3):
                z = 1.02 + j * 0.717
                for s in (-1, 1):
                    stroke(
                        g,
                        a + s * d * 0.408 / n,
                        -0.181,
                        z - 0.154,
                        a,
                        z + 0.133,
                        0.023,
                        CREAM,
                    )
                    stroke(
                        g,
                        a + s * d * 0.408 / n,
                        -0.181,
                        z + 0.155,
                        a,
                        z - 0.132,
                        0.023,
                        CREAM,
                    )
        for z in (1.355, 2.066):
            g.wall(x, -0.185, z, d, 0.041, CREAM)
    # Trailing stems with alternate leaves. Vary both the gaps and the droop.
    vine = Random(451)
    for i in range(116):
        x = vine.uniform(-7.06, 7.06)
        h = vine.uniform(0.09, 0.33) + 0.085 * cos(x * 4.73)
        dx = vine.uniform(-0.118, 0.118)
        for k in range(4):
            z = 3.84 - h * k / 4
            u = x + dx * k / 4
            y = -0.114 - 0.023 * k + vine.uniform(-0.012, 0.012)
            w = vine.uniform(0.033, 0.106)
            side = (-1) ** k
            plate(
                g,
                (
                    (u, y, z),
                    (u + w * side, y - 0.028, z - 0.03),
                    (u + 0.65 * w * side, y - 0.033, z - 0.12),
                ),
                vine.choice((48, 194, 48)),
            )
    for x in (-6.43, 6.43):
        downpipe(g, x)
        light(g, x, 2.53, True)


def gate(g, x, width, side):
    # Return leaves sit alongside the route. No centre barrier in the flight path.
    q = g.at(x, 0, index=1)
    q.b(0, 0, 0.058, 0.354, 0.367, 1.892, BRICK)
    q.b(0, 0, 1.94, 0.402, 0.419, 0.101, LINTEL)
    q.b(0, 0, 2.029, 0.44, 0.455, 0.085, PLASTER)
    q.b(0, 0, 2.113, 0.271, 0.273, 0.035, IRON)
    q.b(0, 0, 2.133, 0.189, 0.172, 0.237, LIGHT)
    q.b(0, 0, 2.346, 0.247, 0.226, 0.056, IRON)
    for z in (0.292, 1.264, 1.501):
        q.b(0, width * 0.5, z, 0.067, width, 0.055, IRON)
    for i in range(1, 10):
        y = i * width / 9
        q.b(0, y, 0.217, 0.036, 0.032, 1.441, IRON)
        q.b(0, y, 1.649, 0.061, 0.055, 0.068, STEEL)
    for j in range(4):
        y = (j + 0.9) * 0.48
        a = q.at(0, y, pi / 2 * side)
        for s in (-1, 1):
            stroke(a, -0.182, -0.027, 0.862, 0, 0.862 + s * 0.227, 0.027, STEEL)
            stroke(a, 0, -0.027, 0.862 + s * 0.227, 0.182, 0.862, 0.027, STEEL)


def grove():
    rng = Random(327)
    # Two mapped specimens already exist in the district planting. The infill is
    # estimated, leaving the north steps and the east entrance axis unobstructed.
    for i, (x, y, h) in enumerate(
        (
            (52.551, -5.52, 9.48),
            (56.482, 6.546, 7.48),
            (-41.277, 41.362, 10.968),
            (-24.709, 42.648, 8.962),
            (11.151, 44.188, 9.117),
            (31.054, 42.696, 11.733),
            (-54.335, 9.343, 9.812),
            (-53.44, -16.183, 7.408),
        )
    ):
        q = F.at(x, y, index=40 + i)
        tree(casting(q), 0, 0, 0.027, h, rng)


def slope(p):
    # The registered wildflower bed bows around the south-east corner.
    bed = sh.Polygon(p).buffer(-0.657, join_style="mitre")
    rng = Random(206)
    g = F.at(0, 0, index=33)
    sh.prepare(bed)
    # Drifts of grasses. Each narrow fan leans with its neighbours but
    # separates at the tips. A few small flower heads catch the light.
    for j in range(1300):
        u, v = rng.uniform(-39, 51), rng.uniform(-44, -34.57)
        if not bed.contains(sh.Point(*g.p(u, v, 0)[:2])):
            continue
        q = g.at(u, v, rng.random() * pi)
        lift = 0.6 + 0.13 * sin(u * 0.47 + v * 1.41) + 0.16 * cos(u * 0.73 - v * 0.31)
        height = rng.uniform(0.32, 0.88) * lift
        for k in range(8):
            dx = rng.uniform(-0.123, 0.123)
            dy = rng.uniform(-0.118, 0.118)
            z = height * rng.uniform(0.58, 1.13)
            w = rng.uniform(0.014, 0.057)
            plate(
                q,
                (
                    (dx - w, dy, 0.033),
                    (dx + w, dy, 0.044),
                    (2.13 * dx + 0.04, dy * 1.58, z),
                ),
                rng.choice((48, 194, 48, 5)),
            )
        if j % 4:
            continue
        colour = rng.choice((43, 44, 45, 46))
        for n in range(3):
            a = 2.4 * n
            r = 0.088 + 0.034 * cos(n)
            x, y = cos(a) * r, sin(a) * r
            z = height + 0.09 + 0.024 * n
            plate(q, ((x - 0.011, y, 0.1), (x + 0.011, y, 0.1), (x + 0.029, y, z)), 194)
            for k in range(4):
                d = pi * k * 0.5
                dx, dy = 0.028 * cos(d), 0.028 * sin(d)
                plate(
                    q,
                    (
                        (x + 0.029, y, z - 0.01),
                        (x + 0.029 + dx, y + dy, z + 0.022),
                        (x + 0.029 - dy, y + dx, z + 0.017),
                    ),
                    colour,
                )


def landscaping(park, roads):
    g = F.at(0, 0, index=30)
    # Rejoin existing paving just above the district surface, with no duplicated
    # riser over the pedestrian centre. Heights are compressed on flat ground.
    fore = g.outline(
        [
            (45.88, -17.63),
            (51.52, -17.482),
            (56.24, -14.261),
            (56.81, -8.72),
            (52.22, -5.96),
            (45.893, -4.476),
        ]
    )
    on_site(fore, 0.068, 0.141, PAVING, g.k, PLASTER)
    for j in range(6):
        a = g.at(50.847 + j * 0.859, -13.977, -0.13)
        for y in (-0.402, 0.402):
            tube(a, 0, y, 0.142, 0.031, 0.791, STEEL, 6)
        a.b(0, 0, 0.901, 0.053, 0.825, 0.059, STEEL)
    # Outward faces along the park-facing bends. Short runs are interrupted
    # at the café steps and at the public street entrances.
    for uid, indices, sign in [
        (147029952, [1, 2, 3, 6, 7, 8, 9, 10, 11], -1),
        (634089380, [2, 3], 1),
        (692944772, [0, 1], 1),
    ]:
        line = roads[uid][1]
        for i in indices:
            q, d = along(line[i], line[i + 1], 31)
            n = max(1, round(d / 2.67))
            for j in range(n):
                q.b(
                    d * ((j + 0.5) / n - 0.5),
                    1.249 * sign,
                    0.044,
                    d / n - 0.081,
                    0.119,
                    0.086,
                    PAVING,
                )
    # Clear the adjoining public paths on both sides of the stepped approach.
    a, b = roads[147029954][1]
    q, d = along(a, b, 34)
    q = q.at(0, 0, -pi / 2)
    for s in (-1, 1):
        q.b(1.427 * s, 0, 0.06, 0.342, d - 0.329, 0.406, BRICK)
        q.b(1.427 * s, 0, 0.457, 0.378, d - 0.307, 0.082, LINTEL)
        q.b(1.427 * s, 0, 0.532, 0.394, d - 0.273, 0.058, PLASTER)
        gate(q, s * 1.438, 2.124, s)
    # Modest relief keeps continuity with the park's level paths.
    for j in range(14):
        q.b(0, (j - 6.5) * 0.712, 0.083, 2.46, 0.711, 0.056 + 0.015 * j, 173)
        q.flat(0, (j - 6.5) * 0.712 - 0.314, 0.143 + 0.015 * j, 2.464, 0.062, PLASTER)
    g.flat(-0.17, 50.847, 0.135, 2.364, 3.243, PAVING)
    slope(park)
    grove()


def records():
    data = district.data()
    wings = {r[0]: r[1][0] for r in data["buildings"] if r[0] in (WING, CAFE)}
    wild = next(q[1][0] for q in data["parks"] if q[0] == SLOPE)
    paths = {
        r[0]: r
        for r in data["roads"]
        if r[0] in (147029952, 147029954, 634089380, 692944772)
    }
    if (
        len(wings[WING]) != 50
        or len(wings[CAFE]) != 6
        or len(paths[147029952][1]) != 13
    ):
        raise ValueError("Recheck the poolside openings against the revised map")
    return wings[WING], wings[CAFE], wild, paths


def run():
    r, c, park, roads = records()
    pavilions(r)
    pool()
    terrace(c)
    landscaping(park, roads)
