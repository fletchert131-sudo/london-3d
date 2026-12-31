"""The Astoria at Stockwell Road and the cinema and library on Brixton Oval.

Each front elevation runs left to right. Roof dimensions and references
are in Tests/Brixton.md. No ground surface changes outside the plots.
"""

from math import atan2, cos, pi, sin

from bank_forms import Frame
from lettering import letters
from mesh import tri
from pancras import adjacent, band, camera, course, disk, front, panel, prism, ribbon
from shapely.geometry import Polygon
from shapely.ops import unary_union

EXCLUDE = {30104578, 529615937, 300983649, 300983651, 300983656}
ACADEMY = Frame(-2111.4, -4981.4, atan2(2.8, 16.8), key=54000)
RITZY = Frame(-2124.7, -5414.1, atan2(-11.7, 3.1), key=54100)
TATE = Frame(-2120.1, -5433.8, atan2(-27.7, 7), key=54200)
CAMERAS = [
    camera(ACADEMY, "Brixton Academy", (0, -20.4, 2.5), (0, -1, 7.6), 53),
    camera(ACADEMY, "Stockwell Road", (-17.1, -9.3, 4.5), (-6.5, 2, 6.8), 58),
    camera(ACADEMY, "Astoria entrance", (4.2, -13.8, 1.75), (0, -4.4, 4.85), 63),
    camera(RITZY, "The Ritzy", (1.6, -16, 2.35), (6, 0, 5.95), 54),
    camera(RITZY, "Electric Palace", (-6, -7, 6.3), (3.8, 0, 8.85), 44),
    camera(TATE, "Tate Library", (30, -9.6, 2.18), (16.3, 0, 6.1), 52),
    camera(RITZY, "Brixton Oval", (51, -34, 29), (23, 7, 6), 48),
]
HALL = [(-23.37, 36.58), (13.84, 10.55), (49.83, 80.45), (1.74, 85.34)]
WING = [(-29.79, 24.12), (-8.51, 0.17), (8.51, 0.20), HALL[1], HALL[0]]
CINEMA = [(0, 0), (12.08, 0), (12.61, 40.96), (-1.74, 40.75), (-2.06, 7.73), (-1.67, 1.75), (-1.28, 0.93)]
EXTENSION = [(12.09, 2.92), (20.13, 2.86), (20.47, 44.15), (12.69, 44.3)]
LIBRARY = [(0, 0), (28.56, 0), (28.8, 44.98), (-0.1, 44.77)]


def outline(f, p):
    return Polygon([f.p(*q)[:2] for q in p])


CLEARANCE = unary_union(
    [
        outline(ACADEMY, [*WING[:2], (0, -6.45), *WING[2:4], *HALL[2:], HALL[0]]),
        outline(RITZY, CINEMA),
        outline(RITZY, EXTENSION),
        outline(TATE, LIBRARY),
    ]
)
BRICK, RED, STOCK, CREAM, WHITE, LIME, SHADOW = 174, 158, 139, 171, 172, 114, 173
SLATE, IRON, LEAD, COPPER, STEEL, GOLD = 122, 124, 175, 181, 232, 119
GLASS, TINT, SHOP, WARM, DARK = 121, 191, 237, 165, 179
LAMP, GLOBE, NEON, CRIMSON, WINE, NAVY, ENAMEL = 128, 123, 219, 129, 184, 133, 152


def label(f, text, x, y, z, w, h, m=LAMP, weight=0.1, serif=False):
    letters(f.child(x, y, pi / 2), text, 0, 0, z, w, h, m, weight=weight, serif=serif)


def crown(f, x, y, z, w, d, m):
    for i, (rise, depth, h) in enumerate(
        [(0, d * 0.66, 0.12), (0.12, d * 0.78, 0.064), (0.184, d, 0.13), (0.314, d * 0.9, 0.072)]
    ):
        course(f, x, y, z + rise, w + depth * 0.55, depth, h, m if i != 1 else SHADOW)


def crest(f, x, y, z, s):
    """A raised cartouche, leaves, beadwork and a pair of scrolled ends."""
    for i in range(2):
        disk(f, x, y - i * 0.018, z, 0.38 * s - i * 0.05 * s, SHADOW if not i else WHITE, 20)
    for sign in [-1, 1]:
        for i in range(0 if sign < 0 else 1, 10):
            a = i * pi / 17
            q = f.child(x + sign * 0.51 * s * sin(a), y - 0.04)
            disk(q, 0, 0, z - 0.53 * s * cos(a), 0.082 * s, LIME, 8)
            disk(q, 0.015 * s, -0.024, z - 0.53 * s * cos(a) + 0.02 * s, 0.058 * s, WHITE, 7)
        for i in range(3):
            q = f.child(x + sign * s * (0.18 + 0.08 * i), y - 0.03)
            ribbon(q, (0, 0, z + 0.25 * s), (sign * 0.12 * s, 0, z + (0.49 - 0.09 * i) * s), s * 0.09, WHITE)
    label(f, "EP", x, y - 0.04, z - 0.118 * s, 0.44 * s, 0.226 * s, LIME, 0.13, True)


def casement(f, x, z, w, h, mat=WARM, trim=WHITE, n=3, r=2, y=0):
    course(f, x, y, z - 0.09, w + 0.18, 0.105, h + 0.18, trim)
    panel(f, x, y - 0.118, z, w, h, mat)
    for i in range(1, n):
        panel(f, x + w * (i / n - 0.5), y - 0.15, z, 0.048, h, trim)
    for j in range(1, r):
        panel(f, x, y - 0.158, z + h * j / r, w, 0.048, trim)
    course(f, x, y, z - 0.135, w + 0.28, 0.226, 0.11, trim)


def doors(f, x, y, z, w, h, m):
    course(f, x, y, z, w, 0.14, h, m)
    for k in [-1, 1]:
        u = x + k * w / 4
        panel(f, u, y - 0.165, z + h * 0.23, w * 0.43, h * 0.685, TINT)
        for v in [0.2, 0.5, 0.9]:
            panel(f, u, y - 0.181, z + h * v, w * 0.435, 0.067, m)
        course(f, x + k * 0.087, y - 0.14, z + 0.89, 0.037, 0.102, 0.32, STEEL)
    panel(f, x, y - 0.155, z, 0.021, h, IRON)


def poster(f, x, y, z, w, h, col, caption):
    course(f, x, y, z, w, 0.21, h, IRON)
    panel(f, x, y - 0.22, z + 0.07, w - 0.15, h - 0.14, col)
    for i in range(7):
        disk(
            f,
            x,
            y - 0.23 - i * 0.009,
            z + h * (0.66 - 0.044 * i),
            w * (0.31 - 0.031 * i),
            [GOLD, IRON, CRIMSON, NAVY][i % 4],
            12,
        )
    label(f, caption, x, y - 0.235, z + h * 0.8, w * 0.82, w * 0.13)
    for i in range(4):
        panel(f, x, y - 0.236, z + h * (0.08 + i * 0.034), w * (0.67 if i % 2 else 0.5), 0.017, WHITE)


def nose(a, r, z):
    return sin(a) * r, -cos(a) * r, z


def sweep(f, section, m, start=-pi / 2, span=pi, n=48):
    """Loft a turned semicircular section. Keep a single vertex at the pole."""
    for i in range(n):
        a, b = start + span * i / n, start + span * (i + 1) / n
        for p, q in adjacent(section):
            A, B, C, D = nose(a, *p), nose(b, *p), nose(b, *q), nose(a, *q)
            if not q[0] or not p[0]:
                tri(f.p(*A), f.p(*(B if p[0] else D)), f.p(*C), m, f.key)
            else:
                f.face(A, B, C, D, m)


def entrance():
    f = ACADEMY.child(0, 0, key=54001)
    for i, r in enumerate([6.73, 6.43, 6.13]):
        z = 0.32 + i * 0.168
        sweep(f, [(r, z - 0.285), (r, z), (0, z)], LIME)
    # Doors are set back a metre from the columns on five chords.
    for i in range(6):
        a = pi * (i / 5 - 0.5)
        if i < 5:
            g, w = front(f, nose(a, 4.76, 0)[:2], nose(a + pi / 5, 4.76, 0)[:2])
            course(g, w / 2, 0.044, 0.65, w, 0.08, 3.97, CREAM)
            doors(g, w / 2, -0.05, 0.66, w - 0.46, 2.81, WINE)
            casement(g, w / 2, 3.56, w - 0.56, 0.74, DARK, WINE, 1, 1, -0.05)
            panel(g, w / 2, -0.196, 3.52, w - 0.47, 0.106, WINE)
        g = f.child(*nose(a, 5.81, 0)[:2], a)
        g.block(0, 0, 0.47, 0.78, 0.81, 0.4, CREAM)
        g.block(0, 0, 0.85, 0.68, 0.69, 0.1, SHADOW)
        for j in range(8):
            g.block(0, 0, 0.945 + j * 0.42, 0.607, 0.63, 0.415, CREAM)
        for j in range(12):
            course(g, (j - 5.5) * 0.053, -0.309, 4.12, 0.024, 0.028, 0.21, LIME)
        g.block(0, 0, 4.298, 0.71, 0.73, 0.12, CREAM)
        g.block(0, 0, 4.413, 0.775, 0.79, 0.12, LIME)
        course(g, 0, -0.31, 1.43, 0.333, 0.09, 0.67, NAVY)
        label(g, "O2", 0, -0.42, 1.85, 0.23, 0.13)
        for j in range(5):
            panel(g, 0, -0.422, 1.51 + 0.043 * j, 0.222, 0.014, WHITE)
        if 0 < i < 5:
            for s in [-1, 1]:
                g.rail((s * 0.244, -0.35, 1.66), (s * 0.244, -0.91, 1.15), 0.035, STEEL)
                g.rail((s * 0.244, -0.91, 1.15), (s * 0.244, -0.91, 0.2), 0.035, STEEL)
    sweep(f, [(0, 4.5), (6.16, 4.5), (6.16, 5.27), (6.28, 5.27), (6.28, 5.4), (5.97, 5.54)], CREAM)
    for z in [4.56, 4.725, 4.93, 5.135, 5.26]:
        sweep(f, [(6.182, z), (6.182, z + 0.024)], COPPER)
    sweep(f, [(6.31, 5.27), (6.31, 5.33), (6.22, 5.43), (6.18, 5.57), (5.94, 5.58)], COPPER)
    for i in range(61):
        a = pi * (i / 60 - 0.5)
        x, y, z = nose(a, 6.19, 4.59)
        f.block(x, y, z, 0.022, 0.026, 0.66, LIME, a)
    for i, c in enumerate("BRIXTON"):
        a = (i - 3) * 0.085
        g = f.child(*nose(a, 6.216, 0)[:2], a)
        label(g, c, 0, 0, 4.675, 0.38, 0.496, NAVY, 0.146)
    for i in range(5):
        a = pi * (i / 4 - 0.5)
        x, y, z = nose(a, 6.07, 5.38)
        f.lathe(
            x,
            y,
            [(z, 0.065), (5.9, 0.049), (6.02, 0.097), (6.19, 0.196), (6.33, 0.141), (6.38, 0.048)],
            GLOBE,
            12,
        )
        f.lathe(x, y, [(5.51, 0.078), (6.01, 0.085), (6.06, 0.143)], COPPER, 12)
        f.lathe(x, y, [(6.165, 0.199), (6.201, 0.204)], IRON, 12)
        for j in [-1, 1]:
            f.rail((x + j * 0.189, y, 6.19), (x + j * 0.095, y, 6.01), 0.021, IRON)
    sweep(f, [(5.94, 5.54), (5.94, 6.1), (5.86, 6.14)], COPPER)
    for z in [5.59, 6.05]:
        sweep(f, [(5.968, z), (5.968, z + 0.046)], IRON)
    for i in range(36):
        a = pi * ((i + 0.5) / 36 - 0.5)
        g = f.child(*nose(a, 5.96, 0)[:2], a)
        disk(g, 0, -0.012, 5.844, 0.163, IRON)
        disk(g, 0, -0.025, 5.852, 0.143, COPPER)

    def dome(t, e=0):
        return (5.86 + e) * cos(t), 6.14 + (5.11 + e) * sin(t)

    sweep(f, [dome(pi * i / 36) for i in range(18)] + [(0, 11.25)], COPPER, n=60)
    for i in range(1, 17):
        t = pi * i / 36
        sweep(f, [dome(t - 0.002, 0.017), dome(t + 0.002, 0.017)], IRON, n=60)
    for i in range(11):
        a = pi * (i / 10 - 0.5)
        for da, off, m, w in [
            (0, 0.045, LEAD if i % 2 == 0 else IRON, 0.102 if i % 2 == 0 else 0.04),
            (0.021, 0.05, IRON, 0.035),
            (-0.021, 0.05, IRON, 0.035),
        ]:
            if i % 2 and da:
                continue
            pts = [nose(a + da, *dome(pi * j / 36, off)) for j in range(19)]
            for p, q in adjacent(pts):
                f.rail(p, q, w, m)
    f.lathe(0, 0, [(11.23, 0.32), (11.4, 0.25), (11.54, 0.085)], COPPER, 16)


def academy():
    f = ACADEMY
    prism(f, HALL, 0.08, 15.5, STOCK)
    prism(f, WING, 0.08, 13.2, BRICK)
    g = f.child(0, 0.165)
    course(g, 0, 0.18, 0.14, 16.94, 0.38, 14.32, CREAM)
    for j in range(34):
        z = 0.33 + j * 0.411
        panel(g, 0, -0.206, z, 16.91, 0.012, SHADOW)
        for i in range(-8, 8):
            panel(g, i + 0.25 + 0.47 * (j % 2), -0.209, z, 0.012, 0.399, SHADOW)
    for s in [-1, 1]:
        x = 7.317 * s
        course(g, x, -0.12, 0.18, 2.25, 0.36, 13.88, CREAM)
        course(g, x, -0.45, 2.4, 0.86, 0.083, 8.86, ENAMEL)
        for z in [4, 10.61]:
            course(g, x, -0.48, z, 1.63, 0.385, 0.115, IRON)
        course(g, x, -0.65, 4.1, 1.29, 0.106, 6.5, NAVY)
        for i, c in enumerate("ACADEMY"):
            label(g, c, x, -0.78, 9.07 - 0.567 * i, 0.474, 0.405, LAMP, 0.123)
        label(g, "O2", x, -0.779, 9.72, 0.782, 0.497, LAMP, 0.12)
        panel(g, x, -0.781, 4.79, 0.934, 0.033, LAMP)
        label(g, "BRIXTON", x, -0.782, 4.48, 1.01, 0.176)
        poster(g, x, -0.493, 0.55, 1.21, 2.475, NAVY, "ACADEMY")
        for w, h in [(1.12, 1.17), (0.78, 1.86)]:
            course(g, x, -0.47, 12.66 - h / 2, w, 0.072 + w / 30, h, ENAMEL)
        g.lathe(x, -0.753, [(11.2, 0.044), (17.25, 0.027)], STEEL, 7)
        disk(g, x, -0.79, 12.6, 0.116, WHITE)
    course(g, 0, -0.21, 5.26, 11.52, 0.09, 5.87, IRON)
    for i in range(-19, 20):
        x = 0.279 * i
        for j in range(20):
            z = 5.289 + j * 0.281
            ribbon(g, (x - 0.135, -0.31, z), (x + 0.135, -0.31, z + 0.273), 0.021, ENAMEL)
            ribbon(g, (x - 0.135, -0.32, z + 0.273), (x + 0.135, -0.32, z), 0.019, LEAD)
        if i % 2 == 0:
            panel(g, x, -0.343, 5.28, 0.032, 5.6, CREAM)
    for x in [-5.65, 5.65]:
        course(g, x, -0.22, 5.4, 0.47, 0.21, 5.87, CREAM)
    crown(g, 0, -0.193, 11.033, 12, 0.465, CREAM)
    for i in range(-43, 44):
        course(g, i * 0.136, -0.249, 11.49, 0.059, 0.096, 0.195, LIME)
    course(g, 0, -0.204, 12, 6.7, 0.243, 1.31, NAVY)
    label(g, "O", -2.813, -0.47, 12.41, 0.567, 0.566, LAMP, 0.165)
    label(g, "2", -2.38, -0.471, 12.34, 0.21, 0.266, LAMP, 0.171)
    label(g, "ACADEMY", 0.439, -0.47, 12.417, 5.07, 0.659, LAMP, 0.127)
    panel(g, 0, -0.48, 12.177, 5.97, 0.061, LAMP)
    course(g, 0, -0.05, 13.57, 7.2, 0.325, 1.399, CREAM)
    course(g, 0, -0.36, 13.75, 6.67, 0.084, 1.017, ENAMEL)
    for i, c in enumerate("BRIXTON"):
        label(g, c, 0.872 * (i - 3), -0.49, 13.953, 0.429, 0.61)
    entrance()
    # Two-storey shop wing running towards the north-west.
    u, w = front(f, WING[0], WING[1], 54007)
    course(u, w / 2, 0.03, 0.13, w, 0.164, 12.915, CREAM)
    crown(u, w / 2, -0.124, 11.944, w, 0.318, CREAM)
    crown(u, w / 2, -0.128, 4.07, w, 0.263, LIME)
    for i in range(8):
        x = w * (i + 0.5) / 8
        panel(u, x, -0.155, 4.953, 3.12, 6.564, RED)
        for z in [5.048, 9.035]:
            casement(u, x, z, 2.91, 2.34, DARK, IRON, 5, 4, -0.155)
        for s in [-1, 1]:
            course(u, x + s * 1.678, -0.135, 4.56, 0.22, 0.257, 7.32, CREAM)
        course(u, x, -0.134, 0.154, 3.69, 0.064, 3.89, IRON)
        panel(u, x, -0.212, 0.38, 3.47, 2.406, SHOP)
        doors(u, x - 0.74, -0.195, 0.16, 1.522, 2.58, IRON)
        course(u, x, -0.189, 2.895, 3.55, 0.148, 0.899, [NAVY, WINE, ENAMEL, IRON][i % 4])
        for j in range(3):
            u.block(x - 1.105 + 1.105 * j, -0.404, 3.741, 0.232, 0.344, 0.133, IRON)
            u.block(x - 1.105 + 1.105 * j, -0.407, 3.707, 0.193, 0.289, 0.037, GLOBE)
        panel(u, x, -0.36, 3.012, 3.41, 0.05, LIME)
        if i in (6, 7):
            panel(u, x + 0.916, -0.238, 0.451, 1.208, 1.853, NAVY)
            label(u, "BRIXTON", x + 0.9, -0.251, 1.916, 0.94, 0.139, LAMP)
            for k in range(4):
                panel(u, x + 0.916, -0.256, 1.138 + 0.139 * k, 0.873, 0.033, WHITE)
        if i in (2, 4, 6):
            u.face(
                (x - 1.77, -0.34, 2.95),
                (x + 1.77, -0.34, 2.95),
                (x + 1.77, -1.34, 2.43),
                (x - 1.77, -1.34, 2.43),
                ENAMEL,
            )
            panel(u, x, -1.34, 2.25, 3.54, 0.18, ENAMEL)
    # Longitudinal curved crown above the auditorium, stage house and service doors.
    v, length = front(f, HALL[1], HALL[2], 54008)
    for i in range(19):
        x = (i + 0.5) * length / 19
        course(v, x, 0, 0.14, 0.47, 0.187, 15.428, BRICK)
        if i % 3 == 1:
            doors(v, x + 1.69, 0, 0.16, 2.28, 2.56, IRON)
            course(v, x + 1.69, -0.19, 2.94, 2.34, 0.74, 0.114, LEAD)
            panel(v, x + 1.69, -0.215, 2.735, 0.58, 0.123, GLOBE)
        if i < 6 or i >= 16:
            for z in [5.42, 9.73]:
                casement(v, x + 1.72, z, 1.59, 1.994, DARK, IRON)
        else:
            course(v, x + 1.66, -0.04, 11.15, 1.55, 0.06, 1.64, IRON)
            for j in range(8):
                panel(v, x + 1.66, -0.127, 11.284 + j * 0.189, 1.426, 0.047, LEAD)

    # HALL's transverse ends run at a skew. Trim eaves to the plan.
    def roof(t, k):
        a = pi * t
        return 4.242 + 44.632 * k + 2.14 * t, 1.8 + 39.4 * t, 15.505 + 4.223 * sin(a)

    for j in range(24):
        a, b = j / 24, (j + 1) / 24
        v.face(roof(a, 0), roof(b, 0), roof(b, 1), roof(a, 1), SLATE)
        for i in range(11):
            v.rail(roof(a, i / 10), roof(b, i / 10), 0.093, LEAD)
        for k in [0, 1]:
            p, q = roof(a, k), roof(b, k)
            v.face(p, q, (*q[:2], 15.35), (*p[:2], 15.35), STOCK)
    v.block(56.5, 21.2, 15.36, 12.6, 34.2, 6.15, BRICK)
    v.block(56.5, 21.2, 21.5, 12.88, 34.52, 0.22, LEAD)
    for i in range(6):
        v.block(56.6, 8 + i * 5.4, 21.68, 2.9, 2.02, 0.66, IRON)
        v.block(56.6, 8 + i * 5.4, 22.31, 3.14, 2.25, 0.14, SLATE)
    for a, b, k in [
        (HALL[2], HALL[3], 54009),
        (HALL[3], HALL[0], 54010),
        (WING[2], WING[3], 54011),
        (WING[-1], WING[0], 54012),
    ]:
        u, w = front(f, a, b, k)
        h = 15.51 if k < 54011 else 13.21
        course(u, w / 2, 0, h - 0.25, w, 0.182, 0.276, LEAD)
        course(u, w / 2, 0, 0.182, w, 0.154, 0.74, RED)
        n = round(w / 4)
        for i in range(n):
            x = (i + 0.5) * w / n
            course(u, x + 0.44 * w / n, 0, 0.75, 0.29, 0.155, h - 0.92, BRICK)
            if i % 4 == 0:
                doors(u, x, -0.17, 0.14, 2.22, 2.44, IRON)
            if k == 54011 or i % 3:
                for z in [4.44, 8.65]:
                    casement(u, x, z, 1.86, 2.19, DARK, IRON, 3, 4)
            u.rail((x - 1.495, -0.07, 0.357), (x - 1.495, -0.07, h - 0.11), 0.118, IRON)


def round_head(f, x, y, z, r, rise, m, trim=WHITE, d=0.2):
    inner = band(f, x, y, z, r, rise, 0.126, d, trim, False, 13)
    for p, q in adjacent(inner):
        tri(f.p(x, y - 0.037, z), f.p(p[0], y - 0.037, p[1]), f.p(q[0], y - 0.037, q[1]), m, f.key)
    band(f, x, y - 0.04, z, r + 0.126, rise + 0.126, 0.038, d + 0.026, LIME, False, 13)
    return inner


def pilaster(f, x, y):
    course(f, x, y, 0.2, 0.771, 0.215, 7.974, WHITE)
    crown(f, x, y, 8.174, 0.94, 0.369, WHITE)
    disk(f, x, y - 0.27, 7.86, 0.212, LIME)
    disk(f, x, y - 0.283, 7.87, 0.141, WHITE)
    for s in [-1, 1]:
        for i in range(4):
            disk(f, x + 0.157 * s, y - 0.246, 7.59 - i * 0.087, 0.053, LIME, 8)
    disk(f, x, y - 0.235, 7.247, 0.084, WHITE)


def side_lights(f, x):
    for s in [-1, 1]:
        u = x + s * 0.478
        casement(f, u, 2.02, 0.248, 0.646, TINT, WHITE, 1, 2, -0.156)
        course(f, u, -0.132, 2.75, 0.321, 0.171, 0.302, WHITE)
    course(f, x, 0, 3.383, 1.291, 0.124, 3.74, WHITE)
    casement(f, x, 5.374, 0.982, 1.686, WARM, WHITE, 3, 4, -0.137)
    crown(f, x, -0.12, 7.184, 1.38, 0.212, WHITE)
    crest(f, x, -0.157, 4.277, 0.762)


def picnic(f):
    for y in [-0.593, 0.593]:
        f.block(0, y, 0.568, 1.73, 0.259, 0.056, 139)
    for i in range(5):
        f.block(0, 0.129 * (i - 2), 0.926, 1.82, 0.121, 0.067, 139)
    for x in [-0.67, 0.67]:
        for s in [-1, 1]:
            f.rail((x, -s * 0.61, 0.135), (x, s * 0.246, 0.927), 0.087, 117)
        f.rail((x, -0.716, 0.513), (x, 0.716, 0.513), 0.102, 117)


def ritzy():
    f = RITZY
    prism(f, CINEMA, 0.077, 8.56, BRICK)
    prism(f, EXTENSION, 0.071, 8.28, WHITE)
    # Rounded return onto Coldharbour Lane, stepped render and a swept cornice.
    pts = [(-1.67, 1.75)] + [
        (0.077 - 1.75 * cos(i * pi / 20), 1.75 - 1.75 * sin(i * pi / 20)) for i in range(1, 11)
    ]
    prism(f, [*pts, (0.1, 1.82)], 0.07, 8.53, BRICK)
    faces = [((-2.06, 7.73), pts[0]), *adjacent(pts), (pts[-1], CINEMA[1])]
    for a, b in faces:
        g, w = front(f, a, b, 54101)
        course(g, w / 2, 0, 0.086, w + 0.022, 0.139, 3.208, WHITE)
        for z in [0.535, 0.932, 1.329, 1.726, 2.123, 2.52, 2.917]:
            panel(g, w / 2, -0.148, z, w + 0.019, 0.014, LIME)
        course(g, w / 2, -0.03, 3.225, w + 0.048, 0.217, 0.137, WHITE)
        course(g, w / 2, -0.04, 8.18, w + 0.039, 0.286, 0.115, LIME)
        course(g, w / 2, -0.02, 8.377, w + 0.087, 0.346, 0.148, WHITE)
        n = max(1, round(w / 0.175))
        for i in range(n):
            course(g, (i + 0.5) * w / n, -0.062, 8.284, 0.098, 0.217, 0.11, WHITE)
        course(g, w / 2, -0.03, 8.455, w + 0.079, 0.118, 1.01, WHITE)
    # Curve the corner crown horizontally as well as vertically.
    rot = f.child(0.078, 1.752)
    for i in range(24):
        a, b = (i / 24 - 0.999) * pi / 2, ((i + 1) / 24 - 0.999) * pi / 2
        z, t = 9.46 + 1.413 * sin(i * pi / 24), 9.46 + 1.413 * sin((i + 1) * pi / 24)
        for r, h, k, m in [(1.919, 0, -0.124, LIME), (1.968, 0.125, 0, WHITE), (1.907, -0.21, -0.288, WHITE)]:
            rot.face(nose(a, r, z + k), nose(b, r, t + k), nose(b, r, t + h), nose(a, r, z + h), m)
        rot.face(nose(a, 1.89, 9.41), nose(b, 1.89, 9.41), nose(b, 1.89, t), nose(a, 1.89, z), WHITE)
        rot.face(
            nose(a, 1.968, z + 0.124),
            nose(b, 1.968, t + 0.124),
            nose(b, 1.486, t + 0.124),
            nose(a, 1.486, z + 0.124),
            LEAD,
        )
        rot.face(
            nose(a, 1.486, z + 0.124),
            nose(b, 1.486, t + 0.124),
            nose(b, 1.486, 8.532),
            nose(a, 1.486, 8.532),
            LIME,
        )
    u = rot.child(*nose(-pi / 4, 1.91, 0)[:2], -pi / 4)
    crest(u, 0, -0.05, 9.76, 1.03)
    for i in [1, 3]:
        a = -i * pi / 8
        g = rot.child(*nose(a, 1.774, 0)[:2], a)
        side_lights(g, 0)
    g, _ = front(f, *faces[0][:2], 54102)
    for x in [0.519, 5.01]:
        pilaster(g, x, 0)
    side_lights(g, 2.42)
    poster(g, 1.748, -0.138, 0.312, 1.011, 1.429, WINE, "RITZY")
    poster(g, 2.996, -0.138, 0.312, 1.011, 1.429, NAVY, "FILM")
    # A large inset central arch with reclining figures either side of the cartouche.
    for x in [2.285, 8.711, 11.544]:
        pilaster(f, x, 0)
    side_lights(f, 10.12)
    course(f, 5.483, -0.16, 5.899, 5.658, 0.028, 0.684, WHITE)
    round_head(f, 5.483, -0.166, 6.464, 2.723, 1.361, WHITE)
    band(f, 5.483, -0.13, 6.464, 2.915, 1.571, 0.12, 0.341, WHITE, False, 18)
    for i in range(51):
        t = pi * i / 50
        disk(f, 5.483 + 2.819 * cos(t), -0.446, 6.464 + 1.445 * sin(t), 0.04, LIME, 8)
    crest(f, 5.483, -0.326, 6.924, 1.012)
    for s in [-1, 1]:
        u = f.child(5.483 + s * 0.83, -0.278)
        disk(u, s * 0.104, -0.119, 7.099, 0.134, LIME)
        disk(u, s * 0.109, -0.132, 7.131, 0.117, WHITE)
        for p, q, r, t in [
            ((0.104, 7.016), (0.21, 6.628), 0.102, 0.149),
            ((0.225, 6.63), (0.651, 6.57), 0.134, 0.104),
            ((0.652, 6.56), (1.184, 6.516), 0.093, 0.042),
            ((0.17, 6.945), (0.412, 6.653), 0.053, 0.044),
            ((0.018, 6.942), (-0.025, 6.642), 0.056, 0.033),
        ]:
            u.limb((p[0] * s, -0.082, p[1]), (q[0] * s, -0.082, q[1]), r, t, WHITE, 9)
    round_head(f, 10.12, -0.171, 9.427, 1.555, 1.518, WHITE)
    crest(f, 10.12, -0.223, 9.681, 1.212)
    crown(f, 5.496, -0.034, 9.134, 5.736, 0.233, WHITE)
    for x in [3.87, 4.946, 6.023, 7.099]:
        f.block(x, -0.275, 9.384, 0.041, 0.113, 0.333, IRON)
        course(f, x, -0.213, 9.643, 0.327, 0.132, 0.241, IRON)
        panel(f, x, -0.362, 9.677, 0.263, 0.17, GLOBE)
    label(f, "RITZY", 5.515, -0.433, 8.666, 2.54, 0.759, WINE, 0.19, True)
    label(f, "RITZY", 5.48, -0.469, 8.686, 2.54, 0.759, NEON, 0.105, True)
    # Marquee, canopy, poster cases and cinema doors.
    course(f, 5.48, -0.019, 3.25, 5.587, 0.216, 2.735, IRON)
    for j in range(22):
        panel(f, 5.48, -0.259, 3.61 + 0.105 * j, 5.457, 0.018, 138)
    for z, txt, w in [
        (5.535, "THE RITZY", 2.515),
        (4.942, "BRIXTON", 1.835),
        (4.397, "ELECTRIC PALACE", 4.196),
        (3.869, "1911", 1.087),
    ]:
        label(f, txt, 5.48, -0.285, z, w, 0.278, LAMP, 0.119)
    course(f, 5.48, -0.116, 5.96, 5.937, 0.331, 0.14, WHITE)
    for i in range(3):
        doors(f, 3.626 + i * 1.863, -0.163, 0.178, 1.861, 2.458, WINE)
        course(f, 3.626 + i * 1.863, -0.176, 2.685, 1.758, 0.113, 0.155, GOLD)
    for x in [1.68, 9.305, 11.09]:
        poster(f, x, -0.156, 0.383, 1.029, 1.329, [WINE, NAVY, COPPER][int(x) % 3], "RITZY")
    course(f, 5.48, 0.014, 2.902, 6.17, 2.103, 0.557, IRON)
    course(f, 5.48, 0.036, 3.446, 6.319, 2.249, 0.095, LEAD)
    for x in [2.74, 4.124, 5.498, 6.87, 8.244]:
        f.block(x, -1.798, 2.866, 0.137, 0.137, 0.065, GLOBE)
        f.block(x, -1.965, 3.521, 0.327, 0.183, 0.102, IRON)
    course(f, 5.48, -2.054, 2.961, 1.091, 0.165, 0.453, 138)
    label(f, "BAR", 5.48, -2.235, 3.054, 0.801, 0.269, LAMP, 0.116)
    for x, a in [(3.44, 0.048), (7.37, -0.126), (14.65, 0.178), (18.157, 0.152)]:
        picnic(f.child(x, -2.588 if x < 10 else 0.67, a))
    # The later extension with a glazed bar and three small arches.
    g, w = front(f, *EXTENSION[:2], 54103)
    for i in range(3):
        x = (i + 0.5) * w / 3
        round_head(g, x, 0, 2.621, 0.924, 0.925, TINT)
        doors(g, x, 0, 0.179, 1.904, 2.433, WINE)
        for s in [-1, 1]:
            course(g, x + s * 1.065, 0, 0.17, 0.223, 0.189, 2.436, WHITE)
        course(g, x, 0, 3.495, 0.204, 0.244, 0.354, LIME)
    course(g, w / 2, 0, 3.913, w, 0.233, 0.16, LIME)
    casement(g, w / 2, 4.138, w - 0.15, 3.787, GLASS, IRON, 8, 3)
    label(g, "RITZY", w / 2, -0.317, 4.455, 2.727, 0.534, NEON, 0.133, True)
    course(g, 2.664, -0.177, 2.151, 0.472, 0.659, 1.711, IRON)
    for i, c in enumerate("CINEMA"):
        label(g, c, 2.664, -0.86, 3.578 - 0.251 * i, 0.167, 0.168, LAMP, 0.129)
    for i in range(7):
        g.lathe(0.593 + i * 1.13, -0.067, [(8.157, 0.057), (8.273, 0.086), (8.343, 0.041)], GLOBE, 8)
    # Nine segmental-headed surrounds and blind openings on Coldharbour Lane.
    g, w = front(f, CINEMA[3], CINEMA[4], 54104)
    for i in range(9):
        x = w * (i + 0.5) / 9
        course(g, x, 0, 0.135, 3.07, 0.108, 5.776, STOCK)
        round_head(g, x, -0.124, 5.851, 1.54, 0.733, STOCK, RED)
        if i in [0, 2, 4, 6, 8]:
            doors(g, x, -0.142, 0.153, 2.466, 2.719, IRON)
            course(g, x, -0.127, 2.988, 2.955, 0.424, 0.119, LEAD)
            panel(g, x, -0.19, 2.893, 0.598, 0.064, GLOBE)
        else:
            for s in [-1, 1]:
                poster(g, x + s * 0.693, -0.129, 0.813, 1.22, 1.937, [WINE, NAVY][int(s > 0)], "RITZY")
        for s in [-1, 1]:
            course(g, x + s * 1.577, 0, 0.141, 0.196, 0.203, 5.761, BRICK)
        g.rail((x + 1.764, -0.127, 0.304), (x + 1.764, -0.127, 8.549), 0.097, IRON)
    crown(g, w / 2, 0, 7.997, w, 0.246, RED)
    course(g, w / 2, 0, 0.075, w, 0.241, 0.239, RED)
    f.block(5.51, 23.44, 8.364, 13.24, 30.185, 0.46, SLATE)
    for i in range(4):
        f.block(16.285, 11.057 + 8.183 * i, 8.146, 3.63, 2.65, 0.975, LEAD)
        for j in range(5):
            f.block(16.28, 10.131 + 8.183 * i + 0.459 * j, 9.116, 3.44, 0.161, 0.063, IRON)
    for i in range(2):
        g = f.child(5.393, 23.54, pi * i)
        g.face((-6.47, -15, 8.721), (0, -15, 10.019), (0, 15, 10.019), (-6.47, 15, 8.721), SLATE)
        for j in range(11):
            g.rail((-6.47, 3 * j - 15, 8.75), (0, 3 * j - 15, 10.042), 0.076, LEAD)
        for sign in [-1, 1]:
            tri(
                g.p(-6.47, 15 * sign, 8.721),
                g.p(0, 15 * sign, 10.019),
                g.p(0, 15 * sign, 8.721),
                STOCK,
                g.key,
            )


def pediment(f, x, y, z, w, rise):
    f.child(x, y, pi / 2).gable(0, 0, z, w / 2, rise, 0.347, LIME)
    for s in [-1, 1]:
        for i, (d, m) in enumerate([(0.218, WHITE), (0.106, SHADOW), (0.18, LIME)]):
            f.rail(
                (x + s * w * 0.511, y - 0.152 - i * 0.068, z + 0.26 - i * 0.126),
                (x, y - 0.152 - i * 0.068, z + 0.26 - i * 0.126 + rise),
                d,
                m,
            )
        for i in range(9):
            u = (i + 0.45) / 9
            course(
                f,
                x + s * u * w * 0.454,
                y - 0.124,
                z + rise * (0.92 - u * 0.87) - 0.091,
                0.105,
                0.122,
                0.139,
                CREAM,
            )
    crown(f, x, y, z - 0.285, w, 0.48, LIME)


def corinthian(f, x, y, z, w):
    course(f, x, y, z, w, 0.242, 0.49, LIME)
    for i in range(5):
        u = x + (i - 2) * w * 0.161
        ribbon(f, (u, y - 0.27, z + 0.03), (u + w * 0.033 * (i - 2), y - 0.27, z + 0.278), 0.082, WHITE)
    for s in [-1, 1]:
        disk(f, x + w * 0.306 * s, y - 0.302, z + 0.312, w * 0.185, SHADOW)
        disk(f, x + w * 0.306 * s, y - 0.316, z + 0.312, w * 0.118, CREAM)
        disk(f, x + w * 0.306 * s, y - 0.329, z + 0.312, w * 0.037, LIME)
    course(f, x, y, z + 0.466, w * 1.24, 0.303, 0.088, WHITE)


def library_bay(g, x, end, entry):
    if end or entry:
        course(g, x, 0, 0.135, 4.24, 0.43, 10.515, BRICK)
        g = g.child(0, -0.427)
    for z, m, d, h in [
        (0.131, LIME, 0.117, 1.45),
        (1.506, WHITE, 0.217, 0.174),
        (4.887, LIME, 0.102, 0.416),
        (5.134, CREAM, 0.24, 0.23),
        (9.968, LIME, 0.203, 0.59),
    ]:
        course(g, x, 0, z, 4.077, d, h, m)
    for j in range(5):
        for s in [-1, 1]:
            panel(g, x + s * 1.665, -0.016, 6.431 + 0.651 * j, 0.752, 0.098, CREAM)
    for s in [-1, 1]:
        for i in range(9):
            course(g, x + s * 1.804, 0, 1.644 + i * 0.352, 0.457, 0.168, 0.336, BRICK)
        course(g, x + s * 1.744, 0, 9.616, 0.36, 0.278, 0.447, WHITE)
    if entry:
        doors(g, x, -0.243, 0.654, 2.114, 3.284, COPPER)
        round_head(g, x, -0.177, 3.98, 1.029, 0.725, TINT, LIME)
        for s in [-1, 1]:
            q = x + s * 1.598
            course(g, q, -0.12, 0.182, 0.834, 0.882, 4.615, LIME)
            crown(g, q, -0.653, 1.204, 0.851, 0.445, CREAM)
            crown(g, q, -0.653, 4.291, 0.914, 0.553, LIME)
            course(g, q, -1, 1.712, 0.564, 0.117, 2.45, SHADOW)
            for j in range(8):
                disk(g, q, -1.128, 1.917 + j * 0.277, 0.145, CREAM)
                disk(g, q, -1.145, 1.917 + j * 0.277, 0.073, LIME)
            for a in [-0.226, 0.226]:
                col = q + a
                g.lathe(
                    col,
                    -0.811,
                    [(5.615, 0.274), (5.852, 0.27), (5.947, 0.206), (9.671, 0.178), (9.799, 0.214)],
                    LIME,
                    14,
                )
                corinthian(g, col, -0.888, 9.637, 0.468)
        for i in range(4):
            course(g, x, -0.13, 0.132 + i * 0.136, 2.349, 1.89 - i * 0.314, 0.138, LIME)
        crown(g, x, -0.647, 4.739, 4.074, 0.68, LIME)
        course(g, x, -0.07, 5.091, 4.188, 1.371, 0.218, CREAM)
        for i in range(13):
            g.lathe(
                x + 0.254 * (i - 6),
                -1.338,
                [
                    (5.292, 0.101),
                    (5.362, 0.091),
                    (5.453, 0.039),
                    (5.575, 0.088),
                    (5.669, 0.043),
                    (5.734, 0.064),
                ],
                LIME,
                7,
            )
        course(g, x, -1.167, 5.73, 4.135, 0.314, 0.155, WHITE)
        course(g, x, 0.018, 10.207, 4.065, 0.829, 2.116, LIME)
        crown(g, x, -0.759, 10.07, 4.016, 0.552, LIME)
        for s in [-1, 1]:
            course(g, x + s * 1.624, -0.714, 10.437, 0.623, 0.412, 1.864, CREAM)
        label(g, "TATE", x, -0.874, 11.411, 1.362, 0.379, IRON, 0.142, True)
        label(g, "LIBRARY", x, -0.873, 10.904, 2.179, 0.299, IRON, 0.137, True)
        pediment(g, x, -0.694, 12.234, 4.67, 1.353)
    else:
        casement(g, x, 1.72, 2.128, 2.659, WARM, WHITE, 3, 1)
        panel(g, x, -0.149, 3.747, 2.07, 0.071, WHITE)
        for i in range(-5, 6):
            u = x + i * 0.233
            course(g, u, 0, 4.468 - 0.004 * i * i, 0.22, 0.188, 0.347, RED)
    if end or entry:
        if end:
            pediment(g, x, 0.015, 10.545, 4.323, 1.292)
            for s in [-1, 1]:
                u = x + s * 1.657
                course(g, u, 0, 5.824, 0.647, 0.258, 3.938, LIME)
                corinthian(g, u, -0.177, 9.528, 0.662)
        round_head(g, x, -0.021, 8.783, 1.217, 0.932, LIME, LIME, 0.288)
        round_head(g, x, -0.099, 8.783, 0.809, 0.633, CREAM, WHITE, 0.167)
        course(g, x, -0.201, 9.46, 0.246, 0.172, 0.446, CREAM)
        course(g, x, -0.127, 8.749, 0.82, 0.124, 0.343, LIME)
    else:
        course(g, x, -0.04, 8.946, 2.566, 0.157, 0.465, LIME)
        for s in [-1, 1]:
            course(g, x + 1.261 * s, -0.038, 9.345, 0.126, 0.195, 0.229, CREAM)
            g.rail((x + 1.323 * s, -0.243, 9.374), (x, -0.243, 9.486), 0.114, CREAM)
    casement(g, x, 6.071, 1.96, 2.603, WARM, WHITE, 3, 1)
    panel(g, x, -0.151, 8.009, 1.96, 0.08, WHITE)
    for s in [-1, 1]:
        course(g, x + s * 1.131, 0, 5.928, 0.218, 0.232, 2.852, LIME)
    course(g, x, 0, 8.742, 2.5, 0.249, 0.148, WHITE)
    crown(g, x, 0, 10.121, 4.078, 0.445, CREAM)
    if not entry:
        u = x + 1.487
        g.rail((u, -0.231, 0.346), (u, -0.231, 9.716), 0.103, IRON)
        for z in [0.674, 3.978, 5.184, 7.985, 9.493]:
            course(g, u, -0.122, z, 0.181, 0.182, 0.064, IRON)


def fence(f, width):
    f.block(width / 2, 0, 0.091, width, 0.277, 0.212, LIME)
    n = round(width / 0.168)
    for i in range(n + 1):
        x = width * i / n
        w = 0.081 if i % 9 == 0 else 0.029
        f.block(x, 0, 0.287, w, w, 1.304, IRON)
        if i % 2 == 0:
            f.lathe(x, 0, [(1.55, 0.025), (1.618, 0.045), (1.713, 0.009)], IRON, 5)
        if i % 18 == 5:
            course(f, x, -0.031, 1.037, 0.513, 0.068, 0.372, WHITE)
            for j in range(3):
                panel(f, x, -0.126, 1.11 + j * 0.091, 0.389, 0.041, WINE if j == 2 else IRON)
    for z in [0.398, 1.368, 1.47]:
        f.block(width / 2, -0.011, z, width, 0.062, 0.048, IRON)


def tate():
    f = TATE
    prism(f, LIBRARY, 0.081, 10.318, BRICK)
    for i in range(7):
        library_bay(f, (i + 0.5) * 4.08, i == 0 or i == 6, i == 3)
    side, w = front(f, LIBRARY[1], LIBRARY[2], 54201)
    for i in range(5):
        library_bay(side, 2.036 + i * 4.08, not i, False)
    for i in range(6):
        x = 22.397 + i * 4.08
        for z in [1.55, 6.02]:
            casement(side, x, z, 1.943, 2.203, DARK, WHITE, 3, 2)
        course(side, x + 1.746, 0, 0.167, 0.317, 0.146, 10.15, RED)
    for z in [1.374, 4.92, 10.186]:
        course(side, 20.4 + (w - 20.4) / 2, 0, z, w - 20.4, 0.213, 0.224, LIME)
    fence(f.child(-0.176, -1.546), 12.56)
    fence(f.child(16.168, -1.546), 13.87)
    fence(side.child(-1.546, -1.49), 21.754)
    for x in [2.043, 14.28, 26.512]:
        u = f.child(x, 2.061)
        u.block(0, 0, 10.188, 4.043, 4.918, 0.425, LIME)
        u.child(0, -2.11, pi / 2).gable(0, 0, 10.484, 2.035, 1.355, 3.277, SLATE)
    # Hipped library roof and capped lantern with a finial.
    f.face(
        (0.021, 0.022, 10.349), (28.619, 0.022, 10.349), (22.89, 6.728, 13.524), (5.64, 6.728, 13.524), SLATE
    )
    f.face(
        (0.021, 14.218, 10.349),
        (28.619, 14.218, 10.349),
        (22.89, 6.728, 13.524),
        (5.64, 6.728, 13.524),
        SLATE,
    )
    for s in [-1, 1]:
        a = (14.32 + s * 14.299, 0.022, 10.349)
        b = (a[0], 14.218, 10.349)
        c = (14.265 + s * 8.625, 6.728, 13.524)
        tri(f.p(*a), f.p(*b), f.p(*c), SLATE, f.key)
        for p in [a, b]:
            f.rail(p, c, 0.141, LEAD)
    f.rail((5.64, 6.728, 13.524), (22.89, 6.728, 13.524), 0.146, LEAD)
    f.block(14.28, 6.728, 12.731, 1.808, 1.805, 2.05, CREAM)
    for i in range(4):
        g = f.child(14.28, 6.728, i * pi / 2)
        round_head(g, 0, -0.907, 14.18, 0.381, 0.349, DARK)
        panel(g, 0, -0.946, 13.612, 0.782, 0.602, DARK)
        crown(g, 0, -0.783, 14.614, 1.83, 0.211, WHITE)
    f.lathe(
        14.28,
        6.728,
        [(14.971, 1.213), (15.267, 1.146), (15.531, 0.851), (15.664, 0.228), (15.766, 0.146)],
        LEAD,
        8,
    )
    f.lathe(14.28, 6.728, [(15.69, 0.1), (16.645, 0.027)], IRON, 7)
    f.rail((13.91, 6.728, 16.323), (14.68, 6.728, 16.323), 0.046, GOLD)
    # Long rear reading rooms behind the ornamental range.
    for x in [6.932, 21.17]:
        f.child(x, 14.211, pi / 2).gable(0, 0, 10.244, 6.932, 2.852, 30.332, SLATE)
        for i in range(7):
            y = 16.868 + 3.985 * i
            for s in [-1, 1]:
                a, b = x + s * 1.235, x + s * 4.982
                f.face((a, y, 12.677), (a, y + 1.672, 12.677), (b, y + 1.672, 11.144), (b, y, 11.144), GLASS)
                for j in range(5):
                    u = y + j * 0.418
                    f.rail((a, u, 12.683), (b, u, 11.158), 0.066, LEAD)
    g, w = front(f, LIBRARY[2], LIBRARY[3], 54202)
    for i in range(9):
        x = w * (i + 0.5) / 9
        for z in [1.23, 5.62]:
            casement(g, x, z, 1.438, 2.351, WARM, LIME, 3, 3)


def run():
    academy()
    ritzy()
    tate()
