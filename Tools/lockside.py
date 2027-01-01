"""Camden Town station to Chalk Farm Road. See Tests/Camden.md for the survey."""

from math import cos, sin, pi, sqrt, dist
from shapely.geometry import Polygon
from broadway import course, circ, board
from merchants import (
    ASH,
    BRICK,
    BRONZE,
    GILT,
    IRON,
    LEAD,
    SHADE,
    TRIM,
    GREEN,
    WINE,
    RED,
    SASH,
    GLASS,
    WHITE,
    BLUE,
    LAMP,
    front,
    pane,
    arch,
    door,
    light,
    lettering,
    rim,
)
from mesh import shaft, prism, tri
from merchants import basket

ZINC, INK = 227, 228
VIADUCT, STATION, MALL = 61560, 61561, 61562


def paint(f):
    """Signwriter's Egyptian capitals. Slabs and bowls painted across the plate joints."""

    def slab(x, y, w, h):
        f.wall(x0 + (x + w / 2) * sx, -0.139, base + y * sy, w * sx, h * sy, GILT)

    def point(x, y):
        return (x0 + x * sx, -0.139, base + y * sy)

    def stroke(x, y, u, v, w):
        f.plate(point(x, y), point(u, v), point(u + w, v), point(x + w, y), GILT)

    def bowl(cx, cy, rx, ry, a, b):
        def pt(i, t):
            q = a + (b - a) * i / 28
            return point(cx + (rx - t) * cos(q), cy + (ry - t) * sin(q))

        for i in range(28):
            f.plate(pt(i, 0), pt(i + 1, 0), pt(i + 1, 0.216), pt(i, 0.216), GILT)

    for j, c in enumerate("CAMDEN LOCK"):
        if c == " ":
            continue
        big = j in (0, 7)
        sx, sy = 2.04 if c != "M" else 2.23, 2.03 if big else 1.547
        base = 7.632 - sy / 2
        x0 = (j - 5) * 2.216 - sx / 2
        if c in "CL":
            if j == 0:
                x0 -= 0.13
            if c == "C":
                bowl(0.5, 0.5, 0.5, 0.5, 0.187 * pi, 1.83 * pi)
                slab(0.716, 0.582, 0.192, 0.363)
            else:
                slab(0.12, 0, 0.27, 1)
                slab(0, 0.824, 0.53, 0.176)
                slab(0, 0, 0.962, 0.211)
                slab(0.762, 0.153, 0.20, 0.26)
        elif c == "O":
            bowl(0.5, 0.5, 0.5, 0.5, 0, 2 * pi)
        elif c == "A":
            stroke(0.05, 0, 0.368, 1, 0.214)
            stroke(0.724, 0, 0.387, 1, 0.24)
            slab(0.17, 0.258, 0.647, 0.171)
            slab(0, 0, 0.392, 0.163)
            slab(0.591, 0, 0.409, 0.163)
            slab(0.259, 0.857, 0.38, 0.143)
        elif c == "D":
            slab(0.09, 0, 0.251, 1)
            bowl(0.486, 0.5, 0.5, 0.5, -pi / 2, pi / 2)
            for z in (0, 0.784):
                slab(0, z, 0.486, 0.216)
        elif c == "K":
            slab(0.097, 0, 0.236, 1)
            stroke(0.214, 0.32, 0.675, 1, 0.217)
            stroke(0.671, 0, 0.313, 0.577, 0.271)
            for z in (0, 0.851):
                slab(0, z, 0.433, 0.149)
                slab(0.58, z, 0.408, 0.149)
        elif c == "E":
            slab(0.114, 0, 0.237, 1)
            slab(0.294, 0.414, 0.446, 0.185)
            for z in (0, 0.811):
                slab(0, z, 0.932, 0.189)
            for z in (0.173, 0.668):
                slab(0.763, z, 0.169, 0.16)
        elif c in "MN":
            for x in (0.07, 0.74):
                slab(x, 0, 0.183, 1)
                for z in (0, 0.84):
                    slab(x - 0.07, z, 0.33, 0.16)
            if c == "N":
                stroke(0.698, 0, 0.117, 1, 0.193)
            else:
                stroke(0.427, 0.17, 0.144, 1, 0.18)
                stroke(0.394, 0.17, 0.69, 1, 0.166)


def railway():
    # Mapped pair of rail axes cross the Y junction on a slight skew.
    f = front((-4272.4, 3537.91), (-4236.61, 3541.27), VIADUCT)
    span, depth = 35.91, 8.96
    f.b(0, depth / 2, 5.94, span, depth, 0.49, LEAD)
    for j in range(43):
        x = (j - 21) * 0.834
        f.b(x, 4.48, 5.41, 0.087, 8.95, 0.53, INK)
        f.b(x, 4.48, 5.33, 0.251, 8.95, 0.083, IRON)
        f.b(x, 4.48, 6.43, 0.253, 7.69, 0.154, SHADE)
    for y in (2.67, 6.08):
        for s in (-1, 1):
            f.b(0, y + s * 0.719, 6.58, span, 0.119, 0.145, IRON)
            f.b(0, y + s * 0.719, 6.717, span, 0.072, 0.048, LEAD)
        f.b(0, y, 5.28, span, 0.179, 0.662, INK)
        f.b(0, y, 5.224, span, 0.409, 0.069, IRON)
        for x in (-11.8, -4, 4, 11.8):
            f.b(x, y, 5.149, 0.824, 0.403, 0.085, IRON)
            f.flat(x, y, 5.142, 0.667, 0.25, LAMP)
    for s in (-1, 1):
        x = s * 17.74
        f.b(x, 4.45, 0.02, 1.81, 9.64, 6.35, BRICK)
        f.b(x, 4.41, 0.02, 2.11, 9.85, 0.5, SHADE)
        for y in (-0.342, 9.302):
            f.b(x, y, 0.48, 1.97, 1.01, 9.67, BRICK)
            for z, w, h, m in (
                (0.05, 2.27, 0.47, SHADE),
                (4.88, 2.19, 0.27, ASH),
                (5.16, 2.36, 0.15, SHADE),
                (9.81, 2.15, 0.14, SHADE),
                (9.98, 2.36, 0.19, TRIM),
                (10.17, 2.08, 0.071, LEAD),
            ):
                f.b(x, y, z, w, 1.29, h, m)
        # Masts and short overhead contact wires, ending on the span.
        f.b(0, 4.48 + s * 1.713, 11.94, span, 0.033, 0.034, IRON)
        f.b(0, 4.48 + s * 1.713, 12.67, span, 0.025, 0.026, IRON)
        for j in range(-2, 3):
            f.b(j * 6.27, 4.48 + s * 1.713, 11.94, 0.026, 0.026, 0.73, IRON)
    for x in (-10.95, 10.95):
        f.b(x, 4.48, 6.42, 0.177, 0.183, 6.98, LEAD)
        for s in (-1, 1):
            f.b(x, 4.48 + s * 1.139, 13.057, 0.231, 2.279, 0.195, LEAD)
            f.bar((x, 4.48, 12.23), (x, 4.48 + s * 1.17, 13.1), 0.092, LEAD)
            f.b(x, 4.48 + s * 1.713, 12.62, 0.115, 0.116, 0.45, IRON)
    for back, g in enumerate((f, f.at(0, depth, pi, 3))):
        g.b(0, 0.087, 5.311, span, 0.333, 4.592, ZINC)
        if back:
            g.sign("CAMDEN TOWN", 0, -0.139, 6.911, 26.85, 1.476, WHITE)
        else:
            g.wall(0, -0.111, 6.244, 25.016, 2.788, INK)
            paint(g)
        for z in (5.297, 9.841):
            g.b(0, 0, z, span, 0.656, 0.141, LEAD)
            g.b(0, -0.19, z + 0.125, span, 0.24, 0.075, ZINC)
        for i in range(-3, 4):
            x = (i + 0.25) * 4.432
            g.b(x, -0.196, 5.429, 0.106, 0.257, 4.401, ZINC)
            g.b(x, -0.344, 5.429, 0.21, 0.067, 4.401, ZINC)
            for j in range(17):
                g.wall(x, -0.383, 5.589 + j * 0.247, 0.058, 0.058, LEAD)
            for s in (-1, 1):
                g.bar((x, -0.20, 9.344), (x + s * 0.326, -0.20, 9.824), 0.055, LEAD)
                for z in (5.588, 9.601):
                    g.b(x + s * 0.928, -0.102, z, 1.801, 0.036, 0.035, LEAD)
                g.wall(x + s * 1.264, -0.107, 5.52, 0.019, 4.247, LEAD)


def roundel(f, x, z):
    """Enamel sign on twin brackets, visible from both street approaches."""
    for h in (z - 0.49, z + 0.49):
        f.b(x, -0.71, h, 0.072, 1.398, 0.067, IRON)
    f.b(x, -1.41, z - 0.816, 0.062, 0.064, 1.615, IRON)
    for s in (-1, 1):
        a = f.at(x, -1.472, s * pi / 2)
        circ(a, 0, -0.041, z, 0.501, 0.235, RED, WHITE)
        circ(a, 0, -0.041, z, 0.737, 0.038, BRONZE)
        a.b(0, -0.055, z - 0.143, 1.879, 0.083, 0.311, BLUE)
        a.sign("UNDERGROUND", 0, -0.109, z - 0.081, 1.736, 0.173, WHITE)


def faience(f, w, entrance):
    """Twin arches on a slightly bent building line. Three individual attic lights per bay."""
    pitch = (w - 0.271) / 2
    r = pitch * 0.442
    course(f, 0, 0.035, w, 13.905, 0.071, BRICK)
    course(f, 0, 0.061, w, 9.624, 0.122, WINE)
    for z, h, d, m in (
        (0.094, 0.279, 0.245, WINE),
        (5.087, 0.154, 0.311, WINE),
        (5.79, 0.173, 0.371, WINE),
        (9.044, 0.333, 0.234, WHITE),
        (9.377, 0.11, 0.351, WINE),
        (9.647, 0.223, 0.453, WINE),
        (9.87, 0.084, 0.37, LEAD),
        (13.781, 0.158, 0.256, BRICK),
        (13.933, 0.081, 0.276, LEAD),
    ):
        course(f, 0, z, w, h, d, m)
    for i in range(19):
        f.b((i - 9) * w / 19, -0.247, 9.488, 0.16, 0.256, 0.194, WINE)
    for i in range(2):
        x = (i - 0.5) * pitch
        course(f, x, 5.226, pitch - 0.39, 0.496, 0.188, WHITE)
        # Separate the pale ribs from the glazed fan behind them.
        arch(f, x, 5.99, r, 0.207, -0.262, WINE, GLASS)
        arch(f, x, 5.99, r + 0.176, 0.081, -0.356, WINE)
        arch(f, x, 5.99, r - 0.078, 0.074, -0.266, WHITE)
        for j in range(-4, 5):
            dx = j * r / 5
            f.b(x + dx, -0.256, 5.952, 0.077, 0.098, sqrt(r * r - dx * dx), WHITE)
        for j in (0, 0.245, 0.509, 0.753):
            f.b(x, -0.273, 5.973 + j * r, 2 * r * sqrt(1 - j * j), 0.083, 0.082, WHITE)
        f.b(x, -0.281, 5.919 + r, 0.277, 0.294, 0.355, WINE)
        f.b(x, -0.34, 6.21 + r, 0.379, 0.278, 0.129, TRIM)
        for j in (-1, 0, 1):
            u = x + j * 0.266 * pitch
            pane(f, u, 10.14, 0.194 * pitch, 2.267, TRIM, SASH, 2, 5, -0.106)
            course(f, u, 10.012, 0.215 * pitch, 0.129, 0.215, ASH)
            course(f, u, 12.409, 0.19 * pitch, 0.241, 0.176, BRICK)
            f.b(u, -0.162, 12.406, 0.203, 0.144, 0.302, WHITE)
        # Adjacent bays share one striped pier.
        for j in ((-0.5, 0.5) if not i else (0.5,)):
            u = x + j * pitch
            for k in range(10):
                course(
                    f,
                    u,
                    9.988 + 0.391 * k,
                    0.316,
                    0.39,
                    0.253,
                    BRICK if k % 2 == 1 else TRIM,
                )
        if i == entrance:
            f.wall(x, -0.198, 0.105, 2 * r, 4.963, INK)
            pane(f, x, 3.478, 1.957 * r, 1.45, BRONZE, GLASS, 7, 2, -0.212)
            for s in (-1, 1):
                u = x + s * (r - 0.201)
                course(f, u, 0.098, 0.419, 3.951, 0.331, WINE)
                f.b(u, -0.349, 0.22, 0.179, 0.092, 3.187, BRONZE)
                f.b(u, -0.415, 1.663, 0.049, 0.076, 0.854, GILT)
                for j in range(3):
                    f.b(
                        u - s * (0.203 + j * 0.118),
                        -0.246,
                        0.18,
                        0.066,
                        0.136,
                        3.047,
                        LEAD,
                    )
            f.b(x, -0.35, 3.07, 2 * r, 0.277, 0.426, BLUE)
            f.sign("CAMDEN TOWN STATION", x, -0.496, 3.173, 1.824 * r, 0.202, WHITE)
            for j in (-1, 0, 1):
                f.b(x + j * 0.56 * r, -0.231, 2.816, 0.667, 0.053, 0.068, LAMP)
            f.b(x, -0.54, 0.095, 2 * r, 0.82, 0.062, SHADE)
            for j in range(-4, 5):
                f.flat(x + j * 0.134 * r, -0.671, 0.161, 0.022, 0.417, LEAD)
        else:
            pane(f, x, 2.305, 1.949 * r, 2.424, WHITE, GLASS, 3, 2, -0.197)
            course(f, x, 2.103, 1.995 * r, 0.188, 0.338, WINE)
            for j in (-1, 1):
                u = x + j * 0.423 * r
                board(f, u, 0.741, 0.749 * r, 1.214, -0.249, BLUE, "", WHITE, 0)
                f.wall(u, -0.318, 0.835, 0.684 * r, 0.902, WHITE)
                f.sign("INFORMATION", u, -0.325, 1.772, 0.632 * r, 0.083, WHITE)
                for k in range(4):
                    f.wall(
                        u,
                        -0.327,
                        1.044 + k * 0.114,
                        0.537 * r,
                        0.017,
                        BLUE if k < 3 else RED,
                    )
        for s in (-1, 1):
            u = x + s * (r + 0.104)
            for z, h, d, b in (
                (0.143, 0.573, 0.323, 0.339),
                (0.716, 4.068, 0.245, 0.229),
                (4.784, 0.129, 0.303, 0.337),
                (4.913, 0.169, 0.36, 0.401),
            ):
                course(f, u, z, b, h, d, WINE)
        light(f.at(0, -0.247), x, 8.811)


def booking():
    a, b, c, d, e = (
        (-4056.56, 3288.69),
        (-4051.67, 3280.39),
        (-4052.09, 3280.06),
        (-4048.23, 3273.24),
        (-4044.85, 3266.18),
    )
    u, v = (-4029.55, 3264.99), (-4025.41, 3287.71)
    # Preserve the narrow return part-way down the high street elevation.
    for p, q in ((a, b), (b, c), (c, d), (d, e), (u, v)):
        g = front(p, q, STATION)
        course(g, 0, 0.02, dist(p, q), 13.94, 0.172, BRICK)
    for p, q, i in ((a, b, 1), (c, d, 0), (u, v, 1)):
        g = front(p, q, STATION)
        w = dist(p, q)
        if p == c:
            g = g.at(0, -0.182)
        else:
            g = g.at(0, -0.18)
        # The High Street dogleg runs behind the paired fanlights.
        width = (w - 0.91) * 0.5 if p == u else w
        for j in range(1 if p != u else 2):
            h = g.at((j - 0.5) * (width + 0.91) if p == u else 0, 0)
            faience(h, width, i if j == 0 else -1)
            if (p == a or p == u) and not j:
                roundel(h, 0, 7.27)
        if p == u:
            course(g, 0, 0.065, 1.084, 13.854, 0.079, BRICK)
            course(g, 0, 0.065, 0.951, 9.71, 0.159, WINE)
            pane(g, 0, 6.582, 0.534, 1.621, TRIM, SASH, 1, 2, -0.203)
            for z in (6.431, 8.206):
                course(g, 0, z, 0.721, 0.152, 0.288, WINE)
            for z in (9.06, 9.699):
                course(g, 0, z, 1.037, 0.192, 0.344, TRIM if z < 9.6 else WINE)
            board(g, 0, 1.097, 0.781, 1.624, -0.225, BLUE, "MAP", WHITE, 0.162)

    g = front(d, e, STATION).at(0, -0.199)
    w = dist(d, e)
    course(g, 0, 0.05, w, 13.9, 0.045, ASH)
    for z in (0.327, 5.947, 10.166):
        pane(g, 0, z, w - 1.236, 3.126 if z < 1 else 2.27, TRIM, SASH, 6, 3, -0.094)
        course(g, 0, z - 0.17, w - 1.068, 0.158, 0.198, TRIM)
    for z in (4.01, 9.51, 13.893):
        course(g, 0, z, w, 0.16, 0.212, TRIM)
    board(g, 0, 3.56, w - 0.137, 0.883, -0.179, WHITE, "HSBC", INK, 0.357)


def bank():
    # Bank at the fork. Retain the surveyed curve and wrap projecting bands
    # continuously around it, including the junction with the higher booking hall.
    pts = [
        (-4044.85, 3266.18),
        (-4040.75, 3257.69),
        (-4038.88, 3255.92),
        (-4036.68, 3255.14),
        (-4034, 3255.47),
        (-4032.71, 3256.12),
        (-4030.84, 3258.07),
        (-4029.98, 3260.43),
        (-4029.55, 3264.99),
        (-4032.61, 3265.39),
        (-4032.47, 3267.16),
        (-4040.89, 3268.36),
    ]
    p = Polygon(pts)
    prism(p.buffer(0.052, join_style=2), 0.038, 10.783, ASH, STATION, LEAD)
    for z, h, r, mat in (
        (0.08, 0.327, 0.304, SHADE),
        (3.829, 0.11, 0.386, LEAD),
        (3.946, 0.226, 0.457, TRIM),
        (4.179, 2.073, 0.287, ASH),
        (5.015, 0.04, 0.319, TRIM),
        (6.174, 0.102, 0.373, TRIM),
        (7.963, 0.147, 0.421, LEAD),
        (8.112, 2.614, 0.386, ASH),
        (10.58, 0.117, 0.513, TRIM),
        (10.71, 0.254, 0.299, ASH),
        (10.966, 0.092, 0.404, LEAD),
    ):
        rim(p, z, h, r, mat, STATION)
    for i, (a, b) in enumerate(zip(pts, pts[1:9])):
        f = front(a, b, STATION)
        w = dist(a, b)
        if i in (2, 4):
            course(f, 0, 6.263, w + 0.041, 1.693, 0.195, TRIM)
            for s in (-1, 1):
                for j in range(5):
                    f.bar(
                        (s * 0.068, -0.21, 6.438),
                        (s * (0.37 + j * 0.113) * w / 2, -0.21, 7.61 - j * 0.194),
                        0.043,
                        SHADE,
                    )
            circ(f, 0, -0.238, 7.244, 0.272, 0.084, ASH, SHADE)
        else:
            pane(f, 0, 6.261, w, 1.736, TRIM, SASH, max(2, round(w / 0.869)), 3, -0.104)
        if i == 3:
            course(f, 0, 0.054, w, 3.804, 0.121, TRIM)
            for s in (-1, 1):
                door(f, s * 0.545, 1.087, IRON, -0.196)
            f.sign("HSBC", -0.234, -0.167, 3.277, 1.313, 0.26, INK)
            f.wall(0.762, -0.19, 3.298, 0.396, 0.234, RED)
            for s in (-1, 1):
                f.bar(
                    (0.762, -0.198, 3.309),
                    (0.762 + s * 0.166, -0.198, 3.413),
                    0.028,
                    WHITE,
                )
                f.bar(
                    (0.762, -0.198, 3.522),
                    (0.762 + s * 0.166, -0.198, 3.413),
                    0.028,
                    WHITE,
                )
            shaft(*f.p(0, 3.07, 10.803), 5.401, 0.067, WHITE, f.k)
            for j in range(8):

                def tip(t, z):
                    return (
                        t * 0.203,
                        3.07 + 0.19 * sin(0.98 * t),
                        z - 0.203 * t / 8 + 0.062 * sin(0.722 * t),
                    )

                f.plate(
                    tip(j, 16.09),
                    tip(j + 1, 16.09),
                    tip(j + 1, 15.073),
                    tip(j, 15.073),
                    RED,
                )
                f.plate(
                    tip(j, 15.66),
                    tip(j + 1, 15.66),
                    tip(j + 1, 15.492),
                    tip(j, 15.492),
                    WHITE,
                )
        else:
            bays = max(1, round(w / 1.68))
            for j in range(bays):
                x = ((j + 0.5) / bays - 0.5) * w
                pane(f, x, 0.429, w / bays - 0.255, 3.32, TRIM, GLASS, 2, 5, -0.113)
                course(f, x - w / bays / 2, 0.263, 0.231, 3.649, 0.332, ASH)
            if i in (0, 7):
                lettering(f, "HSBC", 0, -0.317, 4.471, 2.061, 0.36, BRONZE)
                for s in (-1, 1):
                    light(f.at(0, -0.204), s * w * 0.427, 2.778)


def warehouse(f, w, n):
    # Narrow iron frames follow the shallow head rather than filling a rectangle.
    course(f, 0, 0.11, w, 12.716, 0.061, BRICK)
    for z, h, d, m in (
        (3.985, 0.278, 0.234, BRICK),
        (12.354, 0.149, 0.222, BRICK),
        (12.53, 0.196, 0.316, BRICK),
        (12.78, 0.141, 0.377, SHADE),
    ):
        course(f, 0, z, w, h, d, m)
    pitch = w / n
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        t = pitch * 0.302
        for z in (4.401, 8.546):
            h = 2.869
            pane(f, x, z, 2 * t, h, INK, SASH, 7, 5, -0.122)
            course(f, x, z - 0.117, 2 * t + 0.197, 0.134, 0.296, SHADE)
            # Red gauged brick head over a fan of thin metal muntins.
            arch(f, x, z + h, t, 0.065, -0.211, INK, SASH, 0.224)
            for j in range(5):
                arch(
                    f,
                    x,
                    z + h + 0.012 + j * 0.073,
                    t + 0.064,
                    0.061,
                    -0.175,
                    174 if j < 4 else SHADE,
                    None,
                    0.224,
                    14,
                )
            for j in range(-3, 4):
                u = 2 * j * t / 7
                f.b(
                    x + u, -0.203, z + h, 0.026, 0.038, 0.217 * sqrt(t * t - u * u), INK
                )
            f.b(x, -0.218, z + 0.646, t * 0.842, 0.063, 1.662, IRON)
            f.wall(x, -0.252, z + 0.69, t * 0.768, 1.579, GLASS)
            f.b(x, -0.269, z + 1.46, t * 0.764, 0.044, 0.042, IRON)
            f.b(x, -0.27, z + 0.69, 0.043, 0.039, 1.574, IRON)
        if i in (0, n - 1):
            u = x + (-1 if not i else 1) * pitch * 0.376
            f.b(u, -0.252, 0.098, 0.104, 0.107, 12.373, IRON)
            for j in range(7):
                f.b(u, -0.239, 0.897 + j * 1.759, 0.151, 0.144, 0.093, LEAD)
        course(f, x - pitch / 2, 4.195, 0.671, 8.334, 0.202, BRICK)
        for s in (-1, 1):
            u = x - pitch / 2 + s * 0.359
            course(f, u, 4.27, 0.132, 8.124, 0.144, BRICK)
    # A continuous steel lintel with pins and diagonal tie bars.
    f.b(0, -0.318, 3.017, w, 0.435, 0.932, INK)
    for z in (2.994, 3.918):
        f.b(0, -0.412, z, w + 0.046, 0.389, 0.093, IRON)
    for j in range(2 * n):
        u = (j + 0.5 - n) * pitch / 2
        for s in (-1, 1):
            f.bar(
                (u - pitch * 0.244, -0.56, 3.482 + s * 0.386),
                (u + pitch * 0.244, -0.56, 3.482 - s * 0.386),
                0.057,
                WINE,
            )
        circ(f, u, -0.599, 3.482, 0.121, 0.032, WINE, INK, 12)
        f.b(u, -0.48, 2.937, 0.309, 0.204, 0.062, LAMP)
    for j in range(n + 1):
        u = (j - n / 2) * pitch
        f.b(u, -0.319, 4.173, 0.381, 0.241, 0.138, IRON)
        f.b(u, -0.281, 4.306, 0.248, 0.149, 0.061, LAMP)


def market():
    a, b = (-4225.03, 3498.44), (-4248.41, 3521.84)
    f = front(a, b, MALL)
    w = dist(a, b)
    warehouse(f, w, 7)
    lettering(f, "MARKET HALL", 0, -0.642, 3.166, 8.91, 0.655, WHITE)
    # The inset trades below retain the building's mapped party lines.
    for x in (-w / 2, -12.182, -7.409, -3.73, 2.752, 6.37, 10.595, w / 2):
        for z, h, breadth, m in (
            (0.088, 0.226, 0.356, SHADE),
            (0.314, 2.396, 0.208, IRON),
            (2.71, 0.161, 0.259, BRONZE),
            (2.871, 0.109, 0.324, IRON),
        ):
            f.b(x, -0.461, z, breadth, 0.327, h, m)
    for x in (-8.97, 6.241):
        f.b(x, -0.937, 6.812, 0.108, 1.511, 0.11, IRON)
        f.b(x, -1.597, 5.969, 0.101, 0.092, 1.601, IRON)
        for s in (-1, 1):
            g = f.at(x, -1.567, s * pi / 2)
            circ(g, 0, -0.082, 6.718, 0.622, 0.066, BRONZE, INK)
            g.sign("M", 0, -0.093, 6.51, 0.613, 0.439, WHITE)
    pts = [
        (-4248.41, 3521.84),
        (-4251.06, 3524.99),
        (-4253.18, 3526.75),
        (-4258.2, 3528.43),
        (-4261.2, 3527.9),
        (-4264.29, 3526.23),
        (-4267.84, 3522.8),
        (-4271.72, 3520.46),
    ]
    for j, (a, b) in enumerate(zip(pts, pts[1:])):
        g = front(a, b, MALL)
        width = dist(a, b)
        warehouse(g, width, 1)
        if j == 2:
            board(g, 0, 3.104, width, 0.756, -0.607, INK, "CAMDEN MARKET", WHITE, 0.345)
            for s in (-1, 1):
                door(g, s * 0.61, 1.192, IRON)
            for s in (-1, 1):
                pane(g, s * 1.736, 0.354, 0.895, 2.49, INK, GLASS, 2, 4, -0.133)
        else:
            pane(
                g.at(0, 0, index=43 + j),
                0,
                0.406,
                width - 0.51,
                2.417,
                INK,
                231,
                4,
                3,
                -0.162,
            )
            g.b(0, -0.248, 0.269, width - 0.291, 0.152, 0.141, SHADE)
        for s in (-1, 1):
            course(g, s * (width / 2 - 0.136), 0.077, 0.257, 2.896, 0.319, BRICK)


def run():
    railway()
    embankment()
    canal()
    public_house()
    wharf()
    booking()
    bank()
    market()


def embankment():
    # Run both lines to the next built blocks. Leave the narrow road on each side open.
    for p, q in (
        ((-4321.5, 3542.62), (-4297.06, 3542.23)),
        ((-4297.06, 3542.23), (-4272.81, 3542.37)),
        ((-4237.06, 3545.72), (-4213.29, 3550.51)),
        ((-4213.29, 3550.51), (-4182.57, 3556.88)),
    ):
        w = dist(p, q)
        f = front(p, q, VIADUCT)
        n = round(w / 5.915)
        pitch = w / n
        f.b(0, 0, 0.036, w + 0.07, 6.012, 5.933, BRICK)
        f.b(0, 0, 5.942, w + 0.19, 7.509, 0.485, LEAD)
        for s in (-1, 1):
            g = f.at(0, -s * 3.01, 0 if s == 1 else pi)
            for j in range(n):
                x = (j + 0.5 - n / 2) * pitch
                r = pitch * 0.384
                arch(g, x, 3.249, r, 0.32, -0.258, BRICK, INK, 0.862, 13)
                # Inset shutters and skewbacks below the blue engineering brick.
                g.wall(x, -0.128, 0.092, 2 * r, 3.162, INK)
                g.b(x, -0.221, 2.861, 2 * r, 0.249, 0.238, IRON)
                for a in (-1, 1):
                    g.b(x + a * (r + 0.178), -0.111, 0.063, 0.36, 0.283, 3.192, BRICK)
                    g.b(x + a * (r + 0.178), -0.166, 3.108, 0.527, 0.343, 0.173, SHADE)
                    pane(
                        g,
                        x + a * r * 0.473,
                        0.308,
                        r * 0.883,
                        2.31,
                        IRON,
                        GLASS,
                        2,
                        2,
                        -0.16,
                    )
                g.b(x, -0.253, 2.821, 0.534, 0.108, 0.055, LAMP)
            for z, d, h, m in (
                (5.512, 0.214, 0.172, BRICK),
                (5.739, 0.462, 0.103, SHADE),
                (6.365, 0.583, 0.812, BRICK),
                (7.177, 0.69, 0.134, ASH),
            ):
                g.b(0, -0.33, z, w + 0.113, d, h, m)
            for t in (0.901, 2.34):
                f.b(0, t * s, 6.553, w + 0.06, 0.096, 0.148, IRON)
        for i in range(round(w / 0.895)):
            f.b(-w / 2 + (i + 0.5) * 0.895, 0, 6.427, 0.234, 5.628, 0.133, SHADE)


def canal():
    # Regent's Canal road bridge. Keep the two footways clear between kerb and parapet.
    a, b = (-4199.69, 3483.31), (-4213.04, 3497.35)
    f = front(a, b, VIADUCT)
    width = dist(a, b)
    for s in (-1, 1):
        g = f.at(0, 7.712 * s, pi if s == 1 else 0)
        g.b(0, 0, 0.014, width, 0.387, 0.324, SHADE)
        g.b(0, 0, 0.327, width, 0.413, 0.073, TRIM)
        for x in (-1, 1):
            g.b(x * (width / 2 - 0.335), 0, 0.112, 0.699, 0.615, 1.172, ASH)
            g.b(x * (width / 2 - 0.335), 0, 1.261, 0.826, 0.726, 0.144, TRIM)
        for j in range(9):
            x = (j - 4) * 2
            g.b(x, 0, 0.443, 1.975, 0.169, 0.709, INK)
            g.b(x, -0.084, 0.462, 1.846, 0.048, 0.688, IRON)
            for z in (0.511, 1.044):
                g.b(x, -0.124, z, 1.793, 0.06, 0.052, SHADE)
            for t in (-0.875, 0.875):
                g.b(x + t, -0.124, 0.539, 0.049, 0.06, 0.526, SHADE)
            circ(g, x, -0.131, 0.781, 0.148, 0.022, GILT)
            g.b(x - 0.999, 0, 0.344, 0.115, 0.25, 0.882, LEAD)
        g.b(0, 0, 1.146, width, 0.278, 0.104, IRON)
        g.b(0, 0, 1.246, width, 0.236, 0.027, LEAD)
        for x in (-7.446, 7.446):
            g.b(x, -2.046, 0.083, 0.701, 0.647, 0.042, 105)
            for j in range(8):
                g.b(x, -2.278 + j * 0.064, 0.126, 0.534, 0.022, 0.018, 111)
    for x, y in (
        (-4038.6, 3251.2),
        (-4033.8, 3251.5),
        (-4030.1, 3254.3),
        (-4027.5, 3258.5),
        (-4024.8, 3267.46),
        (-4023.66, 3281.27),
        (-4013.28, 3277.65),
        (-4014.65, 3284.7),
        (-4255.64, 3530.67),
        (-4238.87, 3534.03),
        (-4270.66, 3545.86),
    ):
        for z, h, r, m in (
            (0.08, 0.126, 0.125, IRON),
            (0.206, 0.572, 0.083, IRON),
            (0.778, 0.076, 0.109, WHITE),
            (0.854, 0.146, 0.094, IRON),
            (1.0, 0.048, 0.109, LEAD),
        ):
            shaft(x, y, z, h, r, m, VIADUCT, 10)


def public_house():
    # The Camden Eye, at the corner of Kentish Town Road and Camden Road.
    a, b, c, d = (
        (-4009.88, 3292.44),
        (-4011.23, 3282.95),
        (-4006.10, 3280.28),
        (-3998.63, 3287.5),
    )
    key = 61564
    for j, (p, q) in enumerate(((a, b), (b, c), (c, d))):
        w = dist(p, q)
        g = front(p, q, key)
        face = j == 1
        if face:
            g = g.at(0, -0.775)
            w += 0.891
        elif j == 2:
            g = g.at(0, -0.498)
        course(g, 0, 0.068, w, 9.814, 0.052, BRICK)
        for z, h, dep, m in (
            (0.09, 3.119, 0.099, INK),
            (0.111, 0.193, 0.31, IRON),
            (0.909, 0.126, 0.31, INK),
            (3.13, 0.552, 0.283, INK),
            (3.694, 0.126, 0.429, IRON),
            (6.823, 3.023, 0.125, INK),
            (9.801, 0.146, 0.421, LEAD),
        ):
            course(g, 0, z, w, h, dep, m)
        n = 3 if face else 5
        pitch = (w - 0.19) / n
        for i in range(n):
            x = (i - (n - 1) * 0.5) * pitch
            if i == 1 and not face:
                door(g, x, 1.347, IRON)
            else:
                pane(g, x, 1.092, pitch - 0.172, 1.96, INK, 231, 4, 4, -0.142)
                course(g, x, 0.331, pitch - 0.203, 0.497, 0.149, INK)
            # Draw each common stile and its capital once.
            for s in ((-1, 1) if not i else (1,)):
                u = x + s * pitch / 2
                course(g, u, 0.162, 0.139, 3.042, 0.311, INK)
                course(g, u, 2.954, 0.179, 0.192, 0.354, BRONZE)
            if i % 2 == 0:
                basket(g.at(0, -0.234), x, 2.342, 0.714)
                for s in (-1, 1):
                    g.bar(
                        (x + s * 0.284, -0.524, 2.498), (x, -0.408, 3.047), 0.021, LEAD
                    )
                g.b(x, -0.364, 3.017, 0.384, 0.108, 0.062, LAMP)
        for s in (-1, 1):
            x = (w - 0.376) * s / 2
            course(g, x, 6.55, 0.256, 3.281, 0.233, INK)
            light(g.at(0, -0.231), x, 3.32)
        lettering(
            g,
            "THE CAMDEN EYE",
            0,
            -0.298,
            3.278,
            min(4.673, w * 0.811),
            0.346,
            RED if face else WHITE,
        )
        if face:
            for s in (-1, 1):
                g.bar(
                    (0, -0.307, 13.896), (s * (w / 2 + 0.288), -0.307, 9.79), 0.214, INK
                )
                g.bar(
                    (0, -0.342, 13.607),
                    (s * (w / 2 + 0.121), -0.342, 9.615),
                    0.083,
                    LEAD,
                )
                g.plate(
                    (0, -0.27, 13.87),
                    (s * (w / 2 + 0.236), -0.27, 9.856),
                    (s * (w / 2 + 0.236), 6.988, 9.856),
                    (0, 6.988, 13.87),
                    LEAD,
                )
                for i in range(1, 16):
                    y = i * 0.426
                    g.bar((0, y, 13.893), (s * (w / 2 + 0.243), y, 9.873), 0.031, SHADE)
            for y in (-0.223, 6.919):
                tri(
                    g.p(-w / 2, y, 9.76),
                    g.p(w / 2, y, 9.76),
                    g.p(0, y, 13.849),
                    INK,
                    key,
                )
            g.b(0, 3.372, 13.819, 0.193, 7.47, 0.112, BRONZE)
            g.b(1.819, 5.312, 10.3, 1.013, 0.841, 2.933, BRICK)
            g.b(1.819, 5.312, 13.233, 1.198, 0.982, 0.203, SHADE)
            circ(g, 0, -0.297, 11.411, 0.175, 0.061, WHITE)
            for s in (-1, 1):
                for i in range(16):

                    def eye(k):
                        return (
                            k / 8 - 1,
                            -0.296,
                            11.415 + s * 0.423 * sin(k * pi / 16),
                        )

                    g.bar(eye(i), eye(i + 1), 0.058, WHITE)
            for z in (4.621, 8.013):
                g.b(0, -0.274, z - 0.281, 2.103, 0.537, 1.994, INK)
                pane(g, 0, z, 1.883, 1.531, INK, SASH, 4, 4, -0.557)
                for s in (-1, 1):
                    h = g.at(s * 1.236, -0.335, s * 0.574)
                    h.b(0, 0, z - 0.287, 0.709, 0.198, 1.986, INK)
                    pane(h, 0, z, 0.677, 1.554, INK, SASH, 2, 4, -0.112)
                if z < 5:
                    arch(g, 0, 5.734, 0.651, 0.079, -0.721, BRONZE, SASH, 0.803)
                    for s in (-1, 1):
                        u = s * 2.349
                        g.plate(
                            (u, -0.116, 4.99),
                            (u + 0.281, -0.116, 5.497),
                            (u, -0.116, 6.01),
                            (u - 0.281, -0.116, 5.497),
                            INK,
                        )
            continue
        for x in (-w * 0.239, w * 0.214):
            for z in (4.577, 7.548):
                pane(g, x, z, 2.087, 1.698, INK, SASH, 4, 4, -0.149)
                course(g, x, z - 0.119, 2.33, 0.137, 0.327, IRON)
                course(g, x, z + 1.663, 2.244, 0.114, 0.271, BRONZE)
        g.b(0, -0.731, 5.82, 0.083, 1.482, 0.091, IRON)
        for s in (-1, 1):
            h = g.at(0, -1.062, s * pi / 2)
            board(h, 0, 4.591, 0.883, 1.17, -0.04, INK, "EYE", GILT, 0.217)


def wharf():
    """1–7 Chalk Farm Road. Use the wall jogs, then divide at the shop scale."""
    a, b, c, d, e, f = (
        (-4229.95, 3532.78),
        (-4223.27, 3524.94),
        (-4223.03, 3525.13),
        (-4213.03, 3514.06),
        (-4213.29, 3513.81),
        (-4206.76, 3506.4),
    )
    for j, (p, q, n, start) in enumerate(((a, b, 2, 0), (c, d, 3, 2), (e, f, 2, 5))):
        w = dist(p, q)
        f0 = front(p, q, 61565)
        for i in range(n):
            index = start + i
            pitch = w / n
            h = f0.at(((i + 0.5) / n - 0.5) * w, 0)
            parapet = (11.337, 11.337, 11.089, 11.26, 11.197, 11.082, 11.082)[index]
            brick = (BRICK, BRICK, ASH, BRICK, TRIM, BRICK, BRICK)[index]
            ink = (IRON, IRON, BLUE, INK, BRONZE, GREEN, WINE)[index]
            course(h, 0, 0.118, pitch, parapet - 0.118, 0.091, brick)
            h.b(0, 0.201, 10.941, pitch, 0.558, parapet - 10.941, brick)
            for z, depth in (
                (3.979, 0.302),
                (7.16, 0.124),
                (parapet - 0.389, 0.168),
                (parapet, 0.297),
            ):
                course(h, 0, z, pitch, 0.129, depth, TRIM if index >= 2 else BRICK)
            for s in (-1, 1):
                u = s * pitch * 0.242
                for k, z in enumerate((4.484, 7.676)):
                    height = 2.255 - 0.278 * k
                    width = 1.644 if index < 2 else 1.277
                    pane(
                        h,
                        u,
                        z,
                        width,
                        height,
                        WHITE if index >= 2 else INK,
                        SASH,
                        2 if index >= 2 else 1,
                        4 if index in (2, 3, 5) else 2,
                        -0.164,
                    )
                    course(h, u, z - 0.129, width + 0.296, 0.133, 0.332, ASH)
                    for t in (-1, 1):
                        course(
                            h,
                            u + t * (width / 2 + 0.083),
                            z,
                            0.127,
                            height,
                            0.247,
                            brick,
                        )
                    course(
                        h,
                        u,
                        z + height,
                        width + 0.301,
                        0.226,
                        0.275,
                        BRICK if index != 3 else ASH,
                    )
                    if index in (2, 4, 6):
                        course(
                            h, u, z + height + 0.219, width + 0.501, 0.081, 0.328, TRIM
                        )
                        h.b(u, -0.27, z + height, 0.179, 0.147, 0.218, TRIM)
                    if index < 2:
                        for t in range(9):
                            h.b(u + (t - 4) * 0.2, -0.281, z, 0.027, 0.04, 0.664, IRON)
                        h.b(u, -0.302, z + 0.646, width, 0.058, 0.052, IRON)
            for s in (-1, 1):
                course(h, s * (pitch / 2 - 0.094), 0.131, 0.182, 3.731, 0.299, brick)
            # Set the door off centre. Leave unverified tenants unnamed.
            course(h, 0, 0.122, pitch - 0.312, 3.721, 0.143, ink)
            sign = 1 if index % 3 else -1
            door(h, sign * (pitch / 2 - 0.871), 1.128, ink, -0.245, 2.73)
            x = -sign * 0.592
            width = pitch - 1.898
            pane(
                h.at(0, 0, index=21 + index),
                x,
                0.653,
                width,
                2.37,
                ink,
                231,
                2 + (index % 2),
                1,
                -0.188,
            )
            h.b(x, -0.332, 0.528, width + 0.102, 0.283, 0.123, ink)
            h.b(x, -0.318, 2.557, width, 0.134, 0.081, ink)
            h.b(x, -0.324, 2.933, width - 0.128, 0.134, 0.034, LAMP)
            board(h, 0, 3.147, pitch - 0.312, 0.668, -0.309, ink, "", BRONZE, 0.312)
            # Brass-framed fanlights and turned end stops make the unlettered fascias read at eye level.
            for side in (-1, 1):
                u = side * (pitch / 2 - 0.466)
                circ(h, u, -0.379, 3.482, 0.089, 0.027, GILT, BRONZE, 14)
                h.b(u, -0.395, 3.499, 0.037, 0.046, 0.187, BRONZE)
            for jn in range(5 + index % 3):
                u = x + width * ((jn + 0.5) / (5 + index % 3) - 0.5)
                h.b(u, -0.28, 2.557, 0.026, 0.078, 0.424, BRONZE)
            if index in (0, 2, 4, 6):
                u = sign * (pitch / 2 - 0.426)
                h.b(u, -0.749, 3.288, 0.093, 1.127, 0.088, BRONZE)
                for direction in (-1, 1):
                    bracket = h.at(u, -1.032, direction * pi / 2)
                    board(bracket, 0, 2.527, 0.591, 0.737, -0.051, ink, "", GILT, 0)
                    circ(bracket, 0, -0.112, 2.921, 0.153, 0.023, TRIM)
                    for s in (-1, 1):
                        bracket.bar(
                            (0, -0.111, 2.809), (s * 0.132, -0.111, 2.996), 0.031, GILT
                        )
            if index not in (0, 1, 4):
                # Sloped canvas and a separate deep valance above the displays.
                aw = pitch * 0.43
                h.plate(
                    (-aw, -0.341, 3.146),
                    (aw, -0.341, 3.146),
                    (aw, -1.324, 2.749),
                    (-aw, -1.324, 2.749),
                    ink,
                )
                h.b(0, -1.324, 2.588, aw * 2, 0.027, 0.168, ink)
                h.b(0, -1.342, 2.612, aw * 2, 0.025, 0.029, WHITE)
                for s in (-1, 1):
                    h.bar((s * aw, -0.29, 2.416), (s * aw, -1.336, 2.748), 0.042, LEAD)
            else:
                for s in (-1, 1):
                    light(h.at(0, -0.158), s * (pitch / 2 - 0.219), 2.789)
            for u in (-0.33, 0, 0.33):
                h.b(u * pitch, -0.441, 3.89, 0.34, 0.127, 0.064, IRON)
        # Enclosed roof terrace on the retained range.
        if j:
            for u in range(n * 4 + 1):
                f0.b(w * (u / (n * 4) - 0.5), 0.728, 11.006, 0.045, 0.049, 0.973, IRON)
            for z in (11.576, 11.937):
                f0.b(0, 0.728, z, w, 0.071, 0.048, IRON)
            for u in range(n):
                basket(f0.at((u + 0.5 - n / 2) * w / n, 1.453), 0, 11.023, 2.713)
    # Glazing on the short entrance return.
    p = (-4225.64, 3536.65)
    h = front(p, a, 61565)
    for z in (0.197, 4.238, 7.493):
        pane(h, 0, z, 4.923, 2.641, INK, GLASS, 4, 2, -0.103)
        course(h, 0, z + 2.65, 5.106, 0.211, 0.241, BRICK)
    board(h, 0, 3.167, 5.541, 0.803, -0.246, IRON, "HAWLEY WHARF", WHITE, 0.318)
    for s in (-1, 1):
        course(h, s * 2.703, 0.063, 0.287, 10.998, 0.218, BRICK)
    # Narrow lead roof and yard-facing rooflights above Market Hall.
    g = front((-4225.03, 3498.44), (-4248.41, 3521.84), MALL)
    g.b(0, 0.374, 12.752, 33.092, 0.748, 0.456, BRICK)
    g.b(0, 0.368, 13.2, 33.128, 0.794, 0.093, SHADE)
    for j in range(7):
        h = g.at(4.51 * (j - 3), 3.663)
        for s in (-1, 1):
            h.plate(
                (-2.181, 0, 13.863),
                (2.181, 0, 13.863),
                (2.181, s * 2.299, 12.847),
                (-2.181, s * 2.299, 12.847),
                LEAD if j in (0, 6) else SASH,
            )
            for k in range(-2, 3):
                h.bar(
                    (k * 1.091, 0, 13.864), (k * 1.091, s * 2.299, 12.843), 0.081, INK
                )
            h.b(0, s * 2.307, 12.811, 4.512, 0.167, 0.151, LEAD)
            tri(
                h.p(s * 2.181, -2.296, 12.801),
                h.p(s * 2.181, 2.296, 12.801),
                h.p(s * 2.181, 0, 13.861),
                BRICK,
                h.k,
            )
        h.b(0, 0, 13.82, 4.491, 0.118, 0.128, LEAD)
