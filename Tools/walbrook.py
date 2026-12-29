"""The three street edges of Mansion House, joined to the Bank pavement mesh."""

from math import pi, sin, cos, tau, atan2
from bank_forms import (
    court,
    BLACK,
    RUBBER,
    RED,
    TRIM,
    BRONZE,
    IVORY,
    GOLD,
    IRONWORK,
    GUTTER,
    WHITE,
    SETTS,
    CYCLE,
    GRANITE,
    PANEL,
)
from shapely import Polygon, LineString
from mansion import house, iron
from lettering import letters


def points(*coords):
    out = []
    for a, b in coords:
        x, y, _ = house.p(a, b)
        x, y = x - court.x, y - court.y
        out.append((x * court.c + y * court.s, y * court.c - x * court.s))
    return out


# Surveyed kinks leave room for the portico on Walbrook.
patch = Polygon(points((-14, -35.5), (64, -35.5), (67, -26.3), (67, 22.81), (-7, 23.17), (-18, 14.1)))
lane = points(
    (9.02, -42),
    (9.31, -33.31),
    (10.15, -27.21),
    (11.87, -25.61),
    (16.65, -23.62),
    (55.88, -25.01),
    (57.89, -27.27),
    (58.51, -31.44),
    (59.55, -41),
)
mews = points((-19.35, 13.08), (-13.86, 16.39), (-0.45, 19.06), (39.65, 19.59), (45.55, 19.68), (45.14, 29.5))
cycle = points((-0.15, -17.46), (1.72, -20.24), (6.63, -23.83), (11.87, -25.61))


# Interrupt paint at the loading bay and around the drainage castings.
gaps = Polygon(points((25.4, -22.64), (32.68, -22.9), (32.68, -20.9), (25.4, -20.64)))


def blade(f, name):
    # Enamel plate against the rail, with gilded collars and cast posts.
    for y in (-0.913, 0.913):
        f.lathe(0, y, [(0.18, 0.084), (0.34, 0.082), (0.52, 0.044), (2.631, 0.041), (2.674, 0.059)], BLACK, 9)
        f.ball(0, y, 2.721, 0.061, 0.061, 0.076, GOLD, 8, 4)
    f.block(0, 0, 2.064, 0.104, 2.03, 0.572, BLACK)
    f.block(-0.048, 0, 2.092, 0.043, 1.981, 0.526, IVORY)
    letters(f, name, -0.077, 0, 2.372, 1.774, 0.153, BLACK, weight=0.121, serif=True)
    letters(f, "EC4", -0.077, 0, 2.154, 0.414, 0.111, RED, weight=0.119)
    for y in [-0.902, 0.902]:
        for z in [2.143, 2.561]:
            f.ball(-0.076, y, z, 0.018, 0.018, 0.018, BRONZE, 5, 3)


def cycle_stand(f, park, index):
    # Bent Sheffield hoop, anchors, reflective bands and a diamond frame.
    for s in [-1, 1]:
        f.lathe(0.399 * s, 0, [(0.176, 0.079), (0.216, 0.079), (0.234, 0.031), (0.898, 0.031)], BLACK, 9)
        f.lathe(0.399 * s, 0, [(0.683, 0.033), (0.794, 0.033)], IVORY, 8)
        for j in range(5):

            def bend(i):
                a = i * pi / 10
                return s * (0.295 + 0.104 * cos(a)), 0, 0.898 + 0.104 * sin(a)

            f.limb(bend(j), bend(j + 1), 0.032, 0.032, BLACK)
    f.limb((-0.295, 0, 1.002), (0.295, 0, 1.002), 0.032, 0.032, BLACK)
    if not park:
        return
    g = f.child(0, 0.121, z=0.189)
    m = RED if index else BRONZE
    for x in [-0.549, 0.549]:

        def wheel(i, r):
            return x + r * sin(i * tau / 28), 0, 0.333 + r * cos(i * tau / 28)

        for i in range(28):
            g.rail(wheel(i, 0.317), wheel(i + 1, 0.317), 0.041, RUBBER)
            g.rail(wheel(i, 0.292), wheel(i + 1, 0.292), 0.013, TRIM)
            if not i % 2:
                g.rail((x, 0.012, 0.333), wheel(i, 0.294), 0.006, TRIM)
        g.limb((x, -0.048, 0.333), (x, 0.049, 0.333), 0.029, 0.029, TRIM)
    for a, b in [
        ((-0.549, 0, 0.333), (-0.121, 0, 0.778)),
        ((-0.549, 0, 0.333), (-0.044, 0, 0.274)),
        ((-0.044, 0, 0.274), (-0.147, 0, 0.864)),
        ((-0.044, 0, 0.274), (0.377, 0, 0.689)),
        ((-0.121, 0, 0.778), (0.361, 0, 0.809)),
        ((0.549, 0, 0.333), (0.321, 0, 0.937)),
    ]:
        g.limb(a, b, 0.018, 0.019, m)
    g.ball(-0.153, 0, 0.861, 0.124, 0.072, 0.036, RUBBER, 8, 4)
    g.rail((0.321, 0, 0.935), (0.419, 0, 0.968), 0.027, TRIM)
    g.rail((0.419, -0.241, 0.968), (0.419, 0.251, 0.968), 0.026, BLACK)
    g.limb((-0.044, -0.032, 0.274), (-0.044, 0.032, 0.274), 0.091, 0.092, TRIM, 12)
    for s in [-1, 1]:
        g.rail((-0.044, 0.036 * s, 0.274), (-0.044, 0.056 * s, 0.274 + 0.141 * s), 0.018, BLACK)
        g.block(-0.044, s * 0.102, 0.259 + 0.141 * s, 0.072, 0.108, 0.031, RUBBER)


def gully(f):
    f.block(0, 0, 0.096, 0.612, 0.192, 0.012, IRONWORK)
    f.block(0, 0, 0.108, 0.573, 0.148, 0.003, BLACK)
    for i in range(-6, 7):
        f.block(i * 0.043, 0, 0.111, 0.017, 0.169, 0.007, GUTTER)
    f.block(0, 0, 0.111, 0.571, 0.019, 0.007, GUTTER)


def dress(paved, asphalt, surface, lamp, bollard):
    f = house.child(0, 0, key=1806)
    # Fan of three inset courses around the toe of the stair. Clip these
    # to the continuous kerb, including the diagonal cycle filter.
    apron = Polygon(
        points((-0.48, -15.88), (-1.62, -8.8), (-1.62, 8.8), (-0.48, 15.88), (4.2, 15.88), (4.2, -15.88))
    )
    for k in [0.28, 0.51, 1.49]:
        seam = apron.buffer(k, quad_segs=12).boundary.buffer(0.091)
        surface(seam.intersection(paved.buffer(-0.289)), 0.188, SETTS)
    for r in [mews, cycle]:
        path = LineString(r).buffer(1.54).intersection(asphalt.buffer(-0.208)).intersection(patch)
        surface(path, 0.097, SETTS if r is mews else CYCLE)
    for s in (-1, 1):
        g = f.child(4.9, 16.009 * s, -s * pi / 2)
        blade(g.child(0, 2.37 * s), "WALBROOK" if s < 0 else "MANSION HOUSE PLACE")
        for a, b in [(0, 4.3), (5.28, 11.57), (12.49, 18.79), (30.54, 38.5), (39.4, 45.3), (46.21, 53.64)]:
            lo, hi = sorted((a * s, b * s))
            iron(g, lo, hi, 0.223)
            g.block(0, (lo + hi) / 2, 0.166, 0.187, b - a, 0.169, PANEL)
    for i, x in enumerate([8.27, 21.48, 36.02, 52.49]):
        lamp(f, x, 16.798 + 0.012 * x)
        if i > 0:
            lamp(f, x, -20.744 - 0.035 * (x - 16))
    for x in [4.8, 7.46, 10.11, 13.17, 16.3, 19.18, 24.84, 33.48, 39.13, 43.42, 49.37, 54.85]:
        bollard(f, x, 17.084 + 0.012 * x)
    a = atan2(-1.39, 39.23)
    strip = f.child(16.65, -23.62, a)
    for x in [1.58, 6.72, 8.68, 16.32, 18.43, 21.18, 24.44, 28.24, 32.11, 36.16]:
        bollard(strip, x, 3.017)
    for s in [-1, 1]:
        for x in [3.2, 16.5, 24.88, 36.91]:
            gully(strip.child(x, 2.142 * s))
    for x in [4.97, 9.18, 16.63, 22.27, 30.23, 34.91]:
        q = strip.child(x, -0.378)
        q.block(0, 0, 0.096, 0.672, 0.672, 0.012, IRONWORK)
        for d in [-1, 1]:
            q.block(0.311 * d, 0, 0.11, 0.028, 0.649, 0.004, TRIM)
        for j in range(-4, 5):
            q.block(0, 0.065 * j, 0.109, 0.521, 0.018, 0.006, GUTTER)
    # Granite flags between the portico and the drop-off.
    for i in range(5):
        f.block(29.14, -19.143 - i * 0.511, 0.184, 4.917, 0.496, 0.009, GRANITE)
    for i in range(7):
        strip.block(9.63 + i * 0.914, 1.815, 0.102, 0.546, 0.109, 0.006, WHITE)
    for x in [9.13, 15.73]:
        strip.block(x, 1.982, 0.102, 0.093, 0.446, 0.006, WHITE)
    for i in range(5):
        cycle_stand(strip.child(25.13 + i * 1.16, 3.993, 1.237), i in (0, 1, 4), i % 2)
    for i in range(3):
        cycle_stand(f.child(33.97 + 2.04 * i, 21.943, 0.04), i == 1, 1)
