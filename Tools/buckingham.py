"""The east range, ceremonial gates and the Queen Victoria Memorial."""

from math import sin, cos, pi
from bank_forms import Frame, LANTERN
from wren import ASH, TRIM, SHADE, LEAD, GILT, IRON, BRONZE, MARBLE, order, cornice, pediment, block, panel
from horse import sash, balustrade, chimney
from fleet import face, rect
from mesh import prism, pieces, cap, plan
from shapely.geometry import Point
from shapely import affinity
from victory import victory

axis = Frame(-3893.55, -902.30, 0.5828, key=59100)


def standard(g, w=4.8, h=2.4):
    def edge(j, z):
        u = j / 15
        return (0.34 * sin(9 * u) + 0.11 * sin(18 * u), w * u, z - 0.45 * u + 0.12 * sin(11 * u))

    for j in range(15):
        g.face(edge(j, 0), edge(j + 1, 0), edge(j + 1, h), edge(j, h), 133)
        for side in (-1, 1):
            for rise, thick, m in [
                (0, 0.18, 132),
                (1, 0.18, 132),
                (0, 0.067, 129),
                (1, 0.067, 129),
                (0.5, 0.33, 132),
                (0.5, 0.19, 129),
            ]:

                def p(i, s):
                    a, b, z = edge(
                        i, h * ((i / 15 if rise == 0 else 1 - i / 15 if rise == 1 else 0.5) + s * thick * 0.5)
                    )
                    return (
                        a + side * (0.014 + (m == 129) * 0.019),
                        b,
                        max(edge(i, 0)[2], min(z, edge(i, h)[2])),
                    )

                g.face(p(j, -1), p(j + 1, -1), p(j + 1, 1), p(j, 1), m)
            for thick, m in [(0.165, 132), (0.094, 129)]:

                def cross(u, k):
                    x, y, z = edge(15 * u, k * h)
                    return x + side * (0.046 + 0.02 * (m == 129)), y, z

                a = max(0.5 - thick / 2, j / 15)
                b = min(0.5 + thick / 2, (j + 1) / 15)
                if b > a:
                    g.face(cross(a, 0), cross(b, 0), cross(b, 1), cross(a, 1), m)


def fret(f, w, h, ornate=False):
    for z in [0.33, 0.71, h - 0.34, h - 0.13]:
        f.block(0, 0, z, 0.104, w, 0.084, IRON)
    n = round(w / 0.208)
    for j in range(n + 1):
        y = w * (j / n - 0.5)
        finish = h + (0.52 * (2 * y / w) ** 2 if ornate else 0)
        f.block(0, y, 0.22, 0.049, 0.047, finish - 0.19, IRON)
        if ornate or j % 3 == 0:
            f.lathe(0, y, [(finish - 0.08, 0.04), (finish + 0.09, 0.074), (finish + 0.26, 0.009)], GILT, 5)
    if ornate:
        for s in (-1, 1):
            f.block(0, s * w * 0.249, 0.22, 0.18, 0.14, h + 0.38, IRON)
            for j in range(7):
                u = f.child(-0.09, s * (j + 1) * w / 16, 0, h - 0.7)
                u.rail((0, -0.155, 0), (0, 0, 0.34), 0.052, GILT)
                u.rail((0, 0.155, 0), (0, 0, 0.34), 0.052, GILT)
        f.disk(-0.125, 0, h - 0.75, 0.51, GILT)
        f.disk(-0.143, 0, h - 0.75, 0.381, IRON)
        for j in range(8):
            a = j * pi / 4
            f.rail((-0.17, 0, h - 0.75), (-0.17, 0.35 * sin(a), h - 0.75 + 0.35 * cos(a)), 0.059, GILT)
        f.ball(-0.12, 0, h - 0.14, 0.21, 0.37, 0.16, GILT, 8, 4)
        f.rail((-0.14, 0, h), (-0.14, 0, h + 0.32), 0.058, GILT)


def gateway(g, w=5.6):
    for s in (-1, 1):
        p = g.child(0, s * (w / 2 + 0.66))
        for z, d, h, m in [
            (0.23, 1.93, 0.43, ASH),
            (0.62, 1.65, 0.58, SHADE),
            (1.18, 1.42, 3.98, TRIM),
            (5.11, 1.71, 0.22, ASH),
            (5.32, 1.96, 0.28, TRIM),
            (5.59, 1.47, 0.66, ASH),
            (6.22, 1.82, 0.19, TRIM),
        ]:
            p.block(0, 0, z, d, d, h, m)
        p.lathe(
            0, 0, [(6.37, 0.45), (6.56, 0.39), (6.65, 0.52), (7.13, 0.6), (7.4, 0.17), (7.52, 0.03)], TRIM, 12
        )
        p.block(-0.74, 0, 1.6, 0.07, 0.91, 3.09, ASH)
        p.disk(-0.804, 0, 3.42, 0.375, GILT)
        p.block(-1.05, 0, 4.65, 0.82, 0.11, 0.135, BRONZE)
        p.lathe(-1.42, 0, [(4.72, 0.095), (4.93, 0.212), (5.31, 0.265), (5.48, 0.013)], IRON, 6)
        p.lathe(-1.42, 0, [(4.94, 0.227), (5.3, 0.28)], LANTERN, 6)
    fret(g, w, 4.23, True)


def wing(f, w, bays, pavilion, centre):
    f.block(1.15, 0, 0.06, 2.24, w, 19.92, ASH)
    for z, d, h, m in [
        (0, 0.55, 0.78, SHADE),
        (0.77, 0.58, 0.19, TRIM),
        (5.85, 0.51, 0.33, SHADE),
        (6.17, 0.78, 0.36, TRIM),
        (6.52, 0.7, 0.22, ASH),
        (18.1, 0.5, 0.59, ASH),
    ]:
        block(f, 0.12, 0, z, w, d, h, m)
    pitch = w / bays
    for j in range(bays):
        y = (j + 0.5) * pitch - w / 2
        t = f.child(0, y, 0, 0, key=f.key + j * 61)
        arched = centre and j == 1 or (not pavilion and j == 3)
        for s in (-1, 1):
            for k in range(10):
                block(t, 0.1, s * (pitch / 4 + 0.704), 0.95 + k * 0.49, pitch / 2 - 1.444, 0.193, 0.461, ASH)
        panel(t, -0.04, 0, 0.69, 2.9, 3.66, 117)
        if arched:
            t.disk(-0.055, 0, 3.92, 1.46, 117)
            t.arch(-0.48, 0, 3.92, 1.47, 0.34, 0.51, TRIM, 17)
            for k in range(11):
                a = pi * (k + 1) / 12
                t.rail((-0.117, 0, 3.93), (-0.117, 1.438 * cos(a), 3.93 + 1.438 * sin(a)), 0.05, GILT)
        else:
            block(t, 0.03, 0, 4.25, 3.36, 0.48, 0.24, TRIM)
            sash(t, 0, 4.73, 2.17, 0.84)
        for s in [-1, 1]:
            block(t, 0.01, s * 1.63, 0.71, 0.33, 0.49, 3.5, TRIM)
        if pavilion or arched:
            fret(t.child(-0.13, 0), 2.7, 3.98)
        else:
            sash(t, 0, 1.13, 2.07, 2.82)
        sash(t, 0, 7.16, 2.33, 4.34, 1 if j % 2 else 2, 17)
        sash(t, 0, 14.07, 2.08, 2.61, 3, 31)
        block(t, 0.097, 0, 12.98, 2.51, 0.203, 0.148, SHADE)
        for s in (-1, 1):
            t.block(-0.42, s * 0.89, 6.11, 0.92, 0.38, 0.65, TRIM)
    for j in range(bays + 1):
        t = f.child(0, j * pitch - w / 2)
        if pavilion and 0 < j < bays:
            for k in [-0.57, 0.57] if centre else [0]:
                order(t, -0.52, k, 6.68, 11.54, 0.485 if centre else 0.57, 14, True)
        else:
            block(t, 0.14, 0, 6.72, 0.91, 0.64, 11.42, TRIM)
            for k in [-2, -1, 0, 1, 2]:
                block(t, -0.48, k * 0.143, 7.44, 0.047, 0.041, 9.49, ASH)
            for z, d in [(6.75, 0.41), (17.16, 0.32), (17.65, 0.46)]:
                block(t, 0.14, 0, z, 1.38, 0.91, d, TRIM)
    cornice(f, -0.15, 0, 18.68, w, 1.31, True)
    d = 2.97 if centre else 1.27
    block(f, 0.12, 0, 6.51, w + 0.39, d + 0.38, 0.312, TRIM)
    balustrade(f, -d, 0, 6.81, w, bays)
    if centre:
        for s in (-1, 1):
            balustrade(f.child(-d / 2, s * w * 0.5, s * pi / 2), 0, 0, 6.8, d, 1)
            for j in range(4):
                t = f.child(0, s * (1.15 + 1.98 * j))
                t.limb((-0.43, 4e-3, 5), (-2.46, 0, 6.58), 0.18, 0.36, ASH, 8)
    if pavilion:
        f.block(5, 0, 19.93, 10.43, w, 2.11, ASH)
        for k in range(3):
            block(f, -0.2, w * (k - 1) * 0.318, 20.32, w * 0.274, 0.1, 1.06, TRIM)
        pediment(f, -0.79, 22.15, w + 0.8, 2.87 if centre else 2.3, 1.5, ASH)
        f.disk(-0.87, 0, 23.18, 0.814, TRIM)
        for s in (-1, 1):
            for j in range(6):
                f.ball(
                    -0.91,
                    s * (1.13 + j * 0.69),
                    22.64 + 0.11 * cos(j),
                    0.203,
                    0.44,
                    0.21 + 0.083 * (5 - j),
                    TRIM,
                    8,
                    4,
                )
    else:
        balustrade(f, -0.22, 0, 20.02, w, bays)


def palace(q):
    f = axis.child(-97.12, 1.06, pi)
    main = q.difference(rect(f, -2.08, 0, 6, 110))
    from arches import bays

    def front(t):
        x, y = t.x - f.x, t.y - f.y
        return abs(y * f.c - x * f.s) < 54.5 and abs(x * f.c + y * f.s) < 4.55

    for b in pieces(main):
        prism(b, 0.01, 19.46, ASH, 59110, LEAD)
        bays(b, 19.46, 59015, skip=front)
    for s in [-1, 1]:
        for y, w, b, d in [(24.7, 30.6, 7, 2.1), (46.8, 13.6, 3, 0.76)]:
            wing(f.child(d, s * y, key=59150 + int(y)), w, b, b == 3, False)
        for y in [-42, -24, -6, 12, 30, 48]:
            chimney(f, 6, y, 19.42, 3.4)
        for j in range(15):
            t = f.child(78 - j * 4.45, s * 37, -s * pi / 2)
            for z in (1.41, 7.46, 13.89):
                sash(t, 0, z, 1.92, 3.01)
    wing(f, 18.8, 3, True, True)
    for y in range(-34, 36, 5):
        t = f.child(16.25, y, pi)
        for z in (1.51, 7.22, 13.75):
            sash(t, 0, z, 2.17, 3.26, 1 if z == 7.22 else 0)
    for x, y, w, d in [(8.6, 0, 10, 102), (104, 0, 16, 110), (52, -46, 74, 9), (52, 46, 74, 9)]:
        f.block(x, y, 19.43, w, d, 0.46, LEAD)
        for k in range(-4, 5):
            f.block(x + k * w / 10, y, 19.87, 0.095, d, 0.13, 176)
    for s in [-1, 1]:
        for x in range(16, 101, 13):
            chimney(f, x, 46 * s, 19.88, 3.2)
    f.lathe(7.6, 0, [(19.8, 0.26), (23, 0.19), (34.8, 0.09)], IRON, 9)
    f.ball(7.6, 0, 34.87, 0.17, 0.17, 0.17, GILT)
    standard(f.child(7.6, 0, 0, 32.16))
    face(rect(f, -25.52, 0, 55.81, 138), 0.296, 105)
    for s in [-1, 1]:
        for y in [10.95, 36.74]:
            # Sentry box with pitched zinc hood and raised stone threshold.
            g = f.child(-5.35, s * y)
            g.block(0, 0, 0.3, 2.05, 1.62, 0.16, SHADE)
            g.block(0.59, 0, 0.46, 0.17, 1.29, 2.49, IRON)
            for k in [-1, 1]:
                g.block(0, k * 0.595, 0.46, 1.29, 0.115, 2.49, IRON)
                g.block(-0.675, k * 0.595, 0.48, 0.074, 0.11, 2.37, GILT)
            g.gable(-0.87, 0, 2.93, 0.81, 0.48, 1.71, LEAD)
            g.block(0, 0, 2.87, 1.63, 1.46, 0.12, IRON)
            g.disk(-0.883, 0, 3.045, 0.143, GILT)
            g.block(-0.83, 0, 0.47, 0.52, 0.37, 0.88, IRON)
            g.limb((-0.83, 0, 1.32), (-0.81, 0, 1.86), 0.189, 0.273, 129)
            g.ball(-0.81, 0, 2.062, 0.13, 0.13, 0.23, ASH)
            g.ball(-0.79, 0, 2.336, 0.215, 0.213, 0.34, IRON)
            g.block(-0.96, 0.236, 0.64, 0.055, 0.04, 1.52, LEAD)
    for pos in (-42, 0, 42):
        gateway(f.child(-53.5, pos), 6.4 if pos == 0 else 5.6)
    for a, b in [(-69, -46.2), (-37.76, -4.6), (4.6, 37.76), (46.2, 69)]:
        fret(f.child(-53.5, (a + b) / 2), b - a, 3.19)
    for s in (-1, 1):
        fret(f.child(-24, 69 * s, pi / 2), 59, 3.19)
        for y in [13, 22, 31, 54, 63]:
            f.lathe(-53.45, s * y, [(0.22, 0.19), (3.5, 0.118), (3.72, 0.21), (4, 0.04)], IRON, 8)


def memorial():
    f = axis
    for r, z, h, m in [
        (42.3, 0.025, 0.194, 106),
        (41.85, 0.214, 0.16, 105),
        (33, 0.35, 0.25, ASH),
        (31, 0.59, 0.12, TRIM),
    ]:
        f.lathe(0, 0, [(z, r), (z + h, r)], m, 80)
    for s in [-1, 1]:
        pond = affinity.rotate(
            affinity.scale(Point(*f.p(0, 20 * s)[:2]).buffer(1, quad_segs=16), 19.2, 8.94),
            f.a,
            use_radians=True,
        )
        for b in [pond, pond.buffer(-0.55)]:
            cap(plan(b, 0.776 if b == pond else 0.798), MARBLE if b == pond else 2, 59201)
        for x in (-18.4, 18.4):
            t = f.child(x, 15.4 * s, pi / 2 if s > 0 else -pi / 2, 0.67)
            t.block(0, 0, 0, 4.51, 3.44, 1.44, ASH)
            t.block(0, 0, 1.39, 4.84, 3.7, 0.29, TRIM)
            t.ball(0, 0, 2.76, 1.91, 0.67, 0.79, BRONZE)
            t.ball(1.24, 0, 3.51, 0.84, 0.85, 0.93, BRONZE)
            t.ball(1.87, 0, 3.41, 0.48, 0.48, 0.39, BRONZE)
            for a in (-1, 1):
                for k in (-1, 1):
                    t.limb((a * 1.13, k * 0.51, 2.74), (a * 1.37, k * 0.54, 1.64), 0.29, 0.185, BRONZE)
                t.ball(1.66, a * 0.49, 4.11, 0.195, 0.134, 0.23, BRONZE)
                t.ball(1.83, a * 0.316, 3.694, 0.146, 0.107, 0.125, IRON)
            for j in range(16):
                y = 0.75 * cos(j * pi / 8)
                z = 0.75 * sin(j * pi / 8)
                t.limb((1.35, y, 3.52 + z), (1, y * 1.15, 3.26 + z), 0.136, 0.082, BRONZE)
    from wren import figure

    for side in [-1, 1]:
        g = axis.child(0, 16.45 * side, -side * pi / 2, 0.81)
        g.block(0, 0, 0, 4.12, 6.43, 1.4, ASH)
        g.block(0, 0, 1.39, 4.44, 6.77, 0.228, TRIM)
        g.block(0, 0, 1.61, 3.22, 4.47, 1.09, MARBLE)
        for k in [-1, 0, 1]:
            figure(g.child(-0.33, k * 1.41, 0, 2.68), 3.36 + 0.44 * (k == 0), BRONZE)
        for j in range(7):
            t = g.child(-2.13, (j - 3) * 0.75)
            t.ball(0, 0, 1.03, 0.22, 0.28, 0.24, BRONZE)
            for i in range(9):

                def jet(k):
                    return (-k * 0.31, 0, 1.04 + 0.082 * k - 0.0214 * k * k)

                t.rail(jet(i), jet(i + 1), 0.052, 132)
    victory(f.child(0, 0, 0, 0.56))
