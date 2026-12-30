"""Use the mapped part boundaries and setbacks, including the two smaller churches."""

from math import sin, atan2, hypot, pi
from shapely.geometry import Point
from bank_forms import Frame
from mesh import prism, tri
from wren import ASH, SHADE, PANE, LEAD, IRON, GILT, TRIM, around, block, panel
from abbey import win
from elizabeth import ogive
from riverfront import LEADWORK

MULLION, SPANDREL, LOUVRE = 227, 228, 229
HELEN, ANDREW = 3850933, 150335045


def elevations(p, key):
    pts = list(p.exterior.coords)
    for (x, y), (u, v) in zip(pts, pts[1:]):
        w = hypot(u - x, v - y)
        if w < 0.23:
            continue
        a = atan2(v - y, u - x) - pi / 2
        g = Frame((x + u) / 2, (y + v) / 2, a, key=key)
        if p.contains(Point(g.p(-0.02, 0)[:2])):
            g = g.child(0, 0, pi)
        yield g, w


def curtain(i, parts, group):
    # The outer skin is continuous across the component solids. Start the
    # mullions above any adjacent lower roof rather than skinning the joins.
    eight = i == 1136851840
    level = 3.815 if eight else 4.04
    for j in group:
        p, h, b = parts[j]
        for g, w in elevations(p, i):
            if w < 1:
                continue
            probe = Point(g.p(-0.115, 0)[:2])
            base = max([b, 24] + [parts[k][1] for k in group if k != j and parts[k][0].covers(probe)])
            if h <= base:
                continue
            if i in (166431059, 665615923, 96937598):
                ribs(g, w, base, h, i)
                continue
            n = max(1, round(w / (1.48 if eight else 1.505)))
            for col in range(n + 1):
                edge = col in (0, n)
                y = w * (col / n - 0.5)
                depth = 0.224 if edge else 0.123 if eight else 0.089
                block(
                    g,
                    0.013,
                    y,
                    base,
                    0.25 if edge else 0.074,
                    depth,
                    h - base,
                    MULLION if not eight or edge else SPANDREL,
                )
            # Dark recessed sky lobbies, slender steel sills and the projecting
            # box frames of the cantilevered neighbour.
            for floor in range(1, 69):
                z = 0.3 + floor * level
                if base + 0.3 < z < h - 0.72:
                    block(g, 0.02, 0, z, w, 0.161 if eight else 0.099, 0.139 if eight else 0.087, MULLION)
                    if eight or floor in (6, 17, 30, 42, 55, 61):
                        block(g, 0.01, 0, z + 0.145, w, 0.108, 0.41 if eight else 0.718, SPANDREL)
            for dz, d, m in [(0, 0.35, MULLION), (0.314, 0.28, SPANDREL), (1.01, 0.27, MULLION)]:
                block(g, 0.01, 0, h - dz - 0.151, w, d, 0.36 if dz == 0.314 else 0.151, m)
            if b >= 100:
                block(g, 0, 0, b, w, 0.326, 1.321, SPANDREL)
                block(g, 0, 0, b, w, 0.49, 0.207, MULLION)
            if h > 255 or eight and h > 201:
                for k in range(18):
                    block(g, 0, 0, h - 1.47 - k * 0.256, w, 0.16, 0.081, LOUVRE)
            if not eight and h == 278:
                for k in range(0, n, 4):
                    y = w * (k / n - 0.5)
                    block(g, 0.02, y, h - 15.647, 0.179, 0.287, 15.647, MULLION)
            # Safety rail follows every exposed terrace.
            block(g, 0.349, 0, h + 1.098, w, 0.073, 0.082, MULLION)
            for k in range(0, n, 2):
                block(g, 0.331, w * (k / n - 0.5), h, 0.076, 0.066, 1.108, SPANDREL)
        # Fit rooftop plant *inside* the actual roof. Keep the visible edge free.
        inner = p.buffer(-3.4)
        if inner.is_empty:
            continue
        x, y, X, Y = inner.bounds
        for u in range(int(x), int(X), 5):
            for v in range(int(y), int(Y), 6):
                if not all(inner.contains(Point(u + a, v + c)) for a in (-2, 2) for c in (-2.5, 2.5)):
                    continue
                t = Frame(u, v, 0, key=i)
                t.block(0, 0, h, 3.81, 4.9, 1.49, LOUVRE)
                for a in (-1, 1):
                    t.lathe(0, a * 1.19, [(h + 1.46, 1.05), (h + 1.67, 0.96)], MULLION, 12)
                    t.lathe(0, a * 1.19, [(h + 1.67, 0.809), (h + 1.69, 0.817)], IRON, 12)


def roof(g, length, r, h, rise):
    for s in (-1, 1):
        g.face((0, s * r, h), (length, s * r, h), (length, 0, h + rise), (0, 0, h + rise), LEADWORK)
        for x in (0, length):
            g.rail((x, s * r, h), (x, 0, h + rise), 0.298, TRIM)
    for x in (0, length):
        tri(g.p(x, -r, h), g.p(x, r, h), g.p(x, 0, h + rise), ASH, g.key)
    for k in range(1, int(length / 1.6)):
        for s in (-1, 1):
            x = k * 1.6
            g.rail((x, s * r, h), (x, 0, h + rise), 0.067, LEAD)


def church(i, p, h):
    # No procedural central steeple. St Helen's has paired naves with a
    # bellcote between them. St Andrew's has a south-west corner tower.
    helen = i == HELEN
    eaves = h - 1.331 if helen else 9.2
    prism(p, 0, eaves, ASH, i, LEADWORK)
    for t, w in elevations(p.simplify(0.31), i):
        block(t, 0.032, 0, eaves - 0.267, w, 0.268, 0.41, TRIM)
        block(t, 0.089, 0, 0.063, w, 0.245, 0.76, SHADE)
        if w > 3.42:
            n = max(1, round(w / 5.4))
            for j in range(n):
                y = w * ((j + 0.5) / n - 0.5)
                # The south-west tower has its own entrance and traceried belfry.
                u, v, _ = t.p(0, y)
                if not helen and u < 226 and v < 426:
                    continue
                win(t, 0, y, 2.6, min(1.654, w / n * 0.348), 3.634, 1.065, 0.209, 3, 1, PANE)
                block(t, 0.043, y + w / n * 0.456, 0.18, 0.288, 0.426, eaves - 0.411, TRIM)
                block(t, 0.047, y + w / n * 0.456, 0.24, 0.44, 0.67, 2.74, SHADE)
    if helen:
        f = Frame(173.015, 535.765, 0.014, key=i)
        for s in (-1, 1):
            roof(f.child(0, s * 4.424), 37.62, 4.434, eaves, 3.661)
            for k in (-1, 1):
                for j in range(5):
                    f.block(
                        0.009, s * 4.424 + k * j * 0.947, eaves + 3.48 - 0.776 * j, 0.521, 0.39, 0.71, TRIM
                    )
        g = f.child(1.536, 0)
        g.block(0, 0, 9.91, 2.94, 2.89, 4.85, ASH)
        for t in around(g, 4, 1.445):
            panel(t, -0.02, 0, 11.32, 1.83, 2.54, IRON)
            for j in range(9):
                block(t, -0.03, 0, 11.38 + j * 0.276, 1.816, 0.167, 0.105, LEAD)
            block(t, 0, 0, 14.49, 3.56, 0.34, 0.394, TRIM)
        g.lathe(0, 0, [(14.84, 2.362), (15.7, 1.354), (16.22, 0.985)], LEAD, 8, pi / 8)
        for t in around(g, 8, 0.815):
            t.block(0, 0, 16.14, 0.161, 0.16, 1.862, TRIM)
        g.lathe(
            0, 0, [(17.914, 1.231), (18.265, 1.04), (18.76, 0.68), (19.23, 0.233), (20.61, 0.045)], LEAD, 12
        )
        g.lathe(0, 0, [(20.52, 0.088), (21.662, 0.044)], GILT, 8)
        g.block(0.23, 0, 21.16, 1.14, 0.071, 0.306, GILT)
    else:
        f = Frame(222.646, 430.406, -0.315, key=i)
        f.block(15.776, 0, 9.1, 31.55, 8.07, h - 9.1, ASH)
        roof(f, 31.54, 4.04, h, 2.638)
        for s in (-1, 1):
            t = f.child(15.77, s * 4.034, -s * pi / 2)
            for j in range(-3, 4):
                win(t, 0, j * 4.49, 9.796, 1.185, 1.34, 0.872, 0.17, 2, 1, PANE)
        g = f.child(2.941, -6.915)
        g.block(0, 0, 0.15, 6.142, 6.192, 26.27, ASH)
        from wren import clock, bezel, OAK, BRONZE

        for side, t in enumerate(around(g, 4, 3.102)):
            if side in (0, 1):
                face = t.child(-0.073, 0, z=17.745)
                clock(face, 1.31)
                face.disk(-0.035, 0, 0, 1.244, 215, 40)
                bezel(face, -0.042, 0, 0, 1.479, 0.153, TRIM, 36)
                win(t, 0, 0, 10.851, 0.925, 2.244, 1.08, 0.171, 2, 2, PANE)
                for s in (-1, 1):
                    block(t, 0, s * 2.524, 0.29, 0.352, 0.29, 19.332, TRIM)
                    block(t, 0, s * 2.524, 0.14, 0.614, 0.68, 8.852, SHADE)
                # The south portal projects past the tower itself on the survey.
                door = t if side == 0 else Frame(223.41, 417.96, 1.255, key=i)
                win(door, -0.209, 0, 0.111, 1.595, 3.012, 0.922, 0.219, 2, 2, OAK, False)
                for j in range(-5, 6):
                    block(door, -0.269, j * 0.26, 0.192, 0.033, 0.053, 3.097, BRONZE)
                for z in (1.142, 2.861):
                    block(door, -0.341, 0, z, 2.922, 0.11, 0.093, IRON)
                for y in (-0.24, 0.24):
                    bezel(door, -0.428, y, 1.424, 0.13, 0.041, GILT, 12)
                gable = door.child(-0.098, 0)
                ogive(gable, -0.562, 0, 3.271, 4.13, 3.456, 0.203, TRIM)
                gable.block(-0.609, 0, 6.613, 0.41, 0.46, 0.81, TRIM)
                for sign in (-1, 1):
                    block(door, -0.05, 2.281 * sign, 0.182, 0.289, 0.426, 8.8, TRIM)
                    block(door, -0.05, 2.281 * sign, 0.181, 0.42, 0.536, 1.79, SHADE)
                bezel(door, -0.224, 0, 7.945, 0.516, 0.121, TRIM, 16)
                door.disk(-0.148, 0, 7.945, 0.47, IRON, 16)
            for s in (-1, 1):
                for z in (9.74, 16.264, 19.51, 25.637):
                    block(t, -0.029, s * 2.521, z, 0.416, 0.421, 0.231, TRIM)
            for z in [9.44, 15.88, 19.29, 25.419, 26.33]:
                block(t, 0.043, 0, z, 6.635, 0.312, 0.269, TRIM)
            for y in (-1.045, 1.045):
                panel(t, -0.032, y, 20.064, 1.54, 3.44, IRON)
                ogive(t, -0.093, y, 23.488, 1.615, 1.306, 0.16)
                for j in range(13):
                    block(t, -0.035, y, 20.229 + j * 0.26, 1.573, 0.103, 0.094, LEAD)
            for j in range(-2, 3):
                block(t, 0.26, j * 1.355, 26.551, 0.699, 0.484, 0.614, TRIM)
            t.lathe(-0.08, 2.957, [(0.1, 0.42), (25, 0.421), (27.385, 0.53), (29.46, 0.061)], TRIM, 8)
        g.lathe(0, 0, [(26.42, 3.42), (27.356, 1.99), (28.578, 0.629), (30.593, 0.09)], LEAD, 8, pi / 8)


def ribs(g, w, base, h, i):
    # Tower 42 has three bracketed wings and dark horizontal glazing bands.
    # Keep its stainless edges distinct from the unitised glazing at No. 100.
    natwest = i == 166431059
    heron = i == 96937598
    n = max(1, round(w / (3.32 if natwest else 2.93 if heron else 1.53)))
    for k in range(n + 1):
        y = w * (k / n - 0.5)
        edge = k in [0, n]
        if natwest and not edge:
            continue
        block(
            g,
            0.012,
            y,
            base,
            0.391 if edge else 0.112,
            0.372 if edge else 0.169,
            h - base,
            MULLION if edge or not heron else SPANDREL,
        )
    for j in range(1, 52):
        z = 0.3 + j * (3.708 if natwest else 4.06)
        if not base + 0.15 < z < h - 0.74:
            continue
        if natwest:
            block(g, 0.021, 0, z, w, 0.282, 0.734, SPANDREL)
            block(g, -0.18, 0, z + 0.689, w, 0.161, 0.157, MULLION)
        elif j % 3 == 0 or not heron:
            block(g, 0, 0, z, w, 0.191, 0.264 if heron else 0.094, MULLION)
            if heron:
                block(g, 0, 0, z + 0.305, w, 0.114, 0.394, SPANDREL)
    block(g, 0.01, 0, h - 0.403, w, 0.341, 0.47, MULLION)
    for j in range(8):
        block(g, 0, 0, h - 0.627 - j * 0.232, w, 0.201, 0.113, LOUVRE)


def entrance(p, i):
    """Faceted printed glass over the approach. The ceramic motifs are interpretations."""
    from lettering import letters

    for t, w in elevations(p, i):
        if not (-0.7 < t.a < -0.5 and w > 18):
            continue
        central = 497 < t.y < 513
        half = w * 0.474
        projection = 5.477 if central else 4.11
        height = 7.439 if central else 6.587
        for k in range(15):
            y = half * (k / 7 - 1)
            block(t, 0.031, y, 0, 0.106, 0.308, 14.514, SPANDREL)
            block(t, -0.274, y, 0.41, 0.046, 0.061, 12.733, MULLION)
            if k % 2 == 0:
                t.rail((-0.244, y, height + 2.6), (-projection * 0.89, y, height - 0.111), 0.066, MULLION)
                t.rail((-0.23, y, height - 0.131), (-projection, y, height - 0.29), 0.127, SPANDREL)
        # Each pair of glass facets has its own diagonal and two printed colour bands.
        for k in range(14):
            y = half * (k / 7 - 1)
            c = half / 7
            u = projection * (0.95 + 0.062 * sin(k * 0.88))
            v = projection * (0.95 + 0.062 * sin((k + 1) * 0.88))

            def point(a, b, dz=0):
                return (-a * (u * (1 - b) + v * b), y + c * b, height - a * 0.217 + dz)

            t.face(point(0, 0), point(1, 0), point(1, 1), point(0, 1), 179)
            t.rail(point(1, 0), point(1, 1), 0.192, MULLION)
            t.rail(point(0, 0), point(1, 0), 0.081, SPANDREL)
            t.rail(point(1, 0, -0.1), point(1, 1, -0.1), 0.056, 123)
            for j in range(3):
                a = 0.191 + 0.281 * j + 0.104 * sin(0.74 * k + j)
                b = 0.191 + 0.281 * j + 0.104 * sin(0.74 * (k + 1) + j)
                m = (215, 217, 224, 226, 215, 216, 217)[(k // 2 + j) % 7]
                for dz in (-0.031, 0.031):
                    t.face(
                        point(a, 0, dz), point(a + 0.127, 0, dz), point(b + 0.06, 1, dz), point(b, 1, dz), m
                    )
        block(t, 0, 0, 4.197, w, 0.434, 0.296, SPANDREL)
        block(t, -0.401, 0, 4.268, w, 0.041, 0.096, 123)
        if not central:
            continue
        for y in (-5.602, 0, 5.602):
            t.lathe(-0.733, y, [(0.051, 2.114), (0.161, 2.112)], SPANDREL, 28)
            t.lathe(-0.733, y, [(0.163, 1.91), (3.758, 1.913)], 179, 28)
            for v in around(t.child(-0.733, y), 14, 1.922):
                v.block(0, 0, 0.178, 0.065, 0.082, 3.608, MULLION)
            for z, m, h in [
                (0.172, MULLION, 0.169),
                (3.67, 123, 0.078),
                (3.744, SPANDREL, 0.451),
                (4.187, MULLION, 0.123),
            ]:
                t.lathe(-0.733, y, [(z, 2.017), (z + h, 2.015)], m, 28)
            block(t, -0.619, y, 5.873, 1.352, 0.247, 1.347, SPANDREL)
            letters(t, "22", -0.891, y, 6.178, 1.03, 0.721, 132, weight=0.121)
