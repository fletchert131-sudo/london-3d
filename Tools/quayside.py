"""From Marsh Wall to the swing bridge, following the South Dock waterline."""

from math import atan2, cos, dist, pi, sin, tau
from random import Random

import shapely as sh
from bank_forms import Frame
from canary import roof_plant
from lettering import letters
from marsh import quay
from mesh import cap, plan, prism
from pancras import course, panel
from shapely.geometry.polygon import orient
from wardian import (
    ALLOY,
    BLUE,
    DARK,
    GLASS,
    GREY,
    LIGHT,
    ROOM,
    STEEL,
    WHITE,
    planting,
    tree,
)
from wren import OAK

HOTEL, NOVOTEL, HARCOURT = 142296525, 365809829, 381545886
ADMIRALS = range(356970543, 356970550)
EXCLUDE = {HOTEL, NOVOTEL, HARCOURT, *ADMIRALS}
CAMERAS = [
    ("Marsh Wall hotels", (4178, -822, 91), (4240, -936, 53), 69),
    ("Admirals Way", (4479, -928.37, 2.04), (4449, -927.22, 4.45), 65),
    ("South Quay swing bridge", (4388, -870, 43), (4453, -892, 10), 58),
]


def edges(p, key):
    pts = list(orient(p).exterior.coords)
    for idx in range(1, len(pts)):
        a, b = pts[idx - 1], pts[idx]
        yield (
            Frame(
                (a[0] + b[0]) / 2,
                (a[1] + b[1]) / 2,
                atan2(b[1] - a[1], b[0] - a[0]),
                key=key,
            ),
            dist(a, b),
        )


def label(f, word, z, w, h, y):
    letters(f.child(0, y, pi / 2), word, 0, 0, z, w, h, LIGHT)


def entrance(f, w, title):
    f.block(0, -1.13, 4.16, w, 2.45, 0.31, DARK)
    f.block(0, -2.31, 4.42, w, 0.15, 0.104, STEEL)
    label(f, title, 4.24, w * 0.65, 0.16, -2.38)
    for s in (-1, 1):
        f.block(s * (w * 0.5 - 0.23), -1.98, 0.08, 0.18, 0.18, 4.09, STEEL)
        f.block(s * 0.93, -0.28, 0.12, 1.83, 0.14, 3.26, GLASS)
        f.block(s * 0.12, -0.41, 0.83, 0.04, 0.08, 1.05, ALLOY)
        f.block(s * 1.89, -0.25, 0.12, 0.13, 0.45, 3.26, DARK)
        f.block(s * 0.93, -0.38, 1.46, 1.84, 0.027, 0.095, WHITE)
    f.block(0, -0.29, 3.38, 3.96, 0.43, 0.22, DARK)
    f.block(0, -2.1, 4.127, w - 0.47, 0.085, 0.042, LIGHT)


def lobby(p, key, h):
    for g, b in edges(p, key):
        panel(g, 0, 0, 0.07, b, h - 0.07, 20)
        n = max(1, round(b / 1.7))
        for i in range(n):
            g.block((i / n - 0.5) * b, -0.05, 0.07, 0.08, 0.16, h - 0.07, STEEL)
        for z in (0.11, 3.17, h - 0.42):
            course(g, 0, 0, z, b, 0.18, 0.19, DARK)
    cap(plan(p, h), GREY, key)


def roof(p, z, f, units):
    cap(plan(p, z), GREY, f.key)
    for g, b in edges(p, f.key):
        g.block(0, 0.09, z, b, 0.18, 0.61, STEEL)
        g.block(0, 0.08, z + 0.61, b, 0.26, 0.1, ALLOY)
    for x, y in units:
        roof_plant(f, x, y, z)


def harcourt(p, rng):
    # L-plan. Two deeply recessed sky gardens interrupt the long curtain walls.
    key = 57820
    inset = p.buffer(-2.16, join_style="mitre")
    lobby(inset, key, 7.18)
    entrance(max(edges(inset, key), key=lambda v: v[0].y)[0], 8.15, "HARCOURT")
    y0 = 7.18
    dz = (191.65 - y0) / 54
    prism(p, y0, y0 + 0.41, STEEL, key)
    for g, b in edges(p, key):
        n = round(b / 1.52)
        pitch = b / n
        long = b > 24
        for level in range(54):
            z = y0 + level * dz
            deck = level in (16, 17, 34, 35)
            back = 2.65 if deck and not long else 0
            panel(g, 0, back, z, b, dz, DARK)
            for i in range(n):
                x = (i + 0.5 - n * 0.5) * pitch
                m = (
                    rng.choice([BLUE, GLASS, GLASS, ROOM, GLASS, 192, ROOM])
                    if level < 52
                    else BLUE
                )
                panel(
                    g,
                    x,
                    back - 0.03,
                    z + 0.18,
                    pitch - 0.072,
                    dz - 0.24,
                    237 if back and i % 4 else m,
                )
                if i % 3 == 1:
                    panel(g, x, back - 0.059, z + 0.25, pitch - 0.08, 0.43, GREY)
            if back:
                if level in (16, 34):
                    g.block(0, 1.37, z, b, 2.78, 0.22, 173)
                    g.block(0, 0.09, z + 1.32, b, 0.084, 0.066, STEEL)
                    panel(g, 0, 0.09, z + 0.24, b, 0.43, BLUE)
                    for k in (-1, 1):
                        x = k * b * 0.27
                        planting(g, x, 0.75, z + 0.22, 3.42, 0.76, rng)
                        tree(g, x, 1.03, z + 0.43, 4.52, rng)
                else:
                    g.block(0, 1.34, z + dz - 0.27, b, 2.74, 0.27, WHITE)
                    g.block(0, 1.13, z + dz - 0.33, b - 0.4, 0.14, 0.07, LIGHT)
            else:
                course(g, 0, -0.03, z, b, 0.125, 0.23, STEEL if not long else DARK)
        for i in range(n + 1):
            x = (i / n - 0.5) * b
            fin = long and i % 2 == 0
            g.block(
                x,
                -0.151,
                y0,
                0.64 if fin else 0.08,
                0.37 if fin else 0.09,
                191.65 - y0,
                WHITE if fin else STEEL,
            )
            if fin:
                for j in range(3, 54, 3):
                    panel(g, x, -0.35, y0 + j * dz, 0.64, 0.042, GREY)
        if long:
            for k in (-1, 1):
                g.block(k * (b / 2 - 0.34), -0.09, 191.6, 0.46, 0.6, 1.74, WHITE)
            g.block(0, -0.09, 193.34, b - 0.22, 0.65, 0.44, WHITE)
    f = Frame(4566.6, -1021.6, -0.196, key=key)
    roof(p, 191.65, f, [(0, 0), (0, 8), (10, 0), (16, 0)])


def novotel(p, rng):
    key = 57821
    lobby(p.buffer(-0.39, join_style="mitre"), key, 6.2)
    prism(p, 6.2, 20.15, GREY, key)
    for i, (g, b) in enumerate(edges(p, key)):
        for j in range(4):
            z = 6.2 + j * 3.46
            course(g, 0, 0, z, b, 0.14, 2.27, 217 if i in (3, 4, 5, 6) else ALLOY)
            panel(g, 0, -0.028, z + 2.3, b, 1.04, BLUE)
        if i == 6:
            entrance(g.child(0, 0.39), 8.3, "NOVOTEL")
            for j, ch in enumerate("NOVOTEL"):
                label(g.child(-b * 0.39, 0), ch, 18.26 - j * 1.78, 1.23, 1.14, -0.22)
    # Clip the projecting lower service bay away above the ochre podium.
    plate = sh.Polygon(list(p.exterior.coords)[2:11]).buffer(-0.24, join_style="mitre")
    first = 20.15
    dz = (115.1 - first) / 30
    for i, (g, b) in enumerate(edges(plate, key)):
        panel(g, 0, 0, first, b, 126.31 - first, DARK)
        n = max(2, round(b / 1.37))
        for j in range(30):
            z = first + j * dz
            for col in range(n):
                x = b * ((col + 0.5) / n - 0.5)
                # Pale staggered metal strips on the ends, glass and projecting fins on the long faces.
                opaque = i in (1, 4, 8) and (col + 3 * (j // 2)) % 5 not in (0, 3)
                m = rng.choice([GLASS, GLASS, 192, ROOM, BLUE])
                panel(
                    g,
                    x,
                    -0.039,
                    z + 0.044,
                    b / n - 0.047,
                    dz - 0.069,
                    ALLOY if opaque else m,
                )
                if not opaque:
                    panel(g, x, -0.055, z + 0.054, b / n - 0.055, 0.66, GREY)
            if j % 3 == 0:
                course(g, 0, -0.033, z, b, 0.091, 0.095, STEEL)
        for k in range(n):
            x = (k / n - 0.5) * b
            g.block(
                x, -0.064, first, 0.065, 0.235 if i in (0, 2) else 0.11, 105.92, STEEL
            )
        for k in range(3):
            panel(g, 0, -0.021, 115.1 + 3.72 * k, b, 3.46, 237 if k < 2 else BLUE)
            course(g, 0, -0.09, 115.1 + 3.72 * k, b, 0.19, 0.32, ALLOY)
        if i in (1, 4):
            g.block(0, -0.17, 112.28, b, 0.31, 2.77, ALLOY)
            label(g, "NOVOTEL", 112.94, b * 0.84, 1.21, -0.35)
        if i == 2:
            label(g, "BOKAN", 122.64, b * 0.67, 0.76, -0.31)
    roof(plate, 126.31, Frame(4243, -976, -0.1, key=key), [(0, 0), (6, 0), (13, -3)])


def britannia(p, rng):
    # The map includes the full low podium. The high rooms face the dock across a chamfered corner.
    key = 57822
    f = Frame(4212.63, -873.93, -0.1883, key=key)
    low = p.buffer(-2.63, join_style="mitre")
    lobby(low, key, 5.24)
    entrance(min(edges(low, key), key=lambda v: v[0].y)[0], 7.3, "INTERNATIONAL")
    prism(p, 5.24, 7.55, 173, key)
    outline = [(1, -20), (28, -53), (57, -54), (57, -1.75), (24, -1.75)]
    rooms = sh.Polygon([f.p(x, y)[:2] for x, y in outline])
    for i, (g, b) in enumerate(edges(rooms, key)):
        n = round(b / 5.5)
        pitch = b / n
        panel(g, 0, 0, 7.55, b, 36.61, GREY)
        for k in range(n + 1):
            g.block((k / n - 0.5) * b, -0.28, 7.55, 0.72, 0.68, 36.61, 173)
        for j in range(6):
            z = 7.55 + j * 6.1
            course(g, 0, 0, z, b, 0.65, 0.85, 173)
            course(g, 0, 0, z + 3.51, b, 0.22, 0.52, GREY)
            for k in range(n):
                x = (k + 0.5 - 0.5 * n) * pitch
                for t in (0, 1):
                    for c in (-1, 0, 1):
                        panel(
                            g,
                            x + c * (pitch - 0.72) / 3,
                            -0.055,
                            z + 0.92 + t * 3.1,
                            (pitch - 0.72) / 3 - 0.064,
                            2.04,
                            rng.choice([GLASS, ROOM, BLUE, 192]),
                        )
                for c in (-0.5, 0.5):
                    g.block(
                        x + c * (pitch - 0.72) / 3,
                        -0.11,
                        z + 0.8,
                        0.075,
                        0.16,
                        5.26,
                        DARK,
                    )
        if i == 4:
            # Central lantern, projecting conservatory and the twin high-level signs.
            g.block(0, -1.12, 4.38, b, 3.17, 3.23, 188)
            for k in range(-10, 11):
                g.block(k * b / 21, -2.72, 4.45, 0.073, 0.11, 3.13, STEEL)
            g.block(0, -0.92, 7.55, 4.36, 2.04, 37.96, GLASS)
            for j in range(13):
                g.block(0, -0.97, 7.56 + j * 3.08, 4.44, 2.09, 0.27, DARK)
            for x in (-2.11, 0, 2.11):
                g.block(x, -1.97, 7.56, 0.12, 0.16, 38.76, STEEL)
            for s, word in ((-1, "BRITANNIA HOTELS"), (1, "THE INTERNATIONAL")):
                g.rail((s * 2.42, -1.97, 45.51), (0, -1.97, 47.62), 0.28, STEEL)
                a = g.child(s * b * 0.285, 0)
                a.block(0, -0.41, 43.11, b * 0.39, 0.68, 1.26, 173)
                label(a, word, 43.46, b * 0.36, 0.59, -0.82)
    roof(rooms, 44.16, f, [(32, -23), (38, -23), (44, -23), (32, -32), (38, -32)])
    f.block(34, -15, 44.16, 15, 8, 2.04, STEEL)
    for j in range(6):
        f.block(34, -15, 44.36 + j * 0.31, 15.25, 8.22, 0.107, GREY)


def porthole(g, z):
    # Circular stair window set behind a white crossbar.
    for i in range(24):
        a, b = i * tau / 24, (i + 1) * tau / 24

        def point(t, r):
            return (r * cos(t), -0.107, z + r * sin(t))

        g.rail(point(a, 0.72), point(b, 0.72), 0.096, WHITE)
        g.face(point(a, 0.012), point(a, 0.696), point(b, 0.696), point(b, 0.012), BLUE)
    g.block(0, -0.144, z - 0.71, 0.059, 0.08, 1.42, WHITE)
    g.block(0, -0.144, z, 1.42, 0.08, 0.059, WHITE)


def office(uid, p, name, rng):
    k = uid - ADMIRALS.start
    key = 57830 + k
    wall = 196 if k in (0, 1, 3) else 199
    rise = 3.09
    levels = 4 if k < 3 else 3
    top = levels * rise + 0.36
    body = p.buffer(-0.186, join_style="mitre")
    prism(body, 0.041, top, wall, key)
    sides = list(edges(body, key))
    front = min((g for g, w in sides if w > 2.67), key=lambda g: g.y)
    for g, b in sides:
        g.block(0, -0.045, 0.045, b, 0.153, 0.27, 173)
        g.block(0, -0.058, top - 0.18, b, 0.29, 0.19, GREY)
        end = abs(sin(g.a)) > 0.68
        if end and k == 3 and sin(g.a) > 0:
            # Only the north end of Parker House is exposed above the path.
            g = g.child(b / 2 - 2.48, 0)
            b = 4.82
        elif end and k not in (0, 6):
            continue
        if b < 2.63:
            continue
        door = g is front
        n = max(1, round(b / 3.25))
        span = b / n
        for j in range(levels):
            z = 0.22 + j * rise
            for i in range(n):
                x = (i + 0.5 - n / 2) * span
                if door and i == n // 2:
                    if j == 0:
                        a = g.child(x, 0)
                        a.block(0, -0.16, 0.12, 2.12, 0.38, 2.5, WHITE)
                        for sign in (-1, 1):
                            panel(a, sign * 0.47, -0.37, 0.24, 0.84, 2.19, 20)
                            a.block(sign * 0.116, -0.42, 0.96, 0.034, 0.07, 0.67, STEEL)
                        a.block(0, -0.63, 2.61, 2.57, 1.34, 0.19, DARK)
                        label(a, name.upper(), 2.637, 2.03, 0.12, -1.324)
                        continue
                    if j == 1:
                        porthole(g.child(x, 0), z + 1.57)
                        continue
                balcony = not end and j > 0 and b > 4 and (j + k + i) % 4 != 0
                height = 2.29 if balcony else 1.64
                bottom = z + 0.19 if balcony else z + 0.79
                width = min(2.58, span * 0.81)
                course(g, x, 0, bottom - 0.11, width + 0.18, 0.18, height + 0.22, WHITE)
                for l in (-1, 0, 1):
                    panel(
                        g,
                        x + l * width / 3,
                        -0.198,
                        bottom,
                        width / 3 - 0.072,
                        height,
                        rng.choice([GLASS, BLUE, ROOM, 192]),
                    )
                g.block(x, -0.215, bottom - 0.13, width + 0.32, 0.36, 0.098, WHITE)
                g.block(x, -0.205, bottom + height - 0.41, width, 0.041, 0.061, WHITE)
                if balcony:
                    g.block(x, -0.62, z - 0.07, span, 1.26, 0.26, wall)
                    g.block(x, -1.21, z + 0.17, span, 0.13, 0.32, wall)
                    g.block(x, -1.23, z + 1.19, span, 0.073, 0.083, DARK)
                    for l in range(12):
                        g.block(
                            x + span * ((l + 0.5) / 12 - 0.5),
                            -1.23,
                            z + 0.48,
                            0.029,
                            0.039,
                            0.71,
                            DARK,
                        )
                    for s in (-1, 1):
                        g.block(
                            x + s * (span / 2 - 0.048),
                            -0.71,
                            z + 1.19,
                            0.054,
                            1.04,
                            0.065,
                            DARK,
                        )
    f = Frame(body.centroid.x, body.centroid.y, -0.182, key=key)
    if k >= 3:
        # Deep slate pitches on the eastern court, occupied attic beneath.
        w = 11.56 if k != 6 else 12.34
        d = 11.25 if k == 4 else 13.47
        for s in (-1, 1):
            f.face(
                (-w / 2, s * d / 2, top),
                (w / 2, s * d / 2, top),
                (w / 2, 0, top + 2.44),
                (-w / 2, 0, top + 2.44),
                GREY,
            )
            f.block(0, s * d / 2, top - 0.15, w + 0.18, 0.2, 0.24, DARK)
            f.face(
                (s * w / 2, -d / 2, top),
                (s * w / 2, d / 2, top),
                (s * w / 2, 0.08, top + 2.43),
                (s * w / 2, -0.08, top + 2.43),
                wall,
            )
            a = f.child(0, 0, pi if s == 1 else 0)
            for j in (-1, 1):
                x = j * w * 0.24
                a.block(x, -d * 0.23, top + 0.48, 2.13, 2.69, 1.17, WHITE)
                a.block(x, -d * 0.23, top + 1.65, 2.36, 2.98, 0.17, GREY)
                for l in (-1, 1):
                    panel(
                        a, x + l * 0.46, -d * 0.23 - 1.37, top + 0.61, 0.84, 0.96, GLASS
                    )
    else:
        roof_plant(f, -1.8, 1.1, top)
        f.block(2.52, -2.9, top, 3.55, 3.21, 1.84, 173)
        f.block(2.52, -2.9, top + 1.84, 3.78, 3.42, 0.16, DARK)


def bridge(points):
    # The single remaining curved half. One leaning mast supports both arms.
    line = sh.LineString(points)
    f = Frame(0, 0, 0, key=57848)

    def pos(t, u, z):
        a = line.interpolate(max(0, t - 0.95))
        b = line.interpolate(min(line.length, t + 0.95))
        p = line.interpolate(t)
        theta = atan2(b.y - a.y, b.x - a.x)
        return (
            p.x - u * sin(theta),
            p.y + u * cos(theta),
            z + 0.38 * sin(pi * t / line.length),
        )

    count = 54
    for j in range(count):
        a, b = j * line.length / count, (j + 1) * line.length / count
        f.face(
            pos(a, -2.22, 0.158),
            pos(a, 2.22, 0.158),
            pos(b, 2.22, 0.158),
            pos(b, -2.22, 0.158),
            OAK,
        )
        f.face(
            pos(a, -2.22, -0.32),
            pos(a, 2.22, -0.32),
            pos(b, 2.22, -0.32),
            pos(b, -2.22, -0.32),
            GREY,
        )
        for k in range(8):
            t = a + (b - a) * k / 8
            f.face(
                pos(t, -2.12, 0.168),
                pos(t, 2.12, 0.168),
                pos(t + 0.012, 2.12, 0.168),
                pos(t + 0.012, -2.12, 0.168),
                GREY,
            )
        for s in (-1, 1):
            u = 2.14 * s
            f.limb(pos(a + 0.002, u, 0), pos(b - 0.002, u, 0), 0.255, 0.255, STEEL, 8)
            f.rail(pos(a, u, 0.19), pos(a, u, 1.48), 0.079, STEEL)
            for z in (0.37, 0.53, 0.68, 0.83, 0.98, 1.13, 1.45):
                f.rail(
                    pos(a + 0.004, u, z),
                    pos(b - 0.004, u, z),
                    0.028 if z < 1.2 else 0.089,
                    STEEL,
                )
            f.rail(pos(a + 0.004, u, 1.38), pos(b - 0.004, u, 1.38), 0.046, LIGHT)
        if j % 3 == 0:
            f.rail(pos(a, -2.14, -0.22), pos(a, 2.14, -0.22), 0.29, DARK)
    x, y = 4456.25, -882.31
    f.lathe(x, y, [(0.08, 2.25), (0.74, 2.25), (0.87, 1.79)], GREY, 18)
    f.limb((x, y, 0.76), (4448.52, -872.37, 33.1), 0.94, 0.32, ALLOY, 16)
    for i, t in enumerate((3, 10, 17, 24, 31, 38, 61, 68, 75, 82)):
        h = 0.966 - 0.047 * (i if i < 6 else 9 - i)
        start = (x - 7.73 * h, y + 9.94 * h, 0.76 + 32.34 * h)
        end = pos(t, -2.23, 0.2)
        f.limb(start, end, 0.068, 0.048, STEEL, 6)
        f.limb(
            end,
            tuple(b + 0.052 * (a - b) for a, b in zip(start, end)),
            0.139,
            0.124,
            DARK,
            8,
        )
    f.lathe(4448.52, -872.37, [(33.1, 0.17), (33.43, 0.17)], 219, 8)


def public_realm(rng):
    # Sit the new ironwork on the south side of the actual water polygon.
    for a, b in [
        ((4275, -885.74), (4339.33, -897.71)),
        ((4339.33, -897.71), (4347, -899.07)),
        ((4356, -900.66), (4444, -916.24)),
        ((4452, -917.65), (4618, -947.03)),
    ]:
        quay(a, b)
    f = Frame(4339.33, -897.71, -0.1752, key=57849)
    for start, end in ((17, 104), (115, 279)):
        f.block((start + end) / 2, -1.82, 0.044, end - start, 3.22, 0.056, 105)
        f.block((start + end) / 2, -0.58, 0.096, end - start, 0.34, 0.04, 106)
        for i in range(start, end - 1, 2):
            f.block(i, -1.86, 0.102, 0.021, 2.92, 0.014, 106)
        for i in range(start + 4, end, 17):
            f.lathe(
                i,
                -0.71,
                [(0.08, 0.16), (0.49, 0.16), (0.56, 0.079), (4.41, 0.057)],
                DARK,
                8,
            )
            f.lathe(i, -0.71, [(4.41, 0.16), (4.82, 0.25)], LIGHT, 10)
            f.lathe(i, -0.71, [(4.82, 0.29), (4.91, 0.22)], GREY, 10)
    # Keep the dock walk open. A pocket court west of Cochrane House.
    f.block(32, -23, 0.026, 23, 34, 0.045, 105)
    for i in range(4):
        x = 22.5 + i * 6.4
        f.block(x, -23, 0.072, 0.23, 34, 0.021, 106)
        for y in (-8, -35):
            planting(f, x, y, 0.08, 4.4, 1.09, rng)
            tree(f, x, y, 0.25, 5 + rng.random() * 2.34, rng)
            f.block(x, -0.93 + y, 0.08, 2.82, 0.58, 0.32, 173)
            for j in range(5):
                f.block(x, y - 1.17 + j * 0.116, 0.4, 2.93, 0.095, 0.092, OAK)
    # Planted seats hug the wider office recess beyond the bridge landing.
    # Keep the mapped through path along the railings unobstructed.
    for x, y in ((139.1, -10.42), (128.4, -10.47), (116.4, -11.33), (99.4, -6.41)):
        g = f.child(x, y)
        g.block(0, 0, 0.035, 5.23, 1.21, 0.41, 173)
        g.block(0, 0, 0.445, 5.31, 1.27, 0.104, 172)
        g.block(0, 0, 0.548, 5.02, 1, 0.052, 178)
        for j in range(2):
            planting(g, -1.19, j * 0.44 - 0.22, 0.22, 2.29, 0.79, rng)
        tree(g, -1.33, 0, 0.52, rng.uniform(4.1, 5.15), rng)
        for j in range(6):
            g.block(1.21, 0.115 * j - 0.27, 0.564, 2.58, 0.098, 0.077, OAK)
        for j in range(4):
            g.block(1.21, -0.373 - j * 0.03, 0.758 + 0.123 * j, 2.58, 0.084, 0.112, OAK)
        for a in (0.18, 2.21):
            g.rail((a, -0.342, 0.51), (a, -0.484, 1.16), 0.062, DARK)
            g.block(a, 0.137, 0.804, 0.059, 0.46, 0.059, STEEL)
            g.block(a, 0.36, 0.644, 0.059, 0.059, 0.162, STEEL)
        g.block(1.23, 0.622, 0.354, 2.36, 0.043, 0.038, LIGHT)
    for j in range(5):
        a = f.child(120.65 + j * 0.9, -10.65)
        for s in (-1, 1):
            a.limb((0, s * 0.37, 0.055), (0, s * 0.37, 0.87), 0.042, 0.042, STEEL)
        a.limb((0, -0.37, 0.87), (0, 0.37, 0.87), 0.042, 0.042, STEEL)
    for i in range(7):
        a = f.child(21, -12 - i * 3.2)
        a.block(0, 0, 0.081, 5, 0.076, 0.024, 107)
        a.block(5, 0, 0.081, 5, 0.076, 0.024, 107)
        a.block(16, 0, 0.081, 5, 0.076, 0.024, 107)
    for x, y in [
        (4278, -898),
        (4284, -895),
        (4279, -911),
        (4282, -919),
        (4568, -987),
        (4571, -989),
        (4583, -986),
        (4588, -984),
    ]:
        a = Frame(x, y, -0.18, key=57850)
        planting(a, 0, 0, 0.058, 2.65, 0.81, rng)
        tree(a, 0, 0, 0.23, rng.uniform(4.9, 7.88), rng)


def run():
    from district import data

    db = data()
    plots = {
        uid: (sh.Polygon(r[0]), name)
        for uid, r, _, _, _, name, *_ in db["buildings"]
        if uid in EXCLUDE
    }
    rng = Random(57829)
    harcourt(plots[HARCOURT][0], rng)
    novotel(plots[NOVOTEL][0], rng)
    britannia(plots[HOTEL][0], rng)
    for uid in ADMIRALS:
        office(uid, *plots[uid], rng)
    bridge(next(q[1] for q in db["roads"] if q[0] == 188596213))
    public_realm(rng)
