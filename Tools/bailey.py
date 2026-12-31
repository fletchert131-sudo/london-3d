"""Old Bailey, EC4. Local north follows the long side of the court.

The 1907 block, its bow on Newgate Street and the south wing share a site.
OSM way 19248252 and entrance nodes 9197584901–03 © OpenStreetMap contributors.
The arch over Warwick Passage is open through to Warwick Square.
"""

from itertools import pairwise
from math import atan, atan2, cos, hypot, pi, sin, sqrt, tau

import mesh
from bank_forms import Frame as Cast
from fulham import Frame

SITE = Frame(-1183.20, 608.70, -atan(0.188), 60650)
WEST = SITE.at(-36.02, 32.50, -pi / 2, 1)
DOME = SITE.at(-27.46, 32.50, -pi / 2, 4)
SOUTH = SITE.at(-36.08, 0, -pi / 2, 7)
STONE, LIGHT, RUST, ROOM, DARK, BRONZE, GREEN, IRON = (
    161,
    162,
    163,
    164,
    165,
    166,
    169,
    170,
)
GOLD, BLACK, COPPER, PALE, BLUE, LEAD, GLASS, LAMP = (
    177,
    178,
    181,
    182,
    185,
    190,
    191,
    193,
)

CAMERAS = [
    SITE.view("Old Bailey and Newgate Street", (-56, 80, 1.94), (-29, 36, 13), 57),
    SITE.view("Central Criminal Court", (-57, 34, 3.8), (-36, 32.5, 10.8), 57),
    SITE.view("Royal entrance", (-44.4, 26.8, 1.83), (-36, 32.5, 4.08), 58),
    SITE.view("The portico", (-47, 37.2, 8.3), (-36, 32.5, 15.6), 55),
    SITE.view("The Newgate bow", (-21, 83, 2), (-15, 62, 9.34), 54),
    SITE.view("The new courts", (-53, -4.6, 2.06), (-35, -23, 7.8), 54),
    SITE.view("Warwick Passage", (-42, -50.56, 1.78), (-23, -50.56, 5.2), 59),
    SITE.view("Copper dome", (-57, 13, 44.1), (-27.46, 32.5, 48.46), 59),
    SITE.view("The scales", (-36.55, 29.45, 63.1), (-27.46, 32.5, 63.49), 39),
    SITE.view("The two courts", (-129, -51, 84), (-23, 10, 21), 48),
    SITE.view("From the cathedral", (119, -100, 87), (-27, 24, 24), 39),
]


def foundry(f):
    return Cast(f.x, f.y, f.a, key=f.k)


def orb(f, x, y, z, w, d, h, m, n=9):
    # Small mouldings and figures use truncated poles, avoiding collapsed faces.
    mesh.loft(
        [
            [
                f.p(
                    x + w * b * cos(tau * i / n),
                    y + d * b * sin(tau * i / n),
                    z + h * a,
                )
                for i in range(n)
            ]
            for a, b in (
                (-0.98, 0.14),
                (-0.63, 0.79),
                (0, 1),
                (0.63, 0.79),
                (0.98, 0.14),
            )
        ],
        m,
        f.k,
    )


def edge(f, a, b, index=0):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return f.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(dy, dx), index), hypot(
        dx, dy
    )


def volume(f, points, low, high, m, roof=LEAD, holes=()):
    p = f.outline(points)
    for hole in holes:
        p = p.difference(f.outline(hole))
    assert p.is_valid
    for r in mesh.pieces(p):
        rings = mesh.plan(r, high)
        for bottom, top in zip(mesh.plan(r, low), rings):
            mesh.shell(bottom, top, m, f.k)
        mesh.cap(rings, roof, f.k)


def arch(f, x, y, z, r, h, w, d, m, n=16, pane=None):
    """An elliptical stone reveal with a continuous intrados."""

    def row(a):
        return [
            f.p(x + (r + u) * cos(a), y + v, z + (h + u) * sin(a))
            for u, v in [(0, 0), (w, 0), (w, d), (0, d)]
        ]

    prev = row(0)
    for i in range(1, n + 1):
        cur = row(i * pi / n)
        mesh.shell(prev, cur, m, f.k)
        if pane:
            mesh.tri(f.p(x, y + d, z), cur[3], prev[3], pane, f.k)
        prev = cur


def grid(f, x, y, z, w, h, m, nu, nv, t=0.055):
    f.wall(x, y, z, w, h, m)
    for j in range(nu + 1):
        f.wall(
            x + w * (j / nu - 0.5),
            y - 0.014,
            z,
            t * (1.52 if j in (0, nu) else 1),
            h,
            BLACK,
        )
    for j in range(nv + 1):
        f.wall(x, y - 0.023, z + h * j / nv - t * 0.5, w, t, IRON)


def frame(f, x, y, z, w, h, m=LIGHT, b=0.16):
    for i in (-1, 1):
        f.b(x + i * (w + b) * 0.5, y + 0.10, z, b, 0.26, h, m)
    f.b(x, y + 0.08, z + h, w + 2 * b, 0.3, b, m)
    f.b(x, y + 0.04, z - 0.14, w + 2 * b + 0.19, 0.44, 0.15, m)


def ionic(f, x, y, z, r, h):
    c = foundry(f)
    c.lathe(
        x,
        y,
        [
            (z, r * 1.25),
            (z + 0.18 * r, r * 1.25),
            (z + 0.26 * r, r * 1.04),
            (z + 0.43 * r, r * 1.16),
            (z + 0.57 * r, r),
            (z + h * 0.41, r * 0.98),
            (z + h - 0.9 * r, r * 0.845),
            (z + h - 0.72 * r, r * 1.08),
            (z + h - 0.5 * r, r),
        ],
        LIGHT,
        14,
    )
    f.b(x, y, z + h - 0.59 * r, 2.55 * r, 2.05 * r, 0.58 * r, PALE)
    f.b(x, y, z + h - 0.15 * r, 2.81 * r, 2.33 * r, 0.18 * r, LIGHT)
    for s in (-1, 1):
        u = x + s * r * 0.94
        a = z + h - 0.56 * r
        orb(f, u, y - r * 1.05, a, r * 0.406, 0.19 * r, r * 0.4, STONE, 8)
        orb(f, u, y - r * 1.23, a, r * 0.18, 0.062 * r, r * 0.18, RUST, 6)


def grille(f, x, y, z, w, h, n):
    for a in [z, z + 0.18 * h, z + 0.86 * h, z + h]:
        f.b(x, y, a, w + 0.05, 0.044, 0.045, IRON)
    for i in range(n):
        u = x + w * (i / (n - 1) - 0.5)
        f.b(u, y, z, 0.036, 0.032, h + 0.056, BLACK)


def balustrade(f, x, y, z, w):
    f.b(x, y, z, w, 0.43, 0.17, LIGHT)
    n = max(1, round(w / 3.45))
    step = w / n
    for i in range(n + 1):
        a = x - w / 2 + i * step
        f.b(a, y, z + 0.17, 0.61, 0.45, 0.82, STONE)
        f.b(a, y, z + 0.93, 0.73, 0.55, 0.16, LIGHT)
        if i:
            for j in range(1, 8):
                v = a - step + 0.31 + (step - 0.62) * j / 8
                foundry(f).lathe(
                    v,
                    y,
                    [
                        (z + 0.15, 0.10),
                        (z + 0.35, 0.145),
                        (z + 0.68, 0.065),
                        (z + 0.86, 0.132),
                    ],
                    PALE,
                    5,
                )
    f.b(x, y, z + 0.83, w, 0.49, 0.15, LIGHT)


def cornice(f, x, w, z):
    for a, b, c, m in [
        (0, 0.35, 0.39, PALE),
        (0.35, 0.1, 0.52, LIGHT),
        (0.45, 0.13, 0.37, RUST),
        (0.58, 0.23, 0.79, LIGHT),
        (0.81, 0.09, 0.84, STONE),
    ]:
        f.b(x, 0.05 - c / 2, z + a, w, c, b, m)
    n = int(w / 0.43)
    for i in range(n):
        f.b(x + w * ((i + 0.5) / n - 0.5), -0.46, z + 0.43, 0.235, 0.17, 0.159, PALE)


def panel(f, x, top=False, lit=False):
    z, h = (14.31, 2.28) if top else (9.66, 3.26)
    grid(f, x, -0.096, z, 1.57, h, ROOM if lit else GLASS, 3, 3 if top else 4)
    frame(f, x, -0.21, z, 1.62, h, STONE, 0.243)
    for a in (-1, 1):
        for j in range(3 if top else 4):
            f.b(x + a * 1.001, -0.25, z + 0.13 + j * 0.816, 0.426, 0.247, 0.4, LIGHT)
        f.b(x + a * 0.66, -0.239, z - 0.34, 0.21, 0.27, 0.25, PALE)
    f.b(x, -0.25, z + h + 0.247, 2.54, 0.4, 0.113, LIGHT)
    f.b(x, -0.32, z + h - 0.28, 0.319, 0.36, 0.6, PALE)


def basement(f, x, small=False, door=False):
    z, r = 6.2, 1.16
    if not door:
        grid(f, x, -0.107, 3.01, 2 * r, 3.2, DARK, 5, 4, 0.047)
        frame(f, x, -0.224, 3, 2 * r, 3.2, RUST, 0.155)
        arch(f, x, -0.29, z, r, r, 0.182, 0.178, RUST, pane=GLASS)
        for n in range(1, 8):
            a = n * pi / 8
            f.bar((x, -0.14, z), (x + r * cos(a), -0.14, z + r * sin(a)), 0.038, IRON)
        if small:
            f.b(x, -0.29, 5.91, 2.61, 0.32, 0.244, STONE)
            f.b(x, -0.29, 5.21, 0.57, 0.31, 0.744, STONE)
            orb(f, x, -0.525, 5.76, 0.235, 0.196, 0.289, LIGHT)
        grid(f, x, -0.081, 0.424, 1.66, 1.23, BLACK, 5, 2)
        grille(f, x, -0.131, 0.45, 1.58, 1.16, 8)
    else:
        grid(f, x, -0.1, 0.14, 2.0, 4.93, BLACK, 3, 5)
        frame(f, x, -0.322, 0.252, 2.01, 4.778, LIGHT, 0.34)
        arch(f, x, -0.315, 5.03, 1, 1, 0.339, 0.219, PALE, pane=IRON)
        arch(f, x, -0.285, 6.27, 1.23, 1.09, 0.172, 0.171, RUST, pane=GLASS)
        for a in [-1, 1]:
            for j in range(7):
                f.b(x + a * 1.22, -0.315, 0.47 + 0.635 * j, 0.516, 0.35, 0.37, STONE)
    f.b(x, -0.256, 7.16, 0.481, 0.344, 0.617, LIGHT)


def courses(f, x, w, central=False):
    # The lower band is darker rusticated stone. The upper storeys are channelled.
    f.wall(x, -0.029, 0.04, w, 8.07, RUST)
    f.wall(x, -0.038, 0.047, w, 2.24, PALE)
    for j in range(11):
        f.wall(x, -0.056, 2.56 + 0.51 * j, w, 0.025, LEAD)
    for j in range(17):
        f.wall(x, -0.038, 8.31 + 0.53 * j, w, 0.024, RUST)
    for z, m, d, h in [
        (2.21, LIGHT, 0.347, 0.21),
        (2.42, STONE, 0.286, 0.16),
        (7.87, PALE, 0.27, 0.34),
        (8.21, LIGHT, 0.43, 0.16),
        (13.53, PALE, 0.23, 0.157),
        (17.41, LIGHT, 0.27, 0.16),
    ]:
        if not (central and z in (2.21, 2.42, 13.53)):
            f.b(x, 0.04 - d / 2, z, w, d, h, m)


def pediment(f, x, y, z, w, rise):
    a, b, c = (x - w / 2, y, z), (x + w / 2, y, z), (x, y, z + rise)
    mesh.tri(f.p(*a), f.p(*b), f.p(*c), STONE, f.k)
    for u, v in [(a, c), (c, b), (a, b)]:
        f.bar(u, v, 0.267 if w > 4 else 0.156, LIGHT)
        back = lambda p: (p[0], p[1] + 0.79, p[2])
        f.plate(u, v, back(v), back(u), PALE)
    if w > 4:
        orb(f, x, y - 0.095, z + rise * 0.34, 0.536, 0.19, 0.63, PALE)
        for s in [-1, 1]:
            for j in range(6):
                f.b(
                    x + s * (1.25 + 0.33 * j),
                    y - 0.077,
                    z + rise * (0.49 - 0.082 * j),
                    0.213,
                    0.14,
                    0.124,
                    PALE,
                )
            f.bar(
                (x + s * 0.41, y - 0.16, z + 0.31),
                (x + s * 1.63, y - 0.12, z + 0.07),
                0.146,
                LIGHT,
            )


def pavilion(f, x):
    for s in [-1, 1]:
        for a in [2.07, 3.27]:
            ionic(f, x + s * a, -0.374, 8.35, 0.455, 9.188)
    panel(f, x, True)
    grid(f, x, -0.104, 8.66, 2.19, 3.9, ROOM, 4, 5)
    frame(f, x, -0.384, 8.66, 2.19, 3.9, PALE, 0.334)
    arch(f, x, -0.748, 12.74, 1.56, 0.876, 0.177, 0.74, LIGHT, pane=STONE)
    f.b(x, -0.49, 12.25, 0.53, 0.54, 1.13, LIGHT)
    grille(f, x, -0.906, 8.39, 2.81, 0.887, 19)
    f.b(x, -0.438, 8.16, 3.26, 1.02, 0.225, STONE)
    for s in [-1, 1]:
        f.bar((x + s * 1.405, -0.91, 9.28), (x + s * 1.405, -0.02, 9.28), 0.056, IRON)
        f.bar((x + s * 1.405, -0.91, 8.42), (x + s * 1.405, -0.02, 8.42), 0.051, IRON)
    pediment(f, x, -0.93, 19.2, 8.67, 1.87)


def allegories(f):
    # Pomeroy's hooded centre and the reclining relief on each side.
    y = -0.706
    for i in (-1, 1):
        s = float(i)
        orb(f, s * 1.47, y, 7.08, 0.773, 0.341, 0.324, PALE)
        orb(f, s * 1.01, y - 0.016, 7.48, 0.391, 0.34, 0.54, LIGHT)
        orb(f, s * 0.83, y - 0.056, 8.07, 0.211, 0.188, 0.286, PALE)
        orb(f, s * 0.78, y - 0.026, 8.22, 0.207, 0.193, 0.164, STONE)
        for a, b in [
            ((1.2, 7.28), (2.14, 6.83)),
            ((1.04, 7.76), (1.39, 7.22)),
            ((1.39, 7.22), (1.69, 7.32)),
            ((0.79, 7.72), (0.45, 7.45)),
        ]:
            foundry(f).limb(
                (a[0] * s, y - 0.28, a[1]),
                (b[0] * s, y - 0.286, b[1]),
                0.141,
                0.107,
                LIGHT,
            )
        for j in range(4):
            f.bar(
                (s * (0.46 + j * 0.096), y - 0.39, 7.13),
                (s * (0.996 + j * 0.153), y - 0.38, 6.73),
                0.066,
                STONE,
            )
    orb(f, 0, y, 7.83, 0.61, 0.421, 0.81, STONE)
    orb(f, 0, y - 0.2, 8.42, 0.401, 0.309, 0.462, RUST)
    orb(f, 0, y - 0.431, 8.37, 0.202, 0.166, 0.269, PALE)
    for s in (-1, 1):
        f.bar((0, y - 0.421, 8.87), (s * 0.448, y - 0.4, 8.17), 0.159, STONE)
        f.bar((s * 0.409, y - 0.272, 8.02), (s * 0.202, y - 0.531, 7.68), 0.15, LIGHT)
        f.bar((s * 0.42, y - 0.235, 7.88), (s * 0.61, y - 0.39, 7.15), 0.18, LIGHT)
    f.b(0, y - 0.51, 7.68, 0.927, 0.43, 0.092, LIGHT)


def entrance(f):
    for i in range(4):
        f.b(0, -0.514 + i * 0.256, 0.12 + i * 0.102, 3.95, 0.27, 0.114, RUST)
    grid(f, 0, 0.949, 0.48, 3.9, 4.12, GLASS, 4, 4, 0.109)
    grille(f, 0, 0.892, 0.51, 3.88, 4.02, 24)
    arch(f, 0, -0.746, 4.39, 1.973, 1.974, 0.477, 1.684, STONE, 26, IRON)
    for j in range(1, 18):
        u = pi * j / 18
        f.bar(
            (0, 0.873, 4.398),
            (1.97 * cos(u), 0.873, 4.398 + 1.97 * sin(u)),
            0.037,
            BLACK,
        )
        f.bar(
            (1.97 * cos(u), -0.76, 4.39 + 1.97 * sin(u)),
            (2.45 * cos(u), -0.76, 4.39 + 2.45 * sin(u)),
            0.024,
            RUST,
        )
    for a in [-0.403, -0.03, 0.34, 0.717]:
        arch(f, 0, a, 4.391, 1.954, 1.955, 0.03, 0.032, RUST)
    for s in (-1, 1):
        x = s * 2.384
        f.b(x, 0.182, 0.12, 0.834, 1.681, 4.52, STONE)
        for j in range(6):
            f.b(x, -0.661, 0.43 + 0.694 * j, 0.94, 0.33, 0.412, LIGHT)
        f.b(x, -0.365, 0.13, 1.03, 1.115, 0.236, PALE)
        f.b(x, -0.312, 4.28, 1.176, 1.21, 0.27, LIGHT)
        f.b(x, -0.83, 2.02, 0.95, 0.056, 0.327, IRON)
        f.sign("CENTRAL CRIMINAL", x, -0.863, 2.207, 0.824, 0.065, PALE)
        f.sign("COURT", x, -0.863, 2.086, 0.324, 0.07, PALE)
        orb(f, x, -0.869, 4.08, 0.287, 0.13, 0.343, PALE)
        for j in range(4):
            f.bar(
                (x - 0.411 + 0.224 * j, -0.683, 4.4),
                (x - 0.337 + 0.184 * j, -0.712, 5.24),
                0.089,
                PALE,
            )
        f.b(x, -0.463, 5.31, 1.129, 1.11, 0.218, LIGHT)
        f.b(x, -0.418, 5.56, 1.303, 1.138, 0.167, PALE)
    arch(f, 0, -1.016, 5.574, 2.899, 1.529, 0.148, 0.901, LIGHT, 26)
    orb(f, 0, -0.902, 6.469, 0.461, 0.173, 0.573, PALE)
    f.b(0, 0.812, 3.62, 0.416, 0.09, 0.691, BRONZE)
    f.b(0, 0.752, 3.67, 0.184, 0.052, 0.51, 184)
    f.b(0, 0.709, 3.87, 0.351, 0.032, 0.068, LIGHT)
    f.b(0, 0.701, 3.67, 0.066, 0.041, 0.518, LIGHT)
    allegories(f)


def old_bailey():
    f = WEST
    for s, w in [(-1, 29.68), (1, 32.5)]:
        a = 5.344
        courses(f, s * (a + w) / 2, w - a)
        for j in range(3):
            x = s * (17.691 + 4.247 * j)
            basement(f, x, True)
            panel(f, x, lit=j != 1)
            panel(f, x, True, lit=j == 2)
        basement(f, s * 10.616)
        pavilion(f, s * 10.616)
        f.b(s * 4.027, 0.407, 0.06, 2.693, 1.075, 8.207, RUST)
        for j in range(14):
            f.b(s * 4.029, -0.141, 0.371 + 0.553 * j, 2.699, 0.039, 0.04, STONE)
        f.b(s * 4.11, -0.14, 8.11, 2.881, 0.498, 0.237, LIGHT)
        for j in (2.141, 3.751):
            ionic(f, s * j, -0.408, 8.352, 0.529, 9.16)
        balustrade(f, s * (w + 15.62) / 2, -0.181, 19.28, w - 15.62)
    f.b(0, 1.555, 0.12, 5.501, 1.203, 8.24, RUST)
    f.b(0, 0.784, 7.093, 5.481, 1.9, 1.23, PALE)
    entrance(f.at(0, 0, 0, 1))
    f.b(0, 1.051, 8.15, 10.836, 2.694, 0.22, LIGHT)
    f.b(0, -0.234, 17.491, 11.98, 1.138, 1.77, PALE)
    f.b(0, -0.803, 17.671, 7.406, 0.229, 1.171, LIGHT)
    f.sign("DEFEND THE CHILDREN OF THE", 0, -0.93, 18.312, 6.937, 0.322, BLACK, 0.088)
    f.sign("POOR", -2.883, -0.93, 17.879, 1.084, 0.314, BLACK, 0.088)
    f.sign("PUNISH THE WRONGDOER", 0.707, -0.93, 17.879, 5.428, 0.314, BLACK, 0.088)
    for a, b in pairwise(
        [
            (0.107, 0.162),
            (0.026, 0.004),
            (-0.115, 0.038),
            (-0.118, 0.132),
            (0.056, 0.253),
            (-0.013, 0.312),
            (-0.092, 0.246),
            (0.121, 0.003),
        ]
    ):
        f.bar(
            (a[0] - 2.165, -0.944, 17.878 + a[1]),
            (b[0] - 2.165, -0.944, 17.878 + b[1]),
            0.027,
            BLACK,
        )
    f.b(1.414, 0.229, 17.521, 62.221, 0.861, 0.88, PALE)
    cornice(f, 1.41, 62.221, 18.4)
    balustrade(f, 0, -0.166, 19.325, 10.99)
    f.b(0, 1.047, 17.513, 10.74, 2.768, 1.108, STONE)
    g = f.at(0, 2.245)
    for j in range(15):
        g.wall(0, -0.028, 8.67 + 0.55 * j, 10.651, 0.024, RUST)
    grid(g, 0, -0.053, 8.78, 2.574, 4.119, DARK, 4, 5)
    frame(g, 0, -0.26, 8.78, 2.608, 4.126, PALE, 0.342)
    pediment(g, 0, -0.48, 13.314, 4.27, 1.18)
    g.b(0, -0.046, 14.838, 10.529, 0.222, 2.133, RUST)
    for s in (-1, 1):
        for j in range(5):
            x = s * (j * 0.914 + 0.767)
            orb(g, x, -0.193, 15.59, 0.382, 0.192, 0.52, STONE, 8)
            orb(g, x, -0.211, 16.216, 0.157, 0.146, 0.239, LIGHT, 8)
            for d in (-1, 1):
                g.bar(
                    (x + d * 0.26, -0.267, 15.892),
                    (x + d * 0.396, -0.311, 15.68 + 0.404 * ((j + d) % 2)),
                    0.166,
                    PALE,
                )
                g.bar(
                    (x + d * 0.183, -0.271, 15.487),
                    (x + d * 0.29, -0.247, 15.026),
                    0.262,
                    PALE,
                )
        for j in range(9):
            a = pi * j / 8
            g.bar(
                (s * 4.118, -0.169, 11.601),
                (s * 4.118 + 0.89 * cos(a), -0.131, 11.601 + 1.17 * sin(a)),
                0.083,
                STONE,
            )


# Follow each chord of the Newgate frontage, including the small return doors.
BOW = [
    (6.833, 61.049),
    (2.137, 61.997),
    (-2.561, 62.735),
    (-7.29, 63.242),
    (-12.039, 63.508),
    (-16.812, 63.467),
    (-21.607, 63.229),
    (-26.392, 62.78),
    (-31.144, 62.124),
    (-36.02, 61.56),
]


def crest(f, x, y, z, r):
    # Raised shield and paired supporters. Silhouette only, no heraldic lettering.
    c = foundry(f)
    orb(f, x, y, z, 0.706 * r, 0.217 * r, 0.868 * r, BRONZE, 12)
    f.b(x, y - r * 0.2, z - r * 0.694, r * 0.193, r * 0.079, r * 1.408, PALE)
    f.b(x, y - r * 0.2, z + r * 0.135, r * 1.294, r * 0.078, r * 0.211, PALE)
    for s in [-1, 1]:
        c.limb(
            (x + s * 0.627 * r, y, z - 0.644 * r),
            (x + s * 1.211 * r, y, z + 0.453 * r),
            r * 0.273,
            r * 0.33,
            BRONZE,
        )
        orb(
            f,
            x + s * 1.064 * r,
            y,
            z + r * 0.819,
            0.27 * r,
            0.227 * r,
            0.421 * r,
            BRONZE,
            8,
        )
        f.bar(
            (x + s * 0.641 * r, y, z + 0.241 * r),
            (x + s * 1.25 * r, y, z + 0.277 * r),
            r * 0.203,
            BRONZE,
        )
        f.bar(
            (x + s * 0.863 * r, y, z - 0.406 * r),
            (x + s * 1.437 * r, y, z - 0.852 * r),
            r * 0.218,
            BRONZE,
        )
        f.bar(
            (x + s * 0.246 * r, y, z + 0.908 * r),
            (x + s * 0.921 * r, y, z + 1.402 * r),
            r * 0.175,
            BRONZE,
        )
    f.b(x, y, z - r * 1.144, r * 2.798, r * 0.286, r * 0.276, BRONZE)


def newgate():
    for j, (a, b) in enumerate(pairwise(BOW)):
        f, w = edge(SITE, a, b, 3)
        courses(f, 0, w, j in (0, 3, 4, 5, 8))
        basement(f, 0, j in (1, 2, 6, 7), j in (0, 8))
        cornice(f, 0, w + 0.018, 18.41)
        balustrade(f, 0, -0.12, 19.31, w)
        if j in (3, 4, 5):
            grid(f, 0, -0.047, 9.35, 1.972, 6.439, DARK, 3, 5)
            if j == 4:
                f.b(0, -0.436, 8.337, 2.33, 0.922, 0.74, STONE)
                f.b(0, -0.467, 9.076, 2.963, 1.111, 0.232, LIGHT)
                crest(f, 0, -0.73, 10.397, 0.956)
            ionic(f, -w / 2, -0.348, 8.353, 0.478, 9.15)
            if j == 5:
                ionic(f, w / 2, -0.348, 8.353, 0.478, 9.15)
        else:
            panel(f, 0, lit=j % 2 == 0)
            panel(f, 0, True, lit=j % 3 == 0)
            for s in [-1] if j == 2 else [1] if j == 6 else [-1, 1]:
                x = s * (w * 0.5 - 0.402)
                f.b(x, -0.052, 8.349, 0.569, 0.381, 9.115, PALE)
                f.b(x, -0.111, 17.01, 0.777, 0.471, 0.501, LIGHT)


def court():
    # A real recess runs up behind the entrance. Keep the rear daylight well open.
    outline = [
        (-36.02, 0),
        (-0.091, 0),
        (-0.123, 53.78),
        (1.976, 54.84),
        (5.32, 54.283),
        *BOW,
        (-36.02, 37.823),
        (-33.751, 37.823),
        (-33.751, 27.177),
        (-36.02, 27.177),
    ]
    well = [(-13.37, 26.836), (-13.226, 38.129), (-8.025, 38.21), (-8.091, 26.998)]
    volume(SITE, outline, 0, 16.626, STONE, LEAD, [well])
    volume(
        SITE,
        outline[:1] + [(-7.482, 0), (-7.49, 53.289), (-0.331, 54.238)] + outline[3:],
        16.626,
        19.566,
        STONE,
        LEAD,
        [well],
    )
    for i in range(14):
        g = SITE.at(-0.092, 2.08 + i * 3.706, pi / 2)
        for j in range(4):
            grid(
                g,
                0,
                -0.066,
                1.371 + j * 3.896,
                1.789,
                2.14,
                ROOM if (2 * i + j) % 5 == 0 else GLASS,
                2,
                3,
            )
            frame(g, 0, -0.158, 1.371 + j * 3.896, 1.789, 2.16, PALE, 0.11)
    for x in [-7.533, -13.441]:
        SITE.b(x, 31.9, 19.551, 0.34, 51, 0.411, RUST)
    for x, y, w, d, h in [
        (-18, 8.65, 21, 11.61, 3.182),
        (-26.418, 18.924, 10.06, 7.029, 2.743),
        (-25.411, 45.108, 11.27, 6.37, 2.521),
        (-13.531, 55.938, 15.466, 5.416, 1.34),
    ]:
        SITE.b(x, y, 19.507, w, d, h, RUST)
        SITE.b(x, y, 19.507 + h, w + 0.371, d + 0.349, 0.182, LEAD)
        for j in range(12):
            SITE.b(
                x + w * ((j + 0.5) / 12 - 0.5),
                y,
                19.673 + h,
                0.078,
                d + 0.22,
                0.101,
                PALE,
            )
    for y in (13.037, 51.246):
        g = SITE.at(-29.49, y)
        g.b(0, 0, 19.511, 12.084, 3.55, 0.831, LEAD)
        for j in range(7):
            g.flat(-5.181 + j * 1.71, 0, 20.349, 1.557, 3.279, GLASS)


def justice():
    # Pomeroy's gilded bronze. Front view has sword at left, hanging pans at right.
    f = DOME.at(0, 0, 0, 2)
    c = foundry(f)
    orb(f, 0, 0, 61.053, 0.75, 0.75, 0.75, COPPER, 24)
    for i in range(8):
        g = f.at(0, 0, tau * i / 8)
        g.bar((0, -0.324, 60.417), (0, -0.759, 61.103), 0.054, GOLD)
        g.bar((0, -0.759, 61.103), (0, -0.356, 61.66), 0.051, BRONZE)
    c.lathe(0, 0, [(61.616, 0.412), (61.736, 0.435)], GOLD)
    rings = []
    for z, r, u, v in [
        (61.718, 0.389, 0.023, 0.036),
        (61.913, 0.444, 0.06, 0.015),
        (62.414, 0.368, 0.052, 0.07),
        (63.143, 0.357, -0.038, 0),
        (63.441, 0.292, -0.036, 0),
        (63.962, 0.398, -0.021, -0.023),
        (64.313, 0.479, 0, 0),
        (64.54, 0.231, 0, 0.034),
    ]:
        rings.append(
            [
                f.p(
                    u + r * (1 + 0.119 * cos(9 * a)) * cos(a),
                    v + 0.839 * r * (1 + 0.119 * cos(9 * a)) * sin(a),
                    z,
                )
                for a in [tau * i / 36 for i in range(36)]
            ]
        )
    mesh.loft(rings, GOLD, f.k)
    for i in range(7):
        a = tau * i / 7
        c.limb(
            (0.359 * cos(a), 0.306 * sin(a), 61.819),
            (0.259 * cos(a) - 0.03, 0.213 * sin(a), 63.87),
            0.038,
            0.021,
            BRONZE,
        )
    orb(f, 0, 0.02, 64.611, 0.154, 0.148, 0.23, GOLD)
    orb(f, 0, -0.045, 64.929, 0.226, 0.224, 0.332, GOLD, 15)
    orb(f, 0, 0.067, 65.111, 0.252, 0.237, 0.248, BRONZE, 13)
    c.lathe(0, 0, [(65.08, 0.269), (65.141, 0.281), (65.197, 0.251)], GOLD)
    orb(f, -0.023, -0.269, 64.916, 0.043, 0.056, 0.075, GOLD, 7)
    for s in (-1, 1):
        a, b, e = (
            (s * 0.315, 0, 64.28),
            (s * 0.728, -0.079, 64.287),
            (s * 1.19, -0.108, 64.277),
        )
        c.limb(a, b, 0.232, 0.19, GOLD, 12)
        c.limb(b, e, 0.116, 0.074, GOLD, 11)
        orb(f, *e, 0.097, 0.099, 0.107, GOLD)
        orb(f, s * 0.617, -0.012, 64.109, 0.143, 0.182, 0.253, GOLD)
        c.limb(
            (s * 0.118, 0.113, 65.135), (s * 0.329, 0.077, 64.522), 0.141, 0.031, GOLD
        )
    c.limb((-1.164, -0.118, 64.078), (-1.277, -0.118, 64.631), 0.043, 0.039, BRONZE)
    f.bar((-1.482, -0.118, 64.444), (-1.014, -0.118, 64.544), 0.055, GOLD)
    c.limb((-1.254, -0.118, 64.531), (-1.682, -0.118, 66.599), 0.078, 0.007, GOLD, 6)
    f.bar((1.19, -0.108, 64.271), (1.189, -0.106, 64.063), 0.026, GOLD)
    f.bar((0.562, -0.106, 64.075), (1.822, -0.106, 64.075), 0.036, GOLD)
    for x in (0.562, 1.822):
        for i in range(3):
            a = tau * i / 3
            f.bar(
                (x, -0.106, 64.081),
                (x + 0.245 * cos(a), -0.106 + 0.245 * sin(a), 63.406),
                0.015,
                GOLD,
            )
        c.lathe(
            x, -0.106, [(63.279, 0.053), (63.358, 0.218), (63.429, 0.271)], GOLD, 17
        )


def tower():
    f = DOME
    c = foundry(f)
    f.b(0, 0, 19.43, 16.19, 16.191, 11.949, STONE)
    for s in range(4):
        g = f.at(0, 0, s * pi / 2)
        for j in range(15):
            for i in range(9):
                g.b(
                    (i - 4) * 1.795,
                    -8.125,
                    20.05 + j * 0.69,
                    1.766,
                    0.113,
                    0.665,
                    RUST if (j + i) % 11 == 0 else STONE,
                )
        for j in range(7):
            u = (j - 3) * 0.531
            g.bar((u * 0.437, -8.285, 24.298), (u * 1.346, -8.291, 28.316), 0.393, PALE)
        g.b(0, -8.353, 26.179, 0.826, 0.219, 2.681, LIGHT)
    for z, w, h, m in [
        (30.301, 16.931, 0.34, RUST),
        (30.643, 17.292, 0.367, LIGHT),
        (31.011, 16.789, 1.403, STONE),
        (32.403, 17.22, 0.438, PALE),
    ]:
        f.b(0, 0, z, w, w, h, m)
    c.lathe(0, 0, [(32.717, 5.964), (40.342, 5.966)], RUST, 48)
    for j in range(4):
        g = f.at(0, 0, j * pi / 2)
        # Four open corner lanterns and the convex Ionic colonnade between them.
        for a in (-0.553, -0.182, 0.182, 0.553):
            h = g.at(0, 0, a)
            ionic(h, 0, -7.884, 32.832, 0.447, 7.088)
        grid(g, 0, -5.979, 33.406, 1.426, 4.48, GLASS, 3, 6)
        frame(g, 0, -6.098, 33.405, 1.466, 4.48, LIGHT, 0.19)
        d = g.at(0, 0, pi / 4)
        for s in (-1, 1):
            d.b(s * 1.019, -8.304, 32.814, 0.825, 2.455, 7.289, STONE)
            ionic(d, s * 0.975, -9.557, 32.831, 0.381, 7.089)
        arch(d, 0, -9.626, 37.013, 0.602, 0.937, 0.296, 2.535, PALE)
        d.b(0, -8.311, 37.879, 2.736, 2.577, 2.008, STONE)
        d.b(0, -8.211, 39.876, 3.104, 3.465, 0.587, LIGHT)
        d.b(0, -8.003, 40.461, 3.491, 3.917, 0.262, STONE)
        d.b(0, -8.428, 40.726, 2.906, 2.257, 0.645, PALE)
        d.b(0, -8.543, 41.341, 2.111, 1.978, 0.544, LIGHT)
        orb(d, 0, -9.567, 41.493, 0.57, 0.119, 0.402, STONE)
    c.lathe(
        0,
        0,
        [
            (39.916, 8.291),
            (40.173, 8.514),
            (40.313, 8.48),
            (40.432, 8.809),
            (40.74, 8.818),
            (40.882, 8.117),
            (41.436, 8.06),
            (41.588, 7.816),
            (41.804, 7.831),
            (41.884, 7.456),
            (44.864, 7.456),
            (45.201, 7.606),
            (45.381, 7.859),
            (45.543, 7.859),
        ],
        PALE,
        64,
    )
    for i in range(16):
        g = f.at(0, 0, tau * i / 16)
        if i % 4 == 2:
            g.b(0, -7.347, 41.663, 2.537, 0.801, 3.701, STONE)
            g.b(0, -7.52, 45.239, 2.939, 1.051, 0.314, PALE)
        else:
            grid(g, 0, -7.459, 42.79, 1.412, 1.163, GLASS, 2, 2)
            frame(g, 0, -7.651, 42.77, 1.485, 1.217, LIGHT, 0.196)


def crown():
    f = DOME.at(0, 0, 0, 1)
    c = foundry(f)
    profile = [(45.541, 7.527), (45.814, 7.533)]
    for i in range(1, 19):
        a = i * 1.267 / 18
        profile.append((45.814 + 8.822 * sin(a), 7.533 * cos(a)))
    c.lathe(0, 0, profile, COPPER, 96)
    for i in range(48):
        g = f.at(0, 0, tau * i / 48)
        thick = i % 3 == 0
        for (z, r), (q, s) in pairwise(profile):
            g.bar(
                (0, -r - 0.018, z),
                (0, -s - 0.018, q),
                0.182 if thick else 0.032,
                GREEN if thick else COPPER,
            )
    for n, (z, r) in enumerate(profile[2:-1:2]):
        c.lathe(
            0,
            0,
            [(z - 0.024, r + 0.043), (z + 0.031, r + 0.018)],
            GREEN if n % 2 else COPPER,
            96,
        )
    c.lathe(
        0,
        0,
        [
            (54.168, 2.251),
            (54.535, 2.26),
            (54.671, 2.479),
            (54.881, 2.492),
            (55.016, 1.85),
            (55.223, 1.908),
        ],
        PALE,
        32,
    )
    c.lathe(0, 0, [(55.12, 1.31), (58.004, 1.31)], STONE, 16)
    for j in range(8):
        g = f.at(0, 0, j * pi / 4)
        grid(g, 0, -1.322, 55.507, 0.582, 1.885, BLACK, 1, 3)
        g.b(0, -1.481, 57.721, 1.57, 1.19, 0.377, PALE)
        g.b(0, -1.534, 58.081, 1.656, 1.361, 0.175, LIGHT)
        g.bar((0, -1.932, 58.235), (0, -1.068, 59.647), 0.208, STONE)
        g = g.at(0, 0, pi / 8)
        g.b(0, -1.68, 55.188, 0.328, 0.656, 2.671, LIGHT)
        g.b(0, -1.687, 57.473, 0.447, 0.76, 0.273, PALE)
    c.lathe(
        0,
        0,
        [
            (58.061, 1.719),
            (58.433, 1.791),
            (58.952, 1.379),
            (59.424, 1.046),
            (59.589, 1.183),
            (59.789, 1.14),
            (60.277, 0.629),
            (60.422, 0.68),
            (60.498, 0.61),
        ],
        COPPER,
        32,
    )
    justice()


def passage():
    f = SOUTH.at(50.565, 0.297, 0, 1)
    end = 36.96
    r, z = 2.489, 4.132
    # An uninterrupted barrel, including the spandrels at both ends.
    for j in range(24):
        a, b = j * pi / 24, (j + 1) * pi / 24
        x, y = r * cos(a), r * cos(b)
        h, t = z + r * sin(a), z + r * sin(b)
        f.plate((x, 0, h), (y, 0, t), (y, end, t), (x, end, h), RUST)
        for v in (0, end):
            f.plate((x, v, h), (y, v, t), (y, v, 6.737), (x, v, 6.737), STONE)
    for s in (-1, 1):
        f.plate((r * s, 0, 0), (r * s, end, 0), (r * s, end, z), (r * s, 0, z), RUST)
        for a in (2.34, 9.96, 18.4, 27.136, 34.444):
            f.b(s * 2.471, a, 2.411, 0.089, 0.666, 0.471, IRON)
            f.b(s * 2.417, a, 2.506, 0.051, 0.538, 0.297, LAMP)
        f.b(s * 2.37, end / 2, 0, 0.24, end, 0.32, LEAD)
    for j in (0, 6.06, 12.14, 18.227, 24.41, 30.47, 36.86):
        arch(f, 0, j, 4.132, r - 0.069, r - 0.067, 0.096, 0.102, PALE)
    f.flat(0, end / 2, 0.105, 4.88, end, 105)


def modern_window(f, x, y, z, w, h, rise, nu, nv):
    grid(f, x, y, z, w, h, GLASS, nu, nv, 0.076)
    arch(f, x, y - 0.441, z + h, w / 2, rise, 0.124, 0.436, PALE, 12, GLASS)
    for s in (-1, 1):
        f.b(x + s * (w * 0.5 + 0.07), y - 0.213, z, 0.149, 0.459, h, STONE)
    for j in range(1, nu):
        u = 2 * j / nu - 1
        f.wall(x + w * 0.5 * u, y - 0.033, z + h, 0.068, rise * sqrt(1 - u * u), IRON)
    f.b(x, y - 0.212, z - 0.18, w + 0.291, 0.576, 0.18, PALE)


def south_block():
    f = SOUTH
    # Raised wings sit over Warwick Passage, not across it.
    f.b(22.397, 18.54, 0, 44.794, 37.076, 21.545, STONE)
    for a, b in ((44.794, 48.076), (53.054, 55.523)):
        f.b((a + b) / 2, 18.752, 0, b - a, 36.893, 6.737, STONE)
    f.b(50.156, 18.741, 6.737, 10.721, 36.889, 14.819, STONE)
    f.b(27.735, 14.278, 21.511, 55.471, 27.899, 4.643, PALE)
    # The stepped plant deck rises towards the spine.
    for x, y, w, d, h in [
        (22.337, 9.158, 44.507, 17.663, 3.636),
        (22.551, 12.481, 44.278, 9.686, 7.057),
        (22.32, 20.482, 44.564, 4.383, 1.854),
        (49.465, 17.221, 8.421, 19.422, 1.691),
    ]:
        f.b(x, y, 26.139, w, d, h, STONE)
        f.b(x, y, 26.139 + h, w + 0.161, d + 0.163, 0.193, LEAD)
    for j in range(11):
        x = 2.461 + 4 * j
        f.b(x, 24.73, 26.17, 3.778, 2, 0.736, LEAD)
        for i in range(7):
            f.flat(x, 23.946 + 0.258 * i, 26.921, 3.509, 0.129, IRON)
    f.b(22.397, -0.102, 3.443, 44.794, 0.328, 18.832, LIGHT)
    f.b(22.397, -0.086, 22.249, 44.796, 0.324, 0.134, RUST)
    for x in (3.457, 10.616, 17.662, 24.587, 31.693, 38.799):
        for s in (-1, 1):
            g = x + s * 2.562
            f.b(g, -0.284, 4.478, 1.651, 1.333, 15.147, PALE)
            f.plate(
                (g - 0.825, -0.949, 4.478),
                (g + 0.825, -0.949, 4.478),
                (g + 0.825, -0.194, 3.363),
                (g - 0.825, -0.194, 3.363),
                PALE,
            )
        modern_window(f, x, -0.322, 4.813, 3.323, 6.822, 0.908, 4, 4)
        for i in range(3):
            modern_window(f, x, -0.314, 12.943 + 2.617 * i, 3.247, 1.794, 0.462, 3, 2)
    for i in range(26):
        f.wall(1.023 + i * 1.691, -0.288, 20.817, 0.213, 0.829, BLACK)
    f.b(22.397, 0.193, 22.25, 44.794, 0.425, 7.278, STONE)
    for i in range(13):
        modern_window(f, 1.931 + i * 3.436, -0.039, 22.678, 2.386, 5.719, 0.503, 2, 3)
    f.b(22.381, 0.097, 29.457, 44.857, 0.924, 0.357, PALE)
    for x in (15.184, 17.664, 20.134, 22.562, 24.434, 27.338):
        modern_window(f, x, -0.079, 0.294, 1.708, 2.312, 0.229, 2, 3)
        f.b(x, -0.164, 1.036, 1.763, 0.224, 0.243, IRON)
        f.b(x, -0.251, 1.112, 1.633, 0.133, 0.056, BRONZE)
    f.b(21.055, -0.455, 3.073, 12.71, 0.91, 0.61, PALE)
    f.b(21.055, -0.629, 3.013, 12.753, 0.633, 0.105, RUST)
    crest(f, 21.055, -0.936, 3.365, 0.216)
    for x in (16.129, 25.838):
        f.b(x, -0.461, 0.117, 0.083, 0.088, 2.91, IRON)
        f.b(x, -0.461, 0.921, 0.154, 0.168, 0.268, BRONZE)
    for x in (45.671, 53.98):
        f.b(x, 0.116, 2.285, 0.813, 0.278, 0.781, STONE)
        f.b(x, -0.022, 2.541, 0.484, 0.131, 0.358, LAMP)
    for x in (10.602, 31.713):
        f.b(x, -0.104, 1.387, 3.992, 0.269, 1.219, BLUE)
        for j in range(5):
            f.wall(x + (j - 2) * 0.683, -0.252, 1.605, 0.579, 0.735, PALE)
            f.wall(x + (j - 2) * 0.683, -0.259, 2.149, 0.479, 0.086, LEAD)
    for x in (3.427, 38.55, 41.219):
        grid(f, x, -0.088, 1.186, 1.74, 1.551, RUST, 1, 3)
    for z in (16.484, 21.592):
        for x in (46.793, 49.117, 51.441, 53.765):
            f.wall(x, 0.211, z, 0.421, 0.912, BLACK)
    # Subdued returns round Warwick Square.
    for j in range(9):
        g = SITE.at(0.993, -16.137 - 3.168 * j, pi / 2)
        for z in (4.66, 9.39, 14.12):
            modern_window(g, 0, -0.06, z, 1.54, 2.96, 0.401, 2, 3)
    for j in range(11):
        g = SITE.at(-8.426, -2.101 - 3.872 * j, pi / 2)
        grid(g, 0, -0.739, 22.211, 2.138, 2.817, GLASS, 3, 3)
        frame(g, 0, -0.768, 22.211, 2.18, 2.827, STONE)
    passage()


def apron():
    f = SITE.at(0, 0, 0, 9)
    # Retain the packed carriageways. Offset the kerb from each observed
    # carriageway return, including the shallow bulge by the south block.
    kerb = [
        (-39.801, -55.487),
        (-40.298, -30.214),
        (-41.849, -20.029),
        (-41.856, -16.213),
        (-41.071, -13.31),
        (-41.064, -9.428),
        (-42.121, 51.942),
        (-41.567, 64.477),
        (-41.512, 70.63),
        (-40.463, 73.078),
        (-37.612, 75.276),
        (-19.343, 71.35),
        (-18.98, 70.996),
        (6.631, 65.84),
    ]
    # Paving is deliberately shallow, at the thresholds of both entries.
    outline = [
        *kerb,
        (6.611, 60.107),
        (3.647, 58.14),
        (-34.66, 58.132),
        (-34.66, 27.111),
        (-35.961, 27.07),
        (-35.961, -44.609),
        (-35.632, -45.169),
        (-35.632, -55.491),
    ]
    mesh.cap(mesh.plan(f.outline(outline), 0.104), 105, f.k)
    for a, b in pairwise(kerb):
        g, w = edge(f, a, b)
        g.b(0, -0.135, 0.041, w, 0.232, 0.081, 106)
        n = max(1, int(w / 1.183))
        for j in range(n):
            g.flat((j + 0.5) * w / n - w / 2, -0.117, 0.124, 0.018, 0.204, 104)
    for i in range(71):
        y = -54.773 + i * 1.663
        f.flat(-37.892, y, 0.109, 3.514, 0.023, 106)
    for x in (-37.218, -38.839):
        f.flat(x, 4.5, 0.108, 0.027, 119.4, 106)
    for x in (-35, -31, -27, -23, -19, -15, -11, -7, -3, 1, 5):
        f.flat(x, 64.239, 0.107, 0.032, 2.69, 106)
    for j, y in enumerate(
        (
            -45.9,
            -41.5,
            -37.096,
            -31.85,
            -27,
            -21.078,
            -14.432,
            -8.537,
            -2.325,
            5.165,
            12.83,
            20.2,
            26.276,
            38.261,
            44.14,
            51.537,
            57.921,
        )
    ):
        x = -39.069 if y < 0 else -40.337
        g = foundry(f)
        g.lathe(
            x,
            y,
            [
                (0.104, 0.176),
                (0.18, 0.187),
                (0.242, 0.141),
                (0.81, 0.102),
                (0.857, 0.119),
                (0.942, 0.12),
            ],
            IRON,
            10,
        )
        g.lathe(x, y, [(0.834, 0.127), (0.908, 0.129)], 184, 10)
        g.lathe(x, y, [(0.943, 0.113), (0.976, 0.097), (0.997, 0.055)], LIGHT, 10)
        if j % 4 == 0:
            f.flat(x - 0.439, y + 0.662, 0.11, 0.35, 0.56, 104)
            for i in range(6):
                f.flat(x - 0.442, y + 0.441 + i * 0.084, 0.114, 0.29, 0.034, 106)


def run():
    court()
    old_bailey()
    newgate()
    tower()
    crown()
    south_block()
    apron()
