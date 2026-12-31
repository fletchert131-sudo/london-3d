"""Ashburton Grove. The mapped pitch is the origin, with the Clock End south.

The lower stands follow the pitch, then blend into a scalloped upper bowl
and a separate elliptical roof. See Tests/Arsenal.md for measurements.
"""

from math import atan2, cos, hypot, pi, radians, sin, tau

from bank_forms import Frame
from lettering import letters
from mesh import shell, tri
from shapely.geometry import Polygon

EXCLUDE = {25651711, 50868890, 193811136, 193811138, 193811140, 193811141}
STADIUM = Frame(-1658.289, 5017.195, radians(-1.12), key=51803)
CLEARANCE = Polygon(
    [STADIUM.p(99 * cos(i * tau / 96) - 0.81, 122.46 * sin(i * tau / 96))[:2] for i in range(96)]
)
WHITE, IVORY, RED, OXIDE, STEEL, SCREEN, GLASS = 172, 128, 129, 223, 232, 179, 237
IRON, STONE, CONCRETE, GOLD, BLUE, LINE, LAMP = 124, 114, 173, 119, 133, 107, 123
GRASS = 0.301


def camera(title, eye, aim, lens):
    return title, STADIUM.p(*eye), STADIUM.p(*aim), lens


CAMERAS = [
    camera("Emirates Stadium", (-156, -217, 175), (0, 0, 17), 47),
    camera("The North Bank", (1.38, 85, 22.4), (-4, -10, 6.7), 57),
    camera("West Stand tunnel", (-36.47, 1.95, 2.18), (13, -2, 8.4), 64),
    camera("Clock End", (18, -43, 23), (0, -64, 32), 51),
    camera("Arsenal goalmouth", (-8.1, -47.2, 2.08), (1.49, -52.7, 3.07), 59),
    camera("Arsenal roof trusses", (70, 37, 60), (36, 0, 34), 56),
    camera("The Armoury", (-114.5, -95.5, 2.8), (-79, -67, 13), 53),
]


def edge(f, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return f.child((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, atan2(dy, dx)), hypot(dx, dy)


def panel(f, x, y, z, w, h, m):
    a, b = x - w * 0.5, x + w * 0.5
    f.face((a, y, z), (b, y, z), (b, y, z + h), (a, y, z + h), m)


def label(f, word, x, y, z, w, h, m):
    letters(f.child(x, y, pi / 2), word, 0, 0, z, w, h, m)


def strip(f, x, y, z, w, d, m):
    a, b = x - w / 2, x + w / 2
    p, q = y - d / 2, y + d / 2
    f.face((a, p, z), (b, p, z), (b, q, z), (a, q, z), m)


def arc(f, x, y, r, a, b, n):
    def p(t, u):
        t = a + (b - a) * t / n
        return x + u * cos(t), y + u * sin(t), GRASS + 0.031

    for i in range(n):
        f.face(p(i, r - 0.062), p(i + 1, r - 0.062), p(i + 1, r + 0.062), p(i, r + 0.062), LINE)


def goal(f):
    for s in [-1, 1]:
        f.lathe(3.716 * s, 0, [(0, 0.056), (2.56, 0.056)], WHITE, 10)
        f.rail((s * 3.72, 0, 0.06), (s * 3.72, 2.08, 0.06), 0.08, WHITE)
        f.block(3.96 * s, 2.52, 0, 0.083, 0.086, 2.83, IRON)
        f.rail((s * 3.96, 2.52, 2.72), (s * 3.72, 1.77, 2.52), 0.024, IRON)
        for i in range(17):
            a, b = 0.13 * i, 0.13 * i + 0.022
            ya, yb = 0.11 * i, 0.11 * i + 0.022
            x = s * 3.72
            f.face((x, a, 0.08), (x, b, 0.08), (x, yb, 2.51), (x, ya, 2.51), WHITE)
            if s > 0:
                f.face((-3.72, ya, 2.51), (3.72, ya, 2.51), (3.72, yb, 2.51), (-3.72, yb, 2.51), WHITE)
    f.limb((-3.72, 0, 2.5), (3.72, 0, 2.5), 0.06, 0.06, WHITE, 9)
    f.block(0, 2.08, 0.053, 7.52, 0.106, 0.074, WHITE)
    for i in range(57):
        a = i * 0.1326 - 3.72
        f.face((a, 2.08, 0.081), (a + 0.019, 2.08, 0.081), (a + 0.019, 1.76, 2.51), (a, 1.76, 2.51), WHITE)
        f.face((a, 0, 2.51), (a + 0.019, 0, 2.51), (a + 0.019, 1.76, 2.51), (a, 1.76, 2.51), WHITE)
    for i in range(18):
        z = 0.091 + 0.136 * i
        y = 2.08 - (z - 0.081) * 0.132
        f.face((-3.72, y, z), (3.72, y, z), (3.72, y, z + 0.018), (-3.72, y, z + 0.018), WHITE)
        for x in [-3.72, 3.72]:
            f.face((x, 0, z), (x, y, z), (x, y, z + 0.018), (x, 0, z + 0.018), WHITE)


def pitch():
    f = STADIUM
    strip(f, 0, 0, GRASS - 0.042, 82, 119, IRON)
    for j in range(20):
        g = f.child(0, 0, key=51800 + (j % 2))
        strip(g, 0, (j - 9.5) * 5.68, GRASS, 76.22, 5.68, 194)
    z = GRASS + 0.021
    for j in [-1, 1]:
        strip(f, 34 * j, 0, z, 0.12, 105.12, LINE)
    strip(f, 0, 0, z + 0.005, 68, 0.13, LINE)
    arc(f, 0, 0, 9.15, 0, tau, 80)
    for sign in [-1, 1]:
        g = f.child(0, 0, 0 if sign > 0 else pi)
        strip(g, 0, 52.5, z + 0.006, 68, 0.12, LINE)
        for w, d in [(40.32, 16.5), (18.32, 5.5)]:
            strip(g, 0, 52.5 - d, z, w + 0.12, 0.12, LINE)
            for s in [-1, 1]:
                strip(g, s * w / 2, 52.5 - 0.5 * d, z + 0.004, 0.12, d, LINE)
        for x in [-34, 34]:
            a = -pi if x > 0 else -pi / 2
            arc(g, x, 52.5, 1, a, a + pi / 2, 10)
            g.lathe(x, 52.5, [(GRASS, 0.046), (GRASS + 1.61, 0.038)], WHITE, 6)
            g.face((x, 52.5, 1.89), (x + 0.52, 52.64, 1.83), (x + 0.54, 52.6, 1.48), (x, 52.5, 1.52), RED)
            tri(
                g.p(x + 0.52, 52.64, 1.83),
                g.p(x + 0.54, 52.6, 1.48),
                g.p(x + 0.75, 52.51, 1.53),
                IVORY,
                g.key,
            )
        arc(g, 0, 41.5, 9.15, -2.494, -0.647, 32)
        goal(g.child(0, 52.5, z=GRASS))
    for y in [0, -41.5, 41.5]:
        f.lathe(0, y, [(z, 0.145), (z + 0.011, 0.145)], LINE, 14)
    # Pitch-side LED boards, the players' tunnel and recessed dugouts.
    for j in range(4):
        side = j % 2
        length, depth = (110, 37.76) if side else (76, 56.71)
        g = f.child(0, 0, j * pi / 2).child(0, -depth, pi)
        if j == 3:
            continue
        g.block(0, 0, 0.31, length, 0.23, 0.902, OXIDE)
        for k in range(-3, 4):
            label(g, "ARSENAL", k * length / 7, -0.149, 0.54, 5.27, 0.459, IVORY)
    g = f.child(-39, 0, pi / 2)
    g.block(0, 2.41, 0.296, 4.84, 7.1, 2.89, IRON)
    g.block(0, -1.12, 3.16, 5.41, 0.45, 0.42, RED)
    label(g, "ARSENAL", 0, -1.39, 3.228, 2.46, 0.255, IVORY)
    for s in [-1, 1]:
        u = g.child(s * 9.7, 0)
        u.block(0, -0.4, 2.63, 12.4, 3.45, 0.128, STEEL)
        u.block(0, -2.15, 2.55, 12.76, 0.189, 0.267, RED)
        for i in [-1, 1]:
            u.block(i * 6.13, -0.45, 0.23, 0.102, 3.44, 2.43, GLASS)
        for k in range(-7, 8):
            for j in [0, 1]:
                x = 0.774 * k
                u.block(x, -1.41 + j * 0.88, 0.392 + 0.283 * j, 0.625, 0.69, 0.412, OXIDE)
                u.block(x, -1.16 + j * 0.88, 0.792 + 0.283 * j, 0.63, 0.187, 0.859, RED)


SECTIONS = 36


def bowl_point(j, t, z=0):
    # Rounded rectangular opening changes into an ellipse at the upper rim.
    a = tau * j / SECTIONS
    x, y = cos(a), sin(a)
    corner = (abs(x) ** 8 + abs(y) ** 8) ** (-0.125)
    return x * (39.83 * corner * (1 - t) + 91.86 * t), y * (58.85 * corner * (1 - t) + 114.6 * t), z


def mix(a, b, t):
    return tuple(u + (v - u) * t for u, v in zip(a, b))


def rise(i, t, top):
    return t * (1 - 0.405 * sin(2 * tau * i / SECTIONS) ** 2) if top else t


def stands():
    f = STADIUM.child(0, 0, key=51821)
    for i in range(SECTIONS):
        for level, (lo, hi, base, up, n) in enumerate(
            [
                (0, 0.392, 1.09, 10.4, 26),
                (0.372, 0.525, 13.67, 3.81, 8),
                (0.51, 0.632, 20.07, 2.53, 5),
                (0.617, 1, 23.67, 13.13, 29),
            ]
        ):
            p, q = bowl_point(i, lo, base), bowl_point(i + 1, lo, base)
            a, b = (
                bowl_point(i, hi, base + rise(i, up, level == 3)),
                bowl_point(i + 1, hi, base + rise(i + 1, up, level == 3)),
            )
            g, w = edge(f, q, p)
            if level:
                g.block(0, 0.17, base - 1.09, w + 0.06, 0.49, 1.18, RED)
                g.block(0, 0.06, base - 0.101, w + 0.07, 0.33, 0.1, STEEL)
                if level == 3:
                    label(
                        g,
                        "ARSENAL"
                        if i % 4 == 0
                        else str(
                            (1931, 1933, 1934, 1935, 1938, 1948, 1953, 1971, 1989, 1991, 1998, 2002, 2004)[
                                i % 13
                            ]
                        ),
                        0,
                        -0.133,
                        base - 0.85,
                        min(6.2, w * 0.6),
                        0.55,
                        IVORY,
                    )
                else:
                    panel(g, 0, -0.085, base - 0.875, w * 0.75, 0.56, OXIDE if i % 3 else WHITE)
                panel(g, 0, 0.422, base - 3.04, w + 0.391, 2.21, GLASS)
                for v in range(-2, 3):
                    panel(g, w * v / 5, 0.345, base - 3.06, 0.137, 2.27, STEEL)
            else:
                g.block(0, 0.148, 0.14, w + 0.086, 0.309, 1.04, OXIDE)
            # Slabs step independently at each corner, preserving the high
            # crown above each halfway line and the low corner sight lines.
            for row in range(n):
                t = row / n
                u = (row + 1) / n
                r, s = mix(p, a, t), mix(q, b, t)
                v, y = mix(p, a, u), mix(q, b, u)
                h1, h2 = (*v[:2], r[2]), (*y[:2], s[2])
                if level == 0 and i in [17, 18] and row < 7:
                    f.face((*r[:2], 1.1), (*s[:2], 1.1), (*y[:2], 1.1), (*v[:2], 1.1), IRON)
                    if row == 6:
                        f.face((*v[:2], 1.1), (*y[:2], 1.1), y, v, OXIDE)
                    continue
                length = hypot(s[0] - r[0], s[1] - r[1])
                aisle = min(0.245, 1.04 / length)
                has_aisle = i % 2 or level >= 2
                m = aisle if has_aisle else 0
                f.face(mix(r, s, m), s, h2, mix(h1, h2, m), OXIDE)
                f.face(mix(h1, h2, m), h2, y, mix(v, y, m), OXIDE)
                if has_aisle:
                    f.face(r, mix(r, s, aisle), mix(h1, h2, aisle), h1, STONE)
                    f.face(h1, mix(h1, h2, aisle), mix(v, y, aisle), v, CONCRETE)
                    if row % 5 == 1 and level in [0, 3] and row + 3 < n:
                        e = mix(p, a, (row + 3) / n)
                        f.rail((*r[:2], r[2] + 0.85), (*e[:2], e[2] + 0.85), 0.071, STEEL)
                        f.rail(r, (*r[:2], r[2] + 0.85), 0.068, STEEL)
                        f.rail(e, (*e[:2], e[2] + 0.85), 0.068, STEEL)
                    if row in [6, 18] and level in [0, 3]:
                        t, w2 = edge(f, s, r)
                        x = w2 * 0.5 - 1.69
                        z = r[2]
                        t.block(x, 0.74, z, 2.05, 1.7, 1.83, IRON)
                        t.block(x, 0.671, z + 1.79, 2.31, 1.86, 0.199, STEEL)
                        t.block(x, -0.18, z + 1.6, 1.08, 0.194, 0.1, IVORY)
                        for k in [-1, 1]:
                            t.block(x + k * 1.02, 0.71, z + 0.15, 0.204, 1.96, 1.81, CONCRETE)
                            t.rail(
                                (x + k * 0.99, -0.29, z + 1.98), (x + k * 0.99, 1.76, z + 2.73), 0.078, WHITE
                            )
                            t.rail(
                                (x + k * 0.99, 1.76, z + 1.98), (x + k * 0.99, 1.76, z + 2.73), 0.078, WHITE
                            )
                else:
                    aisle = 0.009
                if level in [0, 3] and (row in range(6, 11) or row in range(18, 23)):
                    aisle += 1.91 / length
                # Seat backs are silhouette geometry, paired in distant rows.
                unit = 1.07 if level == 3 or row > 12 else 0.559
                count = max(1, round((1 - aisle) * length / unit))
                left, right = mix(r, h1, 0.659), mix(s, h2, 0.659)
                for k in range(count):
                    x0 = aisle + (1 - aisle) * (k + 0.047) / count
                    x1 = aisle + (1 - aisle) * (k + 0.963) / count
                    l, m = mix(left, right, x0), mix(left, right, x1)
                    upper = mix(h1, h2, x1)
                    lower = mix(h1, h2, x0)
                    f.face(
                        (*l[:2], l[2] + 0.248),
                        (*m[:2], m[2] + 0.248),
                        (*upper[:2], upper[2] + 0.821),
                        (*lower[:2], lower[2] + 0.821),
                        RED,
                    )
            if level == 3:
                f.face(a, b, (*b[:2], b[2] + 1.34), (*a[:2], a[2] + 1.34), IRON)
                f.rail((*a[:2], a[2] + 1.38), (*b[:2], b[2] + 1.38), 0.14, STEEL)
    for s in [1, -1]:
        g = f.child(-56 * s, 75 * s, pi * 0.23 + (pi if s < 0 else 0))
        g.block(0, 0, 26.31, 14.41, 0.73, 7.89, IRON)
        panel(g, 0, -0.386, 26.86, 13.42, 6.95, OXIDE)
        label(g, "ARSENAL", 0, -0.418, 29.3, 10.46, 1.786, IVORY)


def clock():
    # The Clock End carries the white, numbered dial above the southern goal.
    g = STADIUM.child(0, -62.21, pi, z=35.26, key=51851)
    dial = g.child(0, 0, pi / 2)
    for i, (r, m) in enumerate([(2.14, IRON), (2.08, IVORY), (1.541, IRON), (1.22, WHITE)]):
        dial.disk(-0.048 * i, 0, 0, r, m, 56)
    for i in range(60):
        a = tau * i / 60
        if i % 5 == 0:
            face = str(i // 5 or 12)
            label(g, face, 1.812 * sin(a), -0.132, 1.811 * cos(a) - 0.133, 0.178 * len(face), 0.264, IRON)

        def mark(t, u, a=a):
            return t * sin(a) + u * cos(a), -0.152, t * cos(a) - u * sin(a)

        g.face(mark(1.27, 0.039), mark(1.27, -0.039), mark(1.48, -0.039), mark(1.48, 0.039), WHITE)
    for a, t in [(1.665, 0.963), (0.44, 1.388)]:
        g.rail((-0.31 * sin(a), -0.205, -0.31 * cos(a)), (t * sin(a), -0.205, t * cos(a)), 0.116, IRON)
    dial.disk(-0.29, 0, 0, 0.139, IRON, 16)
    for s in [-1, 1]:
        g.rail((s * 0.97, 0.216, 1.16), (s * 3.1, 1.98, 2.87), 0.129, STEEL)
        g.rail((s * 0.97, 0.216, -1.16), (s * 3.1, 1.98, -0.37), 0.129, STEEL)


def truss(g, span, count, depth):
    """Two lower chords support a cambered spine and a zig-zag web."""

    def point(i, k):
        t = 2 * i / count - 1
        h = 1 - t * t
        if k:
            return t * span * 0.5, k * (1.5 + 1.67 * h), 39.14 - 4.43 * h
        return t * span * 0.5, 0, 39.89 + (depth - 5.18) * h

    for j in range(count):
        for k in [-1, 0, 1]:
            g.rail(point(j, k), point(j + 1, k), 0.514 if not k else 0.323, WHITE)
        for k in [-1, 1]:
            if j % 2:
                g.rail(point(j, k), point(j + 1, 0), 0.217, WHITE)
            else:
                g.rail(point(j, 0), point(j + 1, k), 0.217, WHITE)
        g.rail(point(j, -1), point(j, 1), 0.174, STEEL)
        g.rail(point(j, -1), point(j + 1, 1), 0.148, STEEL)


def roof():
    f = STADIUM.child(0, 0, key=51840)
    for s in [-1, 1]:
        truss(f.child(s * 50, 0, pi / 2), 204, 32, 15)
        truss(f.child(0, s * 66), 100, 20, 8.83)

    def ring(a, b, w, m):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = 0.5 * w / hypot(dx, dy)

        def corners(p):
            x, y, z = p
            return [
                f.p(x + s * dy * t, y - s * dx * t, z + u * w * 0.5)
                for s, u in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            ]

        shell(corners(a), corners(b), m, f.key)

    def radial(i, t, h=0):
        a = tau * i / 112
        x, y = cos(a), sin(a)
        r = (abs(x) ** 10 + abs(y) ** 10) ** (-0.1)
        return (
            x * (42.49 * r * (1 - t) + 99 * t),
            y * (63.59 * r * (1 - t) + 122.49 * t),
            33.74 + 6.69 * t + h,
        )

    for j in range(112):
        a, b = radial(j, 0), radial(j + 1, 0)
        p, q = radial(j, 1), radial(j + 1, 1)
        f.face(a, b, radial(j + 1, 0.216), radial(j, 0.216), 230)
        f.face(radial(j, 0.216), radial(j + 1, 0.216), q, p, STEEL if j % 5 else 221)
        f.face(a, b, radial(j + 1, 0, -0.914), radial(j, 0, -0.914), OXIDE)
        f.face(p, q, radial(j + 1, 1, -0.619), radial(j, 1, -0.619), CONCRETE)
        f.rail(radial(j, 0, 0.135), radial(j, 1, 0.135), 0.236, WHITE)
        ring(radial(j, 0.216, 0.14), radial(j + 1, 0.216, 0.14), 0.279, WHITE)
        ring(radial(j, 1, 0.89), radial(j + 1, 1, 0.89), 0.378, WHITE)
        f.rail(radial(j + 1, 1, 0.87), radial(j, 1, -0.52), 0.151, WHITE)
        f.rail(radial(j, 1, 0.87), radial(j + 1, 1, -0.52), 0.151, WHITE)
        ring(radial(j, 0, -1.1), radial(j + 1, 0, -1.1), 0.154, STEEL)
        if j % 2 == 0:
            f.rail(radial(j, 0.214, -0.16), radial(j, 0.986, -0.16), 0.36, IRON)
            f.rail(radial(j, 0.26, 0.22), radial(j, 0.966, 0.22), 0.382, WHITE)
        for t in [0.016, 0.064, 0.136]:
            ring(radial(j, t, 0.015), radial(j + 1, t, 0.015), 0.082, STEEL)
        # The lamps hang from the leading ring, facing the grass.
        g, w = edge(f, b, a)
        for s in [-1, 1]:
            g.block(s * w * 0.248, -0.058, 32.28, 0.597, 0.54, 0.46, IRON)
            g.block(s * w * 0.248, -0.17, 32.247, 0.419, 0.436, 0.173, LAMP)
    clock()


def entrance(f, w, name):
    f.block(0, 0.076, 4.82, w, 0.59, 15.93, CONCRETE)
    f.block(0, 0.05, 20.61, w + 0.06, 0.79, 2.66, IRON)
    label(f, "EMIRATES STADIUM", 0, -0.38, 21.21, w * 0.91, 1.37, 219)
    # A geometric red and white panel stands in for the changing club artwork.
    for j in range(-4, 5):
        x = j * w * 0.105
        panel(f, x, -0.25, 5.51, w * 0.102, 14.55, OXIDE if j % 3 else RED)
        for s in [-1, 1]:
            f.face(
                (x - w * 0.051, -0.284, 9.6 + s * 1.86),
                (x + w * 0.051, -0.284, 10.7 + s * 1.86),
                (x + w * 0.051, -0.284, 10.9 + s * 1.86),
                (x - w * 0.051, -0.284, 9.8 + s * 1.86),
                IVORY,
            )
    panel(f, 0, -0.334, 11.42, w * 0.929, 5.11, OXIDE)
    if name in ("THE ARMOURY", "ARSENAL"):
        # The cannon motif is drawn on the banner, independent of the plinths.
        u = f.child(-1.72, -0.49, pi / 2)
        u.disk(0, 0, 11.64, 3.06, IVORY, 32)
        u.disk(-0.076, 0, 11.64, 2.59, OXIDE, 32)
        for j in range(8):
            t = tau * j / 8
            f.rail(
                (-1.72, -0.616, 11.64), (-1.72 + 2.69 * cos(t), -0.616, 11.64 + 2.69 * sin(t)), 0.196, IVORY
            )
        u.disk(-0.263, 0, 11.64, 0.72, IVORY, 14)
        panel(f, 0.51, -0.627, 14.23, w * 0.515, 1.02, IVORY)
        panel(f, w * 0.27, -0.664, 13.99, 0.52, 1.51, IVORY)
        panel(f, -w * 0.235, -0.663, 14.04, 0.49, 1.31, IVORY)
    else:
        label(f, name, 0, -0.432, 12.41, w * 0.815, 2.97, IVORY)
    for j in [-2, -1, 0, 1, 2]:
        x = w * 0.19 * j
        f.block(x, 0, 0.146, w * 0.174, 0.546, 4.69, IRON)
        for s in [-1, 1]:
            panel(f, x + s * 0.039 * w, -0.29, 0.46, 0.068 * w, 3.11, GLASS)
        panel(f, x, -0.321, 4.16, w * 0.126, 0.181, IVORY)
    for s in [-1, 1]:
        f.rail((0, 0.51, 39.78), (s * 3.19, 0.91, 22.45), 0.881, WHITE)
        f.rail((0, 0.51, 39.78), (s * 0.46, 4.21, 22.45), 0.431, STEEL)


def cladding():
    f = STADIUM.child(0, 0, key=51864)

    def outside(i):
        a = tau * i / 80
        return 98 * cos(a) - 0.79, 121.72 * sin(a)

    for j in range(80):
        a, b = outside(j), outside(j + 1)
        g, w = edge(f, a, b)
        for z, h, m, y in [
            (0.136, 4.91, GLASS, 0.73),
            (5.04, 15.82, 191, 0),
            (20.86, 4.5, SCREEN, 0),
            (25.36, 11.8, GLASS, 3.67),
            (37.16, 2.52, STEEL, 3.67),
        ]:
            panel(g, 0, y, z, w + (0.18 if y else 0), h, m)
        for z, d, h, m in [
            (4.78, 2.19, 0.529, CONCRETE),
            (9.31, 0.23, 0.151, IRON),
            (14.37, 0.33, 0.212, STEEL),
            (20.42, 1.09, 0.471, STEEL),
            (25.08, 8.34, 0.516, CONCRETE),
            (37.09, 1.31, 0.563, STEEL),
        ]:
            g.block(0, 0 if z < 37 else 3.39, z, w + 0.063, d, h, m)
        for i in range(4):
            x = (i - 1.5) * w / 4
            panel(g, x, 0.69, 0.34, 0.141, 4.58, STEEL)
            g.block(x, -0.088, 5.07, 0.12, 0.203, 20.07, STEEL)
            panel(g, x, 3.54, 25.47, 0.142, 11.85, STEEL)
        for i in range(12):
            panel(g, 0, -0.041, 5.73 + i * 1.613, w, 0.107, IRON)
        g.block(w * 0.5, 0.3, 0.146, 0.61, 0.938, 5.35, CONCRETE)
        g.block(w * 0.5, 3.42, 25.38, 0.239, 0.343, 13.51, WHITE)
        if j % 2 == 0:
            g.rail((w * 0.5, 3.42, 37.49), (-w * 0.5, 3.42, 26.11), 0.16, STEEL)
            g.block(0, -0.68, 4.67, 3.58, 0.27, 0.15, LAMP)
        if j % 10 == 7:
            u, width = edge(f, outside(j - 1), outside(j + 2))
            u = u.child(0, -1.76)
            entrance(
                u,
                width,
                (
                    "ARSENAL",
                    "NORTH BANK",
                    "ARSENAL",
                    "ARSENAL",
                    "THE ARMOURY",
                    "CLOCK END",
                    "ARSENAL",
                    "ARSENAL",
                )[j // 10],
            )
    # Corner access stairs in front of the uninterrupted turnstile line.
    for i in [5, 15, 25, 35, 45, 55, 65, 75]:
        g, w = edge(f, outside(i - 1), outside(i + 1))
        for s in [-1, 1]:
            g.block(s * 4.32, -1.24, 0.157, 0.989, 3.88, 5.13, CONCRETE)
            g.block(s * 4.32, -3.22, 1.19, 0.73, 0.19, 2.73, OXIDE)
            label(g, "GATE", s * 4.32, -3.38, 3.31, 0.614, 0.158, IVORY)
            label(g, chr(65 + i // 10), s * 4.32, -3.38, 2.06, 0.44, 0.788, IVORY)
        for j in range(-3, 4):
            g.block(j * 1.05, -1.74, 0.18, 0.119, 0.109, 2.98, STEEL)
            for h in [1.05, 1.37, 1.69]:
                g.block(j * 1.05 + 0.47, -1.74, h, 0.888, 0.088, 0.088, STEEL)
        g.block(0, -1.71, 3.14, 8.29, 2.93, 0.449, IRON)
        g.block(0, -3.238, 3.21, 5.19, 0.189, 0.166, IVORY)


def sculpture(f):
    # Small bronze wheel-and-barrel silhouettes in Armoury Square.
    f.limb((-1.41, 0, 0.95), (1.66, 0, 1.68), 0.287, 0.163, IRON, 12)
    for x, z, r in [(-1.29, 0.993, 0.33), (0.27, 1.34, 0.295), (1.58, 1.667, 0.209)]:
        f.limb((x - 0.071, 0, z - 0.02), (x + 0.071, 0, z + 0.02), r, r, IRON, 12)
    for s in [-1, 1]:
        for v in [-1, 1]:
            g = f.child(s * 0.837, v * 0.49, z=0.593)
            g.limb((0, -0.103, 0), (0, 0.103, 0), 0.379, 0.379, IRON, 12)
            g.limb((0, -0.135, 0), (0, 0.135, 0), 0.174, 0.174, CONCRETE, 9)
            for i in range(6):
                g.rail(
                    (0, 0.125 * v, 0),
                    (0.323 * cos(i * pi / 3), 0.125 * v, 0.323 * sin(i * pi / 3)),
                    0.037,
                    CONCRETE,
                )
            f.rail((s * 0.837, v * 0.49, 0.59), (0.11, v * 0.331, 1.278), 0.151, CONCRETE)
        f.rail((s * 0.87, -0.54, 0.599), (s * 0.87, 0.54, 0.599), 0.178, IRON)


def armoury():
    g = STADIUM.child(-80.07, -70.08, -0.925, key=51963)
    g.block(0, -3.39, 0.146, 47.21, 5.31, 5.21, IRON)
    g.block(0, -4.51, 5.17, 47.72, 3.29, 3.46, CONCRETE)
    for x in range(-21, 22, 3):
        panel(g, x, -6.054, 0.28, 2.85, 3.82, GLASS)
        panel(g, x, -6.105, 0.31, 0.124, 3.77, STEEL)
        if x % 6:
            u = g.child(x, -6.132, pi / 2)
            u.disk(0, 0, 2.26, 0.815, WHITE, 18)
            u.disk(-0.029, 0, 2.26, 0.74, OXIDE, 18)
            panel(g, x, -6.179, 1.83, 0.55, 0.83, RED)
            for s in [-1, 1]:
                panel(g, x + s * 0.368, -6.191, 2.26, 0.183, 0.401, IVORY)
        g.block(x, -6.159, 4.29, 2.94, 0.31, 0.42, OXIDE)
    label(g, "A R S E N A L", 0, -6.204, 5.63, 41.3, 2.48, WHITE)
    label(g, "MATCH DAY BOX OFFICE", -10.1, -6.377, 4.34, 14.86, 0.312, IVORY)
    label(g, "THE ARMOURY", 10.41, -6.377, 4.34, 9.89, 0.312, IVORY)
    for s in [-1, 1]:
        sculpture(g.child(s * 3.02, -24.17, -0.56 if s > 0 else -2.36))
        for j in [0, 1, 2]:
            x = s * (9.43 + 6.23 * j)
            g.block(x, -11, 0.184, 0.126, 0.126, 6.11, STEEL)
            g.block(x, -11.32, 6.26, 1.51, 0.78, 0.146, STEEL)
            g.block(x, -11.53, 6.175, 1.31, 0.339, 0.086, LAMP)


def run():
    pitch()
    stands()
    roof()
    cladding()
    armoury()
    armoury_square()
    perimeter()


def forecourt_lamp(f):
    f.block(0, 0, 0.143, 0.188, 0.193, 7.341, STEEL)
    f.block(0, 0, 0.163, 0.332, 0.358, 0.489, IRON)
    f.rail((0, -0.11, 6.952), (0, -1.187, 7.463), 0.097, STEEL)
    f.block(0, -0.554, 7.438, 0.91, 1.342, 0.154, STEEL)
    for i in range(3):
        f.block((i - 1) * 0.276, -0.653, 7.371, 0.234, 1.032, 0.082, LAMP)
    f.block(0, 0.371, 5.874, 0.674, 0.982, 0.086, STEEL)
    f.block(0, 0.493, 5.789, 0.532, 0.766, 0.095, IVORY)


def square_tree(f, seed):
    # Light, dappled crowns above circular grilles set into the stone.
    f.lathe(0, 0, [(0.157, 0.997), (0.223, 0.993)], 130, 16)
    for i in range(8):
        f.block(0, 0, 0.219, 1.926, 0.032, 0.029, STEEL, i * pi / 8)
    f.lathe(0, 0, [(0.219, 0.214), (2.663, 0.139), (5.317, 0.064)], 69, 8)
    size = 1.975 + 0.185 * (seed % 4)
    for i in range(10):
        a = i * 2.397 + seed
        h = 4.819 + i * 0.283
        r = size * (0.681 if i < 7 else 0.392)
        x, y = r * cos(a), r * sin(a)
        if i < 7:
            f.limb((0, 0, 2.111 + 0.231 * i), (x, y, h), 0.092, 0.026, 69, 5)
        w = size * (1.416 - 0.045 * i)
        u, v = w * sin(a), w * cos(a)
        tri(
            f.p(-x * 0.287, -y * 0.287, 2.572 + 0.237 * i),
            f.p(x + u, y - v, h - 1.631),
            f.p(x - u, y + v, h + 1.014),
            41,
            f.key,
        )
    for j in range(2):
        u, v = size * 1.45 * cos(seed + j * 1.57), size * 1.45 * sin(seed + j * 1.57)
        tri(f.p(-u, -v, 5.816), f.p(u + v, v - u, 6.107), f.p(u - v, v + u, 6.839), 41, f.key)


def rails(f, a, b, h):
    g, w = edge(f, a, b)
    n = max(1, round(w / 1.92))
    for j in range(n):
        g.block(w * (j / n - 0.5), 0, h, 0.066, 0.072, 1.19, STEEL)
    for z in [0.146, 0.779, 1.155]:
        g.block(0, 0, h + z, w, 0.069, 0.063, STEEL)


def entrance_steps(f, a, b, c, d, n):
    # Surveyed lower and upper edges are slightly skew. Separate flights
    # leave level landings between runs and continuous rails on each side.
    def at(x, y, z):
        # The south flight narrows into the raised approach clear of the shop.
        if n == 37:
            x += (1 - x) * (0.122 * y + 0.973 * max(0, y - 1))
        p = (1 - y) * ((1 - x) * a[0] + x * b[0]) + y * ((1 - x) * d[0] + x * c[0])
        q = (1 - y) * ((1 - x) * a[1] + x * b[1]) + y * ((1 - x) * d[1] + x * c[1])
        return p, q, z

    rise = 5.993 / n
    for i in range(n):
        u = i // 12
        total = n + 2 * ((n - 1) // 12)
        t = (i + u * 2) / total
        v = (i + 2 * ((i + 1) // 12) + 1) / total
        z = 0.154 + i * rise
        top = z + rise
        f.face(at(0, t, z), at(1, t, z), at(1, t, top), at(0, t, top), CONCRETE)
        f.face(at(0, t, top), at(1, t, top), at(1, v, top), at(0, v, top), STONE)
        f.face(
            at(0, t, top + 0.008),
            at(1, t, top + 0.008),
            at(1, t + 0.003, top + 0.008),
            at(0, t + 0.003, top + 0.008),
            WHITE,
        )
        for s in [0, 1]:
            f.face(at(s, t, 0.111), at(s, v, 0.111), at(s, v, top), at(s, t, top), CONCRETE)
    for x in [0.014, 0.168, 0.334, 0.5, 0.666, 0.832, 0.986]:
        for i in range(0, n, 12):
            k = min(i + 12, n)
            u = (i + i // 12 * 2) / total
            v = (k + i // 12 * 2) / total
            z = 0.154 + i * rise
            end = 0.154 + k * rise
            for h in [0.654, 1.107]:
                f.rail(at(x, u, z + h), at(x, v, end + h), 0.072, STEEL)
                if k < n:
                    f.rail(at(x, v, end + h), at(x, v + 2 / total, end + h), 0.071, STEEL)
            for q in range(5):
                t = u + (v - u) * q / 4
                h = z + (end - z) * q / 4
                f.rail(at(x, t, h - 0.027), at(x, t, h + 1.102), 0.069, STEEL)
    # Return the raised landing to the apron beside the store.
    f.face(at(0, 1, 0.143), at(1, 1, 0.143), at(1, 1, 6.147), at(0, 1, 6.147), CONCRETE)
    for s in (0, 1):
        f.face(at(s, 1, 0.133), at(s, 1.235, 0.133), at(s, 1.235, 6.147), at(s, 1, 6.147), CONCRETE)
    f.face(at(0, 1, 6.147), at(1, 1, 6.147), at(1, 1.235, 6.147), at(0, 1.235, 6.147), STONE)
    f.face(at(0, 1.235, 0.133), at(1, 1.235, 0.133), at(1, 1.235, 6.147), at(0, 1.235, 6.147), CONCRETE)
    for x in (0, 1):
        rails(f, at(x, 1, 0), at(x, 1.235, 0), 6.147)
    # The two walkways taper to the first-floor entrances. Leave the
    # pedestrian routes directly underneath them clear of piers.
    u, v = at(0, 1.235, 0)[:2], at(1, 1.235, 0)[:2]
    p, q = ((-63.25, -94.5), (-49.7, -105.8)) if n == 37 else ((-97.411, -11.482), (-93.21, -36.981))
    f.face((*u, 6.147), (*v, 6.147), (*q, 6.147), (*p, 6.147), CONCRETE)
    f.face((*p, 5.723), (*q, 5.723), (*v, 5.723), (*u, 5.723), STONE)
    for x, y in [(u, p), (v, q)]:
        f.face((*x, 5.723), (*y, 5.723), (*y, 6.147), (*x, 6.147), CONCRETE)
        rails(f, x, y, 6.147)
    h, w = edge(f, p, q)
    h.block(0, 0, 6.107, w, 2.719, 3.967, IRON)
    for i in range(8):
        x = w * ((i + 0.5) / 8 - 0.5)
        panel(h, x, -1.393, 6.193, w * 0.117, 3.128, GLASS)
        panel(h, x, -1.409, 9.464, w * 0.118, 0.158, IVORY)
    h.block(0, -1.49, 9.927, w + 0.17, 2.416, 0.294, STEEL)


def armoury_square():
    from mesh import cap

    f = STADIUM.child(0, 0, key=51964)
    g = f.child(-80.07, -70.08, -0.925)
    # The broken edge follows way 897001378. The second band of stones
    # is set parallel to the doors, opening onto the two cannon plinths.
    stone = [
        (-117.4, -111),
        (-96.6, -92.5),
        (-105.6, -82.4),
        (-108.6, -85.2),
        (-112, -81.4),
        (-108.8, -78.6),
        (-123, -62.8),
        (-126.9, -66.2),
        (-130.4, -62.4),
        (-133.7, -65.5),
        (-142.1, -56.6),
        (-145.8, -60),
        (-138.7, -67.8),
        (-142, -70.7),
        (-135, -78.3),
        (-131.7, -75.4),
        (-113.6, -95.5),
        (-117.1, -98.6),
        (-115.1, -100.8),
        (-121.5, -106.5),
    ]
    cap([[f.p(x, y, 0.188) for x, y in stone]], 111, f.key)
    for i, b in enumerate(stone):
        h, w = edge(f, stone[i - 1], b)
        strip(h, 0, 0, 0.199, w, 0.168, 106)
    # Broad pedestrian apron between the store and the western approach.
    apron = [
        (-44, -26.91),
        (9, -25.19),
        (10.349, -23.4),
        (23.744, -21.67),
        (28.343, -7.871),
        (22.973, -5.25),
        (-23.289, -5.25),
        (-49.1, -9.285),
    ]
    cap([[g.p(x, y, 0.176) for x, y in apron]], 113, g.key)
    for j in range(4):
        y = -8.113 - 3.347 * j
        for i in range(-5, 5):
            x = (i + 0.5) * 4.473
            strip(g, x, y, 0.186, 4.35, 3.235, 106)
            strip(g, x, y, 0.191, 4.019, 2.928, 189 if (i + j) % 4 else 139)
            for k in range(7):
                strip(g, x, y + (k - 3) * 0.369, 0.198, 4.019, 0.017, 111)
            for k in range(5):
                strip(g, x + (k - 2) * 0.699, y, 0.198, 0.015, 2.921, 111)
    for i in range(-5, 3):
        x = -4.51 + i * 4.864
        y = -35.821 + 0.088 * x
        h = g.child(x, y, 0.087)
        for j in [-1, 0, 1]:
            strip(h, 0, j * 3.88, 0.193, 4.757, 3.773, 106)
            strip(h, 0, j * 3.88, 0.202, 4.386, 3.439, 139 if j else 189)
            for k in range(8):
                strip(h, 0, j * 3.88 + 0.382 * (k - 3.5), 0.211, 4.391, 0.022, 111)
            for k in range(6):
                strip(h, 0.623 * (k - 2.5), j * 3.88, 0.213, 0.021, 3.438, 111)
    for x in [-19.83, -11.032, 0, 11.032, 19.83]:
        g.block(x, -10.229, 0.184, 5.574, 0.777, 0.423, STONE)
        g.block(x, -10.229, 0.597, 5.832, 0.868, 0.118, WHITE)
        panel(g, x, -10.645, 0.297, 3.911, 0.192, IRON)
        label(g, "ARSENAL", x, -10.667, 0.328, 1.721, 0.134, IVORY)
    for s in [-1, 1]:
        for j in range(4):
            g.lathe(
                s * (6.934 + 1.247 * j), -23.921, [(0.139, 0.096), (1.066, 0.096), (1.123, 0.069)], STEEL, 8
            )
        g.block(s * 3.02, -24.17, 0.177, 4.285, 2.152, 0.046, CONCRETE)
    for i, (x, y) in enumerate(
        [
            (-12.94, -29.94),
            (-19.37, -24.1),
            (-29.11, -25.53),
            (-38.98, -27.42),
            (-22.63, -47.94),
            (8.207, -34.1),
        ]
    ):
        square_tree(g.child(x, y, key=51966 + i), i + 4)
    for i in range(4):
        g.lathe(-13.433 - i * 8.013, -27.314, [(0.136, 0.133), (1.195, 0.133), (1.261, 0.071)], STEEL, 7)
    entrance_steps(f, (-112.3, -110), (-97.7, -126.1), (-79.5, -108.9), (-93.8, -93.3), 37)
    entrance_steps(f, (-146.4, -44.4), (-129.7, -54.7), (-117.1, -33.2), (-133.4, -23.4), 47)


def perimeter():
    f = STADIUM.child(0, 0, key=51972)

    def point(i, r, h):
        t = i * tau / 100
        return (98 + r) * cos(t) - 0.79, (121.72 + r) * sin(t), h

    for j in range(100):
        for lo, hi, h, m in [
            (-0.11, 4.2, 0.153, 106),
            (4.2, 10.9, 0.154, 113),
            (10.9, 13.96, 0.153, 111),
            (3.94, 4.18, 0.161, 107),
            (10.36, 10.59, 0.161, 106),
            (13.61, 13.97, 0.166, 106),
        ]:
            f.face(point(j, lo, h), point(j + 1, lo, h), point(j + 1, hi, h), point(j, hi, h), m)
        if j % 2 == 0:
            f.face(
                point(j, 4.14, 0.162),
                point(j + 0.034, 4.14, 0.162),
                point(j + 0.034, 13.69, 0.162),
                point(j, 13.69, 0.162),
                106,
            )
        if j % 4 == 0 and not 51 <= j <= 67:
            h = f.child(*point(j, 11.729, 0)[:2], pi / 2 + j * tau / 100)
            forecourt_lamp(h)
            if j % 8 == 0:
                h.block(1.714, 0, 0.134, 0.839, 0.317, 2.71, IRON)
                for s in [-1, 1]:
                    h.block(1.714 + s * 0.396, 0, 0.135, 0.062, 0.337, 2.678, RED)
                    panel(h, 1.709, s * 0.186, 2.524, 0.671, 0.092, WHITE)
                label(h, "ARSENAL", 1.717, -0.185, 2.267, 0.661, 0.108, IVORY)
                for i in range(4):
                    panel(h, 1.704, -0.187, 1.992 - 0.128 * i, 0.538, 0.041, WHITE)
    # The railway boundary is fenced, with planting kept to the railway side.
    a, b = (-156.1, -38.3), (-109, 38.9)
    rails(f, a, b, 0.167)
    for i in range(10):
        u = (i + 0.194) / 10
        x, y = a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])
        h = f.child(x - 3.352, y + 1.954, 1.024, key=51974 + i)
        h.block(0, 0, 0.105, 8.981, 4.77, 0.278, 194)
        square_tree(h, i + 8)
    for i in range(7):
        x = -93.145 + i * 8.56
        h = f.child(x, -132.21, 0, key=51986 + i)
        h.block(0, 0, 0.134, 7.866, 3.064, 0.177, 194)
        square_tree(h, i + 18)
