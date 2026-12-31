"""Three towers at the western heads of Eden Dock and South Dock."""

from math import atan2, cos, hypot, pi, sin, tau
from random import Random

import shapely as sh
from bank_forms import Frame
from canary import roof_plant
from lettering import letters
from mesh import beam, cap, prism
from wren import OAK, block, panel

EXCLUDE = {532616070, 365809822, 532616071, 914858951, 1089417372, 365809823}
NF = [
    (4124.83, -664.30),
    (4136.18, -642.83),
    (4138.04, -630.70),
    (4135.21, -608.29),
    (4123.93, -606.23),
    (4112.29, -626.16),
    (4109.97, -637.79),
    (4113.91, -662.09),
]
ANNEX = [
    (4105.55, -602.51),
    (4107.64, -616.04),
    (4114.27, -617.50),
    (4121.52, -605.22),
    (4123.10, -596.44),
    (4120.56, -583.69),
    (4114.40, -582.56),
    (4107.51, -593.02),
]
PARK = [(4113.13, -831.33), (4138.26, -833.56), (4123.55, -808.29), (4115.18, -807.93)]
PIN = Frame(4097.15, -804.98, -0.08305, key=55801)
BANK = Frame(4166.35, -725.52, -0.154, key=55802)
CLEARANCE = sh.union_all(
    [
        sh.Polygon(NF).buffer(1.1),
        sh.Polygon(ANNEX),
        sh.Polygon(PARK),
        sh.Polygon([PIN.p(x, y)[:2] for x, y in [(-13, -25), (13, -25), (13, 25), (-13, 25)]]),
        sh.Polygon([BANK.p(x, y)[:2] for x, y in [(-37, -29), (37, -29), (37, 29), (-37, 29)]]),
    ]
)

LIGHT, STEEL, GREY, BLACK, SILVER, DARK = 214, 227, 229, 205, 206, 228
BRASS, TINT, MIRROR, LOBBY, OFFICE = 208, 188, 191, 245, 12


def wall(a, b, key):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(dy, dx) + pi / 2, key=key), hypot(dx, dy)


def edges(ring, key):
    for i, a in enumerate(ring):
        yield wall(a, ring[(i + 1) % len(ring)], key)


def door(g, label, w):
    block(g, 0, 0, 3.72, w, 3.47, 0.34, DARK)
    block(g, -0.12, 0, 3.68, w - 0.35, 3.16, 0.06, BRASS)
    block(g, -3.44, 0, 3.863, w, 0.17, 0.574, GREY)
    letters(g, label, -3.63, 0, 4.031, w * 0.778, 0.267, LIGHT, weight=0.117)
    for j in range(-4, 5):
        g.lathe(-2.66, j * w * 0.096, [(3.642, 0.076), (3.694, 0.079)], LIGHT, 7)
    for j in (-1, 1):
        t = g.child(-0.62, j * 1.38)
        t.lathe(0, 0, [(0.156, 1.27), (3.371, 1.27)], MIRROR, 22)
        for k in range(12):
            a = k * tau / 12
            f = t.child(1.267 * cos(a), 1.267 * sin(a), a)
            f.block(0, 0, 0.154, 0.094, 0.065, 3.242, STEEL)
            f.block(0.063, 0, 1.159, 0.129, 0.671, 0.057, BRASS)
        for z, h, m in ((0.143, 0.11, STEEL), (3.308, 0.084, LIGHT), (3.386, 0.349, BRASS)):
            t.lathe(0, 0, [(z, 1.33), (z + h, 1.33)], m, 22)
        v = j * (w * 0.47)
        g.block(-0.796, v, 0.16, 0.561, 0.849, 2.66, DARK)
        for k in range(6):
            panel(g, -1.086, v, 1.394 + k * 0.165, 0.493 if k < 5 else 0.642, 0.029, LIGHT)


def ground(g, w, h):
    panel(g, 0, 0, 0.09, w, h - 0.09, LOBBY)
    n = round(w / 1.83)
    for j in range(n):
        y = w * (j / n - 0.5)
        block(g, 0.031, y, 0.114, 0.091, 0.178, h - 0.114, BLACK)
        if j % 3 == 1:
            block(g, 0.013, y, 0.138, 0.271, 0.357, h - 0.138, STEEL)
    for k in range(1, round(h / 3.7)):
        z = k * h / round(h / 3.7)
        block(g, 0.079, 0, z - 0.131, w, 0.316, 0.24, DARK)
        panel(g, -0.249, 0, z + 0.043, w, 0.068, STEEL)


def flats(g, w, z0, z1, levels, n, diamond=False):
    """Apartment-length runs of blinds behind the floor edges and split winter gardens."""
    rng = Random(round(g.x * 171 + g.y * 73 + z0))
    h = (z1 - z0) / levels
    p = w / n
    panel(g, 0, 0, z0, w, z1 - z0, MIRROR)
    for i in range(n):
        y = (i - n / 2) * p
        block(g, 0.023, y, z0, 0.048, 0.109, z1 - z0, STEEL if diamond else DARK)
        if i % 4 == 1:
            block(g, 0.012, y + 0.128, z0, 0.144, 0.117, z1 - z0, GREY if diamond else TINT)
    for k in range(levels):
        z = z0 + k * h
        block(g, 0.039, 0, z, w, 0.194, 0.341 if diamond else 0.183, SILVER if diamond else DARK)
        panel(g, -0.162, 0, z + 0.033, w, 0.058, STEEL)
        panel(g, -0.029, 0, z + 0.209, w, 0.17, TINT)
        for i in range(0, n, 3):
            lit = rng.random() < 0.391
            blind = rng.random()
            count = min(n - i, 3)
            y = (i + count / 2 - n / 2) * p
            if lit or blind < 0.54:
                t = g.child(0, 0, key=55810 + rng.randrange(170))
                panel(t, -0.017, y, z + 0.383, count * p - 0.088, h - 0.412, 201 if lit else 207)
            if blind < 0.31:
                panel(g, -0.046, y, z + h * 0.717, p * count - 0.12, h * 0.259, 192 if blind < 0.163 else 190)
            if lit and rng.random() < 0.261:
                panel(g, -0.051, y, z + h * 0.87, p * count - 0.367, 0.045, 128)
            if not diamond and i % 9 == 3:
                # Sliding panes and the low glazed edge of an enclosed winter garden.
                panel(g, -0.039, y, z + 0.303, count * p - 0.127, 0.879, TINT)
                panel(g, -0.069, y, z + 1.177, count * p - 0.124, 0.048, GREY)
                panel(g, -0.077, y + 0.133, z + 0.371, 0.039, h - 0.397, DARK)


def newfoundland():
    key = 55800
    nodes = []
    # Six peaks across each long elevation and one across the end facet.
    # The fold through each chamfer shares its node with the next plane.
    for i, (g, w) in enumerate(edges(NF, key)):
        n = 5 if i % 2 == 0 else 2
        for j in range(n):
            nodes.append(g.p(-0.439, w * (0.5 - j / n))[:2])
        ground(g, w, 15.12)
        flats(g, w, 15.12, 205.8, 56, 3 * n, True)
        for z, h, d in ((14.66, 0.494, 0.39), (205.61, 0.519, 0.421), (218.961, 1.039, 0.911)):
            block(g, 0.083, 0, z, w + 0.12, d, h, SILVER)
        panel(g, 0, 0, 205.99, w, 13.014, STEEL)
        for j in range(n * 7):
            v = w * (j / (7 * n) - 0.5)
            block(g, 0.008, v, 206.115, 0.119, 0.218, 12.801, GREY)
            if j % 3 == 1:
                panel(g, -0.037, v + 0.359, 206.17, 0.49, 3.111, LIGHT)
        block(g, -0.16, 0, 206.087, w, 0.198, 0.189, LIGHT)
        block(g, -0.376, w * 0.5, 0.115, 0.922, 0.701, 219.77, SILVER)
        if i == 3:
            door(g, "NEWFOUNDLAND", 8.43)

    def pt(i, z):
        return (*nodes[i % len(nodes)], z)

    for i, (x, y) in enumerate(nodes):
        # One diagonal per half bay. Offset the cladding face from its steel box.
        for level in range(15):
            a = 15.12 + 13.62 * level
            b = a + 13.62
            start, end = (a, b) if (i + level) % 2 == 0 else (b, a)
            f, w = wall(nodes[i], nodes[(i + 1) % 28], key)
            f.rail((0, w * 0.5, start), (0, -w * 0.5, end - 0.007), 0.922, STEEL)
            f.rail((-0.427, w * 0.5, start), (-0.427, -w * 0.5, end - 0.007), 0.193, 206)
            if level == 14:
                f.rail((-0.531, w * 0.5, start + 0.14), (-0.531, -w * 0.5, end + 0.14), 0.068, LIGHT)
            if (i + level) % 2 == 0:
                f.block(0, w * 0.5, a - 0.362, 1.078, 1.048, 0.739, SILVER)
        if i % 2 == 0:
            beam(pt(i, 0.22), pt(i, 15.119), 0.941, STEEL, key)
            if i % 4 == 2:
                for d in (-2, 2):
                    beam(pt(i + d, 0.26), pt(i, 15.13), 1.076, SILVER, key)
        if i % 4 == 0:
            Frame(x, y, 0, key=key).lathe(0, 0, [(0.103, 0.849), (0.676, 0.826)], GREY, 10)
    cap([[(x, y, 218.74) for x, y in NF]], GREY, key)
    f = Frame(4124, -635, -0.165, key=key)
    for s in (-1, 1):
        roof_plant(f, s * 4.551, s * 5.1, 218.39)
        for k in range(6):
            f.block(0, s * (12.7 + k * 1.289), 218.81, 8.59, 1.231, 0.159, MIRROR)
    for i in (0, 3, 7, 12, 17, 21):
        x, y = nodes[i]
        Frame(x, y, 0, key=key).lathe(0, 0, [(219.97, 0.14), (220.15, 0.149)], 219, 8)
    prism(sh.Polygon(ANNEX), 0.041, 13.947, DARK, 55803)
    for g, w in edges(ANNEX, 55803):
        ground(g.child(-0.04, 0), w, 13.68)
        for z in (4.341, 9.019, 13.61):
            block(g, 0.051, 0, z, w + 0.26, 0.629, 0.492, STEEL)
            block(g, -0.417, 0, z - 0.055, w, 0.076, 0.073, LIGHT)
    t = Frame(4136, -595.38, -0.135, key=55804)
    # Glass-sided restaurant terrace on the mapped outdoor seating plot.
    t.block(0, 0, 0.138, 10.43, 16.821, 0.111, OAK)
    for x in (-4.941, 4.941):
        for y in (-7.913, -3.95, 0, 3.95, 7.913):
            t.block(x, y, 0.211, 0.119, 0.119, 3.069, BLACK)
    for y in range(-8, 9):
        t.block(0, y, 3.211, 10.183, 0.127, 0.154, DARK)
    t.block(0, 0, 3.307, 10.146, 16.141, 0.077, TINT)
    for i in (-1, 1):
        for j in range(-2, 3):
            table(t.child(i * 2.4, j * 3.256, 0.21 * j), 0.226)


def table(g, z):
    g.lathe(
        0,
        0,
        [(z, 0.283), (z + 0.109, 0.071), (z + 0.699, 0.073), (z + 0.716, 0.537), (z + 0.781, 0.553)],
        OAK,
        9,
    )
    for s in (-1, 1):
        g.block(s * 0.809, 0, z + 0.354, 0.475, 0.54, 0.142, BRASS)
        g.block(s * 1.012, 0, z + 0.435, 0.079, 0.558, 0.414, OAK)
        for a in (-0.18, 0.18):
            g.block(s * 0.809, a, z, 0.374, 0.043, 0.364, BLACK)


def planter(g, z):
    g.block(0, 0, z, 1.489, 2.443, 0.58, GREY)
    g.block(0, 0, z + 0.57, 1.453, 2.391, 0.044, BLACK)
    g.lathe(0, 0, [(z + 0.527, 0.111), (z + 2.255, 0.041)], OAK, 6)
    rng = Random(round(g.x * 126 + g.y * 19))
    for i in range(8):
        x, y = 0.512 * cos(i * 2.4), 0.653 * sin(i * 2.4)
        h = z + 1.877 + i * 0.229
        g.rail((0, 0, z + 1.201), (x, y, h), 0.058, OAK)
        g.lathe(x, y, [(h - 0.314, 0.131), (h, 0.389), (h + 0.511, 0.173)], (42, 48, 42)[i % 3], 7)
        for j in range(8):
            a = j * 2.4
            r = rng.uniform(0.244, 0.491)
            u, v, t = x + r * cos(a), y + r * sin(a), h + rng.uniform(-0.303, 0.509)
            g.rail((x, y, h - 0.141), (u, v, t), 0.026, 47)
            for k in range(5):
                b = a + k * 1.256
                dx, dy = 0.153 * cos(b), 0.153 * sin(b)
                g.face(
                    (u, v, t - 0.107),
                    (u + dx - dy, v + dy + dx, t + 0.048),
                    (u + 1.91 * dx, v + 1.91 * dy, t + 0.211),
                    (u + dx + dy, v + dy - dx, t + 0.072),
                    rng.choice((42, 48, 49, 42)),
                )


def pinnacle():
    f = PIN
    for side in range(4):
        t = f.child(0, 0, side * pi / 2)
        w, d, n = (48.91, 12.29, 32) if side % 2 == 0 else (24.58, 24.455, 16)
        g = t.child(-d, 0)
        ground(g, w, 9.64)
        if side == 2:
            door(g, "LANDMARK PINNACLE", 10.3)
        for a, b, levels in [(9.64, 81.39, 25), (85.87, 166.23, 28), (170.79, 225.78, 18)]:
            flats(g, w, a, b, levels, n)
        for z, h in ((5.205, 4.42), (81.39, 4.48), (166.23, 4.56)):
            if z > 6:
                panel(g, 0, 0, z, w, h, 20)
            for j in range(n):
                v = (j / n - 0.5) * w
                block(g, 0.008, v, z, 0.09, 0.201, h, STEEL)
                panel(g, -0.048, v + w / (2 * n), z + h - 0.36, w / n - 0.186, 0.076, LIGHT)
            for v in (0, h - 0.212):
                block(g, 0.089, 0, z + v, w, 0.343, 0.199, SILVER)
        if side % 2:
            for s in (-1, 1):
                y = s * w / 6
                block(g, 0.063, y, 0.128, 0.86, 0.586, 232.859, BLACK)
                for q in (-1, 1):
                    block(g, -0.516, y + 0.401 * q, 0.145, 0.105, 0.107, 232.449, GREY)
        for z in (82.28, 167.04, 232.889):
            g.block(-0.107, w * 0.497, z, 0.467, 0.779, 0.116, 219)
        # The parapet screens the two open roof gardens. Edge beams across
        # the shorter sides terminate at the recessed lift housing.
        panel(g, 0, 0, 225.78, w, 7.42, TINT)
        for j in range(n):
            block(g, 0.071, (j / n - 0.5) * w, 225.78, 0.089, 0.228, 7.411, DARK)
        for z in (225.78, 230.019, 232.981):
            block(g, 0.073, 0, z, w, 0.303, 0.214, DARK)
    f.block(0, 0, 225.12, 24.59, 48.924, 0.716, 106)
    f.block(0, 0, 225.811, 8.11, 32.427, 6.863, GREY)
    for s in (-1, 1):
        g = f.child(0, 0, pi if s > 0 else 0)
        for j in range(-3, 4):
            y = j * 4.738
            g.block(-8.183, y, 232.372, 8.187, 0.201, 0.571, DARK)
            g.block(-4.163, y, 226.223, 0.215, 4.604, 5.611, 48)
            g.block(-8.112, y, 225.84, 7.943, 0.042, 0.015, 229)
            if j % 2:
                planter(g.child(-6.18, y), 225.83)
            else:
                table(g.child(-8.41, y), 225.833)
        # Two low grilles over the lift core, inside the perimeter screen.
        for j in (4.16, 12.03):
            g.block(0, j, 232.674, 6.88, 6.69, 0.143, DARK)
            for k in range(-12, 13):
                g.block(0, j + k * 0.263, 232.806, 6.729, 0.118, 0.061, STEEL)
        roof_plant(g, 0, 20.39, 225.755)
        g.block(0, 19.765, 232.367, 0.229, 9.087, 0.576, DARK)
    garden()


def garden():
    # Pocket park slopes down from the south. Stepped seating along the
    # pedestrian side and a slim north-facing curtain wall below the lawn.
    g = Frame(4124.18, -832.04, -0.0875, key=55805)
    prism(sh.Polygon(PARK), 0.072, 0.163, 105, g.key)
    for j in range(26):
        d = j * 0.842
        width = 21.95 - 0.63 * d
        h = 4.872 - d * 0.124
        x = -9.51 + width / 2
        g.block(x, d + 0.421, 0.159, width, 0.843, h - 0.169, TINT)
        g.block(x, d + 0.427, h - 0.182, width + 0.276, 0.849, 0.208, STEEL)
        g.block(x, d + 0.425, h + 0.026, width - 0.19, 0.824, 0.092, 49)
        g.block(-9.57, d + 0.417, 0.241, 0.124, 0.057, h + 0.945, DARK)
        g.block(-9.661, d + 0.415, h + 1.024, 0.109, 0.873, 0.081, STEEL)
        if j < 23:
            g.block(-10.471, d + 0.419, 0.135, 1.59, 0.844, 4.694 - 0.201 * j, 106)
    for j in range(14):
        g.block(-8.891 + j * 1.471, -0.084, 0.141, 0.109, 0.181, 4.62, GREY)
    p = g.child(-10.661, -0.853, pi / 2)
    p.block(0, 0, 0.133, 0.452, 1.113, 5.967, BLACK)
    for i, c in enumerate("LANDMARK PINNACLE"):
        if c != " ":
            letters(p, c, -0.246, 0, 5.628 - i * 0.293, 0.198, 0.227, LIGHT, weight=0.114)


def bank_street():
    f = BANK

    # Trading plates project over a recessed retail arcade. The west curtain
    # follows the raking columns and becomes vertical again above level 23.
    def west(z):
        return -13.391 - 22.59 * max(0, 1 - z / 109.14) ** 2.302

    f.block(0, 0, 0.049, 62.78, 49.88, 7.491, DARK)
    f.block(0, 0, 7.518, 72.816, 57.715, 18.318, OFFICE)
    for side in range(4):
        w, d = (57.772, 36.421) if side % 2 == 0 else (72.843, 28.898)
        g = f.child(0, 0, side * pi / 2).child(-d, 0)
        ground(g.child(3.921, 0), w - 7.803, 7.561)
        if side == 3:
            door(g.child(3.921, 0), "ONE BANK STREET", 11.065)
        for j in range(-4, 5):
            g.lathe(1.802, j * w * 0.106, [(0.122, 0.492), (7.52, 0.533)], STEEL, 10)
        for j in range(-16, 17):
            block(g, 0.084, j * w * 0.031, 7.515, 0.113, 0.241, 18.312, STEEL)
        for z in (7.464, 13.562, 19.591, 25.603):
            block(g, 0.051, 0, z, w, 0.289, 0.231, GREY)
        block(g, 0.012, 0, 7.422, w, 0.34, 0.058, LIGHT)
    # Reflective five-storey atria above the terrace, lined fins at the crown.
    levels = [25.829 + j * 4.06 for j in range(29)] + [142.9]
    for index, z in enumerate(levels[:-1]):
        h = levels[index + 1]
        a, b = west(z), west(h)
        mat = OFFICE if z < 125 else MIRROR
        f.face((a, -28.821, z), (a, 28.821, z), (b, 28.821, h), (b, -28.821, h), mat)
        for j in range(-19, 20):
            y = j * 1.511
            f.rail(
                (a - 0.081, y, z),
                (b - 0.081, y, h - 0.014),
                0.142 if z < 124 else 0.243,
                STEEL if j % 2 == 0 else GREY,
            )
            if z > 124:
                f.rail((a - 0.251, y + 0.123, z), (b - 0.251, y + 0.123, h - 0.014), 0.211, DARK)
        f.block(a - 0.137, 0, z, 0.119, 57.594, 0.109, GREY)
        for s in (-1, 1):
            y = s * 28.821
            f.face((a, y, z), (36.386, y, z), (36.386, y, h), (b, y, h), mat)
            f.rail((a, y, z), (b, y, h - 0.009), 0.916, SILVER)
            f.block((a + 36.386) / 2, y, z, 36.386 - a, 0.173, 0.121, STEEL)
            for j in range(28):
                x = 35.611 - j * 1.781
                f.block(x, y, z, 0.129, 0.23, h - z - 0.014, STEEL)
    f.block(36.298, 0, 25.82, 0.214, 57.659, 117.021, OFFICE)
    for j in range(-19, 20):
        f.block(36.415, j * 1.501, 25.833, 0.167, 0.114, 117.044, STEEL)
    f.block(11.388, 0, 141.899, 49.759, 57.814, 1.0, GREY)
    f.block(-13.365, 0, 142.241, 0.582, 58.271, 0.659, SILVER)
    for s in (-1, 1):
        for k in range(4):
            roof_plant(f, -6.71 + 10.29 * k, s * 16.221, 141.311)
        for j in range(3):
            planter(f.child(-33.16, s * (4 + 7.67 * j)), 25.838)
        f.block(-34.146, s * 26.71, 25.84, 4.181, 0.363, 1.31, TINT)
    g = f.child(-13.917, -22.134)
    for i, m in enumerate((205, 184)):
        g.block(-0.018, 0, 133.916 + i * 1.898, 0.207, 4.107, 1.892, m)
    g.block(-0.141, 0, 135.681, 0.047, 3.576, 0.182, LIGHT)


def quay(a, b):
    g, w = wall(a, b, 55806)
    n = round(w / 1.873)
    g.block(0.037, 0, -1.731, 0.362, w, 1.947, 106)
    for j in range(n):
        y = w * (j / n - 0.5)
        g.block(0.061, y, 0.145, 0.124, 0.121, 1.201, DARK)
        g.block(0.061, y, 0.162, 0.241, 0.253, 0.254, STEEL)
        g.block(0.047, y + w / (2 * n), 0.167, 0.392, w / n - 0.024, 0.113, 106)
    for h in (0.477, 0.743, 0.981, 1.314):
        g.block(0.061, 0, h, 0.077, w, 0.069, STEEL if h > 1 else DARK)
    if w > 20:
        for s in (-1, 1):
            t = g.child(0.051, s * w * 0.311)
            for j in range(24):
                a = tau * j / 24
                b = a + tau / 24
                t.rail(
                    (0.213, 0.371 * sin(a), 0.821 + 0.371 * cos(a)),
                    (0.213, 0.371 * sin(b), 0.821 + 0.371 * cos(b)),
                    0.106,
                    226 if j % 6 else 206,
                )


def run():
    newfoundland()
    pinnacle()
    bank_street()
    for a, b in [
        ((4140.69, -644.76), (4143.88, -613.928)),
        ((4160.80, -648.58), (4157.8, -664.44)),
        ((4123.85, -764.092), (4208.21, -778.39)),
        ((4146.1, -815.18), (4127.85, -789.01)),
    ]:
        quay(a, b)
    for j in range(-5, 6):
        g = BANK.child(j * 6.111, -34.781)
        if j % 2:
            planter(g.child(0, 0, pi / 2), 0.14)
        else:
            for k in range(6):
                g.block(0, k * 0.116, 0.604, 3.067, 0.107, 0.093, OAK)
            for x in (-1.199, 1.199):
                g.block(x, 0.303, 0.139, 0.193, 0.538, 0.492, DARK)
            g.block(0, 0.32, 0.158, 3.341, 0.857, 0.174, 106)
            g.block(0, 0.017, 0.502, 2.598, 0.059, 0.044, LIGHT)
            for k in range(3):
                g.block(0, 0.639 + 0.047 * k, 0.771 + 0.108 * k, 3.067, 0.101, 0.099, OAK)
            for x in (-1.281, 1.281):
                g.rail((x, 0.536, 0.567), (x, 0.755, 1.05), 0.057, DARK)


CAMERAS = [
    ("West India Docks", (3761, -680, 117), (4128, -717, 116), 46),
    ("Newfoundland", (4285, -654, 79), (4124, -635, 98), 74),
    ("Eden Dock", (4146.33, -652.06, 2.063), (4133.11, -645.76, 8.09), 61),
    ("Landmark Pinnacle", (4147, -836, 258), (4095, -804, 220), 48),
    ("South Dock promenade", (4190, -771, 2.53), (4136, -758, 10.3), 58),
]
