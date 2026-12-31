"""Historic Greenwich riverfront. The four courts deliberately preserve the axis to Queen's House."""

from math import cos, pi, sin

from bank_forms import Frame
from lettering import letters
from mesh import cap, shell, tri
from shapely.geometry import Polygon
from wren import (
    ASH,
    EDGE,
    GILT,
    IRON,
    LEAD,
    OAK,
    PANE,
    SHADE,
    TRIM,
    around,
    block,
    fan,
    panel,
)

EXCLUDE = {
    15327162,
    1127317648,
    238208211,
    1031315329,
    43649840,
    1186104790,
    3206882,
    3206883,
    14291263,
    14291264,
    467806013,
    467808920,
    52868109,
    467806011,
    1105881559,
    1105881560,
    *range(1125965428, 1125965440),
    *range(1183675921, 1183675925),
    969672514,
    25608663,
}
COURT = Frame(5458.3, -2968.3, 0.49218, key=51600).child(18.6, 0)
SHIP = Frame(5201.28, -3015.65, -1.289, key=51605)


def clearance(g, w, d):
    return Polygon([g.p(x * w, y * d)[:2] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


SOUTH = Frame(5160.26, -2965.78, 1.916, key=51607)
NORTH = Frame(5219.83, -2599.86, 1.916 + pi, key=51608)
CLEARANCE = clearance(COURT.child(0, -17), 95, 105).union(clearance(SHIP, 48, 14))
for site in [
    clearance(COURT.child(2, -274), 19, 25),
    clearance(COURT.child(2, -278), 71, 5),
    clearance(SOUTH, 8, 8),
    clearance(NORTH, 8, 8),
]:
    CLEARANCE = CLEARANCE.union(site)


def order(g, x, y, z, h, r):
    g.block(x, y, z, r * 2.71, r * 2.71, 0.52 * r, SHADE)
    g.lathe(
        x,
        y,
        [
            (z + 0.51 * r, 1.26 * r),
            (z + 0.92 * r, r),
            (z + h - 1.44 * r, 0.84 * r),
            (z + h - 0.41 * r, 1.32 * r),
        ],
        TRIM,
        10,
    )
    g.block(x, y, z + h - 0.44 * r, 2.83 * r, 2.83 * r, 0.481 * r, TRIM)


def hip(g, w, d, z, h):
    a = w / 2
    b = d / 2
    v = (a - b) * 0.978
    for s in (-1, 1):
        g.face((-a, b * s, z), (a, b * s, z), (v, 0, z + h), (-v, 0, z + h), LEAD)
        tri(g.p(a * s, -b, z), g.p(a * s, b, z), g.p(v * s, 0, z + h), LEAD, g.key)
        for t in (-1, 1):
            g.rail((s * a, t * b, z), (s * v, 0, z + h), 0.197, EDGE)
        for j in range(-5, 6):
            g.rail((j * v / 5.41, s * b, z), (j * v / 5.41, 0, z + h), 0.096, EDGE)
    g.rail((-v, 0, z + h), (v, 0, z + h), 0.179, EDGE)


def lintel(g, w, h):
    for z, dy, d, m in (
        (0.17, 0.601, 0.322, SHADE),
        (0.71, 0.419, 0.464, TRIM),
        (h - 1.46, 0.536, 0.311, TRIM),
        (h - 0.978, 0.243, 0.496, SHADE),
        (h - 0.733, 0.316, 0.428, ASH),
        (h - 0.432, 0.431, 0.727, TRIM),
    ):
        block(g, 0.074, 0, z, w, d, dy, m)


def sash(g, y, z, w, h):
    panel(g, -0.026, y, z, w + 0.34, h + 0.26, SHADE)
    panel(g, -0.048, y, z + 0.112, w, h, PANE)
    for v in (-0.5, 0, 0.5):
        panel(g, -0.102, y + w * v, z + 0.089, 0.096 if v else 0.071, h + 0.088, TRIM)
    for u in (0.31, 0.62):
        panel(g, -0.119, y, z + 0.11 + u * h, w, 0.074, TRIM)
    block(g, 0.012, y, z - 0.101, w + 0.471, 0.292, 0.271, TRIM)
    block(g, 0.034, y, z + h + 0.164, w + 0.444, 0.253, 0.226, TRIM)


def entablature(g, w, rise):
    g.gable(-0.744, 0, 0, w * 0.5, rise, 0.84, TRIM)
    tri(g.p(-0.76, 0, rise - 0.38), g.p(-0.76, w * 0.416, 0.179), g.p(-0.76, -w * 0.416, 0.179), SHADE, g.key)
    g.block(-0.31, 0, -0.463, 1.27, w + 0.89, 0.469, TRIM)
    for s in (-1, 1):
        g.rail((-0.794, 0, rise), (-0.794, s * w * 0.5, 0), 0.417, TRIM)
        g.rail((-0.971, 0, rise - 0.233), (-0.971, s * w * 0.48, -0.148), 0.136, ASH)
        for j in range(7):
            g.block(
                -0.966,
                s * (j + 0.4) * w / 15.59,
                rise * (1 - (j + 0.4) / 7.795) - 0.429,
                0.132,
                0.232,
                0.241,
                TRIM,
            )


def elevation(g, w, h, n, formal=False, centre=False):
    lintel(g, w, h)
    step = w / n
    for j in range(n):
        y = (j + 0.5) * step - w * 0.5
        if centre and j == n // 2:
            fan(g, -0.034, y, 0.245, 1.47, 6.28, 0.346, OAK, 2)
            for k in (-1, 1):
                order(g, -0.893, y + k * 2.451, 0.14, h - 1.62, 0.599)
            entablature(g.child(-0.531, y, z=h - 1.15), 8.42, 1.96)
        else:
            sash(g, y, 1.83, 1.51, 2.681)
            sash(g, y, 6.29, 1.64, 3.862)
            if formal:
                for s in (-1, 1):
                    g.rail((-0.184, y, 11.264), (-0.184, y + s * 1.38, 10.61), 0.207, TRIM)
                block(g, 0.016, y, 5.89, 2.332, 0.358, 0.291, ASH)
        if h > 17:
            sash(g, y, h - 5.151, 1.41, 2.122)
        if formal:
            v = y - step / 2
            block(g, 0.032, v, 1.143, 0.706, 0.349, h - 2.664, TRIM)
            block(g, -0.17, v, h - 2.038, 1.119, 0.451, 0.561, TRIM)
        elif j % 3 == 1:
            block(g, 0.035, y - step / 2, 1.144, 0.447, 0.286, h - 2.647, TRIM)


def parapet(g, w):
    block(g, 0.107, 0, 0, w, 0.42, 0.304, TRIM)
    block(g, 0.163, 0, 1.076, w, 0.518, 0.177, TRIM)
    n = max(2, int(w / 0.662))
    for k in range(n):
        v = w * ((k + 0.5) / n - 0.5)
        block(g, 0.098, v, 0.284, 0.423 if k % 6 == 0 else 0.167, 0.359, 0.817, TRIM)


def river_court(sign):
    f = COURT.child(sign * 66.96, 40, key=51601 if sign < 0 else 51602)
    # Separate wings surround an open central court.
    for s in (-1, 1):
        t = f.child(0, s * 38.66)
        t.block(0, 0, 0.071, 52.86, 12.88, 18.81, ASH)
        hip(t, 52.88, 12.89, 18.881, 2.86)
        front = t.child(0, s * 6.441, -s * pi / 2)
        elevation(front, 52.87, 18.87, 13, True, True)
        parapet(front.child(0, 0, z=18.85), 53.08)
        for u in (-1, 1):
            edge = t.child(u * 26.44, 0, pi if u > 0 else 0)
            elevation(edge, 12.89, 18.88, 3)
            port = front.child(-0.29, u * 15.93)
            for k in (-1, 1):
                for a in (3.608, 6.098):
                    order(port, -0.519, k * a, 1.103, 13.917, 0.541)
            block(port, -0.108, 0, 15.028, 13.86, 1.12, 0.763, TRIM)
            entablature(port.child(-0.612, 0, z=16.141), 14.16, 2.51)
        for x in range(-21, 22, 7):
            t.block(x, 1.349, 20.04, 1.606, 1.431, 2.317, SHADE)
            t.block(x, 1.349, 22.317, 1.93, 1.746, 0.312, TRIM)
        side = f.child(15.91 * s, 0, pi / 2)
        side.block(0, 0, 0.071, 64.461, 15.17, 16.811, ASH)
        hip(side, 64.465, 15.174, 16.881, 2.936)
        face = f.child(s * 23.503, 0, pi if s > 0 else 0)
        elevation(face, 64.43, 16.877, 15, True, True)
        inside = f.child(s * 8.322, 0, pi if s < 0 else 0)
        elevation(inside, 64.43, 16.877, 15)
        parapet(face.child(0, 0, z=16.877), 64.55)
        for j in range(-4, 5):
            side.block(j * 6.791, 1.101, 18.56, 1.44, 1.69, 2.077, SHADE)
            side.block(j * 6.791, 1.101, 20.611, 1.644, 1.882, 0.25, TRIM)
        # Visible ends on the courtyard and the setbacks at the corners.
        inside = t.child(0, -s * 6.441, s * pi / 2)
        elevation(inside, 16.622, 16.558, 4)


def lantern(f, clock):
    f.block(0, 0, 13.183, 12.04, 12.04, 11.411, ASH)
    for g in around(f, 4, 6.021):
        fan(g, -0.02, 0, 14.763, 1.377, 4.291, 0.261, PANE, 3)
        for s in (-1, 1):
            block(g, 0.002, 4.631 * s, 14.341, 0.772, 0.427, 8.361, TRIM)
        entablature(g.child(-0.273, 0, z=21.07), 10.66, 2.67)
    f.lathe(
        0,
        0,
        [
            (24.02, 6.36),
            (24.62, 6.52),
            (25.09, 5.76),
            (26.91, 5.58),
            (27.42, 5.86),
            (27.8, 5.47),
            (34.32, 5.31),
            (34.91, 5.82),
            (35.14, 5.69),
        ],
        TRIM,
        32,
    )
    for j, g in enumerate(around(f, 12, 5.462)):
        panel(g, -0.121, 0, 27.98, 1.551, 5.948, IRON)
        for k in range(7):
            panel(g, -0.184, 0, 28.34 + k * 0.777, 1.546, 0.16, LEAD)
        for s in (-1, 1):
            order(g, -0.258, s * 1.084, 27.749, 6.818, 0.291)
        if j % 3 == 0:
            face = g.child(-0.683, 0, z=34.84)
            face.disk(-0.09, 0, 0, 1.416, TRIM)
            face.disk(-0.109, 0, 0, 1.201, GILT)
            face.disk(-0.161, 0, 0, 1.079, IRON)
            for k in range(12):
                a = k * pi / 6
                face.rail(
                    (-0.196, 0.849 * sin(a), 0.849 * cos(a)),
                    (-0.196, 0.964 * sin(a), 0.964 * cos(a)),
                    0.092,
                    GILT,
                )
            if clock:
                face.rail((-0.219, 0, 0), (-0.219, -0.494, 0.468), 0.097, GILT)
                face.rail((-0.219, 0, 0), (-0.219, 0.551, 0.604), 0.081, GILT)
            else:
                for s in (-1, 1):
                    face.rail((-0.217, 0, -0.81), (-0.217, s * 0.452, 0.51), 0.134, GILT)
    rib = [
        (35.106, 5.648),
        (35.81, 5.5),
        (36.92, 5.241),
        (38.12, 4.707),
        (39.41, 3.85),
        (40.36, 2.71),
        (41.18, 1.16),
    ]
    f.lathe(0, 0, rib, LEAD, 40)
    for i in range(20):
        a = i * pi / 10
        for j in range(1, len(rib)):
            z, r = rib[j - 1]
            t, w = rib[j]
            f.rail((r * cos(a), r * sin(a), z), (w * cos(a), w * sin(a), t), 0.131, EDGE)
    f.lathe(
        0,
        0,
        [
            (41.11, 1.133),
            (41.52, 1.284),
            (41.81, 0.871),
            (42.91, 0.674),
            (43.29, 0.89),
            (43.71, 0.452),
            (44.04, 0.091),
        ],
        GILT,
        16,
    )
    f.lathe(0, 0, [(44, 0.067), (45.611, 0.052)], GILT, 8)
    f.block(-0.388, 0, 44.93, 1.14, 0.073, 0.343, GILT)


def south_court(s):
    for y in (-28.78, -105.55):
        f = COURT.child(52.79 * s, y)
        f.block(0, 0, 0.061, 62.21, 20.361, 17.375, ASH)
        hip(f, 62.22, 20.361, 17.435, 4.58)
        for n in (-1, 1):
            g = f.child(0, n * 10.186, -n * pi / 2)
            elevation(g, 62.223, 17.437, 13, n == 1, n == -1)
            block(g, 0.028, 0, 17.411, 62.48, 0.676, 0.434, TRIM)
        g = f.child(s * 31.117, 0, pi if s > 0 else 0)
        elevation(g, 20.362, 17.436, 5, True, True)
    side = COURT.child(77.199 * s, -67.154, pi / 2)
    side.block(0, 0, 0.057, 56.43, 13.411, 15.52, ASH)
    hip(side, 56.432, 13.413, 15.577, 3.32)
    for u in (-1, 1):
        g = side.child(0, u * 6.708, -u * pi / 2)
        elevation(g, 56.47, 15.573, 13, False, True)
    # Open double colonnade frames Grand Square. Carry the north frontage
    # over the steps, with a separate high order on the Painted Hall side.
    for j in range(25):
        y = -15.411 - 4.283 * j
        for x in (17.919, 23.874):
            order(COURT, x * s, y, 0.96, 8.63, 0.498)
    for x in (18.01, 23.82):
        COURT.block(x * s, -66.98, 9.589, 1.42, 105.07, 0.96, TRIM)
        COURT.block(x * s, -66.98, 10.538, 1.84, 105.22, 0.371, SHADE)
    COURT.block(20.875 * s, -67, 0.056, 7.95, 106.61, 0.927, SHADE)
    COURT.block(20.875 * s, -67, 10.902, 7.92, 106.61, 0.791, TRIM)
    COURT.block(20.875 * s, -67, 11.682, 7.33, 106.41, 0.368, LEAD)
    for y in (-14.61, -119.54):
        g = COURT.child(28.16 * s, y, -pi / 2 if y > -50 else pi / 2)
        for j in range(-3, 4):
            if s * j == -3 and y > -50:
                continue
            order(g, 0.781, 3.337 * j, 0.93, 8.66, 0.493)
        g.block(1.54, 0, 0.079, 4.87, 22.178, 0.861, SHADE)
        g.block(1.54, 0, 9.542, 4.87, 22.178, 1.979, TRIM)
        for j in range(4):
            g.block(-1.041 - j * 0.336, 0, 0.071, 0.366, 22.016, 0.856 - 0.215 * j, ASH)
        parapet(g.child(0, 0, z=11.51), 22.272)
    lantern(COURT.child(28.086 * s, -28.64, key=51603 if s < 0 else 51604), s < 0)


def college():
    for s in (-1, 1):
        river_court(s)
        south_court(s)
    COURT.face((-16, -121, 0.113), (16, -121, 0.113), (16, 87, 0.113), (-16, 87, 0.113), 105)
    for s in (-1, 1):
        COURT.face((s * 16, 1, 0.112), (s * 39.48, 1, 0.112), (s * 39.48, 84, 0.112), (s * 16, 84, 0.112), 2)
    for j in range(9):
        COURT.block(0, -12 - j * 0.389, 0.116, 32.992, 0.419, 0.054 + j * 0.099, TRIM)
    COURT.block(0, -67.45, 0.105, 33.84, 104.21, 0.887, 105)


def drydock(f):
    def contour(radius, z):
        loop = []
        for side in (-1, 1):
            for k in range(13):
                a = (k / 12 - 0.5) * pi
                loop.append((side * (30.18 + radius * 1.391 * cos(a)), side * radius * sin(a), z))
            for k in range(1, 21):
                loop.append((side * (30.18 - 60.36 * k / 21), side * radius, z))
        return loop

    outer = contour(10.366, 2.979)
    glass = contour(6.263, 4.386)
    cap([[f.p(*p) for p in glass]], 191, f.key)
    for j, v in enumerate(outer):
        u = outer[j - 1]
        l, r = glass[j - 1], glass[j]
        f.face((*u[:2], 0.102), (*v[:2], 0.102), v, u, 191 if j % 8 else 188)
        f.face(u, v, r, l, 191)
        f.rail(u, r, 0.062, 227)
        f.rail(l, u, 0.124, 227)
        f.rail(u, (v[0] + (v[0] - u[0]) * 0.004, v[1], v[2]), 0.163, 227)
        f.rail((*v[:2], 0.116), v, 0.148, 227)
        f.rail((*v[:2], 0.242), (u[0] + (u[0] - v[0]) * 0.004, u[1], 0.242), 0.271, IRON)
    t = f.child(-6, 10.46, -pi / 2)
    block(t, 0, 0, 2.387, 12.41, 0.632, 0.644, IRON)
    letters(t, "CUTTY SARK", -0.668, 0, 2.5, 6.483, 0.384, 132, serif=True)
    for y in (-2.1, 0, 2.1):
        panel(t, -0.053, y, 0.16, 2.11, 2.247, 20)
        block(t, 0, y, 0.22, 0.084, 0.146, 2.279, 227)
        block(t, -0.116, y, 1.316, 2.11, 0.074, 0.089, 227)


def clipper(f):
    # Separate sections for the counter, tumblehome, open bulwarks and deck.
    profile = [
        (-35.25, 0.143, 9.11),
        (-32.1, 1.89, 8.84),
        (-27.58, 3.58, 8.48),
        (-21.55, 4.51, 8.01),
        (-14, 5.02, 7.84),
        (-5, 5.288, 7.667),
        (4, 5.361, 7.684),
        (16, 5.02, 7.886),
        (26.74, 4.37, 8.24),
        (30.11, 3.48, 8.52),
        (31.71, 1.977, 8.669),
        (32.36, 0.12, 8.674),
    ]
    outline = profile + [(x, -w, z) for x, w, z in reversed(profile)]
    rings = []
    for dz, r, fall in (
        (-3.81, 0.54, 0.95),
        (-2.977, 0.841, 0.55),
        (-2.27, 0.972, 0.22),
        (-1.019, 1, 0),
        (-0.871, 1.006, 0),
        (0, 1, 0),
        (0.799, 1.014, 0),
        (0.932, 1.036, 0),
    ):
        rings.append([f.p(x * (1 - 0.028 * fall), r * w, z + dz - fall) for x, w, z in outline])
    for i, m in enumerate((186, 178, 178, 132, 178, 178, 180)):
        shell(rings[i], rings[i + 1], m, f.key)
    for side in (-1, 1):
        for i, (x, y, z) in enumerate(profile[:-1]):
            u, v, k = profile[i + 1]
            f.rail((x, side * y * 1.03, z + 0.991), (u, side * v * 1.03, k + 0.991), 0.094, OAK)
            f.rail((x, side * y, z + 0.732), (u, side * v, k + 0.732), 0.069, GILT)
            f.rail((x, side * y, z), (x, side * y, z + 1.02), 0.112, IRON)
            if i in (0, 1, 2, 8, 9, 10):
                f.rail((x, side * y * 1.019, z + 0.384), (u, side * v * 1.019, k + 0.572), 0.084, GILT)
            for r in range(3):
                q = (r + 0.5) / 3
                f.rail(
                    (x + (u - x) * q, side * (y + (v - y) * q), z + (k - z) * q),
                    (x + (u - x) * q, side * (y + (v - y) * q), z + (k - z) * q + 0.97),
                    0.071,
                    IRON,
                )
            for j in range(6):

                def pt(t, b, x=x, y=y, z=z, u=u, v=v, k=k, side=side):
                    return x + t * (u - x), b * side * (y + t * (v - y)) / 6, z + t * (k - z)

                f.face(pt(0, j), pt(0, j + 1), pt(1, j + 1), pt(1, j), 186 if j % 2 else OAK)
    f.block(26.41, 0, 8.02, 7.01, 6.646, 1.612, 180)
    f.block(26.41, 0, 9.628, 7.19, 6.818, 0.144, 132)
    stern = f.child(30.019, 0, pi)
    block(stern, 0, 0, 8.109, 6.412, 0.431, 0.996, IRON)
    letters(stern, "CUTTY SARK", -0.474, 0, 8.601, 4.091, 0.33, GILT, weight=0.108, serif=True)
    letters(stern, "LONDON", -0.46, 0, 8.239, 1.577, 0.199, GILT)
    f.limb((-29, 0, 9.27), (-41.3, 0, 13.86), 0.413, 0.266, 132, 10)
    f.limb((-38.1, 0, 12.79), (-53.37, 0, 19.512), 0.281, 0.073, OAK, 9)
    for j in range(11):
        x = -41.302 - j * 1.17
        z = 13.86 + j * 0.52
        f.limb((x, 0, z), (x - 0.211, 0, z + 0.094), 0.273 - 0.013 * j, 0.273 - 0.013 * j, IRON, 8)
    for s in (-1, 1):
        for x, z in ((-53.37, 19.51), (-49.73, 17.881), (-41.29, 13.877)):
            f.rail((x, 0, z), (-28.11, s * 3.648, 8.391), 0.043, IRON)
        f.rail((-35.419, 0.111 * s, 8.761), (-37.71, 0.483 * s, 10.81), 0.274, TRIM)
        f.rail((-37.71, 0.483 * s, 10.81), (-38.36, 0.612 * s, 11.03), 0.19, GILT)
    for x, w in ((-11.72, 7.3), (6.61, 8.83), (17.46, 5.2)):
        f.block(x, 0, 7.66, w, 3.59, 2.16, 180)
        f.block(x, 0, 9.788, w + 0.314, 3.839, 0.17, 132)
        for s in (-1, 1):
            for i in range(4):
                f.block(x + (i - 1.5) * w * 0.222, 1.793 * s, 8.551, w * 0.142, 0.121, 0.711, 191)
        f.block(x, 0, 9.951, 2.117, 1.529, 0.18, LEAD)
        for j in range(-2, 3):
            f.block(x + j * 0.39, 0, 10.109, 0.106, 1.547, 0.081, 132)
    for x in (-23, 10, 23.52):
        for s in (-1, 1):
            f.lathe(x, s * 3.013, [(8.061, 0.224), (8.958, 0.21), (9.05, 0.416), (9.408, 0.416)], 132, 8)


def rig(f, x, height, width, index):
    deck = 7.87
    foot = x - 0.024 * (height - deck)

    def mast(z):
        return foot + 0.024 * (z - deck)

    h1 = deck + (height - deck) * 0.425
    h2 = deck + (height - deck) * 0.746
    for b, t, r, m in ((deck, h1, 0.418, 132), (h1 - 0.48, h2, 0.283, OAK), (h2 - 0.31, height, 0.17, IRON)):
        f.limb((mast(b), 0, b), (mast(t), 0, t), r, r * 0.692, m, 10)
        for i in range(1, 6):
            z = b + (t - b) * i / 6
            f.lathe(mast(z), 0, [(z, r * 1.07), (z + 0.137, r * 1.073)], IRON, 8)
    for z, w in ((h1, 3.23), (h2, 1.79)):
        f.block(mast(z), 0, z - 0.198, w * 0.682, w, 0.193, IRON)
        for j in range(-2, 3):
            f.block(mast(z) + 0.611, j * w * 0.24, z, 0.061, 0.059, 0.764, IRON)
        f.block(mast(z) + 0.626, 0, z + 0.744, 0.065, w, 0.079, IRON)
    for j, k in enumerate((0.309, 0.478, 0.586, 0.706, 0.829, 0.939)):
        if index == 2 and not j:
            continue
        z = deck + k * (height - deck)
        u = mast(z) - 0.451
        r = width * (1.04 - k * 0.591)
        v = 0.177 - 0.017 * j
        for sign in (-1, 1):
            f.limb((u, 0, z), (u, r * sign, z + 0.289), v, 0.052, IRON, 8)
            f.rail(
                (u, r * sign, z + 0.289), (mast(min(height, z + 5.61)), 0, min(height, z + 5.61)), 0.039, IRON
            )
            f.rail((u, r * sign, z + 0.289), (mast(z) + 5.71, sign * 3.977, 9.14), 0.029, IRON)
            f.rail((u, r * sign, z + 0.289), (u, r * 0.79 * sign, z - 0.883), 0.027, IRON)
            f.rail((u, r * 0.79 * sign, z - 0.883), (u, 0, z - 0.76), 0.027, IRON)
    for s in (-1, 1):
        # Shrouds fan out at the chain plates. Short transverse ratlines
        # taper toward each top, keeping a continuous climbing ladder.
        for j in range(6):
            f.rail(
                (foot + (j - 2.5) * 0.786, s * 4.419, 8.65),
                (mast(h1) + (j - 2.5) * 0.29, s * 1.452, h1),
                0.047,
                IRON,
            )
            f.rail((foot + 0.417 * j, s * 4.049, 8.61), (mast(h2) + 0.081 * j, s * 0.718, h2), 0.033, IRON)
        for j in range(25):
            t = j / 25
            y = s * (4.419 - 2.967 * t)
            z = 8.65 + (h1 - 8.65) * t
            w = 1.965 - 1.24 * t
            u = foot + (mast(h1) - foot) * t
            f.rail((u - w, y, z), (u + w, y, z), 0.031, IRON)
        for j in range(3):
            z = (height, h2, h1)[j]
            t = (-53.34 + 5 * j, 0, 19.49 - 2.466 * j) if index == 0 else (x - 19.44, s * 0.238, z - 6.31)
            f.rail((mast(z), s * 0.129, z), t, 0.044, IRON)
    f.lathe(mast(height), 0, [(height - 0.189, 0.092), (height + 0.214, 0.087)], GILT, 8)
    if index == 2:
        f.limb((foot, 0, 13.18), (31.334, 0, 14.034), 0.166, 0.083, OAK, 8)
        f.limb((mast(h1), 0, h1), (30.18, 0, h1 + 3.133), 0.127, 0.074, OAK, 8)
        f.rail((31.33, 0, 14.034), (30.18, 0, h1 + 3.133), 0.033, IRON)
        f.rail((31.33, 0, 14.034), (mast(h2), 0, h2), 0.034, IRON)
        tri(f.p(x, 0, height), f.p(x, 0, height - 1.13), f.p(x + 2.93, 0, height - 0.742), 226, f.key)


def queens_house():
    f = COURT.child(1.87, -278.05, key=51606)
    # The north terrace and lawn steps stand forward of the house. The thin
    # colonnades continue towards the school wings behind the garden front.
    f.block(0, 0, 0.081, 35.139, 35.801, 8.131, TRIM)
    f.block(0, 2.194, 8.15, 35.133, 31.402, 6.209, 222)
    f.block(0, 22.07, 0.077, 35.136, 8.063, 2.727, TRIM)
    for s in (-1, 1):
        f.block(13.188 * s, -15.121, 8.121, 8.754, 5.568, 6.249, 222)
        for j in range(-2, 3):
            sash(f.child(17.58 * s, 0, pi if s > 0 else 0), j * 6.069, 3.452, 1.454, 3.007)
            sash(f.child(17.58 * s, 0, pi if s > 0 else 0), j * 6.069, 9.127, 1.454, 2.979)
        g = f.child(0, 17.912 * s, -s * pi / 2)
        for j in range(-3, 4):
            y = (-14.431, -9.421, -4.104, 0, 4.104, 9.421, 14.431)[j + 3]
            if j == 0 and s > 0:
                fan(g, -0.057, 0, 2.799, 0.81, 3.393, 0.185, 191, 2)
                fan(g, -0.057, 0, 9.217, 0.671, 2.653, 0.141, PANE, 2)
            else:
                sash(g, y, 3.337, 1.491, 3.204)
                t = g.child(4.393 if s < 0 and abs(j) < 2 else 0, y)
                sash(t, 0, 9.136, 1.453, 2.979)
                block(t, 0.038, 0, 12.481, 2.198, 0.472, 0.225, TRIM)
        for i in range(1, 10):
            block(g, 0.034, 0, 2.934 + i * 0.517, 35.252, 0.088, 0.047, ASH)
        block(g, 0.052, 0, 8.021, 35.423, 0.264, 0.266, TRIM)
        g = f.child(0, 26.107 * s, -s * pi / 2)
        if s > 0:
            f.block(0, 27.281, 0.057, 4.503, 2.551, 2.761, TRIM)
            fan(g, -2.568, 0, 0.154, 0.711, 1.667, 0.139, IRON, 2)
            for sign in (-1, 1):
                parapet(g.child(0, sign * 10.351, z=2.713), 14.222)
                for j in range(16):
                    y = sign * (2.373 + 0.286 * j)
                    h = 2.806 - 0.166 * j
                    block(g, 0.061, y, 0.078, 0.298, 2.464, h - 0.077, TRIM)
                    block(g, -2.205, y, h, 0.143, 0.161, 0.912, ASH)
                g.rail((-2.329, sign * 2.247, 3.823), (-2.329, sign * 6.789, 1.174), 0.217, TRIM)
        for y in (11.611, -10.612):
            t = f.child(10.947 * s, y)
            t.block(0, 0, 14.912, 2.969, 2.551, 3.244, TRIM)
            t.block(0, 0, 18.13, 3.273, 2.864, 0.356, ASH)
            for k in (-1, 0, 1):
                t.lathe(k * 0.713, 0, [(18.438, 0.223), (18.912, 0.258)], EDGE, 8)
        a = f.child(44.751 * s, 0)
        for v in (-1, 1):
            for j in range(-9, 10):
                order(a, 2.818 * j, 3.468 * v, 0.683, 5.914, 0.281)
            a.block(0, 3.47 * v, 6.581, 54.381, 1.031, 0.623, ASH)
            a.block(0, 3.47 * v, 7.178, 54.492, 1.232, 0.191, TRIM)
        a.block(0, 0, 0.072, 54.524, 9.211, 0.643, ASH)
        a.block(0, 0, 7.217, 54.567, 8.552, 0.212, TRIM)
        hip(a, 54.562, 8.545, 7.404, 0.712)
    f.block(0, 0, 14.264, 35.824, 36.446, 0.551, TRIM)
    f.block(0, 0, 14.758, 35.699, 36.371, 0.241, LEAD)
    for i, g in enumerate(around(f, 4)):
        t = g.child(-17.563 if i % 2 == 0 else -17.902, 0)
        block(t, 0.094, 0, 14.437, 35.983, 0.644, 0.268, TRIM)
        parapet(t.child(0, 0, z=14.812), 35.892)
    f.block(0, -17.447, 8.017, 17.651, 1.572, 0.422, TRIM)
    for i in range(6):
        order(f, 3.351 * (i - 2.5), -17.331, 8.399, 5.916, 0.282)
    parapet(f.child(0, -18.093, pi / 2, z=8.221), 17.438)


def tunnel(f):
    # Matched lift rotundas face away from the river. Glazing tapers in
    # curved gores to a louvred white cupola and copper finial.
    f.lathe(0, 0, [(0.066, 7.163), (0.948, 7.189), (1.021, 7.142), (5.636, 7.128)], 196, 48)
    f.lathe(0, 0, [(0.136, 7.288), (0.754, 7.266), (0.837, 7.14)], SHADE, 48)
    f.lathe(0, 0, [(5.469, 7.143), (5.593, 7.317), (5.883, 7.389), (6.041, 7.061), (6.246, 7.037)], 228, 48)
    for j, g in enumerate(around(f, 14, 7.131)):
        if j == 0:
            continue
        panel(g, -0.014, 0, 1.434, 2.292, 3.321, 174)
        for s in (-1, 1):
            block(g, 0.137, s * 1.218, 1.321, 0.159, 0.22, 3.523, 196)
        block(g, 0.029, 0, 4.779, 2.569, 0.208, 0.114, 196)
    block(f, -6.369, 0, 0.128, 5.994, 1.357, 5.561, 199)
    block(f, -6.894, 0, 5.518, 6.251, 1.013, 0.419, 228)
    block(f, -7.673, 0, 4.078, 3.483, 0.148, 1.192, 174)
    panel(f, -7.86, 0, 4.284, 3.192, 0.858, IRON)
    letters(f, "GREENWICH", -7.903, 0, 4.729, 2.654, 0.238, TRIM, serif=True)
    letters(f, "FOOT TUNNEL", -7.91, 0, 4.414, 2.566, 0.181, TRIM, serif=True)
    for s in (-1, 1):
        g = f.child(-7.749, s * 1.242)
        panel(g, -0.038, 0, 0.168, 2.076, 3.431, IRON)
        for k in (-1, 1):
            block(g, 0.034, 0.999 * k, 0.154, 0.223, 0.281, 3.611, 199)
        block(g, 0.012, 0, 3.498, 2.319, 0.272, 0.212, 199)
        for k in range(8):
            block(g, -0.031, (k - 3.5) * 0.226, 0.21, 0.042, 0.041, 3.247, 228)
        g.disk(-0.171, 1.064 * s, 4.606, 0.191, 228)
        g.disk(-0.194, 1.064 * s, 4.606, 0.131, 137)

    def point(j, k):
        a = j * pi / 20
        b = k * 0.238
        r = 6.942 * cos(b)
        return r * cos(a), r * sin(a), 6.217 + 5.78 * sin(b)

    for j in range(40):
        for k in range(6):
            a, b, c, d = point(j, k), point(j + 1, k), point(j + 1, k + 1), point(j, k + 1)
            f.face(a, b, c, d, 191 if j % 6 else 188)
            f.rail(a, d, 0.064, 227)
            f.rail(a, b, 0.061, 227)
    f.lathe(0, 0, [(11.821, 1.032), (11.969, 1.169), (12.091, 0.935), (13.422, 0.948)], 228, 20)
    for g in around(f, 12, 0.927):
        block(g, 0.056, 0, 12.022, 0.127, 0.119, 1.443, TRIM)
        for k in range(5):
            block(g, 0.029, 0, 12.213 + k * 0.217, 0.493, 0.079, 0.101, TRIM)
    f.lathe(0, 0, [(13.376, 0.943), (13.528, 1.21), (13.637, 1.177), (13.704, 0.898)], TRIM, 20)
    f.lathe(0, 0, [(13.681, 0.915), (14.054, 0.806), (14.362, 0.441), (14.434, 0.128)], LEAD, 20)
    f.lathe(0, 0, [(14.418, 0.119), (14.681, 0.181), (14.816, 0.061), (15.481, 0.039)], 228, 8)


CAMERAS = [
    ("Maritime Greenwich", (5336, -2712, 118), (5453, -3004, 13), 38),
    ("Old Royal Naval College", COURT.p(0, 102, 2.08), COURT.p(0, -32, 13), 44),
    ("Painted Hall", COURT.p(6.5, 1.3, 1.96), COURT.p(-27.7, -21, 16.72), 58),
    ("Greenwich domes", COURT.p(-40, -101, 64), COURT.p(-1, -21, 26), 41),
    ("Cutty Sark", SHIP.p(-62, -56, 23), SHIP.p(-7, 0, 21), 46),
    ("Cutty Sark rigging", SHIP.p(32, -13, 27), SHIP.p(-21, 1, 21), 54),
    ("Cutty Sark bow", SHIP.p(-49, 13, 2.31), SHIP.p(-28, 0, 8.97), 56),
    ("Queen’s House", COURT.p(-2, -197, 8), COURT.p(2, -274, 7), 29),
    ("Greenwich foot tunnel", SOUTH.p(-24, 9, 3), SOUTH.p(0, 0, 6.4), 46),
]


def run():
    college()
    queens_house()
    tunnel(SOUTH)
    tunnel(NORTH)
    drydock(SHIP)
    clipper(SHIP)
    for i, (x, h, w) in enumerate(((-19.1, 47.71, 12.12), (0.32, 50.94, 13.29), (19.77, 38.74, 8.321))):
        rig(SHIP, x, h, w, i)
