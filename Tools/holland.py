"""The two mapped rows of former stables on Holland Park Mews.

The facing walls remain in fabric. Coordinates follow the two existing edges,
with local X east (uphill on the actual street), Y out onto the paving.
"""

from math import atan2, hypot

from fulham import Frame

SOUTH = (793668895, (-8578.61, -517.83), (-8343.33, -415.96), 34, 49968, -1)
NORTH = (793668897, (-8582.10, -509.26), (-8349.73, -408.70), 33, 49870, 1)
ROAD = ((-8579.74, -514.03), (-8346.56, -412.29))
LANDING = 3.198
PAVING = 0.121
IRON, JET, STONE, MILK, BRASS = 204, 205, 203, 222, 208


def cross_section(row, slot):
    _, a, b, count, key, side = row
    u, v = b[0] - a[0], b[1] - a[1]
    w = hypot(u, v) / count
    f = Frame(a[0], a[1], atan2(v, u), key).at((slot + 0.5) * w, 0)
    start, end = ROAD
    dx, dy = end[0] - start[0], end[1] - start[1]

    def setback(x):
        p = f.p(x, 0, 0)
        return abs((p[1] - start[1]) * dx - (p[0] - start[0]) * dy) / hypot(dx, dy)

    short = min(setback(-w * 0.5), setback(w * 0.5))
    # Compare against the outer edge of the packed 233 mm kerb strip.
    # Leave the original paving and corner returns at both junctions.
    deep = min(0.853, short - 3.543 - 0.126)
    stairs = deep >= 0.694 and 0 < slot < count - 1
    return f, w, side, deep, stairs


def projection(f, side):
    def p(x, d, z):
        return (x, -side * d, z)

    def block(x, d, z, wx, depth, h, m):
        f.b(*p(x, d, z), wx, depth, h, m)

    def bar(x0, d0, z0, x1, d1, z1, t, m=JET):
        f.bar(p(x0, d0, z0), p(x1, d1, z1), t, m)

    def rod(x, d, z, h, t, m=JET):
        # Two perpendicular blades keep fine ironwork readable on the diagonal.
        f.plate(
            p(x - 0.5 * t, d, z),
            p(x + 0.5 * t, d, z),
            p(x + 0.5 * t, d, z + h),
            p(x - 0.5 * t, d, z + h),
            m,
        )
        f.plate(
            p(x, d - 0.5 * t, z),
            p(x, d + 0.5 * t, z),
            p(x, d + 0.5 * t, z + h),
            p(x, d - 0.5 * t, z + h),
            m,
        )

    return p, block, bar, rod


def flight(f, w, side, depth):
    p, block, bar, rod = projection(f, side)
    start, end = -0.5 * w + 0.156, -0.579
    n = 17
    run = (end - start) / n
    rise = (LANDING - PAVING) / (n + 1)
    d = depth - 0.049

    # Open underneath so the lower door and arch can be seen through the stair.
    # Each tread has a riser and a cheek. A straight soffit closes below.
    def base(j):
        return max(PAVING - 0.008, PAVING + rise * j - 0.219)

    for j in range(n):
        a = start + run * j
        b = start + run * (j + 1)
        z = PAVING + rise * (j + 1)
        f.plate(p(a, 0.001, z), p(b, 0.001, z), p(b, depth, z), p(a, depth, z), STONE)
        f.plate(
            p(a, 0.001, z - rise),
            p(a, depth, z - rise),
            p(a, depth, z),
            p(a, 0.001, z),
            STONE,
        )
        f.plate(
            p(a, depth, base(j)),
            p(b, depth, base(j + 1)),
            p(b, depth, z),
            p(a, depth, z),
            STONE,
        )
        f.plate(
            p(a, 0.001, base(j)),
            p(b, 0.001, base(j + 1)),
            p(b, depth, base(j + 1)),
            p(a, depth, base(j)),
            STONE,
        )
        rod(a + run * 0.5, d, z - 0.006, 0.936, 0.023)
    f.plate(
        p(end, 0.001, LANDING - rise),
        p(end, depth, LANDING - rise),
        p(end, depth, LANDING),
        p(end, 0.001, LANDING),
        STONE,
    )
    f.plate(
        p(end, 0.001, base(n)),
        p(end, depth, base(n)),
        p(end, depth, LANDING - rise),
        p(end, 0.001, LANDING - rise),
        STONE,
    )
    for z, t in ((0.172, 0.025), (0.917, 0.052)):
        bar(start + 0.5 * run, d, PAVING + rise + z, end + 0.5 * run, d, LANDING + z, t)
    block(start + 0.5 * run, d, PAVING, 0.059, 0.059, 1.179, JET)
    block(start + 0.5 * run, d, PAVING + 1.168, 0.077, 0.077, 0.052, BRASS)
    block(end + 0.5 * run, d, LANDING - 0.12, 0.059, 0.059, 1.096, JET)
    # The balcony over the coach doors has a turned end and two iron braces.
    a, b = end, 0.5 * w - 0.131
    block((a + b) * 0.5, depth * 0.5, LANDING - 0.17, b - a, depth, 0.17, STONE)
    block((a + b) * 0.5, depth - 0.013, LANDING - 0.091, b - a, 0.041, 0.054, MILK)
    for x in (a + 0.413, b - 0.236):
        bar(x, 0.027, LANDING - 0.683, x, depth - 0.119, LANDING - 0.171, 0.058, IRON)
    for z, t in ((0.116, 0.024), (0.846, 0.023), (0.917, 0.05)):
        bar(a + 0.5 * run, d, LANDING + z, b - 0.04, d, LANDING + z, t)
        bar(b - 0.04, d, LANDING + z, b - 0.04, 0.016, LANDING + z, t)
    for j in range(1, 28):
        x = (a + 0.5 * run) + (b - 0.04 - a - 0.5 * run) * j / 27
        rod(x, d, LANDING, 0.918, 0.044 if j % 9 == 0 else 0.021)
    for j in range(1, 5):
        rod(b - 0.04, d * (1 - j * 0.2), LANDING, 0.919, 0.021)


def house(row, slot):
    f, w, side, depth, stairs = cross_section(row, slot)
    _, block, bar, rod = projection(f, side)
    if stairs:
        flight(f, w, side, depth)
    else:
        # Altered entrances, with the upstairs door protected by an iron guard.
        block(0, 0.092, LANDING - 0.116, 1.568, 0.185, 0.116, STONE)
        for z in (0.109, 0.839, 0.923):
            bar(-0.753, 0.143, LANDING + z, 0.753, 0.143, LANDING + z, 0.037)
        for j in range(11):
            rod((j - 5) * 0.147, 0.143, LANDING, 0.923, 0.025)
    # The paving supplied with the road can end short of the north façade.
    if side > 0 and slot < 27:
        f.flat(0, -0.435, 0.131, w - 0.006, 0.868, 105)
    # The four garage doors are modelled on the original wall in Windows.metal.
    for x in (1.019, 3.443):
        block(x, 0.047, 0.133, 0.124, 0.098, 2.483, STONE)
    block(2.231, 0.064, 2.616, 2.729, 0.131, 0.139, STONE)
    block(2.231, 0.082, 2.742, 2.81, 0.168, 0.041, MILK)
    for x in (-2.197, 2.197):
        block(x, 0.097, 3.792, 1.454, 0.198, 0.112, STONE)
        block(x, 0.046, 5.531, 1.393, 0.094, 0.139, STONE)
        block(x, 0.072, 5.667, 1.471, 0.148, 0.052, MILK)
    # Cast rainwater pipe at the party wall, eaves and parapet.
    block(-0.5 * w + 0.055, 0.041, 0.127, 0.078, 0.078, 6.297, IRON)
    block(0, 0.085, 6.374, w - 0.009, 0.178, 0.207, STONE)
    block(0, 0.116, 6.576, w - 0.008, 0.239, 0.097, MILK)
    block(0, 0.083, 6.744, w - 0.007, 0.174, 0.133, STONE)
    if slot % 5 != 2:
        block(0, 0.082, 7.249, w - 0.074, 0.163, 0.081, STONE)
        for j in range(23):
            x = (j - 11) * (w - 0.247) / 22
            if j % 11 == 0:
                block(x, 0.071, 6.869, 0.178, 0.15, 0.39, STONE)
            else:
                rod(x, 0.092, 6.876, 0.376, 0.084, MILK)
    return stairs


def run():
    built = [sum(house(row, slot) for slot in range(row[3])) for row in (SOUTH, NORTH)]
    print("Holland Park Mews, fitted lateral stairs by row", built)


def view(row, slot, name, eye, at, fov):
    f, _, side, _, _ = cross_section(row, slot)
    p, *_ = projection(f, side)
    return f.view(name, p(*eye), p(*at), fov)


CAMERAS = [
    view(NORTH, 11, "North flight", (-0.84, 7.58, 1.86), (-0.67, 0.031, 3.13), 55),
    view(NORTH, 11, "The iron rail", (-2.05, 4.55, 2.11), (-1.957, 0.21, 2.37), 55),
    view(NORTH, 12, "Coach doors", (1.87, 4.74, 1.74), (2.24, 0.021, 1.63), 49),
    view(NORTH, 10, "Eastern approach", (-12.91, 4.5, 1.83), (0, 0.063, 3.21), 56),
    view(SOUTH, 25, "The south row", (0.55, 6.994, 2.18), (0.052, 0.057, 3.13), 58),
    view(SOUTH, 26, "From the east", (17.5, 4.23, 1.78), (1.042, 0.11, 2.87), 53),
    view(NORTH, 20, "At the balustrade", (1.19, 5.83, 6.197), (0, 0.16, 5.13), 55),
    view(
        SOUTH,
        9,
        "A remodelled frontage",
        (-1.09, 6.882, 1.98),
        (-0.187, 0.023, 3.058),
        55,
    ),
    view(NORTH, 23, "The setts below", (-11.13, 7.64, 13.59), (0, 0.16, 3.96), 56),
]
