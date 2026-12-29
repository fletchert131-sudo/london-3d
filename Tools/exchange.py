"""The Royal Exchange, Bank. The west elevation is tied to OSM way 367646970.
William Tite's eight-column front, side arcades and east tower follow Historic
England 1064713. Statuary and courtyard roof are interpretations at city scale.
"""

from math import sin, cos, pi, tau, atan2, hypot
from shapely.geometry import Polygon
from lettering import letters
from mesh import quad, loft, prism
from bank_forms import (
    court,
    STONE,
    PALE,
    FLUTE,
    RECESS,
    BRONZE,
    GOLD,
    GLASS,
    ROOF,
    SLATE,
    BLACK,
    IVORY,
    PANEL,
    TRIM,
)


def corinthian(frame, x, y, base=1.91, scale=1, detail=True, fluted=False):
    f = frame.child(x, y, z=base)
    k = scale

    def profile(points, mat=PALE, n=24):
        f.lathe(0, 0, [(h * k, r * k) for h, r in points], mat, n)

    f.block(0, 0, 0, 1.89 * k, 1.89 * k, 0.28 * k)
    profile(
        [
            (0.27, 0.91),
            (0.34, 0.925),
            (0.44, 0.91),
            (0.49, 0.80),
            (0.54, 0.796),
            (0.59, 0.85),
            (0.66, 0.845),
            (0.73, 0.724),
        ]
    )
    # Smooth tapered stone drums, with shallow joints visible at street height.
    shaft = []
    for i in range(10):
        z = 0.71 + i * 1.002
        r = 0.734 - 0.12 * (i / 10) ** 1.55
        rr = 0.734 - 0.12 * ((i + 1) / 10) ** 1.55
        shaft.extend([(z, r - 0.009), (z + 0.016, r), (z + 0.98, rr)])
    shaft.append((10.73, 0.614))
    if fluted:
        # A real concave section with 24 hollows and narrow flats between them.
        rings = []
        for h, r in shaft:
            end = min(1.0, (h - 0.71) * 5, (10.73 - h) * 5)
            row = []
            for i in range(24):
                for t, inset in [(-0.44, 0), (-0.26, 0.029), (0, 0.043), (0.26, 0.029), (0.44, 0)]:
                    a = tau * (i + t) / 24
                    R = (r - inset * end) * k
                    row.append(f.p(R * cos(a), R * sin(a), h * k))
            rings.append(row)
        loft(rings, FLUTE, f.key)
    else:
        profile(shaft, FLUTE, 32 if detail else 24)
    profile(
        [
            (10.67, 0.61),
            (10.74, 0.675),
            (10.825, 0.66),
            (10.84, 0.601),
            (11.24, 0.638),
            (11.65, 0.73),
            (11.89, 0.858),
            (12.03, 0.88),
            (12.12, 0.82),
        ],
        STONE,
    )
    # Two staggered tiers of folded acanthus with a leaf vein and a curled tip.
    for tier in range(2):
        for i in range(8):
            leaf = f.child(0, 0, (i + tier * 0.5) * pi / 4)
            z = 10.81 + tier * 0.48
            rows = []
            for dx, h, w, ridge in [
                (0.561, 0, 0.095, 0.028),
                (0.659, 0.21, 0.213, 0.067),
                (0.70, 0.39, 0.175, 0.064),
                (0.76, 0.55, 0.135, 0.05),
                (0.87, 0.58, 0.106, 0.055),
                (0.91, 0.49, 0.037, 0.01),
            ]:
                rows.append(
                    [
                        leaf.p(k * (dx + tier * 0.07 + (ridge if t == 0 else 0)), k * t * w, k * (z + h))
                        for t in (-1, 0, 1)
                    ]
                )
            for a, b in zip(rows, rows[1:]):
                for j in (0, 1):
                    quad(a[j], a[j + 1], b[j + 1], b[j], PALE, f.key)
            if detail:
                leaf.rail(
                    (0.7 * k, 0, (z + 0.13) * k),
                    ((0.91 + 0.07 * tier) * k, 0, (z + 0.54) * k),
                    0.027 * k,
                    PALE,
                )
    for i in range(4):
        g = f.child(0, 0, pi * i / 2)
        for sign in [-1, 1]:
            g.ball(0.702 * k, sign * 0.73 * k, 11.94 * k, 0.17 * k, 0.18 * k, 0.19 * k, PALE, 9, 5)
            g.ball(0.851 * k, sign * 0.73 * k, 11.94 * k, 0.037 * k, 0.101 * k, 0.103 * k, STONE, 7, 4)
        g.ball(0.86 * k, 0, 12.09 * k, 0.1 * k, 0.132 * k, 0.097 * k, PALE, 7, 4)
    for z, w, h in [(12.08, 1.765, 0.13), (12.21, 1.91, 0.12), (12.33, 2.03, 0.17)]:
        f.block(0, 0, z * k, w * k, w * k, h * k, PALE)


def relief(f):
    # The high relief is a miniature in its own right. Vary the poses across the
    # slope, from standing figures at the centre to reclining groups at the ends.
    # Ring centres are measured from the top of the lower cornice.
    for j in range(-8, 9):
        n = abs(j)
        sign = 1 if j >= 0 else -1
        y = j * 1.465 + (0.121 * sin(2.4 * j) if n else 0)
        g = f.child(-9.951, y, z=18.147)
        top = [3.575, 3.125, 2.832, 2.454, 2.11, 1.747, 1.329, 1.006, 0.628][n] - (
            0.134 if j in (-1, 2, 4, -5, 7) else 0
        )
        scale = min(1.0, 0.59 + top * 0.165)
        h = 0.212 * scale
        # Hip and shoulder turn into the composition as the groups descend.
        yc = -sign * [0, 0.055, 0.02, 0.155, 0.218, 0.34, 0.42, 0.493, 0.584][n] + 0.12 * sin(j * 3.8)
        hip = sign * [0, 0.11, 0.045, 0.201, 0.181, 0.213, 0.247, 0.28, 0.111][n]
        chest = top - 2.42 * h
        waist = max(0.195, chest - 0.893 * scale)
        if n > 4:
            waist = max(0.156, (chest - 0.181) * 0.51)
        face = yc + 0.071 * sin(j * 1.8)

        def part(x, y, z, a, b, c, m=PALE):
            g.ball(x, y, z, a, b, c, m, 10, 6)

        def link(a, b, r, u, m=PALE):
            g.limb(a, b, r * scale, u * scale, m, 10)

        # Clavicles, neck, turned heads and carved curls.
        part(-0.038, yc, chest - 0.041, 0.207 * scale, 0.379 * scale, 0.184 * scale)
        link((0, yc, chest), (-0.105, face, top - h), 0.134, 0.106)
        part(-0.132, face, top - h, h * 0.83, h * 0.789, h)
        part(-0.226, face, top - h * 1.38, h * 0.49, h * 0.58, h * 0.586)
        part(-0.298, face + 0.032 * sin(j), top - h * 1.224, 0.052, 0.048, 0.061)
        for i in range(8):
            t = tau * i / 8
            part(
                -0.11 + 0.126 * cos(t) * scale,
                face + 0.136 * sin(t) * scale,
                top - h * (0.609 + 0.22 * cos(t)),
                0.069 * scale,
                0.079 * scale,
                0.088 * scale,
                STONE,
            )
        if n == 0:
            g.lathe(-0.11, 0, [(top - 0.133, 0.185), (top - 0.091, 0.203), (top - 0.012, 0.211)], PALE, 14)
            for i in range(8):
                g.block(
                    -0.11 + 0.167 * cos(i * pi / 4),
                    0.167 * sin(i * pi / 4),
                    top - 0.016,
                    0.077,
                    0.077,
                    0.087,
                    PALE,
                )
        # A continuous robe, fuller at the hem. Its pleats follow each twist.
        folds = []
        for k, (z, c, w, d) in enumerate(
            [
                (0.015, hip + 0.131 * sign, 0.477, 0.332),
                (0.169, hip + 0.067 * sign, 0.466, 0.328),
                (waist * 0.69, hip, 0.382, 0.296),
                (waist, hip, 0.318, 0.232),
                (waist * 0.71 + chest * 0.29, hip * 0.7 + yc * 0.3, 0.263, 0.196),
                (waist * 0.22 + chest * 0.78, hip * 0.22 + yc * 0.78, 0.334, 0.256),
                (chest, yc, 0.381, 0.215),
                (chest + 0.084 * scale, yc, 0.221, 0.169),
            ]
        ):
            if n >= 6 and k in (1, 2):
                continue
            row = []
            for i in range(36):
                theta = tau * i / 36
                drape = (
                    1
                    + (0.129 if k < 4 else 0.071) * sin(9 * theta + k * 0.38 + 0.587 * j)
                    + 0.087 * sin(5 * theta + j)
                )
                row.append(
                    g.p(-0.051 + d * scale * cos(theta) * drape, c + w * scale * sin(theta) * drape, z)
                )
            folds.append(row)
        loft(folds, PALE, f.key)
        for s in (-1, 1):
            # Bent knees, a trailing sandal, elbows and cupped hands.
            k = sign * (0.046 if n < 3 else 0.288 if n < 6 else 0.383)
            knee = (
                -0.219 + (0.043 * s),
                hip + s * 0.153 * scale + k,
                0.29 * waist if n < 3 else 0.578 * waist,
            )
            foot = (-0.104, hip + s * 0.192 * scale + k * (1.122 if n < 4 else 1.547), 0.069)
            link((-0.044, hip + s * 0.144 * scale, waist), knee, 0.196, 0.137, STONE)
            link(knee, foot, 0.128, 0.08)
            part(*foot, 0.216, 0.099, 0.076)
            shoulder = (-0.079, yc + 0.262 * scale * s, chest)
            elbow = (
                -0.223,
                yc + s * 0.527 * scale,
                max(0.197, chest + scale * (-0.255 + 0.231 * cos(j * 4.61 + s * 1.53))),
            )
            hand = (
                -0.365,
                yc + s * (0.493 + 0.269 * sin(j * 3 + s)) * scale,
                max(0.148, elbow[2] + scale * (0.338 * cos(j * 4 + s * 2))),
            )
            if n == 0:
                elbow = (-0.22, s * 0.545, chest - 0.154)
                hand = (-0.349, s * 0.834, chest + 0.066)
            if n > 5:
                hand = (-0.289, yc + s * 0.423, 0.103 if s == sign else max(0.077, chest * 0.624))
            link(shoulder, elbow, 0.146, 0.101)
            part(*elbow, 0.105 * scale, 0.103 * scale, 0.103 * scale)
            link(elbow, hand, 0.102, 0.068)
            part(*hand, 0.089 * scale, 0.098 * scale, 0.085 * scale)
            if n == 0 and s > 0:
                link((-0.342, 0.84, 0.071), (-0.342, 0.834, 3.208), 0.037, 0.03, STONE)
                part(-0.342, 0.834, 3.218, 0.078, 0.081, 0.109)
        # Carved equipment, draped cloth and bundles at the feet.
        if n:
            for i in range(3):
                part(
                    -0.084,
                    -sign * (0.317 + i * 0.221),
                    0.096 + 0.041 * i,
                    0.198,
                    0.263,
                    0.099 + 0.029 * i,
                    STONE,
                )
            if j in (2, -3, 5, -6):
                g.disk(-0.302, -sign * 0.475, 0.443, 0.357, STONE)
                for i in range(13):
                    a = tau * i / 13
                    part(-0.341, -sign * 0.475 + 0.328 * cos(a), 0.443 + 0.328 * sin(a), 0.047, 0.085, 0.085)
            if j in (-1, 1, 3, -4, 4):
                for i in range(3):
                    g.block(-0.126, -sign * 0.572, 0.212 + 0.147 * i, 0.423, 0.445, 0.133, STONE, 0.12 * j)
            if n >= 5:
                part(-0.081, 0.598 * sign, 0.203, 0.216, 0.37, 0.182, STONE)


def porch(f):
    # Face is west. Positive x goes into the building. A 29.3 m pediment rises to 22.56 m.
    for i in range(12):
        x = -15.72 + i * 0.37
        f.block((x + 0.44) / 2, 0, 0.154 + i * 0.146, 0.44 - x, 30.14 - i * 0.071, 0.154, STONE)
        f.block(x + 0.022, 0, 0.154 + i * 0.146 + 0.129, 0.069, 30.14 - i * 0.071, 0.028, PALE)
    f.block(-5.53, 0, 1.82, 11.83, 29.3, 0.092, PALE)
    for i in range(8):
        y = (i - 3.5) * 3.84
        corinthian(f, -8.85, y)
        if i in (0, 7):
            for x in (-5.24, -1.63):
                corinthian(f, x, y, detail=False)
    for side in (-1, 1):
        for x in (-14.1, -12.4):
            f.block(x, side * 14.88, 0.15, 1.72, 0.69, 1.06 if x < -13 else 1.72, STONE)
            f.block(x, side * 14.88, 1.21 if x < -13 else 1.87, 1.76, 0.765, 0.11, PALE)
        f.rail((-15.51, side * 11.55, 1.33), (-11.38, side * 11.55, 2.942), 0.057, BLACK)
        for i in range(4):
            x = -15.4 + 1.27 * i
            f.rail((x, side * 11.55, 0.24 + 0.51 * i), (x, side * 11.55, 1.39 + 0.495 * i), 0.05, BLACK)
    # Recessed arched gates and radiating fanlights behind the columns.
    for y in (-8.52, 0, 8.52):
        f.block(-0.072, y, 1.91, 0.176, 6.04, 6.29, RECESS)
        f.disk(-0.14, y, 8.2, 3.021, RECESS, 48)
        f.arch(-0.55, y, 8.20, 3.04, 0.47, 0.6, PALE, 25)
        for s in (-1, 1):
            f.block(-0.264, y + s * 3.27, 1.9, 0.53, 0.45, 6.34, PALE)
            f.block(-0.31, y + s * 3.27, 7.92, 0.64, 0.81, 0.31, STONE)
        for i in range(-11, 12):
            f.block(-0.22, y + i * 0.254, 1.97, 0.10, 0.049, 6.16, BLACK)
        for z in (2.32, 4.15, 7.32, 8.11):
            f.block(-0.274, y, z, 0.126, 6.02, 0.092, BRONZE)
        for j in range(1, 16):
            f.rail(
                (-0.201, y, 8.2),
                (-0.201, y + 3 * cos(j * pi / 16), 8.2 + 3 * sin(j * pi / 16)),
                0.062,
                BRONZE,
            )
        f.block(-0.305, y, 2.1, 0.086, 0.082, 5.99, GOLD)
        for v in (-1.55, 1.55):
            f.block(-0.285, y + v, 2.16, 0.113, 2.515, 5.42, GLASS)
            for dx in (-1.27, 0, 1.27):
                f.block(-0.372, y + v + dx, 2.1, 0.071, 0.089, 5.65, TRIM)
            for z in (4.52, 6.88, 7.7):
                f.block(-0.377, y + v, z, 0.097, 2.56, 0.111, TRIM)
        f.block(-0.24, y, 12.16, 0.5, 6.78, 1.27, PANEL)
    # Shaded coffers, fascias and continuous dentils.
    for i in range(4):
        for j in range(10):
            f.block(-8.7 + 2.35 * i, (j - 4.5) * 2.72, 14.365, 2.07, 2.39, 0.092, STONE)
    for z, l, w, h, m in [
        (14.41, 10.15, 28.92, 0.44, STONE),
        (14.85, 10.31, 29.11, 0.135, PALE),
        (14.985, 10.22, 29.05, 0.32, STONE),
        (15.305, 10.41, 29.18, 0.17, PALE),
        (15.475, 10.10, 28.92, 1.176, STONE),
        (16.65, 10.43, 29.21, 0.18, PALE),
        (16.83, 10.39, 29.16, 0.3, STONE),
        (17.15, 10.69, 29.59, 0.288, PALE),
        (17.44, 10.79, 29.78, 0.175, STONE),
        (17.615, 10.89, 29.9, 0.24, PALE),
    ]:
        f.block(0.36 - l / 2, 0, z, l, w, h, m)
    for j in range(-38, 39):
        f.block(-10.136, j * 0.378, 16.80, 0.49, 0.183, 0.36, PALE)
    for s in (-1, 1):
        for i in range(25):
            f.block(-9.75 + i * 0.395, s * 14.58, 16.80, 0.18, 0.39, 0.36, PALE)
    f.gable(-9.8, 0, 17.85, 14.78, 4.68, 10.07, STONE)
    f.gable(-9.835, 0, 18.11, 13.14, 3.94, 0.093, PANEL)
    for s in (-1, 1):
        for x, w, z in [(-10.135, 0.31, 17.93), (-10.32, 0.157, 18.173), (-10.375, 0.207, 18.29)]:
            f.rail((x, s * 14.986, z), (x, 0, z + 4.34), w, PALE)
        for j in range(32):
            f.block(
                -10.04,
                s * (0.21 + j * 0.431),
                17.88 + 4.34 * (1 - (0.21 + j * 0.431) / 14.98),
                0.41,
                0.21,
                0.255,
                PALE,
            )
        f.face(
            (-10.47, 0, 22.71), (-10.47, s * 14.98, 18.31), (0.1, s * 14.98, 18.31), (0.1, 0, 22.71), SLATE
        )
    f.block(-10.11, 0, 17.889, 0.61, 28.6, 0.231, PALE)
    relief(f)
    letters(
        f,
        "ANNO.ELIZABETHAE.R.XIII.CONDITVM . ANNO.VICTORIAE.R.VIII.RESTAVRATVM",
        -9.772,
        0,
        15.624,
        26.33,
        0.436,
        GOLD,
        weight=0.124,
        serif=True,
    )
    f.lathe(-9.1, 0, [(22.10, 0.086), (30.23, 0.039)], IVORY, 10)
    f.ball(-9.1, 0, 30.266, 0.113, 0.113, 0.11, GOLD)
    # A folded Union flag, with the saltire and crosses formed in the shader.
    for k in range(18):

        def cloth(j, h):
            v = j / 18
            return (
                -9.1 - 0.47 * v + 0.124 * sin(13 * v + 1.45 * h),
                -0.055 - 2.75 * v,
                30.16 - 1.38 * h - 0.41 * v + 0.136 * sin(7 * v),
            )

        f.face(cloth(k, 0), cloth(k + 1, 0), cloth(k + 1, 1), cloth(k, 1), 140)


def arcade(f, length, count):
    step = length / count
    for j in range(count):
        y = (j + 0.5) * step
        r = 0.352 * step
        for z, h, w, m in [
            (0.26, 5.12, r * 2, GLASS),
            (5.37, 0.35, r * 2, BLACK),
            (5.72, 1.68, r * 2, GLASS),
            (11.85, 3.91, 2.12, GLASS),
            (18.13, 1.33, 1.54, GLASS),
        ]:
            f.block(-0.092, y, z, 0.22, w, h, m)
        f.disk(-0.182, y, 7.4, r, GLASS)
        f.arch(-0.49, y, 7.4, r, 0.32, 0.546, PALE, 13)
        for s in (-1, 1):
            f.block(-0.26, y + s * (r + 0.13), 0.15, 0.54, 0.25, 7.25, STONE)
            f.block(-0.23, y + s * 1.18, 11.68, 0.47, 0.24, 4.25, PALE)
        f.block(-0.319, y, 5.12, 0.17, 2 * r, 0.37, BRONZE)
        for x in [-0.64, 0, 0.64]:
            f.block(-0.235, y + x, 0.22, 0.07, 0.046, 4.92, TRIM)
        f.block(-0.323, y, 11.46, 0.63, 2.75, 0.258, PALE)
        f.block(-0.30, y, 15.82, 0.61, 2.76, 0.22, PALE)
        if j % 2 == 0:
            f.gable(-0.44, y, 16.045, 1.52, 0.638, 0.48, PALE)
        f.block(-0.322, y - step / 2, 10.73, 0.69, 0.66, 6.36, STONE)
        f.block(-0.356, y - step / 2, 16.72, 0.78, 0.855, 0.34, PALE)
    for z, w, h in [
        (0.2, 0.27, 0.19),
        (9.79, 0.623, 0.28),
        (10.37, 0.823, 0.37),
        (17.04, 0.83, 0.45),
        (17.64, 1.005, 0.31),
        (19.84, 0.69, 0.26),
    ]:
        f.block(-w / 2, length / 2, z, w, length, h, PALE)
    for j in range(count * 4):
        f.block(-0.722, (j + 0.5) * step / 4, 17.45, 0.332, 0.28, 0.224, STONE)


def hall(f):
    outline = [
        (0, -18.3),
        (18.4, -19.7),
        (74.7, -27.0),
        (78, -26.5),
        (81.2, -23.63),
        (82, -20.8),
        (82, 20.27),
        (81, 23.81),
        (78, 26.33),
        (73, 27.8),
        (0, 18.3),
    ]
    body = Polygon([f.p(x, y)[:2] for x, y in outline])
    prism(body, 0.06, 20.06, STONE, f.key, SLATE)
    for a, b in [(outline[0], outline[1]), (outline[1], outline[2]), (outline[-2], outline[-1])]:
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        arcade(f.child(*b, atan2(dx, -dy)), length, round(length / 4.6))
    # The shops continue around the eastern corners to the tower entrance.
    for a, b in zip(outline[2:9], outline[3:10]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        arcade(f.child(*b, atan2(dx, -dy)), length, max(1, round(length / 4.48)))
    back = f.child(82, 0, pi)
    for y in [-6.53, -2.26, 2.26, 6.53]:
        corinthian(back, -1.21, y, 0.38, 1.31, False)
    for z, w, h in [
        (0, 3.2, 0.38),
        (16.73, 2.65, 0.52),
        (17.25, 2.45, 1.54),
        (18.79, 2.98, 0.52),
        (19.31, 2.04, 1.7),
    ]:
        back.block(-w / 2, 0, z, w, 16.1, h, PALE)
    letters(back, "ROYAL EXCHANGE", -2.46, 0, 17.68, 11.4, 0.69, GOLD, serif=True)
    # West corner pavilions either side of the porch.
    for s in (-1, 1):
        for z in [1.27, 10.44, 15.91]:
            f.block(-0.14, s * 16.02, z, 0.31, 1.88, 3.66 if z > 10 else 6.11, GLASS)
            f.block(-0.34, s * 16.02, z - 0.18, 0.696, 2.24, 0.26, PALE)
        for y in (14.81, 17.63):
            f.block(-0.32, s * y, 0, 0.66, 0.82, 17.23, PALE)
        for z, w, h in [(9.42, 0.7, 0.41), (16.84, 0.8, 0.54), (17.61, 1.02, 0.42), (19.62, 0.54, 0.49)]:
            f.block(-w / 2, s * 16, z, w, 4.72, h, PALE)
        for j in range(7):
            x = 6 + 10.2 * j
            y = s * (16 + x * 0.104)
            for offset in (-0.81, 0.81):
                f.block(x + offset, y, 19.9, 0.675, 1.4, 2.11, STONE)
                f.block(x + offset, y, 22.01, 0.894, 1.61, 0.23, PALE)
            f.block(x, y, 21.32, 1.2, 1.12, 0.45, STONE)
    # Glazed iron roof over the internal court. Curved panes, ridge vent and ribs.
    f.block(38, 0, 20.02, 50, 28, 1.1, STONE)
    for i in range(21):
        x = 13 + i * 2.5
        for j in range(16):

            def pt(k, u):
                a = (k / 16 - 0.5) * pi * 0.82
                return (u, 13.99 * sin(a), 20.32 + 5.45 * cos(a))

            a, b = pt(j, x), pt(j + 1, x)
            if i < 20:
                f.face(a, b, pt(j + 1, x + 2.5), pt(j, x + 2.5), ROOF)
            f.rail(a, b, 0.136, BRONZE)
            if i in (0, 20):
                f.face(a, b, (x, b[1], 21), (x, a[1], 21), ROOF)
            if i == 0:
                f.rail(a, pt(j, 63), 0.071, BLACK)
    f.block(38, 0, 25.74, 51, 1.41, 0.407, BRONZE)
    f.block(38, 0, 26.147, 51.09, 1.62, 0.15, SLATE)


def clock(f):
    t = f.child(74, 0, pi)
    t.block(0, 0, 19.94, 12.73, 12.73, 5.16, STONE)
    for i in range(4):
        g = t.child(0, 0, i * pi / 2)
        for y in (-4.21, -3.37, 3.37, 4.21):
            g.block(-5.12, y, 25, 0.85, 0.564, 6.31, PALE)
        g.block(-5, 0, 25, 0.42, 10.27, 6.44, STONE)
        g.disk(-5.33, 0, 28.17, 2.23, BRONZE, 48)
        g.disk(-5.356, 0, 28.17, 2.031, IVORY, 48)
        for j in range(60):
            u, v = sin(j * pi / 30), cos(j * pi / 30)
            r = 1.46 if j % 5 == 0 else 1.84
            g.rail(
                (-5.39, u * r, 28.17 + v * r),
                (-5.39, u * 1.94, 28.17 + v * 1.94),
                0.08 if j % 5 == 0 else 0.035,
                BLACK,
            )
        for a, r in [(pi / 3, 1.77), (-0.958, 1.12)]:
            g.rail((-5.44, 0, 28.17), (-5.44, sin(a) * r, 28.17 + cos(a) * r), 0.132, BLACK)
        g.disk(-5.53, 0, 28.17, 0.16, GOLD)
        for y in (-2.56, -1.91, 1.91, 2.56):
            g.lathe(-3.28, y, [(33, 0.37), (33.42, 0.315), (38.65, 0.296), (38.91, 0.45)], PALE, 12)
    for z, w, h in [
        (24.25, 13.52, 0.83),
        (31.41, 11.76, 0.71),
        (32.12, 12.32, 0.29),
        (32.41, 10.37, 0.74),
        (38.89, 8.37, 0.61),
    ]:
        t.block(0, 0, z, w, w, h, PALE)
    t.block(0, 0, 32.99, 5.4, 5.4, 6.04, RECESS)
    t.lathe(
        0,
        0,
        [
            (39.5, 4.24),
            (39.92, 4.39),
            (40.37, 3.96),
            (41.56, 3.75),
            (42.66, 3.18),
            (43.6, 2.25),
            (44.31, 0.95),
        ],
        BRONZE,
        32,
    )
    t.lathe(0, 0, [(44.31, 0.96), (44.68, 1.04), (44.89, 0.46), (45.52, 0.22), (48.52, 0.096)], GOLD, 16)
    for s in (-1, 1):
        t.lathe(
            -4.77, s * 4.77, [(32.95, 0.76), (33.63, 0.47), (34.07, 0.73), (34.53, 0.49), (34.87, 0.08)], PALE
        )
    t.ball(0, 0, 47.84, 1.67, 0.275, 0.396, GOLD)
    t.ball(-1.56, 0, 47.99, 0.472, 0.39, 0.513, GOLD)
    for s in (-1, 1):
        t.limb((0.9, 0, 47.8), (0.2, 0.33 * s, 48.62), 0.096, 0.091, GOLD)
        t.limb((0.2, 0.33 * s, 48.62), (1.4, 0.43 * s, 47.07), 0.087, 0.065, GOLD)
        t.limb((-1.67, 0, 48.17), (-2.3, s * 0.44, 48.91), 0.05, 0.02, GOLD)


def exchange():
    hall(court)
    porch(court)
    clock(court)
