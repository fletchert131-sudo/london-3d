"""One Embassy Gardens, The Modern and the Legacy Buildings along Nine Elms Park."""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin
from random import Random

import mesh
import shapely as sh
from shapely.geometry.polygon import orient
from fulham import Frame
from riverside import crown, spray, understorey

F = Frame(-3188.6, -3009.1, 0.5912523599811067, 60450)
POOL = F.at(-92.48, -67.84, atan2(4.05, 28.35), 17)
EXCLUDE = {842022947, 7471937, 515485460, 515485461, 949430458}
STEEL, GRAPHITE, LEAD, IRON, GILT = 227, 228, 229, 204, 217
GLASS, NIGHT, SHOP, PALE, ICE = 207, 191, 231, 203, 206
TILE, CLAY, RED, DARK, CREAM = 213, 196, 199, 174, 198
RUST, LIGHT, WHITE, OAK, GREY = 186, 214, 222, 208, 212
PAVING, GRANITE, GRATE = 105, 106, 110
CAMERAS = [
    F.view("One Embassy Gardens", (-65, -48, 16), (-2, -3, 20), 47),
    F.view("Viaduct Gardens lobby", (-30.67, -6, 1.87), (-17.77, -0.33, 3.11), 57),
    F.view("Nine Elms Park", (-18.08, -32.75, 1.98), (7, -35, 2.68), 62),
    F.view("The Modern at Nine Elms", (-59, -11, 50), (6, -73, 34), 52),
    F.view("Viaduct Gardens", (-33.46, -108.08, 3.25), (-32.66, -64.77, 10.67), 61),
    F.view("Sky Pool", (-95, -15, 46), (-92, -68, 34.6), 32),
    F.view("The Legacy Buildings", (-103, 6, 102), (-110, -94, 32), 55),
    F.view("The pool from below", (-91, -47.68, 2.37), (-93, -65, 29.5), 59),
    F.view("The Orangery", (-77.14, -68.74, 37.19), (-96.43, -67.04, 35.58), 43),
    F.view("Winter garden", (-44.39, 14.13, 49.03), (-4.7, 3.45, 42.09), 44),
    F.view("The courtyard terraces", (-36.31, -163.8, 58), (-28, -74, 28.53), 51),
]

# OSM building:part outlines and levels. Metres along the office's park elevation.
# The estate shell alone masks the 23-level wings and fills the air under the pool.
OFFICE = [
    (22.12, 18.8),
    (24.07, -17.57),
    (-23.72, -17.57),
    (-23.68, -12.61),
    (-23.43, 12.6),
    (-23.38, 16.72),
]
PAVILION = [(-18.2, 12.72), (15.87, 14.53), (17.23, -12.08), (-18.78, -12.6)]
WINGS = {
    1489379962: (
        10,
        [(-26.44, -52.21), (-8.45, -51.86), (-7.87, -73.56), (-25.94, -74.05)],
    ),
    1489379963: (
        22,
        [
            (-8.45, -51.86),
            (30.49, -50.88),
            (31.12, -72.53),
            (11.92, -73.13),
            (-7.87, -73.56),
        ],
    ),
    1489379964: (
        10,
        [(11.92, -73.13), (31.12, -72.53), (31.71, -98.97), (12.79, -99.37)],
    ),
    1489379965: (
        10,
        [(-25.49, -100.35), (-1.23, -99.66), (-0.78, -119.18), (-24.91, -119.7)],
    ),
    1489379966: (
        16,
        [
            (-1.23, -99.66),
            (12.79, -99.37),
            (31.71, -98.97),
            (31.96, -110.07),
            (26.66, -110.18),
            (26.86, -118.6),
            (-0.78, -119.18),
        ],
    ),
    1489379967: (
        11,
        [
            (-59.25, -95.29),
            (-42.24, -95.19),
            (-42.49, -120.57),
            (-59.85, -124.04),
            (-59.36, -106.91),
        ],
    ),
    1489379968: (
        10,
        [(-85.36, -111.86), (-59.36, -106.91), (-59.85, -124.04), (-85.49, -129.36)],
    ),
    1489379969: (
        11,
        [
            (-58.46, -57.34),
            (-59.05, -74.7),
            (-83.38, -77.83),
            (-83.75, -75.36),
            (-84.12, -71.34),
            (-78.94, -61.19),
        ],
    ),
    1489379970: (
        10,
        [(-152.64, -114.81), (-117.0, -115.17), (-117.22, -132.64), (-159.37, -132.01)],
    ),
    1489379971: (
        11,
        [
            (-159.37, -132.01),
            (-177.73, -131.74),
            (-163.2, -94.59),
            (-146.93, -100.96),
            (-152.64, -114.81),
        ],
    ),
    1489379972: (
        10,
        [
            (-117.22, -132.64),
            (-117.0, -115.17),
            (-116.53, -80.25),
            (-99.52, -80.49),
            (-99.58, -85.34),
            (-100.21, -132.89),
        ],
    ),
    1489379973: (
        23,
        [
            (-146.93, -100.96),
            (-163.2, -94.59),
            (-149.15, -59.64),
            (-130.2, -60.75),
            (-138.34, -80.05),
        ],
    ),
    1489379974: (
        11,
        [
            (-138.34, -80.05),
            (-130.2, -60.75),
            (-98.83, -64.01),
            (-97.12, -73.2),
            (-98.79, -74.34),
            (-99.23, -77.72),
            (-99.52, -80.49),
            (-116.53, -80.25),
        ],
    ),
    842022944: (
        23,
        [
            (-59.05, -74.7),
            (-58.46, -57.34),
            (-41.83, -54.57),
            (-42.02, -73.95),
            (-42.24, -95.19),
            (-59.25, -95.29),
            (-59.07, -76.93),
        ],
    ),
}


def local(p):
    x, y = p[0] - F.x, p[1] - F.y
    return x * F.c + y * F.s, -x * F.s + y * F.c


def edges(p, k):
    for a, b in pairwise(orient(p).exterior.coords):
        if dist(a, b) > 0.028:
            yield F.at(*a, atan2(b[1] - a[1], b[0] - a[0]), k), dist(a, b)


def skin(p, z):
    return [F.p(*q, z) for q in list(p.coords)[:-1]]


def plane(p, z, m, k):
    for t in sh.get_parts(p):
        if t.area > 0.002:
            mesh.cap([skin(q, z) for q in (t.exterior, *t.interiors)], m, F.k + k)


def solid(p, z, h, m, k, lid=None):
    for t in sh.get_parts(p):
        if t.area < 0.002:
            continue
        for r in (t.exterior, *t.interiors):
            mesh.shell(skin(r, z), skin(r, h), m, F.k + k)
    if lid is not None:
        plane(p, h, lid, k)


def bench(f, z, w=2.31):
    for sign in (-1, 1):
        f.b(sign * w * 0.39, 0, z, 0.11, 0.528, 0.397, GRAPHITE)
    for j in range(6):
        f.b(0, -0.245 + j * 0.098, z + 0.397, w, 0.087, 0.086, OAK)
    f.wall(0, -0.276, z + 0.315, w * 0.804, 0.034, LIGHT)


def curtain(f, w, z, h, bays, step):
    # Two office floors share a stainless steel surround. Across-the-bay
    # shadow boxes have deeper reveals than the individual glazing beads.
    f.wall(w * 0.5, 0, z, w, h, GLASS)
    pitch = w / bays
    for i in range(bays + 1):
        x = i * pitch
        if i < bays:
            f.wall(x + pitch * 0.5, -0.071, z, 0.064, h, IRON)
        f.b(x, -0.11, z, 0.196, 0.29, h, STEEL)
        f.wall(x + 0.045, -0.259, z, 0.046, h, ICE)
    for j in range(round(h / step)):
        floor = z + j * step
        if j % 2 == 0:
            f.b(0.5 * w, -0.156, floor, w + 0.084, 0.412, 0.436, STEEL)
            f.wall(0.5 * w, -0.367, floor + 0.04, w, 0.14, ICE)
            f.wall(0.5 * w, -0.367, floor + 0.377, w, 0.053, LEAD)
        else:
            f.wall(0.5 * w, -0.052, floor - 0.18, w, 0.436, IRON)
            f.wall(0.5 * w, -0.082, floor + 0.13, w, 0.118, STEEL)


def frontage():
    # 8 Viaduct Gardens. The front glazing is recessed. The lobby beyond
    # the meeting stiles remains visible through the broad central opening.
    g = F.at(-20.6, 0.03, -pi / 2, 1)
    g.wall(0, 3.11, 0, 29.32, 7.37, GLASS)
    g.wall(0.06, 3.019, 0.26, 11.64, 6.723, OAK)
    for j in range(47):
        g.b((j - 23) * 0.237, 2.978, 0.27, 0.066, 0.101, 6.71, 186)
    g.sign("ONE EMBASSY GARDENS", 0, 2.899, 2.92, 7.48, 0.43, LIGHT)
    g.b(0, 1.151, 0.168, 6.74, 1.038, 1.022, TILE)
    g.b(0, 1.151, 1.19, 6.874, 1.133, 0.071, GREY)
    g.wall(0, 0.618, 0.267, 6.507, 0.051, LIGHT)
    for i in (-1, 1):
        g.b(i * 2.23, 1.04, 1.26, 0.614, 0.206, 0.394, GRAPHITE)
        # Waiting groups with low side tables.
        h = g.at(i * 8.37, 1.16, -i * 0.298)
        for s in (-1, 1):
            h.b(s * 1.31, 0, 0.282, 1.346, 0.938, 0.431, OAK)
            h.b(s * 1.31, 0.354, 0.704, 1.346, 0.264, 0.489, OAK)
        mesh.shaft(*h.p(0, 0, 0.15), 0.472, 0.439, GILT, h.k, 10)
        mesh.shaft(*h.p(0, 0, 0.622), 0.058, 0.52, WHITE, h.k, 10)
        for u in (6.97, 10.17):
            mesh.shaft(*g.p(i * u, -1.113, 0.11), 7.3, 0.479, PALE, g.k, 14)
    for j in range(8):
        x = (j - 3.5) * 2.62
        z = 5.27 - 0.65 * cos(j * 2.35)
        mesh.shaft(*g.p(x, 1.049, z), 7.37 - z, 0.018, IRON, g.k, 5)
        mesh.shaft(*g.p(x, 1.049, z - 0.165), 0.166, 0.193, LIGHT, g.k, 12)
    # Folded bronze screen, alternating running-bond pattern.
    h = g.at(-11.91, 0.278, -0.12)
    for row in range(21):
        for j in range(5):
            x = (j - 2) * 0.673 + (0.165 if row % 2 else -0.165)
            h.b(
                x,
                -0.058 * sin(1.65 * j),
                0.264 + row * 0.309,
                0.626,
                0.154,
                0.262,
                RUST if (j + row * 2) % 5 else GILT,
            )
    for i in range(-9, 10):
        x = i * 1.519
        g.b(x, 0, 0.141, 0.065, 0.148, 7.21, STEEL)
        if abs(i) <= 4:
            g.wall(x, -0.196, 0.269, 0.051, 2.874, GRAPHITE)
            if i in (-3, -2, 2, 3):
                g.b(x - 0.11, -0.212, 1.07, 0.045, 0.146, 0.815, IRON)
        if i < -4 or 4 <= i < 9:
            g.wall(x + 0.76, 0.038, 0.178, 1.511, 7.159, NIGHT)
    for y, z, h, m in (
        (-0.128, 3.151, 0.208, GRAPHITE),
        (-0.172, 3.774, 0.056, STEEL),
        (-0.143, 0.226, 0.075, STEEL),
        (-0.102, 6.809, 0.151, LEAD),
    ):
        g.b(0, y, z, 27.56, 0.171, h, m)
    g.b(0, -1.34, 3.302, 13.08, 2.81, 0.295, STEEL)
    g.flat(0, -2.59, 3.29, 12.42, 0.121, LIGHT)
    g.sign("ONE EMBASSY GARDENS", 0, -2.765, 3.339, 5.47, 0.198, GRAPHITE)


def office():
    # Roofline 44.00 m retains the fitted plant in the central service strip.
    top, ledge, datum = 44.0, 40.137, 7.34
    plan = sh.Polygon(OFFICE)
    lobby = plan.buffer(-2.28, join_style=2).simplify(0.24)
    plane(plan, datum, IRON, 0)
    plane(plan, ledge, GREY, 0)
    for a, w in edges(lobby, 0):
        x, y = local(a.p(w / 2, 0, 0))
        if x < -18:
            continue
        a.wall(w / 2, 0, 0.046, w, datum, GLASS)
        for i in range(round(w / 1.8)):
            u = i * w / round(w / 1.8)
            a.b(u, -0.117, 0.101, 0.091, 0.219, datum, STEEL)
            if i % 4 == 1 and abs(local(a.p(u, -1.13, 0))[0]) < 17:
                mesh.shaft(*a.p(u, -1.124, 0.08), datum, 0.392, GREY, a.k, 12)
        a.b(w / 2, -0.088, 3.76, w, 0.23, 0.108, LEAD)
        a.b(w / 2, -0.061, 0.142, w, 0.162, 0.201, LEAD)
    frontage()
    for j, (g, w) in enumerate(edges(plan.simplify(0.16), 0)):
        bays = max(2, round(w / 2.86))
        curtain(g, w, datum, ledge - datum, bays, (ledge - datum) / 9)
        g.b(0.5 * w, -0.214, ledge - 0.656, w + 0.257, 0.447, 0.656, STEEL)
        g.wall(w / 2, -0.45, ledge - 0.212, w, 0.115, ICE)
        for i in range(2 * bays):
            x = (i + 0.5) * w / (2 * bays)
            g.flat(x, 0.774, datum - 0.013, 0.43, 0.179, LIGHT)
            g.flat(x, 1.371, datum - 0.013, 0.82, 0.075, LEAD)
        # Slatted service returns restricted to a few bays.
        if j in (1, 2):
            u = w * 0.218
            g.b(u, -0.431, datum + 0.41, 5.174, 0.302, ledge - datum - 1.13, IRON)
            for i in range(69):
                g.wall(u, -0.602, datum + 0.612 + i * 0.451, 5.171, 0.13, STEEL)
        # Perimeter rails leave the terrace view open.
        g.b(0.5 * w, 0.38, ledge, w, 0.217, 0.177, LEAD)
        g.b(0.5 * w, 0.38, ledge + 1.134, w, 0.061, 0.069, STEEL)
        for i in range(2 * bays):
            g.b(i * w / (2 * bays), 0.38, ledge, 0.049, 0.066, 1.17, STEEL)
    centre = sh.Polygon(PAVILION)
    for g, w in edges(centre, 0):
        curtain(g, w, ledge, top - ledge, round(w / 3.14), top - ledge)
        g.b(w / 2, -0.126, top - 0.273, w + 0.24, 0.304, 0.273, STEEL)
        g.b(w / 2, -0.162, top, w + 0.198, 0.281, 0.493, LEAD)
    plane(centre, top, 19, 0)
    # Raised beds and a long bench on the accessible western side.
    for x, y, a in (
        (-21, 7.86, pi / 2),
        (-21, -8, pi / 2),
        (-13, -15, 0),
        (3.4, -15, 0),
        (-11, 14.47, 0.04),
        (10.3, 16.18, 0.041),
        (19.89, -3, 0.02 + pi / 2),
    ):
        g = F.at(x, y, a, 2)
        g.b(0, 0, ledge, 3.608, 0.968, 0.467, GREY)
        g.flat(0, 0, ledge + 0.481, 3.392, 0.836, 47)
        for q in (-1.06, 0, 1.06):
            understorey(*g.p(q, 0, ledge + 0.49), g.k)
        bench(g.at(0, -0.827), ledge)
    for side in (-1, 1):
        g = F.at(-1.19, side * 7.37, 0.022, 2)
        for i in range(-3, 4):
            g.b(i * 4, 0, top, 3.78, 5.4, 0.35, LEAD)
            g.flat(i * 4, 0, top + 0.366, 3.63, 5.24, GRAPHITE)
            for q in range(4):
                g.flat(i * 4, q * 1.26 - 1.881, top + 0.38, 3.69, 0.065, STEEL)


SLAB, STEP = 4.5, 3.05
WEST_SHOULDER, EAST_SHOULDER = 1489379974, 1489379969


def blocks():
    # The mapped pool perimeter includes its supporting buildings. Carry
    # their façades to the ends of the 15 m clear span, not to mid-basin.
    cells = {}
    for uid, (levels, loop) in WINGS.items():
        pts = loop[:]
        if uid in (WEST_SHOULDER, EAST_SHOULDER):
            side = -1 if uid == WEST_SHOULDER else 1
            corners = [local(POOL.p(side * 7.5, dy, 0)) for dy in (4.685, -4.685)]
            if side < 0:
                pts[2:4] = corners
            else:
                pts[4:6] = corners[::-1]
        p = orient(sh.Polygon(pts))
        assert p.is_valid
        cells[uid] = (p, SLAB + (levels - 1) * STEP)
    return cells


def balcony(f, x, w, z):
    # A narrow pressed edge, separate recessed soffit and front rail.
    f.flat(x, -0.73, z + 0.074, w, 1.451, LEAD)
    f.flat(x, -0.73, z - 0.106, w, 1.45, GRAPHITE)
    f.wall(x, -1.451, z - 0.106, w, 0.191, STEEL)
    f.wall(x, -1.417, z + 0.074, w, 0.959, NIGHT)
    f.wall(x, -1.465, z + 1.033, w, 0.059, STEEL)
    f.wall(x, -1.461, z + 0.074, 0.049, 1.0, IRON)
    for s in (-1, 1):
        q = f.at(x + s * w / 2, -0.73, s * pi / 2)
        q.wall(0, 0, z - 0.106, 1.46, 0.191, STEEL)
        q.wall(0, 0, z + 0.086, 1.39, 0.951, NIGHT)
        q.wall(0, 0, z + 1.037, 1.39, 0.058, STEEL)


def units(f, w, z, h, mat, profile, exposed):
    # Ceramic-faced returns facing the pool court, fluted brick on the
    # longer wings, inset winter gardens at selected corners of the towers.
    rows = round((h - z) / STEP)
    count = max(1, round(w / 3.37))
    bay = w / count
    f.wall(w * 0.5, 0, z, w, h - z, GLASS)
    if w < 1.29:
        f.wall(w * 0.5, -0.06, z, w, h - z, mat)
        return
    trim = RUST if mat == TILE else LEAD
    for j in range(count + 1):
        u = j * bay
        m = 0.126 if j in (0, count) else 0.214 if j % 3 else 0.343
        f.b(u, -0.147, z, m, 0.319, h - z, mat)
        if j < count:
            f.wall(u + bay * 0.508, -0.042, z, 0.078, h - z, IRON)
            f.wall(u + bay * 0.201, -0.047, z, 0.057, h - z, trim)
            f.wall(u + bay * 0.817, -0.047, z, 0.049, h - z, trim)
            if j % 4 == 1:
                f.wall(u + bay * 0.098, -0.039, z, 0.15 * bay, h - z, trim)
    for i in range(rows):
        b = z + STEP * i
        band = 0.399 if profile == 0 else 0.302
        f.b(w / 2, -0.111, b, w, 0.255, band, mat)
        f.wall(w / 2, -0.254, b + band, w, 0.075, trim)
        f.wall(w / 2, -0.077, b + 2.699, w, 0.066, IRON)
        if profile and i % 3 == 2:
            f.flat(w / 2, -0.233, b + 0.157, w, 0.227, STEEL)
        for j in range(count):
            x = bay * (0.5 + j)
            if (j * 3 + i * 5 + f.k) % 9 == 1:
                f.wall(x, -0.029, b + 0.43, bay * 0.788, 2.145, 235)
                f.wall(x, -0.069, b + 0.576, bay * 0.761, 0.062, STEEL)
            deck = (j + profile) % 3 == 1 or (j == 0 and count > 4)
            if deck and count >= 2 and exposed and 1.55 < bay and i + 1 < rows:
                balcony(f, x, bay * 0.91, b + 0.29)
    f.b(w / 2, -0.168, h - 0.191, w, 0.42, 0.191, STEEL)
    f.wall(w / 2, -0.104, h, w, 0.39, mat)
    f.flat(w / 2, -0.104, h + 0.39, w, 0.29, IRON)


def roof(p, h, k):
    # Lower terrace plant is set away from party walls and from the pool.
    plan = p.buffer(-2.13, join_style=2)
    if plan.is_empty:
        return
    solid(plan, h, h + 0.474, LEAD, k, 19)
    x, y = plan.representative_point().coords[0]
    g = F.at(x, y, 0.01, index=k)
    g.b(0, 0, h + 0.463, 6.02, 4.073, 1.647, IRON)
    g.b(0, 0, h + 2.11, 6.25, 4.24, 0.115, STEEL)
    for j in range(7):
        g.wall(0, -2.073, h + 0.587 + j * 0.212, 5.73, 0.061, STEEL)
    for s in (-1, 1):
        if not plan.contains(sh.Point(x + 5.14 * s, y)):
            continue
        q = g.at(4.75 * s, 0)
        q.b(0, 0, h + 0.45, 1.88, 3.63, 0.86, STEEL)
        q.flat(0, 0, h + 1.324, 1.68, 3.4, GRAPHITE)
        for j in range(10):
            q.flat(0, -1.51 + j * 0.332, h + 1.346, 1.73, 0.077, LEAD)


def apertures(cells):
    # Open the arcade where the Viaduct Gardens footways meet The Modern.
    # The two small retailers remain attached to the source lines.
    clips = sh.union_all(
        [
            sh.LineString(p).buffer(w, quad_segs=3)
            for p, w in (
                ([(31.7, -50.22), (34.64, -118.55), (-33.36, -124.23)], 1.44),
                (
                    [(-32.78, -49.07), (-27.17, -49.74), (31.7, -50.22), (112, -49)],
                    1.42,
                ),
                ([(-25.92, -78.52), (-42.02, -73.95)], 1.58),
                ([(-59.07, -76.93), (-99.58, -85.34)], 1.56),
            )
        ]
    )
    wings = sh.union_all([p for p, _ in cells.values()])
    for t in sh.get_parts(wings):
        # 10 cm reveals house the retained shop signs and glass.
        base = t.buffer(-0.112, join_style=2).difference(clips)
        for part in sh.get_parts(base):
            if part.area < 0.5:
                continue
            for g, w in edges(part, 3):
                x, y = local(g.p(0.5 * w, 0, 0))
                g.wall(
                    w / 2, 0, -0.044, w, 4.515, SHOP if y > -73 or x < -150 else GLASS
                )
                if w < 0.37:
                    continue
                g.wall(w / 2, -0.027, 0.096, w, 0.31, GREY)
                g.wall(w / 2, -0.044, 3.443, w, 1.057, IRON)
                n = max(1, round(w / 1.89))
                for j in range(n):
                    g.wall(w * j / n, -0.047, 0.287, 0.089, 3.29, LEAD)
                if w < 6 or (x < -139 and y > -94) or (abs(x + 42) < 0.74 and y < -89):
                    continue
                for j in range(1, n, 3):
                    u = w * j / n
                    g.b(u, -0.08, 0.108, 0.274, 0.18, 3.83, DARK)
                    g.wall(u, -0.188, 2.886, 0.138, 0.278, LIGHT)
        plane(t, SLAB - 0.098, IRON, 3)


def housing():
    cells = blocks()
    apertures(cells)
    for j, (uid, (p, h)) in enumerate(cells.items()):
        k = 3 + min(j, 12)
        modern = 1489379962 <= uid <= 1489379966
        colour = (
            DARK,
            CLAY,
            CREAM,
            RED,
            DARK,
            RED,
            TILE,
            CLAY,
            RED,
            TILE,
            CLAY,
            DARK,
            TILE,
            CLAY,
        )[j]
        plane(p, h, 19, k)
        terrace = uid in (EAST_SHOULDER, WEST_SHOULDER)
        if not terrace:
            roof(p, h, k)
        else:
            plane(p, h + 0.006, GREY, k)
        for f, w in edges(p, k):
            q = sh.Point(local(f.p(w * 0.5, -0.035, 0)))
            z = max(
                [SLAB] + [v for u, (s, v) in cells.items() if u != uid and s.covers(q)]
            )
            if z >= h - 0.11:
                continue
            x, y = q.coords[0]
            near_pool = -111 < x < -75 and -78 < y < -58
            near_other = any(
                s.distance(q) < 1.56 for u, (s, _) in cells.items() if u != uid
            )
            if near_pool and w < 10.61:
                f.wall(w * 0.5, -0.009, z, w, h - z, TILE)
                for i in range(round((h - z) / STEP)):
                    f.wall(w * 0.5, -0.042, z + 0.47 + i * STEP, w * 0.868, 2.23, GLASS)
                continue
            palette = colour
            if not modern and h > 62 and y > -92 and w > 22:
                palette = RED
            units(
                f,
                w,
                z,
                h,
                palette,
                (j + int(modern)) % 3,
                not (near_other or near_pool),
            )


def sky_pool():
    # 25 × 5 m water, 15 m clear span. Structural acrylic is represented
    # with a blue-green reflective glass. The two tie bars stay visible.
    g = POOL
    for s in (-1, 1):
        g.b(s * 10.014, 0.714, 33.196, 5.031, 5.461, 1.818, STEEL)
    g.b(0, 0.714, 33.44, 15.003, 5.36, 0.36, 216)
    g.flat(0, 0.714, 35.019, 25, 5, 2, 59201)
    for s in (-1, 1):
        y = 0.714 + s * 2.59
        g.b(0, y, 33.44, 15.002, 0.18, 3.2, 216)
        g.b(0, y, 36.64, 15.03, 0.184, 0.058, ICE)
        g.b(0, y, 35.0, 14.988, 0.193, 0.05, ICE)
        g.b(0, 0.714 + s * 2.214, 33.31, 15.4, 0.124, 0.124, STEEL)
        for end in (-1, 1):
            g.b(end * 10, y, 34.97, 5.04, 0.191, 0.157, WHITE)
            for t in range(3):
                g.flat(end * 10, y + s * (0.26 + t * 0.095), 35.043, 4.96, 0.06, OAK)
    # The separate pedestrian bridge and paired balustrades.
    g.b(0, -3.308, 34.736, 15.39, 1.843, 0.264, IRON)
    for j in range(9):
        g.flat(0, -4.09 + j * 0.194, 35.024, 15.34, 0.181, OAK)
    for s in (-1, 1):
        y = -3.306 + 0.883 * s
        g.b(0, y, 36.034, 15.61, 0.062, 0.059, STEEL)
        for i in range(-6, 7):
            g.b(i * 1.217, y, 35, 0.058, 0.058, 1.059, LEAD)
        for i in range(4):
            g.wall(0, y, 35.179 + i * 0.196, 15.4, 0.024, STEEL)
    # Approach deck over the bearings and a separate walk under the span.
    g.flat(0, 0, 0.121, 14.68, 10.503, PAVING)
    for s in (-1, 1):
        g.flat(0, s * 4.616, 0.123, 14.88, 0.203, GRANITE)
        for x in range(-3, 4):
            g.flat(1.864 * x, 4.886 * s, 0.126, 0.244, 0.34, GRATE)
    for s in (-1, 1):
        g.b(s * 13.24, 1.918, 35.006, 1.14, 1.036, 0.11, WHITE)
        for y in (1.57, 2.261):
            g.bar((s * 12.66, y, 35.02), (s * 12.66, y, 35.764), 0.046, STEEL)
            g.bar((s * 12.66, y, 35.764), (s * 12.997, y, 35.764), 0.046, STEEL)


def club(p, h):
    # Shelter, pergola and planted edges behind the pool. Keep an opening
    # in the outer guard where the elevated crossing arrives.
    for f, w in edges(p, 16):
        x, y = local(f.p(w / 2, 0, 0))
        if -101 < x < -79 and -74 < y < -60:
            continue
        if w < 0.8:
            continue
        f.b(w / 2, 0.18, h + 0.83, w, 0.057, 0.09, STEEL)
        n = max(1, round(w / 1.32))
        for j in range(n):
            f.b(w * j / n, 0.18, h, 0.041, 0.075, 0.88, STEEL)
    if p.centroid.x < -85:
        g = POOL.at(-27.64, 0.341, -0.025, index=-1)
    else:
        g = POOL.at(25.33, -3.357, -0.093, index=-1)
    g.b(0, 0, h, 8.46, 6.79, 3.058, GLASS)
    g.b(0, 0, h + 3.058, 9.42, 7.81, 0.21, WHITE)
    for j in range(6):
        for s in (-1, 1):
            g.b((j - 2.5) * 1.681, s * 3.457, h, 0.097, 0.114, 3.08, STEEL)
    for s in (-1, 1):
        g.b(0, s * 3.5, h + 2.812, 8.57, 0.249, 0.114, LIGHT)
        g.b(0, s * 4.457, h, 7.29, 0.981, 0.487, GREY)
        for j in range(-2, 3):
            understorey(*g.p(j * 1.352, s * 4.457, h + 0.487), g.k)
    for i in range(5):
        u = 16.41 + (i % 2) * 2.434
        a = POOL.at(
            (-1 if p.centroid.x < -85 else 1) * u, 1.81 - i * 2.22, 0.053, index=-1
        )
        a.b(0, 0, h + 0.06, 1.927, 0.843, 0.193, OAK)
        a.b(0, 0, h + 0.253, 1.876, 0.81, 0.109, WHITE)
        a.b(0.69, 0, h + 0.362, 0.394, 0.776, 0.087, PALE)


def links():
    # Mapped pedestrian bridges 1193159000 and 1193159001. Lift the path
    # above Viaduct Gardens and carry the second through the planted court.
    for a, b, z in (
        ((-42.02, -73.95), (-25.92, -78.52), 6.84),
        ((-99.58, -85.34), (-59.07, -76.93), 4.96),
    ):
        u, v = b[0] - a[0], b[1] - a[1]
        w = dist(a, b)
        f = F.at(*a, atan2(v, u), 18)
        f.b(w / 2, 0, z - 0.39, w, 2.418, 0.39, IRON)
        f.flat(w / 2, 0, z + 0.014, w, 2.231, STEEL)
        n = round(w / 2.28)
        for i in range(n):
            x = (i + 0.5) * w / n
            f.flat(x, 0, z - 0.404, 1.372, 0.088, LIGHT)
        for s in (-1, 1):
            f.wall(w / 2, s * 1.2, z - 0.31, w, 0.207, RUST)
            f.wall(w / 2, s * 1.129, z + 0.012, w, 1.057, NIGHT)
            f.b(w / 2, s * 1.129, z + 1.067, w, 0.083, 0.062, STEEL)
            for i in range(2 * n - 1):
                f.b((i + 1) * w / (2 * n), s * 1.155, z, 0.052, 0.116, 1.076, IRON)


def clump(f, x, y, z, k):
    rng = Random(k * 184)
    for j in range(14):
        a = j * 2.39996
        r = rng.uniform(0.25, 0.99)
        start = f.p(x + cos(a) * r, y + sin(a) * r, z)
        for i in range(4):
            spray(
                start,
                a + i * 1.6,
                rng.uniform(0.29, 0.59),
                rng.uniform(0.855, 1.33),
                rng.uniform(-pi, pi),
                2048 + ((k * 79 + j * 11 + i) % 504),
            )
        if j % 4 == 0:
            u, v, h = start
            for q in (0, 1, 2):
                a = q * 2.11
                mesh.tri(
                    (u, v, h + 0.19),
                    (u + 0.092 * cos(a), v + 0.092 * sin(a), h + 0.59),
                    (u - 0.058 * sin(a), v + 0.058 * cos(a), h + 0.512),
                    45 + (k % 2),
                    f.k,
                )


def court(p, z, trees, k, raised):
    f = F.at(0, 0, index=19)
    if raised:
        # Recess the garden walls at the western courtyard's public path.
        solid(p, 0, z, 172, 19, GRANITE)
        for g, w in edges(p, 19):
            g.b(w / 2, 0.107, z + 1.021, w, 0.071, 0.069, IRON)
            for j in range(round(w / 1.431)):
                g.b(
                    (j + 0.5) * w / round(w / 1.431), 0.107, z, 0.048, 0.083, 1.04, IRON
                )
    else:
        plane(p, z, PAVING, 19)
    planted = p.buffer(-1.42, join_style=2)
    solid(planted, z, z + 0.29, 172, 19, 48)
    for i, (x, y) in enumerate(trees):
        assert planted.contains(sh.Point(x, y))
        h = 2.96 + 0.897 * (i % 3)
        crown(*f.p(x, y, z + 0.308), h, h * 0.327, f.k, True)
        clump(f, x, y, z + 0.301, k + i)
    cx, cy = p.centroid.coords[0]
    axis = sh.LineString(
        [
            (cx - 9, cy - 2.84),
            (cx - 2, cy + 0.153),
            (cx + 2, cy + 0.638),
            (cx + 9, cy + 1.98),
        ]
    )
    patio = axis.buffer(1.138, quad_segs=5).union(
        sh.Point(cx, cy).buffer(3.16, quad_segs=10)
    )
    ring = patio.intersection(planted)
    plane(ring, z + 0.303, PAVING, 19)
    bench(f.at(cx - 0.64, cy + 2.43, 0.19), z + 0.307)
    bench(f.at(cx + 0.64, cy - 2.43, pi + 0.19), z + 0.307)


def courts():
    # Surveyed private garden boundaries 515485459, 987213870 and 1193159002.
    court(
        sh.Polygon(
            [(-138.34, -80.05), (-152.64, -114.81), (-117, -115.17), (-116.53, -80.25)]
        ),
        4.49,
        [(-126, -86), (-122, -105), (-144, -109), (-136, -105), (-131, -87)],
        21,
        True,
    )
    court(
        sh.Polygon(
            [
                (-90.41, -87.3),
                (-90.30, -107.17),
                (-64.67, -105.25),
                (-61.46, -102.48),
                (-63.96, -79.98),
            ]
        ),
        4.491,
        [(-74, -89), (-70, -84), (-68, -100), (-82, -103), (-86, -89)],
        35,
        True,
    )
    # Existing two-storey podium at The Modern remains in fabric.
    court(
        sh.Polygon(
            [(-25.15, -75.31), (-24.57, -99.25), (11.38, -98.47), (10.82, -74.51)]
        ),
        6.86,
        [(-14, -79), (-18, -95), (-8, -94), (2, -93), (5, -80)],
        51,
        False,
    )
    links()


def lantern(f, x, y):
    mesh.shaft(*f.p(x, y, 0.112), 4.013, 0.064, IRON, f.k, 7)
    mesh.shaft(*f.p(x, y, 0.112), 0.486, 0.143, LEAD, f.k, 8)
    mesh.shaft(*f.p(x, y, 4.121), 0.057, 0.349, LIGHT, f.k, 10)
    mesh.shaft(*f.p(x, y, 4.178), 0.102, 0.392, GRAPHITE, f.k, 10)


def garden():
    # Linear park block 1161960646. A broad granite walk gives way to a
    # meandering path, with woody cover massed away from the two sightlines.
    f = F.at(0, 0, index=19)
    frame = sh.Polygon(
        [(-26.76, -22.18), (-27.16, -47.89), (29.18, -48.86), (29.59, -23.15)]
    )
    plane(frame, 0.087, PAVING, 19)
    centre = [
        (-27, -35.76),
        (-22, -34.2),
        (-16, -32.26),
        (-10, -31.82),
        (-4, -32.75),
        (0.1, -34.29),
        (5.34, -35.66),
        (11.5, -36.28),
        (18, -34.33),
        (23, -33.65),
        (29.5, -34.38),
    ]
    path = sh.LineString(centre)
    walks = sh.union_all(
        [
            path.buffer(1.84, quad_segs=4),
            sh.LineString([(-12, -21), (-13, -31), (-16, -40), (-18, -49)]).buffer(
                1.37, quad_segs=4
            ),
            sh.LineString([(12, -23), (15, -34), (14, -42), (9, -50)]).buffer(
                1.49, quad_segs=4
            ),
            sh.Point(-2, -33.72).buffer(4.04, quad_segs=12),
        ]
    )
    leaves = frame.buffer(-1.09, join_style=2).difference(walks)
    solid(leaves, 0.087, 0.297, GREY, 19, 48)
    plane(leaves.difference(leaves.buffer(-0.146, quad_segs=2)), 0.316, GRANITE, 19)
    rng = Random(71923)
    count = 0
    for i, p in enumerate(sh.get_parts(leaves)):
        for j in range(16):
            q = p.exterior.interpolate(j / 16, normalized=True)
            x, y = q.coords[0]
            cx, cy = p.representative_point().coords[0]
            x, y = x + 0.205 * (cx - x), y + 0.205 * (cy - y)
            if p.buffer(-0.63).contains(sh.Point(x, y)):
                clump(f, x, y, 0.309, 302 + i * 17 + j)
        placed = []
        for j in range(60):
            x = rng.uniform(p.bounds[0], p.bounds[2])
            y = rng.uniform(p.bounds[1], p.bounds[3])
            if not p.buffer(-1.17).contains(sh.Point(x, y)):
                continue
            if any(dist((x, y), q) < 5.94 for q in placed):
                continue
            if -24 < x < -6 and -32 < y < -26:
                continue
            if -17 < x < 17 and -37 < y < -28:
                continue
            h = rng.uniform(4.57, 8.93)
            crown(*f.p(x, y, 0.319), h, h * 0.34, f.k, True)
            understorey(*f.p(x, y, 0.31), f.k)
            placed.append((x, y))
            count += 1
    assert 8 <= count <= 23
    for x, y, a in (
        (-0.12, -31.15, -0.52),
        (-3.52, -36.38, -0.315),
        (-21.05, -33.03, 0.31),
        (10.31, -35.24, 0),
        (24.53, -32.54, -0.106),
    ):
        bench(f.at(x, y, a), 0.092)
    for j in (1, 3, 6, 8, 9):
        x, y = centre[j]
        lantern(f, x, y - 1.302)
    # Long joints mark the paving across the transverse routes.
    for x in (-13.82, -13.59, 14.81, 15.02):
        plane(
            sh.LineString([(x, -47), (x, -24)])
            .buffer(0.054, quad_segs=1)
            .intersection(walks),
            0.093,
            GRANITE,
            19,
        )


def street():
    # Preserve the live Viaduct Gardens asphalt, service lanes and retained
    # shops. Fill the pavement from the existing returned kerb to the plots.
    apron = sh.Polygon(
        [
            (-27.34, 23.31),
            (-26.21, 10.31),
            (-28.39, -10.24),
            (-29.75, -34.78),
            (-28.52, -48.31),
            (-27.49, -49.37),
            (-27.58, -122.67),
            (-23.93, -122.24),
            (-23.83, -50.2),
            (31.59, -49.95),
            (33.1, -18.71),
            (31.01, 25.38),
        ]
    )
    frame = sh.Polygon(
        [(-26.76, -22.18), (-27.16, -47.89), (29.18, -48.86), (29.59, -23.15)]
    )
    plane(apron.difference(frame), 0.116, PAVING, 19)
    # Keep the main granite walk beneath the adjoining apron. Stop short of
    # the north-south gaps between the parallel planted terraces.
    f = F.at(0, 0, index=19)
    for i in range(22):
        f.flat(-24.05, -19.16 + i * 1.804, 0.12, 4.03, 0.037, GRANITE)
    for i in range(15):
        f.flat(-24.917, -18.34 + i * 2.43, 0.123, 0.118, 2.315, GRATE)
    # Entrance mat, brass edge and shelter lighting.
    f.flat(-21.196, -0.06, 0.149, 4.15, 10.7, GRANITE)
    f.flat(-21.195, -0.06, 0.163, 3.1, 9.732, GRATE)
    for s in (-1, 1):
        f.flat(-21.19, -0.06 + s * 5.201, 0.166, 4.136, 0.073, GILT)
    for x, y in (
        (-25.56, 18.8),
        (-26.03, -15.6),
        (-27.72, -37.32),
        (-27.48, -55.3),
        (-27.8, -88.39),
        (-27.481, -106.57),
        (28.14, 8.21),
        (28.89, -14),
    ):
        lantern(f, x, y)
    for x, y in ((-25.1, 12.64), (-25.1, -11.2), (27, -9.64), (27, 10.68)):
        g = f.at(x, y, pi / 2)
        g.b(0, 0, 0.125, 3.628, 1.537, 0.479, GREY)
        g.flat(0, 0, 0.612, 3.424, 1.35, 47)
        understorey(*g.p(-0.913, 0, 0.622), f.k)
        understorey(*g.p(0.913, 0, 0.622), f.k)
    for x, y in ((26.84, -4.01), (26.84, 3.47), (18.11, 21.94), (-14.84, 20.48)):
        crown(*f.p(x, y, 0.113), 6.349, 2.223, f.k, True)
        f.flat(x, y, 0.131, 1.538, 1.761, GRATE)
    for x in (-12, -8, 9, 13):
        for u in (x - 0.38, x + 0.38):
            mesh.shaft(*f.p(u, -20.173, 0.116), 0.871, 0.042, STEEL, f.k, 6)
        f.bar((x - 0.38, -20.173, 0.966), (x + 0.38, -20.173, 0.966), 0.074, STEEL)


def run():
    office()
    housing()
    sky_pool()
    for uid in (EAST_SHOULDER, WEST_SHOULDER):
        club(*blocks()[uid])
    courts()
    street()
    garden()
