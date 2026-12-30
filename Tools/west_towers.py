"""Western skyline. Retain the roof datum and the mapped edges of each tower."""

from collections import Counter
from math import atan2, cos, hypot, pi, sin, tau

from bank_forms import GLASS, ROOF, Frame
from knightsbridge import arched, entablature, finial, parapet, window
from mesh import pieces, prism
from shapely.geometry.polygon import orient
from wren import ASH, BRICK, BRONZE, GILT, IRON, LEAD, SHADE, TRIM, block, fan, order

# Keep the high-rise exception list tied to open map way IDs.
QUEEN = 788526940
SPENCE = 33849701
GLAZED = {25337197, 42030138, 107063630, 107063631, 1243118521, 16409717, 201297817}
TERRACES = {106458665, 106458680, 27113361, 41850345, 41859806, 137747997, 50957415, 137747993}
TOWER_HEIGHTS = {
    25337197: 29,
    33849701: 33,
    95425266: 27,
    137747997: 25,
    50957415: 23,
    41527413: 16,
    483668326: 21,
}
counts = Counter()


def queens_tower(p, h):
    # The surviving Imperial Institute tower tapers through a square belfry
    # into the colonnaded drum. Keep the lantern within the mapped 87.5 m.
    a, b = list(p.minimum_rotated_rectangle.exterior.coords)[:2]
    c = p.centroid
    f = Frame(c.x, c.y, atan2(b[1] - a[1], b[0] - a[0]), key=60042)
    prism(p, 0, 9.15, TRIM, f.key, ASH)
    f.block(0, 0, 9.1, 12.39, 12.39, 32.3, TRIM)
    f.block(0, 0, 41.3, 12.85, 12.85, 12.5, ASH)
    for i in range(4):
        t = f.child(0, 0, pi * i / 2)
        q = t.child(-6.19, 0)
        fan(q, -1.58, 0, 0.12, 1.67, 4.08, 0.34, IRON)
        for j in range(6):
            u = q.child(-1.79, 0, 0, 0.099)
            u.block(-0.24 * j, 0, 0, 0.46, 5.06, 1.11 - 0.17 * j, TRIM)
        for s in (-1, 1):
            q.block(-0.06, s * 5.49, 9, 0.88, 1.29, 32.37, ASH)
            for y in (2.19, 4.16):
                q.block(-0.1, y * s, 14, 0.21, 0.42, 21.97, TRIM)
            for z in (11.41, 18.32, 25.18, 32.06):
                arched(q, s * 1.39, z, 0.82, 3.96, ASH, 2, 0.23, 0.4, BRONZE)
                window(q, s * 3.51, z + 0.43, 1.11, 2.39, ASH, 1, 2, 0.29, BRONZE)
            order(q, -0.77, s * 4.88, 41.84, 10.68, 0.589, 10, True)
            order(q, -0.62, s * 3.49, 41.85, 10.64, 0.342, 10)
        for z in (9.36, 16.77, 23.63, 30.53, 37.52, 40.74, 53.41):
            block(q, 0.07, 0, z, 13.31, 0.71, 0.347, ASH)
            block(q, 0.08, 0, z + 0.344, 13.52, 0.84, 0.139, TRIM)
        for z in (38.3, 52.53):
            entablature(q, 0, z, 13.56, 0.91, 1.78, TRIM)
        fan(q, -0.47, 0, 42.11, 2.59, 6.5, 0.392, IRON)
        for k in range(21):
            q.block(-0.654, 0, 42.65 + k * 0.283, 0.183, 4.96, 0.132, LEAD)
        parapet(q, -0.32, 0, 54.2, 12.88, TRIM)
        # Four smaller open turrets around the bell chamber.
        u = t.child(-5.34, -5.34, 0, 54)
        u.lathe(
            0, 0, [(0, 1.6), (0.6, 1.6), (1, 1.25), (6.55, 1.21), (6.94, 1.57), (7.36, 1.52)], TRIM, 8, pi / 8
        )
        for j in range(4):
            v = u.child(0, 0, j * pi / 2)
            fan(v, -1.22, 0, 1.41, 0.55, 3.66, 0.141, IRON)
        u.lathe(0, 0, [(7.32, 1.44), (8.68, 1.13), (9.47, 0.55), (9.88, 0.21)], ROOF, 16)
        finial(u, 0, 0, 9.77, 2.17, 0.37, GILT)
    f.lathe(
        0,
        0,
        [(53, 6.1), (55.4, 6.1), (55.98, 5.13), (65.38, 5.13), (65.92, 6.82), (67.2, 6.82), (67.64, 6.24)],
        TRIM,
        32,
    )
    for i in range(16):
        t = f.child(0, 0, tau * i / 16)
        order(t, -5.96, 0, 55.4, 10.1, 0.348, 10)
        v = f.child(0, 0, tau * (i + 0.5) / 16)
        fan(v, -5.19, 0, 56.72, 0.722, 6.14, 0.15, BRONZE)
    profile = [(67.46, 6.22), (68.34, 6.35), (69.13, 6.08), (69.44, 6.03)]
    profile.extend((69.44 + 9.06 * sin(i * pi / 26), 6.03 * cos(i * pi / 26)) for i in range(1, 13))
    f.lathe(0, 0, profile, ROOF, 48)
    for k in range(16):
        t = f.child(0, 0, k * tau / 16)
        for (z, r), (z2, r2) in zip(profile, profile[1:]):
            t.rail((r, 0, z), (r2, 0, z2), 0.146, BRONZE)
    f.lathe(
        0,
        0,
        [
            (78.32, 0.58),
            (78.57, 1.48),
            (79.02, 1.48),
            (79.35, 0.91),
            (81.86, 0.91),
            (82.07, 1.3),
            (82.86, 1.17),
            (83.83, 0.22),
        ],
        ROOF,
        24,
    )
    for k in range(8):
        t = f.child(0, 0, tau * k / 8)
        order(t, -1, 0, 79.04, 2.88, 0.12, 8)
    f.ball(0, 0, 84, 0.44, 0.44, 0.48, GILT)
    f.lathe(0, 0, [(84, 0.133), (h, 0.041)], GILT, 10)
    counts["Imperial College"] += 1


def pane(f, x, y, z, w, h, m):
    f.face((x, y - w * 0.5, z), (x, y + w * 0.5, z), (x, y + w * 0.5, z + h), (x, y - w * 0.5, z + h), m)


def face(f, w, h, way, n):
    curtain = way in GLAZED or way == 1099946405
    spence = way == SPENCE
    hotel = way == 95425266
    brick = spence or hotel or way in (27005820, 489797788)
    stone = BRICK if brick else TRIM if way in TERRACES else ASH
    levels = (h - 4.41) / (n - 1)
    clear = w - 0.24
    k = max(1, round(clear / (2.09 if curtain else 3.63)))
    span = clear / k
    # Distinct floor lines across every turn of the footprint. Limit
    # geometry at the setback to preserve the changing silhouettes.
    # Occlude the procedural backdrop between new openings. A single
    # recessed masonry plane avoids a second, conflicting window grid.
    pane(f, -0.029, 0, 0.12, w, h - 0.13, IRON if curtain else stone)
    pane(f, -0.045, 0, 0.16, clear, 3.96, GLASS)
    f.block(-0.128, 0, 4.05, 0.39, w, 0.331, BRONZE if curtain else stone)
    f.block(-0.125, 0, h - 0.62, 0.28, w, 0.617, LEAD if curtain else stone)
    for i in range(k):
        y = (i + 0.5) * span - clear * 0.5
        q = f.child(0, y)
        q.block(-0.164, -span * 0.47, 0.19, 0.31, 0.212, 3.94, BRONZE if curtain else stone)
        if curtain:
            for j in range(1, n):
                z = 4.4 + (j - 1) * levels
                pane(q, -0.091, 0, z, span, levels - 0.257, GLASS)
                pane(q, -0.144, 0, z + levels - 0.273, span, 0.245, IRON)
            q.block(-0.133, -span * 0.475, 4.1, 0.267, 0.111, h - 4.4, BRONZE)
            continue
        if spence and (i in (0, k - 1) or i == k // 2):
            q.block(-0.599, 0, 0.255, 1.31, span * 0.857, h - 0.288, BRICK)
            for d in (-0.33, 0.33):
                q.block(-1.209, d * span, 4.3, 0.133, 0.165, h - 4.39, SHADE)
            continue
        rail = (way in TERRACES or spence or way == 1099946405) and i % 3 != 1
        d = span * (0.89 if rail else 0.699)
        for l in range(n - 1):
            z = 4.4 + l * levels
            pane(q, -0.072, 0, z + 0.39, d, levels - 0.91, GLASS)
            pane(q, -0.088, 0, z + 0.36, 0.086, levels - 0.86, IRON)
            pane(q, -0.117, 0, z + 0.237, d + 0.173, 0.16, stone)
            if rail:
                q.block(-0.485, 0, z - 0.126, 0.995, span - 0.054, 0.152, ASH)
                pane(q, -0.939, 0, z + 0.03, span - 0.153, 0.783, LEAD if spence else SHADE)
                q.block(-0.96, 0, z + 0.824, 0.08, span - 0.061, 0.08, BRONZE)
            if not rail:
                pane(q, -0.148, 0, z + levels - 0.576, d + 0.12, 0.114, LEAD)
            if hotel or spence:
                q.block(-0.201, 0, z + levels - 0.476, 0.45, span - 0.025, 0.353, TRIM)
        q.block(-0.119, -span * 0.476, 4.36, 0.326, 0.141, h - 4.39, stone)
    if spence:
        for rung in (4.3, h * 0.35, h * 0.675, h - 4.48):
            f.block(-0.476, 0, rung, 1.735, w + 0.221, 0.283, SHADE)
        f.block(-0.322, 0, h - 3.24, 1.76, w, 2.96, BRICK)
        f.block(-0.358, 0, h - 0.398, 1.97, w + 0.16, 0.377, ASH)
    if way == 25337197:
        for i in range(0, n - 2, 4):
            z = 4.41 + i * levels
            a = (-1) ** (i // 4) * w * 0.486
            f.rail((-0.33, a, z), (-0.33, -a, min(h - 0.27, z + 4 * levels)), 0.27, TRIM)


def skyline(p, h, way):
    if h < 29 or p.area < 88 or p.bounds[0] < -7487 or p.bounds[1] < -1847 or p.bounds[3] > 1707:
        return
    n = TOWER_HEIGHTS.get(way, max(5, round((h - 1.2) / 3.36)))
    pts = list(orient(p).exterior.coords)
    key = 60050 + way % 404
    for a, b in zip(pts, pts[1:]):
        w = hypot(b[0] - a[0], b[1] - a[1])
        if w < 2.55:
            continue
        t = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[0] - a[0], a[1] - b[1]), key=key)
        face(t, w, h, way, n)
    for r in pieces(p.buffer(-1.52, join_style="mitre").simplify(0.23)):
        if r.area < 16:
            continue
        prism(r, h - 0.014, h + 0.091, LEAD, key, LEAD)
        c = r.representative_point()
        if c.distance(r.boundary) < 3.66:
            continue
        a, b = list(r.minimum_rotated_rectangle.exterior.coords)[:2]
        f = Frame(c.x, c.y, atan2(b[1] - a[1], b[0] - a[0]), h, key)
        f.block(0, 0, 0.08, 5.6, 3.71, 1.94, SHADE)
        f.block(0, 0, 1.96, 5.83, 3.96, 0.24, LEAD)
        for x in [-1.48, 1.48]:
            f.lathe(x, 0, [(2.15, 1.17), (2.52, 1.1), (2.52, 0.05)], IRON, 12)
            for i in range(-3, 4):
                f.block(x, i * 0.29, 2.52, 1.66, 0.064, 0.05, TRIM)
    counts["Spence" if way == SPENCE else "tall facades"] += 1
