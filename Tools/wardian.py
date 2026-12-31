"""Wardian, Wards Place and the two stepped wings of Hampton Tower at South Quay."""

from math import cos, pi, sin, tau
from random import Random

from bank_forms import Frame
from lettering import letters
from pancras import camera, course, panel
from shapely.geometry import Polygon
from shapely.ops import unary_union

WEST = Frame(4292, -946, -0.1767, key=57300)
EAST = WEST.child(28.18, 33.84, key=57350)
HAMP = Frame(4669.07, -993, 0.5589, key=57400)
EXCLUDE = {499615258, 499615259, 887532531, 362219033}


def outline(f, p):
    return Polygon([f.p(x, y)[:2] for x, y in p])


CLEARANCE = unary_union(
    [
        outline(
            WEST,
            [
                (-11, -19),
                (10.85, -19.28),
                (10.85, -16.2),
                (23, -16.2),
                (23, 1.9),
                (37.8, 1.9),
                (37.8, 52.4),
                (-10.9, 52.4),
            ],
        ),
        outline(
            HAMP,
            [
                (17.1, 22.2),
                (17.1, -5.7),
                (3.5, -5.7),
                (3.5, -19.6),
                (-21.3, -19.6),
                (-21.3, 7.7),
                (-6.8, 7.7),
                (-6.8, 22.2),
            ],
        ),
    ]
)
CAMERAS = [
    camera(WEST, "Wardian London", (-96, 181, 127), (14, 19, 91), 64),
    camera(WEST, "Wards Place", (18, -29.3, 2.25), (15, -7, 6.45), 59),
    camera(EAST, "Wardian gardens", (-16, 24, 32), (-5, 12, 33), 57),
    camera(EAST, "The Observatory", (32, 31, 197), (-4, -4, 176), 56),
    camera(HAMP, "Hampton Tower", (-54, 199, 161), (0, 0, 117), 63),
]
WHITE, ALLOY, DARK, GREY, STEEL, GLASS, BLUE, ROOM, LIGHT, COPPER = (
    222,
    206,
    228,
    229,
    227,
    191,
    188,
    165,
    128,
    118,
)


def faces(f, w, d):
    for i, (x, y) in enumerate(((0, -d / 2), (w / 2, 0), (0, d / 2), (-w / 2, 0))):
        yield f.child(x, y, i * pi / 2, key=f.key + i), w if not i % 2 else d


def planting(f, x, y, z, w, h, rng):
    """Raised trough with paired, branching sprays. Seeded within individual lots."""
    f.block(x, y, z, w, 0.52, 0.42, DARK)
    for i in range(1 + int(w)):
        a = x + w * ((i + 0.5) / (int(w) + 1) - 0.5)
        u = h * rng.uniform(0.64, 1)
        for j in range(4):
            g = f.child(a, y, j * 2.4 + i)
            r = rng.uniform(0.22, 0.37)
            g.face(
                (-0.12, 0, z + 0.38),
                (0.12, 0, z + 0.38),
                (r, 0.21, z + 0.4 + u * 0.71),
                (0.03, 0.12, z + 0.4 + u),
                141 if j % 2 else 41,
            )


def tree(f, x, y, z, h, rng):
    f.limb((x, y, z), (x, y, z + 0.76 * h), 0.096, 0.046, 69)
    for i in range(8):
        g = f.child(x, y, i * 2.4)
        u = z + h * (0.4 + i * 0.063)
        r = h * (0.20 - 0.008 * i)
        g.limb((0, 0, u - 0.10 * h), (r, 0, u + 0.072 * h), 0.043, 0.021, 69, 4)
        g.limb((r * 0.6, 0, u), (r, 0, u + 0.16 * h), 0.029, 0.008, 69, 4)
        for j in range(19):
            k = g.child(r * rng.uniform(0.56, 1.18), rng.uniform(-0.34, 0.34), rng.uniform(0, tau))
            v = h * rng.uniform(0.048, 0.098)
            k.face(
                (-v, 0, u),
                (v * 0.26, 0, u - v * 0.54),
                (v, 0.09, u + v * 0.62),
                (0.02, 0.03, u + v * 1.3),
                41 if j % 4 else 141,
            )


def roof(f, w, d, z):
    f.block(0, 0, z, w, d, 0.24, GREY)
    for g, b in faces(f, w, d):
        g.block(0, 0.12, z + 0.24, b, 0.25, 0.44, STEEL)
        g.block(0, 0.1, z + 0.68, b, 0.34, 0.065, ALLOY)
    f.block(0.1, 0, z + 0.24, w * 0.42, d * 0.48, 1.65, DARK)
    for i in range(6):
        f.block(0.1, 0, z + 0.42 + i * 0.255, w * 0.42 + 0.13, d * 0.48 + 0.13, 0.052, STEEL)
    for sign in [-1, 1]:
        for i in range(-2, 3):
            x, y = sign * w * 0.32, i * d * 0.112
            f.block(x, y, z + 0.24, 2.4, 3, 0.76, STEEL)
            f.lathe(x, y, [(z + 1, 0.94), (z + 1.22, 0.96)], DARK, 14)
            for k in range(-2, 3):
                f.block(x, y + k * 0.29, z + 1.22, 1.75 - 0.13 * k * k, 0.053, 0.059, STEEL)
        f.lathe(sign * (w / 2 - 0.4), sign * (d / 2 - 0.4), [(z + 0.25, 0.08), (z + 1.2, 0.08)], DARK, 6)
        f.lathe(sign * (w / 2 - 0.4), sign * (d / 2 - 0.4), [(z + 1.2, 0.108), (z + 1.4, 0.102)], 219, 6)


def wardian(f, w, d, levels, h):
    rng = Random(f.key)
    crown = h - 7.4
    rise = (crown - 11) / (levels - 4)
    # Recessed sliding doors, continuous strip between the leading edges and ribbed soffits.
    for i in range(levels - 3):
        z = 11 + i * rise
        top = i == levels - 4
        height = h - z - 0.57 if top else rise
        f.block(0, 0, z, w, d, 0.67, WHITE)
        f.block(0, 0, z - 0.056, w - 1, d - 1, 0.056, DARK)
        for g, b in faces(f, w, d):
            depth = 1.88
            n = round((b - depth * 2) / 1.57)
            pitch = (b - depth * 2) / n
            panel(g, 0, depth, z + 0.67, b - depth * 2, height - 0.67, DARK)
            for j in range(n):
                x = (j + 0.5 - n / 2) * pitch
                m = rng.choice([GLASS, GLASS, ROOM, ROOM, BLUE, ROOM, GLASS, 192])
                if j % 6 != 3 or top:
                    panel(
                        g,
                        x,
                        depth - 0.045,
                        z + 0.73,
                        pitch - 0.064,
                        height - 0.92,
                        237 if top and j % 4 else m,
                    )
                else:
                    for k in range(-3, 4):
                        panel(g, x + 0.16 * k, depth - 0.074, z + 0.73, 0.037, height - 0.92, GREY)
            for k in range(1, round(b / 3)):
                x = b * (k / round(b / 3) - 0.5)
                panel(g, x, -0.018, z, 0.017, 0.67, GREY)
                panel(g, x, 0.061, z + 0.67, 0.042, 1.1, STEEL)
            for sign in [-1, 1]:
                panel(g, sign * (b / 2 - 0.078), 0.061, z + 0.67, 0.044, 1.1, STEEL)
            g.block(0, 0.061, z + 1.77, b - 0.09, 0.072, 0.051, STEEL)
            panel(g, 0, 0.065, z + 0.68, b - 0.12, 0.30, GLASS)
            panel(g, 0, 0.064, z + 1.67, b - 0.12, 0.098, BLUE)
            if b > 30:
                for s in [-1, 1]:
                    g.block(s * b * 0.22, 1, z + 0.67, 0.076, 1.75, 1.63, GREY)
            if rng.random() < 0.65 or top:
                x = (b / 2 - 3.2) * rng.choice([-1, 1])
                planting(g, x, 0.52, z + 0.67, 2.74, rng.uniform(0.47, 1.21), rng)
            if top:
                for j in range(n + 1):
                    g.block((j - n / 2) * pitch, depth - 0.12, z + 0.67, 0.087, 0.22, height - 0.67, DARK)
                tree(g, -b * 0.19, 1.11, z + 0.67, 3.75, rng)
                g.block(0, 0.96, z + height - 0.25, b - 0.36, 0.09, 0.068, LIGHT)
            elif rng.random() < 0.31:
                x = rng.uniform(-2, 2)
                g.block(x, 1.12, z + 0.67, 1.45, 0.68, 0.41, 173)
                g.block(x, 1.12, z + 1.08, 1.48, 0.7, 0.14, WHITE)
                g.block(x, 1.39, z + 1.22, 1.48, 0.16, 0.32, WHITE)
    f.block(0, 0, h - 0.59, w + 0.48, d + 0.48, 0.59, WHITE)
    f.block(0, 0, h - 0.75, w - 1.45, d - 1.45, 0.16, GREY)
    roof(f, w - 4, d - 4, h)


def arrival():
    f = WEST.child(0, 0, key=57380)
    rng = Random(397)
    # Glazed shopfronts on either side of the entry court. South end open as a portico.
    for x, y, w, d in [
        (-0.38, 16.63, 20.84, 71.36),
        (28.15, 27.14, 19.23, 50.44),
        (14.29, 23.7, 8.49, 43.57),
    ]:
        a = f.child(x, y)
        if x < 0:
            # Open pool court north of Hobart. Four strips return the cornice around it.
            for cx, cy, width, length in [
                (-0.38, 0.75, 20.84, 39.6),
                (-0.38, 51.38, 20.84, 1.86),
                (-10.44, 35.5, 0.72, 29.9),
                (8.02, 35.5, 4.04, 29.9),
            ]:
                f.block(cx, cy, 7.49, width, length, 0.77, WHITE)
                f.block(cx, cy, 8.26, width - 0.27, length - 0.27, 0.122, 173)
            f.block(-2.04, 35.5, 0.12, 16.08, 29.9, 0.135, 173)
            f.block(6.07, 35.5, 0.13, 0.14, 29.9, 7.4, GLASS)
            for j in range(10):
                f.block(5.94, 22 + j * 3, 0.13, 0.21, 0.18, 7.4, WHITE)
        else:
            a.block(0, 0, 7.49, w, d, 0.77, WHITE)
            a.block(0, 0, 8.26, w - 0.37, d - 0.37, 0.122, 173)
        for g, b in faces(a, w, d):
            panel(g, 0, 0.32, 0.12, b - 0.64, 7.37, 20)
            n = round(b / 2.98)
            for i in range(n + 1):
                u = (i / n - 0.5) * (b - 0.36)
                g.block(u, 0.14, 0.12, 0.35, 0.48, 7.37, WHITE)
                if i < n:
                    g.block(u + (b - 0.36) / n * 0.5, 0.264, 0.12, 0.092, 0.11, 7.37, DARK)
            for z in [0.27, 3.06, 6.92]:
                g.block(0, 0.26, z, b - 0.39, 0.171, 0.116, DARK)
    for a, w, d in [(WEST, 21.8, 38.2), (EAST, 19.24, 37.1)]:
        a.block(0, 0, 8.25, w - 3.8, d - 3.8, 2.73, DARK)
        for g, b in faces(a, w - 3.8, d - 3.8):
            for k in range(round(b / 0.133)):
                x = k * 0.133 - b * 0.5 + 0.068
                panel(g, x, -0.049, 8.32, 0.038, 2.62, GREY)
    # Dockside pool room and fretwork screen.
    for j in range(13):
        x = -10 + j * 1.46
        for k in range(10):
            for s in [-1, 1]:
                h = 0.75 + k * 0.678
                f.face(
                    (x - 0.71, 52.102, h),
                    (x - 0.71, 52.102, h + 0.046),
                    (x + 0.71, 52.102, h + 0.046 + 0.5 * s),
                    (x + 0.71, 52.102, h + 0.5 * s),
                    STEEL,
                )
    a = f.child(15.04, -18.91)
    a.block(0, 10.4, 7.49, 10.3, 20.8, 0.77, WHITE)
    for j in range(8):
        a.block(0, j * 2.9 + 0.17, 7.21, 10.16, 0.23, 0.286, WHITE)
        a.block(0, j * 2.9 + 0.23, 7.19, 9.08, 0.063, 0.046, LIGHT)
        a.block(4.68, j * 2.9 + 0.17, 0.14, 0.48, 0.51, 7.35, WHITE)
    a.block(0, 10.4, 0.13, 10, 20.8, 0.075, 173)
    letters(a.child(2, 0, pi / 2), "WARDIAN", -0.03, 0, 7.665, 5.02, 0.42, COPPER)
    a.block(6.31, 1.4, 0.15, 2.61, 0.68, 1.42, WHITE)
    letters(a.child(6.31, 1.034, pi / 2), "WARDIAN", 0, 0, 0.86, 2.24, 0.31, DARK)
    letters(a.child(6.31, 1.034, pi / 2), "LONDON", 0, 0, 0.49, 1.22, 0.17, DARK)
    for i in [-1, 1]:
        x = i * 2.25
        a.lathe(x, 20.63, [(0.22, 1.46), (3.55, 1.46)], GLASS, 20)
        for z in [0.25, 1.43, 3.49]:
            a.lathe(x, 20.63, [(z, 1.48), (z + 0.11, 1.48)], COPPER, 20)
        for j in range(12):
            a.block(
                x + 1.46 * cos(j * pi / 6), 20.63 + 1.46 * sin(j * pi / 6), 0.23, 0.066, 0.066, 3.32, COPPER
            )
    for x, y in [
        (-7, -20.4),
        (1, -20.4),
        (8, -20.4),
        (11.47, -11.8),
        (17.5, -6.77),
        (29, -0.12),
        (35, -0.12),
    ]:
        planting(f, x, y, 0.16, 3.14, 0.91, rng)
        tree(f, x, y, 0.4, rng.uniform(4.3, 6.45), rng)
    f = f.child(0, 0, z=-8.13)
    f.block(-5.86, 35.43, 8.39, 6.2, 25.6, 0.12, WHITE)
    f.block(-5.86, 35.43, 8.51, 5.56, 25, 0.037, 167)
    for i in range(13):
        f.block(-5.86, 23.57 + i * 1.97, 8.55, 5.44, 0.039, 0.012, 188)
    for x in [-9.53, -1.5, 5.37]:
        for y in range(22, 50, 4):
            planting(f, x, y, 8.4, 1.12, 1.28, rng)
            if (y // 4) % 2:
                tree(f, x, y, 8.51, rng.uniform(2.38, 4.78), rng)
    for y in range(23, 49, 3):
        f.block(3, y, 8.4, 2.12, 0.84, 0.27, 180)
        f.block(3, y, 8.67, 2.07, 0.8, 0.17, WHITE)
        f.block(3.66, y, 8.84, 0.5, 0.76, 0.15, WHITE)


def hampton():
    # Long elevations share a full-height indented spine in polished metal.
    rng = Random(1762)
    first = 7.51
    rise = (214.5 - first) / 66
    for i, (x, y, w, d, rows) in enumerate([(5.15, 8.26, 23.9, 27.92, 66), (-8.9, -5.96, 24.8, 27.27, 56)]):
        f = HAMP.child(x, y, key=57400 + 10 * i)
        top = first + rows * rise
        for side, (a, b) in enumerate(faces(f, w, d)):
            central = side % 2 == 1
            panel(a, 0, 0.26, 0.1, b - 0.52, first - 0.1, 20)
            for j in range(11):
                xx = (j - 5) * (b - 0.56) / 10
                a.block(xx, 0.17, 0.1, 0.25, 0.41, first - 0.1, STEEL)
            for z in [0.24, 3.4, 6.92]:
                a.block(0, 0.16, z, b - 0.48, 0.29, 0.17, DARK)
            if central:
                course(a, 0, 0.01, first, 2.41, 0.15, top - first, DARK)
                for s in [-1, 1]:
                    a.block(s * 0.864, -0.09, first, 0.754, 0.51, top - first, ALLOY)
                    for j in [-1, 1]:
                        panel(a, s * 0.864 + j * 0.255, -0.36, first, 0.028, top - first, GREY)
            edge = 1.22 if central else 0
            m = b / 2 - edge
            n = round(m / 1.52)
            for sign in [-1, 1]:
                cx = sign * (m * 0.5 + edge)
                panel(a, cx, 0, first, m, top - first, DARK)
                for k in range(rows):
                    z = first + k * rise
                    crown = k >= rows - 6
                    for j in range(n):
                        u = sign * ((j + 0.5) * m / n + edge)
                        mat = rng.choice([GLASS, GLASS, BLUE, GLASS, ROOM, ROOM, 192, GLASS])
                        if j % 4 == 1 and k % 7 != 4:
                            mat = BLUE if k % 3 else 179
                        if crown:
                            mat = BLUE if j % 4 else GLASS
                        panel(a, u, -0.039, z + 0.09, m / n - 0.053, rise - 0.19, mat)
                        if k % 5 == 2 and j % 3 == 2 and not crown:
                            panel(a, u, -0.056, z + rise * 0.6, m / n - 0.064, 0.092, STEEL)
                    if not crown:
                        a.block(cx, -0.121, z, m, 0.266, 0.267, DARK)
                        panel(a, cx, -0.267, z + 0.165, m, 0.102, ALLOY)
                    elif k == rows - 1:
                        a.block(cx, -0.078, top - 0.25, m, 0.278, 0.25, STEEL)
                for j in range(0, n + 1, 2):
                    u = sign * (edge + j * m / n)
                    if not central and sign < 0 and j == 0:
                        continue
                    a.block(u, -0.075, first, 0.063, 0.082, top - first, DARK)
        roof(f, w - 0.4, d - 0.4, top)
        g = f.child(0, (d * 0.5 if not i else -d * 0.5), pi if not i else 0)
        g.block(0, -1.4, 4.54, 12.8, 3.62, 0.41, DARK)
        g.block(0, -3.21, 4.65, 12.79, 0.1, 0.175, STEEL)
        for s in [-1, 1]:
            g.block(5.93 * s, -2.22, 0.18, 0.22, 0.22, 4.39, STEEL)
            g.lathe(s * 2, -0.44, [(0.17, 1.55), (4.54, 1.55)], GLASS, 16)
            for z in [0.23, 1.37, 4.22]:
                g.lathe(s * 2, -0.44, [(z, 1.58), (z + 0.143, 1.58)], STEEL, 16)
        letters(g.child(0, -3.28, pi / 2), "HAMPTON TOWER", 0, 0, 4.65, 5.83, 0.228, LIGHT)


def run():
    arrival()
    wardian(WEST, 21.8, 38.2, 50, 168.1)
    wardian(EAST, 19.24, 37.1, 55, 187.2)
    hampton()
