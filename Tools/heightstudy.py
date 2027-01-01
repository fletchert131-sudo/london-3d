"""Strata, Carrara and Arena. Three individual skyline and ground-level studies."""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin, tau

import mesh
import shapely as sh
from shapely.geometry.polygon import orient

from district import data
from fulham import Frame
from riverside import crown, understorey


STRATA, CARRARA, ARENA = 37726480, 534611893, 272698776
EXCLUDE = {STRATA, CARRARA, ARENA}
S = Frame(-1039.5, -1892.0, -0.22333850733815636, 60580)
C = Frame(-813.3, 2136.7, -0.3943806106916221, 60590)
A = Frame(4786.4, -1362.4, 0, 60600)
GLASS, TINT, OFFICE, SHOP = 207, 191, 235, 231
STEEL, PEARL, GRAPHITE, IRON, TIN = 227, 206, 228, 204, 229
WHITE, BLACK, STONE, BROWN, OAK = 222, 205, 212, 186, 208
GOLD, LAMP = 217, 214
PAVING, GRANITE, DRAIN = 105, 106, 110
CAMERAS = [
    S.view("Strata from Walworth", (-29, -158, 56), (0, 0, 76), 54),
    S.view("Strata turbines", (26, -61, 153), (0, -7, 139), 34),
    S.view("The roof ducts", (-18, 33, 174), (0, -5, 138), 39),
    S.view("Strata entrance", (-24.24, 12.83, 1.86), (-13.14, 8.51, 4.05), 65),
    S.view("Elephant and Castle skyline", (-38, 168, 104), (0, 0, 74), 52),
    S.view("Walworth Road shops", (18.89, 9.08, 2.07), (15.38, -1.45, 3.57), 69),
    C.view("Carrara Tower", (-117, 196, 78), (-2, 1, 73), 40),
    C.view("Carrara crown", (-57, -71, 153), (0, 0, 131), 42),
    C.view("Bollinder Place", (-11.73, -17.01, 2.18), (-2.81, -12.47, 4.24), 56),
    C.view("City Road winter gardens", (-39, 42, 34), (-9.2, 8.14, 38), 39),
    C.view("Carrara and the pool", (5.5592, -35.9895, 2.29), (6.78, -23.18, 2.97), 72),
    A.view("Arena Tower across Millwall Dock", (-114, -39, 74), (0, 0, 73), 66),
    A.view("The twisting balconies", (-48, -32, 51), (0, 0, 47), 49),
    A.view("Crossharbour Plaza", (22.37, 3.84, 1.96), (12.63, -3.65, 3.58), 63),
    A.view("The dock walk", (-23.24, 5.97, 2.09), (-12.47, -3.91, 3.47), 75),
    A.view("Arena roof", (-34, 32, 174), (0, 0, 141.2), 48),
]


def local(f, p):
    u, v = p[0] - f.x, p[1] - f.y
    return u * f.c + v * f.s, -u * f.s + v * f.c


def plots():
    frames = {STRATA: S, CARRARA: C, ARENA: A}
    return {
        i: sh.Polygon([local(frames[i], q) for q in r[0]])
        for i, r, *_ in data()["buildings"]
        if i in EXCLUDE
    }


def edges(f, p, k=0):
    for a, b in pairwise(orient(p).exterior.coords):
        if dist(a, b) > 0.034:
            yield f.at(*a, atan2(b[1] - a[1], b[0] - a[0]), k), dist(a, b)


def plane(f, p, z, m):
    for part in sh.get_parts(p):
        if part.area < 0.003:
            continue
        mesh.cap(
            [
                [f.p(*q, z) for q in list(r.coords)[:-1]]
                for r in (part.exterior, *part.interiors)
            ],
            m,
            f.k,
        )


def edging(f, p, z, h, m, top):
    for a, w in edges(f, p):
        a.wall(w / 2, 0, z, w, h, m)
    plane(f, p, z + h, top)


def seat(f, z, length):
    for s in (-1, 1):
        f.b(length * 0.39 * s, 0, z, 0.086, 0.54, 0.41, IRON)
    for j in range(6):
        f.b(0, -0.242 + j * 0.097, z + 0.41, length, 0.091, 0.083, OAK)
    f.wall(0, -0.252, z + 0.34, length * 0.813, 0.038, LAMP)


def tree(f, x, y, z, h, k):
    g = f.at(x, y, index=k)
    g.b(0, 0, z, 2.215, 1.713, 0.394, STONE)
    g.flat(0, 0, z + 0.403, 2.071, 1.562, 47)
    crown(*g.p(0, 0, z + 0.414), h, 0.34 * h, g.k, True)
    understorey(*g.p(0, 0, z + 0.412), g.k)


def lamp(f, x, y):
    g = f.at(x, y)
    mesh.shaft(*g.p(0, 0, 0.112), 4.092, 0.067, GRAPHITE, g.k, 8)
    mesh.shaft(*g.p(0, 0, 0.112), 0.774, 0.109, IRON, g.k, 8)
    mesh.shaft(*g.p(0, 0, 4.176), 0.094, 0.347, LAMP, g.k, 10)
    mesh.shaft(*g.p(0, 0, 4.27), 0.145, 0.428, GRAPHITE, g.k, 10)


def threshold(f, w, legend, number, material):
    # Double entrance set behind a covered external threshold. Recesses,
    # glazing beads and edge light sit on separate planes in the local frame.
    f.b(0, -0.172, 0.139, w, 0.36, 4.246, material)
    for s in (-1, 1):
        f.wall(s * 0.621, -0.382, 0.245, 1.149, 3.144, TINT)
        f.b(s * 0.147, -0.462, 0.965, 0.044, 0.119, 1.046, STEEL)
        f.wall(s * w * 0.5 * 0.739, -0.378, 0.314, w * 0.218, 3.11, OFFICE)
        f.b(s * 1.276, -0.352, 0.166, 0.131, 0.195, 3.393, STEEL)
        f.b(s * (w / 2 - 0.078), -0.338, 0.143, 0.146, 0.145, 3.431, STEEL)
    f.b(0, -0.757, 3.48, w + 0.183, 1.52, 0.193, material)
    f.flat(0, -1.369, 3.458, w * 0.934, 0.084, LAMP)
    f.flat(0, -1.01, 0.155, 2.716, 1.376, DRAIN)
    f.sign(legend, 0, -0.364, 3.815, min(w - 0.29, 0.348 * len(legend)), 0.299, LAMP)
    if number:
        f.b(w / 2 - 0.26, -0.484, 1.558, 0.478, 0.111, 0.497, material)
        f.sign(number, w / 2 - 0.26, -0.548, 1.684, 0.304, 0.239, GOLD)


def storefront(f, w, h, display):
    f.wall(w / 2, 0, 0.01, w, h, SHOP if display else GLASS)
    n = max(1, round(w / 1.53))
    for i in range(n):
        f.b(i * w / n, -0.058, 0.117, 0.084, 0.141, h - 0.135, IRON)
    f.wall(w / 2, -0.057, 0.151, w, 0.294, STONE)
    f.b(w / 2, -0.08, 3.47, w, 0.224, 0.433, GRAPHITE)
    f.wall(w / 2, -0.211, 3.63, w * 0.872, 0.047, STEEL)
    f.wall(w * 0.5, -0.03, 4.83, w, 0.081, STEEL)
    if display and w > 3.52:
        # Warm timber stall risers and individual brass display rails.
        f.b(w * 0.5, -0.137, 0.304, w - 0.126, 0.273, 0.396, OAK)
        for i in range(n):
            x = (i + 0.5) * w / n
            f.b(x, -0.161, 3.296, w / n - 0.145, 0.397, 0.167, TIN)
            f.flat(x, -0.252, 3.281, w / n - 0.327, 0.111, LAMP)
            f.wall(x, -0.082, 2.386, w / n - 0.118, 0.034, BROWN)


def retail(f, x, y, angle):
    # A table, planters and rising stools on the opening side of the bay.
    g = f.at(x, y, angle)
    for u in (-1.29, 1.29):
        mesh.shaft(*g.p(u, 0, 0.128), 0.672, 0.057, IRON, g.k, 8)
        mesh.shaft(*g.p(u, 0, 0.8), 0.068, 0.427, OAK, g.k, 12)
        for s in (-1, 1):
            g.b(u + s * 0.654, 0, 0.122, 0.315, 0.318, 0.382, IRON)
            g.b(u + s * 0.654, 0, 0.504, 0.412, 0.408, 0.068, OAK)


# --- Strata ---------------------------------------------------------------

HUB = 138.44
RAD = 4.5
X_AXIS = (-11.054, 0, 11.054)


def south(x):
    return -14.19 + 1.61 * (x / 17.66) ** 2


def crown_z(y):
    return 147 - 0.92 * (y + 14.19)


def rear(z):
    return -14.19 + (147 - z) / 0.92


def wheel(f, x, j):
    # The nine-metre rotors are stationary. Keep the annulus open around
    # the blades. The rear rim is elliptical on the inclined roof plane.
    def circum(r, stage):
        pts = []
        for n in range(56):
            t = n * tau / 56
            u, z = x + r * cos(t), HUB + r * sin(t)
            y = stage(u, z)
            pts.append(f.p(u, y, z))
        return pts

    outer = circum(5.199, lambda u, z: south(u) - 0.087)
    lip = circum(4.927, lambda u, z: south(u) - 0.198)
    inner = circum(4.737, lambda u, z: south(u) + 0.382)
    back = circum(4.699, lambda u, z: rear(z) - 0.241)
    inside = circum(4.827, lambda u, z: rear(z) + 0.086)
    aft = circum(5.133, lambda u, z: rear(z) + 0.047)
    for a, b, m in (
        (outer, lip, PEARL),
        (lip, inner, STEEL),
        (inner, back, TIN),
        (back, inside, IRON),
        (inside, aft, PEARL),
    ):
        mesh.shell(a, b, m, f.k)
    for t in (0.17, 0.34, 0.57, 0.79):

        def belt(s, t=t):
            return circum(
                4.685, lambda u, z: south(u) + 0.4 + t * (rear(z) - south(u) - 0.75) + s
            )

        mesh.shell(belt(0), belt(0.089), STEEL, f.k)
    # Three lower supports, casing and five twisted blades.
    y = south(x) + 2.217
    for a in (-0.64, 0, 0.64):
        f.bar(
            (x + 4.73 * sin(a), y + 0.64, HUB - 4.73 * cos(a)),
            (x, y + 0.37, HUB),
            0.177,
            IRON,
        )

    def hub(r, v):
        return circum(r, lambda u, z: y + v)

    for a, b, m in (
        (hub(0.63, 0.837), hub(0.627, -0.136), TIN),
        (hub(0.627, -0.136), hub(0.448, -0.407), STEEL),
        (hub(0.448, -0.407), hub(0.281, -0.583), PEARL),
    ):
        mesh.shell(a, b, m, f.k)
    for v, r in ((-0.583, 0.281), (0.836, 0.626)):
        loop = hub(r, v)
        for a, b in pairwise(loop + loop[:1]):
            mesh.tri(f.p(x, y + v, HUB), a, b, WHITE, f.k)
    for n in range(5):
        angle = n * tau / 5 + 0.19 + j * 0.437

        def wing(r, t, v, angle=angle):
            return f.p(
                x + r * cos(angle) - t * sin(angle),
                y + v,
                HUB + r * sin(angle) + t * cos(angle),
            )

        stations = (
            (0.494, 0.089, 0.151),
            (0.98, 0.378, 0.134),
            (2.09, 0.549, 0.079),
            (3.69, 0.268, -0.067),
            (RAD, 0.095, -0.158),
        )
        for (r, w, z), (rr, ww, zz) in pairwise(stations):
            a = wing(r, -0.32 * w, z + 0.058)
            b = wing(rr, -0.32 * ww, zz + 0.058)
            c = wing(rr, 0.05 * ww, zz - 0.063)
            d = wing(r, 0.05 * w, z - 0.063)
            mesh.quad(a, b, c, d, STEEL, f.k)
            mesh.quad(c, d, wing(r, 0.68 * w, z), wing(rr, 0.68 * ww, zz), PEARL, f.k)


def apertures(tail):
    import numpy as np
    import mapbox_earcut as ear

    f = S.at(0, 0, index=1)
    front = [(-17.78, 130.12), (17.53, 130.12)]
    for i in range(24, -1, -1):
        x = -17.78 + 35.31 * i / 24
        front.append((x, crown_z(south(x))))
    holes = [
        [
            (x + 4.961 * cos(tau * i / 56), HUB + 4.961 * sin(tau * i / 56))
            for i in range(56)
        ]
        for x in X_AXIS
    ]
    # Project narrow vertical strips of a wall perforated in elevation.
    # This keeps the springing on the curved southern ribbons below.
    upright = sh.Polygon(front, holes)
    for a, b in pairwise(reversed(front[2:])):
        for part in sh.get_parts(upright.intersection(sh.box(a[0], 128, b[0], 149))):
            if part.area < 0.0005:
                continue
            flat = np.array(list(part.exterior.coords)[:-1], dtype="f8")
            ends = np.array([len(flat)], dtype="u4")
            for i, j, k in ear.triangulate_float64(flat, ends).reshape(-1, 3):
                mesh.tri(*(f.p(x, south(x), z) for x, z in flat[[i, j, k]]), IRON, f.k)
    ext = [f.p(x, south(x), crown_z(south(x))) for x, z in reversed(front[2:])]
    ext.extend(f.p(x, y, crown_z(y)) for x, y in tail[1:-1])
    rims = [[f.p(x, rear(z), z) for x, z in q] for q in holes]
    mesh.cap([ext, *rims], TIN, f.k)
    for j, x in enumerate(X_AXIS):
        wheel(f, x, j)
    roof = sh.Polygon([(x, south(x)) for x, z in reversed(front[2:])] + tail[1:-1])
    windows = sh.union_all([sh.Polygon([(x, rear(z)) for x, z in q]) for q in holes])
    assert roof.contains(windows)
    # Silver seams follow the fall, terminating at each duct.
    for i in range(-10, 11):
        x = 1.645 * i
        joins = sh.LineString([(x, -15), (x, 21)]).intersection(
            roof.difference(windows.buffer(0.21))
        )
        for l in sh.get_parts(joins):
            if l.length < 0.27:
                continue
            u = l.coords[0][1]
            v = l.coords[-1][1]
            f.bar((x, u, crown_z(u) + 0.042), (x, v, crown_z(v) + 0.042), 0.058, STEEL)


def ribbon(a, b, j, front):
    # Strata has alternating white aluminium and dark glazed verticals
    # over uninterrupted floor-to-ceiling windows.
    f, w = paired(S, a, b)
    z0 = 8.53
    z1, z2 = (130.12, 130.12) if front else (crown_z(a[1]), crown_z(b[1]))
    z = min(z1, z2)
    f.plate((0, 0, z0), (w, 0, z0), (w, 0, z2), (0, 0, z1), GLASS)
    style = (0, 2, 1, 0, 1, 3, 2, 0, 0, 2, 3, 1, 1, 0, 2, 2, 1)[j % 17]
    width = (0.072, 0.168, 0.268, 0.386)[style]
    mat = WHITE if style in (1, 3) else STEEL
    f.plate(
        (0, -0.122, z0),
        (width, -0.122, z0),
        (width, -0.122, z1 + (z2 - z1) * width / w),
        (0, -0.122, z1),
        mat,
    )
    f.plate((0, 0, z0), (0, -0.122, z0), (0, -0.122, z1), (0, 0, z1), IRON)
    f.plate(
        (width, 0, z0),
        (width, -0.122, z0),
        (width, -0.122, z1 + (z2 - z1) * width / w),
        (width, 0, z1 + (z2 - z1) * width / w),
        STEEL,
    )
    f.wall(0.678 * w, -0.057, z0, 0.049, z - z0, GRAPHITE)
    f.wall(0.862 * w, -0.044, z0, 0.061, z - z0, STEEL)
    for i in range(41):
        b = z0 + 2.963 * i
        if b + 0.465 > z:
            break
        f.wall(w / 2, -0.023, b, w, 0.368, BLACK)
        f.wall(w / 2, -0.061, b + 0.331, w, 0.071, TIN)
        if style == 3 and i % 4 == 2 or style == 1 and i % 5 == 1:
            f.wall(w * 0.48, -0.076, b + 0.418, 0.345 * w, 2.354, OFFICE)
        if style == 2 and (i + j) % 7 < 3:
            f.wall(w * 0.258, -0.089, b + 0.041, w * 0.212, 2.885, PEARL)
    f.plate(
        (0, -0.158, z1 - 0.248),
        (w, -0.158, z2 - 0.248),
        (w, -0.158, z2),
        (0, -0.158, z1),
        STEEL,
    )


def paired(base, a, b):
    return base.at(*a, atan2(b[1] - a[1], b[0] - a[0])), dist(a, b)


def strata(p):
    source = list(p.exterior.coords)
    tail = source[6:]
    tail[0] = (17.53, south(17.53))
    tail[-1] = (-17.78, south(-17.78))
    line = [
        (-17.78 + 35.31 * i / 24, south(-17.78 + 35.31 * i / 24)) for i in range(25)
    ]
    shell = sh.Polygon(line + tail[1:-1])
    apertures(tail)
    for j, (a, b) in enumerate(pairwise(line)):
        ribbon(a, b, j, True)
    serial = 24
    for a, b in pairwise(tail):
        n = max(1, round(dist(a, b) / 1.545))
        for i in range(n):
            s = tuple(v + (u - v) * i / n for v, u in zip(a, b))
            t = tuple(v + (u - v) * (i + 1) / n for v, u in zip(a, b))
            ribbon(s, t, serial, False)
            serial += 1
    # Double-height ground frontage. Pull glazing back at both mapped paths.
    g = S.at(0, 0, index=2)
    plane(g, shell, 8.531, TIN)
    ground = shell.buffer(-1.345, quad_segs=2).simplify(0.31)
    for a, w in edges(g, ground):
        x, y = local(S, a.p(w / 2, 0, 0))
        storefront(a, w, 8.55, y > -4.86)
        a.b(w / 2, -0.192, 7.958, w, 0.46, 0.583, GRAPHITE)
        a.flat(w / 2, -0.354, 7.941, w * 0.731, 0.072, LAMP)
        if w > 3.1:
            mesh.shaft(*a.p(0.726, -0.16, 0.099), 8.439, 0.174, STEEL, a.k, 12)
    a, w = max(
        ((a, w) for a, w in edges(g, ground) if local(S, a.p(w / 2, 0, 0))[0] < -10.42),
        key=lambda t: t[1],
    )
    threshold(a.at(w / 2, 0), min(5.834, w - 0.08), "STRATA SE1", "", GRAPHITE)
    # Ground display, café fittings and the splayed Walworth Road forecourt.
    cover = sh.Polygon(
        [
            (-21.41, -16.78),
            (-18.127, -17.52),
            (19.67, -16.31),
            (21.01, 14.61),
            (17.17, 19.54),
            (3.16, 22.19),
            (-21.891, 20.682),
            (-24.71, 4.43),
        ]
    )
    plane(g, cover, 0.103, PAVING)
    for i in range(9):
        g.flat(-6.66 - i * 1.518, 15.931, 0.106, 0.028, 7.758, GRANITE)
    tree(g, -10.24, 17.093, 0.104, 5.877, 1)
    seat(g.at(-10.06, 18.372, 0.105), 0.108, 2.334)
    retail(g, -13.83, 12.227, -0.853)
    lamp(g, -19.85, 8.172)
    lamp(g, -2.541, 18.639)


# --- Carrara --------------------------------------------------------------

HEAD = 149.6
FOOT = 8.75
PITCH = 3.323
EAVES = FOOT + 40 * PITCH


def winter(f, x, w, pitch, depth, glazed):
    # Typical 5–7 m² winter gardens. Two radiused outer corners finish the
    # aluminium strips. Reflected glass on the return deepens at oblique angles.
    g = f.at(x, 0)
    r = min(depth * 0.41, w * 0.19)
    plan = [(-w / 2, -0.069), (-w / 2, -depth + r)]
    for s in (-1, 1):
        for j in range(4):
            t = -pi + j * pi / 6 if s < 0 else -pi / 2 + j * pi / 6
            if s < 0 and j == 0:
                continue
            plan.append((s * (w / 2 - r) + r * cos(t), -depth + r + r * sin(t)))
    plan.append((w / 2, -0.069))

    def strip(z, h, m):
        mesh.shell([g.p(*q, z) for q in plan], [g.p(*q, z + h) for q in plan], m, g.k)

    def cap(z, m):
        mesh.cap([[g.p(*q, z) for q in plan]], m, g.k)

    strip(FOOT, EAVES - FOOT, GLASS if glazed else TINT)
    for i in range(40):
        z = FOOT + i * pitch
        strip(z, 0.203, STEEL)
        if i == 0:
            cap(z - 0.016, IRON)
        g.wall(0, -depth - 0.036, z + 0.193, w - 2 * r, 0.078, PEARL)
        g.wall(0, -depth - 0.017, z + 1.044, w - 2 * r, 0.055, GRAPHITE)
        if i % 3 == 2:
            g.wall(0, -depth - 0.016, z + 2.746, w - 2 * r, 0.166, IRON)
    for j in range(1, 5):
        u = (j / 5 - 0.5) * (w - 2 * r)
        g.b(u, -depth - 0.052, FOOT, 0.059, 0.114, EAVES - FOOT, IRON)
    for s in (-1, 1):
        for u, v in ((s * (w * 0.5 - r), -depth), (s * w * 0.5, -depth + r)):
            g.b(u, v, FOOT, 0.116, 0.114, EAVES - FOOT, STEEL)
    cap(EAVES, TIN)
    strip(EAVES, 0.146, PEARL)


def glazed_bay(f, w, z):
    # An alternating dark and silver frame sits in front of the glass.
    count = max(1, round(w / 1.66))
    width = w / count
    f.wall(w / 2, 0, z, w, EAVES - z, GLASS)
    for j in range(count):
        x = j * width
        if j % 3 == 0:
            f.b(x, -0.148, z, 0.198, 0.352, EAVES - z, IRON)
            f.wall(x, -0.331, z, 0.076, EAVES - z, STEEL)
        else:
            f.b(x, -0.063, z, 0.088, 0.142, EAVES - z, GRAPHITE)
        f.wall(x + width * 0.498, -0.04, z, 0.039, EAVES - z, TIN)
        if j % 5 == 1:
            f.wall(x + width * 0.119, -0.064, z, 0.213, EAVES - z, IRON)
    for j in range(40):
        b = FOOT + j * PITCH
        if b < z - 0.05:
            continue
        f.wall(0.5 * w, -0.056, b, w, 0.472, IRON)
        f.wall(0.5 * w, -0.071, b + 0.437, w, 0.067, STEEL)
        f.wall(0.5 * w, -0.049, b + 2.836, w, 0.055, TIN)
        if j % 4 == 3:
            f.b(w * 0.5, -0.17, b + 0.012, w, 0.38, 0.215, STEEL)
        if count > 6 and j % 2:
            x = width * ((j * 7 + count) % (count - 1) + 0.5)
            f.wall(x, -0.052, b + 0.553, width * 0.844, 2.169, OFFICE)
    f.b(w / 2, -0.123, EAVES - 0.27, w, 0.294, 0.276, PEARL)


def crown_plant(g, z, w, d, h):
    g.b(0, 0, z, w, d, h, IRON)
    g.b(0, 0, z + h, w + 0.051, d + 0.083, 0.108, STEEL)
    for i in range(2):
        u = (i - 0.5) * w * 0.45
        mesh.shaft(*g.p(u, 0, z + h + 0.077), 0.109, d * 0.343, GRAPHITE, g.k, 16)
        mesh.shaft(*g.p(u, 0, z + h + 0.179), 0.089, d * 0.074, STEEL, g.k, 8)
        for j in range(6):
            a = j * pi / 3
            g.bar(
                (u, 0, z + h + 0.231),
                (u + d * 0.307 * cos(a), d * 0.307 * sin(a), z + h + 0.231),
                0.083,
                TIN,
            )


def penthouses(p):
    f = C.at(0, 0, index=1)
    # Separate the maintenance screen from the residential elevation.
    plane(f, p, EAVES, TIN)
    for a, w in edges(f, p):
        a.b(w / 2, 0.116, EAVES, w, 0.221, 0.64, TIN)
        a.b(w / 2, 0.064, EAVES + 0.64, w, 0.222, 0.062, STEEL)
    inward = p.buffer(-2.119, join_style=2).simplify(0.61)
    for a, w in edges(f, inward):
        a.wall(w / 2, 0, EAVES, w, HEAD - EAVES - 0.348, IRON)
        n = max(1, round(w / 0.823))
        for j in range(n):
            a.b(w * j / n, -0.101, EAVES, 0.119, 0.259, HEAD - EAVES - 0.283, STEEL)
        for j in range(12):
            a.wall(w / 2, -0.086, EAVES + 0.523 + j * 0.519, w, 0.119, TIN)
        a.b(0.5 * w, -0.067, HEAD - 0.362, w, 0.326, 0.362, STEEL)
    plane(f, inward, HEAD - 1.416, 19)
    for x in (-10.22, -1.61, 7.0, 15.61):
        crown_plant(f.at(x, 4.17), HEAD - 1.412, 6.833, 4.159, 1.01)
    f.b(5.77, -4.476, HEAD - 0.154, 24.996, 5.612, 0.079, TIN)
    for j in range(21):
        f.flat(-5.813 + 1.157 * j, -4.481, HEAD - 0.061, 0.996, 5.131, GRAPHITE)


def carrara(p):
    f = C.at(0, 0, index=2)
    # The Aurora Apartments share the short eastern wall up to the lower roof.
    for g, w in edges(C, p):
        x, y = local(C, g.p(0.5 * w, 0, 0))
        if w < 4.1:
            g.wall(w / 2, 0, FOOT, w, EAVES - FOOT, GRAPHITE)
            if w > 1.8:
                for j in range(40):
                    g.wall(
                        w / 2,
                        -0.051,
                        FOOT + j * PITCH + 0.331,
                        w * 0.867,
                        2.694,
                        OFFICE,
                    )
                    g.wall(w / 2, -0.067, FOOT + j * PITCH + 0.127, w, 0.094, STEEL)
            continue
        low = FOOT + 5 * PITCH if x > 21 else FOOT
        glazed_bay(g, w, low)
        if low > FOOT:
            continue
        if y > 8:
            # Three street-facing projecting pods and their metal spine.
            winter(g, 0.496 * w, 5.91, PITCH, 1.112, True)
        elif y < -9 and w > 17:
            winter(g, 0.54 * w, 6.284, PITCH, 1.037, True)
        elif x < -16:
            for a in (0.268, 0.738):
                winter(g, w * a, 5.415, PITCH, 0.978, False)
    penthouses(p)
    plane(f, p, FOOT - 0.077, TIN)
    # Entrance on the mapped Bollinder Place return. A full-height recessed
    # bronze canopy clears the path on the south side and the corner stair.
    base = p.buffer(-1.426, join_style=2).simplify(1.68)
    for g, w in edges(f, base):
        x, y = local(C, g.p(w / 2, 0, 0))
        storefront(g, w, FOOT, y > 4)
        if y < -9 and w > 12:
            threshold(g.at(w * 0.393, 0), 6.34, "CARRARA TOWER", "1", IRON)
        if x < -14 and w > 20:
            g.b(w / 2, -0.306, 5.2, w * 0.71, 0.58, 1.188, IRON)
            g.sign("250 CITY ROAD", 0.5 * w, -0.616, 5.458, 8.52, 0.665, LAMP)
        n = max(1, round(w / 4.169))
        for i in range(n):
            q = (i + 0.5) * w / n
            if y < -9 and abs(q - w * 0.393) < 3.541:
                continue
            g.b(q, -0.336, 0.116, 0.398, 0.791, FOOT - 0.165, STONE)
            g.wall(q, -0.738, 0.361, 0.171, 7.632, PEARL)
            g.flat(i * w / n, -0.658, FOOT - 0.132, 1.326, 0.15, LAMP)
        g.b(w / 2, -0.489, FOOT - 0.712, w, 0.949, 0.563, TIN)
    # City Road pavement and the garden on the other side. Keep existing
    # stairs, pond, path network and access to the adjoining hotel.
    apron = sh.Polygon(
        [
            (-37.08, 15.08),
            (-33.65, 8.198),
            (-17.022, -10.97),
            (-5.5, -24.52),
            (7.48, -22.06),
            (22.43, -16.52),
            (22.24, 16.21),
            (-19.54, 16.57),
        ]
    )
    plane(f, apron, 0.103, PAVING)
    for i in range(20):
        f.flat(-29.91 + i * 2.58, 12.827, 0.106, 0.039, 3.5, GRANITE)
    f.flat(-5.201, 14.071, 0.108, 48.09, 0.148, DRAIN)
    for u in (-20.421, -3.61, 14.68):
        seat(f.at(u, 12.714, pi), 0.115, 2.792)
    for u in (-24.66, -1.274, 18.36):
        lamp(f, u, 12.441)
    # Low walls and rippling water follow the small diagonal pool, with a
    # transverse stone path at its throat. Original water remains underneath.
    pond = sh.Polygon(
        [
            (8.2, -28.7),
            (5.8, -25.7),
            (7.8, -23.7),
            (16.8, -32.6),
            (14.8, -34.7),
            (9.3, -29.8),
            (8.3, -30.8),
            (7.2, -29.7),
        ]
    )
    banks = sh.union_all(
        [
            sh.LineString(a).buffer(1.303, quad_segs=3)
            for a in (
                [(19.77, -33.33), (17.53, -31.7), (4.23, -18.53)],
                [(8.15, -22.36), (11.26, -19.19)],
                [(6.66, -36.98), (9.84, -34.04), (14.83, -35.64), (18.37, -32.31)],
                [(-3.47, -26.98), (-0.26, -23.98), (4.84, -25.67), (8.15, -22.36)],
            )
        ]
    )
    kerb = sh.get_parts(pond.buffer(0.23, quad_segs=2).difference(banks))
    kerb = max(kerb, key=lambda g: g.area)
    edging(f, kerb, 0.068, 0.236, STONE, GRANITE)
    plane(Frame(f.x, f.y, f.a, 59201), kerb.buffer(-0.13), 0.317, 2)
    for x, y in ((10.76, -26.93), (12.39, -28.54), (14.071, -30.18)):
        g = f.at(x, y, -pi / 4)
        g.b(0, 0, 0.181, 1.099, 0.286, 0.202, STEEL)
        g.wall(0, -0.153, 0.214, 0.688, 0.101, 216)
    for x, y in ((-6.49, -20.125), (0.017, -20.78), (16.95, -21.2)):
        tree(f, x, y, 0.089, 4.718, 1)


# --- Arena ---------------------------------------------------------------

SEGMENTS = 54
RADIAL = 13.604
PLAZA = 7.173
RESTAURANT = 137.804


def reach(level):
    # Galliard's numbered plans put the first maximum at 13 and the
    # return through the centre at 23. The final two decks line up.
    if level < 13:
        return sin(0.5 * pi * (level - 2) / 11)
    if level < 23:
        return cos(0.5 * pi * (level - 13) / 10)
    return -sin(0.5 * pi * min(1, (level - 23) / 21))


def rim(level, j):
    # Radius to an ellipse, solved in the same radial plane as the mullion.
    # A shallow transverse displacement carries the crest past each bay.
    t = j * tau / SEGMENTS
    delta = reach(level)
    theta = 0.415 + (level - 2) * 0.033 + 0.419 * delta
    a, b = 17.927, 15.524
    radius = (cos(t - theta) ** 2 / a**2 + sin(t - theta) ** 2 / b**2) ** (-0.5)
    return (radius * cos(t) + 0.177 * delta, radius * sin(t) - 1.802 * delta)


def radius(j, r):
    t = j * tau / SEGMENTS
    return r * cos(t), r * sin(t)


def cylindrical(f, z, h, r, m):
    mesh.shell(
        [f.p(*radius(i, r), z) for i in range(SEGMENTS)],
        [f.p(*radius(i, r), z + h) for i in range(SEGMENTS)],
        m,
        f.k,
    )


def deck(level, z, f):
    def circle(height):
        return [f.p(*radius(j, RADIAL - 0.034), height) for j in range(SEGMENTS)]

    def line(height):
        return [f.p(*rim(level, j), height) for j in range(SEGMENTS)]

    low, high = line(z - 0.152), line(z + 0.114)
    lip = line(z + 0.177)
    glass = line(z + 1.107)
    mesh.shell(circle(z - 0.152), low, GRAPHITE, f.k)
    mesh.shell(low, high, PEARL, f.k)
    mesh.shell(high, lip, STEEL, f.k)
    mesh.shell(lip, circle(z + 0.177), TIN, f.k)
    mesh.shell(lip, glass, TINT, f.k)
    mesh.shell(glass, line(z + 1.174), PEARL, f.k)
    # Nine flats split the ring into private terraces on a typical floor.
    step = 6 if level <= 37 else 9
    for j in range(0, SEGMENTS, step):
        a, b = radius(j, RADIAL), rim(level, j)
        if dist(a, b) < 0.33:
            continue
        g, w = paired(f, a, b)
        g.wall(0.435 * w, 0, z + 0.174, 0.87 * w, 1.714, TIN)
        g.wall(0.967 * w, 0, z + 0.174, 0.066 * w, 0.961, STEEL)
        g.wall(0.19 * w, -0.018, z + 0.205, 0.227 * w, 1.59, TINT)
        if level % 4 == 1 and dist(a, b) > 3.03:
            # Narrow seat behind the privacy screen.
            g.flat(0.52 * w, 0.294, z + 0.577, w * 0.526, 0.429, OAK)
            g.wall(0.52 * w, 0.107, z + 0.182, 0.533 * w, 0.394, GRAPHITE)


def dock():
    f = A.at(0, 0, index=3)
    # Trace the water edge of Millwall Inner Dock. The coping and rail
    # follow the actual offset north of the bend along Oakland Quay.
    a, b = (-31.827, -29.62), (-25.771, 27.94)
    g, w = paired(f, a, b)
    g.b(w / 2, 0, -1.456, w, 0.425, 1.678, STONE)
    g.b(w / 2, 0, 0.222, w, 0.493, 0.134, GRANITE)
    for z in (0.639, 0.927, 1.337):
        g.b(w / 2, 0, z, w, 0.049, 0.041, STEEL)
    for i in range(26):
        x = w * i / 25
        g.b(x, 0, 0.338, 0.071, 0.064, 1.014, IRON)
        if i % 6 == 2:
            g.b(x, 0, 1.328, 0.122, 0.117, 0.257, IRON)
            g.wall(x, -0.064, 1.413, 0.082, 0.106, LAMP)
    for i in (2, 8, 14, 20):
        x = w * i / 25
        g.b(x, 0.249, -1.267, 0.568, 0.334, 1.416, BLACK)
    area = sh.Polygon(
        [
            a,
            b,
            (-20.824, 25.463),
            (-8.992, 22.24),
            (12.981, 21.88),
            (30.91, 14.351),
            (33.91, -8.77),
            (22.12, -18.773),
            (10.83, -22.34),
            (2.713, -24.331),
            (-15.317, -22.342),
            (-25.75, -22.15),
        ]
    )
    plane(f, area, 0.096, PAVING)
    g.flat(w / 2, -1.036, 0.112, w, 0.149, GRANITE)
    for i in range(27):
        g.flat((i + 0.24) * w / 27, -2.851, 0.115, 0.036, 4.64, GRANITE)
    for x, y, turn in (
        (-19.09, 8.457, -1.284),
        (-16.95, -12.42, -1.415),
        (-9.95, -17.24, -0.164),
        (21.86, 9.06, 0.712),
    ):
        seat(f.at(x, y, turn), 0.114, 2.98)
    tree(f, -19.724, 11.429, 0.102, 5.818, 1)
    tree(f, 19.216, -3.411, 0.102, 6.118, 1)
    tree(f, 22.396, 11.741, 0.104, 7.921, 1)
    for x, y in ((-22.7, 10.06), (-23.71, -12.69), (18.05, -8.74), (13.64, 16.83)):
        lamp(f, x, y)


def arena_base():
    g = A.at(0, 0, index=2)
    # Recessed lobby and a café to the west, opening toward the dock.
    for i in range(SEGMENTS):
        f, w = paired(g, radius(i, 13.711), radius(i + 1, 13.711))
        display = 21 <= i <= 32
        f.wall(w / 2, 0, 0.122, w, PLAZA - 0.125, SHOP if display else GLASS)
        f.wall(w / 2, -0.026, 0.204, w, 0.37, TIN)
        f.b(0, -0.061, 0.136, 0.093, 0.138, PLAZA - 0.168, STEEL)
        f.b(0.5 * w, -0.085, 3.66, w, 0.191, 0.222, GRAPHITE)
        if (i + 1) % 6 == 4:
            x, y = radius(i, 14.413)
            mesh.shaft(*g.p(x, y, 0.107), PLAZA - 0.116, 0.186, STEEL, g.k, 10)
            mesh.shaft(*g.p(x, y, 0.117), 0.591, 0.252, GRAPHITE, g.k, 10)
        f.flat(w / 2, -0.417, PLAZA - 0.193, w * 0.47, 0.144, LAMP)
    mesh.cap(
        [[g.p(*radius(j, RADIAL), PLAZA - 0.161) for j in range(SEGMENTS)]], TIN, g.k
    )
    h = g.at(13.674, 0, pi / 2)
    threshold(h, 6.032, "ARENA TOWER", "25", IRON)
    h.b(0, -0.796, 4.379, 7.462, 2.419, 0.362, STEEL)
    h.flat(0, -1.726, 4.354, 7.18, 0.137, LAMP)
    c = g.at(-13.678, 0, -pi / 2)
    threshold(c, 4.61, "CAFE", "", OAK)
    for s in (-1, 1):
        retail(c, 3.66 * s, -3.244, 0.119 * s)
        c.b(s * 3.91, -0.918, 3.362, 3.018, 3.08, 0.153, PEARL)
        c.wall(s * 3.91, -2.471, 3.251, 3.02, 0.226, TIN)
        c.flat(s * 3.91, -2.286, 3.302, 2.868, 0.073, LAMP)


def arena_top():
    f = A.at(0, 0, index=1)
    # The original scheme provides a tall glazed dining room and terrace.
    # Keep the silhouette and avoid assuming a particular current tenant.
    z = RESTAURANT
    cylindrical(f, z, 10.44, 12.621, TINT)
    deck(44, z, f)
    mesh.cap(
        [[f.p(*radius(j, 14.093), z + 0.148) for j in range(SEGMENTS)]], STONE, f.k
    )
    for j in range(SEGMENTS):
        x, y = radius(j, 12.701)
        a = f.at(x, y, j * tau / SEGMENTS + pi / 2)
        a.b(0, 0, z, 0.127, 0.163, 10.43, STEEL)
        if j % 3 == 1:
            a.wall(0.796, -0.046, z + 0.306, 1.402, 8.964, OFFICE)
        if j % 3 == 0:
            x, y = radius(j, 14.123)
            mesh.shaft(*f.p(x, y, z + 0.153), 0.807, 0.536, IRON, f.k, 8)
            mesh.shaft(*f.p(x, y, z + 0.946), 0.047, 0.591, STONE, f.k, 10)
            understorey(*f.p(x, y, z + 1), f.k)
    for h in (3.584, 7.173):
        cylindrical(f, z + h, 0.251, 12.878, STEEL)
    lip = [f.p(*rim(45, j), 148.121) for j in range(SEGMENTS)]
    cap = [f.p(*rim(45, j), 148.513) for j in range(SEGMENTS)]
    mesh.shell(lip, cap, PEARL, f.k)
    mesh.cap([lip], IRON, f.k)
    mesh.cap([cap], TIN, f.k)
    cylindrical(f, 148.502, 1.498, 11.735, STEEL)
    cylindrical(f, 149.09, 0.746, 11.79, IRON)
    mesh.cap([[f.p(*radius(j, 11.735), 148.559) for j in range(SEGMENTS)]], 19, f.k)
    for i in range(-2, 3):
        f.b(i * 3.88, 0, 148.54, 2.924, 9.69, 1.307, TIN)
        for j in range(7):
            f.flat(i * 3.88, (j - 3) * 1.354, 149.859, 2.664, 1.236, GRAPHITE)


def arena(p):
    assert abs(sh.Point(0, 0).distance(p.exterior) - 15.63) < 0.45
    cylindrical(A, PLAZA, RESTAURANT - PLAZA, RADIAL, GLASS)
    for j in range(SEGMENTS):
        x, y = radius(j, RADIAL + 0.061)
        f = A.at(x, y, tau * j / SEGMENTS + pi / 2)
        f.b(0, 0, PLAZA, 0.081, 0.142, RESTAURANT - PLAZA, STEEL)
    for i in range(2, 44):
        z = PLAZA + (RESTAURANT - PLAZA) * (i - 2) / 42
        deck(i, z, A)
    arena_top()
    arena_base()
    dock()


def run():
    p = plots()
    strata(p[STRATA])
    carrara(p[CARRARA])
    arena(p[ARENA])
    import elephant
    elephant.run()
    import borough_depth
    borough_depth.run()
