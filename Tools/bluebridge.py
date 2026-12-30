"""The listed Blue Bridge in St James’s Park. Dimensions follow Historic England 1492792."""

from math import cos, hypot, pi, sin, tau

from mesh import loft, tri
from wren import ASH, BRONZE, GILT, SHADE, TRIM

HALF = 21.35
PIER = 10.65
EDGE_Y = 2.05
RAIL_X = 21.0
BLUE = 87
GLAZED = 120
GLOW = 123


def top(x):
    a = abs(x)
    if a <= HALF:
        return 2.25 - 2.01 * (a / HALF) ** 2
    return 0.24 - 0.111 * (a - HALF)


def rib_depth(x):
    a = abs(x)
    if a <= PIER:
        return 0.48 + 0.52 * (a / PIER) ** 2.2
    t = min(1, (a - PIER) / (HALF - PIER))
    return 0.5 + 0.5 * (1 - t) ** 2


def stations(n):
    knots = (-HALF, -PIER, 0, PIER, HALF)
    xs = [a + (b - a) * i / n for a, b in zip(knots, knots[1:]) for i in range(n)]
    return xs + [HALF]


def sweep(f, xs, section, m):
    rows = []
    for x in xs:
        z = top(x)
        rows.append([f.p(x, y, z + dz) for y, dz in section(x)])
    loft(rows, m, f.key)


def mirrored(points, side):
    if side > 0:
        return points
    return [(-y, z) for y, z in reversed(points)]


def ribbon(f, points, h, t, m):
    rows = []
    last = len(points) - 1
    for i, (r, z) in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(last, i + 1)]
        u, v = b[0] - a[0], b[1] - a[1]
        l = hypot(u, v)
        nx, nz = h * v / l, -h * u / l
        rows.append(
            [
                f.p(r - nx, -t, z - nz),
                f.p(r + nx, -t, z + nz),
                f.p(r + nx, t, z + nz),
                f.p(r - nx, t, z - nz),
            ]
        )
    loft(rows, m, f.key)


def structure(f):
    xs = stations(12)
    slab = [(-2.05, -0.2), (0, -0.4), (2.05, -0.2), (2.05, -0.015), (0, -0.015), (-2.05, -0.015)]
    sweep(f, xs, lambda x: slab, ASH)
    for side in (-1, 1):

        def rib(x, side=side):
            d = -rib_depth(x)
            return mirrored(
                [
                    (0.81, d),
                    (1.49, d),
                    (1.55, d + 0.06),
                    (1.55, -0.21),
                    (0.75, -0.21),
                    (0.75, d + 0.06),
                ],
                side,
            )

        sweep(f, xs, rib, ASH)
        kerb = mirrored(
            [
                (1.96, -0.10),
                (2.10, -0.17),
                (2.10, -0.07),
                (2.15, -0.04),
                (2.15, 0.015),
                (2.11, 0.045),
                (1.97, 0.045),
                (1.95, 0.01),
            ],
            side,
        )
        sweep(f, xs, lambda x, k=kerb: k, TRIM)
    for a, b in zip(xs, xs[1:]):
        za, zb = top(a) - 0.008, top(b) - 0.008
        f.face((a, -1.96, za), (b, -1.96, zb), (b, 1.96, zb), (a, 1.96, za), SHADE)


def boat(f, x, y, z, hx, hy):
    c, e = min(0.16, hy * 0.4), hx * 0.45
    plan = [
        (hx, c - hy),
        (hx, hy - c),
        (e, hy),
        (-e, hy),
        (-hx, hy - c),
        (-hx, c - hy),
        (-e, -hy),
        (e, -hy),
    ]
    return [f.p(x + u, y + v, z) for u, v in plan]


def supports(f):
    for s in (-1, 1):
        x = s * PIER
        base = ((-1.2, 0.46, 1.85), (0.06, 0.42, 1.80), (0.11, 0.38, 1.76), (0.16, 0.24, 1.62))
        loft([boat(f, x, 0, z, a, b) for z, a, b in base], TRIM, f.key)
        shaft = ((0.10, 0.20, 0.36), (0.40, 0.16, 0.34), (0.62, 0.19, 0.35), (0.87, 0.31, 0.36))
        for y in (-1.15, 1.15):
            loft([boat(f, x, y, z, a, b) for z, a, b in shaft], ASH, f.key)
        f.block(x, 0, 0.98, 0.3, 1.7, 0.5, ASH)
        f.block(s * 21.325, 0, -1.2, 0.85, 5.2, 1.37, ASH)
        rows = []
        for px in sorted((s * HALF, s * (HALF + 2))):
            z = top(px) - 0.015
            rows.append([f.p(px, -2.05, -0.3), f.p(px, 2.05, -0.3), f.p(px, 2.05, z), f.p(px, -2.05, z)])
        loft(rows, ASH, f.key)


def slab_face(f, a, b, c, d, m):
    f.face((a, c, top(a)), (b, c, top(b)), (b, d, top(b)), (a, d, top(a)), m)


def paving(f):
    g, n = 0.006, 40
    pitch, width = 2 * HALF / n, 3.14 / 3
    h, w = pitch / 2, width / 2
    for i in range(n):
        x = -HALF + (i + 0.5) * pitch
        a, b = x - h + g, x + h - g
        for s in (-1, 1):
            c, d = sorted((s * (1.57 + g), s * 1.945))
            slab_face(f, a, b, c, d, TRIM)
        for j in range(3):
            y = (j - 1) * width
            if (i + j) % 2:
                slab_face(f, a, x - g, y - w + g, y + w - g, ASH)
                slab_face(f, x + g, b, y - w + g, y + w - g, ASH)
                continue
            u, v = h - 0.014, w - 0.014
            f.face((x - u, y, top(x - u)), (x, y - v, top(x)), (x + u, y, top(x + u)), (x, y + v, top(x)), TRIM)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    p, q = x + sx * (h - g), x + sx * 0.014
                    r, t = y + sy * (w - g), y + sy * 0.014
                    points = [f.p(p, r, top(p)), f.p(q, r, top(q)), f.p(p, t, top(p))]
                    if sx * sy < 0:
                        points.reverse()
                    tri(*points, ASH, f.key)
    for s in (-1, 1):
        a, b = sorted((s * HALF, s * (HALF + 2)))
        za, zb = top(a) - 0.008, top(b) - 0.008
        f.face((a, -2.05, za), (b, -2.05, zb), (b, 2.05, zb), (a, 2.05, za), SHADE)
        for i in range(3):
            a, b = sorted((s * (HALF + i * 2 / 3 + g), s * (HALF + (i + 1) * 2 / 3 - g)))
            cuts = (-2.05, -1.025, 0, 1.025, 2.05) if i % 2 else (-2.05, -1.54, -0.51, 0.51, 1.54, 2.05)
            for c, d in zip(cuts, cuts[1:]):
                slab_face(f, a, b, c + g, d - g, TRIM if i == 0 else ASH)


def railings(f):
    reach = RAIL_X + 0.05
    xs = [-reach + 2 * reach * i / 30 for i in range(31)]
    pitch = 2 * RAIL_X / 20
    for s in (-1, 1):
        y = s * EDGE_Y
        for z, w, h in ((0.13, 0.019, 0.014), (0.88, 0.017, 0.012), (1.022, 0.026, 0.012)):
            bar = [(y - w, z - h), (y + w, z - h), (y + w, z + h), (y - w, z + h)]
            sweep(f, xs, lambda x, q=bar: q, BLUE)
        grip = [
            (y + 0.040 * cos(tau * (i + 0.5) / 8), 1.058 + 0.026 * sin(tau * (i + 0.5) / 8)) for i in range(8)
        ]
        sweep(f, xs, lambda x, q=grip: q, BRONZE)
        for i in range(21):
            x = -RAIL_X + i * pitch
            z = top(x)
            f.block(x, y, z + 0.03, 0.13, 0.11, 0.035, BLUE)
            f.block(x, y, z + 0.06, 0.048, 0.048, 0.965, BLUE)
            f.block(x, y, z + 0.86, 0.07, 0.066, 0.04, BLUE)
            if i == 20:
                break
            for k in range(1, 14):
                u = x + pitch * k / 14
                v = top(u)
                f.block(u, y, v + 0.12, 0.016, 0.016, 0.895, BLUE)
                if k in (1, 7, 13):
                    f.block(u, y, v + 0.49, 0.034, 0.034, 0.034, BLUE)


def scroll(f, z, scale, flip):
    points = [(0.045 * scale, z - flip * 0.35 * scale)]
    for i in range(12):
        t = i / 11
        a = -0.9 + 2.7 * pi * t
        r = 0.13 - 0.105 * t
        points.append((scale * (0.22 + r * cos(a)), z + flip * scale * r * sin(a)))
    ribbon(f, points, 0.010, 0.012, BLUE)
    f.ball(0.22 * scale, 0, z, 0.025, 0.022, 0.025, GILT, 6, 3)


def lamp(f, x, y):
    g = f.child(x, y, 0, 0.17)
    q = 2**0.5
    plinth = (
        (-0.03, 0.27),
        (0.15, 0.27),
        (0.18, 0.235),
        (0.58, 0.235),
        (0.61, 0.26),
        (0.67, 0.27),
        (0.70, 0.25),
        (0.73, 0.15),
    )
    g.lathe(0, 0, [(z, r * q) for z, r in plinth], ASH, 4, pi / 4)
    g.lathe(
        0,
        0,
        [
            (0.71, 0.15),
            (0.76, 0.15),
            (0.79, 0.115),
            (0.87, 0.12),
            (0.97, 0.085),
            (1.02, 0.095),
            (1.05, 0.065),
            (1.30, 0.05),
            (2.35, 0.036),
            (2.38, 0.06),
            (2.42, 0.06),
            (2.45, 0.035),
            (2.72, 0.035),
            (2.76, 0.07),
            (2.80, 0.08),
            (2.83, 0.045),
            (2.89, 0.05),
        ],
        BLUE,
        10,
    )
    for i in range(4):
        arm = g.child(0, 0, pi / 4 + i * pi / 2)
        scroll(arm, 0.90, 0.7, -1)
        scroll(arm, 2.72, 0.8, 1)
    g.lathe(0, 0, [(2.88, 0.05), (2.95, 0.085), (3.08, 0.10), (3.20, 0.075), (3.26, 0.03)], GLOW, 10)
    cage = [(0.045, 2.865), (0.13, 2.92), (0.175, 3.03), (0.17, 3.16), (0.155, 3.28), (0.19, 3.365)]

    def at(r, i, z):
        a = tau * i / 6
        return r * cos(a), r * sin(a), z

    for i in range(6):
        ribbon(g.child(0, 0, tau * i / 6), cage, 0.009, 0.008, BLUE)
        g.face(at(0.045, i, 2.88), at(0.045, i + 1, 2.88), at(0.125, i + 1, 2.925), at(0.125, i, 2.925), GLAZED)
        g.face(at(0.125, i, 2.925), at(0.125, i + 1, 2.925), at(0.17, i + 1, 3.03), at(0.17, i, 3.03), GLAZED)
        tri(g.p(*at(0.17, i, 3.03)), g.p(*at(0.17, i + 1, 3.03)), g.p(*at(0.165, i + 0.5, 3.20)), GLAZED, g.key)
        g.limb(at(0.075, i, 3.62), at(0.095, i, 3.70), 0.016, 0.004, GILT, 4)
    g.lathe(
        0,
        0,
        [
            (3.35, 0.195),
            (3.38, 0.205),
            (3.42, 0.15),
            (3.50, 0.11),
            (3.54, 0.05),
            (3.57, 0.05),
        ],
        BLUE,
        12,
    )
    g.lathe(0, 0, [(3.56, 0.06), (3.59, 0.078), (3.63, 0.082)], GILT, 12)
    g.ball(0, 0, 3.67, 0.045, 0.045, 0.05, GILT, 8, 4)
    g.limb((0, 0, 3.70), (0, 0, 3.81), 0.014, 0.003, GILT, 5)


def blue(f):
    structure(f)
    supports(f)
    paving(f)
    railings(f)
    for x in (-HALF, HALF):
        for y in (-2.25, 2.25):
            lamp(f, x, y)
