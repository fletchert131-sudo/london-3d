"""South Bank and City silhouettes, in metres. See Tests/Riverlight.md.

The local X axis of each elevation runs into the wall. Surface 235 on keys 62480–62487 is
reserved here for this study's terracotta, ashlar, glazing and lamps.
"""

import itertools
import json
from math import atan2, cos, dist, pi, sin

import mesh
from aldwych import hip
from bank_forms import Frame
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from wren import panel

STONE, LIME, SHADE, BRICK, LEAD, IRON = 171, 172, 173, 168, 175, 178
STEEL, BLACK, SILVER, PANE, COPPER, SLATE = 204, 205, 206, 207, 216, 228
FINISH = 235
TILE, PORTLAND, SASH, LANTERN, CASEMENT, METAL, LOUVRE = range(62480, 62487)


def at(f, key):
    return f.child(0, 0, key=key)


def line(f, x, y, z, w, depth, h, m):
    f.block(x, y, z, depth, w, h, m)


def frame(f, y, z, w, h, mat, sill=0.14, depth=0.24, key=SASH):
    # Outward splays and a projecting sill. The shadow box is open at the front.
    back, front = -0.032, -depth
    for side in (-1, 1):
        a, b = y + side * w / 2, y + side * (w / 2 + 0.082)
        f.face((front, b, z), (back, a, z), (back, a, z + h), (front, b, z + h), mat)
    for v in (z, z + h):
        f.face(
            (front, y - w / 2 - 0.082, v),
            (front, y + w / 2 + 0.082, v),
            (back, y + w / 2, v),
            (back, y - w / 2, v),
            mat,
        )
    panel(at(f, key), back, y, z, w, h, FINISH)
    if sill:
        line(f, front * 0.51, y, z - sill, w + 0.41, depth + 0.21, sill, mat)


def range_wall(f, width, n, main=True, door=False):
    ashlar = at(f, PORTLAND)
    pitch = width / n
    for z, h, d, mat in (
        (0.16, 0.85, 0.25, SHADE),
        (5.31, 0.39, 0.47, STONE),
        (5.74, 0.16, 0.61, LIME),
        (13.85, 0.28, 0.32, STONE),
        (17.96, 0.21, 0.34, LIME),
        (21.11, 0.58, 0.85, STONE),
        (21.76, 0.25, 1.12, LIME),
        (22.1, 0.66, 0.44, STONE),
    ):
        line(f, -d * 0.4, 0, z, width + 0.23, d, h, mat)
    for j in range(n):
        y = (j + 0.5 - n / 2) * pitch
        pier = door and abs(j + 0.5 - n / 2) < 1.6
        if main and j in (1, n - 2, n // 2):
            for s in (-1, 1):
                line(ashlar, -0.31, y + s * pitch * 0.414, 5.92, 0.54, 0.79, 11.98, FINISH)
                line(f, -0.44, y + s * pitch * 0.414, 17.33, 0.81, 0.92, 0.49, LIME)
        if pier:
            line(f, -0.13, y, 0.18, pitch * 0.72, 0.32, 4.14, IRON)
            panel(at(f, SASH), -0.302, y, 0.49, pitch * 0.61, 3.47, FINISH)
            line(f, -0.79, y, 4.31, pitch, 1.78, 0.26, LEAD)
            line(at(f, LANTERN), -1.56, y, 4.22, pitch - 0.14, 0.16, 0.09, FINISH)
        else:
            frame(f, y, 1.24, 1.92, 3.21, SHADE)
        for z, h, w in ((6.41, 3.05, 1.91), (10.67, 2.78, 1.84), (14.63, 2.61, 1.74), (18.55, 2.02, 1.48)):
            frame(f, y, z, w, h, LIME if main else STONE, 0.13 if main else 0)
            if main and z == 6.41:
                line(f, -0.25, y, z + h + 0.11, w + 0.55, 0.55, 0.217, LIME)
        if main and j % 2 == 0:
            line(at(f, LANTERN), -0.44, y, 5.98, 0.51, 0.12, 0.095, FINISH)


def stack(f, x, y, z, w=1.96):
    f.block(x, y, z, 1.31, w, 4.94, STONE)
    for h in (3.91, 4.63):
        f.block(x, y, z + h, 1.64, w + 0.32, 0.23, LIME)
    for s in (-1, 1):
        f.block(x, y + s * w * 0.231, z + 4.93, 0.55, 0.58, 0.64, BRICK)


def attic(f, length, n, z, pitch=0.86):
    for j in range(n):
        t = f.child(0.48, (j + 0.5 - n / 2) * length / n)
        t.block(1.22, 0, z, 2.67, 1.92, 2.39, STONE)
        panel(at(t, SASH), -0.15, 0, z + 0.22, 1.41, 1.91, FINISH)
        t.gable(-0.25, 0, z + 2.38, 1.13, pitch, 3.27, LEAD)
        line(t, -0.17, 0, z + 2.25, 2.21, 0.52, 0.14, LIME)


def county_ranges(g):
    # Two courtyard wings and the spine behind the semicircular chamber.
    # Keep the original public entrance line and the river-side column order.
    a = at(g, PORTLAND)
    a.block(79, 0, 0.073, 18, 220, 22.42, FINISH)
    a.block(51.55, 0, 0.075, 37.03, 52.4, 22.31, FINISH)
    hip(at(g, TILE), 69.71, 88.31, -110.34, 110.34, 22.45, 6.42, 7.8, FINISH)
    range_wall(g.child(88, 0, pi), 220, 51, True, True)
    for s in (-1, 1):
        a.block(10, s * 69.65, 0.12, 20, 81.31, 22.391, FINISH)
        a.block(45, s * 101, 0.09, 50.01, 18.6, 22.423, FINISH)
        # Inner return at the chamber, under the restored river pediment.
        a.block(45, s * 30.48, 0.14, 50.013, 8.59, 22.34, FINISH)
        a.block(26.56, s * 25.14, 0.14, 13.35, 9.4, 22.32, FINISH)
        a.block(37.14, s * 63.25, 0.163, 34.31, 56.9, 2.53, SHADE)
        g.block(45, s * 63.25, 2.65, 50, 56.9, 0.21, SLATE)
        # Lower glazed lanterns and long skylights in the two courts.
        for x in [29, 45, 61]:
            g.block(x, s * 63, 2.84, 7.4, 32, 2.33, STEEL)
            hip(g, x - 3.74, x + 3.74, s * 63 - 16, s * 63 + 16, 5.14, 1.58, 3.37, 207)
        hip(at(g, TILE), -0.18, 20.21, s * 69.65 - 40.87, s * 69.65 + 40.87, 22.5, 7.42, 8.37, FINISH)
        hip(at(g, TILE), 5, 82, s * 101 - 9.51, s * 101 + 9.51, 22.51, 7.21, 8.46, FINISH)
        hip(at(g, TILE), 13.3, 79, s * 30.5 - 5.82, s * 30.5 + 5.82, 22.41, 5.08, 5.03, FINISH)
        g.block(10, s * 69.65, 29.83, 3.94, 65.07, 0.31, LEAD)
        g.block(43.5, s * 101, 29.65, 60.35, 2.59, 0.35, LEAD)
        end = g.child(44, s * 110.3, -s * pi / 2)
        range_wall(end, 88, 21, True, True)
        attic(end, 68, 15, 22.56)
        for x in (12.8, 27.1, 43.5, 60, 75.6):
            stack(g, x, s * 99.43, 27.59)
        for y in (44, 66, 88):
            stack(g, 80.01, s * y, 26.48)
        # Returns face into the court. There is no flat cap across it.
        for x, ang in [(20, pi), (70, 0)]:
            range_wall(g.child(x, s * 63.25, ang), 56.71, 14, False)
        range_wall(g.child(45, s * 91.7, s * pi / 2), 49.98, 12, False)
        range_wall(g.child(45, s * 34.775, -s * pi / 2), 49.98, 12, False)
    attic(g.child(88, 0, pi), 196, 41, 22.64)
    # A pair of inset shoulders and a tapering copper roof lantern at the river axis.
    hip(g, 34, 69, -24, 24, 22.35, 3.49, 6.32, LEAD)
    g.lathe(
        34,
        0,
        [(25.3, 2.67), (28.9, 2.41), (29.4, 2.62), (29.67, 1.88), (33, 1.69), (34.3, 1.21), (39.92, 0.16)],
        COPPER,
        12,
    )
    for i in range(8):
        t = g.child(34, 0, i * pi / 4)
        t.block(-1.91, 0, 29.4, 0.31, 0.27, 3.57, 216)
    g.lathe(34, 0, [(39.91, 0.16), (40.43, 0.287), (41.7, 0.075)], 177, 8)


# Churchill Place geometry contribution by Claude Opus 5.6.
def wharf_detail():
    """East-facing depth for Barclays, 25 Churchill Place and the One Canada Square crown."""
    from math import cos, pi, sin
    from random import Random

    import canary  # local import: no circular import, and both modules define ONE
    import eastbank
    from pancras import course, panel  # XZ quads, outward is -Y
    from wren import panel as side  # YZ quads, outward is -X

    ALLOY, GREY, STEEL, DARK, WHITE = 206, 229, 227, 228, 222
    ROOM, LIT, LAMP = 165, 176, 128  # existing interior and strip-light materials only

    def suites(g, w, n, floors, lo, hi, depth, seed):
        # Tenancies run 3-9 bays, so light reads as rooms rather than random pixels.
        r, pitch = Random(seed), w / n
        for z in floors:
            k = 1  # the end bays stay clear of corner piers
            while k < n - 1:
                m, t = min(r.randint(3, 9), n - 1 - k), r.random()
                if t < 0.56:
                    for q in range(k, k + m):
                        if r.random() < 0.14:
                            continue  # an unlit room breaks up the run
                        x = w * ((q + 0.5) / n - 0.5)  # bay centre, between existing fins
                        pane = pitch - 0.16  # never touches a fin
                        panel(g, x, -0.05, z + lo, pane, hi - lo, LIT if t < 0.18 else ROOM)
                        if r.random() < 0.22:  # part-drawn blind
                            drop = r.choice((0.55, 0.9, 1.35))
                            panel(g, x, -0.085, z + hi - drop, pane, drop, GREY)
                        elif t < 0.4:  # ceiling light seen from outside
                            panel(g, x, -0.085, z + hi - 0.22, pane, 0.1, LAMP)
                    # The transom ends inside fins and sits behind their faces: vertical grid wins.
                    course(g, w * ((k + m / 2) / n - 0.5), 0, z + lo + 0.82, m * pitch, depth, 0.07, ALLOY)
                k += m + r.randint(0, 2)

    # Suites stop below each crown, clear of the Barclays sign and vents.
    b, c = eastbank.ONE, eastbank.SOUTH
    suites(
        b.child(34.72, -0.51, pi / 2),
        60.44,
        41,
        [27.61 + 4.06 * j for j in range(28)],
        1.6,
        3.98,
        0.16,
        7101,
    )
    levels = [13.11 + 4.38 * j for j in range(1, 23)]
    suites(c.child(23.39, -0.44, pi / 2), 60.14, 41, levels, 1.02, 4.28, 0.115, 7125)
    suites(c.child(0.935, 32.18, pi), 39.87, 27, levels, 1.02, 4.28, 0.115, 7126)

    def cowl(f, x, y, z, radius, top):
        # Casing plus a slightly raised dark throat: no coplanar caps.
        f.lathe(x, y, [(z, radius), (top - 0.05, radius)], ALLOY, 10)
        f.lathe(x, y, [(top - 0.2, radius * 0.78), (top, radius * 0.78)], DARK, 10)

    # Barclays roof: use the two empty aisles; everything stays under the 156 m coping.
    for i in range(6):
        x = -23 + 8 * i
        b.block(x, 5.4, 151.33, 4.4, 3.1, 3.25, GREY)
        cowl(b, x, 5.4, 154.5, 1.3, 155.5)
    b.block(-2, 2, 152.4, 48, 1.6, 1.5, STEEL)  # main supply duct
    for i in range(9):
        x = -25 + 5.75 * i
        b.block(x, 2, 151.33, 0.28, 1.3, 1.1, DARK)  # duct support
        b.block(x + 1.4, 2, 152.32, 0.16, 1.76, 1.66, ALLOY)  # flange
    for y in (-12.3, -11.5, -10.7):
        b.rail((-27, y, 154.72), (24, y, 154.72), 0.26, STEEL)
    for i in range(7):  # pipe-rack frames
        x = -26 + 8 * i
        for y in (-12.85, -10.15):
            b.block(x, y, 151.33, 0.18, 0.18, 3.15, DARK)
        b.block(x, -11.5, 154.4, 0.22, 2.95, 0.18, DARK)

    # 25 Churchill Place: ribs relieve the roof box; feet are embedded, tops stop below its cap.
    for i in range(39):
        c.block(9.42, -25.5 + 1.11 * i, 111.2, 0.26, 0.16, 5.72, GREY)
    for i in range(26):
        c.block(-19.3 + 1.11 * i, 17.835, 111.2, 0.16, 0.26, 5.72, GREY)
    for z in (112.6, 114.5, 116.35):  # ledges sit behind the rib faces
        c.block(9.385, -4.31, z, 0.19, 43.1, 0.12, STEEL)
    # The crown hides the deck from this camera, so put plant on the box, below 118 m.
    for i in range(6):
        y = -24.28 + 8 * i
        for x in (-15.2, -8.4):
            cowl(c, x, y, 117.42, 1.2, 117.9)
    for x in (-1.6, -1.05, 5.2):
        c.rail((x, -25.2, 117.66), (x, 16.5, 117.66), 0.2, STEEL)
    for i in range(6):
        c.block(2.1, -24.28 + 8 * i, 117.42, 2.4, 1.5, 0.43, WHITE)  # low access hatches

    # One Canada Square: uplights and graded bays give depth to the existing lit band.
    for a in (0, pi / 2, -pi / 2):  # east face and its two returns
        g = canary.ONE.child(19.04 * cos(a), 19.04 * sin(a), a + pi)
        g.block(-0.05, 0, 211.18, 0.14, 37.6, 0.09, STEEL)  # transom stays behind the mullions
        for j in range(-19, 19):
            y = j + 0.5  # between the 1 m mullions
            side(g, -0.06, y, 210.14, 0.8, 0.94, LIT)  # warmer wash at the base
            if j % 2 == 0:
                g.block(-1.05, y, 209.97, 0.42, 0.56, 0.26, DARK)  # floodlight on the ledge
                g.block(-1.05, y, 210.21, 0.3, 0.44, 0.06, LAMP)  # small upward lens


def details():
    site = plots()
    pool(site)
    hospital(site)
    parliament_side(site)
    churchyard(site)
    st_pauls_gardens()
    garden()


def plots():
    """Join the two halves of each building on the old X=740 m tile seam."""
    from collections import defaultdict

    records = defaultdict(list)
    heights = {}
    selected = {
        33731108,
        33105894,
        111354081,
        111354088,
        111354093,
        172664018,
        30656117,
        78294,
        78284,
        31117060,
        139806330,
        139806333,
        23484134,
        23484161,
        93612971,
        93612974,
        93612990,
        145634829,
        288320599,
        492883595,
        952004366,
        309064676,
        775567682,
        775567683,
        585403004,
    }
    for source, kind in [
        ("map", "buildings"),
        ("horizon", "buildings"),
        ("west", "plots"),
        ("map", "parts"),
    ]:
        rows = json.loads((mesh.root / ("Model/" + source + ".json")).read_bytes())[kind]
        for i, r, h, *_ in rows:
            if i in selected:
                records[i].append(mesh.poly(r).buffer(0))
                heights[i] = h
    assert set(records) == selected
    return {i: (unary_union(p), heights[i]) for i, p in records.items()}


def elevations(p, k, short=3.0):
    for part in mesh.pieces(p):
        ring = orient(part).exterior.coords
        for (x, y), (u, v) in itertools.pairwise(ring):
            w = dist((x, y), (u, v))
            if w > short:
                yield Frame((x + u) / 2, (y + v) / 2, atan2(v - y, u - x) + pi / 2, key=k), w


def cap_edge(f, w, h, stone):
    line(f, 0.05, 0, h - 0.31, w + 0.05, 0.63, 0.68, stone)
    line(f, 0.01, 0, h + 0.366, w + 0.12, 0.81, 0.123, LEAD)


def plant(p, h, key, roofs=2):
    """All fans, screened plant and roof lanterns sit on the surveyed footprint."""
    from shapely import box

    inset = p.buffer(-2.14, join_style=2)
    if inset.is_empty:
        return
    lo, bot, right, top = inset.bounds
    for i in range(roofs):
        y = bot + (top - bot) * (0.23 + 0.51 * (i % 2))
        x = lo + (right - lo) * (0.29 + 0.39 * ((i // 2) % 2))
        if not inset.contains(box(x - 3.96, y - 2.31, x + 3.96, y + 2.31)):
            continue
        f = Frame(x, y, 0, key=LOUVRE)
        f.block(0, 0, h - 0.04, 7.83, 4.51, 2.15, FINISH)
        f.block(0, 0, h + 2.107, 8.03, 4.59, 0.177, SILVER)
        if i % 3 == 1:
            for j in range(6):
                f.block(j * 1.31 - 3.21, 0, h + 2.263, 0.26, 4.37, 0.32, STEEL)
            continue
        for u in [-2.27, 0, 2.27] if i == 0 else [-1.95, 1.95]:
            f.lathe(u, 0, h_profile(h + 2.281, 1.04, 0.45), SLATE, 10)
            f.lathe(u, 0, h_profile(h + 2.724, 0.79, 0.09), IRON, 10)
        for s in [-1, 1]:
            f.block(0, s * 2.16, h + 1, 7.89, 0.24, 0.16, SILVER)


def h_profile(z, r, h):
    return [(z, r), (z + h, r)]


def hotel():
    """The Tower Hotel rises in interlocking steps above the old flat podium."""
    import shapely as sh
    from shapely.geometry import Polygon

    rows = json.loads((mesh.root / "Tools/tower_hotel.json").read_bytes())
    parts = [(Polygon(r), h, base) for i, r, h, base in rows]
    assert len(parts) == 96
    levels = sorted({3.24} | {z for _, h, b in parts for z in (h, b) if z > 3.24})
    previous = Polygon()
    for j, (z, h) in enumerate(itertools.pairwise(levels)):
        shape = unary_union([p for p, top, b in parts if b <= z and top >= h]).buffer(0)
        # The retained western end already reaches 26.3 metres.
        if z < 26.3:
            shape = sh.intersection(shape, sh.box(740, -430, 853, -316))
        for p in mesh.pieces(previous.difference(shape)):
            mesh.cap(mesh.plan(p, z), LEAD, 61310)
        for p in mesh.pieces(shape.difference(previous)):
            if z > 3.24:
                mesh.cap(mesh.plan(p, z), SHADE, 61310)
        for p in mesh.pieces(shape):
            for low, high in zip(mesh.plan(p, z), mesh.plan(p, h)):
                mesh.shell(low, high, 173 if z < 9 else 170, 61310)
        previous = shape
    for p in mesh.pieces(previous):
        mesh.cap(mesh.plan(p, levels[-1]), STEEL, 61310)
    for floor in range(15):
        z = 8.6 + floor * 2.6
        outline = unary_union([p for p, h, b in parts if b <= z and h >= z + 2.22])
        for f, w in elevations(outline, 61310, 3.02):
            if f.x < 741 or f.x > 847:
                continue
            panel(f, -0.056, 0, z + 0.45, w - 0.1, 1.82, IRON)
            line(f, -0.12, 0, z + 0.08, w, 0.43, 0.33, 170)
            n = max(1, round(w / 3.48))
            for j in range(n):
                y = (j + 0.5 - n / 2) * w / n
                panel(at(f, CASEMENT), -0.123, y, z + 0.54, w / n - 0.35, 1.52, FINISH)
    return len(rows)


def warehouse(f, w, h, nstorey, brew):
    # Dockside bays. Recessed hoist doors interrupt broad ranges of stock brick.
    pitch = 3.215 if brew else 3.64
    n = max(1, round(w / pitch))
    dz = (h - 1.26) / nstorey
    panel(f, -0.026, 0, 0.09, w, h - 0.09, 170 if brew else 167)
    cap_edge(f, w, h, STONE)
    for i in range(n):
        y = (i + 0.5 - n / 2) * w / n
        loading = i % 6 == 2 and w > 15
        line(f, -0.151, y - 0.5 * w / n, 0.25, 0.54, 0.42, h - 0.4, 170 if brew else 168)
        if loading:
            line(f, -0.111, y, 0.32, 2.43, 0.23, h - 0.81, IRON)
            line(f, -0.88, y, h + 0.29, 0.26, 2.23, 0.26, IRON)
            f.rail((-1.9, y, h + 0.24), (-0.51, y, h - 0.81), 0.101, IRON)
        for j in range(nstorey):
            z = 0.5 + j * dz
            win = 2.16 if loading else min(w / n - 0.93, 1.84)
            panel(at(f, CASEMENT), -0.26 if loading else -0.092, y, z + 0.34, win, dz - 0.74, FINISH)
            line(f, -0.15, y, z + 0.12, win + 0.33, 0.51, 0.16, SHADE)
            if loading:
                line(f, -0.77, y, z, 2.74, 1.17, 0.14, IRON)
                for offset in (0.39, 1.11):
                    line(f, -1.31, y, z + offset, 2.68, 0.076, 0.075, IRON)
                for side in (-1, 1):
                    f.block(-1.31, y + 1.27 * side, z, 0.084, 0.084, 1.16, IRON)
        if i % 6 == 0:
            line(f, -0.31, y - 0.5 * w / n, 0.31, 0.13, 0.14, h - 0.36, IRON)
    if w > 18:
        line(f, -0.136, 0, h - 1.27, w, 0.45, 0.139, LIME)
        line(f, 0.8, 0, h + 0.32, w - 0.48, 1.7, 0.56, SLATE)


def pool(site):
    from lettering import letters

    hotel()
    for i in (93612971, 93612990, 93612974, 145634829, 288320599):
        p, h = site[i]
        for f, w in elevations(p, 61312, 5.2):
            if i in (93612971, 93612990, 93612974):
                if sin(f.a) < -0.38 and abs(cos(f.a)) < 0.72:
                    warehouse(f, w, h, 8 if i == 93612971 else 7, i == 93612974)
                    if i == 93612990 and w > 43:
                        width = min(w - 1, 38)
                        line(f, -0.33, 0, h - 1.81, width, 0.4, 1.87, 168)
                        letters(f, "BUTLERS WHARF", -0.56, 0, h - 1.62, width - 1.4, 1.38, 222)
                elif w > 9:
                    cap_edge(f, w, h, 168)
            else:
                cap_edge(f, w, h, STONE)
                if w < 12:
                    continue
                for j in range(1, 6 if i == 288320599 else 7):
                    line(f, -0.08, 0, j * (h / 7), w, 0.36, 0.27, STONE)
                for j in range(max(1, round(w / 4.74))):
                    y = (j + 0.5 - round(w / 4.74) / 2) * w / round(w / 4.74)
                    line(f, -0.091, y, 0.29, 0.39, 0.45, h - 0.32, 169)
        plant(p, h, 61312, 4)

    # Fine seam caps on the four outward roof hips, finial balls and the
    # projecting surrounds between the four spires on each bridge tower.
    bridge = Frame(575, -635, atan2(-120, 290), key=61314)
    for v in [112, 194]:
        b = bridge.child(0, v)
        for side in (-1, 1):
            for s in (-1, 1):
                b.lathe(12.94 * side, 8.6 * s, [(56.42, 0.086), (57.13, 0.248), (57.54, 0.075)], 177, 8)
                b.rail((side * 12.91, s * 8.77, 43.33), (side * 11.95, s * 8.27, 45.1), 0.24, LEAD)
                b.rail((side * 11.95, s * 8.27, 45.1), (side * 3.67, s * 0.84, 58.34), 0.203, 176)
            for j in (-3, -2, -1, 1, 2, 3):
                b.rail((side * 11.95, 8.27 * j / 4, 45.12), (side * 3.68, 0.84 * j / 4, 58.29), 0.107, 176)
                b.rail((11.94 * j / 4, side * 8.29, 45.12), (3.68 * j / 4, side * 0.86, 58.29), 0.108, 176)
            for off in (-6.05, 6.05):
                b.block(side * 13.36, off, 17.97, 0.66, 0.64, 22.75, 54)
                for z in (23.57, 32.55, 41.81):
                    b.block(side * 13.44, off, z, 0.75, 0.91, 0.49, 54)
                b.block(side * 13.59, off, 17.81, 0.29, 0.58, 0.26, 61)


def roof_trusses(q, points, j, k):
    """Translucent clefts and deep gutters follow the actual seven fanning canopies."""

    def lift(p, d):
        return (p[0], p[1], p[2] + d)

    for a, b in ((q[0], points[0]), (q[-1], points[-1])):
        mesh.beam(lift(a, 0.147), lift(b, 0.147), 0.328, SLATE, 61321)
        mesh.beam(lift(a, -0.31), lift(b, -0.31), 0.115, 233, 61321)
    # Reveal the glass between the two curved cassette edges. A dark
    # return under each tooth makes it legible from the opposite river bank.
    a, b, c, d = q[1], q[2], points[2], points[1]
    mesh.quad(lift(a, 0.13), lift(b, 0.61), lift(c, 0.61), lift(d, 0.13), FINISH, 62487)
    mesh.quad(lift(b, 0.13), lift(b, 0.61), lift(c, 0.61), lift(c, 0.13), STEEL, 61321)
    mesh.beam(lift(b, 0.66), lift(c, 0.66), 0.194, STEEL, 61321)
    mesh.beam(lift(c, 0.65), lift(d, 0.14), 0.154, SILVER, 61321)
    if k % 3 == 1:
        for a, b in itertools.pairwise(points[2:]):
            mesh.beam(lift(a, 0.107), lift(b, 0.107), 0.146, SILVER, 61321)
    if j == 6:
        a, b = q[-1], points[-1]
        mesh.quad(lift(a, -0.1), lift(a, -1.27), lift(b, -1.27), lift(b, -0.1), STEEL, 61321)
        mesh.beam(lift(a, -1.29), lift(b, -1.29), 0.141, 233, 61321)


def hospital(site):
    # Guy's Tower. Differentiate the tall ribbed service riser from the
    # cantilevered broad wards, using the as-built footprints of both parts.
    import railway

    railway.station(ribs_only=True)
    for i in (775567683, 309064676, 775567682):
        p, h = site[i]
        for f, w in elevations(p, 61317, 6):
            cap_edge(f, w, h, SILVER)
            if i == 775567683:
                for j in range(25):
                    z = 23.6 + j * 4.02
                    line(f, -0.18, 0, z, w + 0.19, 1.011, 0.76, SILVER)
                    line(f, -0.46, 0, z - 0.31, w, 0.43, 0.27, SLATE)
                    if j % 3 == 1:
                        line(f, -0.43, 0, z + 0.81, w, 0.21, 0.13, STEEL)
                line(f, -0.16, 0, 121.32, w, 0.63, 3.1, SILVER)
                for j in range(round(w / 1.92)):
                    y = (j + 0.5 - round(w / 1.92) / 2) * w / round(w / 1.92)
                    line(f, -0.15, y, 121.2, 0.094, 0.87, 3.49, STEEL)
            else:
                if min(p.distance(site[k][0]) for k in [775567683, 309064676] if k != i) < 0.01:
                    from shapely import Point

                    if any(
                        site[k][0].buffer(0.05).contains(Point(*f.p(-0.041, 0)[:2]))
                        for k in (309064676, 775567682, 775567683)
                        if k != i
                    ):
                        continue
                panel(at(f, METAL), -0.035, 0, 18, w, 121.74, FINISH)
                n = max(3, round(w / 1.81))
                for j in range(n):
                    y = (j + 0.5 - n / 2) * w / n
                    line(f, -0.133, y, 18, 0.16, 0.428, 119.11, STEEL)
                    if j < n - 1 and (j % 5 in (1, 2) or i == 775567682):
                        for r in range(23):
                            panel(
                                at(f, CASEMENT),
                                -0.153,
                                y + 0.5 * w / n,
                                22 + 4.11 * r,
                                w / n - 0.23,
                                2.43,
                                FINISH,
                            )
                for z in (57.24, 85.82, 116.02, 126.4, 137.6):
                    line(f, -0.13, 0, z, w, 0.67, 0.53, SLATE)
                panel(at(f, LOUVRE), -0.262, 0, 126.91, w - 0.44, 9.99, FINISH)
    for i in (492883595, 952004366, 585403004):
        p, h = site[i]
        for f, w in elevations(p, 61317, 6):
            cap_edge(f, w, h, SILVER)
            if i == 492883595:
                for z in (9.14, 19.3, 30.45, 42.3, 54.1):
                    line(f, -0.23, 0, z, w + 0.09, 0.87, 1.31, SILVER)
                    line(f, -0.41, 0, z - 0.27, w, 0.44, 0.26, SLATE)
                n = max(1, round(w / 4.45))
                for j in range(n + 1):
                    line(f, -0.21, (j / n - 0.5) * w, 4.13, 0.273, 0.68, h - 4.15, SILVER)
                for z in (16.3, 27.2, 38.8, 49.85):
                    line(f, -0.15, 0, z, w, 0.42, 0.366, STEEL)
            else:
                for j in range(1, round(h / 4.1)):
                    line(f, -0.08, 0, 4.1 * j, w, 0.31, 0.24, STONE)
        plant(p, h, 61317, 4)
    # Visible maintenance landings in the open part of the Shard's spire.
    for i in range(12):
        z = 245.23 + 3.92 * i
        r = 4.85 - 0.235 * i
        for a in (0, pi / 2, pi, 1.5 * pi):
            t = Frame(-140, -609, a, key=61320)
            line(t, -r, 0, z, r * 2, 0.18, 0.14, SILVER)
            if i in (0, 2, 6, 9):
                line(at(t, LANTERN), -r + 0.08, 0, z + 0.177, r * 1.64, 0.147, 0.094, FINISH)


def garden():
    """Reveal the paths between the five mapped Jubilee Gardens lawns."""
    from riverside import crown
    from shapely.geometry import Point

    data = json.loads((mesh.root / "Model/west.json").read_bytes())
    border = mesh.poly(data["parks"][15]).buffer(0)
    assert 15300 < border.area < 15400 and border.contains(Point(-2350, -660))
    lawns = [mesh.poly(data["parks"][i]).buffer(0) for i in (69, 70, 110, 115, 215)]
    path = border.buffer(-0.92).difference(unary_union(lawns))
    # Retained tree centres from the west block. Cut planting pits into
    # the paving so the old trees have root space beside the new walks.
    retained = [
        (-2387.31, -676.73),
        (-2382.97, -690.56),
        (-2385.48, -686.71),
        (-2382.91, -683.44),
        (-2379.48, -675.27),
        (-2377.6, -657.02),
        (-2375.39, -602.95),
        (-2370.07, -715.28),
        (-2367.9, -710.35),
        (-2355.67, -726.15),
        (-2348.78, -636.13),
        (-2356.29, -628.21),
        (-2347.69, -728.97),
        (-2342.58, -727.03),
        (-2329.79, -713.27),
        (-2325.64, -678.21),
        (-2320.58, -676.38),
        (-2313.8, -725.66),
        (-2288.09, -667.39),
        (-2288.65, -627.17),
    ]
    wells = unary_union([Point(*pt).buffer(1.36, quad_segs=5) for pt in retained])
    edges = wells.buffer(0.16, quad_segs=4).difference(wells).intersection(path)
    for p in mesh.pieces(edges):
        mesh.cap(mesh.plan(p, 0.107), 1, 61324)
    path = path.difference(wells.buffer(0.16, quad_segs=4))
    for p in mesh.pieces(path):
        mesh.cap(mesh.plan(p, 0.098), 1, 61323)
    # Lamps follow the planted side of the walks. Seating and trees stay on
    # the lawn, including at the bend nearest the base of the wheel.
    planted = []
    for j, bed in enumerate(lawns):
        rim = bed.buffer(-0.62).exterior
        for i in range(0, int(rim.length), 17):
            p = rim.interpolate(i)
            if p.distance(path) > 0.97 or p.distance(border.boundary) < 3:
                continue
            t = rim.interpolate(i + 0.35)
            f = Frame(p.x, p.y, atan2(t.y - p.y, t.x - p.x), key=61323)
            f.lathe(0, 0, [(0.08, 0.145), (0.33, 0.101), (3.15, 0.068)], IRON, 6)
            at(f, LANTERN).lathe(0, 0, [(3.14, 0.136), (3.58, 0.17)], FINISH, 8)
            f.block(0, 0, 3.582, 0.44, 0.44, 0.11, IRON)
            if i % 34 == 0:
                u = -1 if bed.contains(Point(*f.p(0, -1)[:2])) else 1
                for z in (0.22, 0.45):
                    f.block(0, 0.8 * u, z, 2.31, 0.611, 0.181, 186)
                f.block(0, u, 0.51, 2.43, 0.145, 0.317, 186)
        inner = bed.buffer(-4.16)
        for part in mesh.pieces(inner):
            for k in range(0, int(part.length), 29):
                p = part.exterior.interpolate(k)
                if any(v.distance(p) < 11 for v in planted):
                    continue
                planted.append(p)
                h = 9.1 + 2.7 * cos(k * 1.03 + j)
                crown(p.x, p.y, 0.079, h, 3.69 + 0.51 * sin(k), 6101 + len(planted), small=True)


def parliament_side(site):
    # Granite plinths, projecting bands and pilasters break the long east wall.
    for i in (30656117, 31117060, 78294, 139806330, 139806333, 23484134, 23484161):
        p, h = site[i]
        north = i == 78294
        tall = i == 30656117
        yard = i == 31117060
        for f, w in elevations(p, 61315, 4.61):
            cap_edge(f, w, h, LIME)
            if i in (23484134, 23484161):
                for j in (1, 2, 5, 8, 10):
                    line(f, -0.096, 0, h * j / 11, w, 0.42, 0.32, STONE)
                continue
            if w < 8.35:
                continue
            levels = 10 if tall else 8 if north else 7 if yard else 6
            pitch = (h - 1.17) / levels
            n = max(2, round(w / (3.36 if tall else 3.69)))
            for j in range(levels):
                z = 0.21 + pitch * j
                line(f, -0.101, 0, z, w, 0.38, 0.235, LIME if north else STONE)
                if j in [1, 2, levels - 1]:
                    line(f, -0.154, 0, z + 0.29, w, 0.64, 0.123, SHADE)
            if tall or yard:
                for j in range(n + 1):
                    y = (j / n - 0.5) * w
                    line(f, -0.107, y, 0.29, 0.66, 0.51, h - 0.68, STONE)
                    if j % 5 == 0:
                        line(f, -0.22, y, 6.69, 0.987, 0.58, h - 11, LIME)
                        line(f, -0.281, y, 6.70, 1.37, 0.683, 0.25, LIME)
                line(f, -0.201, 0, h - 3.75, w, 0.76, 0.431, STONE)
            if not (north or (not tall and not yard)):
                continue
            # Brick and stone alternate across Norman Shaw's upper bays.
            backing = f.child(-0.62, 0)
            panel(backing, 0, 0, 0.46, w, h - 0.5, 169)
            for k in range(n):
                y = (k + 0.5 - n / 2) * w / n
                line(backing, -0.049, y - w / (2 * n), 0.35, 0.39, 0.27, h - 0.22, 168)
                for j in range(levels):
                    z = 0.87 + pitch * j
                    panel(at(backing, SASH), -0.055, y, z, w / n * 0.59, pitch * 0.642, FINISH)
                    line(backing, -0.072, y, z - 0.17, w / n * 0.68, 0.24, 0.161, LIME)
            for j in (1, 2, 4, 6, 7):
                if j < levels:
                    line(backing, -0.081, 0, 0.44 + pitch * j, w, 0.54, 0.391, LIME)
            if w > 23:
                hip(f, 0.23, 10.71, -w / 2 + 0.13, w / 2 - 0.13, h - 0.22, 5.33, 4.57, LEAD)
                attic(f, w - 6, round(w / 5.3), h + 0.11, 0.85)
                for s in (-1, 1):
                    stack(f, 4.48, s * (w / 2 - 5.91), h + 3.6)
        plant(p, h, 61315)
    # The GOGGS roof has eight courts. Carry their edges around each opening.
    p, h = site[78284]
    for seq in [p.exterior, *p.interiors]:
        for f, w in elevations(mesh.Polygon(seq), 61315, 4.5):
            line(f, 0, 0, h - 0.097, w, 0.56, 0.949, LIME)
            line(f, 0, 0, h + 0.823, w, 0.671, 0.155, LEAD)
            if w > 19:
                for j in range(0, int(w) - 6, 12):
                    stack(f, 1.57, -w / 2 + 4.21 + j, h - 1.37, 1.48)


def churchyard(site):
    from cathedral import crossing
    from wren import around

    f = crossing.child(0, 0, key=2011)
    # Three-dimensional lead rolls flank the joints of the upper dome.
    # The lower shell and the existing 64 original seams stay in place.
    for j, g in enumerate(around(f, 32)):
        for k in range(14):
            a, b = k * 1.304 / 14, (k + 1) * 1.304 / 14

            def axis(t):
                return (-17.28 * cos(t), 0, 65.51 + 19.46 * sin(t))

            g.rail(axis(a), axis(b), 0.225 - 0.076 * k / 14, 176)
        g.block(-17.19, 0, 64.61, 0.61, 0.813, 1.127, 176)
        g.block(-17.43, 0, 64.58, 0.387, 1.27, 0.198, 172)
    for i in (33731108, 33105894, 111354081, 111354088, 111354093, 172664018):
        p, h = site[i]
        stone = i == 33105894
        principal = i == 33731108
        for g, w in elevations(p, 61316, 4.82):
            cap_edge(g, w, h, STONE if stone else LEAD)
            backing = g.child(-0.15, 0)
            if principal or stone:
                panel(backing, 0, 0, 0.173, w, h - 0.21, STONE if stone else 167)
                line(backing, -0.12, 0, 0.135, w, 0.4, 1.117, SHADE)
            n = max(2, round(w / (3.49 if principal else 4.37)))
            levels = 7 if principal else 6 if stone else round(h / 3.87)
            row = (h - 5.15) / (levels - 1)
            for j in range(levels):
                z = 0.26 if not j else 4.85 + row * (j - 1)
                line(backing, -0.089, 0, z, w, 0.471, 0.275, LIME if j in (1, levels - 1) else STONE)
                if j == 1:
                    line(backing, -0.21, 0, z + 0.33, w, 0.627, 0.147, SHADE)
            if principal or stone:
                for k in range(n):
                    y = (k + 0.5 - n / 2) * w / n
                    course = LIME if stone or k % 4 == 0 else 170
                    line(backing, -0.11, y - w / n * 0.5, 0.23, 0.474, 0.54, h - 0.51, course)
                    for j in range(1, levels):
                        z = 5.68 + row * (j - 1)
                        frame(backing, y, z, w / n * 0.604, row * 0.634, STONE, 0.131, 0.213, CASEMENT)
                    line(backing, -0.12, y - w / n * 0.5, 0.26, 0.73, 0.72, 4.52, STONE)
                    panel(at(backing, CASEMENT), -0.099, y, 0.84, w / n - 0.712, 3.42, FINISH)
                    if k % 4 == 1:
                        line(backing, -0.419, y, 4.19, w / n - 0.18, 0.901, 0.261, SLATE)
                        line(at(backing, LANTERN), -0.837, y, 4.13, w / n - 0.44, 0.124, 0.079, FINISH)
            elif w > 8:
                for k in range(n):
                    line(g, -0.126, (k + 0.5 - n / 2) * w / n, 0.34, 0.41, 0.408, h - 0.48, 168)
            if w > 12:
                line(g, -0.17, 0, h - 0.87, w, 0.579, 0.246, LIME)
                line(g, -0.21, 0, h - 0.41, w, 0.781, 0.224, SHADE)
        plant(p, h, 61316, 0 if principal else 1 + i % 3)
    # Glazed roof lights based on the two axes of the Carter Lane block.
    top = Frame(-1051.5, 354.9, -0.081, key=61316)
    for j in (-1, 0, 1):
        x = j * 14
        if j == 0:
            top.block(x, 0, 26.64, 8.29, 5.87, 2.73, SLATE)
            for k in (-2.05, 2.05):
                top.lathe(x + k, 0, h_profile(29.33, 1.63, 0.39), SILVER, 12)
                top.lathe(x + k, 0, h_profile(29.71, 1.31, 0.08), IRON, 12)
            continue
        top.block(x, 0, 26.69, 11.28, 4.32, 1.57, LEAD)
        hip(top, x - 5.66, x + 5.66, -2.17, 2.17, 28.21, 1.21, 1.97, PANE)
        for a in (-4, -2, 0, 2, 4):
            for s in (-1, 1):
                top.rail((x + a, 0, 29.49), (x + a, s * 2.16, 28.27), 0.127, STEEL)


def st_pauls_gardens():
    from riverside import crown
    from shapely.geometry import Point

    gardens = json.loads((mesh.root / "Model/horizon.json").read_bytes())["parks"]
    for idx, positions in [
        (30, [(-1000, 351), (-987, 355), (-975, 347), (-936, 345), (-924, 341), (-906, 335)]),
        (326, [(-881, 366), (-865, 358), (-852, 366), (-842, 354)]),
    ]:
        p = mesh.poly(gardens[idx])
        for k, (x, y) in enumerate(positions):
            if not p.buffer(-1.73).contains(Point(x, y)):
                continue
            crown(x, y, 0.055, 8.8 + 2.3 * sin(k + idx), 3.72 + 0.74 * cos(k), 6207 + k + idx, small=True)
        for f, w in elevations(p, 61316, 9):
            # Low stone garden edging. The planting meets the pavement between entrances.
            t = f.child(0.251, 0)
            line(t, 0, 0, 0.072, w - 0.22, 0.46, 0.32, STONE)
            line(t, 0, 0, 0.389, w - 0.31, 0.492, 0.077, LIME)
