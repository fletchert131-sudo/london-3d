"""Lower roads and walk below Blackfriars Bridge.

The coordinates use the bridge frame and the 28 December 2026 map extract.
The longitudinal profile is an interpretation on the model's flat datum.
© OpenStreetMap contributors, ODbL. See Tests/CityAtlas.md.
"""

from itertools import pairwise
from math import atan2, pi

import mesh

ROAD, FLAGS, KERB, WHITE, YELLOW, GRATE = 104, 105, 106, 107, 108, 110
ASHLAR, CONCRETE, IRON, PANEL, RED, LIGHT = 182, 190, 228, 222, 184, 247
UNDER, TUBE, PAUL, SLIP = 60620, 60621, 60622, 60623

# A3211 ways 1378027989, 1378027990, 24667607. Eastbound has two
# running lanes on the north side. Way direction points west.
UNDERPASS = [
    (-193.2, 115.86),
    (-185.9, 115.8),
    (-32.8, 118.3),
    (17.2, 119),
    (38.8, 119.4),
    (59.87, 119.2),
]
# Ways 252610470, 320040503, 272617136, 400909508, 691832449.
RAMP = [
    (-174.9, 126.5),
    (-114.5, 127.5),
    (-96.6, 128.3),
    (-84.7, 130.5),
    (-70.4, 136.1),
    (-57.3, 143.1),
    (-36.5, 158),
    (-33.7, 160.1),
    (-29.5, 162.7),
    (-23.6, 165.2),
    (-14.5, 168.3),
]
BIKE = [
    (-175, 129.9),
    (-133.3, 130.3),
    (-107, 130.9),
    (-97.7, 131.2),
    (-87.5, 133.1),
    (-73.4, 138.5),
    (-63.4, 143.5),
    (-38.6, 160.7),
    (-31.3, 166.1),
    (-22.1, 172),
]


def interp(x, path):
    for (a, s), (b, t) in pairwise(path):
        if x <= b:
            return s + (t - s) * (x - a) / (b - a)
    return path[-1][1]


def line(g, path, x, y, h=0):
    return g.p(x, interp(x, path) + y, h)


def bed(g, path, a, b, s, t, h, m):
    mesh.quad(
        line(g, path, a, s, h),
        line(g, path, b, s, h),
        line(g, path, b, t, h),
        line(g, path, a, t, h),
        m,
        g.key,
    )


def face(g, path, a, b, y, h, z, m):
    mesh.quad(
        line(g, path, a, y, h),
        line(g, path, b, y, h),
        line(g, path, b, y, z),
        line(g, path, a, y, z),
        m,
        g.key,
    )


def drain(g, x, y, z):
    g.block(x, y, z, 0.589, 0.309, 0.018, IRON)
    for i in range(-3, 4):
        g.block(x + i * 0.077, y, z + 0.018, 0.024, 0.294, 0.011, 227)


def lanes(frame):
    g = frame.child(0, 0, key=UNDER)
    path = UNDERPASS
    for (a, _), (b, _) in pairwise(path):
        # A two-way cycle track follows ways 415673760, 1378027991 and
        # 406518850. Keep the refuge continuous under the bridge.
        for s, t, z, m in [
            (-5.872, -5.152, 0.292, FLAGS),
            (-5.152, -5.012, 0.294, KERB),
            (-5.012, 4.133, 0.17, ROAD),
            (4.133, 4.551, 0.293, KERB),
            (4.551, 7.721, 0.196, ROAD),
            (7.721, 7.962, 0.295, KERB),
            (-4.641, -4.524, 0.188, WHITE),
            (-2.074, -1.975, 0.188, WHITE),
            (-1.798, -1.702, 0.188, WHITE),
            (3.891, 3.972, 0.188, WHITE),
            (4.806, 4.882, 0.215, WHITE),
            (7.414, 7.498, 0.215, WHITE),
        ]:
            bed(g, path, a, b, s, t, z, m)
        for y in [-5.012, 4.133, 4.551, 7.721]:
            face(g, path, a, b, y, 0.145, 0.293, KERB)
    for x in range(-192, 58, 4):
        bed(g, path, x, x + 1.17, 1.069, 1.164, 0.191, WHITE)
        for a in [x, x + 2]:
            bed(g, path, a, a + 0.744, 6.097, 6.177, 0.213, WHITE)
        if x % 16 == 0:
            drain(g, x, interp(x, path) - 4.829, 0.174)
            drain(g, x, interp(x, path) + 3.676, 0.174)
    for x in range(-183, 54, 6):
        u = interp(x, path) + 4.336
        g.block(x, u, 0.292, 0.074, 0.079, 0.87, IRON)
        g.block(x, u, 0.848, 0.089, 0.091, 0.158, PANEL)
        g.block(x, u, 1.15, 0.096, 0.102, 0.02, 227)
    for x in [-132, -72, -39, -7, 29, 52]:
        u = interp(x, path)
        for off, sgn in [(5.362, -1), (6.928, 1)]:
            f = g.child(x, u + off, pi if sgn < 0 else 0)
            f.face(
                (-0.941, -0.052, 0.218),
                (0.593, -0.052, 0.218),
                (0.593, 0.052, 0.218),
                (-0.941, 0.052, 0.218),
                WHITE,
            )
            for k in (-1, 1):
                f.face(
                    (0.291, 0.278 * k, 0.218),
                    (0.956, 0.004 * k, 0.218),
                    (0.691, 0.004 * k, 0.218),
                    (0.26, 0.147 * k, 0.218),
                    WHITE,
                )


def portal(frame):
    # Two square-edged concrete cheeks, painted panels and inset
    # delineators. The tall flanking walls taper back to the low kerb.
    g = frame.child(0, 0, key=TUBE)
    for y, h in [(-5.77, 4.972), (8.176, 4.694)]:
        side = 1 if y < 0 else -1
        for a, b, z1, z2 in [
            (-118, -34, 0.416, h),
            (-34, 18, h, h),
            (18, 52, h, 1.063),
        ]:
            for offset in [0, -0.34 * side]:
                mesh.quad(
                    line(g, UNDERPASS, a, y + offset, 0.06),
                    line(g, UNDERPASS, b, y + offset, 0.06),
                    line(g, UNDERPASS, b, y + offset, z2),
                    line(g, UNDERPASS, a, y + offset, z1),
                    CONCRETE,
                    g.key,
                )
            mesh.quad(
                line(g, UNDERPASS, a, y, z1),
                line(g, UNDERPASS, b, y, z2),
                line(g, UNDERPASS, b, y - 0.34 * side, z2),
                line(g, UNDERPASS, a, y - 0.34 * side, z1),
                ASHLAR,
                g.key,
            )
        for i in range(-49, 22):
            x = 2.31 * i
            f = g.child(x, interp(x, UNDERPASS) + y, 0.015)
            z = min(h, h * (x + 118) / 84, h * (52 - x) / 34 + 0.58)
            if z < 0.89:
                continue
            f.block(0, side * 0.025, 0.297, 2.286, 0.093, min(2.28, z - 0.463), PANEL)
            if i % 2 == 0:
                f.block(0, side * 0.124, 0.552, 1.107, 0.109, 0.245, IRON)
                f.block(0, side * 0.195, 0.59, 0.991, 0.045, 0.167, LIGHT)
            if z > 3.56:
                f.block(1.016, side * 0.087, 0.143, 0.087, 0.146, z - 0.246, IRON)
                f.block(1.016, side * 0.102, 2.212, 0.127, 0.11, 0.085, 227)
        for x in [-22.9, 15.73]:
            y0 = interp(x, UNDERPASS) + y
            g.block(x, y0 - side * 0.535, 0.07, 0.841, 1.142, h - 0.03, ASHLAR)
            g.block(x, y0 - side * 0.535, h - 0.54, 1.077, 1.264, 0.456, PANEL)
    # A level soffit over the lower carriageway. Parallel strips of
    # cool white light run uninterrupted past the protected cycle track.
    for i in range(-11, 8):
        x = i * 2.042
        y = interp(x, UNDERPASS) + 1.093
        g.block(x, y, 4.642, 2.039, 13.722, 0.253, IRON)
        g.block(x - 1.016, y, 4.528, 0.159, 13.719, 0.115, CONCRETE)
        for r in [-2.89, 3.651]:
            g.block(x, y + r, 4.469, 2.061, 0.486, 0.073, IRON)
            for k in (-1, 1):
                g.block(x, y + r + 0.126 * k, 4.423, 1.979, 0.083, 0.055, LIGHT)
    # Solid bearings behind the edge of the iron arch.
    g.block(-0.098, 109.743, 0.032, 33.36, 5.327, 4.762, CONCRETE)
    # Paul's Walk, mapped through-route 320247379.
    f = frame.child(0, 0, key=PAUL)
    path = [(-37.7, 100.543), (-25.8, 101.8), (-21.3, 102), (16.3, 103.0), (56, 104.17)]
    for (a, _), (b, _) in pairwise(path):
        bed(f, path, a, b, -1.987, 1.976, 0.292, FLAGS)
        for y in (-1.93, 1.901):
            bed(f, path, a, b, y - 0.062, y + 0.062, 0.301, KERB)
    for i in range(-8, 9):
        x = i * 1.965
        f.block(x, 107.04, 0.091, 1.951, 0.192, 3.721, ASHLAR)
        f.block(x, 106.93, 0.077, 1.953, 0.163, 0.484, CONCRETE)
        if i % 3 == 0:
            f.block(x, 106.876, 2.733, 0.29, 0.098, 0.716, IRON)
            f.block(x, 106.763, 2.798, 0.227, 0.143, 0.587, LIGHT)


def ramp(frame):
    g = frame.child(0, 0, key=SLIP)
    for (a, _), (b, _) in pairwise(RAMP):
        outer = 1.81 if a < -60 else 2.08
        bed(g, RAMP, a, b, -outer, outer, 0.196, ROAD)
        if b <= -23:
            for r in (-1, 1):
                for off in (0.191, 0.329):
                    y = (outer - off) * r
                    bed(g, RAMP, a, b, y - 0.037, y + 0.037, 0.212, YELLOW)
                # Narrow edge against the grass, clear of the cycle track.
                y = outer * r
                bed(g, RAMP, a, b, y - 0.083, y + 0.083, 0.281, KERB)
                face(g, RAMP, a, b, y - 0.083 * r, 0.157, 0.281, KERB)
    for (a, _), (b, _) in pairwise(BIKE):
        bed(g, BIKE, a, b, -1.033, 1.033, 0.215, ROAD)
        for side in (-0.92, 0.92):
            bed(g, BIKE, a, b, side - 0.046, side + 0.046, 0.232, WHITE)
    for x in range(-173, -24, 3):
        bed(g, BIKE, x, x + 1.129, -0.036, 0.036, 0.236, WHITE)
    # Recovery of the side approach follows the OSM arm. The merge into
    # the existing junction is flush, with no raised kerb across it.
    for x in [-162, -133, -99, -78, -53]:
        y = interp(x, RAMP)
        g.block(
            x,
            y - 1.511,
            0.198,
            0.53,
            0.171,
            0.014,
            GRATE,
            atan2(interp(x + 0.5, RAMP) - y, 0.5),
        )


def abutments(frame, grade, west, east):
    # The approaches rise from the old network. Close their side faces
    # and return the rail along both graded flanks to the pavement.
    g = frame.child(0, 0, key=TUBE)
    for edge in (west, lambda _: east):
        for start, end, step in [(-173, -150, 1.5), (132, 162, 1.5)]:
            n = round((end - start) / step)
            for j in range(n):
                a = start + (end - start) * j / n
                b = start + (end - start) * (j + 1) / n
                u, v = edge(a), edge(b)
                g.face(
                    (u, a, 0.026),
                    (v, b, 0.026),
                    (v, b, grade(b) - 0.41),
                    (u, a, grade(a) - 0.41),
                    CONCRETE,
                )
                if min(grade(a), grade(b)) < 0.64:
                    continue
                g.block(u, a, grade(a) + 0.192, 0.095, 0.094, 1.064, IRON)
                for z, s in [(0.674, 0.052), (1.218, 0.079)]:
                    g.rail((u, a, grade(a) + z), (v, b, grade(b) + z), s, IRON)


def lower(frame, grade, west, east):
    lanes(frame)
    portal(frame)
    ramp(frame)
    abutments(frame, grade, west, east)
