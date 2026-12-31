"""London Stadium in football configuration, with the Orbit on the east plaza."""

from math import atan2, cos, hypot, pi, sin, tau

from bank_forms import Frame
from lettering import letters
from mesh import beam, cap, quad, shell, tri
from shapely.geometry import Point, Polygon
from wren import block, panel

EXCLUDE = {1169737833, 10266378, 486297861, 576808926, 843430380, 843430381, 149637725}
F = Frame(4719.3, 3195.4, -0.02139, key=51700)
ORBIT = Frame(4962.6, 3153.2, -0.7, key=51704)
CLARET, STAINLESS, ASH, WHITE, SHADOW, SLATE, BLACK, CRIMSON = 223, 227, 176, 132, 228, 229, 178, 129
GOLD, ICE, BLUE, LIGHT, LOBBY = 177, 206, 188, 214, 20
N = 96


def outline(i, x, y, z, power=2):
    a = tau * i / N
    u, v = cos(a), sin(a)
    r = (abs(u) ** power + abs(v) ** power) ** (-1 / power)
    return F.p(x * u * r, y * v * r, z)


CLEARANCE = Polygon([outline(i, 144, 158, 0)[:2] for i in range(N)]).union(Point(ORBIT.x, ORBIT.y).buffer(30))


def lerp(p, q, k=0.5, rise=0):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, p[2] + (q[2] - p[2]) * k + rise)


def row(i, x, y, z, h, m, dx=0, dy=0):
    quad(
        outline(i, x, y, z),
        outline(i + 1, x, y, z),
        outline(i + 1, x + dx, y + dy, z + h),
        outline(i, x + dx, y + dy, z + h),
        m,
        F.key,
    )


def tangent(i, x, y, z, inside=False):
    a, b = outline(i, x, y, z), outline(i + 1, x, y, z)
    u, v, w = lerp(a, b)
    angle = atan2(b[1] - a[1], b[0] - a[0]) + pi / 2 + (pi if inside else 0)
    return Frame(u, v, angle, w, key=51701), hypot(b[1] - a[1], b[0] - a[0])


def paint(f, p, q):
    # White lines lie flush with the turf. A tubular arc casts an artificial
    # black shadow when viewed along the pitch from the goalmouth.
    x, y = p[:2]
    u, v = q[:2]
    scale = 0.059 / hypot(u - x, v - y)
    a, b = (v - y) * scale, (x - u) * scale
    f.face((x + a, y + b, 0.216), (u + a, v + b, 0.216), (u - a, v - b, 0.216), (x - a, y - b, 0.216), 107)


def pitch():
    g = F
    for i in range(14):
        z = 0.205
        p = F.child(0, -52.5 + 7.5 * i, key=51200 + i % 2)
        p.face((-34, 0, z), (34, 0, z), (34, 7.5, z), (-34, 7.5, z), 194)
    for sign in (-1, 1):
        t = g.child(0, 0, 0 if sign > 0 else pi)
        t.face((-34, 52.5, 0.205), (34, 52.5, 0.205), (34, 57, 0.205), (-34, 57, 0.205), 194)
        t.face((34, -57, 0.205), (39, -57, 0.205), (39, 57, 0.205), (34, 57, 0.205), 194)
        t.block(0, 52.5, 0.216, 68.1, 0.123, 0.017, WHITE)
        t.block(34, 0, 0.216, 0.122, 105.1, 0.017, WHITE)
        for half, depth in ((20.16, 16.5), (9.16, 5.5)):
            t.block(0, 52.5 - depth, 0.216, half * 2, 0.119, 0.015, WHITE)
            for s in (-1, 1):
                t.block(s * half, 52.5 - depth / 2, 0.216, 0.119, depth, 0.015, WHITE)
        t.lathe(0, 41.5, [(0.214, 0.167), (0.239, 0.167)], WHITE, 14)
        for i in range(32):
            a = (i / 16 - 1) * 0.925
            b = a + 0.925 / 16
            paint(t, (9.15 * sin(a), 41.5 - 9.15 * cos(a)), (9.15 * sin(b), 41.5 - 9.15 * cos(b)))
        for s in (-1, 1):
            t.lathe(s * 3.66, 52.5, [(0.22, 0.068), (2.72, 0.068)], WHITE, 8)
            t.rail((s * 3.66, 52.5, 2.66), (s * 3.66, 54.49, 2.34), 0.039, WHITE)
            t.rail((s * 3.66, 54.49, 2.34), (s * 3.66, 54.65, 0.23), 0.043, SLATE)
            t.rail((s * 34, 52.5, 0.21), (s * 34, 52.5, 1.86), 0.059, WHITE)
            tri(
                t.p(s * 34, 52.5, 1.86),
                t.p(s * 34, 52.5, 1.46),
                t.p(s * 34 + 0.55, 52.46, 1.6),
                CLARET,
                t.key,
            )
            for j in range(6):
                a = j * pi / 12
                b = (j + 1) * pi / 12
                paint(t, (s * (34 - cos(a)), 52.5 - sin(a)), (s * (34 - cos(b)), 52.5 - sin(b)))
            for j in range(1, 9):
                t.rail(
                    (s * 3.66, 52.5, 0.22 + j * 0.272),
                    (s * 3.66, 54.65 - j * 0.018, 0.22 + j * 0.245),
                    0.021,
                    WHITE,
                )
        t.rail((-3.66, 52.5, 2.66), (3.66, 52.5, 2.66), 0.131, WHITE)
        for j in range(1, 37):
            x = (j - 18.5) * 0.197
            t.rail((x, 52.5, 2.66), (x, 54.49, 2.34), 0.018, WHITE)
            t.rail((x, 54.49, 2.34), (x, 54.65, 0.23), 0.018, WHITE)
        for j in range(1, 11):
            y = 54.65 - 0.016 * j
            z = 0.22 + 0.211 * j
            t.rail((-3.66, y, z), (3.66, y, z), 0.019, WHITE)
    g.block(0, 0, 0.214, 68, 0.123, 0.016, WHITE)
    g.lathe(0, 0, [(0.215, 0.171), (0.239, 0.171)], WHITE, 12)
    for i in range(72):
        a = i * pi / 36
        b = a + pi / 36
        paint(g, (9.15 * sin(a), 9.15 * cos(a), 0.239), (9.15 * sin(b), 9.15 * cos(b), 0.239))


def stands(upper):
    rows = 36 if upper else 24
    start = (76.8, 99.42, 15.21, 2.05) if upper else (44.6, 62.18, 1.9, 3.52)
    end = (111.5, 133.21, 33.7, 2) if upper else (69.03, 89, 11.22, 2.36)
    for i in range(N):
        left, right = outline(i, *start), outline(i + 1, *start)
        far, other = outline(i, *end), outline(i + 1, *end)
        for j in range(rows):
            a, b = lerp(left, far, j / rows), lerp(right, other, j / rows)
            c, d = lerp(left, far, (j + 1) / rows), lerp(right, other, (j + 1) / rows)
            rise = c[2] - a[2]
            aa, bb = lerp(a, a, 0, rise), lerp(b, b, 0, rise)
            dark = abs((i + (0.29 * j if i % 12 < 6 else -0.29 * j)) % 12 - 6) < 1.24
            aisle = i % 4 == 0
            tunnel = aisle and (5 <= j < 10 if upper else 13 <= j < 18)
            seat = (BLACK if dark else WHITE) if upper else (SLATE if j % 7 else ASH)
            quad(a, b, bb, aa, BLACK if tunnel else SHADOW, F.key)
            quad(aa, bb, d, c, BLACK if tunnel else ASH if aisle else SLATE, F.key)
            if tunnel:
                continue
            # Groups of folded seats follow the curve, divided by radial stairs.
            for k in range(1 if aisle else 0, 4):
                l = lerp(c, d, k / 4 + 0.012)
                r = lerp(c, d, (k + 1) / 4 - 0.012)
                u = lerp(l, aa, 0.13, 0.569)
                v = lerp(r, bb, 0.13, 0.569)
                quad(l, r, v, u, seat, F.key)
            if aisle and j % 3 == 0:
                beam(lerp(aa, bb, 0.121), lerp(aa, bb, 0.121, 1.019), 0.048, STAINLESS, F.key)
        a, b = (
            (outline(i, 76.81, 99.4, 11.218, 2.05), outline(i + 1, 76.81, 99.4, 11.218, 2.05))
            if upper
            else (outline(i, 44.6, 62.18, 0.173, 3.52), outline(i + 1, 44.6, 62.18, 0.173, 3.52))
        )
        quad(a, b, right, left, CLARET if not upper else SHADOW, F.key)
        quad(
            left,
            right,
            lerp(right, right, 0, 0.81),
            lerp(left, left, 0, 0.81),
            CLARET if upper else BLUE,
            F.key,
        )
        if upper:
            row(i, 76.58, 99.1, 13.52, 0.228, LIGHT)
            row(i, 76.28, 98.95, 14.27, 0.671, MIRROR)
            row(i, 111.5, 133.21, 33.7, 3.64, SHADOW, 1.21, 1.21)
            a, b = outline(i, 69.03, 89, 11.22, 2.36), outline(i + 1, 69.03, 89, 11.22, 2.36)
            quad(
                a,
                b,
                outline(i + 1, 76.81, 99.4, 11.22, 2.05),
                outline(i, 76.81, 99.4, 11.22, 2.05),
                SLATE,
                F.key,
            )
        else:
            quad(
                outline(i, 42.6, 60, 0.174, 3.64), outline(i + 1, 42.6, 60, 0.174, 3.64), b, a, CLARET, F.key
            )
    for i in (23, 71):
        g, _ = tangent(i, 77, 98, 15, True)
        if upper:
            g.block(0, 0, 0, 1.02, 24, 8.12, BLACK)
            panel(g, -0.56, 0, 0.451, 22.92, 7.12, CLARET)
            letters(g, "WEST HAM UNITED", -0.634, 0, 3.31, 18.78, 1.52, LIGHT, weight=0.127)
            letters(g, "LONDON", -0.624, 0, 1.35, 7.01, 0.76, WHITE, weight=0.091)


MIRROR = 191


def bowl():
    # Paved collar and repeated darker threshold bands, inside the rivers.
    for i in range(N):
        row(i, 103, 127, 0.111, 0, 105, 23, 18)
        row(i, 126, 145, 0.111, 0, 106, 2, 2)
        row(i, 128, 147, 0.111, 0, 105 if i % 4 else 106, 14, 8)

    cap([[outline(i, 46.1, 63.41, 0.17, 3.44) for i in range(N)]], CLARET, F.key)
    pitch()
    stands(False)
    stands(True)
    for i in range(N):
        # Serrated front canopies and banners stand outside the stepped bowl.
        row(i, 117.6, 139.2, 0.081, 8.67, WHITE)
        row(i, 110.89, 132.29, 37.29, 2.386, SLATE, 13.01, 18.01)
        row(i, 117.6, 139.2, 8.71, 2.24, ICE, -9.8, -9.8)
        row(i, 108.2, 129.8, 10.761, 23.3, SHADOW, 5.98, 5.98)
        row(i, 108.31, 129.91, 14.1, 16.4, WHITE, 5.21, 5.21)
        row(i, 114.18, 135.78, 33.97, 3.89, BLACK)
        row(i, 113.35, 134.95, 30.52, 2.39, LOBBY, 0.726, 0.726)
        a, b = outline(i, 117.7, 139.3, 8.72), outline(i + 1, 117.7, 139.3, 8.72)
        c = outline(i + 0.5, 107.96, 129.56, 11.922)
        tri(a, b, c, ICE, F.key)
        beam(a, c, 0.176, WHITE, F.key)
        beam(c, b, 0.176, WHITE, F.key)
        for j, m in enumerate((CLARET, BLUE, SLATE)):
            l = (i * 13 + j * 7) % 18 / 18
            tri(
                outline(i + 0.07 + j * 0.26, 110.63 + 2.96 * l, 132.23 + 2.96 * l, 19.22 + 9.28 * l),
                outline(i + 0.33 + j * 0.26, 110.63 + 2.96 * l, 132.23 + 2.96 * l, 19.22 + 9.28 * l),
                outline(i + 0.08 + j * 0.26, 109.58 + 2.96 * l, 131.18 + 2.96 * l, 15.81 + 9.28 * l),
                m,
                F.key,
            )
        g, w = tangent(i, 117.63, 139.23, 0.16)
        if i % 4 == 0:
            panel(g, -0.132, 0, 0.02, w, 5.85, MIRROR)
            for j in range(7):
                block(g, -0.069, (j / 6 - 0.5) * w, 0, 0.163, 0.161, 5.72, WHITE)
            block(g, -0.132, 0, 2.68, w, 0.108, 0.236, WHITE)
            block(g, -0.22, 0, 5.66, w, 0.987, 0.67, CLARET)
            letters(g, "GATE " + str(i // 4 + 1), -1.237, 0, 5.813, 3.142, 0.389, LIGHT)
        elif i % 4 == 2:
            block(g, 0.067, 0, 1.2, 2.97, 0.297, 3.57, CLARET)
            for s in (-1, 1):
                g.rail((-0.265, -s * 0.842, 1.791), (-0.265, s * 0.842, 3.638), 0.147, GOLD)
                g.rail((-0.264, s * 0.485, 3.892), (-0.264, s * 1.202, 3.343), 0.321, GOLD)
        else:
            block(g, 0.046, 0, 7.29, w, 0.426, 0.195, LIGHT)
        if i % 8 == 0:
            h, _ = tangent(i, 132, 153, 0.19)
            h.block(0, 0, 0.01, 0.65, 2.52, 4.27, SHADOW)
            block(h, -0.311, 0, 3.16, 2.46, 0.08, 0.881, CLARET)
            letters(h, "STADIUM", -0.46, 0, 3.384, 2.031, 0.34, LIGHT)
            for j in range(5):
                panel(h, -0.403, 0, 1.29 + j * 0.26, 1.753, 0.056, WHITE)
    for sign in (-1, 1):
        g = F.child(0, 0, 0 if sign == 1 else pi)
        g.block(41.21, 0, 0.21, 1.366, 19.73, 2.11, CLARET)
        g.block(40.15, 0, 2.237, 3.12, 20, 0.316, ICE)
        for i in range(-8, 9):
            g.block(39.99, i * 1.057, 0.247, 0.634, 0.644, 0.536, SLATE)
            g.block(40.28, i * 1.057, 0.783, 0.117, 0.657, 0.517, CLARET)
    # Glazed hospitality wing on the west side of the mapped oval.
    for i in range(42, 54):
        row(i, 137.7, 148.5, 0.092, 27.84, LOBBY)
        row(i, 137.7, 148.5, 27.931, 1.36, STAINLESS, -26.02, -17.81)
        for z in range(4, 28, 4):
            row(i, 137.86, 148.66, z, 0.541, STAINLESS)
        for j in (0, 0.5):
            beam(outline(i + j, 137.8, 148.6, 0.15), outline(i + j, 137.8, 148.6, 28), 0.213, SLATE, F.key)
    for i in (42, 54):
        quad(
            outline(i, 137.7, 148.5, 0.1),
            outline(i, 111.68, 130.69, 0.1),
            outline(i, 111.68, 130.69, 29.29),
            outline(i, 137.7, 148.5, 27.93),
            STAINLESS,
            F.key,
        )


def roofpoint(i, j, z=0):
    # Rear roof rises towards its elbow. The forward translucent bays tilt
    # down slightly to the inner tension ring over the playing area.
    height = (39.66, 40.54, 41.59, 42.73, 43.85, 44.19, 44.21, 44.07, 43.84)[j]
    return outline(i, 123.9 - j * 9.246, 150.3 - j * 9.611, height + z)


def roof():
    for i in range(N):
        a = outline(i, 123.9, 150.3, 39.68)
        b = outline(i + 1, 123.9, 150.3, 39.68)
        beam(a, b, 0.733, WHITE, F.key)
        for j in range(8):
            quad(
                roofpoint(i, j),
                roofpoint(i + 1, j),
                roofpoint(i + 1, j + 1),
                roofpoint(i, j + 1),
                WHITE if j < 6 else ICE,
                F.key,
            )
            beam(
                roofpoint(i, j, -0.037),
                roofpoint(i, j + 1, -0.037),
                0.114 if i % 2 else 0.243,
                STAINLESS,
                F.key,
            )
            if i % 2 == 0:
                beam(roofpoint(i, j, -1.2), roofpoint(i, j + 1, -1.2), 0.221, WHITE, F.key)
                beam(roofpoint(i, j, -1.2), roofpoint(i, j + 1), 0.123, WHITE, F.key)
                beam(roofpoint(i, j + 1, -1.2), roofpoint(i, j), 0.123, WHITE, F.key)
                beam(roofpoint(i, j, -1.21), roofpoint(i + 2, j, -1.21), 0.153, WHITE, F.key)
        row(i, 49.932, 73.412, 42.91, 0.937, SLATE)
        q = roofpoint(i + 0.5, 8, -7.03)
        beam(q, roofpoint(i, 8, -0.62), 0.247, WHITE, F.key)
        beam(q, roofpoint(i + 1, 8, -0.62), 0.247, WHITE, F.key)
        beam(q, roofpoint(i + 0.5, 6, -1.2), 0.162, WHITE, F.key)
        beam(q, roofpoint(i + 1.5, 8, -7.03), 0.269, SHADOW, F.key)
        if i % 2 == 0:
            # External compression truss and its raking paired supports.
            joint = outline(i + 1, 125.5, 151.9, 51.82)
            beam(joint, outline(i + 3, 125.5, 151.9, 51.82), 0.837, WHITE, F.key)
            beam(joint, a, 0.655, WHITE, F.key)
            beam(joint, outline(i + 2, 123.9, 150.3, 39.68), 0.655, WHITE, F.key)
            beam(outline(i, 106.1, 127.7, 41.21), joint, 0.511, WHITE, F.key)
            beam(outline(i + 2, 106.1, 127.7, 41.21), joint, 0.511, WHITE, F.key)
            beam(joint, roofpoint(i, 5, 0.16), 0.174, SHADOW, F.key)
            beam(joint, roofpoint(i + 2, 5, 0.16), 0.174, SHADOW, F.key)
            for sign in (-1, 1):
                beam(a, outline(i + sign, 115.71, 137.3, 9.987), 0.991, WHITE, F.key)
            beam(roofpoint(i, 6, -1.64), roofpoint(i + 2, 6, -1.64), 0.243, LIGHT, F.key)
    # The lighting paddles hang point-down under the new roof.
    for i in (0, 6, 13, 20, 28, 35, 42, 48, 54, 61, 68, 76, 83, 90):
        g, _ = tangent(i, 49.9, 73.41, 36.87, True)
        for s in (-1, 1):
            g.rail((-0.11, 0, -0.26), (-0.11, s * 4.27, 6.321), 0.347, WHITE)
            g.rail((-0.11, s * 4.27, 6.32), (14.57, 0, 6.211), 0.261, STAINLESS)
        for j in range(5):
            g.block(-0.14, 0, 0.811 + j * 1.107, 0.31, 1.34 * (j + 1), 0.569, SHADOW)
            for k in range(j + 1):
                g.block(-0.395, (k - j * 0.5) * 1.34, 0.829 + j * 1.107, 0.34, 0.861, 0.47, 123)


def spiral(u):
    a = u * 5.825 * tau
    return a, 76.1 - u * 75.89


def tubes(points, r, m):
    last = None
    for i, (x, y, z) in enumerate(points):
        before, after = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        a = atan2(after[1] - before[1], after[0] - before[0])
        b = atan2(after[2] - before[2], hypot(after[0] - before[0], after[1] - before[1]))
        loop = [
            ORBIT.p(
                x + r * (cos(j * pi / 4) * sin(a) + cos(a) * sin(b) * sin(j * pi / 4)),
                y + r * (-cos(j * pi / 4) * cos(a) + sin(a) * sin(b) * sin(j * pi / 4)),
                z - r * cos(b) * sin(j * pi / 4),
            )
            for j in range(8)
        ]
        if last:
            shell(last, loop, m, ORBIT.key)
        last = loop


def red_truss(path):
    # A succession of triangular steel rings with a diagonal in each face.
    last = None
    for j, (x, y, z, r) in enumerate(path):
        p = path[max(0, j - 1)]
        q = path[min(len(path) - 1, j + 1)]
        a = atan2(q[2] - p[2], q[0] - p[0])
        points = []
        for k in range(3):
            v = k * tau / 3 + j * 0.091
            points.append((x - r * cos(v) * sin(a), y + r * sin(v), max(0.122, z + r * cos(v) * cos(a))))
        for k in range(3):
            ORBIT.rail(points[k - 1], points[k], 0.162, CRIMSON)
            if last:
                ORBIT.rail(last[k], points[k], 0.348, CRIMSON)
                ORBIT.rail(last[k - 1], points[k], 0.151, CRIMSON)
        last = points


def orbit():
    g = ORBIT
    cap([[g.p(25 * cos(i * pi / 24), 25 * sin(i * pi / 24), 0.113) for i in range(48)]], 105, g.key)
    g.lathe(0, 0, [(0.06, 10.71), (1.21, 10.71), (2.51, 5.86)], SHADOW, 28)
    g.lathe(0, 0, [(0.15, 3.139), (86.35, 3.125)], SLATE, 16)
    g.lathe(0, 0, [(2.27, 9.6), (6.21, 4.32), (10.31, 3.45)], 176, 24)
    red_truss([(0, 0, j * 2.841, 5.15 + 0.041 * j) for j in range(31)])
    # Two looping legs rise on opposite sides of the lift tower. The high
    # red arch runs across the offset observation galleries.
    for phase, peak in ((0, 72.81), (pi, 54.4)):
        path = []
        for i in range(55):
            v = i / 54
            a = v * 1.131 * tau + phase
            rad = 12.3 + 5.44 * sin(v * pi)
            path.append(
                (rad * cos(a), rad * sin(a), 0.182 + (peak - 0.182) * sin(pi * v), 2.229 + 0.376 * cos(a))
            )
        red_truss(path)
        for x, y, _, _ in (path[0], path[-1]):
            g.lathe(x, y, [(0.075, 2.823), (0.485, 2.63)], SLATE, 12)
    red_truss([(-7 + 14.42 * cos(i * pi / 28), 0, 81.2 + 30.38 * sin(i * pi / 28), 2.89) for i in range(29)])
    for s in (-1, 1):
        red_truss([(-16.72 * i / 15, s * 4.32, 48.01 + 2.071 * i, 1.19 + 0.072 * i) for i in range(16)])
    for z in (76, 80):
        g.lathe(-10.31, 0, [(z - 0.92, 11.13), (z, 11.72)], SLATE, 32)
        g.lathe(-10.31, 0, [(z, 9.54), (z + 3.18, 9.47)], MIRROR, 32)
        for j in range(32):
            a = j * pi / 16
            g.block(9.54 * cos(a) - 10.31, 9.54 * sin(a), z, 0.094, 0.092, 3.09, STAINLESS)
        g.lathe(-10.31, 0, [(z + 0.12, 11.513), (z + 0.99, 11.38)], BLUE, 32)
        g.lathe(-10.31, 0, [(z + 1, 11.51), (z + 1.15, 11.51)], STAINLESS, 32)
    g.lathe(-10.31, 0, [(83.12, 10.278), (83.79, 10.28)], STAINLESS, 32)
    # External escape stair with open radial treads and twin guard bands.
    for i in range(455):
        a, z = spiral(i / 455)
        b, t = spiral((i + 1) / 455)

        def at(r, th, z):
            return r * cos(th), r * sin(th), z

        g.face(at(5.23, a, z), at(8.19, a, z), at(8.19, b, z), at(5.23, b, z), ASH)
        g.face(at(5.23, b, z), at(8.19, b, z), at(8.19, b, t), at(5.23, b, t), SLATE)
        g.face(
            at(8.19, a, z - 0.311),
            at(8.19, b, t - 0.311),
            at(8.19, b, t + 1.53),
            at(8.19, a, z + 1.53),
            STAINLESS,
        )
        if i % 3 == 0:
            g.rail(at(8.23, a, z - 0.331), at(8.23, a, z + 1.61), 0.063, SHADOW)
        if i % 9 == 0:
            g.rail(at(2.86, a, max(0.14, z - 2.64)), at(8.15, a, z), 0.188, CRIMSON)
    slide = []
    for j in range(205):
        a = j / 204
        x = -7.12 + 5.36 * sin(3 * tau * a) - 7.2 * a**7
        y = 9.14 + 3.6 * cos(3 * tau * a)
        z = 76.1 - 74.43 * a
        slide.append((x, y, z))
    tubes(slide, 0.859, STAINLESS)
    for i in range(0, 201, 5):
        g.limb(slide[i], lerp(slide[i], slide[i + 1], 0.16), 0.903, 0.903, GREY, 8)
    for i in range(8):
        x, y, z = slide[24 * i]
        g.rail((x, y, z), (x * 0.311, 2.14, z - 6.63), 0.226, CRIMSON)


def aquatics():
    g = Frame(5131.76, 3360.74, -0.75, key=51705)

    def profile(x, y, drop=0):
        # A wide saddle with rolled side lips, rounded narrow ends and an
        # undercroft which comes down to ground on the western abutment.
        width = 10.4 + 36.35 * (1 - x * x) ** 0.82
        z = 9.87 + 14.26 * (1 - x * x) + 4.71 * (1 - y * y) + 1.96 * sin(pi * (x + 0.33)) - 3.71 * x
        return 78.86 * x * (1 - 0.021 * y * y), y * width - 7.81 * x, z - drop

    for i in range(40):
        a, b = i / 20 - 1, (i + 1) / 20 - 1
        for j in range(16):
            c, d = j / 8 - 1, (j + 1) / 8 - 1
            g.face(profile(a, c), profile(a, d), profile(b, d), profile(b, c), STAINLESS)
            g.face(profile(a, c, 1.13), profile(a, d, 1.13), profile(b, d, 1.13), profile(b, c, 1.13), SLATE)
            if j % 4 == 0:
                g.rail(profile(a, c, -0.021), profile(b, c, -0.021), 0.076, ASH)
        for sign in (-1, 1):
            front = sign * 0.896
            a1, a2 = profile(a, sign), profile(b, sign)
            b1, b2 = profile(a, front, 1.121), profile(b, front, 1.121)
            g.face(a1, a2, b2, b1, SHADOW)
            g.rail(a1, a2, 0.282, WHITE)
            bottom1 = (*b1[:2], 0.11)
            bottom2 = (*b2[:2], 0.11)
            g.face(bottom1, bottom2, b2, b1, 12 if i > 4 else SLATE)
            g.rail(bottom1, b1, 0.159, STAINLESS)
            for j in range(1, 7):
                l1 = lerp(bottom1, b1, j / 7)
                l2 = lerp(bottom2, b2, j / 7)
                g.face(
                    (l1[0], l1[1] + 0.042 * sign, l1[2]),
                    (l2[0], l2[1] + 0.042 * sign, l2[2]),
                    (l2[0], l2[1] + 0.042 * sign, l2[2] + 0.105),
                    (l1[0], l1[1] + 0.042 * sign, l1[2] + 0.105),
                    STAINLESS,
                )
            g.rail(bottom1, bottom2, 0.344, SLATE)
    for sign in (-1, 1):
        for j in range(16):
            p, q = profile(sign, j / 8 - 1), profile(sign, (j + 1) / 8 - 1)
            g.face((*p[:2], 0.07), (*q[:2], 0.07), q, p, ASH)
            g.rail(p, q, 0.309, WHITE)
    t = g.child(-78.1, 7.77)
    panel(t, -1.27, 0, 0.11, 14.86, 6.04, LOBBY)
    block(t, -0.812, 0, 6.19, 16, 3.4, 0.581, SLATE)
    letters(t, "LONDON AQUATICS CENTRE", -4.226, 0, 6.26, 12.83, 0.367, LIGHT)
    for j in range(-5, 6):
        block(t, -1.26, j * 1.463, 0.11, 0.136, 0.229, 6.1, STAINLESS)


GREY = 229
CAMERAS = [
    ("London Stadium", (4987, 2870, 236), (4722, 3197, 22), 41),
    ("West Ham United", (4721, 3144, 1.97), (4719, 3239, 11), 56),
    ("Olympic Park", (5091, 3292, 128), (4825, 3186, 27), 46),
    ("The stands", (4787, 3181, 17), (4706, 3205, 8), 62),
    ("Stadium approach", (4875, 3140, 2.12), (4828, 3197, 17), 55),
    ("London Aquatics Centre", (5057, 3256, 26), (5130, 3358, 11), 44),
    ("ArcelorMittal Orbit", (5059, 3210, 63), (4958, 3154, 54), 61),
]


def run():
    bowl()
    roof()
    orbit()
    aquatics()
