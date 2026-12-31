"""Holland Park. Low café on the Dutch Garden side of the arcaded causeway."""

from itertools import pairwise
from math import atan2, cos, dist, pi, radians, sin

from fulham import Frame
from mesh import cap, ring, shell
from shrubs import shrub

EXCLUDE = {187814232, 187814233}
SITE = Frame(-8261.41, -856.58, radians(21.44), 56672)
CAMERAS = [
    SITE.view(
        "Holland Park café terrace", (16.4, -19.12, 1.87), (27.91, -28.5, 1.72), 45
    ),
    SITE.view("The café arcade", (12.04, -44.74, 1.82), (14.137, -40.45, 1.49), 52),
    SITE.view("The arcaded causeway", (21.17, -1.22, 26.21), (21, -31, 1.27), 48),
]

BRICK, STOCK, RED, SOOT = 196, 197, 199, 200
GLASS, BLACK, LINEN, SLATE, IRON, QUIET = 201, 202, 203, 204, 205, 207
CEDAR, BOARD, DARK, GREY, STEEL, RIM = 208, 186, 180, 173, 176, 227
GREEN, EMERALD, LAMP = 183, 218, 214


def axis(a, b, key=0):
    return SITE.at(*a, atan2(b[1] - a[1], b[0] - a[0]), key), dist(a, b)


def turned(f, x, y, levels, m, n=10):
    rows = [ring(*f.p(x, y, z), r, n) for z, r in levels]
    for p, q in pairwise(rows):
        shell(p, q, m, f.k)
    cap([rows[-1]], m, f.k)


def terrace_door(f, w, paint):
    f.wall(0, 0.112, 0.06, w, 2.66, BLACK)
    for s in (-1, 1):
        x = s * w * 0.238
        f.wall(x, 0.086, 0.22, w * 0.446, 2.07, GLASS)
        for u in (0.028, w * 0.47):
            f.b(s * u, 0.028, 0.068, 0.054, 0.113, 2.28, paint)
        for z in (0.133, 0.814, 2.201):
            f.b(x, 0.027, z, w * 0.455, 0.086, 0.102, paint)
        f.b(s * 0.128, -0.073, 0.91, 0.032, 0.044, 0.382, RIM)
        for z in (0.939, 1.262):
            f.b(s * 0.128, -0.033, z, 0.039, 0.077, 0.031, RIM)
    f.wall(0, 0.074, 2.311, w * 0.96, 0.337, QUIET)
    f.b(0, 0.026, 2.643, w, 0.079, 0.071, paint)


def arch(f, r, depth, kind):
    base = 1.58
    if kind == "pass":
        f.b(0, depth / 2, 2.975, 2 * r, depth, 0.678, SOOT)
        for y in (-0.042, depth + 0.042):
            f.b(0, y, 2.963, 2 * r + 0.239, 0.118, 0.207, DARK)
    else:

        def point(i, y, t=0):
            a = pi * i / 19
            return ((r + t) * cos(a), y, base + (min(1.117, r) + t) * sin(a))

        for i in range(19):
            a, b = point(i, 0), point(i + 1, 0)
            u, v = point(i, depth), point(i + 1, depth)
            f.plate(a, b, v, u, SOOT if i % 5 else STOCK)
            for p, q, s in ((a, b, -1), (u, v, 1)):
                f.plate(p, q, (q[0], q[1], 3.653), (p[0], p[1], 3.653), SOOT)
                y = p[1] + s * 0.021
                f.plate(
                    point(i, y),
                    point(i + 1, y),
                    point(i + 1, y, 0.176),
                    point(i, y, 0.176),
                    (STOCK, BRICK, STOCK, SOOT, STOCK)[i % 5],
                )
        if kind == "lattice":
            y = depth - 0.16
            f.wall(0, y, 0.038, 2 * r, 2.67, STOCK)
            f.wall(0, y - 0.011, 0.124, 2 * r - 0.056, 1.893, LINEN)
            for s in (-1, 1):
                for j in range(-4, 5):
                    # The back wall has diagonal, crossed treillage.
                    x = j * 0.401
                    left, right = max(-r + 0.028, x - 0.923), min(r - 0.028, x + 0.923)
                    if right - left < 0.06:
                        continue
                    f.bar(
                        (left, y - 0.042, 1.064 + s * (left - x)),
                        (right, y - 0.042, 1.064 + s * (right - x)),
                        0.024,
                        DARK,
                    )
            if f.k % 2 == 0:
                for sign in (-1, 1):
                    seat(f.at(0.41 * sign, depth - 0.691, pi + 0.08 * sign), 0.075)
            else:
                planter(f.at(0.185, 0.612), 0.074)
        if kind == "counter":
            terrace_door(f.at(0, depth - 0.172), 2 * r, GREEN)
            for s in (-1, 1):
                f.b(s * (r - 0.157), depth - 0.221, 0.039, 0.303, 0.112, 2.036, GREEN)
                f.wall(s * (r - 0.157), depth - 0.283, 1.034, 0.203, 0.352, LINEN)
                for j in range(6):
                    f.wall(
                        s * (r - 0.157),
                        depth - 0.291,
                        1.12 + 0.035 * j,
                        0.126,
                        0.011,
                        SOOT,
                    )
        if kind == "niche":
            f.wall(0, depth - 0.057, 0.025, 2 * r, 2.78, STOCK)
            f.wall(0, depth - 0.072, 0.424, 2 * r - 0.09, 1.49, GREY)
            f.wall(0, depth - 0.087, 0.488, 2 * r - 0.235, 1.339, 181)
        if kind == "service":
            f.wall(0, depth - 0.063, 0.02, 2 * r, 2.82, SOOT)
        if kind in ("counter", "service", "niche", "lattice"):
            f.flat(0, depth / 2, 0.072, 2 * r, depth, GREY)
            if kind == "counter":
                for x in (-0.286, 0.286):
                    f.b(x, depth - 0.437, 2.196, 0.021, 0.024, 0.343, IRON)
                    turned(
                        f,
                        x,
                        depth - 0.437,
                        [(2.167, 0.144), (2.204, 0.151), (2.29, 0.045)],
                        LINEN,
                        10,
                    )
                    turned(
                        f, x, depth - 0.437, [(2.145, 0.089), (2.169, 0.102)], LAMP, 10
                    )
                planter(f.at(-r + 0.385, 0.538), 0.074)
                if f.k % 3 == 0:
                    planter(f.at(r - 0.38, 0.687), 0.074)

    for s in (-1, 1):
        f.b(s * (r + 0.155), depth / 2, -0.038, 0.31, depth, 3.691, SOOT)
        f.b(s * (r + 0.151), depth / 2, 0.012, 0.309, depth + 0.045, 0.178, STOCK)


def arcade(a, b, depth, layout, reverse=False):
    # Front, soffit and rear are separate surfaces. Path bays have flat
    # lintels to preserve clear width at head height on the level ground.
    f, length = axis(a, b)
    if reverse:
        f = f.at(length, depth, pi)
        starts = [0] + [u for u, k in layout[:-1]]
        layout = [(length - u, kind) for u, (_, kind) in zip(starts, layout)][::-1]
    left = 0
    for j, (end, kind) in enumerate(layout):
        w = end - left
        arch(f.at(left + w / 2, 0, index=j), w / 2 - 0.31, depth, kind)
        left += w
    assert abs(left - length) < 0.01
    f.b(length / 2, depth / 2, 3.655, length, depth, 0.112, BRICK)
    f.b(length / 2, depth / 2, 3.766, length + 0.018, depth + 0.148, 0.115, GREY)
    f.flat(length / 2, depth / 2, 3.887, length - 0.157, depth - 0.14, SLATE)
    for s in (-1, 1):
        y = 0 if s < 0 else depth
        f.b(length / 2, y, 3.239, length, 0.123, 0.059, RED)
        f.b(length / 2, y, 3.543, length, 0.132, 0.073, STOCK)
        n = round(length / 0.387)
        for j in range(n):
            u = (j + 0.5) * length / n
            for t in (-1, 1):
                f.bar(
                    (u + t * length / n / 2, y + s * 0.04, 3.322),
                    (u, y + s * 0.04, 3.477),
                    0.078,
                    BRICK,
                )
        # Iron straps descending from the brick fretwork.
        count = round(length / 2.67)
        for i in range(count + 1):
            x = 0.099 + i * (length - 0.198) / count
            f.b(x, y, 3.852, 0.044, 0.047, 0.452, IRON)
            if i > 0 and i < count:
                f.b(x, y + s * 0.062, 2.834, 0.035, 0.052, 0.794, IRON)
                f.b(x, y + s * 0.095, 2.839, 0.117, 0.032, 0.054, IRON)
        for z in (3.973, 4.286):
            f.b(length / 2, y, z, length, 0.049, 0.041, IRON)


def regular(a, b, d, count, kind):
    length = dist(a, b)
    arcade(
        a,
        b,
        d,
        [
            (
                (j + 1) * length / count,
                "lattice" if kind == "counter" and j % 3 else kind,
            )
            for j in range(count)
        ],
    )


def causeway():
    # Runs turn first behind the ice house and again at the café.
    a = (-54.735, -57.504)
    b = (-6.57, -57.504)
    n = dist(a, b)
    layout = [(3.427, "pass")]
    layout.extend((3.427 + (24.971 - 3.427) * (j + 1) / 8, "niche") for j in range(8))
    layout.append((28.672, "pass"))
    layout.extend((28.672 + (n - 28.672) * (j + 1) / 7, "niche") for j in range(7))
    arcade(a, b, 2.566, layout, True)
    a = (-2.19, -57.35)
    b = (2.19, -41.35)
    n = dist(a, b)
    arcade(
        a,
        b,
        3.615,
        [
            (2.819, "service"),
            (5.586, "service"),
            (8.612, "service"),
            (13.767, "pass"),
            (n, "through"),
        ],
    )
    # Brick return forms the triangular knuckle against the stable yard.
    regular((-6.597, -57.48), (-2.17, -57.48), 2.411, 2, "service")
    regular((1.55, -41.54), (6.669, -41.225), 3.39, 2, "through")
    regular((6.669, -41.225), (10.91, -40.984), 3.393, 1, "pass")
    regular((10.91, -40.984), (18.951, -40.477), 2.344, 3, "counter")
    regular((18.951, -40.477), (33.58, -39.613), 2.133, 5, "counter")
    regular((33.264, -39.69), (46.616, -27.403), 2.419, 7, "counter")
    regular((46.51, -27.476), (52.052, -20.113), 2.897, 3, "through")
    regular((51.326, -20.929), (55.889, -20.944), 1.913, 2, "through")
    regular((56.21, -19.24), (56.356, -13.947), 3.594, 2, "through")


def cedar(f, w):
    f.wall(w / 2, 0, -0.032, w, 3.636, DARK)
    for k in range(21):
        z = 0.037 + k * 0.169
        f.b(w / 2, -0.014, z, w, 0.077, 0.162, BOARD if k % 5 in (0, 3) else CEDAR)
    f.b(w / 2, -0.025, 3.569, w + 0.044, 0.157, 0.105, STEEL)
    for x in (0.066, w - 0.066):
        f.b(x, -0.104, -0.01, 0.084, 0.103, 3.592, GREY)
    f.b(w / 2, -0.05, 3.88, w, 0.04, 0.044, RIM)
    for i in range(5):
        f.b(0.04 + (w - 0.08) * i / 4, -0.052, 3.644, 0.041, 0.046, 0.245, RIM)


def glazing(a, b, n, door):
    f, w = axis(a, b)
    step = w / n
    f.b(w / 2, 0, -0.024, w, 0.248, 0.149, GREY)
    for j in range(n):
        g = f.at((j + 0.5) * step, 0, index=1 + j)
        if j == door:
            terrace_door(g, step, BLACK)
        else:
            g.wall(0, 0.122, 0.12, step, 2.574, GLASS if j % 3 != 0 else QUIET)
            for z in (0.123, 0.263, 2.275):
                g.b(0, 0.06, z, step, 0.104, 0.055, DARK if z > 0.15 else BLACK)
            if j % 3 == 1:
                g.b(0, 0.054, 2.4, 0.017, 0.016, 0.252, BLACK)
                turned(
                    g,
                    0,
                    0.027,
                    [(2.339, 0.112), (2.389, 0.127), (2.462, 0.035)],
                    LINEN,
                    12,
                )
                turned(g, 0, 0.027, [(2.313, 0.081), (2.341, 0.095)], LAMP, 12)
        for z, h in [(2.69, 0.185), (2.872, 0.245), (3.116, 0.071)]:
            g.b(0, 0.099, z, step, 0.213, h, BLACK if z > 2.8 else CEDAR)
    for i in range(n + 1):
        x = i * step
        f.b(x, 0.025, 0.093, 0.088, 0.2, 2.61, BLACK)
        f.b(x, -0.083, 0.183, 0.061, 0.059, 2.542, CEDAR)
    # Under the deep lip, retain separate cedar lining and folded metal.
    for z, d, h, m in [
        (2.907, 0.794, 0.032, BOARD),
        (2.942, 0.841, 0.163, SLATE),
        (3.105, 0.908, 0.096, RIM),
    ]:
        f.b(w / 2, -0.247, z, w + 0.095, d, h, m)
    for j in range(n):
        f.b((j + 0.5) * step, -0.275, 2.892, 0.233, 0.075, 0.024, LAMP)


def roof(p):
    cap([[SITE.p(x, y, 3.183) for x, y in p]], STEEL, SITE.k)
    shell(
        [SITE.p(x, y, 3.115) for x, y in p],
        [SITE.p(x, y, 3.183) for x, y in p],
        SLATE,
        SITE.k,
    )


def pavilion():
    a, b, c, d, e, h = (
        (18.96, -31.316),
        (18.943, -38.18),
        (32.61, -37.455),
        (42.872, -27.522),
        (37.327, -22.356),
        (28.484, -31.461),
    )
    # Clockwise from west. The fronts turn into the garden.
    f, w = axis(a, b)
    cedar(f, w)
    f.b(w / 2, -0.098, 1.895, 4.258, 0.131, 0.517, DARK)
    for j in range(5):
        f.wall(w / 2 + (j - 2) * 0.827, -0.172, 1.928, 0.786, 0.437, QUIET)
    g = (22.256, -31.366)
    f, w = axis(g, a)
    cedar(f, w)
    f, w = axis(b, (22.269, -38.036))
    cedar(f, w)
    glazing(h, g, 5, 1)
    glazing(e, h, 9, 4)
    glazing(d, e, 5, 2)
    roof([g, (22.269, -38.036), c, d, e, h])

    cap([[SITE.p(x, y, 3.585) for x, y in (a, b, (22.269, -38.036), g)]], SLATE, SITE.k)
    f, w = axis(g, (22.269, -38.036))
    f.wall(w / 2, 0, 3.15, w, 0.482, CEDAR)
    for j in range(17):
        t = j / 17
        SITE.bar(
            (22.433 + t * 6, -31.408, 3.194),
            (22.441 + t * 10.084, -37.981 + 0.526 * t, 3.194),
            0.037,
            RIM,
        )
    for j in range(23):
        t = j / 22
        SITE.bar(
            (28.555 + t * 8.698, -31.47 + t * 9.027, 3.194),
            (32.749 + t * 9.994, -37.414 + t * 9.907, 3.194),
            0.037,
            RIM,
        )
    for a, b in [
        ((28.489, -31.467), (32.622, -37.433)),
        ((18.951, -38.207), (32.65, -37.458)),
        ((32.65, -37.458), (42.877, -27.49)),
    ]:
        SITE.bar((*a, 3.198), (*b, 3.198), 0.108, SLATE)


def umbrella(f, z):
    # Scalloped canvas valance, dark green piping and timber ribs.
    turned(f, 0, 0, [(z, 0.301), (z + 0.055, 0.258), (z + 0.079, 0.102)], SLATE)
    f.b(0, 0, z, 0.064, 0.064, 2.953, DARK)
    turned(f, 0, 0, [(z + 2.84, 0.098), (z + 2.966, 0.067), (z + 3.041, 0.018)], CEDAR)
    for i in range(8):
        g = f.at(0, 0, i * pi / 4)
        edge = 1.396
        h = edge * (2**0.5 - 1)
        g.plate(
            (-0.014, 0.036, z + 2.929),
            (0.014, 0.036, z + 2.929),
            (h, edge, z + 2.447),
            (-h, edge, z + 2.447),
            LINEN,
        )
        g.bar((0, 0, z + 2.888), (h, edge, z + 2.417), 0.032, CEDAR)
        g.bar((0, 0, z + 2.067), (0.261, 0.633, z + 2.672), 0.038, DARK)
        for j in range(16):

            def hem(k, h=h, edge=edge):
                return (
                    h * (k / 8 - 1),
                    edge,
                    z + 2.432 - 0.185 * abs(sin(pi * k / 4)) ** 0.71,
                )

            a, b = hem(j), hem(j + 1)
            g.plate((a[0], edge, z + 2.449), (b[0], edge, z + 2.449), b, a, LINEN)
            g.plate(
                a,
                b,
                (b[0], edge + 0.006, b[2] - 0.021),
                (a[0], edge + 0.006, a[2] - 0.021),
                GREEN,
            )


def seat(g, z):
    for s in [-1, 1]:
        x = 0.192 * s
        g.bar((x, -0.228, z), (x, -0.169, z + 0.438), 0.041, DARK)
        g.bar((x, 0.188, z), (x, 0.247, z + 0.886), 0.043, DARK)
        g.bar((x, -0.169, z + 0.42), (x, 0.228, z + 0.422), 0.042, DARK)
    for j in range(5):
        g.b(0, 0.016 + j * 0.082 - 0.16, z + 0.441, 0.443, 0.07, 0.032, BOARD)
    for j in range(4):
        g.b(0, 0.214 + 0.006 * j, z + 0.613 + 0.072 * j, 0.41, 0.034, 0.057, CEDAR)


def table(f, shade=False):
    z = 0.111
    if shade:
        umbrella(f, z)
    else:
        turned(
            f,
            0,
            0,
            [(z, 0.306), (z + 0.028, 0.31), (z + 0.091, 0.061), (z + 0.732, 0.038)],
            IRON,
        )
    turned(f, 0, 0, [(z + 0.715, 0.437), (z + 0.775, 0.451)], LINEN, 18)
    for a in (0.182, 3.272, 1.793):
        g = f.at(0, 0, a)
        seat(g.at(0, 0.718), z)
    turned(f, 0.167, 0.213, [(z + 0.777, 0.047), (z + 0.915, 0.052)], EMERALD, 7)
    for j in range(3):
        f.bar(
            (0.167, 0.213, z + 0.91),
            (0.147 + 0.034 * j, 0.19 + j * 0.032, z + 1.071 - 0.017 * j),
            0.016,
            GREEN,
        )


def planter(g, z=0.111):
    turned(
        g,
        0,
        0,
        [
            (z, 0.227),
            (z + 0.071, 0.236),
            (z + 0.436, 0.309),
            (z + 0.46, 0.342),
            (z + 0.539, 0.342),
            (z + 0.563, 0.316),
        ],
        BRICK,
        14,
    )
    turned(g, 0, 0, [(z + 0.565, 0.28), (z + 0.58, 0.283)], DARK)
    for j in range(4):
        a = j * 2.389
        shrub(
            g,
            0.104 * cos(a),
            0.104 * sin(a),
            z + 0.57,
            0.743,
            0.793,
            0.682 + 0.3 * cos(a),
        )


def terrace():
    # Paving is clipped to the two glazed fronts, with a gap beside the
    # west return for a loose border between the walk and service wing.
    pts = [
        (17.4, -30.978),
        (20.399, -31.199),
        (28.418, -31.296),
        (36.324, -23.09),
        (33.96, -21.19),
        (19.09, -21.19),
        (17.4, -22.42),
    ]
    cap([[SITE.p(*p, 0.101) for p in pts]], GREY, SITE.k)
    shell(
        [SITE.p(*p, 0.027) for p in pts], [SITE.p(*p, 0.101) for p in pts], GREY, SITE.k
    )
    for j in range(20):
        lo = -30.89 if j < 14 else -30.89 + 0.836 * (j - 13)
        x = 17.493 + j * 0.829
        for y in (-30.89 + i * 1.023 for i in range(9)):
            if y < lo or y > -22.25 and j <= 1:
                continue
            SITE.flat(
                x + 0.411,
                y + 0.512,
                0.109,
                0.809,
                1.006,
                175 if (j + round(y)) % 8 else 176,
            )
    # Estimated continuation to the path. Set the top a fraction below
    # the mapped diagonal so its asphalt edge cuts the end flags cleanly.
    SITE.flat(24.44, -19.32, 0.103, 2.79, 4.04, GREY)
    for i in range(3):
        for j in range(5):
            SITE.flat(
                23.51 + 0.93 * i,
                -20.93 + 0.806 * j,
                0.1085,
                0.919,
                0.795,
                175 if i != j else 176,
            )
    # Low coping and steel mesh along the north edge leave a central opening.
    for x, w in [(21.015, 3.716), (29.946, 7.873)]:
        SITE.b(x, -21.192, 0.041, w, 0.242, 0.225, SOOT)
        SITE.b(x, -21.193, 0.267, w + 0.018, 0.292, 0.082, GREY)
        for z in (0.438, 1.141):
            SITE.b(x, -21.19, z, w, 0.055, 0.047, SLATE)
        for j in range(round(w / 0.152) + 1):
            u = x + w * (j / round(w / 0.152) - 0.5)
            d = 0.052 if j % 7 == 0 else 0.024
            SITE.b(u, -21.19, 0.349, d, d, 0.793, IRON)
    for j, (x, y) in enumerate(
        [
            (20.169, -23.24),
            (28.74, -24.113),
            (24.53, -27.617),
            (19.771, -27.552),
            (32.919, -23.059),
            (22.798, -24.029),
            (28.236, -27.893),
        ]
    ):
        table(SITE.at(x, y, j * 1.97), j < 3)
    for i, (x, y) in enumerate(
        [
            (18.471, -27.52),
            (18.815, -25.79),
            (21.895, -22.163),
            (30.667, -21.975),
            (33.767, -21.889),
            (22.26, -29.877),
            (27.501, -29.935),
        ]
    ):
        planter(SITE.at(x, y, index=i))
    for j in range(11):
        x = 17.88 - 0.757 * (j % 4)
        y = -30.95 - 0.57 * j
        if x < 17.4 and y < -32.2:
            x += 0.24
        shrub(SITE, x, y, 0.058, 1.609, 1.886, 1.39 + 0.44 * sin(j))
    for j in range(17):
        x = 32.804 - 0.818 * j
        if 22.54 < x < 26.48:
            continue
        shrub(
            SITE,
            x,
            -20.514 + 0.42 * sin(j),
            0.059,
            1.468,
            1.237,
            0.719 + 0.158 * sin(j),
        )


def run():
    causeway()
    pavilion()
    terrace()
