"""Street walls at the BT Tower. Widths and party walls follow the north tile.
Named shops follow the extract date. Joinery and window displays are interpretations.
"""

import retail
from wren import block, panel
from lettering import letters
from carpenters import frontage as pub, corner as corner

# Brick, door ironwork and fascia are separate choices for each shop.
CLEVELAND = {
    435928171: ("66", "66", 174, 178),
    435928162: ("68", "PARADISE PIZZA", 250, 223),
    435928163: ("70", "BRAZILIAN GOURMET", 250, 251),
    435928164: ("78", "78", 174, 228),
    435928165: ("72", "CATALINAS", 255, 180),
    435928166: ("74", "ESTHETIQUE", 174, 178),
    435928167: ("82", "FISH BONE", 250, 229),
    435928168: ("80", "PASSYUNK AVENUE", 174, 228),
    435928169: ("76", "76", 250, 251),
    435928170: ("84", "84", 174, 180),
    435928172: ("56", "EFES", 250, 251),
}
MAPLE = {
    435928175: "50",
    435928179: "48",
    435928181: "46",
    435928182: "52",
    435928188: "54",
    435928176: "42",
    435928184: "44",
    439251043: "34",
    439251046: "28",
    439251053: "30",
    439251055: "32",
}
FITZROY = 31254376
EIGHT = 297281680
CHARLOTTE = 42999370
PUB = 40917016
OFFICES = {FITZROY, EIGHT, CHARLOTTE, 20292806, 297281677, 297281678, 439251040, 1083614898}
STREETS = {
    "Maple Street": "MAPLE STREET",
    "Cleveland Street": "CLEVELAND STREET",
    "Whitfield Street": "WHITFIELD STREET",
    "Fitzroy Street": "FITZROY STREET",
    "Howland Street": "HOWLAND STREET",
    "Charlotte Street": "CHARLOTTE STREET",
}


def nameplate(f, y, z, street):
    if street not in STREETS:
        return
    g = f.child(-0.36, y)
    block(g, 0, 0, z, 1.59, 0.045, 0.45, 178)
    block(g, -0.046, 0, z + 0.018, 1.554, 0.012, 0.414, 255)
    letters(g, STREETS[street], -0.064, 0, z + 0.191, 1.39, 0.155, 178, weight=0.12)
    letters(g, "W1", -0.065, 0, z + 0.036, 0.236, 0.104, 224, weight=0.14)


def sash(f, y, z, w, h, frame, brick, count):
    # Deep aperture, painted inner box and two sliding leaves.
    g = f.child(0, y)
    panel(g, -0.043, 0, z, w + 0.155, h + 0.075, 178)
    panel(g, -0.064, 0, z + 0.05, w - 0.08, h - 0.1, 201)
    for side in [-1, 1]:
        block(g, -0.044, side * (w / 2 - 0.026), z, 0.077, 0.114, h, frame)
        block(g, -0.159, side * (w / 2 + 0.026), z, 0.033, 0.036, h, frame)
    for n in (0, 0.48, 1):
        block(g, -0.049, 0, z + (h - 0.065) * n, w, 0.094, 0.069, frame)
    for j in range(1, count):
        panel(g, -0.082, (j / count - 0.5) * w, z + 0.05, 0.022, h - 0.1, frame)
    for n in (0.254, 0.736):
        panel(g, -0.086, 0, z + h * n, w - 0.07, 0.026, frame)
    block(g, 0, 0, z - 0.129, w + 0.31, 0.29, 0.128, 255)
    # Soldier course with individually tapered voussoirs.
    for j in range(9):
        u = (j / 9 - 0.5) * (w + 0.13)
        v = u + (w + 0.13) / 9 - 0.009
        g.face(
            (-0.056, u, z + h + 0.024),
            (-0.056, v, z + h + 0.024),
            (-0.056, v * 1.19, z + h + 0.254),
            (-0.056, u * 1.19, z + h + 0.254),
            brick,
        )
    if frame == 255:
        block(g, -0.061, 0, z + h + 0.255, w + 0.44, 0.19, 0.085, 255)


def shop(f, w, num, sign, trim, door):
    block(f, 0, 0, 0.195, w, 0.052, 3.66, trim)
    glazing = 231 if num in ("80", "74", "70") else 235 if len(sign) < 3 else 252
    window = retail.room(f,w,"Fitzrovia",sign,7) if len(sign)>2 else f
    if window is not f:
        glazing=120
    side = 1 if int(num) % 4 == 0 else -1
    entry = side * (w * 0.5 - 0.84)
    for y in (entry - 0.569, entry + 0.569, -w * 0.5 + 0.106, w * 0.5 - 0.106):
        block(f, -0.044, y, 0.235, 0.157, 0.127, 2.84, trim)
        for z, tw, dp in ((0.218, 0.299, 0.23), (2.79, 0.251, 0.19), (2.905, 0.37, 0.215)):
            block(f, -0.079, y, z, tw, dp, 0.113, trim)
    block(f, -0.06, entry, 0.247, 1.02, 0.014, 2.65, door)
    panel(window, -0.083, entry, 1.09, 0.85, 1.37, glazing)
    panel(window, -0.088, entry, 2.55, 0.85, 0.301, glazing)
    block(f, -0.092, entry + 0.357, 1.02, 0.043, 0.093, 0.46, 254)
    block(f, -0.084, entry, 0.723, 0.321, 0.031, 0.056, 254)
    block(f, -0.08, entry, 0.232, 1.15, 0.282, 0.06, 240)
    letters(f, num, -0.113, entry, 2.576, 0.251, 0.176, 255)
    w0 = w - 1.82
    mid = -side * 0.585
    if w0 > 0:
        n = max(2, round(w0 / 1.06))
        for j in range(n):
            y = mid + ((j + 0.5) / n - 0.5) * w0
            panel(window, -0.078, y, 0.692, w0 / n - 0.073, 2.119, glazing)
            block(f, -0.085, y - w0 / n / 2, 0.63, 0.057, 0.079, 2.26, trim)
        for z in (0.636, 2.31, 2.808):
            block(f, -0.068, mid, z, w0, 0.183, 0.062, trim)
        block(f, -0.055, mid, 0.246, w0, 0.095, 0.275, door)
    for z, d, t, m in (
        (2.994, 0.263, 0.094, trim),
        (3.097, 0.188, 0.496, trim),
        (3.61, 0.312, 0.112, trim),
        (3.729, 0.42, 0.044, 178),
    ):
        block(f, 0, 0, z, w, d, t, m)
    if len(sign) > 2:
        letters(
            f,
            sign,
            -0.211,
            0,
            3.20,
            min(w - 0.52, len(sign) * 0.27),
            0.27,
            255 if door == 251 else 254,
            weight=0.113,
            serif=trim != 224,
        )
        for y in (-0.3 * w, 0.3 * w):
            f.rail((-0.224, y, 3.665), (-0.574, y, 3.65), 0.042, 178)
            block(f, -0.44, y, 3.591, 0.45, 0.166, 0.092, 178)
            block(f, -0.471, y, 3.557, 0.367, 0.109, 0.033, 253)
    else:
        letters(f, sign, -0.207, 0, 3.18, 0.42, 0.314, 255)
    if num in ("68", "70", "80", "82", "56"):
        # Striped sloping canvas with bound edge, black supporting arms.
        for j in range(13):
            y0 = mid + w0 * (j / 13 - 0.5)
            y1 = y0 + w0 / 13
            m = trim if j % 2 == 0 or num == "80" else 255
            f.face((-0.18, y0, 2.951), (-0.18, y1, 2.951), (-1.01, y1, 2.563), (-1.01, y0, 2.563), m)
            panel(f, -1.013, (y0 + y1) * 0.5, 2.424, y1 - y0, 0.142, m)
        for side in [-1, 1]:
            y = mid + 0.482 * side * w0
            f.rail((-0.079, y, 2.176), (-1.01, y, 2.563), 0.036, 178)


def terrace(f, w, i, h, levels, street):
    business = i in CLEVELAND
    num, name, wall, trim = CLEVELAND[i] if business else (MAPLE[i], "", 250 if i % 3 else 174, 251)
    panel(f, -0.022, 0, 0.17, w, h - 0.16, wall)
    n = min(4, max(2, round(w / 2.36)))
    step = w / n
    floors = max(2, levels - 1)
    dz = (h - 4.3) / floors
    if business:
        shop(f, w, num, name, trim, trim if trim in (251, 178) else 179)
    else:
        block(f, 0, 0, 0.23, w, 0.154, 0.39, 243)
        y = (w - step) / 2
        block(f, -0.055, y, 0.25, 1.18, 0.052, 2.48, trim)
        for r in range(3):
            for k in [-1, 1]:
                block(f, -0.11, y + k * 0.247, 0.464 + r * 0.611, 0.38, 0.052, 0.466, 178)
                block(f, -0.163, y + k * 0.247, 0.499 + r * 0.611, 0.333, 0.021, 0.39, trim)
        for k in [-1, 1]:
            block(f, 0, y + k * 0.655, 0.26, 0.154, 0.22, 2.71, 255)
        block(f, 0, y, 2.93, 1.657, 0.336, 0.18, 255)
        panel(f, -0.099, y, 2.495, 1.11, 0.412, 252)
        letters(f, num, -0.194, y, 2.257, 0.228, 0.148, 254)
        for j in range(n - 1):
            c = (j + 0.5) * step - w / 2
            sash(f, c, 1.09, min(1.64, step * 0.69), 2.06, 255, 174, 3)
            for k in range(9):
                block(f, -0.39, c + (k - 4) * 0.168, 0.25, 0.024, 0.024, 0.787, 178)
            block(f, -0.375, c, 1.019, 1.45, 0.075, 0.053, 178)
    for story in range(floors):
        for j in range(n):
            y = (j + 0.5) * step - w / 2
            z = 4.43 + dz * story
            ht = dz * (0.646 if story == 0 else 0.529)
            sash(
                f,
                y,
                z,
                min(1.62, step * (0.57 if n == 3 else 0.525)),
                ht,
                255 if i % 4 else 178,
                174 if wall == 250 else 250,
                3 if story < 2 else 2,
            )
    for z, d, t, m in (
        (3.89, 0.24, 0.137, 243),
        (h - 0.487, 0.225, 0.132, 243),
        (h - 0.115, 0.19, 0.286, wall),
        (h + 0.181, 0.223, 0.083, 240),
    ):
        block(f, 0, 0, z, w, d, t, m)
    # Paired pitched roofs behind the parapet on the narrow Maple Street plots.
    if not business and w < 8:
        for k in range(2):
            x = 0.244 + 3.83 * k
            for a, b, za, zb in [(x, x + 1.85, 0, 1.24), (x + 1.85, x + 3.83, 1.24, 0)]:
                f.face(
                    (a, -w / 2, h + za), (a, w / 2, h + za), (b, w / 2, h + zb), (b, -w / 2, h + zb), 242
                )
                for y in [-w / 2, w / 2]:
                    f.face((a, y, h - 0.01), (b, y, h - 0.01), (b, y, h + zb), (a, y, h + za), wall)
            f.rail((x + 1.85, -w / 2, h + 1.24), (x + 1.85, w / 2, h + 1.24), 0.105, 241)
    if w < 9:
        g = f.child(2.11, w * 0.5 - 0.365)
        block(g, 0.45, 0, h, 0.661, 0.85, 1.61, wall)
        block(g, 0.51, 0, h + 1.61, 0.804, 0.984, 0.15, 243)
        for j in [-0.184, 0.184]:
            g.lathe(
                j,
                0,
                [(h + 1.757, 0.133), (h + 2.176, 0.116), (h + 2.21, 0.145), (h + 2.294, 0.144)],
                174,
                8,
            )
    if num in ("66", "56", "50", "34"):
        nameplate(f, -w / 2 + 1.07, 4.013, street)
    return floors * n


def entrance(f, y, width, text, mat):
    g = f.child(0, y)
    panel(g, -0.181, 0, 0.23, width, 3.69, 237)
    for u in (-0.5, -0.25, 0, 0.25, 0.5):
        block(g, -0.18, u * width, 0.24, 0.088, 0.14, 3.33, mat)
    for j in [-1, 1]:
        block(g, -0.304, j * 0.159, 1.12, 0.033, 0.09, 0.79, 254)
        block(g, -0.302, j * (width * 0.5 + 0.083), 0.232, 0.25, 0.42, 4.06, mat)
    block(g, -0.069, 0, 3.54, width + 0.69, 1.43, 0.553, mat)
    block(g, -0.36, 0, 3.503, width - 0.27, 0.149, 0.03, 253)
    letters(g, text, -1.508, 0, 3.637, min(len(text) * 0.36, width - 0.23), 0.318, 255, weight=0.094)
    block(g, -0.114, 0, 0.232, width, 0.511, 0.047, 241)


def office(f, w, i, h, levels, street):
    # 15 Fitzroy, black exposed risers. 8 Fitzroy, long stone ribbons and
    # narrow blue trims. The Charlotte Street corner changes facing at Whitfield.
    fifteen = i == FITZROY
    eight = i == EIGHT
    returns = i == CHARLOTTE and street == "Whitfield Street"
    lattice = i == CHARLOTTE and not returns
    warehouse = i in (20292806, 297281678)
    rows = max(3, levels - 1)
    n = max(2, round(w / (3.57 if eight else 3.04 if fifteen else 4.12 if lattice else 2.58)))
    pitch = w / n
    skin = 240 if eight else 241 if fifteen else 250 if returns or warehouse else 243
    frame = 178 if fifteen or lattice else 242
    ground = 4.29
    panel(f, -0.028, 0, 0.172, w, h - 0.16, skin)
    for j in range(n):
        y = (j + 0.5) * pitch - w / 2
        g = f.child(0, y, key=(i + j) % 65000)
        panel(g, -0.054, 0, 0.31, pitch - 0.083, ground - 0.32, 239 if warehouse else 237)
        block(g, -0.04, pitch * 0.5 - 0.064, 0.225, 0.136, 0.253, ground, frame)
        block(g, -0.04, 0, 0.26, pitch, 0.157, 0.156, frame)
        block(g, -0.073, 0, 3.24, pitch, 0.074, 0.076, frame)
        for a in [-0.25, 0.25]:
            panel(g, -0.107, a * pitch, 0.365, 0.045, ground - 0.384, frame)
        if (j + 1) % 6 == 0 and not warehouse and abs(y) > 4.8:
            # Projecting air intake with aluminium louvres and a raised plinth.
            block(g, -0.142, 0, 0.425, pitch - 0.48, 0.049, 2.34, 178)
            for k in range(15):
                block(g, -0.194, 0, 0.479 + k * 0.153, pitch - 0.53, 0.071, 0.041, 242)
        elif j % 4 == 0 and not warehouse and abs(y) > 4.8:
            # Satin manifestation on the lower panes.
            for z in (1.06, 1.51):
                for k in range(11):
                    panel(g, -0.115, (k - 5) * pitch / 12, z, 0.054, 0.054, 255)
        if j % 2 == 0 and not fifteen:
            block(
                g, -0.048, pitch * 0.5 - 0.138, 0.233, 0.259, 0.397, h - 0.19 if lattice else ground, skin
            )
        if lattice or returns or warehouse:
            # Recessed lintel and vertical precast ribs.
            block(g, -0.044, -pitch * 0.5 + 0.105, ground, 0.25, 0.327, h - ground, skin)
        dz = (h - ground) / rows
        for k in range(rows):
            z = ground + k * dz
            u = g.child(0, 0, key=(i + j // 3 + 131 * k) % 65000)
            bottom = 0.623 if eight else 0.711 if fifteen else 0.44 if lattice else 0.82
            ht = dz - bottom - (0.512 if warehouse else 0.29)
            span = pitch - (0.026 if eight else 0.108 if fifteen else 0.531 if returns else 0.38)
            panel(u, -0.052, 0, z + bottom - 0.061, span + 0.061, ht + 0.126, frame)
            panel(u, -0.064, 0, z + bottom, span, ht, 201 if returns or warehouse else 237)
            cnt = 4 if warehouse else 3 if lattice else 2
            for l in range(cnt):
                o = (l / cnt - 0.5) * span
                block(u, -0.058, o, z + bottom, 0.045, 0.103, ht, frame)
            panel(u, -0.084, 0, z + bottom + ht * 0.719, span, 0.042, frame)
            if fifteen:
                block(u, -0.08, 0, z + 0.19, pitch, 0.316, 0.342, 240)
                block(u, -0.094, 0, z + 0.587, pitch, 0.352, 0.071, 178)
            elif eight:
                block(u, -0.038, 0, z - 0.124, pitch, 0.339, 0.514, 240)
                block(u, -0.058, 0, z + 0.408, pitch, 0.353, 0.073, 229)
            else:
                block(u, 0, 0, z + bottom - 0.155, span + 0.24, 0.257, 0.127, 240 if returns else frame)
            if lattice:
                for x in [-1, 1]:
                    block(u, -0.094, x * (pitch * 0.5 - 0.24), z, 0.079, 0.392, dz, 241)
        if fifteen and (j in [1, n - 2] or j % 7 == 4):
            for s in [-1, 1]:
                yy = y + s * 0.209
                f.lathe(-0.277, yy, [(0.248, 0.153), (h + 0.8, 0.153)], 178, 10)
                for l in range(rows + 1):
                    z = ground - 0.19 + l * dz
                    block(f, -0.148, yy, z, 0.401, 0.336, 0.081, 242)
        if returns and j % 3 == 2:
            for a in range(6):
                for b in range(5):
                    block(
                        g,
                        -0.185,
                        (b - 2) * 0.364 + (a % 2) * 0.145,
                        h - 1.13 + a * 0.176,
                        0.215,
                        0.139,
                        0.098,
                        250,
                    )
    block(f, 0, 0, ground - 0.27, w, 0.396, 0.303, skin)
    block(f, 0, 0, h - 0.162, w, 0.413, 0.298, skin)
    block(f, 0.124, 0, h + 0.135, w, 0.58, 0.071, frame)
    if w > 10:
        label = {
            FITZROY: "15 FITZROY",
            EIGHT: "8",
            CHARLOTTE: "80",
            297281678: "18",
            297281677: "12",
            1083614898: "10",
        }.get(i, "")
        main = (
            ((fifteen or eight) and street == "Fitzroy Street")
            or (i == CHARLOTTE and street == "Charlotte Street")
            or (i not in [FITZROY, EIGHT, CHARLOTTE] and label)
        )
        if main:
            entrance(f, 0, min(5.12, w * 0.4), label, frame)
        elif warehouse:
            for j in range(3):
                y = (j - 1) * pitch
                block(f, -0.2, y, 0.237, pitch - 0.15, 0.224, 3.34, 242)
                for k in range(14):
                    panel(f, -0.43, y, 0.374 + 0.216 * k, pitch - 0.28, 0.049, 241)
        if w > 14:
            nameplate(f, -w / 2 + 1.3, 4.44, street)
    if (eight or fifteen) and w > 28 and street == "Fitzroy Street":
        for side in (-1, 1):
            c = f.child(-0.77, side * 3.93)
            for z, b, t, m in (
                (0.231, 0.542, 0.067, 178),
                (0.298, 0.643, 0.566, 241),
                (0.864, 0.677, 0.037, 242),
            ):
                block(c, 0.5 * b, 0, z, b, b, t, m)
            for k in range(4):
                c.ball(0, (k - 1.5) * 0.107, 1.009, 0.294, 0.192, 0.282 + 0.131 * (k % 2), 251, 8, 4)
    if fifteen and w > 55:
        # Recessed roof terrace with metal slats, benches and raised stone beds.
        for j in range(18):
            y = -23 + 2.69 * j
            block(f, 3.7, y, h, 2.57, 0.77, 0.58, 243)
            for k in range(3):
                f.ball(
                    3.33, y + (k - 1) * 0.763, h + 0.741, 0.472, 0.504, 0.36 + 0.078 * (k % 2), 251, 6, 3
                )
            f.rail((2, y, h), (2, y, h + 1.21), 0.057, 178)
        for z in (0.37, 0.75, 1.21):
            f.rail((2, -23, h + z), (2, 22.73, h + z), 0.048, 178)
        for j in range(8):
            block(f, 12.2, (j - 3.5) * 1.33, h + 3.13, 0.154, 6.5, 0.167, 178)
        for y in (-4.7, 4.7):
            for x in (6, 12):
                f.rail((x, y, h), (x, y, h + 3.16), 0.14, 178)
            f.rail((6, y, h + 3.16), (12, y, h + 3.16), 0.105, 178)
    return rows * n


def draw(f, w, i, h, l, street):
    if i == PUB:
        pub(f, w, h, w > 10)
        return 10 if w > 10 else 4
    if i in OFFICES:
        return office(f, w, i, h, l, street)
    if i in CLEVELAND or i in MAPLE:
        return terrace(f, w, i, h, l, street)
    return None
