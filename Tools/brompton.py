"""Brompton Road. The store faces local -X. The long returns follow its surveyed edges."""

from math import atan2, cos, hypot, pi, sin, tau

from bank_forms import GLASS, Frame
from knightsbridge import band, entablature, finial, lights, parapet, window
from lettering import letters
from shops import GREEN
from wren import (
    ASH,
    BRICK,
    BRONZE,
    GILT,
    IRON,
    LEAD,
    SHADE,
    TRIM,
    bezel,
    block,
    order,
)


def crown(f):
    # Central attic, with a relief panel instead of a blank triangle.
    g = f.child(-0.4, 0, 0, 33.6)
    for s in (-1, 1):
        for j in range(1, 7):
            y = s * (1.33 + j * 0.69)
            h = 2.56 - abs(y) * 0.394
            g.ball(-0.85, y, 0.49 + h * 0.37, 0.29, 0.47, 0.4 * h, ASH, 8, 5)
        for i in range(14):
            u = i / 14
            g.ball(
                -1.02,
                s * (0.66 + 4.68 * u),
                1.98 - 1.22 * u - 0.48 * sin(pi * u),
                0.15,
                0.22,
                0.18,
                TRIM,
                6,
                4,
            )
        for i in range(17):
            y = s * (0.41 * i + 0.21)
            g.block(-0.97, y, 2.83 - abs(y) * 0.434, 0.32, 0.23, 0.22, TRIM)
    block(g, -1.15, 0, -0.79, 10.28, 0.21, 0.78, BRONZE)
    letters(g, "OMNIA OMNIBUS UBIQUE", -1.38, 0, -0.58, 9.85, 0.395, GILT, serif=True)
    # Two open tiers above the ribbed dome. A slim, gilded finial sets the skyline.
    k = f.child(9.4, 0, 0, 44.08)
    k.lathe(0, 0, [(-0.6, 1.54), (-0.24, 1.97), (0.14, 1.91), (0.23, 1.66)], BRICK, 16)
    for j in range(8):
        q = k.child(0, 0, j * tau / 8)
        order(q, -1.28, 0, 0.17, 2.36, 0.147, 8)
        q.block(-0.91, 0, 0.14, 0.068, 0.82, 2.07, GLASS)
        q.block(-0.965, 0, 0.2, 0.072, 0.075, 2, BRONZE)
        lights(q, (-1.53, 0, 0.33), (-1.53, 0, 2.55), 0.32)
    k.lathe(
        0,
        0,
        [
            (2.45, 1.58),
            (2.62, 1.9),
            (2.83, 1.87),
            (3, 1.58),
            (3.26, 1.58),
            (3.87, 1.26),
            (4.37, 0.56),
            (4.61, 0.14),
        ],
        BRICK,
        16,
    )
    finial(k, 0, 0, 4.48, 1.86, 0.34, GILT)
    # Stepped returns along the cornice, with glazing between the lanterns.
    for s in (-1, 1):
        for i in range(7):
            q = f.child(0, s * (14 + i * 6))
            q.block(-0.14, 0, 25.47, 0.44, 4.4, 0.36, TRIM)
            for a in (-1, 1):
                q.block(-0.79, a * 1.68, 25.12, 0.24, 0.18, 0.81, ASH)
            bezel(q, -0.86, 0, 25.66, 0.306, 0.071, BRONZE, 14)
            q.disk(-0.88, 0, 25.66, 0.18, GILT, 12)
        for z, x in [(28.1, -1.93), (24.91, -1.13)]:
            lights(f, (x, s * 11, z), (x, s * 52.88, z), 0.317)
        lights(f, (-2.65, s * 53, 28.12), (-2.65, s * 65, 28.12), 0.315)


def oriel(f, y, index):
    # A shallow three-light canted sash. The rails turn at the same angle as the glass.
    v = f.child(0, y)
    if index % 3 != 1:
        for (x, a), (t, b) in zip(
            [(-0.29, -1.81), (-0.8, -0.76), (-0.8, 0.76)], [(-0.8, -0.76), (-0.8, 0.76), (-0.29, 1.81)]
        ):
            q = v.child((x + t) / 2, (a + b) / 2, atan2(x - t, b - a))
            w = hypot(b - a, t - x)
            for z, h, m in [(12.13, 0.23, ASH), (12.36, 2.59, GLASS), (14.95, 0.205, TRIM)]:
                q.block(0, 0, z, 0.09, w, h, m)
            for k in (-1, 1):
                q.block(-0.058, k * (w / 2 - 0.041), 12.3, 0.098, 0.088, 2.7, BRONZE)
            for z in (12.36, 13.74, 14.26, 14.92):
                q.block(-0.062, 0, z, 0.09, w, 0.065, BRONZE)
            q.block(-0.07, 0, 12.18, 0.236, w, 0.081, TRIM)
            q.block(-0.054, 0, 12.36, 0.079, 0.049, 2.6, BRONZE)
    # Laminated hardwood transom and curved tracery under a segmental head.
    for i in range(12):
        a, b = [-1.95 + 3.9 * t / 12 for t in (i, i + 1)]
        z, t = 10.65 - 0.137 * a * a, 10.65 - 0.137 * b * b
        v.rail((-0.338, a, z), (-0.338, b, t), 0.098, BRONZE)
        v.rail((-0.356, a, z + 0.119), (-0.356, b, t + 0.119), 0.042, GILT)
        if i % 3:
            v.rail((-0.299, a, 9.33), (-0.299, a, z), 0.049, BRONZE)
    for s in (-1, 1):
        for i in range(7):
            a, b = pi * i / 7, pi * (i + 1) / 7
            v.rail(
                (-0.301, s * (0.93 + 0.87 * cos(a)), 9.36 + 0.65 * sin(a)),
                (-0.301, s * (0.93 + 0.87 * cos(b)), 9.36 + 0.65 * sin(b)),
                0.058,
                BRONZE,
            )
        for z in (17.7, 23.78):
            v.block(-0.57, s * 1.14, z, 0.055, 1.42, 0.062, BRONZE)
        for u in (0.0, 0.64):
            q = v.child(-0.54, s * (1.61 + u), 0, 21.33)
            q.ball(0, 0, 0.84, 0.22, 0.31, 0.43, ASH, 8, 5)
    for d in (-1, 1):
        v.block(-0.403, 0, 9.22 + d * 0.092, 0.121, 4.06, 0.089, BRONZE)


def elevation(f):
    crown(f)
    for s in (-1, 1):
        for j in range(7):
            oriel(f, s * (14 + 6 * j), j)
            # Fluted giant order, scroll capitals and rosettes.
            q = f.child(0, s * (11 + 6 * j))
            for u in range(-3, 4):
                q.block(-0.884, u * 0.097, 7.35, 0.069, 0.048, 12.62, TRIM)
            for k in (-1, 1):
                bezel(q, -1.03, k * 0.416, 20.16, 0.232, 0.092, ASH, 12)
                q.disk(-1.081, k * 0.416, 20.16, 0.081, GILT, 10)
            q.block(-0.993, 0, 20.49, 0.22, 1.49, 0.18, TRIM)
            for i in range(4):
                q.block(-0.976, 0, 1.14 + 0.226 * i, 0.086, 1.01, 0.155, ASH)
        for y in (3.1, 5.18):
            order(f, -1.6, s * y, 8.61, 11.96, 0.232, 10)
        for a, b in ((6.5, 11.4), (15.64, 20.96)):
            lights(f, (-1.81, s * 3.36, a), (-1.81, s * 3.36, b), 0.294)
    for z in (12.1, 15.5):
        f.block(-1.027, 0, z, 0.143, 4.76, 0.131, BRONZE)
    for s in (-1, 1):
        for i in range(4):
            y = s * (0.53 + 0.49 * i)
            f.block(-0.973, y, 9.11, 0.127, 0.063, 6.64 + (5.76 - y * y) ** 0.5, BRONZE)
    # The hanging clock is carried by a bracket with open scrollwork.
    for j in range(2):
        f.rail((-0.65, -17, 7.1 + j * 0.65), (-2.57, -17, 9.06), 0.085, GILT)
        bezel(f.child(0, -17, pi / 2), 0, -1.44, 8.74 + j * 2.37, 0.276, 0.076, BRONZE, 16)


def roof(f):
    # Split the department store into linked halls. Northlights sit in
    # lead aprons. Keep the outer rows within the taper of the original roof.
    for j, (x, a, b) in enumerate(
        [(27, -50, 57), (50, -49, 60), (73, -43, 59), (96, -39, 57), (117, -21, 34)]
    ):
        for side in (-1, 1):
            u = x + side * 9.615
            for k in range(2):
                f.block(u + 0.35 * k, (a + b) / 2, 28.28, 0.147, b - a, 0.226, BRONZE if k else LEAD)
            for i in range(int((b - a) / 3.1)):
                f.block(u + 0.2, a + i * 3.1, 28.02, 0.914, 0.214, 0.276, SHADE)
        f.block(x, (a + b) / 2, 28.01, 18, b - a, 0.764, LEAD)
        for s in (-1, 1):
            f.block(x + s * 8.84, (a + b) / 2, 28.65, 0.35, b - a, 0.64, ASH)
        for i in range(int((b - a) / 13)):
            g = f.child(x, a + 6.48 + 13 * i, 0, 28.64)
            if (i + j) % 4 == 0:
                g.block(0, 0, 0, 15.96, 11.76, 1.07, SHADE)
                for k in (-4, 0, 4):
                    for s in (-1, 1):
                        q = g.child(k, s * 2.42, 0, 1.05)
                        q.block(0, 0, 0, 3.77, 4.37, 1.33, LEAD)
                        q.lathe(0, 0, [(1.31, 1.34), (1.54, 1.38), (1.61, 1.28), (1.61, 0.01)], IRON, 16)
                        for a0 in range(-4, 5):
                            q.block(a0 * 0.244, 0, 1.645, 0.074, 2.27 - 0.049 * a0 * a0, 0.058, SHADE)
                continue
            g.block(0, 0, 0, 15.16, 10.63, 0.49, BRICK)
            for s in (-1, 1):
                g.face(
                    (-7.29, 0, 2.18), (7.29, 0, 2.18), (7.29, s * 5.18, 0.48), (-7.29, s * 5.18, 0.48), GLASS
                )
                for k in range(-6, 7):
                    g.rail((k * 1.21, 0, 2.23), (k * 1.21, s * 5.18, 0.5), 0.105, BRONZE)
                g.block(0, s * 2.59, 1.314, 14.71, 0.116, 0.119, LEAD)
                for u in (-1, 1):
                    g.rail((u * 7.29, 0, 2.13), (u * 7.29, s * 5.18, 0.49), 0.2, ASH)
            g.block(0, 0, 2.14, 14.92, 0.22, 0.16, LEAD)


def returns(p):
    # Continue along Hans Crescent, Basil Street and Hans Road.
    from shapely.geometry.polygon import orient

    pts = list(orient(p.simplify(0.47)).exterior.coords)
    for a, b in zip(pts, pts[1:]):
        w = hypot(b[0] - a[0], b[1] - a[1])
        if w < 7:
            continue
        g = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[0] - a[0], a[1] - b[1]), key=58190)
        if abs(g.a + 0.84) < 0.36:
            continue
        # Stop weathering caps and brass flashings at changes in direction.
        for k in range(2):
            g.block(1.49 + k * 0.189, 0, 28.02, 0.134, w - 0.19, 0.99 - 0.15 * k, LEAD)
        for m in range(int(w / 3.3)):
            g.block(1.574, 1.7 + m * 3.3 - w / 2, 28.01, 0.66, 0.293, 1.175, ASH)
        count = max(1, round(w / 5.15))
        size = w / count
        for j in range(count):
            t = g.child(-0.468, (j + 0.5) * size - w * 0.5)
            t.block(0.469, 0, 0.041, 0.934, size, 27.93, BRICK)
            ww = size * 0.63
            window(t, 0, 0.78, size * 0.81, 4.17, BRONZE, 4, 2, 0.3, BRONZE)
            block(t, -0.03, 0, 5.22, size * 0.92, 0.36, 0.77, GREEN)
            if j % 4 == 2:
                letters(t, "HARRODS", -0.406, 0, 5.39, ww, 0.377, GILT, serif=True)
            for z in (7.39, 12.29, 16.47, 22.18):
                window(t, 0, z, ww, 2.95, TRIM, 3, 2, 0.326, BRONZE)
            block(t, 0.01, -size * 0.456, 0.27, size * 0.091, 0.498, 24.72, BRICK)
            lights(t, (-0.549, -size * 0.454, 6.6), (-0.549, -size * 0.454, 24.86), 0.482)
        for z in (6.35, 11.35, 15.55, 20.95):
            band(g.child(-0.46, 0), 0, z, w)
        entablature(g, 0, 25.18, w, 0.97, 2.89, BRICK, 0.94)
        parapet(g, 0, 0, 28, w, ASH)
