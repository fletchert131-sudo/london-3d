"""Hurst Street and Oakfield. The two pairs have very different corner rooms.

Coordinates use the district extract. See Tests/ParkEdgeStudy.md.
"""

from math import atan2, cos, dist, pi, radians, sin
from random import Random

from brockwell import bench
from fulham import Frame
from mesh import cap, plan, prism
from shapely import union_all
from trees import plane

PARK = Frame(-1397, -6283, 0, 56310)
HERNE = Frame(-1386, -6228, 0, 56370)
BURGHLEY = Frame(-9222, -8385.32, radians(-39), 56430)
SOMERSET = Frame(-9219.29, -8323.97, radians(-40.4), 56490)
EXCLUDE = {142242662, 142242665, 450809557, 450809554}

# The Hurst Street footprints have different depths at the returns of the bays.
PARK_PLAN = [
    (-11.62, -6.56),
    (-8.32, -8.17),
    (-7.83, -7.21),
    (1.17, -12.59),
    (4.15, -10.67),
    (3.59, -9.78),
    (12.41, -2.1),
    (11.13, 1.44),
    (9.45, 0.72),
    (8.33, 2.67),
    (7.04, 2.03),
    (6.48, 3.15),
    (9.62, 4.68),
    (7.52, 9.5),
    (4.87, 8.37),
    (4.71, 9.91),
    (-8.07, 9.02),
]
HERNE_PLAN = [
    (-12.02, -6),
    (-8.61, -8),
    (-7.64, -6.33),
    (1.7, -11.79),
    (4.26, -9.71),
    (3.34, -8.59),
    (12, -1.54),
    (10.56, 1.6),
    (9.23, 0.99),
    (8.09, 3.47),
    (6.94, 2.94),
    (6.32, 4.28),
    (9.25, 5.63),
    (7.17, 10.16),
    (4.47, 8.93),
    (4.35, 10.52),
    (-8.48, 9.58),
]
CLEARANCE = union_all(
    [
        PARK.outline(PARK_PLAN),
        HERNE.outline(HERNE_PLAN),
        BURGHLEY.outline([(-17, -14), (13, -14), (13, 14), (-17, 14)]),
        SOMERSET.outline([(-17, -13.5), (13.31, -13.5), (13.31, 13.5), (-17, 13.5)]),
    ]
)
STOCK, BROWN, STONE, TRIM, SILVER, LEAD = 197, 200, 173, 203, 227, 175
IRON, BLACK, GREEN, WOOD, ROOM, LAMP, BRASS = 204, 178, 183, 180, 201, 193, 166


def facade(site, a, b, key=0):
    return site.at(
        (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[1] - a[1], b[0] - a[0]), key
    )


DOOR = facade(PARK, *PARK_PLAN[12:14])
CAMERAS = [
    PARK.view("Hurst Street Estate", (-62, -84, 32), (3, 12, 25), 35),
    PARK.view("Park View House", (-6.4, -26, 35.2), (0.342, -10.1, 30), 42),
    DOOR.view("Hurst Street", (-2.678, -8.713, 1.82), (-0.72, 0, 2.496), 43),
    HERNE.view("Herne Hill House", (56, 42, 63), (0, 2, 30), 51),
    BURGHLEY.view("Oakfield", (84, 31, 47), (-12, 15, 18), 37),
    BURGHLEY.view("Burghley House", (-26, -14, 15), (-10, -6, 14), 45),
    BURGHLEY.view(
        "Oakfield entrance", (-23.47, 2.05, 1.862), (-16.44, 0.611, 2.16), 48
    ),
    SOMERSET.view("The Oakfield garden", (-37, -14, 1.94), (-14, 1, 4.41), 42),
]


def lights(f, x, y, z, width, height, count, rng, paint=TRIM, opened=False):
    """A glazing plane, slim frame, subdivisions and occasional top-hung vent."""
    colour = rng.choice((ROOM, ROOM, 207, 165, 191))
    f.wall(x, y, z, width, height, colour)
    for end in (z, z + height - 0.061):
        f.wall(x, y - 0.014, end, width, 0.061, paint)
    for j in range(count + 1):
        u = x + (j / count - 0.5) * (width - 0.056)
        f.wall(u, y - 0.023, z, 0.056, height, paint)
    if rng.random() < 0.17:
        h = height * rng.uniform(0.17, 0.74)
        f.wall(
            x, y - 0.009, z + height - h, width - 0.06, h, rng.choice((190, 182, 195))
        )
    elif opened and rng.random() < 0.105:
        a, b = x - width / 2 + 0.037, x + width / 2 - 0.037
        v, w = y - 0.033, y - 0.37
        lo, hi = z + 0.091, z + height - 0.079
        f.plate((a, w, lo), (b, w, lo), (b, v, hi), (a, v, hi), 191)
        f.bar((a, w, lo), (b, w, lo), 0.056, SILVER)
        for u in (a, b):
            f.bar((u, w, lo), (u, v, hi), 0.047, SILVER)


def jambs(f, x, z, w, h, depth, mat):
    """Reveal all four sides. Local y is positive into the room."""
    for u in (x - w / 2, x + w / 2):
        f.plate((u, 0, z), (u, depth, z), (u, depth, z + h), (u, 0, z + h), mat)
    f.flat(x, depth / 2, z, w, depth, mat)
    f.flat(x, depth / 2, z + h, w, depth, mat)


def hurst_entry(f, name, floor, height):
    jambs(f, 0, floor, 3.64, 2.31, 0.8, STOCK)
    f.wall(0, 0.801, floor, 3.64, 2.31, 165)
    for x in (-1.78, -0.95, 0, 0.95, 1.78):
        f.b(x, 0.758, floor, 0.075, 0.083, 2.31, GREEN)
    for z, h in ((0, 0.236), (0.93, 0.063), (2.02, 0.127), (2.265, 0.045)):
        f.b(0, 0.759, floor + z, 3.64, 0.096, h, GREEN)
    for side in (-1, 1):
        f.b(0.122 * side, 0.638, floor + 0.78, 0.038, 0.048, 0.58, BRASS)
        for z in (0.81, 1.32):
            f.b(0.122 * side, 0.683, floor + z, 0.035, 0.114, 0.026, BRASS)
        f.b(1.37 * side, 0.698, floor + 0.541, 0.68, 0.06, 0.274, IRON)
        f.b(1.37 * side, 0.661, floor + 0.727, 0.49, 0.051, 0.037, BLACK)
        f.b(1.61 * side, -0.879, floor, 0.101, 0.1, 2.4, GREEN)
    f.b(0, -0.445, height - 0.43, 4.18, 1.394, 0.229, STONE)
    f.b(0, -1.165, height - 0.41, 4.213, 0.09, 0.22, GREEN)
    f.sign(name, 0, -1.229, height - 0.372, 2.762, 0.146, TRIM)
    f.b(0, -0.164, height - 0.474, 1.349, 0.114, 0.055, LAMP)
    f.b(2.01, -0.052, floor + 1.04, 0.253, 0.108, 0.49, IRON)
    for i in range(4):
        f.wall(2.01, -0.119, floor + 1.095 + 0.068 * i, 0.146, 0.024, SILVER)
    f.wall(2.01, -0.125, floor + 1.438, 0.147, 0.049, LAMP)


def plant_room(f, z, width, depth, h, brick):
    f.b(0, 0, z, width, depth, h, brick)
    f.b(0, 0, z + h, width + 0.24, depth + 0.26, 0.127, SILVER)
    f.flat(0, 0, z + h + 0.144, width - 0.11, depth - 0.121, LEAD)
    for angle in (0, pi):
        g = f.at(0, 0, angle)
        for x in (-0.24 * width, 0.24 * width):
            g.wall(x, -0.5 * depth - 0.014, z + 0.21, 0.31 * width, 0.86, BLACK)
            for j in range(7):
                g.b(
                    x,
                    -0.5 * depth - 0.063,
                    z + 0.26 + j * 0.116,
                    0.307 * width,
                    0.135,
                    0.043,
                    IRON,
                )
    for x in (-0.24 * width, 0.24 * width):
        f.b(x, 0, z + h + 0.15, 0.76, 1.15, 0.242, IRON)
        f.b(x, 0, z + h + 0.393, 0.867, 1.186, 0.094, SILVER)


def bay(f, x, z, w, rng):
    """White corner casements over a projecting brown upstand."""
    f.wall(x, 0, z, w, 0.915, BROWN)
    f.wall(x, 0, z + 2.434, w, 0.266, STOCK)
    f.b(x, -0.018, z + 0.834, w + 0.024, 0.189, 0.089, TRIM)
    f.b(x, -0.033, z + 2.368, w + 0.038, 0.206, 0.106, TRIM)
    lights(f, x, 0.009, z + 0.905, w, 1.485, 2 if w > 2 else 1, rng)
    f.wall(x, -0.035, z + 1.926, w, 0.061, TRIM)
    for s in (-1, 1):
        f.b(x + s * (w / 2 - 0.079), -0.027, z + 0.914, 0.129, 0.144, 1.494, TRIM)


def brick_face(f, w, z, wall_width, rng):
    """The small high window closes the row beside a wide blind brick pier."""
    sill, h = z + 1.073, 1.126
    left = -w / 2
    f.wall(left + wall_width / 2, 0, z, wall_width, 1.073, STOCK)
    f.wall(left + wall_width / 2, 0, sill + h, wall_width, 0.501, STOCK)
    start = left
    for offset, span in ((0.131, 1.64), (0.418, 1.59), (0.651, 0.612)):
        x = left + wall_width * offset
        gap = x - span / 2 - start
        f.wall(start + gap / 2, 0, sill, gap, h, STOCK)
        jambs(f, x, sill, span, h, 0.163, BROWN)
        f.b(x, 0.049, sill - 0.028, span + 0.09, 0.243, 0.061, 173)
        lights(f, x, 0.157, sill, span, h, 1, rng, SILVER, True)
        start = x + span / 2
    gap = left + wall_width - start
    f.wall(start + gap / 2, 0, sill, gap, h, STOCK)


def hurst(f, points, name):
    rng = Random(f.k)
    p = f.outline(points)
    floor = 2.948
    roof = floor + 18 * 2.7
    cap(plan(p, roof), LEAD, f.k)
    cap(plan(p, floor), STONE, f.k)
    for j, (a, b) in enumerate(zip(points, points[1:] + points[:1])):
        g = facade(f, a, b, j)
        w = dist(a, b)
        if j == 12:
            hurst_entry(g, name, 0.156, floor)
            for s in (-1, 1):
                span = w / 2 - 1.82
                g.wall((1.82 + span / 2) * s, 0, 0.04, span, floor - 0.04, STOCK)
            g.wall(0, 0, 2.466, 3.64, floor - 2.466, STOCK)
            g.flat(0, -0.975, 0.154, 5.24, 2.07, 105)
        else:
            g.wall(0, 0, 0.02, w, floor - 0.02, BROWN)
            if j in (2, 5, 15, 16):
                for x in (-0.245 * w, 0.184 * w):
                    lights(g, x, -0.021, 0.81, 3.32, 1.441, 4, rng, SILVER)
                    g.b(x, -0.06, 0.723, 3.49, 0.239, 0.086, STONE)
        top = 53.33 if j in (11, 12, 13) else 51.925
        g.wall(0, 0, roof, w, top - roof, STOCK)
        g.b(0, 0.034, top, w + 0.061, 0.264, 0.075, TRIM)
        if j in (9, 10, 11, 12, 13, 14):
            g.wall(0, 0, floor, w, roof - floor, STOCK)
            continue
        if j in (2, 5):
            g.b(-0.248 * w, -0.083, 0.094, 0.108, 0.135, roof - 0.106, 190)
        for i in range(18):
            z = floor + i * 2.7
            if j in (2, 5, 15, 16):
                first, last = {15: (2.74, 1.29), 16: (3.63, 1.31)}.get(j, (0, 0))
                brick_face(g.at(first, 0), w, z, w - first - last, rng)
                if j == 15:
                    x = (first - w) / 2
                    g.wall(x, 0, z, first, 2.7, STONE)
                    lights(g, x, -0.028, z + 0.389, first - 0.145, 2.16, 2, rng)
                    for h in (0.94, 2.01):
                        g.wall(x, -0.074, z + h, first - 0.101, 0.067, TRIM)
                elif first:
                    bay(g, (first - w) / 2, z, first, rng)
                if last:
                    bay(g, (w - last) / 2, z, last, rng)
            elif j == 8:
                g.wall(0, 0, z, w, 2.7, BLACK)
                lights(g, 0, -0.036, z + 0.483, w - 0.14, 1.875, 2, rng, IRON)
                g.b(0, -0.048, z, w + 0.065, 0.197, 0.232, STONE)
            else:
                bay(g, 0, z, w, rng)
    # The taller face at the staircase closes into a raised cap on the roof.
    turret = f.outline(points[11:15])
    prism(turret.buffer(-0.038), roof - 0.024, 53.338, STOCK, f.k, LEAD)
    plant_room(f.at(-0.53, 0.29, 0.066), roof - 0.019, 6.98, 5.54, 1.48, STOCK)
    for i, (x, y) in enumerate(((3, -4), (-5.4, 0.82), (-3.3, 6.22))):
        f.b(x, y, roof - 0.02, 0.472, 0.442, 0.41, BROWN)
        f.b(x, y, roof + 0.356, 0.127, 0.134, 1.43 + 0.326 * i, SILVER)
        for side in (-1, 1):
            f.bar((x + side * 0.861, y, roof), (x, y, roof + 1.147), 0.029, IRON)
    apron = facade(f, *points[15:17])
    apron.b(0, -0.021, 0, 12.86, 0.106, 2.14, BROWN)
    apron.b(0, -1.09, 1.917, 13.74, 2.28, 0.223, STONE)
    for x in (-6.34, -3.2, 0, 3.2, 6.34):
        apron.b(x, -1.977, 0.087, 0.238, 0.289, 1.842, STONE)
    for x in (-4.71, -1.58, 1.58, 4.71):
        apron.wall(x, -0.095, 0.128, 2.98, 1.79, BLACK)
        for i in range(11):
            apron.wall(x, -0.11, 0.236 + i * 0.145, 2.932, 0.027, IRON)
    apron.b(0, -2.165, 2.125, 13.72, 0.17, 0.862, BROWN)
    apron.b(0, -2.164, 2.987, 13.747, 0.233, 0.068, STONE)
    apron.flat(0, -4.28, 0.092, 15.86, 8.6, 104)
    for x in (-6.81, 6.81):
        apron.b(x, -1.05, 0.021, 0.14, 2.06, 2.907, BROWN)
    return facade(f, *points[12:14])


def bed(f, x, y, length, rng, facing=0):
    """Dry stone edging, a raised clump of leaves and scattered summer flowers."""
    g = f.at(x, y, facing)
    g.b(0, 0, 0.071, length, 1.212, 0.261, BROWN)
    g.b(0, 0, 0.322, length + 0.064, 1.271, 0.074, STONE)
    g.flat(0, 0, 0.407, length - 0.137, 1.036, WOOD)
    n = int(length * 3)
    for i in range(n):
        u = length * ((i + 0.5) / n - 0.5)
        h = rng.uniform(0.22, 0.56) * (1.33 + 0.44 * sin(3 * u))
        v = rng.uniform(-0.31, 0.31)
        for j in range(7):
            a = 2.4 * j + i
            dx, dy = 0.23 * cos(a), 0.23 * sin(a)
            tip = 0.4 + h * rng.uniform(0.61, 1.08)
            g.plate(
                (u, v, 0.383),
                (u + dx - dy * 0.64, v + dy + dx * 0.64, 0.4 + h * 0.347),
                (u + dx * 1.86, v + dy * 1.86, tip),
                (u + dx + dy * 0.64, v + dy - dx * 0.64, 0.41 + h * 0.56),
                (141, 194, 149)[(j + i) % 3],
            )
        if i % 7 in (1, 2, 3):
            for j in range(6):
                q = g.at(u + 0.084 * cos(2.4 * j), v + 0.072 * sin(2.4 * j), j * 2.41)
                z = 0.328 + h + rng.uniform(-0.056, 0.032)
                m = (199, 187, 189)[(i // 7) % 3]
                q.wall(0, 0, z, 0.089, 0.092, m)
                q.flat(0, 0, z + 0.08, 0.093, 0.081, m)


def approach(f, rng):
    f.flat(0, -11, 0.096, 10.8, 23.4, 105)
    f.flat(0, -2.312, 0.127, 5.84, 0.685, 105)
    for i in range(12):
        # Narrow drainage channel across the threshold.
        f.flat(i * 0.33 - 1.815, -1.437, 0.161, 0.243, 0.056, IRON)
    for s in (-1, 1):
        f.b(2.559 * s, -0.081, 0.13, 0.105, 0.151, 3.148, IRON)
        f.b(2.559 * s, -0.129, 0.295, 0.143, 0.165, 0.46, BLACK)
        f.b(2.559 * s, -0.127, 2.13, 0.141, 0.168, 0.116, SILVER)
    for s in (-1, 1):
        bed(f, s * 4.03, -5.98, 6, rng, pi / 2)
        f.b(s * 4.693, -10.51, 0.089, 0.11, 12.43, 0.237, STONE)
        f.b(s * 4.682, -10.53, 0.326, 0.145, 12.514, 0.062, 172)
        f.b(s * 3.86, -11.3, 0.09, 1.15, 2.613, 0.051, 105)
        bench(f.at(s * 3.86, -11.3, -s * pi / 2))
        lamp = f.at(s * 4.18, -14.72, s * pi / 2)
        lamp.b(0, 0, 0.094, 0.137, 0.131, 3.86, GREEN)
        lamp.b(0, 0, 0.097, 0.213, 0.196, 0.671, GREEN)
        lamp.b(0, -0.117, 3.923, 0.368, 0.763, 0.128, IRON)
        lamp.b(0, -0.158, 3.862, 0.274, 0.579, 0.064, LAMP)
        for i in range(7):
            f.flat(s * 3.474, -9.542 - i * 0.061, 0.111, 0.481, 0.027, IRON)
    for x in (-1.29, 1.29):
        f.b(x, -1.967, 0.089, 0.128, 0.128, 0.789, GREEN)
        f.b(x, -1.967, 0.74, 0.132, 0.132, 0.068, TRIM)


def oakfield_window(f, x, z, w, h, rng, panes):
    """Continuous white perimeter trim and a deep internal sill."""
    jambs(f, x, z, w, h, 0.096, TRIM)
    lights(f, x, 0.091, z, w, h, panes, rng)
    f.wall(x, -0.029, z - 0.074, w + 0.053, 0.102, TRIM)
    f.wall(x, -0.029, z + h - 0.028, w + 0.053, 0.122, TRIM)
    for side in (-1, 1):
        f.b(x + side * (w - 0.058) / 2, 0.02, z - 0.015, 0.098, 0.161, h + 0.046, TRIM)


def balcony(g, side, z, h, rng):
    """A recessed loggia in the outer bay. Some have been enclosed."""
    x = 10.04 * side
    bottom = z + 0.926
    g.wall(x, 0, z, 6.76, 0.926, BROWN)
    g.wall(x, 0, z + h - 0.382, 6.76, 0.382, TRIM)
    g.b(x, -0.026, bottom - 0.092, 6.754, 0.163, 0.105, TRIM)
    if rng.random() < 0.52:
        oakfield_window(g, x, bottom, 6.76, h - 1.308, rng, 5)
        return
    front = 8.67 * side
    seat = 12.05 * side
    oakfield_window(g, seat, bottom, 2.74, h - 1.308, rng, 2)
    # The open portion sits next to the enclosed corner window.
    g.wall(front, 1.669, z + 0.08, 4.02, h - 0.284, STONE)
    lights(g, front, 1.648, z + 0.146, 3.91, h - 0.571, 3, rng)
    g.flat(front, 0.82, z + 0.073, 4.02, 1.67, STONE)
    g.flat(front, 0.824, z + h - 0.184, 4.02, 1.69, TRIM)
    for s in (-1, 1):
        g.b(front + 1.966 * s, 0.814, z + 0.09, 0.105, 1.661, h - 0.256, TRIM)
    g.b(front, -0.012, z + 1.08, 4.013, 0.077, 0.069, SILVER)
    for u in (-1.944, -0.652, 0.652, 1.944):
        g.b(front + u, -0.019, z + 0.895, 0.062, 0.068, 0.204, IRON)
    if rng.random() < 0.59:
        g.b(front - 0.81, 0.361, z + 0.075, 1.462, 0.469, 0.79, 195)
        for j in range(8):
            u = front - 1.419 + j * 0.179
            g.wall(u, 0.34, z + 0.859, 0.148, rng.uniform(0.26, 0.74), 141)
    else:
        g.b(front + 0.621, 0.843, z + 0.083, 0.392, 0.421, 0.432, WOOD)
        g.b(front + 0.621, 1.041, z + 0.494, 0.38, 0.052, 0.606, WOOD)


def oakfield_front(g, floor, pitch, rng):
    """Standing at Oakfield looking across the parking strip towards the club."""
    top = floor + 11 * pitch
    g.wall(0, 3.61, floor, 2.13, top - floor, BLACK)
    for s in (-1, 1):
        g.b(s * 1.026, 2.594, floor, 0.113, 2.076, 11 * pitch, BROWN)
        g.b(s * 6.706, 0.779, floor, 0.143, 1.654, 11 * pitch, TRIM)
    for j in range(11):
        z = floor + j * pitch
        g.b(0, 2.733, z + 0.077, 2.046, 1.792, 0.148, STONE)
        g.wall(0, 3.532, z + 0.32, 1.833, pitch - 0.66, 207)
        g.b(0, 1.852, z + 0.223, 2.055, 0.111, 0.87, BROWN)
        g.b(0, 1.863, z + 1.082, 2.072, 0.154, 0.073, SILVER)
        for s in (-1, 1):
            mid = g.at(3.822 * s, 1.582)
            mid.wall(0, 0, z, 5.61, 0.911, BROWN)
            mid.wall(0, 0, z + pitch - 0.376, 5.61, 0.376, TRIM)
            oakfield_window(mid, 0, z + 0.911, 5.61, pitch - 1.287, rng, 5)
            balcony(g, s, z, pitch, rng)
    for s in (-1, 1):
        g.b(3.826 * s, 1.659, top - 0.032, 5.692, 0.218, 0.427, TRIM)
        g.b(10.035 * s, 0.04, top - 0.032, 6.808, 0.209, 0.543, TRIM)
        g.b(6.701 * s, 0.789, top, 0.156, 1.738, 0.436, TRIM)
    g.b(0, 1.918, top, 2.067, 0.237, 0.226, STONE)


def oakfield_return(g, floor, pitch, rng):
    """Long reception windows, slight projection, inset bedrooms and a central riser."""
    for s in (-1, 1):
        g.b(6.2 * s, 0.159, floor, 0.127, 0.492, 11 * pitch + 0.23, TRIM)
        g.b(1.704 * s, 0.39, floor, 0.142, 0.276, 11 * pitch + 0.21, TRIM)
        g.b(12.767 * s, 0.17, floor, 0.209, 0.486, 11 * pitch + 0.53, TRIM)
        g.b(9.51 * s, 0.08, floor + 11 * pitch, 6.773, 0.191, 0.414, TRIM)
        g.b(3.95 * s, 0.419, floor + 11 * pitch, 4.53, 0.19, 0.24, TRIM)
    g.wall(0, 0.516, floor, 3.476, 11 * pitch + 0.239, BROWN)
    for j in range(11):
        z = floor + j * pitch
        g.b(0, 0.416, z + 0.741, 0.723, 0.229, 0.39, SILVER)
        for s in (-1, 1):
            for x, y, w, n in ((9.501, 0, 6.574, 5), (3.942, 0.371, 4.49, 3)):
                part = g.at(s * x, y)
                part.wall(0, 0, z, w, 0.925, BROWN)
                part.wall(0, 0, z + pitch - 0.372, w, 0.372, TRIM)
                oakfield_window(part, 0, z + 0.925, w, pitch - 1.297, rng, n)


def oakfield_entry(g, name, deck):
    """Recess the glazed screen behind a stone canopy and timber return."""
    h = deck - 0.36
    g.b(0, -0.27, h - 0.124, 5.37, 1.57, 0.231, 172)
    g.b(0, -1.052, h + 0.063, 5.434, 0.176, 0.096, SILVER)
    g.b(0, -1.098, h - 0.115, 5.366, 0.064, 0.047, BRASS)
    for x in (-1.45, 0, 1.45):
        g.b(x, -0.54, h - 0.146, 0.186, 0.177, 0.041, LAMP)
    # One wider glazed leaf, a fixed light and a timber panel with an intercom.
    g.wall(0, 0.35, 0.136, 3.695, h - 0.249, 165)
    for x in (-1.81, -0.967, 0.216, 0.94):
        g.b(x, 0.322, 0.137, 0.058, 0.113, h - 0.223, BRASS)
    for z, height in ((0.141, 0.152), (2.112, 0.09), (h - 0.199, 0.091)):
        g.b(-0.431, 0.311, z, 2.743, 0.117, height, BRASS)
    g.b(0.029, 0.178, 0.755, 0.045, 0.052, 0.949, SILVER)
    for z in (0.806, 1.64):
        g.b(0.029, 0.233, z, 0.049, 0.154, 0.055, SILVER)
    for i in range(10):
        g.b(0.986 + i * 0.087, 0.249, 0.129, 0.078, 0.249, h - 0.246, WOOD)
    g.b(1.371, 0.094, 1.077, 0.352, 0.093, 0.62, BRASS)
    g.wall(1.371, 0.036, 1.514, 0.241, 0.096, BLACK)
    for j in range(4):
        for x in (1.303, 1.442):
            g.wall(x, 0.033, 1.15 + 0.076 * j, 0.079, 0.039, 172)
    g.b(0, -0.053, deck - 0.113, 4.752, 0.19, 0.743, BROWN)
    g.sign(name, 0, -0.167, deck + 0.136, 3.157, 0.226, 172, 0.086)
    g.flat(-0.37, -0.128, 0.152, 1.807, 0.798, 181)


def oakfield(f, name, deck, top, rng):
    # The slab at the parking level projects only towards the approach.
    pitch = (top - deck) / 11
    f.b(0.615, 0, 0.041, 24.178, 26.486, deck - 0.342, BROWN)
    f.b(-1.841, 0, deck - 0.329, 29.447, 26.881, 0.329, STONE)
    f.flat(-1.82, 0, deck + 0.012, 29.3, 26.83, 105)
    for s in (-1, 1):
        oakfield_front(f.at(s * 12.804, 0, s * pi / 2), deck, pitch, rng)
        oakfield_return(f.at(0, -s * 13.42, 0 if s > 0 else pi), deck, pitch, rng)
    drive = f.at(-16.564, 0, -pi / 2)
    for s in (-1, 1):
        edge = 11 if s == 1 and f is SOMERSET else 13.39
        mid = (edge + 2.58) / 2
        drive.b(s * mid, 0.079, deck, edge - 2.58, 0.222, 0.807, BROWN)
        drive.b(s * mid, 0.078, deck + 0.806, edge - 2.561, 0.257, 0.11, TRIM)
        # A low return closes the private terrace at the entrance.
        drive.b(s * 2.603, 1.883, deck, 0.188, 3.681, 0.821, BROWN)
        drive.b(s * 2.608, 1.874, deck + 0.815, 0.238, 3.72, 0.071, TRIM)
        if s < 0 or f is not SOMERSET:
            drive.b(s * 6.593, 1.32, deck + 0.016, 2.399, 0.409, 0.439, WOOD)
            for i in range(8):
                drive.wall(
                    s * (5.66 + 0.268 * i),
                    1.277,
                    deck + 0.446,
                    0.263,
                    0.403 + 0.2 * sin(i * 2.7),
                    141,
                )
        drive.b(s * 13.36, 1.869, deck, 0.155, 3.746, 0.793, BROWN)
    for x in (-13.041, -9.68, -6.247, -2.61, 2.61, 6.247, 9.68, 13.041):
        drive.b(x, 0.266, 0.018, 0.272, 0.477, deck - 0.291, STONE)
    for x in (-11.35, -7.941, -4.434, 4.434, 7.941, 11.35):
        drive.wall(x, 4.964, 0.107, 3.311, deck - 0.411, BLACK)
        for j in range(12):
            drive.wall(x, 4.949, 0.216 + 0.145 * j, 3.163, 0.042, IRON)
        drive.b(x, 2.711, deck - 0.4, 1.583, 0.123, 0.086, LAMP)
    for s in (-1, 1):
        drive.b(s * 2.303, 2.01, 0.06, 0.937, 4.036, deck - 0.351, BROWN)
    # Low lobby, inset below the projecting slab and visible at grade.
    oakfield_entry(drive, name, deck)
    drive.flat(0, -1.6, 0.14, 4.71, 5.32, 105)
    for s in (-1, 1):
        drive.b(s * 2.04, -1.748, 0.083, 0.124, 0.119, 0.934, GREEN)
        drive.b(s * 2.04, -1.749, 0.87, 0.129, 0.131, 0.074, TRIM)
    if f is SOMERSET:
        terrace_stairs(drive, deck)
    # Ventilated grille and a service door facing the eastern service lane.
    service = f.at(12.73, 0, pi / 2)
    service.wall(0, -0.042, 0.105, 2.411, 2.399, IRON)
    service.b(0, -0.061, 0.118, 0.064, 0.061, 2.412, BLACK)
    for s in (-1, 1):
        service.b(s * 0.105, -0.13, 0.98, 0.049, 0.086, 0.334, BRASS)
        for x in (3.378, 7.746, 11.061):
            service.wall(s * x, -0.038, 0.452, 2.624, 1.843, BLACK)
            for j in range(12):
                service.b(s * x, -0.064, 0.521 + 0.145 * j, 2.61, 0.132, 0.081, IRON)
            service.b(s * x, -0.076, 2.296, 2.774, 0.182, 0.084, STONE)
    for angle in (0, pi):
        side = f.at(0, 0, angle)
        for x in (-8.5, -4.35, 0, 4.35, 8.5):
            side.wall(x, -13.276, 0.636, 2.951, 1.169, IRON)
            for j in range(8):
                side.wall(x, -13.304, 0.713 + 0.139 * j, 2.854, 0.049, BLACK)
    # Roof follows the notches rather than bridging the open balconies.
    front = [
        (12.804, -13.42),
        (12.804, -6.7),
        (11.225, -6.7),
        (11.225, -0.99),
        (10.9, -0.99),
        (10.9, 0.99),
        (11.225, 0.99),
        (11.225, 6.7),
        (12.804, 6.7),
        (12.804, 13.42),
        (6.2, 13.42),
        (6.2, 13.049),
        (1.705, 13.049),
        (1.705, 12.904),
        (-1.705, 12.904),
        (-1.705, 13.049),
        (-6.2, 13.049),
        (-6.2, 13.42),
    ]
    p = f.outline(front + [(-x, -y) for x, y in front])
    cap(plan(p, top), LEAD, f.k)
    plant_room(f.at(-0.44, 0.041), top - 0.02, 6.384, 9.411, 2.339, BROWN)
    for s in (-1, 1):
        f.b(s * 6.46, 0, top, 0.287, 16.78, 0.124, SILVER)
        f.b(s * 4.786, 0.669 * s, top, 3.576, 0.379, 0.19, SILVER)
        for j in range(3):
            y = s * (5.8 + 1.389 * j)
            f.b(4.916 * s, y, top, 1.98, 1.18, 0.195, STONE)
            f.b(4.916 * s, y, top + 0.191, 1.793, 1.017, 0.065, 188)
            f.b(4.916 * s, y, top + 0.252, 0.08, 1.082, 0.036, IRON)
        for i in range(3):
            f.b(-s * (2.47 - 0.498 * i), s * 5.572, top, 0.278, 0.26, 1.122, IRON)
            f.b(
                -s * (2.47 - 0.498 * i),
                s * 5.572,
                top + 1.122,
                0.397,
                0.387,
                0.105,
                SILVER,
            )


def terrace_stairs(f, deck):
    rise = (deck - 0.088) / 17
    for i in range(17):
        y = -0.29 * i - 0.145
        height = deck - i * rise
        f.b(12.206, y, 0.069, 2.146, 0.29, height - 0.069, STONE)
        f.b(12.204, y - 0.117, height - 0.016, 2.124, 0.056, 0.037, TRIM)
    for x in (11.157, 13.224):
        for i in (0, 4, 8, 12, 16):
            f.b(x, -0.29 * i - 0.145, deck - i * rise, 0.058, 0.061, 0.972, IRON)
        for offset in (0.47, 0.948):
            f.bar(
                (x, 0, deck + offset + 0.082), (x, -4.93, 0.165 + offset), 0.058, IRON
            )


def garden(f, rng, somerset):
    """The common garden meets the drive through a planted edge and a paved walk."""
    f.flat(-11.03, 0, 0.053, 24.39, 42.706, 2)
    f.flat(-16.428, 0, 0.082, 11.492, 31.6, 104)
    f.flat(-10.201, -14.497, 0.088, 20.89, 1.674, 105)
    for s in (-1, 1):
        bed(f, -18.49, s * 6.731, 7.43, rng, pi / 2)
        f.b(-21.881, s * 10.17, 0.041, 0.163, 9.571, 0.133, STONE)
        f.b(-21.855, s * 5.512, 0.103, 0.184, 0.173, 0.776, GREEN)
        f.b(-21.855, s * 5.513, 0.879, 0.336, 0.331, 0.071, LAMP)
        for j in range(6):
            f.flat(-20.481, s * 7.763 + j * 0.074, 0.094, 0.633, 0.027, IRON)
    if somerset:
        f.flat(-33.411, -0.06, 0.051, 22.194, 38.28, 2)
        f.flat(-28.185, 0, 0.128, 21.294, 2.367, 105)
        f.flat(-22.342, -10.819, 0.113, 1.874, 21.655, 105)
        f.flat(-28.88, 3.162, 0.139, 3.176, 1.782, 105)
        bench(f.at(-28.88, 3.162, -0.06))
        bed(f, -30.794, -16.732, 11.752, rng, 0.183)
        bed(f, -34.368, 11.156, 9.126, rng, -0.142)
        for i, (x, y) in enumerate(((-25, 14), (-39, 5), (-41, -16), (-24.8, -13.5))):
            plane(*f.p(x, y, 0)[:2], f.k + i, 1.074)
    else:
        f.flat(-22.211, 0.071, 0.117, 8.742, 2.97, 105)
        f.flat(-12.787, -28.657, 0.055, 25.779, 20.31, 2)
        f.flat(-21.617, -25.277, 0.099, 1.765, 20.918, 105)
        bed(f, -13.53, -17.77, 11.531, rng)
        bed(f, 0.437, -17.77, 9.77, rng)
        for i, (x, y) in enumerate(
            ((-18.61, -25.25), (-10.55, -31.5), (4.423, -19.779))
        ):
            plane(*f.p(x, y, 0)[:2], f.k + i, 1.257)


def run():
    rng = Random(1968)
    for site, shape, name in (
        (PARK, PARK_PLAN, "PARK VIEW HOUSE"),
        (HERNE, HERNE_PLAN, "HERNE HILL HOUSE"),
    ):
        door = hurst(site, shape, name)
        approach(door, rng)
        site.flat(0, -1, 0.061, 27.2, 26.2, 105)
        # Low park wall with a break towards the footpath.
        for x, length in ((-9.41, 10.52), (5.529, 12.61)):
            side = site.at(x, -15.8, -0.082)
            side.b(0, 0, 0.028, length, 0.262, 0.964, BROWN)
            side.b(0, 0, 0.989, length + 0.115, 0.328, 0.097, STONE)
            bed(side, 0, 0.969, length - 1.026, rng)
        site.flat(-2.514, -15.21, 0.084, 2.44, 8.61, 105)
    # Lead the two approach walks into the next existing paths at grade.
    PARK.flat(-2.514, -24.68, 0.083, 2.44, 13.746, 105)
    PARK.flat(-1.492, -18.33, 0.056, 34.99, 11.357, 2)
    HERNE.flat(-3, -25.24, 0.08, 26, 17.63, 2)
    HERNE.flat(-2.514, -26, 0.085, 2.43, 15.2, 105)
    HERNE.flat(6.82, -32.7, 0.086, 20.5, 2.681, 105)
    HERNE.flat(15.97, -35.94, 0.087, 2.236, 7.113, 105)
    HERNE.flat(-3.21, -34.22, 0.059, 24.72, 3.001, 2)
    HERNE.flat(-9.81, -29.58, 0.136, 3.647, 1.16, 105)
    bench(HERNE.at(-9.81, -29.58, pi))
    plane(*HERNE.p(-12.63, -24.733, 0)[:2], HERNE.k + 26, 0.88)
    plane(*HERNE.p(6.18, -23.732, 0)[:2], HERNE.k + 27, 0.973)
    oakfield(BURGHLEY, "BURGHLEY HOUSE", 3.1, 35.02, rng)
    oakfield(SOMERSET, "SOMERSET HOUSE", 3.02, 33.32, rng)
    garden(BURGHLEY, rng, False)
    garden(SOMERSET, rng, True)
