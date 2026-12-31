"""Electric Avenue from Brixton Road across Electric Lane. See Tests/Electric.md."""

from math import atan2, cos, dist, pi, sin
from random import Random

from bank_forms import Frame
from lettering import letters
from mesh import tri
from pancras import adjacent
from wren import block, panel

CAMERAS = [
    ("Bonanza Stores", (-2114.32, -5313.1, 6.98), (-2107.65, -5300.7, 9.37), 84),
    ("Market pitches", (-2117.17, -5308.27, 1.81), (-2111.25, -5311.3, 1.83), 56),
    ("Electric Lane", (-2045.6, -5311.12, 3.35), (-2031.87, -5317.54, 5.44), 62),
]
WHITE, BLACK, STEEL, RED, GREEN, BLUE, GOLD = 222, 205, 227, 226, 224, 215, 217
STOCK, BRICK, CLAY, SLATE, STONE, LAMP = 197, 174, 196, 221, 171, 193

# OSM way, starting vertex, shop legend, paint, architecture, bays, display.
# +x into the wall, -y along the footprint edge. Leave the Africa Shopping
# Centre and its projected shop in outer-fronts.json entirely as supplied.
ROWS = (
    (321544992, 2, "ICELAND", RED, "bonanza", 10, "store"),
    (321544972, 2, "BOOTS", BLUE, "boots", 11, "store"),
    (325581040, 0, "GREGGS", BLUE, "stock", 3, "bake"),
    (325581042, 0, "K M QUALITY FOOD AND MEAT", 184, "stock", 5, "meat"),
    (325581039, 0, "FAZAL STORES", GREEN, "stock", 2, "food"),
    (325581041, 0, "GULLUS", 188, "stock", 2, "store"),
    (325581036, 0, "A1 SUPERSTORE", RED, "stock", 2, "food"),
    (325581045, 0, "SARWAR", 183, "stock", 2, "store"),
    (325581044, 2, "ONE POUND SHOP", 215, "stock", 3, "goods"),
    (325581038, 2, "BRIXTON FOODS", 184, "works", 4, "food"),
    (325581037, 2, "BEAUTY WORLD", 223, "works", 3, "goods"),
    (184724446, 2, "WING TAI", RED, "works", 3, "food"),
    (325568664, 3, "AZIZ CASH AND CARRY", GREEN, "works", 4, "food"),
    (187715798, 3, "MAGENTA", 223, "anne", 3, "goods"),
    (301006428, 0, "", 185, "anne", 5, "store"),
    (325568669, 2, "DANNYS GREENGROCERS", 183, "mansard", 2, "food"),
    (325568661, 4, "A K HALAL MEAT", RED, "mansard", 2, "meat"),
    (325568671, 4, "HALABJA", 184, "mansard", 2, "food"),
)


def edge(a, b, key):
    return Frame(
        (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[0] - a[0], a[1] - b[1]), key=key
    ), dist(a, b)


def sash(f, y, z, width, height, kind, index):
    w, h = width, height
    plain = kind in ("boots", "works")
    trim = WHITE if kind != "works" else 204
    glass = (235, 142, 165, 207, 143, 235, 142)[index % 7]
    block(f, -0.065, y, z - 0.031, w + 0.205, 0.074, h + 0.108, 178)
    panel(f, -0.146, y, z, w, h, glass)
    for s in (-1, 1):
        block(
            f, -0.131, y + s * (w / 2 + 0.025), z - 0.026, 0.087, 0.09, h + 0.097, trim
        )
        if not plain:
            block(
                f,
                -0.061,
                y + s * (w / 2 + 0.117),
                z - 0.07,
                0.137,
                0.23,
                h + 0.188,
                STONE if kind == "anne" else WHITE,
            )
            block(
                f,
                -0.089,
                y + s * (w / 2 + 0.116),
                z + h - 0.057,
                0.208,
                0.252,
                0.121,
                WHITE,
            )
    for t in (0, 0.493, 0.985):
        block(f, -0.15, y, z + t * h, w + 0.082, 0.062, 0.059, trim)
    if plain:
        for s in (-1, 1):
            panel(f, -0.178, y + s * w / 6, z, 0.029, h, trim)
            panel(f, -0.18, y, z + (0.496 + s * 0.25) * h, w, 0.032, trim)
    elif index % 3:
        panel(f, -0.174, y, z + 0.501 * h, 0.034, 0.48 * h, WHITE)
    block(
        f,
        -0.052,
        y,
        z - 0.116,
        w + (0.203 if plain else 0.516),
        0.227 if plain else 0.346,
        0.111,
        trim,
    )
    if plain:
        if kind == "boots":
            for j in range(-5, 6):
                panel(
                    f, -0.121, y + j * w * 0.103, z + h + 0.091, w * 0.098, 0.185, CLAY
                )
        return
    top = z + h + 0.066
    block(f, -0.055, y, top, w + 0.376, 0.241, 0.151, WHITE)
    block(f, -0.05, y, top + 0.136, w + 0.526, 0.31, 0.081, STONE)
    if kind == "anne":
        block(f, -0.039, y, top + 0.108, 0.226, 0.341, 0.302, STONE)
    else:
        # Shallow segmental hoods alternate with raking pediments.
        rise = 0.327 if kind == "mansard" else 0.267
        span = w * 0.5 + 0.229
        parts = 8 if index % 3 == 0 and kind != "mansard" else 2
        for j in range(parts):
            a, b = [2 * (j + i) / parts - 1 for i in (0, 1)]
            u, v = [
                (-0.303, y + span * t, top + 0.215 + rise * (1 - t * t)) for t in (a, b)
            ]
            f.face(
                (-0.182, u[1], top + 0.18),
                (-0.182, v[1], top + 0.18),
                (-0.182, v[1], v[2]),
                (-0.182, u[1], u[2]),
                STONE,
            )
            f.rail(u, v, 0.091, WHITE)
        if kind in ("bonanza", "mansard"):
            f.disk(-0.264, y, top + 0.281, 0.082, WHITE, 10)


def lantern(f, y):
    block(f, -0.061, y, 4.89, 0.135, 0.117, 0.519, BLACK)
    f.rail((-0.14, y, 5.31), (-1.05, y, 5.31), 0.064, BLACK)
    f.rail((-0.148, y, 5.01), (-0.708, y, 5.314), 0.036, BLACK)
    f.lathe(
        -0.978,
        y,
        [(5.028, 0.242), (5.103, 0.221), (5.194, 0.068), (5.35, 0.044)],
        BLACK,
        10,
    )
    f.lathe(-0.978, y, [(4.885, 0.059), (4.935, 0.109), (5.032, 0.123)], LAMP, 10)


def upper(f, w, kind, n):
    top = {
        "bonanza": 14.24,
        "boots": 9.86,
        "stock": 10.69,
        "works": 6.8,
        "mansard": 10.77,
        "anne": 16.3,
    }[kind]
    surface = {
        "bonanza": STOCK,
        "boots": BRICK,
        "works": 173,
        "stock": STOCK,
        "mansard": CLAY,
        "anne": 196,
    }[kind]
    if top > 9.86 and kind != "anne":
        # Give the extra portion above the retained district roof a back and a lid.
        f.block(0.979, 0, 9.837, 2.099, w, top - 9.837, surface)
    block(f, 0.018, 0, 3.91, w, 0.113, top - 3.91, surface)
    for z, d, h, m in [
        (3.907, 0.247, 0.154, STONE),
        (top - 0.343, 0.189, 0.186, surface),
        (top - 0.162, 0.313, 0.194, STONE),
    ]:
        block(f, 0.031, 0, z, w, d, h, m)
    if kind == "boots":
        # Stepped eastern return above the pharmacy.
        f.block(1.76, w * 0.314, 9.826, 3.693, w * 0.372, 2.974, BRICK)
        block(f, 0.041, w * 0.314, 12.742, w * 0.372, 0.297, 0.128, STONE)
    pitch = w / n
    floors = {
        "bonanza": 3,
        "boots": 2,
        "stock": 2,
        "works": 1,
        "mansard": 2,
        "anne": 4,
    }[kind]
    for i in range(n):
        y = (i + 0.5) * pitch - w / 2
        count = floors + int(kind == "boots" and i >= n - 4)
        for storey in range(count):
            height = 1.834 if kind == "boots" else 1.53 if kind == "works" else 2.012
            z = 4.41 + storey * (
                3.276 if kind == "bonanza" else 2.78 if kind == "boots" else 2.951
            )
            width = min(pitch * 0.63, 1.183 if kind == "boots" else 1.41)
            if kind == "works":
                width = pitch - 0.326
            sash(f, y, z, width, height, kind, i + storey * 2 + f.key)
        if kind in ("stock", "bonanza", "mansard", "anne"):
            for j in range(5):
                block(
                    f,
                    -0.083,
                    y + (j - 2) * pitch / 5,
                    top - 0.441,
                    0.127,
                    0.152,
                    0.116,
                    CLAY,
                )
            if i % 2 == 0:
                block(
                    f, -0.076, y - 0.45 * pitch, 4.022, 0.191, 0.104, top - 4.106, CLAY
                )
    if kind in ("stock", "bonanza", "mansard", "anne"):
        for j in range(floors):
            block(
                f,
                -0.085,
                0,
                6.187 + j * (3.276 if kind == "bonanza" else 2.951),
                w,
                0.027,
                0.075,
                WHITE,
            )
    for y in [w * 0.437, -w * 0.407] if w > 20 else [w / 2 - 0.138]:
        f.rail((-0.244, y, 4.01), (-0.244, y, top - 0.171), 0.091, 178)
        for j in range(floors):
            block(f, -0.084, y, 4.12 + j * 2.8, 0.13, 0.232, 0.072, 178)
    if kind == "mansard":
        # One lead cheek, a hipped dormer and party chimney per shop.
        for sign in (-1, 1):
            f.face(
                (0.041, 0, top),
                (0.041, sign * w / 2, top),
                (2.086, sign * w / 2, top + 2.37),
                (2.086, 0, top + 2.37),
                SLATE,
            )
            f.face(
                (2.086, 0, top + 2.37),
                (2.086, sign * w / 2, top + 2.37),
                (5.48, sign * w / 2, 9.86),
                (5.48, 0, 9.86),
                SLATE,
            )
            tri(
                f.p(0.041, sign * w / 2, top),
                f.p(2.086, sign * w / 2, top + 2.37),
                f.p(5.48, sign * w / 2, 9.86),
                STOCK,
                f.key,
            )
        f.block(1.033, 0, top, 1.446, 1.94, 1.329, STONE)
        f.block(1.011, 0, top + 1.302, 1.683, 2.185, 0.152, SLATE)
        panel(f, 0.294, 0, top + 0.109, 1.635, 1.072, 235)
        for y in (-0.505, 0, 0.505):
            block(f, 0.319, y, top + 0.101, 0.063, 0.087, 1.108, WHITE)
        f.block(2.36, w * 0.424, 10.603, 1.059, 0.53, 3.938, STOCK)
        f.block(2.36, w * 0.424, 14.357, 1.222, 0.729, 0.155, CLAY)
        for i in (-1, 0, 1):
            f.lathe(
                2.36 + i * 0.346,
                w * 0.424,
                [(14.51, 0.129), (14.957, 0.101), (15.01, 0.121)],
                CLAY,
                8,
            )
    if w > 6.1:
        lantern(f, w / 2 - 0.247)
        if w > 20:
            lantern(f, -w * 0.196)


def tower():
    f = Frame(-2112.15, -5298.88, 0, key=55938)
    f.lathe(
        0,
        0,
        [(3.87, 3.338), (13.884, 3.338), (14.103, 3.502), (14.316, 3.498)],
        STOCK,
        24,
    )
    for i in range(7):
        g = f.child(0, 0, (i - 0.47) * pi / 12)
        for j in range(3):
            z = 4.379 + j * 3.276
            block(g, -3.304, 0, z - 0.11, 0.903, 0.133, 0.132, WHITE)
            panel(g, -3.371, 0, z + 0.049, 0.782, 1.968, 235 if i % 2 else 165)
            for t in (0, 0.991, 1.995):
                block(g, -3.329, 0, z + t, 0.848, 0.131, 0.074, WHITE)
            block(g, -3.309, 0.411, z, 0.11, 0.17, 2.088, WHITE)
            block(g, -3.282, 0, z + 2.049, 0.919, 0.236, 0.211, WHITE)
            if i % 3 == 1:
                for k in range(-3, 4):
                    g.rail(
                        (-3.521, 0, z + 2.28),
                        (-3.522, k * 0.09, z + 2.678 - 0.012 * k * k),
                        0.078,
                        WHITE,
                    )
    for j in range(32):
        g = f.child(0, 0, j * pi / 16)
        g.lathe(
            -3.206,
            0,
            [(14.259, 0.152), (14.46, 0.085), (14.78, 0.131), (14.968, 0.096)],
            CLAY,
            6,
        )
    f.lathe(0, 0, [(14.94, 3.414), (15.07, 3.416)], CLAY, 32)
    profile = [
        (14.29, 2.916),
        (15.771, 2.71),
        (16.24, 2.289),
        (19.29, 1.554),
        (22.248, 0.247),
    ]
    f.lathe(0, 0, profile, 221, 8)
    for j in range(8):
        g = f.child(0, 0, j * pi / 4)
        for (z, r), (t, q) in adjacent(profile):
            g.rail((r, 0, z), (q, 0, t), 0.111, 213)
    f.lathe(0, 0, [(22.216, 0.252), (22.42, 0.129), (23.175, 0.038)], 181, 8)


def canopy(f, w, paint, kind):
    if kind == "bonanza":
        block(f, 0.02, 0, 3.131, w, 2.293, 0.244, WHITE)
        block(f, -2.264, 0, 3.337, w, 0.102, 0.138, STEEL)
        for j in range(8):
            y = (j - 3.5) * w / 8
            block(f, -0.1, y, 3.091, 0.046, 2.173, 0.065, 173)
            block(f, -1.636, y, 3.043, 0.239, 0.365, 0.064, BLACK)
            block(f, -1.676, y, 3.024, 0.154, 0.284, 0.026, LAMP)
        return
    round_top = kind in ("works", "mansard")
    r = w / 2 - 0.146
    path = (
        [
            (-0.257 - 1.086 * sin(j * pi / 12), 2.478 + 0.632 * cos(j * pi / 12))
            for j in range(7)
        ]
        if round_top
        else [(-0.241, 3.109), (-1.323, 2.503)]
    )
    for sign in (-1, 1):
        y = r * sign
        for (x, z), (u, v) in adjacent(path):
            tri(f.p(-0.26, y, 2.455), f.p(x, y, z), f.p(u, y, v), paint, f.key)
        f.rail((-0.213, y, 2.204), (-1.286, y, 2.476), 0.051, STEEL)
    for (x, z), (u, v) in adjacent(path):
        f.face((x, -r, z), (x, r, z), (u, r, v), (u, -r, v), paint)
        if round_top:
            f.rail((x, -r, z), (x, r, z), 0.025, paint)
    x, z = path[-1]
    block(f, x, 0, z - 0.207, r * 2, 0.031, 0.211, paint)
    panel(f, x - 0.046, 0, z - 0.175, r * 2, 0.028, WHITE)
    block(f, -0.318, 0, 2.941, w * 0.671, 0.094, 0.073, 193)


def crate(f, y, z, kind, seed):
    rng = Random(seed)
    frame = (180, 183, 185, 186, 204)[seed % 5]
    block(f, -0.299, y, z, 0.616, 0.522, 0.235, frame)
    for j in range(3):
        panel(
            f,
            -0.828,
            y,
            z + 0.017 + 0.074 * j,
            0.567,
            0.032,
            187 if frame == 180 else 229,
        )
    block(f, -0.309, y, z + 0.222, 0.629, 0.541, 0.039, frame)
    panel(f, -0.86, y, z + 0.102, 0.142, 0.073, WHITE)
    if kind in ("food", "meat"):
        for j in range(4):
            for i in range(3):
                x = -0.394 - j * 0.118
                u = y + (i - 1) * 0.165 + rng.uniform(-0.014, 0.014)
                m = (43, 49, 44, 48, 45, 15, 44)[seed % 7] if kind == "food" else 189
                f.lathe(
                    x,
                    u,
                    [
                        (z + 0.224, 0.041),
                        (z + 0.286, 0.068),
                        (z + rng.uniform(0.314, 0.356), 0.033),
                    ],
                    m,
                    5,
                )
    else:
        for j in range(5):
            u = y + (j - 2) * 0.113
            h = rng.uniform(0.147, 0.273)
            m = rng.choice([217, 226, 224, 223, 185, 222, 87])
            block(f, -0.663, u, z + 0.245, 0.104, 0.137, h, m)
            block(f, -0.69, u, z + 0.24 + h, 0.061, 0.067, 0.047, BLACK)
            panel(f, -0.809, u, z + 0.284, 0.094, 0.067, WHITE)


def shop(f, w, name, paint, kind, stock):
    big = kind in ("boots", "bonanza")
    trim = STEEL if big or stock == "meat" else paint
    block(f, 0.013, 0, 0.102, w, 0.127, 3.872, trim)
    count = max(2, round(w / 1.357))
    pitch = (w - 0.238) / count
    door = 1 if count < 7 else count // 3
    for i in range(count):
        y = (i - (count - 1) * 0.5) * pitch
        entry = i == door or (big and i == door + 1)
        z = 0.209 if entry else 0.543
        panel(f, -0.131, y, z, pitch - 0.034, 2.997 - z, 245 if entry else 231)
        block(f, -0.066, y - pitch * 0.5, 0.162, 0.078, 0.179, 2.903, trim)
        block(f, -0.087, y, 2.39, pitch - 0.019, 0.171, 0.106, trim)
        block(f, -0.096, y, z - 0.082, pitch - 0.021, 0.215, 0.091, STEEL)
        if entry:
            block(f, -0.034, y, 0.104, pitch - 0.031, 0.509, 0.088, STONE)
            side = (-1 if i == door else 1) * (pitch * 0.5 - 0.174)
            block(f, -0.155, y + side, 0.91, 0.053, 0.179, 0.571, STEEL)
            panel(f, -0.155, y, 1.453, pitch - 0.085, 0.079, paint)
        elif big:
            # Store window graphics, with a striped header over the lower display.
            if i % 5 in (0, 3):
                panel(f, -0.168, y, 0.84, pitch * 0.78, 1.185, WHITE)
                panel(f, -0.179, y, 0.88, pitch * 0.715, 1.099, paint if i % 2 else 188)
                f.disk(-0.191, y, 1.571, 0.225, WHITE, 16)
                for j in range(3):
                    panel(
                        f,
                        -0.196,
                        y,
                        1.027 + j * 0.078,
                        (0.369, 0.53, 0.624)[j],
                        0.037,
                        WHITE,
                    )
            panel(f, -0.162, y, 2.627, pitch - 0.117, 0.14, paint)
        elif stock != "store" and i % 3 != 0:
            block(
                f,
                -0.182,
                y,
                0.125,
                1.214,
                0.618,
                0.575,
                180 if stock != "meat" else STEEL,
            )
            for j in (-1, 1):
                crate(f, y + j * 0.316, 0.688, stock, i * 9 + j + f.key)
            if stock == "goods":
                for j in (-1, 1):
                    crate(f, y + j * 0.316, 1.235, stock, i * 11 + j + f.key)
                for j in (-0.581, 0.581):
                    block(f, -0.343, y + j, 0.674, 0.041, 0.055, 0.607, BLACK)
                block(f, -0.295, y, 1.206, 1.243, 0.522, 0.031, STEEL)
    for s in (-1, 1):
        block(
            f,
            -0.018,
            s * (w / 2 - 0.113),
            0.124,
            0.226,
            0.301,
            3.778,
            STONE if big else trim,
        )
    block(f, -0.075, 0, 3.055, w - 0.027, 0.257, 0.866, paint)
    block(f, -0.032, 0, 3.887, w, 0.358, 0.091, STEEL)
    block(f, -0.051, 0, 3.024, w, 0.315, 0.078, 178)
    if name:
        h = min(0.435, w * 0.864 / (len(name) * 0.916))
        for y in (-w * 0.298, w * 0.249) if big else (0,):
            letters(
                f,
                name,
                -0.353,
                y,
                3.541 - h * 0.5,
                min(w * 0.841, h * len(name) * 1.12),
                h,
                193 if big else WHITE,
                weight=0.146,
            )
            if name == "BOOTS":
                f.disk(-0.341, y, 3.537, 0.424, 185, 22)
            if name == "GREGGS":
                for p in (-0.11, 0.11):
                    for q in (-0.11, 0.11):
                        panel(f, -0.356, 1.91 + p, 3.449 + q, 0.181, 0.181, GOLD)
    if kind not in ("boots", "anne") and name != "GREGGS":
        canopy(f, w, paint, kind)
    if name and (
        big or name in ("GREGGS", "FAZAL STORES", "DANNYS GREENGROCERS", "MAGENTA")
    ):
        # Double-sided hanging signs, proud of the fascia.
        y = w * 0.5 - 0.697
        block(f, -0.117, y, 4.32, 0.096, 1.378, 0.077, BLACK)
        for u in (-0.655, -1.242):
            f.rail((u, y, 4.33), (u, y, 4.023), 0.039, BLACK)
        block(f, -0.383, y, 3.445, 0.127, 1.11, 0.606, paint)
        for s in (-1, 1):
            g = f.child(-0.935, y, -s * pi / 2)
            letters(
                g, name.split()[0], -0.077, 0, 3.667, 0.882, 0.159, WHITE, weight=0.135
            )


def pitches():
    # Match the stall counter coordinates in localities.market. Electric Lane
    # crosses the old arrangement at pitches 14–15, so leave these as found.
    rng = Random(731)
    for j in (0, 1, 2, 3, 4, 6, 7, 8, 10, 11, 12, 13, 16, 17, 18, 19, 20, 21):
        x = -2113.64 + j * 4.287
        side = -1 if j % 5 < 3 else 1
        y = -5313.06 + 0.084 * max(0, -2062 - x) + side * 3.41
        g = Frame(
            x, y, (-0.081 if x < -2062 else 0) + (pi if side < 0 else 0), key=55940 + j
        )
        f = g.child(0, 0, pi / 2)
        for sign in (-1, 1):
            f.rail((-0.782, sign * 1.948, 2.308), (0, sign * 1.948, 2.711), 0.037, 227)
            f.rail((-0.521, sign * 1.948, 2.308), (0, sign * 1.948, 1.881), 0.031, 227)
            block(
                f,
                -0.685,
                sign * 1.329,
                0.213,
                0.842,
                0.046,
                0.51,
                183 if j % 2 else 186,
            )
            for k in range(4):
                panel(f, -0.746, sign * 1.329, 0.249 + k * 0.122, 0.806, 0.052, 180)
        block(f, 0.047, 0, 2.653, 3.919, 0.088, 0.082, 204)
        block(f, -0.552, 0, 2.42, 2.817, 0.056, 0.036, LAMP)
        for s in (-1, 1):
            f.rail((-0.559, 1.258 * s, 2.42), (-0.559, 1.258 * s, 2.527), 0.024, BLACK)
        # Hanging stock, scales, trays of fruit brought out to the aisle.
        if j in (1, 3, 7, 11, 13, 17, 19):
            block(f, 0.52, 0, 2.437, 3.733, 0.046, 0.049, STEEL)
            for k in range(8):
                u = (k - 3.5) * 0.441
                z = rng.uniform(1.486, 1.691)
                colour = rng.choice((184, 46, 215, 224, 217, 228, 223, 222))
                for s in (-1, 1):
                    f.rail(
                        (0.475, u, 2.45),
                        (0.475, u + s * 0.135, z + 0.432),
                        0.025,
                        BLACK,
                    )
                block(f, 0.534, u, z, 0.374, 0.174, 0.494, colour)
                block(f, 0.374, u, z + 0.024, 0.301, 0.067, 0.207, 205)
                panel(f, 0.293, u, z + 0.171, 0.281, 0.021, WHITE)
                panel(f, 0.328, u, z + 0.359, 0.091, 0.048, WHITE)
        if j % 3 == 0:
            for i in range(3):
                u = (i - 1) * 0.66
                crate(f.child(-0.481, 0), u, 0.141, "food", i + j)
        if j % 3 != 1:
            v = 1.26 * side
            f.disk(-0.122, v, 2.172, 0.174, 204, 16)
            f.disk(-0.135, v, 2.172, 0.139, WHITE, 16)
            f.rail((-0.144, v, 2.172), (-0.144, v + 0.049, 2.287), 0.017, BLACK)
            for s in (-1, 1):
                f.rail(
                    (-0.01, v + s * 0.17, 1.995),
                    (-0.014, v + s * 0.237, 1.653),
                    0.012,
                    227,
                )
            f.lathe(0, v, [(1.585, 0.133), (1.661, 0.255)], 227, 12)


def setts():
    # Ends of transverse bands follow the changing angle of each shop row.
    # Break at the two kerbs of Electric Lane, retaining the crossing surface.
    west = [
        ((-2117.45, -5314.817), (-2115.34, -5301.264)),
        ((-2088.68, -5317.2), (-2087.87, -5304)),
        ((-2053.51, -5319.64), (-2051.48, -5306.8)),
    ]
    east = [
        ((-2042.75, -5319.18), (-2041.08, -5305.44)),
        ((-2025.17, -5318.421), (-2024.09, -5305.5)),
    ]
    for row in (west, east):
        for (a, b), (c, d) in adjacent(row):
            angle = atan2(c[1] - a[1], c[0] - a[0]) % pi
            f = Frame(0, 0, 0, key=61000 + round(360 * angle / pi))

            def lerp(p, q, t):
                return tuple(x + t * (y - x) for x, y in zip(p, q))

            def pt(u, v, z=0.147, a=a, b=b, c=c, d=d):
                return (*lerp(lerp(a, b, v), lerp(c, d, v), u), z)

            stops = [0, 0.162, 0.18, 0.332, 0.349, 0.651, 0.668, 0.82, 0.838, 1]
            for i, (lo, hi) in enumerate(adjacent(stops)):
                f.face(
                    pt(0, lo), pt(0, hi), pt(1, hi), pt(1, lo), 106 if i % 2 else 111
                )
            for j in range(1, round(dist(a, c) / 4)):
                u = 4 * j / dist(a, c)
                for v in (0.162, 0.82):
                    f.face(
                        pt(u, v, 0.152),
                        pt(u, v + 0.018, 0.152),
                        pt(u + 0.009, v + 0.018, 0.152),
                        pt(u + 0.009, v, 0.152),
                        110,
                    )
                if j % 2 == 1:
                    g = Frame(*pt(u, 0.5)[:2], angle, key=55964)
                    g.face(
                        (-0.16, -0.227, 0.152),
                        (-0.16, 0.227, 0.152),
                        (0.16, 0.227, 0.152),
                        (0.16, -0.227, 0.152),
                        110,
                    )
                    for k in range(-3, 4):
                        g.face(
                            (k * 0.04 - 0.006, -0.213, 0.156),
                            (k * 0.04 + 0.006, -0.213, 0.156),
                            (k * 0.04 + 0.006, 0.213, 0.156),
                            (k * 0.04 - 0.006, 0.213, 0.156),
                            106,
                        )


def mouth():
    # Type G square pillar box on the Brixton Road approach.
    f = Frame(-2118.96, -5313.04, -0.193, key=55966)
    f.block(0, 0, 0.101, 0.539, 0.548, 0.249, BLACK)
    f.block(0, 0, 0.338, 0.531, 0.539, 1.036, RED)
    f.block(0, 0, 1.357, 0.56, 0.573, 0.068, 184)
    panel(f, -0.274, 0, 1.145, 0.352, 0.077, BLACK)
    block(f, -0.261, 0, 1.212, 0.394, 0.084, 0.041, RED)
    panel(f, -0.277, 0, 0.719, 0.216, 0.312, WHITE)
    for j in range(6):
        panel(f, -0.286, 0, 0.763 + 0.039 * j, 0.173, 0.012, BLACK if j != 5 else RED)
    letters(f, "E R", -0.28, 0, 0.46, 0.218, 0.102, WHITE, weight=0.134)
    for i, (a, b, paint) in enumerate(
        [
            ((-2115.51, -5299.48), (-2114.53, -5301.52), RED),
            ((-2114.53, -5301.52), (-2113.17, -5302.04), RED),
            ((-2118.03, -5314.86), (-2120.29, -5316.08), BLUE),
        ]
    ):
        g, w = edge(a, b, 55970 + i)
        block(g, 0.01, 0, 0.106, w, 0.131, 3.906, paint)
        panel(g, -0.142, 0, 0.412, w - 0.17, 2.53, 231)
        block(g, -0.096, 0, 2.42, w, 0.14, 0.087, 227)
        block(g, -0.088, 0, 3.021, w, 0.23, 0.89, paint)
        name = "ICELAND" if i < 2 else "BOOTS"
        letters(g, name, -0.345, 0, 3.32, w * 0.845, 0.26, 193, weight=0.154)
        if i == 2:
            block(g, 0.014, 0, 3.91, w, 0.129, 5.957, BRICK)
            for j in range(2):
                sash(g, 0, 4.517 + 2.781 * j, 1.173, 1.784, "boots", j)
        else:
            block(g, -0.126, 0, 3.088, w, 0.481, 0.091, WHITE)


def run():
    from district import data

    wanted = {row[0] for row in ROWS}
    plans = {row[0]: row[1][0] for row in data()["buildings"] if row[0] in wanted}
    for k, (uid, j, name, paint, kind, n, stock) in enumerate(ROWS):
        ring = plans[uid]
        f, w = edge(ring[j], ring[j + 1], 55900 + k)
        if uid == 325568664:
            # The road mitre clips the corner of the mapped inter-war shop.
            f, w = f.child(0, -0.654), w - 1.308
        upper(f, w, kind, n)
        shop(f, w, name, paint, kind, stock)
    mouth()
    tower()
    pitches()
    setts()
