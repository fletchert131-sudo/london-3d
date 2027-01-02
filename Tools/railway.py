"""London Bridge. Keep the roof and running lines over the mapped station."""

from math import exp, sin, cos, pi
from shapely.geometry import LineString
from mesh import beam, data, poly, quad


def station(ribs_only=False):
    footprint = next(poly(p) for i, p, *_ in data["buildings"] if i == 140152277)
    paths = {i: LineString(pts) for i, pts, kind, *_ in data["roads"] if kind == "rail"}
    if not ribs_only:
        frontage(footprint)
    deck = footprint.buffer(-0.28)
    # Every running rail is clipped, including the throat. No columns on Tooley Street.
    for path in (() if ribs_only else paths.values()):
        line = path.intersection(deck)
        for seg in getattr(line, "geoms", [line]):
            if seg.is_empty or seg.length < 2:
                continue
            for offset in (-0.72, 0.72):
                rail = seg.offset_curve(offset)
                for a, b in zip(rail.coords, list(rail.coords)[1:]):
                    beam((*a, 12.67), (*b, 12.67), 0.16, 227, 881)
    # The long eyebrow above the concourse opens up into a glass clerestory.
    # Use paired ways as guides at each section so roofs fan out with the tracks.
    guides = (161752070, 35400802, 109504017, 604051054, 711386052, 42918732, 604032347, 621522844)
    prev = {}
    for x in range(-84, 147, 5):
        sweep = LineString([(x, -851), (x, -421)])
        cross = deck.intersection(sweep)
        if cross.geom_type != "LineString" or cross.is_empty:
            continue
        low, high = cross.bounds[1], cross.bounds[3]
        tracks = [paths[k].intersection(sweep) for k in guides]
        for j in range(7):
            a, b = tracks[j : j + 2]
            if a.is_empty or b.is_empty:
                continue
            u, v = min(a.y, high), max(b.y, low)
            if u - v < 6 or u - v > 38:
                continue
            t = x + 15 - (j - 3) * 6
            lift = exp(-((t / 29) ** 2))

            def at(f):
                return x, u - (u - v) * f, 16.4 + 1.53 * sin(pi * f) + (4.4 - 2.5 * f) * lift

            pts = [at(f) for f in (0.016, 0.119, 0.229, 0.46, 0.73, 0.984)]
            if j in prev and prev[j][0][0] == x - 5:
                q = prev[j]
                if ribs_only:
                    from riverlight import roof_trusses
                    roof_trusses(q, pts, j, (x+84)//5)
                    prev[j] = pts
                    continue
                for m in range(5):
                    quad(q[m], q[m + 1], pts[m + 1], pts[m], 230 if m == 1 else 232, 881)
                    beam(q[m], pts[m], 0.083, 228 if m < 2 else 227, 881)
                    beam(pts[m], pts[m + 1], 0.108, 227, 881)
                beam(q[-1], pts[-1], 0.17, 227, 881)
                if (x + 84) % 15 == 0:
                    _, y, z = at(0.5)
                    beam((x, y, 12.54), (x, y, z - 1.7), 0.3, 227, 881)
                    for p in pts[::2]:
                        beam((x, y, z - 2.04), p, 0.158, 227, 881)
                for m in (0, -1):

                    def under(p):
                        return p[0], p[1], p[2] - 0.44

                    quad(q[m], pts[m], under(pts[m]), under(q[m]), 227, 881)
            prev[j] = pts


def frontage(footprint):
    """Riveted spans, brick vaults and the long Tooley Street ticket hall."""
    from bishopsgate import elevations
    from wren import block, panel, BRICK, TRIM, ASH, IRON, BRONZE
    from lettering import letters
    from mesh import tri

    count = 0
    for g, w in elevations(footprint, 881):
        if g.s >= -0.4 or g.c > 0.51 or not (-181 < g.x < 199 and g.y > -790) or w < 2.36:
            continue
        hall = -58 < g.x < 23
        block(g, 0.083, 0, 0.041, w + 0.074, 0.189, 11.9, BRICK if not hall else 228)
        for z, d, h, m in [
            (0, 0.353, 0.79, 225),
            (0.791, 0.406, 0.169, ASH),
            (8.96, 0.391, 0.238, ASH),
            (9.22, 0.41, 0.563, BRICK),
            (9.801, 0.611, 0.196, TRIM),
            (10.041, 0.32, 2.089, 228),
            (12.131, 0.492, 0.461, 227),
        ]:
            block(g, 0.016, 0, z, w + 0.082, d, h, m)
        for z in (10.118, 10.952, 11.902):
            block(g, -0.322, 0, z, w + 0.054, 0.154, 0.083, 227)
        for j in range(int(w / 1.426)):
            block(g, -0.35, (j + 0.5) * 1.426 - w / 2, 10.083, 0.087, 0.094, 1.923, 227)
        if w < 4.3:
            continue
        n = max(1, round(w / 7.71))
        for j in range(n):
            pitch = w / n
            f = g.child(0, pitch * (j + 0.5 - n / 2), key=883 + count)
            count += 1
            if hall:
                panel(f, -0.209, 0, 0.058, pitch, 9, 237)
                for k in range(8):
                    y = pitch * ((k + 0.5) / 8 - 0.5)
                    block(f, -0.225, y, 0.09, 0.066, 0.102, 8.952, 227)
                for z in (1.03, 2.897, 3.21, 6.474, 8.75):
                    block(f, -0.272, 0, z, pitch, 0.106, 0.094, 228)
                block(f, -0.193, 0, 4.304, pitch, 1.867, 0.169, 227)
                block(f, -1.937, 0, 4.13, pitch, 0.232, 0.224, 228)
                block(f, -1.927, 0, 4.029, pitch * 0.92, 0.172, 0.08, 233)
                for s in (-1, 1):
                    y = s * (pitch / 2 - 0.117)
                    f.rail((-0.516, y, 7.672), (-2.046, y, 4.401), 0.059, 227)
                    block(f, -0.18, y, 0.119, 0.199, 0.401, 8.937, 228)
                continue
            r = min(3.402, pitch / 2 - 0.795)
            z = 7.891 - r
            f.arch(-0.537, 0, z, r, 0.389, 0.413, BRICK, 17)
            f.arch(-0.613, 0, z, r + 0.385, 0.11, 0.245, ASH, 17)
            for s in (-1, 1):
                y = s * (r + 0.277)
                block(f, -0.059, y, 0.068, 0.538, 0.486, z - 0.094, BRICK)
                for high in (0.773, z - 0.244):
                    block(f, -0.186, y, high, 0.853, 0.512, 0.24, ASH)
            dark = 228 if count % 4 == 1 else 237
            panel(f, -0.147, 0, 0.026, 2 * r, z, dark)
            for k in range(14):

                def radial(t):
                    return (-0.153, r * cos(t), z + r * sin(t))

                a, b = radial(pi * k / 14), radial(pi * (k + 1) / 14)
                tri(f.p(-0.153, 0, z), f.p(*a), f.p(*b), 235, f.key)
                if k % 2 == 0:
                    f.rail((-0.202, 0, z), a, 0.091, IRON)
            for k in range(-3, 4):
                block(f, -0.156, k * r / 4, 0.17, 0.088, 0.137, z - 0.11, 227 if k == 0 else IRON)
            for high in (0.28, 1.104, z - 0.706, z):
                block(f, -0.196, 0, high, 2 * r, 0.198, 0.117, BRONZE)
            if dark == 228:
                for k in range(17):
                    block(f, -0.162, 0, 0.166 + k * 0.209, 2 * r, 0.093, 0.042, IRON)
            block(f, -0.219, 0, z - 0.587, 2 * r, 0.214, 0.542, IRON)
            if count % 3:
                letters(
                    f,
                    ["CAFE", "COFFEE", "BAKERY", "STORES"][count % 4],
                    -0.458,
                    0,
                    z - 0.48,
                    min(2.568, 1.49 * r),
                    0.321,
                    TRIM,
                )
            for s in (-1, 1):
                block(f, -0.616, s * (r + 0.349), 3.1, 0.194, 0.271, 0.714, 233)
                block(f, -0.609, s * (r + 0.349), 3.813, 0.293, 0.347, 0.136, IRON)
        if hall and w > 28:
            block(g, -0.363, 0, 4.516, 25.146, 0.302, 1.904, 228)
            letters(g, "LONDON BRIDGE", -0.702, -1.163, 4.879, 18.77, 1.161, 128)
            # The National Rail double arrow.
            f = g.child(-0.708, 10.055)
            panel(f, 0, 0, 4.72, 2.497, 1.528, 226)
            for s in (-1, 1):
                f.rail((-0.043, -1.06, 5.481 + 0.256 * s), (-0.043, 1.06, 5.481 + 0.256 * s), 0.104, 128)
                for a in (-1, 1):
                    f.rail(
                        (-0.043, -s * 0.569, 5.481 + s * 0.256),
                        (-0.043, s * 0.169, 5.481 + s * 0.256 + 0.408 * a),
                        0.114,
                        128,
                    )
    print("Station spans", count)
