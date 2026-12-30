"""Fleet Street plate glass, newspaper offices and narrow masonry plots."""

from math import pi, atan2, hypot, sin, cos
from shapely.geometry import Polygon, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from bank_forms import Frame, ENAMEL, LANTERN
from mesh import pieces, prism
from lettering import letters
from wren import (
    ASH,
    SHADE,
    TRIM,
    IRON,
    EDGE,
    GILT,
    BRICK,
    LEAD,
    OAK,
    block,
    panel,
    bezel,
    clock,
    order,
    cornice,
)
from shops import GREEN, CLARET, NAVY, BRASS, CALICO, BOTTLE, storefront

RUSSET, STOCK, CREAM, ROSE, SOOT, GLAZE, VOID, PEARL, SLATE, PRESS, CHROME, FROST, BRASSWORK, CHINA, OLIVE = (
    range(196, 211)
)
units = []
bays = []
palette = [RUSSET, STOCK, CREAM, ROSE, SOOT, ASH]
shoptypes = [
    ("FLORIST", GREEN, 1),
    ("ESPRESSO", CLARET, 2),
    ("BOOKBINDER", NAVY, 0),
    ("CLOTHIERS", GREEN, 4),
    ("WATCHMAKER", IRON, 5),
    ("COFFEE", OAK, 2),
    ("WINE MERCHANT", CLARET, 7),
    ("CITY BAKERY", NAVY, 2),
    ("OPTICIAN", IRON, 3),
    ("FINE PRINT", BOTTLE, 0),
    ("STATIONERS", GREEN, 0),
    ("CAFE", CLARET, 2),
    ("JEWELLER", NAVY, 5),
    ("TEA", GREEN, 2),
]
tenants = {
    60890308: ("THE OLD BELL", OAK, 7),
    60186067: ("YE OLDE CHESHIRE CHEESE", IRON, 7),
    161420190: ("YE OLDE COCK TAVERN", IRON, 7),
    220275742: ("EL VINO", CLARET, 7),
    220287081: ("THE TIPPERARY", GREEN, 7),
    107643553: ("FLEETS", CLARET, 2),
    468562261: ("THE LUNCH BOX", GREEN, 2),
    220287059: ("FLEET STREET MART", NAVY, 0),
    220259161: ("PAUL", IRON, 2),
}


def window(g, y, z, w, h, style, seed):
    # Recessed sash with a plaster reveal, painted timber frame and slender glazing bars.
    f = g.child(0, y, key=3000 + (seed % 17001))
    bays.append(f.p(0, 0, z))
    surround = TRIM if style in (1, 2, 4) else SHADE
    frame = PEARL if style in (0, 2, 3) else IRON
    block(f, -0.033, 0, z - 0.068, w + 0.218, 0.066, h + 0.124, VOID)
    panel(f, -0.107, 0, z, w, h, GLAZE)
    for v in [-1, 1]:
        block(f, -0.044, v * (w / 2 + 0.102), z - 0.072, 0.121, 0.231, h + 0.19, surround)
        block(f, -0.094, v * (w / 2 - 0.009), z, 0.061, 0.068, h, frame)
    block(f, -0.006, 0, z - 0.164, w + 0.531, 0.382, 0.134, TRIM)
    block(f, -0.047, 0, z + h, w + 0.343, 0.26, 0.159, surround)
    block(f, -0.11, 0, z + h * 0.516, w, 0.087, 0.072, frame)
    if style not in (1, 5):
        for o in (0.247, 0.765):
            block(f, -0.11, 0, z + h * o, w, 0.033, 0.029, frame)
    for k in range(1, 3 if w > 1.63 else 2):
        v = (k / (3 if w > 1.63 else 2) - 0.5) * w
        block(f, -0.112, v, z, 0.036, 0.037, h, frame)
    if style in (0, 3):
        block(f, -0.057, 0, z + h + 0.164, w + 0.556, 0.33, 0.098, TRIM)
        block(f, -0.24, 0, z + h - 0.139, 0.18, 0.091, 0.388, TRIM)
    elif style == 2 and (seed // 17) % 2 == 0:
        for v in (-1, 1):
            f.rail((-0.238, 0, z + h + 0.507), (-0.238, v * (w / 2 + 0.292), z + h + 0.211), 0.118, TRIM)
    elif style == 1:
        for j in range(6):
            block(f, -0.06, (j - 2.5) * 0.162, z - 0.4, 0.085, 0.15, 0.213, BRASSWORK)


def paper_sign(f, w, word):
    # Enamel pub sign, gilded frame, swan-neck support, chains and lantern.
    g = f.child(-0.983, w * 0.37, pi / 2)
    g.block(0, -0.433, 4.943, 0.126, 1.67, 0.112, IRON)
    for v in [-1, 1]:
        g.rail((0, v * 0.351, 4.444), (0, v * 0.351, 4.963), 0.046, IRON)
        g.block(0, v * 0.539, 3.272, 0.159, 0.046, 1.277, GILT)
    g.block(0, 0, 3.276, 0.144, 1.071, 1.276, IRON)
    for z in (3.239, 4.547):
        g.block(0, 0, z, 0.178, 1.11, 0.065, GILT)
    for a in (0, pi):
        q = g.child(0, 0, a)
        bezel(q, -0.108, 0, 4.011, 0.386, 0.028, GILT, 20)
        if "BELL" in word:
            q.lathe(-0.138, 0, [(3.823, 0.186), (3.877, 0.178), (4.15, 0.124), (4.21, 0.02)], GILT, 9)
            q.ball(-0.139, 0, 3.804, 0.052, 0.052, 0.053, GILT, 7, 3)
        else:
            letters(q, word.split()[-1][0], -0.132, 0, 3.804, 0.283, 0.393, GILT, serif=True)
        letters(
            q,
            "CHESHIRE" if "CHEESE" in word else "WINE BAR" if "VINO" in word else "PUBLIC HOUSE",
            -0.103,
            0,
            3.387,
            0.957,
            0.144,
            CALICO,
        )
    for y in (-w * 0.415, w * 0.415):
        f.block(-0.276, y, 3.087, 0.585, 0.064, 0.084, IRON)
        f.lathe(-0.494, y, [(2.507, 0.062), (2.617, 0.148), (2.875, 0.187)], LANTERN, 6)
        f.lathe(-0.494, y, [(2.867, 0.227), (3.093, 0.033)], IRON, 6)


def elevation(g, w, h, levels, k, style):
    cols = max(2, round(w / (2.192 if style in (0, 3) else 2.629)))
    step = w / cols
    story = (h - 5.66) / levels
    for j in range(levels):
        for n in range(cols):
            y = (n + 0.5) * step - w / 2
            z = 5.518 + j * story + 0.069 * (k % 4)
            window(
                g,
                y,
                z,
                step * (0.553 if style in (0, 3) else 0.659),
                story * ((0.513 if j == levels - 1 else 0.592) if j else 0.68),
                style,
                k * 331 + 17 * j + n,
            )
        if j == 0 or style in (1, 4):
            block(g, -0.036, 0, z + story - 0.331, w, 0.24, 0.144, TRIM)
    if style in (1, 4, 5):
        for j in range(cols + 1):
            y = j * step - w / 2
            block(g, -0.018, y, 5.17, 0.262, 0.29, h - 5.52, SHADE)
            block(g, -0.247, y, h - 1.488, 0.407, 0.13, 0.879, TRIM)
    if style == 3:
        for v in [-1, 1]:
            for i in range(int((h - 5.206) / 0.485)):
                block(
                    g,
                    -0.027,
                    v * (w / 2 - 0.081),
                    5.173 + i * 0.485,
                    0.265 if i % 2 else 0.531,
                    0.174,
                    0.454,
                    TRIM,
                )
    cornice(g, 0, 0, h - 1.147, w, 0.68, style in (2, 4))
    block(g, 0.053, 0, h - 0.497, w, 0.326, 0.74, palette[style])
    block(g, 0.081, 0, h + 0.199, w + 0.146, 0.522, 0.128, TRIM)
    if style in (0, 2, 3) and w > 4.2:
        # A real inclined roof and lead cheeks on the little attic windows.
        for s in [1, -1]:
            x = 2.63 + 2.61 * s
            g.face(
                (x, -w / 2, h - 0.42),
                (x, w / 2, h - 0.42),
                (2.63, w / 2, h + 1.953),
                (2.63, -w / 2, h + 1.953),
                SLATE,
            )
        for j in range(max(1, cols // 2)):
            y = ((j + 0.5) / max(1, cols // 2) - 0.5) * w
            g.block(1.476, y, h, 0.968, 1.24, 1.471, SLATE)
            panel(g, 0.966, y, h + 0.356, 0.876, 0.86, GLAZE)
            g.block(0.921, y, h + 0.319, 0.089, 0.041, 0.934, PEARL)
            g.block(1.444, y, h + 1.387, 1.41, 1.441, 0.127, EDGE)
        g.block(3.2, w / 2 - 0.6, h, 1.103, 0.739, 2.658, BRICK)
        g.block(3.2, w / 2 - 0.6, h + 2.486, 1.241, 0.839, 0.186, TRIM)
        for i in range(3):
            g.lathe(
                2.864 + i * 0.336,
                w / 2 - 0.6,
                [(h + 2.63, 0.118), (h + 3.214, 0.143), (h + 3.274, 0.166)],
                RUSSET,
                8,
            )


def frontage(i, p, h, l, way, obstacles):
    from strand_blocks import WALLS, upper, EIGHTY, eighty
    # Normal points inward. Treat windows on side elevations separately.
    sides = []
    returns = []
    p = p.simplify(0.23)
    vertices = list(orient(p).exterior.coords)
    for a, b in zip(vertices, vertices[1:]):
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        w = hypot(dx, dy)
        if w < 2.28:
            continue
        g = Frame(x, y, atan2(dx, -dy), key=2400 + i % 500)
        q = way.interpolate(way.project(Point(x, y)))
        d = hypot(q.y - y, q.x - x)
        if w < 3.67 or d > 16 or (q.x - x) * g.c + (q.y - y) * g.s > -0.54 * d:
            if d < 46 or min(way.distance(Point(a)), way.distance(Point(b))) < 15:
                returns.append((w, g))
            continue
        sides.append((w, g))
    style = 0 if i == 60890308 else 2 if i == 60186067 else 4 if i == 161420190 else i % 6
    levels = min(7, max(2, (l - 1) if l else round((h - 5.27) / 3.523)))
    h = round(max(5.98 + levels * 3.11, min(h, 5.86 + levels * 4.053)), 2)
    plan = WALLS.get(i)
    if i == EIGHTY:
        h, levels, style = 32, 6, 2
    prism(p, 5.118, h, plan[0] if plan else palette[style], 2420 + i % 492, SLATE)
    for w, g in returns:
        side_street(g, w, h, levels, i, style, obstacles)
    cuts = []
    for index, (w, g) in enumerate(sorted(sides, key=lambda item: -item[0])):
        if i == EIGHTY:
            cuts.append(eighty(g, w, h, index == 0))
            continue
        count = max(1, round(w / (7.709 if w > 13 else 9.21)))
        if i in tenants and w < 14:
            count = 1
        tenancy = None
        if plan:
            tenancy = plan[2]
            if index:
                tenancy = [("THE PORT HOUSE", IRON, 7)] if i == 99952225 else [("", BOTTLE, 6)]
            count = len(tenancy)
        for j in range(count):
            u = w / count
            f = g.child(0, w / 2 - (j + 0.5) * u)
            named = i in tenants and index == 0 and j == 0
            store = tenants[i] if named else shoptypes[(i // 7 + j * 5 + index * 3) % len(shoptypes)]
            if tenancy:
                store = tenancy[j]
            seed = i + 97 * j
            cuts.append(
                Polygon(
                    [
                        f.p(x, y)[:2]
                        for x, y in ((-0.62, -u / 2), (-0.62, u / 2), (2.45, u / 2), (2.45, -u / 2))
                    ]
                )
            )
            storefront(f, u - 0.036, 2.42, store, seed)
            if i in (60186067, 60890308, 161420190, 220287081, 220275742) and named:
                paper_sign(f, u, store[0])
            if i == 161420190:
                for k in range(3):
                    z = 5.13 + k * (h - 5.23) / 3
                    block(f, -0.016, 0, z, u, 0.248, 0.184, IRON)
                    for sign in (-1, 1):
                        f.rail(
                            (-0.264, sign * (u * 0.45), z + 0.18),
                            (-0.264, sign * u * 0.26, z + 1.49),
                            0.099,
                            IRON,
                        )
            units.append((store[0], f.p(0, 0), round(f.a, 5), u))
        if plan:
            drawn = upper(g, w, h, levels, i)
            print("Strand wall", i, index, len(tenancy), drawn)
        else:
            elevation(g, w, h, levels, i, style)
    for r in pieces(p.difference(unary_union(cuts))):
        prism(r, 0.01, 5.12, SHADE, i)


def express():
    # Radius corners and continuous vitrolite bands at 120 Fleet Street.
    f = Frame(-1486.82, 481.1, pi / 2 - 0.033, key=2501)

    def loop(t):
        return [
            f.p(
                x + cos(pi * (n / 12 + j) * 0.5) * (2.852 - t), y + sin(pi * (n / 12 + j) * 0.5) * (2.852 - t)
            )[:2]
            for j, (x, y) in enumerate(
                ((23.612, 11.031), (2.882, 11.031), (2.882, -11.031), (23.612, -11.031))
            )
            for n in range(13)
        ]

    def wrap(z, h, t, m):
        pts = loop(t)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            from mesh import quad

            quad((*a, z), (*b, z), (*b, z + h), (*a, z + h), m, f.key)
        from mesh import cap

        cap([[(*a, z + h) for a in pts]], m, f.key)

    wrap(0.039, 4.758, 0.186, PRESS)
    for j in range(5):
        z = 4.771 + j * 3.792
        wrap(z, 1.038, 0, PRESS)
        wrap(z + 1.032, 2.764, 0.106, FROST)
        for u in [0.021, 0.254, 0.934, 3.608]:
            wrap(z + u, 0.069, -0.063, CHROME)
        for a in range(15):
            block(f, 0.147, (a - 7) * 1.543, z + 1.035, 0.062, 0.195, 2.627, CHROME)
        for sign in (-1, 1):
            for k in range(13):
                f.block(3.177 + k * 1.701, sign * 13.79, z + 1.021, 0.063, 0.211, 2.717, CHROME)
    for i in range(-8, 9):
        if abs(i) > 1:
            block(f, 0.18, i * 1.315, 0.631, 1.241, 0.16, 2.997, FROST)
            block(f, 0.094, i * 1.315 - 0.639, 0.569, 0.093, 0.21, 3.147, CHROME)
    for s in (-1, 1):
        panel(f, 0.009, s * 0.876, 0.283, 1.601, 3.326, FROST)
        block(f, 0.026, s * 1.849, 0.182, 0.27, 0.491, 4.598, CHROME)
        block(f, -0.049, s * 0.105, 0.391, 0.07, 0.142, 3.224, BRASSWORK)
        f.rail((-0.211, s * 0.308, 1.04), (-0.211, s * 0.308, 1.887), 0.076, CHROME)
    f.block(-0.86, 0, 3.437, 2.446, 7.166, 0.211, PRESS)
    f.block(-2.059, 0, 3.476, 0.149, 7.212, 0.124, CHROME)
    # The white letters sit on the dark face of the canopy, clear of the reflected shops.
    f.block(-1.947, 0, 3.583, 0.247, 7.128, 0.914, PRESS)
    letters(f, "DAILY EXPRESS", -2.098, 0, 3.714, 6.184, 0.656, ENAMEL, weight=0.127)
    for k in range(3):
        wrap(23.727 + k * 0.257, 0.251, -0.072 - 0.14 * k, PRESS if k != 1 else CHROME)
    wrap(24.43, 2.65, 2.37, FROST)
    wrap(27.08, 0.284, 2.271, CHROME)


def telegraph():
    f = Frame(-1535.74, 482.257, pi / 2 - 0.029, key=2502)
    f.block(9.6, 0, 0.053, 18.44, 46.38, 30.66, CREAM)
    for s in (-1, 1):
        g = f.child(0.24, s * 18.12)
        block(g, 0.28, 0, 0.15, 10.31, 0.851, 30.72, ASH)
        for j in range(7):
            for y in (-3.061, 0, 3.061):
                window(g.child(-0.584, 0), y, 1.164 + j * 4.13, 1.762, 2.82, 4, 310 + j * 51 + int(y * 7 + s))
    for a in range(5):
        y = (a - 2) * 5.05
        block(f, 0.418, y, 0.254, 4.01, 0.119, 25.719, PRESS)
        for j in range(6):
            z = 0.583 + j * 4.305
            panel(f, 0.223, y, z, 3.762, 3.812, GLAZE)
            for u in [-1.233, 0, 1.233]:
                block(f, 0.328, y + u, z, 0.08, 0.189, 3.799, BRASSWORK)
            for v in [1.8, 3.682]:
                block(f, 0.316, y, z + v, 3.751, 0.236, 0.093, BRASSWORK)
            block(f, 0.19, y, z + 3.789, 3.923, 0.283, 0.461, IRON)
            for v in range(11):
                block(f, -0.057, y + (v - 5) * 0.343, z + 3.952, 0.036, 0.083, 0.295, BRASSWORK)
    for a in range(6):
        y = (a - 2.5) * 5.05
        block(f, 0.427, y, 0.081, 1.428, 1.782, 6.257, ASH)
        order(f, -0.311, y, 6.16, 19.78, 0.728, 20, True)
        for j in range(13):
            u = j * pi / 12
            f.limb(
                (-0.311 - 0.726 * sin(u), y + 0.726 * cos(u), 6.785),
                (-0.311 - 0.677 * sin(u), y + 0.677 * cos(u), 25.317),
                0.069,
                0.055,
                SHADE,
                6,
            )
    block(f, 0.422, 0, 25.82, 27.736, 1.71, 4.8, TRIM)
    letters(f, "THE DAILY TELEGRAPH", -1.367, 0, 26.536, 23.937, 1.376, BRASSWORK, weight=0.112)
    for j in range(7):
        block(f, -1.283, (j - 3) * 3.532, 28.654, 1.735, 0.043, 1.276, GLAZE)
    cornice(f, -0.56, 0, 30.459, 46.564, 1.227, True)
    f.block(10.75, 0, 31.12, 14.888, 40.673, 3.219, SHADE)
    # Suspended bronze clock between the middle giant columns.
    for y in [-0.771, 0.771]:
        f.rail((-0.429, y, 11.46), (-2.34, y, 11.46), 0.136, BRASSWORK)
        f.rail((-2.34, y, 11.49), (-2.34, y, 9.47), 0.113, BRASSWORK)
    f.limb((-2.34, -0.396, 8.564), (-2.34, 0.396, 8.564), 1.46, 1.46, IRON, 36)
    for j in (-1, 1):
        clock(f.child(-2.34, 0.411 * j, -j * pi / 2, 8.564), 1.433)


def side_street(g, w, h, levels, i, style, obstacles):
    # Smaller panes and deep sills on exposed alley returns. Do not decorate party walls.
    n = max(1, int(w / 2.51))
    step = w / n
    story = (h - 5.66) / levels
    available = []
    for j in range(n):
        y = (j + 0.5) * step - w / 2
        if any(
            len(obstacles.query(Point(*g.p(-0.53, y + v)[:2]), predicate="within"))
            for v in (-step * 0.27, 0, step * 0.27)
        ):
            continue
        available.append(y)
        for k in range(levels):
            z = 5.712 + k * story
            q = g.child(0, y, key=3000 + (i + 17 * j + 141 * k) % 17001)
            a = step * (0.492 if style in (0, 3) else 0.601)
            b = story * (0.531 if k == levels - 1 else 0.614)
            bays.append(q.p(0, 0, z))
            block(q, 0.071, 0, z - 0.083, a + 0.193, 0.099, b + 0.183, VOID)
            panel(q, -0.04, 0, z, a, b, GLAZE)
            block(q, 0, 0, z - 0.181, a + 0.421, 0.273, 0.148, TRIM)
            block(q, 0, 0, z + b + 0.042, a + 0.338, 0.156, 0.178, SHADE)
            frame = PEARL if style in (0, 2, 3) else IRON
            block(q, -0.042, 0, z + b * 0.562, a, 0.062, 0.058, frame)
            block(q, -0.044, 0, z, 0.059, 0.036, b, frame)
        block(g, 0.024, y, 0.541, step - 0.169, 0.114, 3.411, SLATE)
        block(
            g.child(0, 0, key=3000 + (i + 17 * j) % 17001), -0.113, y, 0.863, step - 0.377, 0.082, 2.65, FROST
        )
        for v in (-0.33, 0, 0.33):
            block(g, -0.191, y + v * step, 0.764, 0.064, 0.089, 2.87, IRON)
        for z in (0.806, 2.947, 3.558):
            block(g, -0.198, y, z, step - 0.336, 0.074, 0.065, BRASSWORK)
    if not available:
        return
    for z, r, b in (
        (0.219, 0.189, 0.262),
        (4.41, 0.259, 0.198),
        (4.78, 0.426, 0.171),
        (h - 1.071, 0.369, 0.281),
        (h - 0.611, 0.512, 0.172),
        (h + 0.078, 0.399, 0.166),
    ):
        block(g, 0.077, 0, z, w, r, b, TRIM if z > 0.3 else LEAD)
    if w > 6 and g.y > 383 and abs(available[0] + w * 0.5) < 3.25:
        text = "FLEET STREET" if g.x < -1380 else "LUDGATE HILL"
        block(g, 0.014, available[0], 4.005, 2.189, 0.132, 0.404, IRON)
        block(g, -0.123, available[0], 4.024, 2.152, 0.029, 0.359, CALICO)
        letters(g, text, -0.16, available[0], 4.108, 1.931, 0.204, IRON, weight=0.135)


def salisbury():
    # OSM 1097697334 is a building site. Keep the western entrance and relief between the wings.
    f = Frame(-1550.61, 465.182, -pi / 2 - 0.0146, key=2511)
    f.block(1.12, 0, 0.158, 0.189, 77.846, 2.861, NAVY)
    for j in range(-16, 17):
        f.block(0.982, j * 2.35, 0.154, 0.141, 0.054, 2.857, BRASSWORK)
        f.block(0.945, j * 2.35, 2.914, 0.21, 0.519, 0.064, LANTERN)
    for z in (0.21, 2.795):
        block(f, 1.031, 0, z, 77.97, 0.17, 0.089, BRASS)
    for y in (-23.5, 0, 23.5):
        block(f, 0.904, y, 1.117, 10.636, 0.137, 1.137, NAVY)
        letters(f, "SALISBURY SQUARE", 0.757, y, 1.482, 8.928, 0.44, CALICO, serif=True)
    for sign in (-1, 1):
        q = f.child(3.99 if sign == 1 else 7.325, sign * 19.759, key=2512 + (sign + 1) // 2)
        q.block(16, 0, 0.16, 16.25, 16.65, 25 + 3 * sign, SHADE)
        for j in range(7 + sign):
            z = 0.172 + j * 3.879
            q.block(12.357, 0, z, 24.75, 30.611, 0.431, SHADE)
            for k in range(8):
                y = (k - 3.5) * 4.18
                for x in [1.21, 7.14]:
                    q.block(x, y, z + 0.412, 0.691, 0.708, 3.61, STOCK)
                if j < 5:
                    block(q, 0.793, y, z + 0.319, 4.119, 0.151, 3.431, GLAZE)
                    for v in (-1, 0, 1):
                        block(q, 0.681, y + v * 1.32, z + 0.163, 0.136, 0.341, 3.83, BRASSWORK)
                    block(q, 0.453, y, z, 4.171, 0.521, 0.604, CREAM)
            for v in (-1, 1):
                for x in range(2, 25, 4):
                    q.block(x, v * 14.865, z + 0.292, 0.682, 0.566, 3.739, SHADE)
                if j < 5:
                    q.block(12.282, v * 14.82, z + 0.371, 24.21, 0.172, 3.611, GLAZE)
            if j >= 4:
                for v in (0.72, 1.26):
                    block(q, 0, 0, z + v, 30.511, 0.064, 0.049, ROSE)
                for k in range(-7, 8):
                    block(q, 0, k * 2.126, z + 0.278, 0.059, 0.084, 1.041, ROSE)
        q.block(12.357, 0, 0.172 + (7 + sign) * 3.879, 24.75, 30.611, 0.431, CREAM)
