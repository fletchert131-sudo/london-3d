"""Prima Road at Offley Road, beside St Mark's Churchyard in Oval.

The two arms and their widths come from the district survey. Finer coordinates
are local to the shared node. Kerb radii, pole design, planting and paint are
reconstructions. No new crossing, churchyard entrance or street lights elsewhere.
"""

from itertools import pairwise
from math import acos, atan2, cos, pi, sin, tan, tau
from random import Random

import numpy as np
import shapely as sh
from district import data
from fulham import Frame
from mesh import cap, tri
from stockedge import casting, disc

ROAD, FLAGS, KERB, WHITE, YELLOW, IRON = 104, 105, 106, 107, 108, 113
DARK, ENAMEL, SILVER, LAMP, BLACK = 124, 132, 135, 123, 130
PRIMA, OFFLEY = 5001040, 5001041
F = Frame(-1916.6, -3220.33, 0, 59710)
# OSM 1000927598. This boundary crosses the line of the path inside the park.
# It does not have a gate here. Keep the park walk and adjacent pavement apart.
BOUNDARY = [(-30.92, 8.02), (-17.91, 7.33), (-9.08, 7.49), (5.72, 7.44), (23.26, 7.19)]
# Keep the rail just inside the kerb-side reveal of the mapped boundary.
# The thick base otherwise intersects the original tree at the narrow point.
FENCE = [(x, y - 0.137) for x, y in BOUNDARY]
TREES = [(2.89, 7.69), (16.23, 6.41)]
CAMERAS = [
    F.view("Offley give way", (-1.9, -16, 1.88), (-0.50, 1, 1.27), 61),
    F.view("Prima Road bend", (-12.8, -1.39, 2.13), (2.9, -3.65, 1.1), 59),
    F.view("Opposite Offley", (6.92, -2.13, 1.89), (-1.29, 4.25, 1.74), 60),
    F.view("Churchyard fence", (-14.99, 5.44, 1.82), (3.11, 6.22, 1.06), 56),
    F.view("Charging column", (-2.18, 1.07, 1.79), (1.35, 4, 1.68), 52),
    F.view("Prima plane trees", (20.01, 3.91, 1.815), (11.7, 6.23, 1.23), 57),
    F.view("St Mark's path", (-13.4, 10.79, 1.85), (-1.51, 7.2, 1.1), 62),
    F.view("Prima junction", (-3.7, -4.2, 38), (-3.1, -1.8, 0), 64),
]


def unit(a):
    return a / np.linalg.norm(a)


def left(a):
    return np.array([-a[1], a[0]])


def strip(a, b, z, m, key):
    for (p, q), (r, s) in pairwise(zip(a, b, strict=True)):
        F.plate((*p, z), (*q, z), (*s, z), (*r, z), m, key)


def survey():
    db = data()
    rows = {i: (p, w) for i, p, w, *_ in db["roads"] if i in (PRIMA, OFFLEY)}
    main, half = rows[PRIMA]
    side, width = rows[OFFLEY]
    node = side[-1]
    j = main.index(node)
    assert node == [F.x, F.y] and half == 3.33 and width == 3.31
    assert all(
        any(
            k == "tree" and abs(x - F.x - u) < 0.01 and abs(y - F.y - v) < 0.01
            for k, x, y, *_ in db["points"]
        )
        for u, v in TREES
    )
    return (
        unit(np.array(main[j + 1]) - node),
        unit(np.array(main[j - 1]) - node),
        unit(np.array(side[-2]) - node),
        half,
        width,
    )


def turn(thru, arm, side, half, width, radius):
    """Fillet two offset edges of an oblique T. Both strips follow the same arc."""
    # thru and arm point away from the centre. Positive side is the right
    # turn looking out of the side street. Face the apex from the pavement.
    n1 = -side * left(thru)
    n2 = side * left(arm)
    d = np.linalg.solve(np.array([thru, -arm]).T, n2 * width - n1 * half)
    apex = thru * d[0] + n1 * half
    opening = acos(thru @ arm)
    assert pi * 0.4 < opening < pi * 0.6
    lead = radius / tan(opening * 0.5)
    centre = apex + lead * thru + n1 * radius
    assert np.linalg.norm(centre - apex - lead * arm - n2 * radius) < 1.0e-5

    def edge(inset):
        # Analytic circular arc, including its two points of tangency.
        a = atan2(-n1[1], -n1[0])
        return [
            centre + (radius + inset) * np.array([cos(t), sin(t)])
            for t in np.linspace(a, a + side * (pi - opening), 15)
        ]

    arc = edge(0)
    assert np.linalg.norm(arc[-1] - apex - lead * arm) < 1.0e-6
    k = 61000 + round(360 * (atan2(*arm[::-1]) % pi) / pi)
    # Fill only the void outside the two asphalt ribbons. Their lane keys,
    # mitres and shader bearings remain intact under the paint.
    for a, b in pairwise(arc):
        tri(F.p(*apex, 0.1488), F.p(*a, 0.1488), F.p(*b, 0.1488), ROAD, k)
    strip(arc, edge(-0.233), 0.1502, KERB, k)
    # Paving between the two rectangular street ribbons at the corner.
    # Do not fill the insides of private plots.
    strip(edge(-0.233), edge(-1.41), 0.123, FLAGS, k)
    # Scribed radial joints with small variations in slab length.
    for i in (3, 6, 9, 12):
        foot = edge(-0.233)[i]
        tangent = unit(arc[i + 1] - arc[i - 1]) * 0.008
        F.plate(
            (*(foot - tangent), 0.151),
            (*(foot + tangent), 0.151),
            (*(arc[i] + tangent), 0.151),
            (*(arc[i] - tangent), 0.151),
            IRON,
            k,
        )
    for offset in (0.192, 0.385):

        def line(e):
            points = edge(e)
            return [
                points[0] + thru * (7.85 - lead),
                *points,
                points[-1] + arm * (6.67 - lead),
            ]

        strip(line(offset - 0.04), line(offset + 0.04), 0.1581, YELLOW, 59710)
    for anchor, angle, sign in (
        (arc[0] + thru * (7.85 - lead), thru, -side),
        (arc[-1] + arm * (6.67 - lead), arm, side),
    ):
        F.at(*anchor, atan2(*angle[::-1])).flat(
            0, -sign * 0.283, 0.1588, 0.085, 0.283, YELLOW
        )
    # Drain with two rows of slots on the lane side of the paired lines.
    grate = F.at(*(arc[-1] + arm * 1.17 - n2 * 0.675), atan2(*arm[::-1]), 1)
    grate.flat(0, 0, 0.157, 0.622, 0.425, 112)
    for j in range(-4, 5):
        for y in (-0.091, 0.091):
            grate.flat(j * 0.061, y, 0.1577, 0.034, 0.136, IRON)


def priority(arm, through):
    # Way 5001040 has lane_markings=yes. The narrow unclassified road
    # uses style zero in Street.metal, so it has no procedural divider.
    for direction in through:
        f = F.at(0, 0, atan2(*direction[::-1]), 2)
        for x in (3, 9, 15):
            f.flat(x, 0, 0.162, 3.96, 0.096, WHITE)

    # OSM 10236384094 faces traffic leaving Offley. Offset from the
    # centreline to its left, keeping both broken bars out of the entry lane.
    t = F.at(-0.10, -5.50, atan2(arm[0], -arm[1]), 2)
    for x in (-2.36, -1.43, -0.50):
        for y in (-0.148, 0.148):
            t.flat(x, y, 0.162, 0.568, 0.142, WHITE)
    for y in (-1.34, -4.49):
        t.flat(0, y, 0.162, 0.096, 1.92, WHITE)


def bay(g):
    # Lambeth 2023, six metres opposite Offley. Length is documented.
    # Stripe widths, kerb offsets and charging column position are estimates.
    for x in (-3, 3):
        for y in (-0.474, -1.352):
            g.flat(x, y, 0.159, 0.091, 0.544, WHITE)
    for i in range(6):
        g.flat(i - 2.5, -1.915, 0.159, 0.574, 0.086, WHITE)
    # Painted plug symbol. No fictitious tariff, operator code or time limit.
    for s in (-1, 1):
        g.flat(0.34 * s, -0.91, 0.159, 0.083, 0.432, WHITE)
        g.flat(0.172 * s, -0.568, 0.159, 0.078, 0.241, WHITE)
    g.flat(0, -0.697, 0.159, 0.748, 0.087, WHITE)
    for a, b in pairwise(
        [(-0.34, -1.1), (-0.151, -1.29), (0.151, -1.29), (0.34, -1.1)]
    ):
        delta = np.array(b) - a
        g.at(*((np.array(b) + a) * 0.5), atan2(*delta[::-1])).flat(
            0, 0, 0.159, np.linalg.norm(delta), 0.084, WHITE
        )
    g.flat(0, -1.401, 0.159, 0.087, 0.261, WHITE)


def column(g):
    # CP01 reference envelope, 383 by 197 by 199 mm. Dark casing, socket
    # cover and a low button. Only the streetlight has a night emission.
    c = casting(g)
    c.lathe(
        0,
        0,
        [
            (0.10, 0.142),
            (0.201, 0.142),
            (0.216, 0.104),
            (0.562, 0.098),
            (0.649, 0.082),
            (2.84, 0.073),
            (3.12, 0.051),
            (5.76, 0.048),
            (5.8, 0.055),
        ],
        DARK,
        10,
    )
    for z in (0.52, 0.946, 1.133, 2.06, 2.421):
        c.lathe(0, 0, [(z, 0.089), (z + 0.027, 0.089)], SILVER, 10)
    g.b(0, -0.147, 0.854, 0.197, 0.171, 0.383, DARK)
    g.b(0, -0.242, 0.867, 0.177, 0.028, 0.357, BLACK)
    disc(g, 0, -0.261, 1.072, 0.069, 134, 16)
    disc(g, 0, -0.266, 1.072, 0.054, BLACK, 14)
    g.b(0, -0.272, 1.115, 0.119, 0.018, 0.021, DARK)
    disc(g, 0, -0.259, 0.918, 0.032, 134, 12)
    disc(g, 0, -0.263, 0.918, 0.022, BLACK, 12)
    for x, m in [(-0.036, 224), (0, 215), (0.036, 129)]:
        disc(g, x, -0.260, 0.971, 0.009, m, 8)
    g.wall(0, -0.26, 1.176, 0.112, 0.012, ENAMEL)
    # Backing plate, rolled lip and a permit zone panel facing the road.
    g.b(0, -0.103, 2.001, 0.377, 0.041, 0.489, SILVER)
    g.wall(0, -0.127, 2.017, 0.347, 0.456, ENAMEL)
    g.wall(-0.085, -0.131, 2.279, 0.146, 0.151, 215)
    g.sign("P", -0.085, -0.135, 2.304, 0.076, 0.096, ENAMEL, 0.139)
    g.sign("EV", 0.074, -0.131, 2.318, 0.11, 0.066, BLACK)
    g.sign("K KS", 0, -0.132, 2.091, 0.209, 0.064, BLACK)
    g.wall(0, -0.132, 2.215, 0.309, 0.007, BLACK)
    # A swaged bracket with a shallow tray and recessed diffuser.
    c.limb((0, 0, 5.76), (0, -0.19, 5.94), 0.049, 0.041, DARK, 8)
    c.limb((0, -0.18, 5.934), (0, -0.674, 5.97), 0.041, 0.037, DARK, 8)
    g.b(0, -0.744, 5.929, 0.268, 0.493, 0.078, DARK)
    g.b(0, -0.763, 6.005, 0.21, 0.41, 0.025, DARK)
    g.b(0, -0.818, 5.903, 0.214, 0.294, 0.027, LAMP)
    for s in (-1, 1):
        g.b(s * 0.109, -0.806, 5.892, 0.016, 0.331, 0.045, DARK)


def ironwork(a, b, first):
    v = np.array(b) - a
    run = np.linalg.norm(v)
    f = F.at(*a, atan2(*v[::-1]), 5)
    # The park edge is dark metal. Low stone retaining course bridges the
    # 85 mm difference between the street flags and the lawn.
    f.b(run * 0.5, 0, 0.021, run, 0.132, 0.143, 106)
    f.b(run * 0.5, 0, 0.163, run, 0.155, 0.038, 106)
    for z in (0.318, 1.412):
        f.b(run * 0.5, 0, z, run, 0.047, 0.032, DARK)
    panels = round(run / 2.23)
    pitch = run / panels
    for i in range(0 if first else 1, panels + 1):
        x = i * pitch
        f.b(x, 0, 0.186, 0.055, 0.065, 1.431, DARK)
        f.b(x, 0, 1.557, 0.079, 0.089, 0.044, DARK)
        f.b(x, 0, 0.19, 0.082, 0.094, 0.118, DARK)
    steps = round(pitch / 0.144)
    for k in range(panels):
        for i in range(1, steps):
            x = (k + i / steps) * pitch
            f.wall(x, 0, 0.2, 0.024, 1.317, DARK)
            f.plate(
                (x, -0.013, 0.2),
                (x, 0.013, 0.2),
                (x, 0.013, 1.517),
                (x, -0.013, 1.517),
                DARK,
            )


def trees():
    # Retain the original trees and their canopy cards. Cut an apron around
    # the tree at the fence and a pit around the one in the footway.
    rim = []
    for x, y in TREES:
        rim.append(sh.box(x - 0.738, y - 0.704, x + 0.738, y + 0.704))
    flags = sh.Polygon([*FENCE, (23.26, 3.18), (0.0, 4.34), (-30.92, 4.04)])
    flags = flags.difference(sh.union_all(rim))
    # Below the parent pavement, so the two have a clean overlap.
    for part in sh.get_parts(flags):
        cap(
            [
                [F.p(x, y, 0.12) for x, y in ring.coords[:-1]]
                for ring in (part.exterior, *part.interiors)
            ],
            FLAGS,
            61000,
        )
    for i, (x, y) in enumerate(TREES):
        f = F.at(x, y, 0, 6)
        # Visible border blocks. End the northern pair at the railing.
        dy = -0.483 if i == 0 else 0
        for s in (-1, 1):
            f.flat(s * 0.71, dy, 0.127, 0.061, 1.408 + 2 * dy, KERB)
        for s in (-1,) if i == 0 else (-1, 1):
            f.flat(0, s * 0.671, 0.127, 1.356, 0.068, KERB)
        # Root flare and leaf litter sit in the lowered, open square.
        rng = Random(59716 + i)
        for j in range(9):
            angle = (j + rng.random()) * tau / 9
            f.at(0, 0, angle).plate(
                (0.123, -0.059, 0.225),
                (0.132, 0.05, 0.226),
                (0.417, 0.032, 0.047),
                (0.421, -0.018, 0.047),
                41,
            )
        for j in range(24):
            theta = rng.random() * tau
            r = rng.uniform(0.29, 0.58)
            f.at(r * cos(theta), r * sin(theta), theta + 0.41).flat(
                0, 0, 0.047 + j * 0.0002, 0.061, 0.035, 47
            )


def verge():
    # A few low tufts, behind the rails. Leave the paved walk open and
    # do not add canopy geometry at the two mapped trunks.
    rng = Random(59717)
    for a, b in pairwise(FENCE):
        delta = np.array(b) - a
        for _ in range(round(np.linalg.norm(delta) * 0.69)):
            x, y = np.array(a) + rng.uniform(0.01, 0.99) * delta
            y += rng.uniform(0.18, 0.64)
            if min(np.hypot(x - u, y - v) for u, v in TREES) < 0.88:
                continue
            for _ in range(7):
                f = F.at(
                    x + rng.uniform(-0.092, 0.092),
                    y + rng.uniform(-0.056, 0.056),
                    rng.random() * tau,
                    7,
                )
                tri(
                    f.p(-0.041, 0, 0.034),
                    f.p(0.046, 0, 0.034),
                    f.p(0.006, rng.uniform(0.052, 0.172), rng.uniform(0.131, 0.328)),
                    rng.choice([42, 49, 48]),
                    f.k,
                )


def run():
    west, east, arm, half, width = survey()
    turn(west, arm, -1, half, width, 3.03)
    turn(east, arm, 1, half, width, 2.84)
    priority(arm, (west, east))
    g = F.at(*(left(east) * half), atan2(*east[::-1]), 3)
    bay(g)
    column(g.at(1.33, 0.595, index=1))
    for i, (a, b) in enumerate(pairwise(FENCE)):
        ironwork(a, b, i == 0)
    trees()
    verge()
