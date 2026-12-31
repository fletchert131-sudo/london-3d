"""The three Heron Quays offices and the winter gardens between them.

Local X follows the dock eastward. The common frame lets the south arcades
and the bridge walk line up even where neighbouring plots share an edge.
"""

from math import cos, pi, sin, sqrt
from random import Random

from bank_forms import Frame
from canary import roof_plant
from lettering import letters
from marsh import quay
from mesh import tri
from pancras import camera, course, front, panel, prism
from quayside import entrance
from wardian import ALLOY, BLUE, DARK, GLASS, GREY, LIGHT, STEEL, WHITE, faces, planting

EXCLUDE = {140144145, 128134877, 140129371, 140129369, 140129374}
DOCK = Frame(4518, -824, -0.172, key=57900)
CAMERAS = [
    camera(DOCK, "Heron Quays towers", (33, -168, 112), (-17, -4, 77), 72),
    camera(DOCK, "The Pelligon", (25, 42, 2.25), (46, 20, 7.2), 66),
]
STONE = 212


def hall(f, w, d, top, address):
    """Set the glazing back to form a continuous sheltered walk on the quay."""
    for side, (g, span) in enumerate(faces(f, w - 3.6, d - 6.8)):
        panel(g, 0, 0, 0.045, span, top - 0.045, 20)
        n = round(span / 1.57)
        for i in range(n):
            course(g, span * (i / n - 0.5), 0, 0.08, 0.093, 0.17, top - 0.1, STEEL)
        for z in (0.15, 3.58, top - 0.47):
            course(g, 0, 0, z, span, 0.19, 0.15, DARK)
        if side == 2:
            entrance(g, 11, address)
    f.block(0, 0, top - 0.34, w, d, 0.34, GREY)
    for side, (g, span) in enumerate(faces(f, w, d)):
        course(g, 0, 0, top - 1.02, span, 0.064, 1.04, STONE)
        course(g, 0, 0, top - 0.09, span, 0.31, 0.15, STEEL)
        g.block(0, 0.24, top - 1.62, span, 0.48, 0.64, GREY)
        for i in range(5):
            course(g, 0, 0, top - 1.53 + 0.098 * i, span, 0.056, 0.065, DARK)
        n = round(span / 8.5)
        for i in range(n):
            x = (span - 1.8) * (i / n - 0.5)
            if side == 2 and n % 2 == 0 and i == n // 2:
                continue
            g.block(x, 0.9, 0.04, 1.14, 1.14, top - 0.38, STONE)
            for z in (0.21, 1.7, top - 2.1):
                g.block(x, 0.9, z, 1.19, 1.19, 0.094, DARK)
            g.block(x, 0.9, top - 1.58, 1.66, 1.74, 1.29, STONE)
            g.block(x + span / (2 * n), 1.28, top - 0.397, 2.3, 0.117, 0.061, LIGHT)


def punched(g, w, n, rows, top):
    """Deep reveals, sill rails and recessed joints in the precast panels."""
    panel(g, 0, 0, 8.42, w, top - 8.42, 10)
    pitch = w / n
    for i in range(n + 1):
        x = (i - n / 2) * pitch
        jamb = pitch * 0.32
        if i in (0, n):
            jamb *= 0.58
            x += (1 if not i else -1) * jamb * 0.5
        course(g, x, 0, 8.42, jamb, 0.32, top - 8.42, STONE)
        if i < n:
            panel(g, (i + 0.5 - n / 2) * pitch, -0.05, 8.43, 0.067, top - 8.44, DARK)
    step = (top - 9.3) / rows
    for i in range(rows):
        z = 8.42 + i * step
        course(g, 0, 0, z, w, 0.336, step * 0.31, STONE)
        panel(g, 0, -0.35, z + 0.43, w, 0.055, GREY)
        course(g, 0, -0.32, z + step * 0.31, w, 0.099, 0.09, STEEL)
        g.block(0, -0.367, z + step * 0.49, w, 0.1, 0.078, STEEL)
    course(g, 0, 0, top - 0.88, w, 0.353, 0.91, STONE)


def fins(g, w, z, top, n, blades=False):
    panel(g, 0, 0, z, w, top - z, GLASS if blades else 11)
    bays = max(1, round(w / 1.52))
    for j in range(bays):
        course(g, (j / bays - 0.5) * w, 0, z, 0.098, 0.183, top - z, STEEL)
    for j in range(n):
        h = z + (top - z) * j / n
        panel(g, 0, -0.031, h, w, 0.89, DARK)
        for offset in (0.11, 0.64, 1.17):
            course(g, 0, 0, h + offset, w, 0.47 if blades else 0.385, 0.094, STEEL)


def office(g, big):
    """The pale and glazed volumes swap sides at the East Wintergarden."""
    w, rows, cornice, roof, direction = (
        (56.32, 30, 142, 153, -1) if big else (50.24, 11, 54, 62, 1)
    )
    hall(g, w, 41.5, 8.42, "40 BANK STREET" if big else "50 BANK STREET")
    glass = 12
    for side, (f, span) in enumerate(faces(g, w, 41.5)):
        if side in (0, 2):
            s = direction if side == 0 else -direction
            punched(
                f.child(-s * glass / 2, 0), w - glass, 14 if big else 12, rows, cornice
            )
            fins(f.child(s * (w - glass) / 2, 0), glass, 8.42, cornice, rows)
        elif (side == 3) == big:
            fins(f, span, 8.42, cornice, rows)
        else:
            punched(f, span, 13, rows, cornice)
    # The glass mechanical screen stops short of the stone end.
    g.block(0, 0, cornice - 0.32, w, 41.5, 0.32, GREY)
    h = g.child(direction * 4.36, 0)
    for f, span in faces(h, w - 9.1, 40.67):
        fins(f, span, cornice, roof, 5 if big else 4, True)
        f.block(0, 0, roof - 0.18, span, 0.39, 0.19, STEEL)
    h.block(0, 0, cornice, 24, 14, roof - cornice - 1.23, GREY)
    h.block(0, 0, roof - 1.3, 24.34, 14.4, 0.25, STEEL)
    for y in (-12, 12):
        for x in (-13, -7, -1, 5, 11):
            h.block(x, y, cornice, 3.81, 6.83, roof - cornice - 3.6, DARK)
            roof_plant(h, x, y, roof - 3.6)
    for x in (-7, 7):
        h.block(x, 0, roof - 1.05, 4.8, 4, 0.87, DARK)
        for i in range(4):
            h.block(x, 0, roof - 1 + i * 0.189, 4.94, 4.14, 0.051, STEEL)


def trading_floor(f, a, b, z, top, tower=False):
    g, w = front(f, a, b)
    face = g.child(w / 2, 0)
    panel(face, 0, 0, z, w, top - z, 11)
    n = max(1, round(w / 1.5))
    for i in range(n):
        x = i * w / n
        course(g, x, 0, z, 0.128 if i else 0.48, 0.22, top - z, STEEL if i else WHITE)
    # Closely spaced ventilation courses run continuously behind the fins.
    intervals = 24 if tower else 6
    for i in range(intervals):
        h = z + (top - z) * i / intervals
        panel(face, 0, -0.037, h, w, 0.9 if tower else 1.83, GREY)
        for j in range(2 if tower else 5):
            panel(face, 0, -0.081, h + 0.051 + j * 0.38, w, 0.085, DARK)
    if tower:
        panel(face, 0, -0.024, 146.6, w, 6.4, DARK)
        for j in range(12):
            panel(face, 0, -0.096, 147 + j * 0.464, w, 0.104, STEEL)
        face.block(0, 0.08, 152.79, w, 0.49, 0.21, ALLOY)


def morgan(f, rng):
    # The west edge is recessed at ground level along the DLR route.
    hall(f.child(-99, 22), 60.9, 83.3, 9.71, "25 BANK STREET")
    podium = [
        (-140.7, -20.31),
        (-68.39, -20.31),
        (-68.39, 30.43),
        (-62.92, 30.43),
        (-62.92, 64.01),
        (-140.7, 64.01),
    ]
    towers = [
        (-127.6, 21.6),
        (-74.4, 21.6),
        (-74.4, 35.75),
        (-62.92, 35.75),
        (-62.92, 64.01),
        (-135.25, 64.01),
        (-135.25, 35.75),
        (-127.6, 35.75),
    ]

    prism(f, podium, 9.52, 9.73, STEEL, GREY)
    prism(f, podium, 48.35, 48.55, GREY, GREY)
    prism(f, towers, 146.61, 146.9, GREY, GREY)
    for ring, base, end in ((podium, 9.73, 48.55), (towers, 48.55, 153)):
        for i, b in enumerate(ring):
            trading_floor(f, ring[i - 1], b, base, end, end == 153)
    for x, y, w, angle in [(-99, 64.35, 23, pi), (-101, 21.26, 21, 0)]:
        g = f.child(x, y, angle)
        letters(
            g.child(-12, 0, pi / 2),
            "J.P.MORGAN",
            0,
            0,
            145.42,
            w,
            3.28,
            WHITE,
            weight=0.081,
            serif=True,
        )
    f.block(-99, 46, 146.9, 40.34, 15.6, 5.2, STEEL)
    f.block(-99, 46, 152.1, 40.8, 16.2, 0.33, WHITE)
    for x in (-126, -119, -112, -105, -98, -91, -84, -77):
        roof_plant(f, x, 58.6, 146.9)
    for x in (-123, -116, -109, -102, -95, -88, -81):
        f.block(x, 29.8, 146.9, 4.61, 11, 4.25, STEEL)
        for j in range(6):
            f.block(x, 25.3 + 1.76 * j, 151.15, 4.29, 1.57, 0.13, GREY)
    # South-facing terrace over the trading floors.
    for a, b in ((podium[0], podium[1]), (podium[1], podium[2])):
        g, w = front(f, a, b)
        g.block(w / 2, 0.32, 48.55, w, 0.27, 1.26, GLASS)
        g.block(w / 2, 0.32, 49.81, w, 0.35, 0.13, STEEL)
        n = round(w / 1.8)
        for i in range(n):
            g.block(i * w / n, 0.29, 48.55, 0.1, 0.3, 1.27, STEEL)
    for x in (-132, -123, -114, -105, -96, -87, -78):
        planting(f, x, -17.95, 48.55, 6.1, 1.15, rng)
        planting(f, x, -2.42, 48.55, 4.6, 0.72, rng)
        for y in (-12, -8):
            f.block(x, y, 48.55, 2.9, 0.76, 0.52, GREY)
            f.block(x, y, 49.07, 3.27, 0.85, 0.13, STONE)
    for x in (-130, -115, -100, -85):
        f.block(x, 10.37, 48.55, 11.9, 9.8, 0.16, GLASS)
        for i in range(8):
            f.block(x - 5.9 + i * 1.685, 10.37, 48.71, 0.071, 9.84, 0.111, ALLOY)
    for x in (-123, -118, -113, -108, -92, -87, -82, -77, -72):
        planting(f, x, 64.4, 0.089, 3.9, 0.78, rng)


def atrium(f, w, d, h, open_front=False):
    """Lobby glazing interrupted by a through way below the west garden roof."""
    for i, (g, b) in enumerate(faces(f, w, d)):
        gap = open_front and i in (0, 2)
        if gap:
            for sign in (-1, 1):
                panel(g, sign * (b + 13) / 4, 0, 0, (b - 13) / 2, 4.6, 20)
            g.block(0, -0.17, 4.32, 13.66, 0.61, 0.31, DARK)
            panel(g, 0, -0.48, 4.37, 11.9, 0.051, LIGHT)
        panel(g, 0, 0, 4.6 if gap else 0, b, h - (4.6 if gap else 0), BLUE)
        n = round(b / 1.49)
        for j in range(n):
            x = b * (j / n - 0.5)
            sill = 4.6 if gap and abs(x) < 6.5 else 0.05
            course(g, x, 0, sill, 0.071, 0.123, h - sill, STEEL)
        for j in range(round(h / 1.7)):
            z = h - 0.145 - j * 1.7
            if z >= 4.6 or not gap:
                course(g, 0, 0, z, b, 0.11, 0.062, DARK)


def west_garden(f, rng):
    atrium(f, 38.6, 31, 7.22, True)
    f.block(0, 0, 7.21, 38.6, 31, 0.22, GREY)
    g = f.child(0, 1.47)
    atrium(g.child(0, 0, z=7.43), 32.1, 25.1, 8.38)
    g.block(0, 0, 15.81, 32.1, 25.1, 0.28, GLASS)
    for i in range(-10, 11):
        g.block(i * 1.52, 0, 16.09, 0.092, 25.1, 0.095, STEEL)
    for i in range(-7, 8):
        g.block(0, i * 1.73, 16.09, 32.1, 0.079, 0.12, DARK)
    for s in (-1, 1):
        for j in (-12, -6, 0, 6, 12):
            f.lathe(11 * s, j, [(0.06, 0.38), (7.21, 0.38)], STEEL, 10)
            planting(f, 14 * s, j, 0.075, 3.7, 1.78, rng)
        for j in (-8, 0, 8):
            f.block(j, 15.7 * s, 4.12, 6.22, 1.28, 0.19, GLASS)
            for a in (-2.82, 2.82):
                f.limb(
                    (j + a, 16.2 * s, 4.11),
                    (j + a, 15.53 * s, 6.36),
                    0.046,
                    0.045,
                    STEEL,
                )
    for j in range(-4, 5):
        f.block(-0.3, 3.22 * j, 7.13, 11.54, 0.11, 0.08, LIGHT)


def pelligon(f, rng):
    """Elliptical barrel vault. The roof runs past the wall at both ends."""
    for s in (-1, 1):
        g = f.child(s * 15.5, 0)
        atrium(g, 7.98, 34.6, 8.84)
        g.block(0, 0, 8.84, 8.12, 34.6, 0.28, GREY)
        for y in (-14.9, 12.1):
            g.block(0, y, 9.12, 6.91, 3.2, 0.28, STEEL)
            for i in range(-4, 5):
                g.block(0.764 * i, y, 9.4, 0.61, 2.88, 0.07, GLASS)
        planting(f, s * 15, 17.94, 0.087, 5.23, 1.08, rng)
        f.block(s * 11.44, 0, 0, 0.15, 32, 8.64, BLUE)
    n, r, rise, spring = 28, 11.42, 18.75, 8.61

    def edge(j, y):
        angle = j * pi / n
        return (r * cos(angle), y, spring + rise * sin(angle))

    for j in range(n):
        f.face(edge(j, -18), edge(j, 18), edge(j + 1, 18), edge(j + 1, -18), BLUE)
        f.rail(edge(j, -18), edge(j, 18), 0.089, STEEL)
        for k in range(-9, 10):
            y = k * 2
            f.rail(edge(j, y), edge(j + 1, y), 0.145 if abs(k) == 9 else 0.079, STEEL)
        for y in (-16, 16):
            tri(f.p(0, y, spring), f.p(*edge(j, y)), f.p(*edge(j + 1, y)), BLUE, f.key)
    f.rail(edge(n, -18), edge(n, 18), 0.089, STEEL)
    for sign in (-1, 1):
        g = f.child(0, sign * 16, pi if sign > 0 else 0)
        sill = 4.25 if sign > 0 else 0.07
        panel(g, 0, 0, sill, r * 2, spring - sill, BLUE)
        for j in range(1, 19):
            z = j * 1.46
            if z > sill:
                w = 2 * r * sqrt(1 - (max(z - spring, 0) / rise) ** 2)
                panel(g, 0, -0.043, z, w, 0.049, STEEL)
        for j in range(-4, 5):
            x = r * j / 4
            h = spring + rise * sqrt(1 - (x / r) ** 2)
            course(g, x, 0, sill, 0.058, 0.086, h - sill, STEEL)
    g = f.child(0, 16, pi)
    for sign in (-1, 1):
        panel(g, 10.32 * sign, 0, 0.06, 2.2, 4.19, 20)
        g.block(9.22 * sign, -0.18, 0.05, 0.38, 0.52, 4.3, STEEL)
        g.block(9.22 * sign, -0.458, 0.21, 0.091, 0.071, 3.91, LIGHT)
        panel(g.child(9.08 * sign, 7.58, sign * pi / 2), 0, 0, 0.04, 15.28, 4.21, 20)
    # Set the inner doors back past the mapped steps.
    panel(g, 0, 15.17, 0.04, 18.16, 4.21, 20)
    g.block(0, 7.5, 4.23, 18.16, 15.31, 0.17, DARK)
    for j in (-4.3, 0, 4.3):
        for s in (-1, 1):
            g.block(j + s * 0.93, 15.08, 0.14, 1.83, 0.19, 3.37, GLASS)
            g.block(j + s * 0.14, 14.87, 0.87, 0.062, 0.18, 1.27, ALLOY)
            g.block(j + s * 1.88, 15.01, 0.11, 0.08, 0.42, 3.42, DARK)
        g.block(j, 14.94, 3.51, 3.86, 0.39, 0.11, ALLOY)
    for y in range(1, 15, 2):
        g.block(0, y, 4.17, 17.57, 0.15, 0.06, LIGHT)
    g.block(0, -0.91, 4.24, 19.13, 2.05, 0.78, DARK)
    letters(g.child(0, -1.97, pi / 2), "THE PELLIGON", 0, 0, 4.39, 7.71, 0.45, LIGHT)
    for s in (-1, 1):
        for y in (17.9, 19.58):
            f.lathe(
                s * 6.95, y, [(0.068, 0.152), (0.91, 0.152), (1.01, 0.099)], STEEL, 8
            )
            f.lathe(s * 6.95, y, [(0.81, 0.165), (0.88, 0.165)], LIGHT, 8)


def dockside(f, rng):

    # Leave an opening either side of the swing bridge. Its abutments are
    # laid out relative to the actual dock edge, rather than to the buildings.
    for a, b in [
        ((4359.31, -821.72), (4457.6, -839.75)),
        ((4466.4, -841.37), (4553.44, -856.05)),
        ((4553.44, -856.05), (4632.6, -870.18)),
    ]:
        quay(a, b)
        first = Frame(*a, 0, key=f.key)
        g, span = front(first, (0, 0), (b[0] - a[0], b[1] - a[1]))
        for j in range(4, int(span) - 2, 16):
            g.block(j, 0.06, -1.49, 0.89, 0.69, 3.06, STONE)
            g.block(j, 0.06, 1.57, 1.06, 0.82, 0.12, GREY)
            g.lathe(j, 0.06, [(1.69, 0.31), (2.62, 0.19)], LIGHT, 8)
            for k in range(7):
                z = 1.72 + k * 0.153
                width = 0.357 - 0.017 * k
                g.lathe(j, 0.06, [(z, width), (z + 0.053, width)], DARK, 8)
        g.block(span / 2, 2.43, 0.059, span, 4.52, 0.035, 105)
    for j in range(-15, 15):
        x = 8 * j + 3
        if -72 < x < -29:
            continue
        planting(f, x, -21.63, 0.094, 3.47, 0.72, rng)
    for x in (-25, -12, 12, 24, 77, 102, 112):
        g = f.child(x, 20.82)
        k = 1 if x > 0 else -1
        planting(g, 0, 0, 0.051, 3.54, 0.74, rng)
        for u in (-0.87, 0.87):
            g.block(3.17 * k + u, 0, 0.045, 0.18, 0.64, 0.42, DARK)
        for i in range(-2, 3):
            g.block(3.17 * k, i * 0.13, 0.465, 2.24, 0.11, 0.077, 118)
    # Paving stays below the mapped lanes and painted crossings.
    f.block(39.2, 22.03, 0.033, 159, 4.97, 0.058, 105)
    for j in range(-12, 37):
        x = j * 3.2
        f.block(x, 22.01, 0.091, 0.091, 4.85, 0.011, 106)
        if j % 5 == 2:
            f.block(x, 23.98, 0.11, 1.18, 0.264, 0.016, 113)
            for k in range(-6, 7):
                f.block(x + k * 0.083, 23.98, 0.126, 0.031, 0.248, 0.006, 110)


def bank_street(f):
    # Two independent kerb lines follow the mapped straight runs east of
    # the turn. Drop both faces at the walks for No. 40 and the glass hall.
    for end, start in [
        ((4481.69, -789.09), (4522.61, -796.37)),
        ((4522.61, -796.37), (4639.2, -816.41)),
        ((4487.28, -771.97), (4641.44, -799.87)),
    ]:
        g, span = front(
            Frame(*end, 0, key=f.key), (0, 0), (start[0] - end[0], start[1] - end[1])
        )
        count = round(span / 1.55)
        pitch = span / count
        for j in range(1, count - 1):
            x = pitch * (j + 0.5)
            a, b, _ = g.p(x, 0)
            along = (a - f.x) * f.c + (b - f.y) * f.s
            if along > 109 or -5.6 < along < 2.8 or abs(along - 48.45) < 2.9:
                continue
            for sign in (-1, 1):
                g.block(x, sign * 3.463, 0.127, pitch - 0.023, 0.211, 0.101, 106)
                if j % 13 == 0:
                    g.block(x, sign * 3.813, 0.122, 0.87, 0.38, 0.018, 113)
                    for t in range(-4, 5):
                        g.block(
                            x + t * 0.092, sign * 3.813, 0.14, 0.033, 0.345, 0.014, 110
                        )
    g = f.child(35, 36.7)
    g.block(0, 0, 0.03, 146.5, 9.66, 0.068, 105)
    for i in range(-34, 35):
        g.block(i * 2.12, 0, 0.098, 0.121, 9.66, 0.009, 106)


def run():
    rng = Random(DOCK.key)
    morgan(DOCK, rng)
    west_garden(DOCK.child(-48.23, 0.38, key=57910), rng)
    office(DOCK.child(-0.04, 0.35, key=57920), True)
    pelligon(DOCK.child(48.4, 4, key=57930), rng)
    office(DOCK.child(93.81, 0.35, key=57940), False)
    dockside(DOCK.child(0, 0, key=57950), rng)
    bank_street(DOCK.child(0, 0, key=57960))
