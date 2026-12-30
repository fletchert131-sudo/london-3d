"""Six existing plots, each with its own modelled street frontage and profile.
Local x runs into a building. See Tests/Elevations.md for the reference register.
"""

from math import atan2, cos, hypot, pi, sin

from bank_forms import BLACK, ENAMEL, GLASS, GREEN, IVORY, PALE, RUBY, Frame
from lettering import letters
from mesh import loft, prism
from shapely import Polygon
from shapely.geometry.polygon import orient
from shop_windows import shop
from wren import (
    ASH,
    BRONZE,
    IRON,
    LEAD,
    SHADE,
    TRIM,
    cornice,
    figure,
    order,
    pediment,
    railings,
)


def edges(p, key):
    a = list(orient(p).exterior.coords)
    for (x, y), (u, v) in zip(a, a[1:]):
        f = Frame((x + u) * 0.5, (y + v) * 0.5, atan2(u - x, y - v), key=key)
        yield f, hypot(u - x, y - v)


def pane(f, x, y, z, w, h, m=GLASS):
    a, b = y - w * 0.5, y + w * 0.5
    f.face((x, a, z), (x, a, z + h), (x, b, z + h), (x, b, z), m)


def sash(f, y, z, w, h, style=0):
    # Deep architrave, return into the glass, sill, meeting rail and raised head.
    pane(f, -0.023, y, z, w + 0.12, h + 0.08, SHADE)
    pane(f, -0.034, y, z + 0.052, w - 0.064, h - 0.06)
    for side in [-1, 1]:
        f.block(-0.086, y + side * (w * 0.5 + 0.05), z - 0.058, 0.196, 0.166, h + 0.172, TRIM)
        pane(f, -0.052, y + side * (w * 0.5 - 0.061), z, 0.053, h, ASH)
    f.block(-0.12, y, z - 0.1, 0.305, w + 0.49, 0.125, TRIM)
    f.block(-0.09, y, z + h, 0.198, w + 0.39, 0.131, TRIM)
    pane(f, -0.067, y, z + 0.49 * h, w, 0.07, ASH)
    pane(f, -0.078, y, z, 0.048, h, TRIM)
    if style:
        f.block(-0.112, y, z + h + 0.14, 0.284, w + 0.54, 0.104, ASH)
        f.block(-0.15, y, z + h + 0.245, 0.361, w + 0.66, 0.066, TRIM)
    if style == 2:
        f.gable(-0.21, y, z + h + 0.31, (w + 0.59) / 2, 0.394, 0.24, ASH)
        for s in [-1, 1]:
            f.rail((-0.239, y + s * (w + 0.69) / 2, z + h + 0.303), (-0.239, y, z + h + 0.724), 0.095, TRIM)


def pavilion(f, x, y, w, d, z, profile):
    rows = [
        [
            f.p(x + i * (d / 2 - inset), y + j * (w / 2 - inset), z + h)
            for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))
        ]
        for h, inset in profile
    ]
    loft(rows, LEAD, f.key)


def crown(f, y, z):
    f.block(2.77, y, z, 1.41, 0.55, 1.42, ASH)
    f.block(2.77, y, z + 1.34, 1.68, 0.77, 0.22, TRIM)
    for i in (-0.49, 0, 0.49):
        f.lathe(
            2.77 + i,
            y,
            [(z + 1.56, 0.164), (z + 2.12, 0.125), (z + 2.15, 0.174), (z + 2.22, 0.171)],
            SHADE,
            8,
        )


def lancasters(p, _):
    key = 61600
    # Fifteen plots across the listed front. Lower down, the cornice bands run
    # through the party walls. The three eastern houses step out as one group.
    prism(p, 0.001, 18.32, ASH, key, LEAD)
    for f, w in edges(p, key):
        front = f.s > 0.9
        if front:
            foregarden(f, w)
        long = w > 90
        count = 45 if long else 8
        bay = w / count
        if long:
            f.face(
                (-0.07, -w / 2, 18.31),
                (1.26, -w / 2, 21.64),
                (1.26, w / 2, 21.64),
                (-0.07, w / 2, 18.31),
                LEAD,
            )
        for i in range(count):
            y = (i + 0.5) * bay - w / 2
            east = front and i < 9
            t = f.child(-0.52 if east else 0, y)
            if east:
                t.block(0.251, 0, 0.02, 0.514, bay, 18.3, ASH)
            # Keep the new datum slightly proud of the projecting wall.
            t = t.child(-0.022, 0)
            for j, (z, h) in enumerate(
                ((0.86, 2.8), (4.53, 2.91), (8.71, 2.23), (12.08, 2.03), (15.35, 1.57))
            ):
                sash(t, 0, z, 1.36 if j < 3 else 1.19, h, 2 if j == 1 and not east else int(j == 2))
            if front:
                for s in [-1, 1]:
                    t.block(-0.137, s * 0.941, 0.23, 0.29, 0.222, 3.61, TRIM)
                    if east:
                        order(t, -0.202, s * 0.99, 4.35, 3.45, 0.163, 8)
                    else:
                        t.block(-0.132, s * 0.958, 4.29, 0.248, 0.224, 3.2, ASH)
                        t.block(-0.175, s * 0.958, 7.38, 0.32, 0.37, 0.214, TRIM)
                if east:
                    for j in range(10):
                        a, b = j * pi / 10, (j + 1) * pi / 10
                        t.rail(
                            (-0.18, 0.879 * cos(a), 7.53 + 0.641 * sin(a)),
                            (-0.18, 0.879 * cos(b), 7.53 + 0.641 * sin(b)),
                            0.122,
                            TRIM,
                        )
            if i % 3 == 1 and long:
                span = 3 * bay - 0.092
                t.block(-0.637, 0, 4.086, 1.35, span, 0.239, TRIM)
                railings(t, -1.24, 0, 4.295, span - 0.062, 0.835, 0.172)
                for s in [-1, 1]:
                    t.block(-0.481, s * bay, 3.81, 0.99, 0.352, 0.29, ASH)
                    for z in (4.48, 5.1):
                        t.block(-0.68, s * (span * 0.5 - 0.033), z, 1.17, 0.045, 0.051, IRON)
                if front:
                    crown(f, y + bay, 21.6)
            if long:
                d = f.child(0.15, y)
                d.block(0.43, 0, 18.65, 0.899, 1.41, 2.13, ASH)
                d.block(0.493, 0, 20.74, 1.26, 1.621, 0.14, LEAD)
                sash(d.child(-0.025, 0), 0, 18.78, 0.974, 1.74)
        for z in (3.89, 8.35, 11.61, 14.71):
            f.block(-0.348, 0, z, 0.728 if front else 0.72, w, 0.135, TRIM)
        cornice(f, -0.31, 0, 17.38, w, 0.928, front)
    prism(p.buffer(-1.22, join_style="mitre"), 18.23, 21.65, LEAD, key, LEAD)


def park_modern(p, _):
    # Nine storeys. The map value here was a 19.95 m proxy. Fit the front
    # curvature in the plot and roll the projecting terrace lips round the ends.
    key = 61601
    main, w = max(edges(p, key), key=lambda x: x[1])

    def ribbon(inset, wave):
        line = p.buffer(-3.3, join_style="mitre").buffer(3.3 - inset, quad_segs=9)
        out = []
        for x, y in line.segmentize(1.07).exterior.coords:
            u = (x - main.x) * main.c + (y - main.y) * main.s
            v = (y - main.y) * main.c - (x - main.x) * main.s
            dx = wave * max(0, 1 - abs(u) / 5) * (0.5 + 0.5 * cos(12 * pi * v / w))
            out.append((x - dx * main.c, y - dx * main.s))
        return Polygon(out)

    prism(ribbon(0.34, 0), 0.001, 4.16, GLASS, key, LEAD)
    for f, length in edges(p, key):
        if length > 17:
            b = f.child(0.34, 0)
            count = round(length / 1.59)
            for i in range(1, count):
                y = (i / count - 0.5) * length
                if abs(y) < length * 0.5 - 2.85:
                    b.block(-0.073, y, 0.16, 0.172, 0.098, 3.88, BRONZE)
            if length > 50:
                dining(b.child(1.044, 0), w)
                b.block(-0.365, 0, 3.15, 1.07, length - 5.9, 0.808, BLACK)
                letters(b, "THE PARK", -0.914, w * 0.36, 3.35, 5.64, 0.414, IVORY)
                for i in range(8):
                    q = b.child(0, w * 0.36 - 3.5 + i)
                    q.face(
                        (-0.922, -0.497, 3.254),
                        (-2.48, -0.497, 3.232),
                        (-2.48, 0.497, 3.232),
                        (-0.922, 0.497, 3.254),
                        RUBY,
                    )
                    q.block(-2.48, 0, 3.078, 0.039, 0.993, 0.16, RUBY)
    for k in range(9):
        z = 4.1 + 3.36 * k
        step = 0.36 if k < 5 else 0.751 if k < 7 else 1.78
        outer = ribbon((-0.64 if k < 5 else -0.51 if k < 8 else 1), 0.85 if k != 8 else 0.22)
        prism(outer, z - 0.136, z + 0.181, BRONZE, key, LEAD)
        prism(outer.buffer(-0.068), z - 0.234, z - 0.14, BLACK, key, BLACK)
        if k == 8:
            break
        body = ribbon(step, 0.13)
        prism(body, z + 0.163, z + 3.13, GLASS, key, LEAD)
        pts = list(body.exterior.coords)
        for a, b in zip(pts, pts[1:]):
            if hypot(a[0] - b[0], a[1] - b[1]) < 0.781:
                continue
            f = Frame(*a, atan2(b[0] - a[0], a[1] - b[1]), key=key)
            f.block(0, 0, z + 0.177, 0.168, 0.064, 2.96, BLACK)
        for i in range(1, 12):
            t = main.child(step - 0.166, w * (i / 12 - 0.5))
            if i % 2 == 0 or k >= 5:
                t.block(-0.04, 0, z + 0.173, 0.373, 1.27 if k < 5 else 0.824, 2.983, PALE)
            elif i % 2 and k < 4:
                t.block(-0.051, 0, z + 0.179, 0.409, 0.766, 2.982, BRONZE)
        rim = outer.buffer(-0.117)
        pts = list(rim.exterior.coords)
        for a, b in zip(pts, pts[1:]):
            size = hypot(a[0] - b[0], a[1] - b[1])
            if size < 0.014:
                continue
            f = Frame(*a, atan2(b[0] - a[0], a[1] - b[1]), key=key)
            f.block(0, size / 2, z + 1.157, 0.057, size + 0.014, 0.054, BRONZE)
            if k in (0, 4, 5, 6, 7) or (a[0] - main.x) * main.c + (a[1] - main.y) * main.s > 1:
                count = max(1, round(size / 0.173))
                for j in range(count):
                    f.block(0, size * j / count, z + 0.166, 0.025, 0.027, 1.009, IRON)
            else:
                f.block(0, 0, z + 0.166, 0.039, 0.047, 1.009, IRON)
                f.block(0, size / 2, z + 0.308, 0.032, size, 0.043, BRONZE)
    prism(outer.buffer(-3.56), z + 0.18, z + 1.312, LEAD, key, LEAD)


def great_western(p, _):
    key = 61602
    # Praed Street. The two advanced corner pavilions are already in the
    # footprint. Read them separately so the forecourt stays recessed.
    prism(p, 0.001, 16.61, ASH, key, LEAD)
    for f, w in edges(p, key):
        towards = f.s > 0.52 and f.c < -0.445
        centre = towards and w > 58
        tower = towards and 8 < w < 12
        if tower:
            f.block(4.208, 0, 16.59, 8.419, w, 7.32, ASH)
            for s in (-1, 1):
                f.block(-0.156, s * (w / 2 - 0.317), 0.23, 0.386, 0.6, 23.203, TRIM)
                for j in range(41):
                    pane(f, -0.359, s * (w / 2 - 0.317), 0.411 + j * 0.55, 0.606, 0.035, SHADE)
            cornice(f, -0.123, 0, 22.79, w, 1.04, True)
            railings(f, -0.03, 0, 23.81, w, 0.662, 0.187)
            pavilion(
                f,
                4.18,
                0,
                w,
                8.58,
                23.9,
                [(0, 0), (0.44, 0.17), (1.58, 0.38), (2.21, 0.93), (2.98, 1.95), (3.62, 2.46), (4.14, 2.59)],
            )
            f.block(4.18, 0, 28, 3.565, w - 4.89, 0.22, TRIM)
            for s in (-1, 1):
                t = f.child(4.17, s * w / 2, s * pi / 2)
                for j in (-1.89, 1.89):
                    for z in (16.97, 20.39):
                        sash(t, j, z, 1.21, 1.98)
        if w < 2.2:
            continue
        count = 21 if centre else 2 if tower else max(1, round(w / 3.31))
        bay = w / count
        cornice(f, 0, 0, 15.658, w, 0.96, towards)
        for z in (4.38, 12.31):
            f.block(-0.168, 0, z, 0.39, w, 0.179, TRIM)
        for j in range(count):
            v = (j + 0.5 - count * 0.5) * bay
            advanced = centre and abs(j - 10) <= 3
            x = -0.382 if advanced else 0
            if centre and abs(j - 10) <= 2:
                x = -0.779
            t = f.child(x, v)
            if advanced:
                t.block(0.5, 0, 0.111, 1.012, bay, 16.539, ASH)
                t.block(-0.226, 0, 12.31, 0.51, bay, 0.185, TRIM)
            if centre and abs(j - 10) < 2:
                pane(t, -0.066, 0, 0.204, bay - 0.318, 4.265)
                t.block(-0.132, -bay * 0.5 + 0.128, 0.196, 0.485, 0.43, 4.22, SHADE)
                t.block(-0.128, 0, 0.215, 0.255, 0.071, 3.964, BRONZE)
                t.block(-0.214, 0, 3.104, 0.44, bay, 0.152, BRONZE)
            else:
                sash(t, 0, 0.904, 1.526, 2.74)
            sash(t, 0, 5.026, 1.411, 2.771, 1 if advanced else 2)
            sash(t, 0, 9.583, 1.385, 2.198, 1)
            sash(t, 0, 12.893, 1.268, 2.025)
            if tower:
                sash(t, 0, 16.968, 1.424, 2.18, 1)
                sash(t, 0, 20.39, 1.424, 1.968)
            if centre:
                d = f.child(0.798, v)
                d.block(0.729, 0, 16.62, 1.558, 1.806, 2.103, ASH)
                sash(d.child(-0.072, 0), 0, 16.787, 1.146, 1.675, 2)
                if j % 4 == 1:
                    crown(f, v + bay / 2, 20.463)
        if not centre:
            continue
        pavilion(f, 7.4, 0, w, 14, 16.6, [(0, 0), (3.91, 1.731)])
        pavilion(f, 6.42, 0, bay * 7.16, 13.19, 16.59, [(0, 0), (5.93, 2.068)])
        pediment(f, -1.113, 16.687, 5.32 * bay, 2.59, 2.9)
        cornice(f, -0.714, 0, 15.586, bay * 7, 1.05, True)
        for j in range(-3, 4):
            figure(f.child(-1.222, j * 1.456, z=16.822), 1.833 - abs(j) * 0.345, TRIM)
        for i in (-2, -1, 0, 1, 2):
            order(f, -1.026, (i - 0.5) * bay, 9.473, 5.95, 0.231, 10)
        order(f, -1.026, 2.5 * bay, 9.473, 5.95, 0.231, 10)
        f.block(-2.414, 0, 4.33, 4.455, 14, 0.51, LEAD)
        letters(f, "HILTON LONDON PADDINGTON", -4.661, 0, 4.414, 10.867, 0.346, IVORY)
        for side in (-1, 1):
            order(f, -4.111, side * 6.39, 0.134, 4.236, 0.23, 10)
            for i in range(1, 6):
                f.block(-2.61, side * i * 1.021, 4.271, 3.6, 0.109, 0.081, IVORY)
            f.rail((-0.88, side * 5.83, 6.15), (-4.11, side * 5.83, 4.832), 0.048, BRONZE)


def victoria(p, h):
    kings = h > 50
    key = 61604 if kings else 61603
    storeys = 13 if kings else 11
    pitch = (h - 8.3) / storeys
    # Set back the penthouses, keeping the zig-zag plan of the offices.
    shoulder = h - pitch * 2
    if kings:
        # Recess the lower glass beside the rear service road.
        from shapely import LineString

        drive = LineString(
            [(-3684.94, -1356.94), (-3690.56, -1357.74), (-3698, -1360.55), (-3721.47, -1373.95)]
        )
        prism(p.difference(drive.buffer(2.23)), 0.001, 4.138, GLASS, key, LEAD)
        prism(p, 4.138, shoulder, GLASS, key, LEAD)
    else:
        prism(p, 0.001, shoulder, GLASS, key, LEAD)
    for perimeter, lo, hi in (
        (p, 0, storeys - 2),
        (p.buffer(-1.36, join_style="mitre"), storeys - 2, storeys),
    ):
        if lo:
            prism(perimeter, shoulder - 0.11, h, GLASS, key, LEAD)
        for f, w in edges(perimeter, key):
            if w < 0.41:
                continue
            front = f.s > 0.4
            side = front or abs(f.c) > 0.89
            pitch_y = 2.21 if kings else 1.48
            count = max(1, round(w / pitch_y))
            width = w / count
            if lo == 0:
                f.block(-0.282, 0, 4.11, 0.661, w, 0.243, BRONZE)
                f.block(-0.684, 0, 7.675, 1.45, w, 0.613, ASH if kings else LEAD)
                for i in range(count):
                    y = (i + 0.5) * width - w / 2
                    f.block(-0.131, y, 4.242, 0.31, 0.109, 3.526, IRON)
                    # The east edge of the office meets the narrow pedestrian route.
                    east = not kings and f.c < -0.92
                    rear = kings and (f.s < -0.4 or f.c > 0.82)
                    if i % 3 == 1 and not front and not east and not rear:
                        f.block(-0.598, y, 0.001, 1.235, 0.446, 7.746, TRIM if kings else SHADE)
                        f.block(-0.604, y, 0.001, 1.276, 0.488, 0.457, LEAD)
                if front and w > 3.6:
                    # Tenancy anchors in places.json, projected along the public
                    # edge. Names refer to this source snapshot, not a live directory.
                    names = [None] * max(1, round(w / 7.8))
                    if kings:
                        names[0] = "THE IVY"
                    elif f.x < -3780:
                        names[-1] = "LANE7"
                    elif -3769 < f.x < -3760:
                        names[-1] = "M"
                    elif -3757 < f.x < -3752:
                        names[0] = "JOE AND THE JUICE"
                    elif -3730 < f.x < -3719:
                        names[len(names) // 2] = "CAMINO"
                    for j, name in enumerate(names):
                        unit = w / len(names)
                        t = f.child(-0.04, (j + 0.5) * unit - w / 2)
                        shop(
                            t,
                            unit - 0.03,
                            name,
                            GREEN
                            if name == "THE IVY"
                            else PALE
                            if name == "JOE AND THE JUICE"
                            else RUBY
                            if name == "CAMINO"
                            else BLACK,
                            False,
                        )
            for k in range(lo, hi):
                z = 8.3 + k * pitch
                top = k == hi - 1
                deep = (1.46 if front else 0.77) if kings else 0.507
                f.block(
                    -deep * 0.477, 0, z - 0.068, deep, w, 0.223 if not top else 0.295, TRIM if kings else ASH
                )
                f.block(-0.133, 0, z + 0.15, 0.287, w, 0.424 if kings else 0.67, BRONZE if kings else SHADE)
                f.block(-0.068, 0, z + pitch - 0.302, 0.161, w, 0.214, LEAD)
                if kings:
                    f.block(-deep + 0.097, 0, z + 1.156, 0.067, w, 0.062, BRONZE)
                    f.block(-deep + 0.112, 0, z + 0.139, 0.046, w, 0.609, SHADE)
                for i in range(count):
                    y = (i + 0.5) * width - w / 2
                    f.block(-0.071, y, z + 0.082, 0.156, 0.064, pitch - 0.068, IRON)
                    if kings:
                        # Deep pale fins and open loggias, staggered between storeys.
                        if (i + k) % 3 != 0 or i == 0:
                            f.block(
                                -0.5 * deep,
                                -w * 0.5 + 0.106 + i * width,
                                z + 0.104,
                                deep,
                                0.205,
                                pitch - 0.104,
                                ASH,
                            )
                        else:
                            f.block(-0.237, y, z + 0.144, 0.509, 0.756, pitch - 0.22, BRONZE)
                    else:
                        # Narrow anodised blades with a dark break behind each fin.
                        depth = 0.28 + 0.448 * (0.5 + 0.5 * cos(i * 0.86 + k * 0.47 + f.x)) if side else 0.233
                        f.block(-0.179 - depth / 2, y, z + 0.164, depth, 0.065, pitch - 0.265, TRIM)
                        for a in (0.231, pitch - 0.244):
                            pane(f, -0.129, y, z + a, 0.223, 0.084, BRONZE)
        prism(perimeter.buffer(0.182), 8.3 + hi * pitch - 0.035, 8.3 + hi * pitch + 0.156, TRIM, key, LEAD)
    roof = p.buffer(-4.67, join_style="mitre")
    prism(roof, h + 0.084, h + 1.73, LEAD, key, LEAD)
    for f, w in edges(roof, key):
        for j in range(8):
            f.block(-0.063, 0, h + 0.289 + j * 0.171, 0.148, w, 0.052, IRON)


SITES = {
    95307276: lancasters,
    753293010: park_modern,
    732443283: great_western,
    385880916: victoria,
    385880915: victoria,
}


def one_two_three(p, _):
    # The four-tier street grid continues across the shop line. The upper
    # storeys retreat in shorter lengths rather than filling a single slab.
    key = 61605
    from fleet import rect
    from mesh import pieces

    # The Thirleby Road centre line crosses the north frontage 16.19 m
    # west of its midpoint. Keep both lanes and both pavements open.
    main, _width = max(edges(p, key), key=lambda pair: pair[1])
    portal = main.child(0, -16.12)
    opening = rect(portal, 6.47, 0, 18, 10.54)
    # Set the glazing behind the public footpaths along both retail wings.
    arcades = [
        rect(t, 0.531, 0, 1.661, width + 0.13) for t, width in edges(p, key) if t.s < -0.92 and width > 30
    ]
    from shapely import unary_union

    for pier in pieces(p.difference(opening).difference(unary_union(arcades))):
        prism(pier, 0.001, 5.07, GLASS, key, LEAD)
    for part in pieces(p.difference(opening).intersection(unary_union(arcades))):
        if part.area > 0.01:
            prism(part, 4.082, 5.07, GLASS, key, LEAD)
    prism(p, 5.07, 18.64, GLASS, key, LEAD)
    portal.block(6.465, 0, 4.979, 13.93, 10.61, 0.112, LEAD)
    for s in (-1, 1):
        portal.block(6.455, 5.216 * s, 0.191, 12.966, 0.13, 4.89, SHADE)
        for j in range(10):
            portal.block(0.647 + 1.293 * j, 5.126 * s, 0.235, 1.273, 0.054, 4.724, PALE)
        portal.block(6.452, 5.026 * s, 0.226, 12.94, 0.163, 0.442, LEAD)
        portal.block(6.452, 5.06 * s, 4.297, 12.94, 0.218, 0.139, BRONZE)
        for j in range(5):
            portal.block(1.366 + 2.56 * j, s * 3.694, 4.873, 1.427, 0.303, 0.125, BLACK)
            portal.block(1.366 + 2.56 * j, s * 3.694, 4.861, 1.318, 0.205, 0.021, IVORY)
    for end in (0, 12.93):
        portal.block(end, 0, 4.869, 1.156, 10.891, 0.316, PALE)
        for s in (-1, 1):
            portal.block(end, 5.238 * s, 0.195, 1.151, 0.327, 4.736, TRIM)
    letters(portal, "THIRLEBY ROAD", -0.593, 0, 4.914, 3.681, 0.211, BLACK)

    for f, w in edges(p, key):
        if w < 1.14:
            continue
        count = max(1, round(w / 5.711))
        bay = w / count
        north = f.s < -0.92
        for j in range(count):
            t = f.child(0, (j + 0.5) * bay - w * 0.5)
            # Raise the lower edge of the facade grid across the opening.
            mouth = opening.intersects(rect(t, 0, 0, 1, bay))
            start = 5.08 if mouth else 4.095
            t.block(-0.208, -bay / 2 + 0.187, start, 0.453, 0.371, 18.789 - start, PALE)
            for k in range(4):
                z = 4.269 + k * 3.571
                if k == 0 and mouth:
                    pane(t, -0.04, 0, 5.121, bay - 0.339, 0.271, LEAD)
                    continue
                for d in (-0.183, 0.183):
                    t.block(-0.091, bay * d, z, 0.196, 0.072, 3.567, BRONZE)
                pane(t, -0.04, 0, z + 0.471, bay - 0.339, 0.485, LEAD)
                if (k * 3 + j * 7) % 11 < 3:
                    t.block(-0.147, 0.27 * bay, z + 0.443, 0.306, bay * 0.29, 2.993, BRONZE)
        for z in (4.1, 7.671, 11.242, 14.813, 18.384):
            if z < 5 and opening.intersects(rect(f, 0, 0, 1, w)):
                for piece in pieces(rect(f, 0, 0, 0.52, w).difference(opening)):
                    prism(piece, z, z + 0.426, PALE, key, PALE)
                continue
            f.block(-0.23, 0, z, 0.526, w, 0.426, PALE)
            f.block(-0.213, 0, z + 0.411, 0.473, w, 0.117, LEAD)
        if not north or w < 30:
            continue
        signs = (
            {1: "MOSS", 3: "BOOTS OPTICIANS", 6: "COCO", 9: "HOTEL CHOCOLAT", 10: "SUTTONS", 11: "SCRIBBLER"}
            if w > 100
            else {}
        )
        units = 13 if w > 100 else 4
        for j in range(units):
            y = (j + 0.5) * w / units - w * 0.5
            width = w / units - 0.06
            if w > 100 and j in (4, 5):
                lower, upper = y - width / 2, y + width / 2
                if j == 4:
                    upper = -21.58
                else:
                    lower = -10.66
                y, width = (lower + upper) / 2, upper - lower
            shop(f.child(1.354, y), width, signs.get(j), [BLACK, BRONZE, ENAMEL, BLACK][j % 4], False)
        if w > 100:
            for a, b, height in ((-62, -16, 2), (-15, 19, 4), (20, 61, 3)):
                for k in range(height):
                    inset = 1.63 + 1.723 * k
                    z = 18.615 + 3.427 * k
                    t = f.child(inset, (a + b) * 0.5)
                    length = b - a - 1.66 * k
                    depth = (12.33 if a < 20 else 17.63) - inset
                    t.block(depth * 0.5, 0, z, depth, length, 3.433, GLASS)
                    t.block(depth * 0.5 - 0.03, 0, z + 3.242, depth + 0.57, length + 0.38, 0.266, TRIM)
                    for i in range(round(length / 1.56)):
                        t.block(
                            -0.063,
                            (i + 0.5) * length / round(length / 1.56) - length * 0.5,
                            z,
                            0.138,
                            0.084,
                            3.315,
                            BRONZE,
                        )
                    t.block(-1.191, 0, z + 0.966, 0.073, length, 0.075, IRON)
                    for i in range(round(length / 2)):
                        t.block(
                            -1.191,
                            (i + 0.5) * length / round(length / 2) - length * 0.5,
                            z,
                            0.036,
                            0.065,
                            0.969,
                            IRON,
                        )


SITES[118705197] = one_two_three


def foregarden(f, w):
    # Enclosed planted courts between the pedestrian walk and the terrace.
    # Leave the pavement by the public road clear for the existing stops.
    import json

    from fleet import rect
    from mesh import cap, pieces, plan, root
    from park_fittings import leaf

    # Keep the mapped drive clear from Leinster Terrace round the turning
    # circle. Cut planting back to the outside of its full 4.2 m strip.
    from shapely import LineString, Point, unary_union
    from trees import plane

    tile = json.loads((root / "Model/royal.json").read_bytes())
    drives = [
        LineString(q)
        for _, r, q in tile["roads"]
        if r == 2.1 and LineString(q).distance(Point(f.x, f.y)) < 25
    ]
    lane = unary_union([q.buffer(2.13, quad_segs=6) for q in drives])
    for part in pieces(lane):
        cap(plan(part, 0.242), 105, 61029)
    for part in pieces(lane.difference(lane.buffer(-0.162))):
        cap(plan(part, 0.246), 106, f.key)
    garden = rect(f, -10.59, 0, 15.37, w - 7.36).difference(lane.buffer(0.258))
    for part in pieces(garden):
        cap(plan(part, 0.232), 105, 61029)
    for side in (-1, 1):
        ends = rect(f, -11.61, side * (w / 2 - 3.31), 17.964, 0.287).difference(lane.buffer(0.09))
        for piece in pieces(ends):
            prism(piece, 0.057, 0.739, SHADE, f.key, TRIM)
    for y, a, b in ((-29.84, -58.72, -0.96), (7.52, -0.96, 16.0), (37.36, 16.0, 58.72)):
        x = -21.04 if y == 7.52 else -19.46
        f.block(x, y, 0.047, 0.347, b - a, 0.571, ASH)
        railings(f, x, y, 0.619, b - a, 0.985, 0.156)
        for v in (a + 0.23, b - 0.23):
            f.block(x, v, 0.02, 0.547, 0.522, 1.701, ASH)
            f.block(x, v, 1.684, 0.674, 0.663, 0.172, TRIM)
    for v in (-0.96, 16.0):
        f.block(-20.23, v, 0.063, 1.57, 0.349, 0.56, ASH)
    for i in range(5):
        y = (i - 2) * w / 5.39
        t = f.child(0, y)
        for a in (-1, 1):
            x = -10.73 + 3.27 * a
            bed = rect(t, x, 0, 5.49, 20.83).intersection(garden)
            for part in pieces(bed):
                if part.area < 1:
                    continue
                prism(part, 0.18, 0.32, SHADE, f.key, 2)
                for hedge in pieces(part.difference(part.buffer(-0.358))):
                    if hedge.area > 0.09:
                        prism(hedge, 0.315, 0.767, 141, f.key, 141)
            for j in range(5):
                v = (j - 2) * 4.814
                if not garden.contains(Point(t.p(x, v)[:2]).buffer(0.886)):
                    continue
                t.ball(x, v, 0.963, 0.517, 0.551, 0.649, 141, 10, 5)
                for k in range(23):
                    b = k * 2.399
                    pos = t.p(x + 0.709 * cos(b), v + 0.679 * sin(b))
                    if garden.contains(Point(*pos[:2])):
                        leaf(
                            t,
                            x + 0.709 * cos(b),
                            v + 0.679 * sin(b),
                            0.529 + 0.107 * sin(3 * b),
                            b,
                            0.71,
                            0.098,
                            0.136,
                            0.018,
                            43 if k % 4 else 45,
                        )
        for side in (-1, 1):
            v = side * 6.3
            if garden.contains(Point(t.p(-10.47, v)[:2]).buffer(1.392)):
                t.lathe(
                    -10.47,
                    v,
                    [(0.18, 1.12), (0.726, 1.24), (0.76, 1.341), (0.869, 1.34), (0.872, 0.057)],
                    TRIM,
                    18,
                )
                t.ball(-10.47, v, 1.192, 1.14, 1.13, 0.934, 141, 13, 6)
            x0, y1, _ = t.p(-14.17, v)
            if garden.contains(Point(x0, y1).buffer(1.33)):
                plane(x0, y1, 41254 + i * 5 + side, 0.58 + 0.037 * ((i + side) % 4))
        for part in pieces(rect(t, -17.226, 0, 1.119, 20.877).intersection(garden)):
            if part.area > 0.12:
                prism(part, 0.062, 1.293, 141, f.key, 141)
        # Skylights with narrow raised seams across the lead roof.
        for j in (-1, 0, 1):
            roof = t.child(10.341, j * 6.98, z=21.62)
            roof.block(0, 0, 0, 3.647, 3.555, 0.282, LEAD)
            roof.block(0, 0, 0.262, 3.428, 3.337, 0.146, GLASS)
            for k in range(-2, 3):
                roof.block(0, 0.652 * k, 0.398, 3.458, 0.068, 0.068, IRON)


def dining(f, w):
    # Tables with small individual standards and planted dividers below the canopy.
    from park_fittings import planter

    for i in range(4):
        y = w * 0.36 + (i - 1.5) * 1.74
        f.lathe(
            -1.754,
            y,
            [(0.198, 0.317), (0.255, 0.249), (0.263, 0.052), (0.927, 0.051), (0.931, 0.365), (0.989, 0.365)],
            BRONZE,
            12,
        )
        for s in (-1, 1):
            t = f.child(-1.754, y + 0.592 * s)
            t.block(0, 0, 0.65, 0.409, 0.404, 0.069, BLACK)
            t.block(0, s * 0.171, 0.684, 0.419, 0.053, 0.462, BRONZE)
            for a in (-1, 1):
                for b in (-1, 1):
                    t.block(a * 0.171, b * 0.174, 0.206, 0.036, 0.036, 0.46, IRON)
    for i in range(-2, 3):
        if abs(i) == 2:
            planter(f.child(-1.757, w * 0.36 + i * 1.722, z=0.218))


def city_hall_drive(p, h, lines):
    # OSM 736359402 is a covered section of the 4.2 m service drive.
    # Keep the existing tower above it, with a separate ground storey.
    from mesh import cap, pieces, plan
    from route import station
    from shapely import Point

    (lane,) = (c for _, w, c in lines if w == 2.1 and c.coords[0] == (-3660.11, -1352.05))
    key = 42217
    prism(p, 4.053, h, 30 + 16409717 % 7, key, 23)
    tunnel = lane.buffer(2.29, cap_style="square")
    for base in pieces(p.difference(tunnel)):
        prism(base, 0.001, 4.055, SHADE, key, LEAD)
        for f, length in edges(base, key):
            if length < 1.22:
                continue
            count = max(1, round(length / 2.1))
            w = length / count
            for i in range(count):
                q = f.child(0, (i + 0.5) * w - length / 2)
                panel = ASH if lane.distance(Point(q.x, q.y)) < 2.4 else GLASS
                pane(q, -0.041, 0, 0.5, w - 0.126, 3.329, panel)
                q.block(-0.075, -w * 0.473, 0.19, 0.165, 0.087, 3.846, BRONZE)
            f.block(-0.064, 0, 0.183, 0.209, length, 0.319, LEAD)
    cap(plan(lane.buffer(2.1, cap_style="square"), 0.231), 104, 61606)
    for i in range(6):
        t = station(lane, 2.35 + 4.09 * i).child(0, 0, key=61606)
        for s in (-1, 1):
            t.block(0, 1.56 * s, 3.95, 1.62, 0.294, 0.11, IRON)
            t.block(0, 1.56 * s, 3.94, 1.459, 0.174, 0.016, IVORY)
