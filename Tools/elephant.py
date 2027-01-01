"""South of Waterloo. See Tests/Elephant.md for survey constraints and references."""

import json
from itertools import pairwise
from math import dist

import mesh
from fulham import Frame
from merchants import door, front, light, pane, rim
from mesh import poly, prism, shaft, tri
from shapely.geometry.polygon import orient

HIGHPOINT, ONE, SOUTHWARK, LUMINA = 527051892, 531655892, 511760789, 1500853969
CONQUEST, SHELL, THIRTY, CASSON, FOUR, YORK, SEVEN, PERSPECTIVE, URBAN = (
    390068292,
    46250966,
    535308530,
    535308531,
    535308535,
    535308533,
    535308528,
    23485807,
    477481620,
)
DRAPER, PAVILION, CASTLE = 79415698, 6434672, 432913911
EXCLUDE = {HIGHPOINT, ONE, SOUTHWARK, LUMINA, DRAPER, PAVILION, CASTLE}
INNER = {
    SOUTHWARK,
    CONQUEST,
    SHELL,
    THIRTY,
    CASSON,
    FOUR,
    YORK,
    SEVEN,
    PERSPECTIVE,
    URBAN,
}

# Fixed facade keys also select local finishes in Bank.metal.
WHITE, ALLOY, INK, METAL, STONE, BRICK, BRASS, STEEL = (
    222,
    206,
    228,
    227,
    171,
    174,
    181,
    229,
)
GLASS, RAIL, SHOP, LAMP, LEAD = 235, 207, 231, 233, 175


def plots():
    from district import data

    result = {i: poly(r) for i, r, *_ in data()["buildings"] if i in EXCLUDE}
    for file, field in [("west", "plots"), ("horizon", "buildings")]:
        for i, r, *_ in json.loads((mesh.root / f"Model/{file}.json").read_bytes())[
            field
        ]:
            if i not in INNER:
                continue
            p = poly(r)
            if i == SOUTHWARK:
                # Join the two survey crops before fitting the diagonal roof.
                joined = result[i].union(p)
                p = mesh.Polygon(
                    [a for a in joined.exterior.coords if a[1] != -1435]
                ).simplify(0.34)
                assert joined.hausdorff_distance(p) < 0.35
                assert len(p.exterior.coords) == 5
            result[i] = p
    assert result.keys() == EXCLUDE | INNER
    return result


def edges(p, key):
    pts = list(orient(p).exterior.coords)
    for a, b in pairwise(pts):
        yield front(a, b, key), dist(a, b)


def inset(p, r):
    return p.buffer(-r, join_style=2)


def bays(w, n):
    return [(i + 0.5) * w / n - w / 2 for i in range(n)]


def cap(f, x, z, w, depth, h, m):
    # Return at the soffit and upper edge. Ends meet uprights or turn a corner.
    f.wall(x, -depth, z, w, h, m)
    for k in (z, z + h):
        f.flat(x, -depth / 2, k, w, depth, m)


def upright(f, x, z, w, depth, h, m):
    f.wall(x, -depth, z, w, h, m)
    for u in [x - w / 2, x + w / 2]:
        f.plate((u, 0, z), (u, -depth, z), (u, -depth, z + h), (u, 0, z + h), m)


def plant(p, z, h, key):
    # Recessed intake blades and extraction on the roof slab.
    q = p.minimum_rotated_rectangle
    f, w = max(edges(q, key), key=lambda e: e[1])
    d = q.area / w
    f = f.at(0, d / 2)
    f.b(0, 0, z, w * 0.38, d * 0.31, h, STEEL)
    f.b(0, 0, z + h - 0.12, w * 0.39, d * 0.32, 0.14, ALLOY)
    for j in range(1, 8):
        f.b(0, 0, z + (h - 0.19) * j / 8, w * 0.384, d * 0.315, 0.053, INK)
    for u in [-1, 1]:
        shaft(*f.p(u * w * 0.091, 0, z + h), 0.09, min(d, w) * 0.058, INK, key, 12)


def envelope(p, z, h, material, key):
    # The adjoining volume supplies the cap at each slab. Never lay a
    # second face against it, even when that slab is inside the building.
    for lo, hi in zip(mesh.plan(p, z), mesh.plan(p, h), strict=True):
        mesh.shell(lo, hi, material, key)


def podium(p, key, h, label, side, stone=STONE, shops=False):
    # Double entrance leaf, bronze kick plates, recessed glazing, projecting
    # canopy, downlights and low curb. No simulated floor behind the doors.
    envelope(p, -0.05, h, INK, key)
    panels = list(edges(p, key))
    best = max(
        range(len(panels)),
        key=lambda i: (
            panels[i][1]
            * (1 + 0.65 * (panels[i][0].s * side[0] - panels[i][0].c * side[1]))
        ),
    )
    for i, (f, w) in enumerate(panels):
        if w < 1.3:
            continue
        n = max(1, round(w / 4.8))
        if i == best and not n % 2:
            n += 1
        b = w / n
        cap(f, 0, 0.02, w, 0.14, 0.28, stone)
        cap(f, 0, h - 0.48, w, 0.2, 0.48, stone)
        for j, x in enumerate(bays(w, n)):
            entry = i == best and j == n // 2
            g = f.at(x, 0)
            pane(
                g,
                0,
                0.32,
                b - 0.32,
                h - 0.95,
                INK,
                SHOP if shops and not entry and (i + j // 2 + key) % 3 == 0 else GLASS,
                3 if b > 3 else 2,
                1,
            )
            if h > 4.25:
                g.b(0, -0.114, 3.38, b - 0.35, 0.10, 0.12, STEEL)
            if entry:
                for s in (-1, 1):
                    u = s * 0.633
                    g.b(u, -0.167, 0.16, 1.252, 0.109, 2.99, INK)
                    g.wall(u, -0.227, 0.32, 1.111, 2.72, GLASS)
                    g.wall(u, -0.24, 0.158, 1.17, 0.135, BRASS)
                    g.b(s * 0.132, -0.31, 0.83, 0.046, 0.045, 1.21, METAL)
                    for v in [0.89, 1.96]:
                        g.b(s * 0.132, -0.268, v, 0.044, 0.124, 0.041, METAL)
                    light(g, s * 1.58, 2.41)
                g.b(0, -0.332, 0.074, 3.19, 0.69, 0.083, STONE)
                g.b(0, -0.604, 3.26, b + 0.91, 1.26, 0.13, INK)
                g.b(0, -1.196, 3.31, b + 0.96, 0.113, 0.52, STEEL)
                if label:
                    g.sign(
                        label,
                        0,
                        -1.258,
                        3.427,
                        min(len(label) * 0.277, b + 0.43),
                        0.273,
                        WHITE,
                    )
                for v in bays(b - 0.3, 6):
                    g.flat(v, -0.86, 3.254, 0.122, 0.116, LAMP)
            elif shops:
                # Change tenants by pairs of bays. A clear upper transom and
                # different sill treatments keep the window displays local.
                if (i + j // 2 + key) % 3 == 1:
                    for u in bays(b - 0.46, 5):
                        g.wall(u, -0.084, 0.352, 0.046, 2.574, BRASS)
                    g.wall(0, -0.105, 0.368, b - 0.421, 0.654, STEEL)
                    g.wall(0, -0.107, 1.024, b - 0.416, 0.061, ALLOY)
                elif (i + j // 2 + key) % 3 == 2:
                    for z in [0.918, 1.513]:
                        for u in bays(b - 0.53, 9):
                            g.wall(u, -0.117, z, 0.124, 0.046, ALLOY)
                    g.wall(0, -0.115, 0.324, b - 0.39, 0.17, BRASS)
                cap(g, 0, 3.612, b - 0.323, 0.139, 0.12, STEEL)
                g.b(0, -0.134, 3.07, b - 0.34, 0.18, 0.46, INK)
                for v in bays(b - 0.8, 4):
                    g.flat(v, -0.172, 3.064, 0.154, 0.071, LAMP)
        for x in [i * b - w / 2 for i in range(n + 1)]:
            f.b(x, -0.086, 0.14, 0.317, 0.365, h - 0.14, stone)
            f.b(x, -0.105, 0.11, 0.39, 0.387, 0.266, STEEL)


def balcony(f, x, z, w, d, edge, top=ALLOY):
    cap(f, x, z, w, d, 0.176, edge)
    # Tall smoked panels set inside the nose of the slab, including both returns.
    y = 0.081 - d
    f.wall(x, y, z + 0.184, w, 1.026, RAIL)
    for u in [x - w / 2, x + w / 2]:
        f.plate(
            (u, 0, z + 0.18),
            (u, y, z + 0.18),
            (u, y, z + 1.198),
            (u, 0, z + 1.198),
            RAIL,
        )
    for u in bays(w, max(2, round(w / 1.28))):
        f.wall(x + u, y - 0.009, z + 0.19, 0.029, 1.01, top)
    f.wall(x, y - 0.017, z + 1.18, w, 0.049, top)
    f.flat(x, y, z + 1.227, w, 0.054, top)


def highpoint(p):
    key = 61720
    base, top = 5.4, 137.75
    podium(p, key, base, "UNCLE", (1, 1), ALLOY)
    prism(p, base, top, GLASS, key, LEAD)
    step = (top - base) / 44
    for f, w in edges(p, key):
        for s in (-1, 1):
            # Each flank is a stack of loggias against an unbroken pair of cheeks.
            x = s * w * 0.217
            upright(f, x, base, w * 0.151, 0.33, top - base, WHITE)
            upright(f, x, base, 0.027, 0.341, top - base, STEEL)
            upright(f, s * (w / 2 - 0.105), base, 0.21, 0.45, top - base, ALLOY)
            for j in range(4):
                u = s * w * (0.037 + j * 0.083)
                upright(f, u, base, 0.079, 0.124, top - base, INK)
            f.wall(s * w * 0.082, -0.021, base, w * 0.042, top - base, STEEL)
        for j in range(44):
            z = base + j * step
            cap(f, 0, z, w * 0.59, 0.357, 0.099, INK)
            f.wall(0, -0.13, z + 0.1, w * 0.279, 0.285, STEEL)
            for s in (-1, 1):
                x = s * w * 0.396
                balcony(f, x, z, w * 0.201, 1.29, METAL)
                f.wall(x, -1.295, z + 0.015, w * 0.202, 0.132, METAL)
                for t in [-1, 1]:
                    f.wall(x + t * 1.159, -0.111, z + 0.178, 0.085, step - 0.18, INK)
        cap(f, 0, top - 0.17, w, 0.46, 0.369, ALLOY)
        f.b(0, 0, top, w, 0.169, 1.36, RAIL)
        f.b(0, 0, top + 1.35, w, 0.20, 0.093, ALLOY)
        if abs(f.c) > 0.74:
            for s in [-1, 1]:
                u = s * (w / 2 - 0.33)
                f.b(u, 0, top, 0.126, 0.152, 4.25, ALLOY)
                f.bar((u, 0, top + 4.17), (u * 0.633, 0, top + 1.36), 0.101, ALLOY)
    plant(p, top, 3.55, key)


def one(p):
    key = 61721
    base, top = 5.12, 118.45
    podium(p, key, base, "ONE THE ELEPHANT", (-1, 0), WHITE)
    prism(p, base, top, GLASS, key, LEAD)
    step = (top - base) / 36
    for f, w in edges(p, key):
        wide = w > 25
        for s in [-1, 1]:
            upright(f, s * (w / 2 - 0.277), base, 0.56, 1.195, top - base + 0.59, WHITE)
        if wide:
            for x in bays(w * 0.512, 6):
                upright(f, x, base, 1.56, 0.358, 124 - base, METAL)
                for u in bays(1.43, 5):
                    f.wall(x + u, -0.382, base, 0.052, 124 - base, BRASS)
            for i in range(7):
                f.b((i - 3) * w * 0.512 / 6, -0.16, top, 0.068, 0.112, 124 - top, STEEL)
            f.b(0, -0.144, 123.88, w * 0.513, 0.38, 0.12, METAL)
        else:
            for x in [-w * 0.235, 0, w * 0.235]:
                upright(f, x, base, 0.479, 0.6, top - base + 0.3, WHITE)
        for x in bays(w, 16):
            f.wall(x, -0.049, base, 0.067, top - base, INK)
        for j in range(36):
            z = base + j * step
            cap(f, 0, z, w, 0.15, 0.254, ALLOY)
            if not wide:
                f.wall(0, -0.047, z + 0.265, w * 0.434, 0.466, STEEL)
            for s in (-1, 1):
                x = s * (w * 0.369 - 0.15)
                balcony(f, x, z, w * 0.25 - 0.42, 1.58, WHITE, INK)
                f.wall(x, -1.587, z + 0.186, w * 0.25 - 0.42, 0.049, INK)
                if wide:
                    f.wall(s * w * 0.209, -0.396, z, 2, 0.061, BRASS)
        cap(f, 0, top - 0.16, w, 1.23, 0.44, WHITE)
    rim(p, top + 0.285, 0.825, 0.072, RAIL, key)
    plant(p, top, 3.49, key)


def southwark(p):
    # The diagonal cut meets the two sides at real storey edges. The blades
    # shorten up to the narrow point, independently of the glazed end walls.
    key = 61722
    base, step = 4.73, 2.93
    top = base + 40 * step
    lower = base + 31 * step
    podium(p, key, base, "251", (0, -1), ALLOY)
    pts = list(orient(p).exterior.coords)[:-1]
    i = min(range(4), key=lambda i: pts[i][0])
    a, b, c, d = pts[i:] + pts[:i]
    prism(p, base, lower, GLASS, key, INK)

    def lerp(u, v, t):
        return tuple(x + (y - x) * t for x, y in zip(u, v))

    def at(v, z):
        return (*v, z)

    # Opposing triangular faces leave a narrow diagonal roof between them.
    # On the short elevations the pitch meets the vertical return before the
    # corner. The long elevations climb all the way to the opposing peak.
    share = 7 / 9
    for u, v in [(a, b), (b, c), (c, d), (d, a)]:
        f = front(u, v, key)
        w = dist(u, v)
        long = w > 30
        n = 14 if long else 9
        assert long == (v in (a, c))
        if long:
            tri(at(v, lower), at(u, lower), at(u, top), GLASS, key)
        else:
            e = lerp(u, v, share)
            tri(at(u, lower), at(e, lower), at(e, top), GLASS, key)
            f.wall(w * share / 2, 0, lower, w * (1 - share), top - lower, GLASS)
        for j in range(40):
            z = base + j * step
            t = max(0, (z - lower) / (top - lower)) * (1 if long else share)
            x = (-1 if long else 1) * w * t / 2
            r = w * (1 - t)
            cap(f, x, z, r, 0.32, 0.295, WHITE if long else STEEL)
            f.wall(x, -0.043, z + 0.297, r, 0.113, INK)
            if not long:
                f.wall(x, -0.328, z + 0.011, r, 0.052, ALLOY)
        for j in range(1, n * 2):
            t = j / (2 * n)
            x = w * (t - 0.5)
            h = lower + (top - lower) * (1 - t if long else min(t / share, 1))
            if long and j % 2 == 0:
                upright(f, x, base, 0.34, 0.375, h - base, WHITE)
                f.wall(x + 0.36, -0.033, base, 0.352, h - base, ALLOY)
            elif not long and j == 14:
                f.b(x, -0.089, base, 0.346, 0.466, 125 - base, WHITE)
            else:
                upright(f, x, base, 0.061, 0.104, h - base, STEEL)
        for s, k in [(-1, u), (1, v)]:
            f.b(
                s * (w / 2 - 0.193),
                -0.095,
                base,
                0.387,
                0.47,
                (lower if k in (a, c) else 125) - base,
                WHITE,
            )
        if not long:
            f.b(w * share / 2, 0, top - 0.19, w * (1 - share), 0.33, 0.287, WHITE)
            f.b(w * share / 2, 0, 124.82, w * (1 - share), 0.33, 0.18, WHITE)
    first, second = lerp(a, b, share), lerp(c, d, share)
    q = mesh.Polygon([first, b, second, d])
    mesh.cap(mesh.plan(q, top), LEAD, key)

    def pitch(point, end, peak):
        tri(at(point, lower), at(end, top), at(peak, top), INK, key)

        def screen(s, t, off):
            xy = lerp(point, lerp(end, peak, s), t)
            return (*xy, lower + t * (top - lower) + off)

        for s in (0, 1):
            mesh.beam(screen(s, 0, 0.05), screen(s, 1, 2.91), 0.52, WHITE, key)
        for j in range(1, 33):
            t = j / 33
            mesh.beam(screen(0.014, t, 0.31), screen(0.986, t, 0.31), 0.227, ALLOY, key)
            mesh.beam(screen(0.018, t, 0.57), screen(0.982, t, 0.57), 0.084, WHITE, key)
        for j in range(1, 14):
            t = j / 14
            mesh.beam(screen(t, 0.018, 0.208), screen(t, 1, 0.208), 0.149, STEEL, key)
            mesh.beam(screen(t, 1, 0), screen(t, 1, 2.96), 0.083, ALLOY, key)
        mesh.beam(screen(0, 1, 2.92), screen(1, 1, 2.92), 0.296, WHITE, key)

    pitch(a, first, d)
    pitch(c, second, b)
    g = Frame(q.centroid.x, q.centroid.y, front(first, d, key).a, key)
    plant(g.outline([(-8, -3), (8, -3), (8, 3), (-8, 3)]), top, 1.39, key)


def lumina(p):
    key = 61723
    podium(p, key, 5.66, "ELEPHANT QUARTER", (-1, 0), STONE, True)
    prism(p, 5.66, 10.9, GLASS, key, LEAD)
    for f, w in edges(p, key):
        if w < 1.8:
            continue
        n = max(1, round(w / 4.1))
        for x in bays(w, n):
            pane(f, x, 6.2, w / n - 0.39, 3.82, INK, SHOP, 3, 1)
            upright(f, x - w / n / 2 + 0.16, 5.66, 0.344, 0.407, 4.96, STONE)
        cap(f, 0, 10.2, w, 0.483, 0.71, WHITE)
    rim(p, 10.91, 0.66, 0.021, STEEL, key)
    # Rotate with the railway. Keep the lower shopping levels on the whole
    # irregular parcel and the smaller shaft back from the station entrance.
    f = front((-1097.31, -1773.17), (-1076.15, -1780.42), key)
    q = f.outline([(-10.75, 0.62), (10.75, 0.62), (10.75, 29.11), (-10.75, 29.11)])
    assert p.buffer(0.2).contains(q)
    top = 103.61
    prism(q, 10.89, top, GLASS, key, LEAD)
    for f, w in edges(q, key):
        n = round(w / 3.59)
        for x in bays(w, n):
            upright(f, x - w / n / 2 + 0.184, 10.9, 0.368, 0.471, top - 10.9, WHITE)
            f.wall(x + 0.13, -0.055, 10.9, 0.063, top - 10.9, STEEL)
        for j in range(31):
            z = 10.9 + (top - 10.9) * j / 31
            cap(f, 0, z, w, 0.456, 0.633, WHITE)
            f.wall(0, -0.1, z + 0.65, w, 0.124, INK)
            for x in (-w / 2 + w * 1.5 / n, w / 2 - w * 1.5 / n):
                balcony(f, x + 0.16, z + 0.417, w / n - 0.41, 0.542, STONE, INK)
        cap(f, 0, top - 0.218, w, 0.515, 1.328, WHITE)
    plant(q, top, 0.91, key)


def conquest(p):
    key = 61724
    base, top = 5.15, 79.7
    podium(p, key, base, "CONQUEST TOWER", (-1, -1), STONE, True)
    prism(p, base, top, GLASS, key, LEAD)
    for f, w in edges(p, key):
        n = round(w / 2.4)
        for j in range(n + 1):
            x = w * (j / n - 0.5)
            upright(f, x, base, 0.579, 0.44, top - base, STONE)
            if j < n:
                f.wall(x + 0.682, -0.084, base, 0.23, top - base, BRASS)
                f.wall(x + 1.573, -0.088, base, 0.091, top - base, BRASS)
        for j in range(25):
            z = base + j * (top - base) / 25
            cap(f, 0, z, w, 0.403, 0.67, STONE)
            f.wall(0, -0.444, z + 0.041, w, 0.09, 172)
            f.wall(0, -0.1, z + 0.708, w, 0.142, BRASS)
        # The crown is open above its own inset service rooms.
        for j in range(n + 1):
            x = (w + 0.33) * (j / n - 0.5)
            f.b(x, -0.156, top, 0.621, 0.641, 7.62, STONE)
            if j < n:
                f.b(x + w / (2 * n), -0.117, top, 0.202, 0.406, 7.383, 172)
        for z, h in [(top - 0.162, 0.527), (83.79, 0.184), (86.83, 0.49)]:
            f.b(0, -0.111, z, w + 0.62, 1.02, h, 172)
    prism(inset(p, 2.18), top, 85.84, STEEL, key, LEAD)
    rim(inset(p, 1.89), 85.86, 0.24, 0.055, ALLOY, key)
    for j in range(15):
        rim(inset(p, 2.114), 80.46 + j * 0.34, 0.084, 0.014, ALLOY, key)


def perspective(p):
    key = 61725
    base, top = 12.14, 61.74
    podium(p, key, 4.53, "100", (-1, 0), BRICK, True)
    envelope(p, 4.53, base, BRICK, key)
    envelope(p, base, top, GLASS, key)
    for f, w in edges(p, key):
        if w < 1.9:
            continue
        n = max(1, round(w / 3.13))
        for x in bays(w, n):
            for j in range(2):
                pane(
                    f,
                    x,
                    5.16 + 3.26 * j,
                    min(1.6, w / n - 0.18),
                    2.24,
                    STEEL,
                    GLASS,
                    2,
                    1,
                )
        cap(f, 0, base - 0.33, w, 0.42, 0.29, STEEL)
        for j in range(16):
            z = base + 3.1 * j
            cap(f, 0, z, w, 0.145, 0.22, ALLOY)
            if w > 12:
                for i, x in enumerate(bays(w, n)):
                    if i in (0, n - 1):
                        f.wall(x, -0.193, z + 0.224, w / n, 0.65, STEEL)
                    elif i in (n // 2, n // 2 - 1) and n > 6:
                        balcony(f, x, z, w / n - 0.035, 0.812, INK)
                    else:
                        cap(f, x, z, w / n, 0.29, 0.809, ALLOY)
                        cap(f, x, z + 2.51, w / n, 0.29, 0.584, ALLOY)
                        f.wall(x, -0.192, z + 0.802, 0.067, 1.739, INK)
        for i, x in enumerate(bays(w, n)):
            if (
                i not in (0, n - 1)
                and not (i in (n // 2, n // 2 - 1) and n > 6)
                and w > 12
            ):
                upright(
                    f, x - w / n * 0.48, base, w / n * 0.46, 0.31, top - base, ALLOY
                )
            else:
                upright(f, x, base, 0.122, 0.188, top - base, STEEL)
    # Two glazed levels below a thin upswept eave.
    prism(p, top, 68.5, GLASS, key, LEAD)
    for f, w in edges(p, key):
        cap(f, 0, top, w, 0.641, 0.314, ALLOY)
        for i, x in enumerate(bays(w, max(1, round(w / 3.047)))):
            upright(f, x, top, 0.243, 0.39, 6.82, ALLOY)
            if i % 3 == 1:
                f.b(x, -0.404, top - 0.42, 2.6, 0.964, 5.09, ALLOY)
                f.wall(x, -0.893, top - 0.13, 2.23, 4.11, GLASS)
        cap(f, 0, top + 4.29, w, 0.78, 0.245, STEEL)
        f.plate(
            (-w / 2, 0, 68.42),
            (w / 2, 0, 68.42),
            (w / 2, -1.92, 69.34),
            (-w / 2, -1.92, 69.34),
            STEEL,
        )
        f.wall(0, -1.92, 69.29, w, 0.14, ALLOY)
    plant(p, 68.5, 2.93, key)


def urbanest(p):
    # Continuous radiused white ribbons, including the short circular returns.
    key = 61726
    p = p.buffer(-4.64, quad_segs=6).buffer(4.64, quad_segs=6).simplify(0.044)
    top = 65.36
    podium(p, key, 5.0, "URBANEST", (-1, 1), INK)
    prism(p, 5.0, top, GLASS, key, LEAD)
    for f, w in edges(p, key):
        n = max(1, round(w / 1.74))
        for j, x in enumerate(bays(w, n)):
            upright(f, x, 5, 0.098, 0.145, top - 5, STEEL)
            if j % 3 == 2:
                f.wall(x - 0.266, -0.018, 5, 0.393, top - 5, INK)
        for i in range(19):
            z = 5 + (top - 5) * i / 19
            f.wall(0, -0.11, z + 0.81, w, 0.114, INK)
            for j, x in enumerate(bays(w, n)):
                if (i * 3 + j) % 8 in (0, 1):
                    f.wall(x + 0.228, -0.064, z + 0.87, 0.34, 2.15, ALLOY)
    for i in range(20):
        z = 5 + (top - 5) * i / 19
        rim(p, z, 0.811, 0.356, WHITE, key)
    rim(p, top + 0.83, 0.861, 0.083, RAIL, key)
    prism(inset(p, 6.65), top, 67.94, INK, key, LEAD)
    rim(inset(p, 6.62), 67.81, 0.29, 0.165, WHITE, key)


def shell_centre(p):
    key = 61727
    base, top = 6.4, 96.88
    podium(p, key, base, "SHELL CENTRE", (0, 1), STONE)
    prism(p, base, top, GLASS, key, LEAD)
    for f, w in edges(p, key):
        # Paired sash lights and a continuous mechanical belt at mid-height.
        if w < 5:
            f.wall(0, -0.36, base, w, top - base, STONE)
            continue
        n = 16 if 25 < w < 30 else round(w / 1.87)
        b = w / n
        for j in range(n + 1):
            x = (j - n / 2) * b
            upright(
                f,
                x,
                base,
                b * 0.43 if j not in (0, n) else b * 0.54,
                0.414,
                top - base,
                STONE,
            )
            if j % 2 == 1:
                upright(f, x, base, 0.199, 0.56, top - base, 172)
            if j < n:
                f.wall(x + b / 2, -0.126, base, 0.057, top - base, STEEL)
        for j in range(24):
            z = base + 3.77 * j
            cap(f, 0, z, w, 0.383, 1.123, STONE)
            f.wall(0, -0.17, z + 2.797, w, 0.068, STEEL)
            f.wall(0, -0.38, z + 3.54, w, 0.208, STONE)
            f.wall(0, -0.392, z + 1.123, w, 0.087, 172)
            if j == 8:
                for x in bays(w, max(1, n // 2)):
                    f.wall(x, -0.444, z + 1.0, b * 1.69, 2.217, INK)
                    for u in range(9):
                        f.wall(x, -0.461, z + 1.2 + u * 0.223, b * 1.69, 0.045, ALLOY)
        cap(f, 0, top - 0.06, w, 0.609, 0.478, 172)
    q = inset(p, 2.86)
    prism(q, top, 104.76, INK, key, LEAD)
    for f, w in edges(q, key):
        n = max(1, round(w / 5.39))
        for j in range(n + 1):
            f.b(w * (j / n - 0.5), -0.18, top, 0.527, 1.162, 9.32, STONE)
        for j in range(21):
            f.wall(0, -0.156, top + 2.17 + j * 0.258, w, 0.081, STEEL)
        cap(f, 0, top, w, 0.533, 1.93, STONE)
        cap(f, 0, 105.89, w, 1.23, 0.712, WHITE)
        for x in bays(w, n):
            f.wall(x, -0.612, top + 0.231, w / n - 0.83, 1.186, 172)
    rim(q, 106.54, 0.46, 0.96, STONE, key)
    f, w = max(edges(q, key), key=lambda pair: pair[0].y)
    for s in [-1, 1]:
        shaft(*f.p(s * w * 0.485, 0.182, 106.41), 6.89, 0.092, STEEL, key, 8)


def casson(p, key, top, floors, name):
    # The Squire pair have a four-storey cadence. Broader gold mullions and
    # staggered winter gardens distinguish Four from those two white frames.
    small = key == 61732
    four = key == 61730
    stone = STONE if four else WHITE
    podium(p, key, 5, name, (0, -1), stone, True)
    step = (top - 5) / floors
    last = top - step * (2 if four else 4)
    prism(p, 5, last, GLASS, key, LEAD)
    attic = inset(p, 0.94)
    prism(attic, last, top - 0.64, GLASS, key, LEAD)
    for f, w in edges(p, key):
        if w < 1.5:
            continue
        n = max(2, round(w / (3.3 if four else 4.127)))
        b = w / n
        for j in range(n + 1):
            x = (j - n / 2) * b
            if j % 2 == 0 or j == n:
                # Raised columns form an open loggia around the penthouses.
                f.b(x, -0.133, 5, 0.543 if not four else 0.356, 0.825, top - 5, stone)
            else:
                upright(f, x, 5, 0.475 if not four else 0.331, 0.61, last - 5, stone)
        for i, x in enumerate(bays(w, n)):
            f.wall(x, -0.12, 5, 0.105, last - 5, METAL if four else INK)
            for s in [-1, 1]:
                f.wall(x + s * b * 0.292, -0.106, 5, 0.053, last - 5, STEEL)
            for j in range(floors):
                z = 5 + j * step
                if z >= last - 0.03:
                    continue
                outer = i in (0, n - 1)
                if outer and (j // 4) % 4 != 0 and not four:
                    balcony(f, x, z, b - 0.48, 1.64, STEEL)
                elif four and (i + j // 3) % 5 == 1:
                    balcony(f, x, z, b - 0.32, 0.953, METAL)
                else:
                    f.wall(x, -0.119, z, b - 0.202, 0.516, STEEL)
                    f.wall(x, -0.146, z + 0.47, b - 0.312, 0.113, ALLOY)
                    if four or small:
                        f.wall(x, -0.147, z + 0.297, b - 0.34, 0.064, METAL)
            for s in [-1, 1]:
                f.b(
                    x + s * b * 0.258,
                    0.57,
                    last,
                    0.064,
                    0.217,
                    top - last - 0.52,
                    ALLOY,
                )
        for j in range(floors):
            z = 5 + j * step
            if j % 4 == 0 and not four or abs(z - last) < 0.1:
                f.b(0, -0.095, z, w + 0.291, 0.962, 0.45, stone)
            elif z > last:
                f.b(0, 0.403, z, w, 1.16, 0.199, STEEL)
                f.wall(0, -0.148, z + 0.19, w, 1.053, RAIL)
                f.wall(0, -0.165, z + 1.24, w, 0.05, ALLOY)
            elif four:
                cap(f, 0, z, w, 0.31, 0.243, METAL)
        f.b(0, 0.182, top - 0.612, w + 0.426, 1.94, 0.612, stone)
    if small:
        # Keep the plant on the wider southern part of the irregular plan.
        g = Frame(
            -2203.92,
            -622.32,
            front((-2196.87, -635.17), (-2184.47, -579.05), key).a,
            key,
        )
        attic = g.outline([(-13, -7), (13, -7), (13, 7), (-13, 7)])
    plant(attic, top - 0.64, 0.491, key)


def office(p):
    key = 61731
    top, base = 78.74, 6.2
    podium(p, key, base, "10 YORK ROAD", (1, 0), STONE, True)
    prism(p, base, top, GLASS, key, LEAD)
    for f, w in edges(p, key):
        n = round(w / 1.61)
        for i, x in enumerate(bays(w, n)):
            upright(
                f,
                x,
                base,
                0.154 if i % 3 else 0.351,
                0.361 if i % 3 else 0.612,
                top - base,
                STEEL if i % 3 else ALLOY,
            )
        for i in range(18):
            z = base + i * 4.03
            cap(f, 0, z, w, 0.421, 0.661, STEEL)
            f.wall(0, -0.431, z + 0.604, w, 0.102, ALLOY)
            if i % 3 == 0:
                cap(f, 0, z, w, 0.684, 0.331, WHITE)
        cap(f, 0, top - 0.244, w, 0.691, 0.451, ALLOY)
    q = inset(p, 2.456)
    prism(q, top, 80.91, INK, key, LEAD)
    for i in range(9):
        rim(q, top + 0.17 + i * 0.239, 0.065, 0.093, ALLOY, key)


def southbank(parcels):
    for k, key, z, n, label in [
        (CASSON, 61728, 122, 34, "ONE CASSON SQUARE"),
        (THIRTY, 61729, 105.4, 29, "30 CASSON SQUARE"),
        (FOUR, 61730, 100, 28, "4 CASSON SQUARE"),
        (SEVEN, 61732, 50, 13, "SEVEN"),
    ]:
        casson(parcels[k].simplify(0.032), key, z, n, label)


def draper(p):
    # Galleries run at maisonette intervals. Let the precast end panels extend
    # up past the roof slab, as in the surviving frame on the Draper Estate.
    key = 61733
    base, top = 4.65, 74.62
    podium(p, key, base, "DRAPER HOUSE", (0, -1), 173)
    prism(p, base, top, GLASS, key, LEAD)
    step = (top - base) / 24
    for f, w in edges(p, key):
        if w < 2:
            continue
        if f.c < -0.91 and w > 20:
            # Northern precast advertising wall, split by the stair lighting.
            for side in [-1, 1]:
                upright(
                    f,
                    side * (w + 2.88) / 4,
                    base,
                    (w - 2.88) / 2,
                    0.361,
                    top - base + 1.239,
                    STONE,
                )
                upright(f, side * 1.425, base, 0.15, 0.43, top - base + 1.28, 173)
            for j in range(24):
                z = base + j * step
                cap(f, 0, z, 2.84, 0.189, 0.659, 173)
                for side in (-1, 1):
                    f.wall(side * (w + 2.88) / 4, -0.37, z, (w - 2.88) / 2, 0.031, 173)
                    f.wall(side * 0.717, -0.1, z, 0.058, step, STEEL)
            continue
        if w < 9:
            upright(f, 0, base, w, 0.266, top - base, STONE)
            for j in range(24):
                z = base + j * step
                f.wall(0, -0.272, z, w, 0.031, 173)
                if w > 4:
                    f.wall(w * 0.316, -0.289, z + 0.8, 0.512, 1.09, INK)
                    f.wall(w * 0.316, -0.29, z + 0.86, 0.405, 0.94, GLASS)
            continue
        n = max(2, round(w / 5.24))
        b = w / n
        for i in range(n + 1):
            x = (i - n * 0.5) * b
            f.b(x, -0.258, base, 0.322, 1.15, top - base + 1.92, 173)
            f.wall(x, -0.846, base, 0.278, top - base + 1.87, STONE)
        for x in bays(w, n):
            for u in (-0.26, 0, 0.26):
                f.wall(x + b * u, -0.116, base, 0.098, top - base, STEEL)
            for j in range(24):
                z = base + j * step
                cap(f, x, z, b, 0.28, 0.375, 173)
                f.wall(x, -0.123, z + 0.39, b, 0.713, STONE)
                if not j % 2:
                    balcony(f, x, z, b - 0.201, 1.024, 173, STEEL)
                    f.wall(x, -0.963, z + 0.186, b - 0.248, 0.454, STEEL)
                else:
                    f.wall(x, -0.134, z + 2.44, b, 0.059, INK)
        f.b(0, -0.211, top + 1.592, w + 0.38, 0.967, 0.39, 173)
    rim(p, top, 0.49, 0.19, 173, key)
    f = front((-1099.88, -1927.49), (-1081.11, -1926.2), key)
    f.b(0, 13.3, top, 11.28, 9.414, 3.37, 173)
    f.b(0, 13.3, 77.93, 11.66, 9.65, 0.205, ALLOY)
    shaft(*f.p(2.55, 12, 78.1), 6.03, 0.089, STEEL, key, 9)


def threshold(f, name):
    # A physical pair at a recorded OSM node, in place of the fabric door code.
    f.b(0, -0.246, 0.068, 3.681, 0.432, 3.794, INK)
    f.b(0, -0.606, 0.066, 3.96, 0.982, 0.082, STONE)
    for s in [-1, 1]:
        door(f, 0.785 * s, 1.56, STEEL, -0.521, 2.837)
        light(f.at(s * 1.896, -0.352), 0, 2.336)
    f.b(0, -0.714, 3.632, 4.748, 1.614, 0.156, STEEL)
    f.sign(name, 0, -0.479, 3.14, 3.241, 0.265, WHITE)


def pavilion(p):
    key = 61734
    prism(p, 0, 12.92, GLASS, key, LEAD)
    for f, w in edges(p, key):
        if w < 1:
            continue
        n = round(w / 4.22)
        for i, x in enumerate(bays(w, n)):
            upright(f, x - w / n / 2 + 0.24, 0.042, 0.47, 0.435, 12.86, WHITE)
            pane(
                f,
                x + 0.246,
                0.317,
                w / n - 0.632,
                3.16,
                STEEL,
                SHOP if i % 5 in (1, 2) else GLASS,
                3,
                1,
            )
            if i % 5 in (0, 4):
                f.wall(x + 0.246, -0.126, 0.324, w / n - 0.662, 0.679, STEEL)
                f.wall(x + 0.246, -0.138, 0.989, w / n - 0.628, 0.06, BRASS)
            for j in range(3):
                z = 3.801 + j * 2.966
                f.wall(x + 0.196, -0.121, z, w / n - 0.42, 0.807, BRASS)
                f.wall(x + 0.381, -0.167, z + 0.805, 0.084, 2.21, INK)
                if i % 3 == 0 and j < 2:
                    balcony(f, x + 0.19, z, w / n - 0.59, 0.572, ALLOY, STEEL)
        cap(f, 0, 0.131, w, 0.282, 0.16, STONE)
        cap(f, 0, 3.49, w, 0.427, 0.393, WHITE)
        cap(f, 0, 12.514, w, 0.447, 0.406, WHITE)
    rim(p, 12.92, 0.327, 0.019, WHITE, key)
    q = inset(p, 3.497)
    prism(q, 12.92, 14.37, STEEL, key, LEAD)
    rim(q, 14.24, 0.174, 0.063, ALLOY, key)
    threshold(
        front((-1144.47, -1830.86), (-1145.4, -1794.55), key).at(7.99, 0),
        "ST GABRIEL WALK",
    )


def leisure(p):
    key = 61735
    # The mapped footway runs hard against the north-east corner. Recess
    # its ground-floor glazing behind the timber upper storeys.
    lower = inset(p, 0.723)
    envelope(lower, 0, 4.32, INK, key)
    prism(p, 4.32, 16.5, INK, key, LEAD)
    for f, w in edges(lower, key):
        if w > 15:
            pane(
                f,
                0,
                0.34,
                w * 0.777,
                3.294,
                INK,
                GLASS,
                round(w * 0.777 / 1.28),
                1,
                -0.132,
            )
            cap(f, 0, 0.239, w * 0.782, 0.204, 0.106, STEEL)

    for f, w in edges(p, key):
        if w < 1.6:
            continue
        n = round(w / 0.306)
        for i, x in enumerate(bays(w, n)):
            upright(
                f,
                x,
                4.32,
                w / n - 0.028,
                0.123 + 0.016 * (i % 3),
                12.18,
                208 if i % 9 not in (2, 6) else 173,
            )
        if w > 16:
            for z in (5.47, 10.737):
                pane(
                    f,
                    0,
                    z,
                    w * 0.777,
                    3.294,
                    INK,
                    GLASS,
                    round(w * 0.777 / 1.28),
                    1,
                    -0.173,
                )
                cap(f, 0, z - 0.103, w * 0.782, 0.241, 0.109, STEEL)
        elif 10 < w < 16:
            pane(f, 0, 4.32, w - 0.352, 5.201, STEEL, GLASS, 8, 2, -0.188)
            pane(f, 0, 0.21, w - 1.5, 4.11, STEEL, GLASS, 8, 1, 0.316)
            for j, c in enumerate("CASTLE"):
                x = (j - 2.5) * 1.313
                f.sign(
                    c, x, -0.289, 5.19, 1.019, 2.662, [226, 226, 227, 227, 217, 217][j]
                )
                f.wall(x, -0.207, 4.007, 1.312, 0.43, [226, 226, 227, 227, 217, 217][j])
    rim(p, 16.5, 0.373, 0.169, STEEL, key)
    f = front((-1211.25, -1857.94), (-1211.83, -1844.42), key)
    threshold(f.at(0.895, 0.361), "THE CASTLE CENTRE")
    f.b(-1.447, 22.24, 16.5, 12.23, 16.11, 1.096, STEEL)
    for x in bays(11, 8):
        f.b(x - 1.447, 22.24, 17.6, 0.926, 15.41, 0.191, ALLOY)


def square(f, length, depth):
    # Paving, inset bronze slot drains, shadow lines and stone bench with slats.
    f.flat(0, 0, 0.126, length, depth, 105)
    for i in range(1, round(depth)):
        f.flat(0, i - depth / 2, 0.131, length, 0.021, 110)
    for x in bays(length, round(length / 2.15)):
        f.flat(x, 0, 0.132, 0.023, depth, 110)
    for s in (-1, 1):
        f.flat(0, s * (depth / 2 - 0.27), 0.136, length, 0.104, 110)
        f.flat(0, s * (depth / 2 - 0.22), 0.138, length, 0.018, 227)
    for s in [-1, 1]:
        g = f.at(length * (0.151 if length > 30 else 0.306) * s, depth * 0.289)
        g.b(0, 0, 0.142, 2.782, 0.703, 0.291, 173)
        for j in range(6):
            g.b(0, (j - 2.5) * 0.128, 0.44, 3.066, 0.104, 0.098, 208)
        for u in [-1, 1]:
            g.b(1.231 * u, 0, 0.541, 0.048, 0.737, 0.079, STEEL)


def yards():
    from camden import street_tree

    # Slots between the Castle Centre and St Gabriel Walk, then low planting
    # clear of the entrances between the new buildings behind the Shell tower.
    square(Frame(-1203.2, -1817.9, 1.621, 61736), 31, 9)
    square(Frame(-2150.36, -640.15, -0.34, 61736), 21, 6)
    for i, (x, y, h) in enumerate(
        [
            (-1206.5, -1806.6, 6.2),
            (-1205.8, -1816.1, 5.66),
            (-1205.2, -1825.6, 6.21),
            (-1204.5, -1836, 5.52),
            (-1203.9, -1844.7, 5.82),
            (-2158.93, -638.12, 6.52),
            (-2142.7, -642.26, 5.328),
            (-2179.1, -632.7, 6.04),
            (-2167.4, -637, 5.96),
            (-2218.3, -669.2, 5.912),
            (-2221.8, -679.6, 6.788),
            (-1081, -1441.4, 5.08),
            (-1074.5, -1449.2, 5.41),
            (-1068.2, -1456.7, 5.23),
        ]
    ):
        street_tree(Frame(x, y, 0.045 * i, 61920 + i), h)


def run():
    allplots = plots()
    for k, build in [
        (HIGHPOINT, highpoint),
        (ONE, one),
        (SOUTHWARK, southwark),
        (LUMINA, lumina),
        (CONQUEST, conquest),
        (PERSPECTIVE, perspective),
        (URBAN, urbanest),
        (SHELL, shell_centre),
        (YORK, office),
        (DRAPER, draper),
        (PAVILION, pavilion),
        (CASTLE, leisure),
    ]:
        start = len(mesh.buf)
        build(allplots[k])
        print(build.__name__, (len(mesh.buf) - start) // 48)

    southbank(allplots)
    yards()


CAMERAS = [
    (
        "UNCLE Elephant and Castle",
        (-1125.0, -1976.0, 64.0),
        (-1254.0, -1938.0, 81.0),
        61,
    ),
    ("One The Elephant", (-1241.0, -1768.0, 132.0), (-1181.0, -1833.0, 109.0), 48),
    ("The Castle Centre", (-1199.0, -1848.0, 2.0), (-1212.0, -1850.0, 4.9), 53),
    ("St Gabriel Walk", (-1203.0, -1791.0, 1.94), (-1193.0, -1836.0, 10.0), 58),
    ("Draper House", (-1142.0, -2064.0, 81.0), (-1089.0, -1906.0, 55.0), 47),
    ("Lumina House", (-1157.0, -1646.0, 44.0), (-1080.0, -1753.0, 45.0), 57),
    ("Two Fifty One", (-1199.0, -1513.0, 119.0), (-1059.0, -1433.0, 106.0), 29),
    ("Southwark Bridge Road", (-1046.0, -1483.0, 2.0), (-1061.0, -1460.0, 10.0), 56),
    ("Conquest Tower", (-1486.0, -1116.0, 67.0), (-1373.0, -1170.0, 47.0), 47),
    (
        "The Perspective Building",
        (-1730.0, -1397.0, 97.0),
        (-1824.0, -1244.0, 48.0),
        37,
    ),
    (
        "Urbanest Westminster Bridge",
        (-2301.0, -1179.0, 63.0),
        (-2185.0, -1075.0, 36.0),
        46,
    ),
    ("Casson Square", (-2006.0, -565.0, 55.0), (-2163.0, -623.0, 63.0), 54),
    ("Southbank Place", (-2146.0, -639.0, 1.95), (-2167.0, -626.0, 12.0), 56),
    ("Shell Centre", (-2331.0, -621.0, 6.0), (-2247.0, -676.0, 31.0), 53),
]
