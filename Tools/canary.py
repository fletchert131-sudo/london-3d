"""The Canada Square group and Wood Wharf, aligned to the West India Docks."""

from math import cos, pi, sin, tau

from bank_forms import Frame
from lettering import letters
from mesh import tri
from wren import around, block, panel

EXCLUDE = {
    5986754,
    269726619,
    269726620,
    269726621,
    269726622,
    432777466,
    432777467,
    5986805,
    183242123,
    432780680,
    432780681,
    432780682,
    432780683,
    432780684,
    432985855,
    432985936,
    190714752,
    190714750,
    195382150,
    534219763,
}
ANGLE = -0.172
ONE = Frame(4510.85, -558, ANGLE, key=50600)
EIGHT = Frame(4655.35, -502.36, ANGLE, key=50601)
CITI = Frame(4617.5, -660.3, ANGLE, key=50602)
WEST = Frame(4548.33, -648.32, ANGLE, key=50603)
PARK = Frame(4820.91, -853.28, ANGLE, key=50604)
PAVILION = Frame(4555.93, -565.81, ANGLE, key=50605)

STEEL, DARK, GREY = 227, 228, 229
BLACK, SILVER, RED, LIGHT, CREAM = 178, 132, 219, 214, 222
MIRROR, BLUE, LOBBY, GLASS, OFFICES = 191, 188, 20, 12, 10


def roof_plant(f, x, y, z):
    g = f.child(x, y)
    g.block(0, 0, z, 3.6, 6.4, 1.17, GREY)
    for i in range(6):
        g.block(0, 0, z + 0.09 + 0.167 * i, 3.68, 6.48, 0.064, DARK)
    for u in (-1.5, 1.5):
        g.lathe(0, u, [(z + 1.16, 1.46), (z + 1.51, 1.37)], STEEL, 14)
        g.lathe(0, u, [(z + 1.51, 1.27), (z + 1.56, 1.28)], BLACK, 14)
        for i in range(-2, 3):
            g.block(0.4 * i, u, z + 1.56, 0.052, 2.41 - 0.17 * i * i, 0.046, GREY)


def lobby(f, w, h, label):
    """Paired revolving doors and narrow sidelights set below a suspended lintel."""
    panel(f, 0, 0, 0, w, h, LOBBY)
    for i in range(-12, 13):
        v = w * i / 24
        block(f, 0.02, v, 0.08, 0.112, 0.229, h - 0.08, STEEL)
        if i % 4 == 0 and abs(i) > 2:
            f.lathe(-0.64, v, [(0.06, 0.64), (0.47, 0.64), (0.86, 0.46), (h, 0.46)], GREY, 12)
            for z in (0.53, h - 0.45):
                f.lathe(-0.64, v, [(z, 0.58), (z + 0.166, 0.58)], STEEL, 12)
    for z in (3.71, 5.69, 7.62, 9.55, 11.48):
        if z < h:
            block(f, 0.014, 0, z, w, 0.263, 0.165, STEEL)
    block(f, 0, 0, 3.98, w * 0.48, 2.16, 0.246, DARK)
    block(f, -2.13, 0, 4.11, w * 0.48, 0.172, 0.63, STEEL)
    block(f, -2.197, 0, 4.14, w * 0.48, 0.12, 0.532, BLACK)
    letters(f, label, -2.333, 0, 4.23, min(9.2, w * 0.36), 0.337, LIGHT, weight=0.103)
    for u in (-3.55, 0, 3.55):
        f.lathe(-0.409, u, [(0.14, 1.423), (3.56, 1.423)], MIRROR, 18)
        for g in around(f.child(-0.409, u), 12, 1.421):
            g.block(0, 0, 0.14, 0.092, 0.077, 3.53, STEEL)
            for z in (0.21, 1.23):
                g.block(-0.046, 0, z, 0.077, 0.773, 0.058, SILVER)
        for z, m, dy in (
            (0.154, DARK, 0.125),
            (3.54, STEEL, 0.13),
            (3.669, LIGHT, 0.087),
            (3.753, DARK, 0.23),
        ):
            f.lathe(-0.409, u, [(z, 1.48), (z + dy, 1.48)], m, 18)
    for i in range(-5, 6):
        f.block(-1.797, i * w * 0.041, 3.924, 0.116, 1.039, 0.067, 123)
    for sign in (-1, 1):
        v = sign * w * 0.272
        block(f, -0.12, v, 0.142, 1.08, 0.49, 2.39, DARK)
        block(f, -0.56, v, 1, 0.933, 0.112, 1.28, STEEL)
        for j in range(6):
            block(f, -0.676, v, 1.22 + j * 0.144, 0.69 if j < 5 else 0.46, 0.024, 0.032, LIGHT)


def punched(f, w, n, b, t):
    """Stainless pressed surrounds and recessed split glazing. Share jambs vertically."""
    pitch = w / n
    panel(f, 0, 0, b, w, t - b, MIRROR)
    for j in range(n + 1):
        y = (j - n / 2) * pitch
        end = j == 0 or j == n
        dx = 1 if j == 0 else -1
        width = (pitch - 1.8) * (0.5 if end else 1)
        mid = y + (dx * width / 2 if end else 0)
        block(f, 0.025, mid, b, width, 0.233, t - b, STEEL)
        block(f, -0.206, mid, b, 0.032, 0.039, t - b, GREY)
        if j < n:
            block(f, 0.01, y + pitch / 2, b, 0.078, 0.092, t - b, DARK)
            for s in (-1, 1):
                block(f, 0, y + pitch / 2 + s * 0.92, b, 0.127, 0.148, t - b, DARK)
    z = b
    while z < t - 0.8:
        block(f, 0.02, 0, z, w, 0.211, min(1.31, t - z), STEEL)
        if z + 2.3 < t:
            panel(f, -0.08, 0, z + 1.96, w, 0.07, DARK)
            panel(f, -0.228, 0, z + 0.327, w, 0.038, GREY)
            panel(f, -0.241, 0, z + 1.211, w, 0.108, SILVER)
            f.face(
                (0, -w / 2, z + 1.318),
                (0, w / 2, z + 1.318),
                (-0.241, w / 2, z + 1.318),
                (-0.241, -w / 2, z + 1.318),
                STEEL,
            )
        z += 4.06
    block(f, 0.02, 0, t - 0.45, w, 0.304, 0.45, STEEL)


def one():
    f = ONE
    # Punched central face, two steps back to the corner, then the taller inner
    # storeys. The entrance transfer trusses sit below the first complete row.
    f.block(0, 0, 0.03, 50.24, 50.24, 16.51, DARK)
    f.block(0, 0, 16.54, 50.2, 50.2, 193.89 - 16.54, DARK)
    f.block(0, 0, 193.89, 49.61, 49.61, 16.11, GREY)
    for side, g in enumerate(around(f, 4, 29.58)):
        punched(g, 42.38, 14, 16.54, 194)
        for s in (-1, 1):
            punched(g.child(4.403, s * 23.183), 4.024, 2, 16.54, 193.87)
            punched(g.child(2.21, s * 21.19, -s * pi / 2), 4.42, 2, 16.54, 194)
            g.block(2.215, s * 21.12, 0, 4.43, 0.28, 16.64, STEEL)
        # Pick out occupied suites in short runs under the ceiling.
        for k in range(43):
            for j in range(14):
                if sin(7.3 * k + 2.1 * side + 0.83 * (j // 3)) > 0.56 and sin(3.1 * k + 3.5 * j) < 0.73:
                    panel(g, -0.042, (j - 6.5) * 42.38 / 14, 20.071 + 4.06 * k, 1.441, 0.092, 128)
                    if sin(3.91 * j + 1.1 * k) < -0.4:
                        panel(g, -0.034, (j - 6.5) * 42.38 / 14, 19.707 + 4.06 * k, 1.736, 0.419, 176)
        g.block(2.381, 0, 193.683, 4.762, 42.38, 0.311, GREY)
        # Open mechanical grilles behind the V braces.
        panel(g, 0.151, 0, 10, 42.4, 6.55, DARK)
        for z in range(7):
            block(g, 0.188, 0, 10.43 + 0.896 * z, 42.2, 0.55, 0.311, STEEL)
        for j in range(7):
            y = (j - 3) * 6.04
            for sign in (-1, 1):
                g.rail((-0.334, y + sign * 2.97, 10.231), (-0.334, y, 16.25), 0.691, STEEL)
            block(g, 0.21, y - 3.02, 9.82, 0.38, 0.88, 6.73, STEEL)
        block(g, 0.14, 0, 9.84, 42.53, 0.836, 0.526, STEEL)
        block(g, -0.55, 0, 9.76, 42.48, 0.105, 0.087, LIGHT)
        if side in (1, 3):
            lobby(g, 42.38, 9.87, "ONE CANADA SQUARE")
        else:
            panel(g, 0, 0, 0, 42.38, 10, LOBBY)
        for y in (-23.16, 23.16):
            block(g, 4.493, y, 0, 4.03, 0.278, 16.54, STEEL)
            for j in range(6):
                block(g, 4.26, y, 2.7 * j, 3.99, 0.091, 0.093, GREY)
        for y in range(-17, 18, 2):
            g.block(1.37, y, 194, 0.106, 0.112, 1.01, STEEL)
        g.block(1.37, 0, 194.96, 0.107, 34.1, 0.094, STEEL)
        upper = g.child(4.75, 0)
        punched(upper, 49.66, 16, 193.89, 210)
        block(upper, 0.02, 0, 209.51, 49.72, 0.39, 0.579, STEEL)
        for i in range(-6, 7):
            upper.block(2.41, i * 3.18, 210, 0.078, 0.068, 1.07, STEEL)
        upper.block(2.41, 0, 211.003, 0.065, 39.21, 0.078, STEEL)
        upper.block(1.243, 0, 210, 0.681, 4.11, 0.68, DARK)
        upper.rail((1.22, 0, 210.65), (-0.351, 0, 212.22), 0.221, STEEL)
        for s in (-1, 1):
            upper.rail((-0.35, 0, 212.22), (-0.76, s * 1.955, 212.59), 0.141, STEEL)
        # Vertical lights, catwalk and folded stainless seams on each sloping face.
        ridge = g.child(10.54, 0)
        panel(ridge, 0, 0, 210, 38.08, 2.41, 128)
        for j in range(-19, 20):
            block(ridge, 0.012, j, 210, 0.113, 0.193, 2.46, GREY)
        block(ridge, 0, 0, 212.24, 38.22, 0.24, 0.262, STEEL)

        def point(x, y, off=0):
            return (19.04 * (1 - x) - off, 19.04 * y, 234.66 - 22.21 * x)

        for i in range(-13, 14):
            u = i / 14
            ridge.rail(point(1, u, 0.066), point(abs(u), u, 0.066), 0.096, STEEL)
        for i in range(18):
            u, v = i / 18, (i + 1) / 18
            mat = STEEL if i % 5 else 176
            if i == 0:
                tri(ridge.p(*point(0, 0)), ridge.p(*point(v, v)), ridge.p(*point(v, -v)), mat, g.key)
            else:
                ridge.face(point(u, -u), point(u, u), point(v, v), point(v, -v), mat)
                ridge.rail(point(u, -u, 0.051), point(u, u, 0.051), 0.076, GREY)
        ridge.rail(point(1, -1), point(0, 0), 0.327, SILVER)
        ridge.rail(point(1, -1, 0.125), point(0, 0, 0.125), 0.074, 214)
    f.lathe(0, 0, [(233.92, 0.624), (234.54, 0.37)], GREY, 10)
    f.lathe(0, 0, [(234.54, 0.362), (235, 0.272)], 125, 10)


def pavilion():
    g = PAVILION
    g.block(0, 0, 0.085, 26.95, 47.96, 13.49, LOBBY)
    for side, r in enumerate(around(g, 4)):
        front = side % 2 == 0
        t = r.child(-13.46 if front else -23.961, 0)
        if side == 0:
            continue
        w = 47.92 if front else 26.92
        n = 24 if front else 14
        for j in range(n + 1):
            y = w * (j / n - 0.5)
            block(t, 0.087, y, 0.157, 0.106, 0.241, 13.36, STEEL)
            if j % 4 == 1:
                t.block(-0.29, y, 0.126, 0.479, 0.416, 13.43, STEEL)
        for z in (4.32, 9.07, 13.57):
            block(t, 0.071, 0, z - 0.474, w, 0.481, 0.494, GREY)
            block(t, -0.381, 0, z - 0.116, w, 0.38, 0.132, SILVER)
            block(t, -0.348, 0, z - 0.506, w, 0.062, 0.087, LIGHT)
        if side == 2:
            lobby(t.child(-0.3, 0), 28, 4.1, "PARK PAVILION")
    g.block(0, 0, 13.57, 27.77, 49.06, 0.303, STEEL)
    for y in (-10, 0, 10):
        roof_plant(g, -8.2, y, 13.873)


def soft_ring(f, x, y, r, z):
    return [
        f.p(s * (x - r) + r * cos(a + i * pi / 16), t * (y - r) + r * sin(a + i * pi / 16), z)
        for a, s, t in ((0, 1, 1), (pi / 2, -1, 1), (pi, -1, -1), (3 * pi / 2, 1, -1))
        for i in range(9)
    ]


def ribbon(f, x, y, r, z, h, mat, cap=False):
    from mesh import cap as lid
    from mesh import shell

    a = soft_ring(f, x, y, r, z)
    b = [(u, v, k + h) for u, v, k in a]
    shell(a, b, mat, f.key)
    if cap:
        lid([b], GREY, f.key)
        lid([a], DARK, f.key)


def rails(g, w, n, b, t, step):
    for j in range(n + 1):
        heavy = j % step == 0
        block(
            g,
            0.016,
            w * (j / n - 0.5),
            b,
            0.192 if heavy else 0.062,
            0.224 if heavy else 0.089,
            t - b,
            STEEL if heavy else GREY,
        )


def hsbc():
    g = EIGHT
    # The wide low dealing floors run behind the tower, towards North Dock.
    podium = g.child(-7.3, 3.91)
    ribbon(podium, 37.66, 33.79, 3, 0.08, 24.53, LOBBY, True)
    for i in range(5):
        ribbon(podium, 37.77, 33.90, 3, 5.4 + 4.06 * i, 2.58, STEEL)
    for i, r in enumerate(around(podium, 4)):
        d, w = (37.65, 61.58) if i % 2 == 0 else (33.79, 69.32)
        face = r.child(-d, 0)
        rails(face, w, 28, 0.14, 24.59, 7)
        if i == 1:
            lobby(face.child(-0.58, -7.3), 37.7, 10.98, "8 CANADA SQUARE")
    ribbon(g, 30.2, 29.87, 3.9, 24.61, 161.69, OFFICES, True)
    for i in range(6, 46):
        z = 0.3 + i * 4.06
        ribbon(g, 30.23, 29.9, 3.93, z - 0.212, 1.638, STEEL)
        ribbon(g, 30.27, 29.94, 3.97, z + 1.396, 0.126, GREY)
    ribbon(g, 30.23, 29.91, 3.93, 186.3, 13.19, STEEL)
    ribbon(g, 29.25, 28.93, 2.95, 186.3, 12.88, DARK)
    from mesh import shell

    shell(soft_ring(g, 30.23, 29.91, 3.93, 199.49), soft_ring(g, 29.25, 28.93, 2.95, 199.18), GREY, g.key)
    ribbon(g, 30.35, 30.03, 4.05, 198.81, 0.69, DARK)
    for z in (187.07, 190.12, 193.21, 196.31):
        ribbon(g, 30.26, 29.94, 3.96, z, 0.106, GREY)
    for i, r in enumerate(around(g, 4)):
        d, w = (30.2, 51.94) if i % 2 == 0 else (29.87, 52.6)
        t = r.child(-d, 0)
        rails(t, w, 36, 24.61, 198.81, 36)
        for j in range(1, 9):
            a = j * pi / 16
            t.block(3.9 - 3.895 * cos(a), w / 2 + 3.895 * sin(a), 24.61, 0.14, 0.097, 174.2, GREY)
        letters(t, "HSBC", -0.315, 12.07, 190.21, 15.96, 5.06, BLACK, weight=0.19, serif=True)
        panel(t, -0.289, 0, 190.21, 5.43, 5.06, SILVER)
        for sign in (-1, 1):

            def pt(y, z, t=t, sign=sign):
                return t.p(-0.39, sign * y, 192.74 + z)

            tri(pt(2.72, -2.53), pt(2.72, 2.53), pt(5.39, 0), RED, t.key)
            for k in (-1, 1):
                tri(pt(0, 0), pt(0, k * 2.53), pt(2.72, k * 2.53), RED, t.key)
        for y in (-22, 22):
            t.block(1.32, y, 198.32, 0.16, 0.16, 1.71, GREY)
            t.lathe(1.32, y, [(200.03, 0.141), (200.29, 0.134)], 125, 7)
    g.block(0, 0, 186.29, 44.7, 44.7, 4.71, GREY)
    g.block(0, 0, 191, 13.8, 31.98, 6, DARK)
    for x in (-17.1, -10.9, 10.9, 17.1):
        for y in (-14, -4.6, 4.6, 14):
            roof_plant(g, x, y, 191)
    for i in range(11):
        g.block(0, i * 2.8 - 14, 197, 13.33, 0.212, 0.411, STEEL)


def citi():
    f = CITI
    # The cluster steps twice into a re-entrant corner. Four broad fins
    # project from the inner prism and stop short of its glazed crown.
    f.block(0, 0, 0.078, 74.52, 60.62, 9.42, LOBBY)
    f.block(0, 0, 9.498, 67.32, 54.38, 43.56, GLASS)
    f.block(0, 0, 53.05, 62.84, 51.06, 144.11, 11)
    for side, r in enumerate(around(f, 4)):
        d, w = (35.15, 40.94) if side % 2 == 0 else (29.19, 49.95)
        g = r.child(-d, 0)
        if side == 3:
            lobby(r.child(-30.843, 0), 50, 10.61, "25 CANADA SQUARE")
        else:
            rails(r.child(-37.27 if side % 2 == 0 else -30.32, 0), w + 8, 32, 0.16, 9.49, 4)
        g.block(2.96, 0, 9.49, 5.921, w, 177.89, OFFICES)
        rails(g, w, 36, 9.53, 187.38, 3)
        for j in range(3, 47):
            z = 0.3 + 4.06 * j
            block(g, 0.021, 0, z, w, 0.13, 0.39, DARK)
            block(g, 0.017, 0, z + 0.435, w, 0.266, 0.092, GREY)
            if j in (14, 15, 27, 28, 43, 44):
                for k in range(5):
                    block(g, 0.012, 0, z + 0.564 + k * 0.64, w, 0.185, 0.293, GREY)
            for s in (-1, 1):
                g.block(2.53, s * (0.5 * w + 0.054), z, 5.03, 0.206, 0.235, GREY)
        for s in (-1, 1):
            block(g, -0.031, s * (w / 2 - 0.33), 9.54, 0.432, 0.441, 177.93, STEEL)
            g.block(1.84, s * (w / 2 + 0.12), 10.09, 0.198, 0.331, 176.72, DARK)
        top = r.child(-31.44 if side % 2 == 0 else -25.54, 0)
        tw = 51.14 if side % 2 == 0 else 62.95
        panel(top, 0, 0, 187.36, tw, 12.6, MIRROR)
        rails(top, tw, 34, 187.36, 200, 17)
        for j in range(12):
            block(top, 0, 0, 187.51 + j * 1.011, tw, 0.175, 0.115, GREY)
        block(top, 0.233, 0, 199.63, tw, 1.14, 0.364, STEEL)
        block(top, 0.394, 0, 196.842, tw, 0.44, 3.077, BLUE)
        panel(top, -0.178, 0, 190.55, 14.2, 6.48, DARK)
        letters(top, "CITI", -0.219, 0, 191.16, 10.4, 3.59, 137, weight=0.145)
        for j in range(10):

            def pt(k):
                a = k * pi / 10
                return (-0.29, 3.54 * cos(a), 195.048 + 1.68 * sin(a))

            top.rail(pt(j), pt(j + 1), 0.481, RED)
    f.block(0, 0, 197.157, 23.09, 32, 2.19, DARK)
    for s in (-1, 1):
        for j in (-2, -1, 0, 1, 2):
            roof_plant(f, s * 19.47, 8 * j, 197.16)
    # Foster's companion at 33 Canada Square, rounded corners with external
    # sunshades and an oversailing open roof frame above the linked podium.
    r = WEST
    ribbon(r, 32.83, 30.14, 6.02, 0.08, 9.52, LOBBY, True)
    ribbon(r, 32.87, 30.18, 6.06, 9.6, 58.22, GLASS, True)
    for i in range(3, 17):
        ribbon(r, 32.94, 30.25, 6.13, 0.3 + i * 4.06, 0.69, STEEL)
        ribbon(r, 33.28, 30.59, 6.47, 1.38 + i * 4.06, 0.133, GREY)
    for i, a in enumerate(around(r, 4)):
        d, w = (32.87, 48.24) if i % 2 == 0 else (30.18, 53.62)
        t = a.child(-d, 0)
        if i == 3:
            lobby(t.child(-0.23, 0), 44, 9.61, "33 CANADA SQUARE")
        rails(t, w, 32, 9.6, 67.82, 8)
        for y in range(-22, 23, 4):
            t.block(0.35, y, 67.82, 0.26, 0.212, 2.03, GREY)
            t.block(0.088, y, 69.76, 3.992, 0.211, 0.234, DARK)
        for y in (-w / 2, 0, w / 2):
            block(t, 0.071, y, 0.15, 0.611, 0.76, 9.46, STEEL)
    ribbon(r, 34.74, 32.05, 7.94, 69.64, 0.39, DARK)
    r.block(0, 0, 67.82, 43.95, 34.18, 2.21, GREY)
    for x in (-13, -5, 5, 13):
        roof_plant(r, x, 9, 70.03)


def wood_wharf():
    f = PARK
    f.lathe(0, 0, [(0.07, 20.15), (10.98, 20.15)], LOBBY, 56)
    for s in around(f, 32, 20.25):
        s.block(0, 0, 0.18, 0.285, 0.172, 10.8, STEEL)
    for z in (5.01, 10.39):
        f.lathe(0, 0, [(z, 22.2), (z + 0.527, 22.2)], CREAM, 56)
    for s in around(f, 16, 21.21):
        s.lathe(0, 0, [(0.07, 0.333), (5.01, 0.333)], CREAM, 8)
    gate = f.child(0, 20.32, -pi / 2)
    lobby(gate, 16.33, 5.02, "ONE PARK DRIVE")

    def unit(a, r, z):
        return (r * cos(a), r * sin(a), z)

    def strip(a, b, r, s, z, t, m):
        f.face(unit(a, r, z), unit(b, r, z), unit(b, s, t), unit(a, s, t), m)

    def edge(a, r, s, z, t, m):
        f.face(unit(a, r, z), unit(a, s, z), unit(a, s, t), unit(a, r, t), m)

    # Below the projecting clusters the continuous loft balconies have
    # single, widely spaced ceramic partitions. The panes sit 2 m behind.
    for i in range(8):
        z = 10.92 + i * 3.603
        f.lathe(0, 0, [(z, 21.339), (z + 0.496, 21.339)], CREAM, 48)
        f.lathe(0, 0, [(z + 0.496, 19.21), (z + 3.603, 19.21)], MIRROR, 48)
        for k in range(48):
            a, b = k * tau / 48, (k + 1) * tau / 48
            strip(a, b, 21.23, 21.23, z + 0.487, z + 1.43, BLUE)
            strip(a, b, 21.25, 21.25, z + 1.43, z + 1.5, STEEL)
            if k % 3 == 0:
                edge(a, 19.16, 21.26, z + 0.49, z + 3.603, CREAM)
                strip(a, a + 0.033, 21.256, 21.256, z + 0.49, z + 3.603, CREAM)
            else:
                strip(a, a + 0.005, 19.23, 19.23, z + 0.49, z + 3.603, DARK)

    # The small, shifted angular windows turn into larger curved bays with
    # paired storeys and recessed double-height terraces above floor 32.
    z = 39.744
    for level in range(10, 58):
        bay = level >= 33
        n = 16 if bay else 24
        pitch = (205 - 39.744) / 48
        u = z + pitch
        for k in range(n):
            a = (k + 0.21) * tau / n
            b = a + tau / n
            if bay:
                kind = (k - (level - 33) // 2) % 4
                r = (22.18, 20.79, 18.95, 22.18)[kind]
                balcony = kind == 2
            else:
                kind = (k + (level % 2) * 2) % 4
                r = (21.86, 20.69, 21.86, 19.18)[kind]
                balcony = kind == 3
            # Glazing, recess side wall and a folded ceramic return with a
            # separate dark soffit. Deep recesses open to the balustrade.
            segments = 3 if bay else 1
            for j in range(segments):
                c = a + (b - a) * j / segments
                d = c + (b - a) / segments
                strip(c, d, r, r, z + 0.391, u, MIRROR if k % 3 else GLASS)
                if level < 57:
                    strip(c, d, 18.08, r, u - 0.018, u - 0.018, CREAM)
                strip(c, d, r + 0.083, r + 0.083, z, z + 0.391, CREAM)
                strip(c, d, 18.01, r + 0.083, z, z, GREY)
                strip(c, d, 18.01, r + 0.083, z + 0.39, z + 0.39, CREAM)
                strip((c + d) / 2, (c + d) / 2 + 0.006, r + 0.035, r + 0.035, z + 0.39, u, DARK)
                if balcony and (not bay or level % 2 == 1):
                    strip(c, d, r + 0.083, 21.99, z + 0.397, z + 0.397, CREAM)
                    strip(c, d, r + 0.083, 21.99, z + 0.023, z + 0.023, GREY)
                    strip(c, d, 21.99, 21.99, z + 0.023, z + 0.397, CREAM)
                    strip(c, d, 21.84, 21.84, z + 0.397, z + 1.299, BLUE)
                    strip(c, d, 21.84, 21.84, z + 1.299, z + 1.382, STEEL)
            strip(a, a + 0.022, r + 0.078, r + 0.078, z + 0.391, u, CREAM)
            strip(b - 0.014, b, r + 0.089, r + 0.089, z + 0.391, u, CREAM)
            prev = (kind - 1) % 4
            neighbor = (22.18, 20.79, 18.95, 22.18)[prev] if bay else (21.86, 20.69, 21.86, 19.18)[prev]
            if r != neighbor:
                edge(a, neighbor + 0.084, r + 0.084, z, u, CREAM)
            if not bay:
                strip(a + 0.091, a + 0.096, r + 0.026, r + 0.026, z + 0.391, u, DARK)
        z = u
    f.lathe(0, 0, [(39.742, 18.26), (204.64, 18.26)], DARK, 48)
    f.lathe(0, 0, [(204.64, 18.96), (204.99, 18.96)], GREY, 48)
    for k in range(16):
        a = (k + 0.21) * tau / 16
        r = (22.18, 20.79, 18.95, 22.18)[(k - 12) % 4]
        for j in range(3):
            b = a + j * tau / 48
            strip(b, b + tau / 48, 18.06, r + 0.122, 205, 205, CREAM)
            strip(b, b + tau / 48, r + 0.122, r + 0.122, 204.55, 205, CREAM)


CAMERAS = [
    ("Canary Wharf", (4218, -514, 252), (4617, -616, 110), 43),
    ("One Canada Square", (4499, -612, 1.95), (4506, -586, 7.56), 43),
    ("Canada Square Park", (4654, -582, 2.51), (4510, -558, 66.8), 77),
    ("The pyramid", (4433, -607, 246), (4511, -558, 207.2), 39),
    ("Canada Square towers", (4760, -791, 248), (4591, -559, 145), 41),
    ("South Dock", (4694, -925, 5.31), (4822, -850, 80.63), 74),
    ("One Park Drive", (4769, -903, 137.4), (4822, -847, 123.4), 43),
]


def run():
    one()
    pavilion()
    hsbc()
    citi()
    wood_wharf()
    dock_towers()


def dock_towers():
    """Only the mapped rising sections above the district's retained podiums."""
    for key, x, y, w, d, h, base, count in (
        (50606, 4600.73, -1096.91, 22.72, 49.39, 122, 9.7, 34),
        (50607, 4652.06, -1121.13, 32.11, 39.27, 147, 9.7, 42),
        (50608, 4894.12, -822.47, 21.55, 39.62, 149, 18.8, 37),
    ):
        ten = key == 50608
        g = Frame(x, y, ANGLE if ten else -0.121, key=key)
        top = h - 7.4
        g.block(0, 0, base, w - 2.7, d - 4.75, top - base, MIRROR)
        for i, f in enumerate(around(g, 4)):
            width, depth = (d, w) if i % 2 == 0 else (w, d)
            end = top if ten else top - (7.313 if i % 2 == 0 else 11.39)
            t = f.child(-depth / 2, 0)
            t.block(1.443, 0, base, 2.88, width - 4.92, end - base, OFFICES if ten else GLASS)
            for k in range(7):
                y = (k / 6 - 0.5) * (width - 5.03)
                block(t, 0.09, y, base, 0.261 if k % 3 else 0.636, 0.317, end - base, CREAM if ten else STEEL)
            for k in range(count):
                z = base + (top - base) * k / count
                if z > end - 0.201:
                    break
                panel(t, -0.107, 0, z, width - 4.92, 0.377, CREAM if ten else GREY)
                if i % 2 == 0 or ten:
                    for s in (-1, 1):
                        y = s * (width * 0.31 if ten else width * 0.154)
                        u = 5.143 if ten else 3.082
                        t.face(
                            (0.044, y - u / 2, z),
                            (0.044, y + u / 2, z),
                            (-1.316, y + u / 2, z),
                            (-1.316, y - u / 2, z),
                            GREY,
                        )
                        panel(t, -1.316, y, z, u, 0.319, CREAM if ten else STEEL)
                        panel(t, -1.246, y, z + 0.322, u, 0.899, BLUE)
                        panel(t, -1.258, y, z + 1.211, u, 0.076, STEEL)
            block(t, 0.04, 0, end - 0.407, width - 4.726, 0.419, 0.437, CREAM if ten else STEEL)
        if ten:
            g.block(0, 0, top, w - 1.88, d - 3.79, 6.663, GREY)
            g.block(0, 0, h - 0.831, w + 0.943, d + 0.181, 0.831, CREAM)
            for s in (-1, 1):
                g.block(0, s * (d / 2 - 0.48), top, w + 1.09, 0.951, 6.723, CREAM)
        else:
            g.block(0, 0, top, 14.12, d * 0.64, h - top, DARK)
            for i in range(3):
                g.block(0, 0, top + 0.188 + i * 3.218, 14.41, d * 0.64 + 0.28, 0.129, 137)
            for i in (-1, 1):
                for k in range(-2, 3):
                    g.block(7.115 * i, k * d * 0.1599, top, 0.133, 0.121, 7.4, STEEL)
                    g.block(k * 3.529, i * d * 0.321, top, 0.117, 0.169, 7.4, STEEL)
