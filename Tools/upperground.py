"""One Blackfriars forecourt and Cycleway 6. December 2026 street geometry.

The service turn and side road cross the old horizon boundary. Join both ends
in the same plane and carry the cycle track over each entry. Coordinates are in
the same metre grid as the city and the map. Paint and setts are representative.
"""

from itertools import pairwise
from math import cos, pi, sin, tau

import mesh
import shapely as sh
from bank_forms import Frame
from bank_street import signal
from shapely.ops import substring
from stockedge import elevation

from riverside import crown

K = 31341
A = 0.082
T = 0.153
D = 0.101
# OSM ways 941826920, 407604637/644, 407604636, 407604634, 1264464172.
DRIVE = [
    (-1379.94, -262.44),
    (-1388.74, -262.34),
    (-1391.96, -261.58),
    (-1394.1, -260.29),
    (-1394.67, -258.19),
    (-1395.01, -238.59),
    (-1393.43, -237.02),
    (-1390.59, -236.38),
    (-1384.08, -232.36),
    (-1379.6, -231.51),
]
TRACK = [
    (-1391.02, -315.17),
    (-1390.88, -308.05),
    (-1390.06, -276.54),
    (-1389.03, -266.56),
    (-1388.36, -254.73),
    (-1387.88, -206.31),
    (-1387.74, -201.74),
    (-1387.3, -191.31),
    (-1388.18, -185.73),
    (-1390.8, -175.24),
]
WEST = [
    (-1385.30, -315.71),
    (-1385.24, -308.31),
    (-1385.15, -300.22),
    (-1384.69, -292.59),
    (-1380.21, -268.99),
    (-1379.43, -228.56),
    (-1377.04, -223.63),
    (-1377.56, -217.50),
    (-1378.53, -192.03),
    (-1379.47, -181.73),
]
EAST = [
    (-1376.82, -319.25),
    (-1376.23, -310.1),
    (-1375.39, -298.57),
    (-1373.45, -229.05),
    (-1377.04, -223.63),
]
SIDE = [
    (-1439.27, -204.08),
    (-1417.79, -203.74),
    (-1397.48, -204),
    (-1392.59, -204.45),
    (-1387.88, -206.31),
    (-1384.87, -209.01),
    (-1377.56, -217.5),
]
CAMERAS = [
    ("Cycleway 6", (-1393.66, -274.33, 1.794), (-1388.15, -237.23, 3.849), 61),
    ("Upper Ground", (-1399.97, -198.721, 1.961), (-1386.93, -207.46, 3.854), 64),
    (
        "Christchurch junction",
        (-1385.54, -308.466, 17.92),
        (-1380.66, -277.62, 2.565),
        51,
    ),
    (
        "Blackfriars drop off",
        (-1390.57, -250.108, 1.941),
        (-1392.765, -239.18, 3.49),
        60,
    ),
]


def cover(p, z, m):
    for region in mesh.pieces(p):
        if region.area < 0.0004:
            continue
        mesh.cap(mesh.plan(region, z), m, K)


def line(path, z, width, m, visible=None):
    q = path.buffer(width / 2, cap_style="flat", join_style="mitre")
    cover(q if visible is None else q.intersection(visible), z, m)


def dash(path, step, length, width, z, mat, visible):
    a = 0.35
    while a + length < path.length:
        line(substring(path, a, a + length), z, width, mat, visible)
        a += step


def wheel(f, u, v, r):
    for j in range(14):
        a, b = j * tau / 14, (j + 1) * tau / 14

        def xy(t, scale):
            return (u + cos(t) * r * scale, v + sin(t) * r * scale * 1.38, D + 0.013)

        f.plate(xy(a, 1), xy(b, 1), xy(b, 0.754), xy(a, 0.754), 107)


def bicycle(y, side, track):
    section = track.project(sh.Point(-1388.6, y))
    pt = track.interpolate(section)
    f, _ = elevation(pt.coords[0], track.interpolate(section + 1).coords[0], K)
    g = f.at(0, side * 0.85, pi * 0.5 if side > 0 else -pi * 0.5)
    for j in (-1, 1):
        wheel(g, 0, j * 0.576, 0.212)
    for a, b in [
        ((0, -0.576), (-0.138, 0.134)),
        ((0, -0.576), (0.167, -0.136)),
        ((0.167, -0.136), (-0.138, 0.134)),
        ((0.167, -0.136), (-0.022, 0.482)),
        ((0, 0.576), (-0.177, 0.289)),
        ((-0.366, 0.289), (0.083, 0.289)),
        ((0.073, -0.164), (0.323, -0.164)),
    ]:
        x, z = elevation(g.p(*a, 0)[:2], g.p(*b, 0)[:2], K)
        x.flat(z / 2, 0, D + 0.0125, z, 0.056, 107)
    g.plate(
        (-0.223, 1.141, D + 0.013),
        (0, 1.431, D + 0.013),
        (0.223, 1.141, D + 0.013),
        (0, 1.26, D + 0.013),
        107,
    )


def ducts(x, y):
    f = Frame(x, y, 0.03, key=K)
    f.block(0, 0, T, 0.649, 0.658, 0.014, 110)
    for j in (-1, 1):
        f.block(0.291 * j, 0, T + 0.016, 0.017, 0.57, 0.008, 113)
        f.block(0, 0.291 * j, T + 0.016, 0.582, 0.017, 0.008, 113)
    for j in range(8):
        f.block(0, (j - 3.5) * 0.065, T + 0.017, 0.524, 0.012, 0.012, 113)


def lamp(x, y, side):
    f = Frame(x, y, 0 if side > 0 else pi, key=K)
    f.lathe(
        0,
        0,
        [
            (T, 0.172),
            (0.282, 0.164),
            (0.298, 0.112),
            (0.845, 0.114),
            (0.866, 0.089),
            (6.92, 0.061),
        ],
        228,
        9,
    )
    f.lathe(0, 0, [(0.914, 0.093), (0.982, 0.093)], 204, 9)
    f.rail((0, 0, 6.61), (0.736, 0, 7.027), 0.098, 228)
    f.rail((0.736, 0, 7.027), (1.326, 0, 7.113), 0.107, 228)
    f.block(1.676, 0, 7.063, 0.927, 0.329, 0.124, 229)
    f.block(1.679, 0, 7.029, 0.714, 0.218, 0.031, 193)
    f.block(0.098, 0, 0.494, 0.06, 0.162, 0.44, 204)
    f.block(0.127, 0, 0.752, 0.015, 0.136, 0.118, 203)


def run():
    track = sh.LineString(TRACK)
    cycle = track.buffer(1.755, cap_style="flat", join_style="round")
    drive = sh.LineString(DRIVE).buffer(2.128, quad_segs=4)
    ext = sh.LineString(SIDE).buffer(2.937, cap_style="flat", quad_segs=3)
    a201 = sh.Polygon(
        [
            (-1384.44, -181.8),
            (-1382.683, -216.2),
            (-1383.262, -225.0),
            (-1384.576, -235.0),
            (-1385.159, -265.0),
            (-1388.66, -290.0),
            (-1390.93, -300.1),
            (-1390.98, -317.12),
            (-1368.31, -317.13),
            (-1371.08, -302.3),
            (-1368.586, -234.73),
            (-1372.63, -216.0),
            (-1374.465, -181.8),
        ]
    )
    st = sh.LineString(
        [
            (-1439.1, -311.26),
            (-1420.98, -311.32),
            (-1412.11, -307.5),
            (-1390.88, -308.05),
            (-1385.24, -308.31),
        ]
    )
    sw = sh.LineString(
        [
            (-1420.91, -311.32),
            (-1414.97, -314.73),
            (-1391.02, -315.17),
            (-1385.3, -315.71),
        ]
    )
    asphalt = sh.union_all(
        [
            drive,
            ext,
            a201,
            st.buffer(3.565, cap_style="flat"),
            sw.buffer(3.565, cap_style="flat"),
        ]
    )
    bound = sh.box(-1438.55, -318.37, -1368.2, -184.21)
    exclude = sh.box(-1434, -311.8, -1414.83, -295.12)
    local = (
        sh.box(-1398, -299.5, -1366.3, -180)
        .union(sh.box(-1428, -208, -1390, -199))
        .union(sh.box(-1428, -317.91, -1393, -305.0))
    )
    stubs = sh.union_all(
        [
            sh.box(-1440, -318, -1435, -303),
            sh.box(-1440, -212, -1414, -196),
            sh.box(-1393, -186, -1368, -179),
            sh.box(-1387, -321, -1362, -302.5),
        ]
    )
    join = local.difference(stubs)
    cover(asphalt.intersection(bound), A, 104)
    cover(asphalt.difference(asphalt.buffer(-0.204)).intersection(join), A + 0.004, 113)
    # The flanking apron is a separate band of granite setts, extending to
    # the bellmouth with continuous lips around the U-shaped pull-in.
    cover(drive.intersection(sh.box(-1398, -270, -1384.1, -220)), A + 0.008, 111)
    cover(cycle, D, 104)
    motor = asphalt.union(cycle)
    edge = motor.buffer(0.61).difference(motor).intersection(join).difference(exclude)
    apron = motor.buffer(1.424).difference(motor).intersection(join).difference(exclude)
    cover(apron, T - 0.012, 105)
    kerb = motor.buffer(0.232, quad_segs=3).difference(motor).intersection(edge)
    cover(kerb, T, 106)
    for region in mesh.pieces(kerb):
        for a, b in pairwise(region.exterior.coords):
            if dist_xy(a, b) < 0.024:
                continue
            mesh.quad((*a, A), (*b, A), (*b, T), (*a, T), 106, K)
            if dist_xy(a, b) > 1.834:
                f, w = elevation(a, b, K)
                n = round(w / 1.078)
                for j in range(1, n):
                    f.flat(w * j / n, 0, T + 0.002, 0.013, 0.319, 113)
    # Splitter islands between the two-way track and northbound traffic.
    for y0, y1 in (
        (-285.46, -267.61),
        (-258.19, -246.36),
        (-240.9, -238.55),
        (-229.41, -211.64),
        (-197.24, -188.61),
    ):
        median = sh.box(-1388, y0, -1381, y1).difference(motor.buffer(0.03))
        for reg in mesh.pieces(median):
            if reg.area < 1 or reg.centroid.x > -1382:
                continue
            cover(reg, T + 0.008, 106)
            cover(reg.buffer(-0.227), T + 0.014, 105)
    clear = sh.union_all(
        [sh.box(-1395, y - 2.24, -1364, y + 2.24) for y in (-292.59, -197.92, -243.35)]
    )
    open_road = a201.difference(clear.buffer(0.83)).difference(cycle)
    centre = sh.LineString(
        [
            (-1378.2, -285.31),
            (-1376.861, -233.7),
            (-1377.31, -224.93),
            (-1377.58, -217.5),
            (-1378.5, -192),
        ]
    )
    dash(centre, 6.37, 3.922, 0.143, A + 0.017, 107, open_road)
    for trackway in (sh.LineString(WEST[1:6]), sh.LineString(EAST[1:4])):
        dash(trackway, 5.674, 2.094, 0.12, A + 0.013, 107, open_road)
    for shift in (0.196, 0.38):
        # Red route restriction stops at the crossing and vehicle entrances.
        a = sh.LineString(
            [
                (-1371.09, -300.9),
                (-1368.69, -235.1),
                (-1372.79, -216.3),
                (-1374.364, -184.8),
            ]
        )
        line(a.offset_curve(shift), A + 0.021, 0.093, 129, open_road)
    safe = (
        cycle.difference(drive.buffer(0.13))
        .difference(ext.buffer(0.06))
        .difference(clear)
    )
    for shift in (-1.66, 1.66):
        line(track.offset_curve(shift), D + 0.012, 0.1, 107, cycle)
    dash(track, 3.31, 0.843, 0.082, D + 0.011, 107, safe)
    for q in (-280, -252, -222):
        for side in (-1, 1):
            bicycle(q, side, track)
    for q in (-197.92, -292.59):
        start = track.interpolate(track.project(sh.Point(-1388, q))).x
        for j in range(64):
            x = start - 2.18 + j * 0.368
            for sign in (-1, 1):
                y = q + sign * 1.948
                if not motor.covers(sh.Point(x, y)):
                    continue
                z = D + 0.021 if cycle.covers(sh.Point(x, y)) else A + 0.021
                mesh.box(x, y, z, 0.135, 0.135, 0.009, 107, K)
        for x in [start - 2.142, (-1370.223 if q < -250 else -1373.246)]:
            u = Frame(x, q, 0.027, key=K)
            u.block(0, 0, T - 0.009, 0.864, 3.845, 0.018, 109)
            for i in range(9):
                for k in range(26):
                    u.block(
                        0.082 * (i - 4),
                        0.14 * (k - 12.5),
                        T + 0.009,
                        0.041,
                        0.041,
                        0.005,
                        109,
                    )
    for x, y, theta in (
        (-1384.12, -201.61, pi * 0.5),
        (-1372.64, -194.14, -pi * 0.5),
        (-1384.43, -218.296, pi * 0.5),
        (-1392.973, -289.431, pi * 0.5),
        (-1370.14, -296.421, -pi * 0.5),
        (-1397.08, -302.848, 0),
    ):
        f = Frame(x, y, theta, z=-0.106, key=K)
        signal(f, 2 if theta != 0 else 0)
    for u, v in [
        (-1392.62, -284.37),
        (-1385.96, -254.61),
        (-1385.71, -224.71),
        (-1399.44, -302.71),
        (-1370.086, -289.81),
        (-1368.623, -251.53),
        (-1372.328, -210.24),
    ]:
        lamp(u, v, 1 if u < -1383 else -1)
    for x, y in [
        (-1392.75, -277.31),
        (-1392.97, -286.26),
        (-1392.55, -298.48),
        (-1391.35, -224.79),
        (-1391.0, -215.394),
        (-1391.39, -249.41),
    ]:
        ducts(x, y)
    # Blackfriars plaza. A calm, uninterrupted approach to the entrance.
    for x, y in (
        (-1397.652, -227.5),
        (-1397.488, -234.66),
        (-1394.52, -275.98),
        (-1395.648, -286.38),
        (-1401.38, -297.632),
    ):
        f = Frame(x, y, 0, key=K)
        f.block(0, 0, 0.035, 1.383, 1.457, 0.117, 110)
        for j in (-1, 1):
            for n in range(7):
                f.block(0.179 * (n - 3), j * 0.4, 0.153, 0.057, 0.48, 0.008, 113)
        crown(x, y, 0.148, 5.936 + (int(-y) % 4) * 0.774, 1.573, K, small=True)


def dist_xy(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
