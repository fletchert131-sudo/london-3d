"""The St George Wharf drum and the two related One Nine Elms towers."""

from math import atan2, cos, hypot, pi, sin, tau

from bridges import tube
from brockwell import bench
from chelsea import plane
from fulham import Frame
from mesh import cap, tri

EXCLUDE = {184057015, 1052491830, 1052491831, 1485918439}
WHARF = Frame(-3018.79, -2771.49, 0, 57000)
ELMS = Frame(-2987, -2838.93, 0.663, 57100)
CAMERAS = [
    ("The Vauxhall skyline", (-2749, -2494, 116), (-2995, -2823, 83), 35),
    ("St George Wharf", (-3115, -2677, 4.38), (-3019, -2773, 71), 65),
    ("The turbine crown", (-2979, -2753, 168), (-3015, -2773, 167.4), 46),
    ELMS.view("River Park Tower", (81, 56, 135), (3, -18, 149), 64),
    ELMS.view("One Nine Elms", (-7.37, 10.37, 1.83), (-9.93, -5.08, 6.28), 61),
]
WHITE, TRIM, STONE, BRASS, INK, METAL, CHROME = 222, 203, 171, 208, 178, 204, 206
GLASS, MIRROR, LOBBY, LIGHT, RED = 207, 191, 201, 193, 219


def edge(f, a, b, key=0):
    x, y = a
    u, v = b
    return f.at((x + u) / 2, (y + v) / 2, atan2(v - y, u - x), key), hypot(u - x, v - y)


def edges(f, pts):
    for j, p in enumerate(pts):
        yield j, *edge(f, p, pts[(j + 1) % len(pts)], j)


def roof(f, pts, z, m=204):
    cap([[f.p(x, y, z) for x, y in pts]], m, f.k)


def polar(a, r):
    return r * cos(a), r * sin(a)


def circle(count, r):
    return [polar(i * tau / count, r) for i in range(count)]


def crown():
    # The stepped circular penthouse terraces, then the visible turbine cage.
    f = WHARF.at(0, 0, 0, 12)
    for z, h, r, n, layers in [(152.9, 164.03, 13.523, 64, 3), (164.03, 170.42, 10.711, 52, 2)]:
        pts = circle(n, r)
        roof(f, pts, h)
        for j, g, w in edges(f, pts):
            g.wall(0, 0, z, w, h - z, GLASS)
            g.b(-w * 0.5, -0.074, z, 0.111, 0.203, h - z, CHROME)
            for k in range(layers + 1):
                level = z + (h - z) * k / layers
                g.b(0, -0.076, level - 0.132, w + 0.034, 0.336, 0.204, 227)
                if k < layers:
                    g.wall(0, -0.033, level + 0.064, w, 0.302, INK)
                    g.wall(0, -0.041, level + 0.337, w, 0.052, LIGHT if j % 3 == 0 else METAL)
            if j % 3 == 0:
                g.b(0, -0.146, h, 0.046, 0.078, 1.034, 227)
            g.b(0, -0.159, h + 0.976, w + 0.053, 0.062, 0.059, 227)
    tube(f, 0, 0, 170.313, 6.187, 1.968, 204, 48)
    tube(f, 0, 0, 172.287, 4.39, 0.694, 227, 40)
    tube(f, 0, 0, 172.939, 0.273, 7.954, 227, 16)
    for j in range(8):
        x, y = polar(j * pi * 0.25, 5.681)
        tube(f, x, y, 170.429, 0.18, 10.441, 227, 8)
        tube(f, x, y, 180.85, 0.15, 0.15, RED if j % 2 == 0 else 204, 8)
        f.bar((x, y, 170.78), (0.623 * x, 0.623 * y, 173.29), 0.149, CHROME)
    for j, g, w in edges(f, circle(48, 5.68)):
        for k in range(7):
            g.b(0, 0, 172.733 + 1.327 * k, w + 0.037, 0.127, 0.104, CHROME)
    for j in range(3):
        for k in range(23):
            a, b = tau * j / 3 + k * 0.095, tau * j / 3 + (k + 1) * 0.095
            z = 173.047 + k * 0.323
            f.plate(
                (*polar(a, 1.724), z),
                (*polar(a + 0.191, 3.142), z),
                (*polar(b + 0.191, 3.142), z + 0.323),
                (*polar(b, 1.724), z + 0.323),
                227,
            )
        for z, angle in ((173.1, tau * j / 3), (180.43, tau * j / 3 + 2.174)):
            f.bar((0, 0, z), (*polar(angle, 2.987), z), 0.106, 227)


def wheel():
    # Five projecting sky-gardens, each stepping back into a curved bank of windows.
    pts = []
    for k in range(5):
        a = 0.194 + k * tau / 5
        for j in range(17):
            r = 18.436 - 1.932 * (j / 16) ** 0.83
            pts.append(polar(a + j * tau / 80, r))
    f = WHARF
    roof(f, pts, 152.913)
    for j, g, w in edges(f, pts):
        bay = j % 17
        g.wall(0, 0, 8.72, w, 144.176, GLASS if bay not in (2, 9, 15) else MIRROR)
        g.wall(0, -0.014, 0.166, w, 8.573, LOBBY)
        g.b(-w * 0.5, -0.058, 0.172, 0.123, 0.162, 152.79, 227)
        if bay in (0, 5, 10, 16):
            g.b(-w * 0.5, -0.131, 8.49, 0.252, 0.266, 144.892, TRIM)
        if bay == 0:
            g.b(-w * 0.5, -0.243, 8.44, 0.296, 0.28, 146.812, 206)
            g.wall(-w * 0.5, -0.392, 8.46, 0.047, 146.679, LIGHT)
        if bay == 16:
            g.b(0, -0.062, 8.706, 0.103, 0.14, 144.18, 204)
        else:
            g.wall(0, -0.069, 8.743, 0.052, 144.09, 204)
        for level in range(43):
            z = 8.735 + level * (152.863 - 8.735) / 43
            g.wall(0, -0.021, z, w, 0.468, 204)
            g.wall(0, -0.042, z + 0.432, w, 0.084, 227)
            g.wall(0, -0.032, z + 0.911, w, 0.047, 204)
            if bay >= 13:
                g.b(0, -0.153, z, w + 0.068, 0.38, 0.153, TRIM)
            if bay in (0, 1, 2, 3):
                g.wall(0, -0.119, z + 0.115, w, 0.053, 227)
        for z, t in [(0.204, 0.217), (3.536, 0.11), (4.31, 0.339), (8.411, 0.363), (152.704, 0.264)]:
            g.b(0, -0.083, z, w + 0.066, 0.248, t, 204 if z == 4.31 else 227)
        if bay % 4 == 0:
            g.b(0, -0.127, 152.907, 0.076, 0.066, 1.411, CHROME)
        g.b(0, -0.124, 154.218, w + 0.075, 0.058, 0.083, 227)
        if bay in (2, 6, 12):
            tube(g, 0, -0.093, 0.174, 0.228, 8.467, TRIM, 12)
            tube(g, 0, -0.093, 8.432, 0.291, 0.127, LIGHT, 12)
    crown()


def doors(f, text, w, metal, depth=4.17):
    # Drum entrance, finned canopy soffit, lighting strips and framing.
    f.b(0, -depth * 0.476, 3.852, w, depth, 0.298, metal)
    f.b(0, -depth + 0.128, 4.059, w + 0.143, 0.261, 0.719, INK)
    f.b(0, -depth + 0.057, 4.733, w + 0.219, 0.201, 0.093, metal)
    f.sign(text, 0, -depth - 0.056, 4.253, w * 0.814, 0.328, TRIM, 0.094)
    for j in range(29):
        x = w * (j / 30 - 0.467)
        f.b(x, -depth * 0.469, 3.772, 0.081, depth * 0.924, 0.085, LIGHT if j % 7 == 0 else metal)
    for x in (-w * 0.39, w * 0.39):
        tube(f, x, -0.645, 0.145, 0.314, 3.772, metal, 16)
        tube(f, x, -0.645, 0.169, 0.383, 0.153, INK, 16)
        g = f.at(x, -1.029)
        g.b(0, 0, 0.581, 0.591, 0.081, 1.267, INK)
        g.wall(0, -0.061, 1.427, 0.352, 0.223, 193)
        for j in range(4):
            g.wall(0, -0.067, 0.776 + j * 0.145, 0.333 - 0.042 * j, 0.026, 227)
    tube(f, 0, -0.41, 0.172, 1.535, 3.477, 191, 24)
    for j, g, d in edges(f, [(x, y - 0.41) for x, y in circle(24, 1.553)]):
        g.b(-d / 2, -0.027, 0.179, 0.039, 0.048, 3.484, metal)
        for z in (0.298, 1.141, 3.47):
            g.b(0, -0.053, z, d + 0.037, 0.092, 0.059, metal)
    for z, h, m in ((0.171, 0.117, 204), (3.53, 0.181, metal), (3.729, 0.052, LIGHT)):
        tube(f, 0, -0.41, z, 1.61, h, m, 24)
    for s in (-1, 1):
        f.b(s * 2.301, -0.139, 0.201, 1.221, 0.186, 3.337, MIRROR)
        f.b(s * 1.884, -0.284, 0.911, 0.054, 0.079, 0.887, CHROME)
        for j in (-1, 1):
            f.b(s * 2.301 + j * 0.61, -0.176, 0.223, 0.069, 0.123, 3.457, metal)
    for j in range(3):
        f.b(0, -depth - 1.212 - j * 0.531, 0.199, w * 0.81, 0.061, 0.023, metal)


def beds(f, w, d, z=0):
    f.b(0, 0, z + 0.135, w, d, 0.271, 171)
    f.b(0, 0, z + 0.378, w - 0.35, d - 0.35, 0.171, 48)
    for s in (-1, 1):
        f.b(0, s * (d * 0.5 - 0.32), z + 0.337, w - 0.482, 0.29, 0.399, 48)
        for j in range(15):
            x = (j - 7) * w * 0.059
            tube(f, x, s * (d * 0.5 - 0.32), z + 0.655, 0.194, 0.114 + 0.071 * cos(j), 48, 7)
    for j in range(int(w * d * 3)):
        x = 0.437 * (w - 0.63) * sin(1.873 * j)
        y = 0.429 * (d - 1.022) * cos(1.741 * j)
        for k in range(6):
            t = 2.39 * k + j
            u = x + 0.198 * cos(t)
            v = y + 0.191 * sin(t)
            tri(
                f.p(x - 0.061, y, z + 0.529),
                f.p(x + 0.061, y, z + 0.529),
                f.p(u, v, z + 0.844 + 0.19 * cos(j + k)),
                49 if k % 2 == 0 else 42,
                f.k,
            )


def wharf_walk():
    f = WHARF.at(0, 0, 0, 91)
    # Entrance on the Nine Elms Lane approach.
    f.flat(4.19, -20.04, 0.176, 35.21, 9.136, 105)
    doors(f.at(0.288, -17.984), "ONE ST GEORGE WHARF", 9.91, 206, 4.32)
    for s in (-1, 1):
        beds(f.at(10.135 * s, -20.93, pi * 0.5), 7.28, 4.512)
        for j in range(5):
            tube(f, s * 6.397, -24.327 + 1.133 * j, 0.113, 0.094, 0.897, 204)
            tube(f, s * 6.397, -24.327 + 1.133 * j, 0.935, 0.1, 0.05, LIGHT)
    # The approach curls around a planted island. One bench sits on the
    # island and the other two face the path from outside the service loop.
    for x, y, width, depth, facing in [
        (23.817, -12.37, 8.731, 4.43, 1),
        (26.79, 0, 6.78, 4.02, 1),
        (19.04, 12.16, 7.312, 4.21, -1),
    ]:
        beds(f.at(x, y), width, depth)
        bench(f.at(x, y + facing * (depth / 2 + 0.69), pi if facing > 0 else 0))
    for i, (x, y) in enumerate([(19.43, 13.41), (26.79, -0.63), (24.7, -12.5), (-19, -19), (-23, -10)]):
        plane(*f.p(x, y, 0)[:2], 57092 + i, 0.88)
    # Mapped path on the river wall, with projecting lamp standards and steel rails.
    path = [
        (-3071.65, -2788.3),
        (-3048.85, -2775.3),
        (-3048.7, -2769.33),
        (-3005.25, -2740.42),
        (-2985.73, -2724.22),
    ]
    for i, a in enumerate(path[:-1]):
        b = path[i + 1]
        g, w = edge(Frame(0, 0, 0, 57098), a, b)
        g.flat(0, 0, 0.179, w + 0.349, 3.211, 105)
        g.b(0, 1.676, -5.723, w + 0.519, 0.444, 6.189, 172)
        for z in (0.697, 1.109, 1.363):
            g.b(0, 1.61, z, w + 0.34, 0.067, 0.064, 227)
        n = max(1, round(w / 2.176))
        for j in range(n):
            x = (j / n - 0.5) * w
            g.b(x, 1.6, 0.166, 0.097, 0.097, 1.255, 204)
            if j % 5 == 2:
                g.b(x, 1.58, 0.148, 0.421, 0.422, 1.194, 171)
                tube(g, x, 1.577, 1.254, 0.099, 2.278, 204)
                g.b(x, 1.578, 3.374, 0.387, 0.38, 0.613, LIGHT)
                for z in (3.323, 3.955):
                    g.b(x, 1.578, z, 0.462, 0.45, 0.094, INK)
                for s in (-1, 1):
                    g.b(x + s * 0.194, 1.398, 3.391, 0.042, 0.041, 0.611, INK)
            if j % 9 == 6:
                bench(g.at(x, -1.936, pi))


# One Nine Elms is set out in the rotated frame of the stepped, western party wall.
# Polygons wind counter-clockwise. Their shorter ends show the giant white frames.
CITY = [
    ([(0, -15.52), (23.56, -15.52), (15.24, -0.04), (0, 0)], 180.45, 3),
    ([(-5.15, -28.53), (31.42, -28.53), (24.65, -15.83), (23.56, -15.52), (-5.15, -15.52)], 199.4, 6),
    (
        [
            (-7.84, -40.87),
            (27.59, -40.95),
            (22.27, -29.78),
            (31.92, -29.56),
            (31.42, -28.53),
            (-7.84, -28.53),
        ],
        169.1,
        2,
    ),
]
RIVER = [
    ([(-45.22, 3.71), (-12.79, 3.71), (-12.64, 17.73), (-45.407, 17.73)], 132.4, 3),
    ([(-45.407, 17.73), (-12.64, 17.73), (-12.56, 35.87), (-19.86, 30.23), (-45.50, 29.92)], 155.6, 4),
    ([(-45.5, 29.92), (-19.86, 30.23), (-24.98, 41.05), (-28.38, 39.57)], 94.5, 3),
]
BASE = [
    (-45.22, 3.71),
    (-44.43, -23),
    (-49.83, -22.64),
    (-49.46, -44.34),
    (-15.86, -40.26),
    (-16.03, -21.58),
    (-19.57, -21.6),
    (-19.65, -12.88),
    (-16.11, -12.86),
    (-16.58, 3.71),
]


def finwall(g, w, z, top, step, multiple, flank, main):
    # Limestone ribs and narrow bronze fins stand proud of the continuous glass.
    n = max(1, round(w / 1.486))
    pitch = w / n
    g.wall(0, 0, z, w, top - z, GLASS)
    for i in range(n + 1):
        x = (i / n - 0.5) * w
        heavy = i in (0, n)
        if heavy:
            g.b(x, -0.127, z, 0.513, 0.538, top - z, WHITE)
        elif flank and i % 2 == 0:
            g.b(x, -0.17, z, 0.358, 0.523, top - z, STONE)
            g.b(x - 0.144, -0.42, z, 0.086, 0.112, top - z, TRIM)
        else:
            g.b(x, -0.069, z, 0.103, 0.184, top - z, 204)
            g.b(x, -0.169, z, 0.087, 0.064, top - z, 208 if not flank else 227)
        if i < n:
            g.wall(x + pitch / 2, -0.024, z, 0.044, top - z, 204)
            if z < 6:
                g.wall(x + pitch / 2, -0.062, 0.317, pitch - 0.148, 4.691, MIRROR)
    levels = round((top - 5.74) / step)
    for j in range(levels):
        level = 5.74 + j * step
        if not z - 0.03 <= level < top - 0.493:
            continue
        g.wall(0, -0.044, level, w, 0.309, 204)
        g.wall(0, -0.038, level + 0.993, w, 0.057, 178)
        if j % multiple == 0 or j == 0:
            g.b(0, -0.224, level - 0.19, w + 0.177, 0.573, 0.467 if not flank else 0.319, WHITE)
            g.wall(0, -0.523, level - 0.098, w, 0.048, TRIM)
        elif flank:
            g.b(0, -0.108, level - 0.087, w, 0.251, 0.187, 203)
        for k in range(1, n, 3):
            if (j * 11 + k * 7 + g.k) % 17 == 0:
                x = k * pitch - w / 2 + 0.262 * pitch
                g.plate(
                    (x - 0.44, -0.257, level + 1.065),
                    (x + 0.44, -0.257, level + 1.065),
                    (x + 0.44, -0.085, level + 2.868),
                    (x - 0.44, -0.085, level + 2.868),
                    191,
                )
                g.b(x, -0.266, level + 1.063, 0.925, 0.058, 0.062, 204)
    g.b(0, -0.194, top - 0.536, w + 0.234, 0.475, 0.536, TRIM)
    if main:
        g.wall(0, -0.081, top - 5.091, w, 4.544, 178)
        for j in range(n * 3):
            g.b((j + 0.5) * pitch / 3 - w / 2, -0.143, top - 5.046, 0.059, 0.168, 4.516, 204)
    else:
        g.b(0, -0.106, top + 1.093, w, 0.053, 0.046, CHROME)
        for j in range(n + 1):
            g.b(j * pitch - w / 2, -0.107, top, 0.047, 0.062, 1.147, 227)


def suites(groups, base, step):
    for i, (pts, h, span) in enumerate(groups):
        f = ELMS.at(0, 0, 0, base + i * 13)
        roof(f, pts, h - (0.94 if i == 1 else 0))
        for j, g, w in edges(f, pts):
            # The common interior walls start above the lower neighbour's terrace.
            z = 0.161
            if j == 0:
                if groups is CITY:
                    if i == 0:
                        z = CITY[1][1]
                    if i == 1:
                        z = CITY[2][1]
                elif i > 0:
                    z = RIVER[i - 1][1]
                else:
                    z = 20.76
            if j == len(pts) - 2:
                if groups is CITY and i > 0:
                    z = CITY[i - 1][1]
                if groups is RIVER and i == 0:
                    z = RIVER[1][1]
                if groups is RIVER and i == 1:
                    z = RIVER[2][1]
            if z < h - 0.5:
                finwall(g, w, z, h, step, span, w > 20, i == 1)
            if z > 0.2:
                g.wall(0, 0.017, 0.152, w, min(z, h) - 0.152, GLASS)
            if i == 1 and j % 2 == 0:
                tube(g, 0, 0, h - 0.072, 0.124, 0.072, RED, 8)
        x = sum(p[0] for p in pts) / len(pts)
        y = sum(p[1] for p in pts) / len(pts)
        if i == 1:
            h -= 0.94
            for k in (-1, 1):
                g = f.at(x + 3.418 * k, y, 0, 7)
                g.b(0, 0, h, 5.366, 4.176, 0.594, 204)
                for a in range(11):
                    g.b(0, (a - 5) * 0.36, h + 0.577, 5.31, 0.118, 0.197, 227)
                for a in (-1, 1):
                    tube(g, 1.227 * a, 0, h + 0.783, 0.889, 0.059, INK, 20)
                    tube(g, 1.227 * a, 0, h + 0.835, 0.234, 0.083, 206, 12)
        else:
            beds(f.at(x, y), 5.109, 1.537, h - 0.135)


def podium():
    # The low triangular corner on Nine Elms Lane is a separate five-storey wing.
    apron = [(-45.5, 29.92), (-28.38, 39.57), (-45.71, 39.99)]
    wing = ELMS.at(0, 0, 0, 87)
    roof(wing, apron, 20.76)
    for j, g, w in edges(wing, apron):
        if j:
            finwall(g, w, 0.155, 20.76, 3.733, 2, False, False)
    # Narrow returns exposed where the tower blades meet at staggered corners.
    for k, (a, b, h) in enumerate(
        [
            ((0, -15.52), (-5.15, -15.52), 180.45),
            ((-5.15, -28.53), (-7.84, -28.53), 169.1),
            ((-16.58, 3.71), (-12.79, 3.71), 20.76),
        ]
    ):
        g, w = edge(ELMS, a, b, 82 + k)
        finwall(g, w, 0.161, h, 3.438, 4, False, False)

    f = ELMS.at(0, 0, 0, 91)
    roof(f, BASE, 20.76)
    for j, g, w in edges(f, BASE):
        g.wall(0, 0, 0.148, w, 20.625, GLASS)
        g.b(0, -0.138, 12.526, w, 0.396, 6.031, STONE)
        for z in (4.826, 8.56, 12.366, 18.601):
            g.b(0, -0.144, z, w, 0.477, 0.186, BRASS)
        n = max(1, round(w / 2.16))
        for k in range(n):
            x = (k + 0.5) * w / n - w / 2
            g.b(x, -0.196, 0.164, 0.163, 0.367, 12.28, BRASS)
            g.b(x, -0.207, 12.462, 0.078, 0.533, 6.123, WHITE)
            for r in range(4):
                u = x + (r - 1.5) * w / (4 * n)
                g.b(u, -0.175, 18.696, 0.116, 0.542, 2.271, WHITE)
                g.b(u, -0.092, 4.959, 0.065, 0.24, 7.431, BRASS)
    for i in range(5):
        f.b(-34, -13 + i * 3.08, 20.762, 13.7, 2.81, 0.923, 204)
        for j in range(24):
            f.b(-39.91 + j * 0.522, -13 + i * 3.08, 21.571, 0.151, 2.96, 0.253, TRIM)


def link():
    f = ELMS.at(-8.2, -6.812, 0, 108)
    f.b(0, 0, 5.653, 16.792, 4.734, 4.358, MIRROR)
    for s in (-1, 1):
        g = f.at(0, -s * 2.416, 0 if s == 1 else pi)
        for j in range(79):
            x = (j - 39) * 0.206
            g.b(x, 0, 5.724, 0.037, 0.128, 4.097, CHROME if j % 6 else 204)
        for z in (5.563, 9.893):
            g.b(0, 0, z, 16.586, 0.314, 0.199, BRASS)
    for j in range(24):
        f.b((j - 11.5) * 0.692, 0, 5.482, 0.648, 4.814, 0.17, TRIM)
    for s in (-1, 1):
        f.b(0, s * 1.746, 5.452, 16.517, 0.087, 0.067, LIGHT)
    doors(ELMS.at(-12.771, 10.478, pi / 2, 110), "PARK HYATT", 10.221, BRASS)
    doors(ELMS.at(-0.004, -7.5, -pi / 2, 111), "RIVER PARK TOWER", 12.631, 204, 3.94)


def plaza():
    f = ELMS.at(0, 0, 0, 116)
    # Continuous paving around the bridge. The north-east corner follows
    # the diagonal kerb where the western and eastern approaches meet.
    paving = [
        (-15.83, -21.755),
        (-15.44, -21.755),
        (-15.44, -35.45),
        (-8.56, -35.45),
        (-8.56, -21.755),
        (1.21, -21.755),
        (1.21, -0.422),
        (4.635, -0.422),
        (4.635, 18.9),
        (2.398, 21.948),
        (-12.335, 21.948),
        (-12.335, 16.955),
        (-15.83, 16.955),
    ]
    roof(f, paving, 0.192, 105)
    for i, (x, y) in enumerate(
        [(-5.39, 4.81), (-4.927, 12.311), (-9.261, -17.183), (-10.337, -26.43), (-7.192, 18.91)]
    ):
        tube(f, x, y, 0.21, 1.33, 0.483, 171, 20)
        tube(f, x, y, 0.678, 1.17, 0.164, 48, 20)
        plane(*f.p(x, y, 0)[:2], 57231 + i, 0.657 + 0.056 * i)
        bench(f.at(x + 1.63, y, -pi / 2))
    for s in (-1, 1):
        for i in range(11):
            x, y = -6.4 + s * 4.49, 12.688 - 2.363 * i
            if abs(y - 9.838) < 5.28 or y < 0 and s == 1:
                continue
            tube(f, x, y, 0.143, 0.093, 0.91, 204)
            tube(f, x, y, 1.034, 0.096, 0.064, LIGHT)


def run():
    wheel()
    wharf_walk()
    suites(CITY, 0, 3.438)
    suites(RIVER, 45, 3.528)
    podium()
    link()
    plaza()
