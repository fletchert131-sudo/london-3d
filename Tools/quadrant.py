"""The Quadrant on Regent Street and the club elevations on Pall Mall."""

import retail
from math import atan2, hypot
from shapely import Point, LineString
from shapely.geometry.polygon import orient
from bank_forms import Frame
from wren import ASH, TRIM, IRON, LEAD, GILT, BRONZE
from horse import sash
from route import station
from fleet import rect, face
from shapely.ops import substring
from bank_street import lamp
from trees import plane

regent = LineString(
    [
        (-3482, 15.9),
        (-3540, 8.5),
        (-3579, -4.8),
        (-3616, -8.6),
        (-3641, -5.3),
        (-3684, 8.64),
        (-3709, 24.68),
        (-3732, 49.15),
        (-3753, 87.8),
        (-3792, 162.5),
        (-3840, 239),
        (-3902, 344),
        (-3938, 415),
        (-3957, 464),
        (-3977, 517),
        (-3993, 596),
    ]
)
pall = LineString([(-3237, -257), (-3323, -302), (-3426, -362), (-3531, -419), (-3674, -504), (-3710, -531)])


def display(g, w, i):
    tone = [183, 185, 189, IRON, BRONZE][i % 5]
    g.block(-0.38, 0, 0.22, 0.63, w - 0.18, 4.74, tone)
    window=retail.room(g,w,"Regent Street",default=2,height=3.86)
    window.block(-0.72, 0, 0.54, 0.09, w - 0.55, 3.43, 120)
    retail.bead(g,-.765,0,.54,w-.55,3.43,GILT,tone)
    for j in range(-1, 2):
        t = g.child(-0.85, j * (w - 0.56) / 4)
        t.block(0, 0, 0.54, 0.104, 0.068, 3.44, BRONZE)
        t.block(-0.064, 0, 0.81, 0.043, 0.025, 2.78, GILT)
    for z, h in [(0.33, 0.13), (2.97, 0.084), (4, 0.12), (4.83, 0.092)]:
        g.block(-0.818, 0, z, 0.15, w - 0.18, h, GILT if h < 0.1 else tone)
    for s in [-1, 1]:
        g.block(-0.56, s * (w * 0.5 - 0.13), 0.22, 1.02, 0.26, 5.12, TRIM)
        g.block(-0.63, s * (w * 0.5 - 0.13), 0.22, 1.18, 0.33, 0.63, ASH)
        g.block(-0.94, s * w * 0.212, 3.93, 0.32, 0.32, 0.07, 123)
    if i % 3:
        for j in range(9):
            a = (j / 9 - 0.5) * (w - 0.31)
            b = a + (w - 0.31) / 9
            g.face(
                (-0.86, a, 4.72),
                (-2.39, a, 3.42),
                (-2.39, b, 3.42),
                (-0.86, b, 4.72),
                tone if j % 2 or i % 2 else 187,
            )
        g.block(-2.4, 0, 3.17, 0.064, w - 0.31, 0.26, tone)
        g.block(-2.44, 0, 3.176, 0.041, w - 0.31, 0.042, GILT)


def dress(p, h, key, line):
    shops = line is regent
    points = list(orient(p.simplify(0.31)).exterior.coords)
    n = 0
    for a, b in zip(points, points[1:]):
        w = hypot(b[0] - a[0], b[1] - a[1])
        if w < 3.06:
            continue
        f = Frame(
            (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, atan2(b[0] - a[0], a[1] - b[1]), key=49300 + key % 800
        )
        centre = Point(f.x, f.y)
        r = line.distance(centre)
        if r > 22 or line.distance(Point(f.p(-6, 0)[:2])) > r - 4.7:
            continue
        if (shops and (f.x < -3960 or f.x > -3503)) or (not shops and f.x > -3342):
            continue
        n += 1
        f.block(-0.098, 0, 0.14, 0.477, w, h - 0.12, ASH)
        for z, l, t in [
            (4.97, 0.91, 0.32),
            (5.31, 1.18, 0.28),
            (h - 2.37, 0.98, 0.23),
            (h - 0.67, 1.39, 0.38),
            (h - 0.21, 0.86, 0.27),
        ]:
            f.block(-0.41, 0, z, l, w + 0.06, t, TRIM)
        bays = max(1, round(w / 4.17))
        width = w / bays
        floors = max(1, round((h - 7.21) / 3.68))
        rise = (h - 7.17) / floors
        for j in range(bays):
            g = f.child(-0.352, ((j + 0.5) / bays - 0.5) * w, key=f.key + j * 23)
            if shops:
                display(g, width, key + j // 3)
            else:
                sash(g, 0, 1.02, min(width - 0.71, 2.18), 3.03, 1)
            for k in range(floors):
                z = 5.96 + k * rise
                g.block(-0.11, 0, z, 0.24, width * 0.618, rise * 0.719, 201)
                for y in [-0.309, 0, 0.309]:
                    g.block(-0.259, y * width, z, 0.126, 0.105, rise * 0.72, TRIM)
                for y in [0.33, 0.68]:
                    g.block(-0.259, 0, z + y * rise * 0.713, 0.125, width * 0.617, 0.087, TRIM)
                g.block(-0.21, 0, z - 0.148, 0.48, width * 0.721, 0.154, TRIM)
                if k == 0:
                    g.block(-0.31, 0, z + rise * 0.719, 0.69, width * 0.75, 0.168, TRIM)
                    for s in [-1, 1]:
                        g.block(-0.18, s * 0.441 * width, 5.64, 0.522, 0.27, rise * min(2, floors), TRIM)
                    for dz in [0.11, 0.99]:
                        g.block(-0.84, 0, z + dz, 0.084, width, 0.081, IRON)
                    for k0 in range(13):
                        g.block(-0.84, (k0 - 6) * width / 13, z + 0.13, 0.063, 0.045, 0.84, IRON)
            if j % 2 == 1 and width > 3.3:
                g.gable(0.52, 0, h - 0.08, 1.47, 1.34, 3.47, LEAD)
                g.block(0.49, 0, h, 0.33, 1.64, 1.16, TRIM)
                g.block(0.234, 0, h, 0.22, 1.16, 1.02, 201)
    return n


def carriageway(line):
    # Both adjoining survey tiles keep their original side-road connections.
    spine = substring(line, 23 if line is regent else 116, line.length - 18)
    radius = 7.75 if line is regent else 5.43
    zone = spine.buffer(radius, cap_style="flat")
    face(zone, 0.276, 104)
    for d in range(6, int(spine.length - 5), 8):
        f = station(spine, d)
        for offset in [-3.75, 0, 3.75] if line is regent else [0]:
            face(rect(f, 0, offset, 2.49, 0.114), 0.282, 107)
    # Keep side street mouths open. Granite and paired paint follow the curve.
    for s in [-1, 1]:
        for d in range(1, int(spine.length - 1), 2):
            a, b = station(spine, d - 1), station(spine, d + 1)
            if a.x < -3958 or (line is pall and a.x > -3335):
                continue
            if (
                line is regent
                and any(abs(t - d) < 7 for t in (35, 78, 212, 261, 327, 390, 416, 474, 545, 582))
            ) or (line is pall and any(abs(t - d) < 6 for t in (54, 127, 212, 252, 281, 345))):
                continue
            from shapely import Polygon

            for offset, w, z, m in [
                (0, 3.72, 0.293, 105),
                (-0.19, 0.23, 0.296, 106),
                (-0.4, 0.21, 0.284, 113),
                (-0.63, 0.086, 0.287, 108),
                (-0.86, 0.086, 0.287, 108),
            ]:
                curb = Polygon(
                    [t.p(0, s * (radius + offset + u))[:2] for t, u in [(a, 0), (a, w), (b, w), (b, 0)]]
                )
                face(curb.buffer(0), z, m)
    for d in [92, 239, 370] if line is regent else [92, 210]:
        f = station(spine, d)
        for s in [-1, 1]:
            face(rect(f, 0, s * (radius + 1.03), 3.43, 1.42), 0.311, 109)
            face(rect(f, -2.42 * s, s * radius * 0.46, 0.19, radius * 0.907), 0.299, 107)
            for i in range(int(radius / 0.42)):
                face(rect(f, 1.72 * s, s * (0.22 + i * 0.42), 0.224, 0.177), 0.298, 107)


def details(plots):
    counts = []
    for line in [regent, pall]:
        carriageway(line)
        n = 0
        for i, q, h in plots:
            if h > 10 and q.area > 45 and q.distance(line) < 22:
                n += dress(q, h, i, line)
        counts.append(n)
        for d in range(36, int(line.length - 10), 24):
            f = station(line, d)
            if f.x < -3958:
                continue
            if line is pall and f.x > -3335:
                continue
            for s in (-1, 1):
                w = 9.53 if line is regent else 7.42
                if d % 48 == 12:
                    lamp(f, 0, w * s)
                else:
                    plane(*f.p(0, (w + 0.36) * s)[:2], 13030 + d + s)
    print("Quadrant and Pall Mall elevations", counts, flush=True)
