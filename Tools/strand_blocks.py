"""Plot-specific shop bays and upper floors on the existing Strand tile.
Names are a period snapshot of mapped premises. Displays are interpretations.
"""

from math import pi, cos, sin
from wren import block, panel
from shops import NAVY, GREEN, CLARET, RED, BOTTLE, OAK, IRON
from mesh import prism
from strand_theatres import adelphi, vaudeville, sash as metal_sash

ADELPHI, VAUDEVILLE, EIGHTY = 313005904, 99952331, 161487164
# Mapped way, masonry, bay module in metres, trade and display on each tenancy
# (in order from the viewer's left). Use the number if no named occupier.
WALLS = {
    71562567: (196, 2.35, [("32 STRAND", IRON, 6)]),
    71562566: (198, 2.61, [("ITSU", IRON, 2)]),
    68807954: (197, 2.62, [("MCDONALDS", BOTTLE, 2)]),
    71562564: (196, 2.53, [("SAINSBURYS LOCAL", CLARET, 2)]),
    71562569: (171, 3.33, [("NATWEST", NAVY, 6)]),
    71562561: (198, 2.89, [("LLOYDS", GREEN, 6)]),
    68807968: (196, 2.89, [("SUPERDRUG", IRON, 3)]),
    68808014: (197, 3.18, [("", IRON, 6), ("", NAVY, 6), ("", IRON, 6)]),
    72140257: (198, 3.45, [("", IRON, 6), ("PIZZA HUT", RED, 2), ("", IRON, 6)]),
    68808006: (199, 2.64, [("", BOTTLE, 6), ("BURGER KING", CLARET, 2), ("", BOTTLE, 6)]),
    72140266: (196, 2.21, [("O2", NAVY, 6)]),
    72140293: (197, 2.19, [("", IRON, 6)]),
    72140273: (196, 2.16, [("BLANK STREET", GREEN, 2)]),
    72140275: (198, 2.22, [("CAFFE NERO", NAVY, 2)]),
    72140300: (199, 2.33, [("ZIZZI", BOTTLE, 2)]),
    558503732: (198, 2.74, [("428 STRAND", CLARET, 0), ("BOOTS", NAVY, 3), ("BLACK SHEEP COFFEE", IRON, 2)]),
    99952225: (197, 2.46, [("GREGGS", NAVY, 2), ("PITAYA", RED, 2), ("KRISPY KREME", GREEN, 2)]),
    487479841: (196, 2.53, [("", BOTTLE, 6), ("", IRON, 6)]),
    99952297: (171, 2.94, [("408 STRAND", BOTTLE, 6), ("", OAK, 6), ("", IRON, 6)]),
    1571450039: (196, 2.10, [("RUSH", IRON, 3)]),
    99952241: (198, 2.71, [("", NAVY, 6), ("", IRON, 6)]),
    99952325: (196, 2.67, [("", IRON, 6), ("", BOTTLE, 6)]),
    99952277: (197, 2.61, [("TOFU VEGAN", GREEN, 2)]),
    99952344: (198, 2.97, [("RYMAN", RED, 0)]),
    99952345: (196, 2.66, [("WASABI", BOTTLE, 2)]),
    72140284: (198, 2.89, [("PRET A MANGER", CLARET, 2)]),
}


def theatre(i, q, h):
    if i not in (ADELPHI, VAUDEVILLE):
        return False
    from shapely.geometry.polygon import orient
    from bank_forms import Frame
    from math import hypot, atan2
    from route import strand
    from shapely.geometry import Point

    pts = orient(q).exterior.coords
    walls = []
    for a, b in zip(pts, list(pts)[1:]):
        p = Point((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)
        walls.append((p.distance(strand), p, a, b))
    d, p, a, b = min(walls, key=lambda t: t[0])
    width = hypot(b[0] - a[0], b[1] - a[1])
    f = Frame(p.x, p.y, atan2(b[0] - a[0], a[1] - b[1]), key=58101 if i == ADELPHI else 58102)
    if i == VAUDEVILLE:
        from fleet import rect
        from mesh import pieces

        prism(q, 0.01, 16.489, 198, i, 204)
        for part in pieces(q.difference(rect(f, 0, 0, 28.24, 40))):
            prism(part, 16.49, h, 228, i, 204)
    else:
        prism(q, 0.01, h, 197, i, 204)
    assert abs(width - (22.02 if i == ADELPHI else 8.60)) < 0.05
    (adelphi if i == ADELPHI else vaudeville)(f, width, h)
    # Rooftop air-handling plant, walkways and casing fins above the auditorium.
    for y in (-1.42, 1.42):
        g = f.child(17.15 if i == VAUDEVILLE else 12, y)
        block(g, 2.21, 0, h, 2.05, 4.42, 0.22, 175)
        block(g, 1.91, 0, h + 0.225, 1.88, 3.82, 1.23, 242)
        for k in range(7):
            block(g, -1.91, 0, h + 0.31 + 0.155 * k, 1.66, 0.091, 0.079, 178)
        for x in (-0.81, 0.81):
            g.lathe(x, 0, [(h + 1.45, 0.631), (h + 1.76, 0.66), (h + 1.76, 0.55), (h + 1.57, 0.55)], 241, 18)
            for k in range(4):
                g.rail(
                    (x - 0.42, (k - 1.5) * 0.17, h + 1.69), (x + 0.42, (k - 1.5) * 0.17, h + 1.69), 0.03, 178
                )
    return True


def first_floor(g, z, span, leaf, arched):
    # Recessed French doors and fanlights set behind the bow of an iron guardrail.
    panel(g, -0.051, 0, z, span, 2.081, 201)
    if arched:
        r = span * 0.5
        for k in range(10):
            a = k * pi / 10
            b = (k + 1) * pi / 10

            def point(t, d):
                return (-d, r * cos(t), z + 2.068 + r * sin(t))

            g.face(point(a, 0.06), point(b, 0.06), (-0.06, 0.004, z + 2.036), (-0.06, -0.004, z + 2.036), 201)
            if k % 2:
                g.rail((-0.108, 0, z + 2.061), point(a, 0.108), 0.032, leaf)
        g.arch(-0.198, 0, z + 2.069, r, 0.105, 0.161, 172, 13)
    for y in (-span / 2, 0, span / 2):
        block(g, -0.06, y, z, 0.065, 0.091, 2.08, leaf)
    for v in (0, 1.36, 2.025):
        block(g, -0.061, 0, z + v, span, 0.083, 0.054, leaf)
    block(g, -0.042, 0, z - 0.138, span + 0.326, 0.566, 0.152, 172)
    for k in range(11):
        y = (k - 5) * span * 0.1
        g.rail((-0.514, y, z), (-0.514, y, z + 0.789), 0.028, 178)
        if k % 2 == 0:
            block(g, -0.469, y, z + 0.632, 0.064, 0.085, 0.068, 254)
    for s in (-1, 1):
        g.rail((-0.514, s * span * 0.5, z + 0.79), (-0.144, s * span * 0.5, z + 0.79), 0.044, 178)
        block(g, -0.045, s * span * 0.417, z - 0.411, 0.117, 0.373, 0.276, 172)
    for t in (0.102, 0.631, 0.785):
        g.rail((-0.514, -span * 0.51, z + t), (-0.514, span * 0.51, z + t), 0.042, 178)


def upper(g, w, h, l, i):
    skin, pitch, _ = WALLS[i]
    n = max(2, round(w / pitch))
    bay = w / n
    # Stone fronts, red stocks and buff brick use distinct heads and floor rhythms.
    ivory, stone = 255, 172
    iron = 178 if skin in (171, 198) else ivory
    block(g, 0.007, 0, 5.108, w, 0.035, h - 5.11, skin)
    block(g, 0, 0, 4.65, w, 0.273, 0.357, skin)
    for z, d, t, mat in [
        (4.66, 0.352, 0.08, stone),
        (5.032, 0.43, 0.132, stone),
        (5.164, 0.465, 0.048, 175),
        (h - 0.53, 0.29, 0.147, stone),
        (h - 0.34, 0.419, 0.13, stone),
        (h - 0.189, 0.292, 0.304, skin),
        (h + 0.113, 0.388, 0.092, 175),
    ]:
        block(g, 0.01, 0, z, w, d, t, mat)
    for s in (-1, 1):
        y = s * (w * 0.5 - 0.152)
        g.lathe(-0.159, y, [(5.2, 0.054), (h - 0.762, 0.054), (h - 0.65, 0.124), (h - 0.577, 0.124)], 178, 9)
        for k in range(l):
            block(g, -0.095, y, 5.6 + k * (h - 6) / l, 0.137, 0.147, 0.065, 178)
    if w < 14:
        # Paired party-wall stacks, recessed flaunching and tapered pots.
        m = g.child(2.3, w * 0.5 - 0.436)
        m.block(0, 0, h - 0.03, 1.358, 0.524, 1.13, skin)
        m.block(0, 0, h + 1.08, 1.555, 0.63, 0.151, stone)
        for k in (-0.46, 0, 0.46):
            m.lathe(
                k,
                0,
                [
                    (h + 1.23, 0.155),
                    (h + 1.55, 0.108),
                    (h + 1.69, 0.131),
                    (h + 1.73, 0.135),
                    (h + 1.73, 0.079),
                    (h + 1.57, 0.068),
                ],
                196,
                10,
            )
    if skin in (171, 198):
        for k in range(n + 1):
            y = (k - n * 0.5) * (w - 0.418) / n
            block(g, -0.029, y, 5.21, 0.217, 0.117, h - 5.81, stone)
            block(g, -0.081, y, h - 0.844, 0.322, 0.155, 0.241, stone)
    step = (h - 5.76) / l
    for k in range(l):
        base = 5.25 + k * step
        if k == 1 or skin == 171:
            block(g, -0.027, 0, base - 0.061, w, 0.212, 0.105, stone)
        for j in range(n):
            a = g.child(0, (j + 0.5 - n * 0.5) * bay, key=45000 + (i % 190) * 41 + 3 * k + j)
            span = min(1.83, bay * (0.668 if skin in (198, 171) else 0.556))
            z = base + min(0.568, step * 0.133)
            ht = min(2.29, step - 0.923)
            if k == 0 and step > 3.02 and skin in (196, 171, 199):
                first_floor(a, z, span, iron, step > 3.46)
            else:
                metal_sash(
                    a,
                    0,
                    z,
                    span,
                    ht,
                    235 if (i + j + 4 * k) % 7 == 1 else 201,
                    iron,
                    cols=3 if skin in (171, 198) else 2,
                    rows=3 if k == l - 1 else 4,
                    x=-0.071,
                )
                block(a, -0.044, 0, z - 0.113, span + 0.292, 0.238, 0.126, stone)
                if skin in (197, 196):
                    for u in range(-4, 5):
                        y = u * (span + 0.203) / 9
                        block(
                            a,
                            -0.034,
                            y,
                            z + ht + 0.056,
                            (span + 0.203) / 9 - 0.009,
                            0.061,
                            0.222,
                            236 if skin == 196 else 174,
                        )
                else:
                    block(a, -0.029, 0, z + ht + 0.058, span + 0.262, 0.181, 0.124, stone)
                    block(a, -0.179, 0, z + ht + 0.012, 0.159, 0.053, 0.196, stone)
                    for s in [-1, 1]:
                        block(a, -0.042, s * (span / 2 + 0.076), z, 0.103, 0.103, ht + 0.078, stone)
            if k == 0 and i in (71562569, 71562561, 99952297):
                for s in [-1, 1]:
                    a.rail(
                        (-0.167, s * (span * 0.5 + 0.111), z + ht + 0.18),
                        (-0.167, 0, z + ht + 0.439),
                        0.127,
                        172,
                    )
    if n >= 3 and w < 13:
        for j in range(n * 3):
            block(g, -0.18, ((j + 0.5) / (n * 3) - 0.5) * w, h - 0.665, 0.15, 0.112, 0.178, 172)
    return n * l


def eighty(g, w, h, principal):
    """Strand return of Shell Mex House. Stone fins, bronze screens and a deep lobby."""
    from lettering import letters
    from fleet import rect

    n = 15 if principal else 5
    step = w / n
    # Join the string courses around the shallow kink at the eastern end.
    for z, height, depth, mat in (
        (4.73, 0.25, 0.26, 171),
        (5.02, 0.21, 0.34, 172),
        (h - 4.16, 0.29, 0.32, 172),
        (h - 0.74, 0.58, 0.23, 171),
        (h - 0.16, 0.21, 0.32, 172),
    ):
        block(g, 0.01, 0, z, w, depth, height, mat)
    for j in range(n):
        y = (j - n // 2) * step
        width = step - 0.56
        for k in range(6):
            z = 5.81 + k * (h - 9.54) / 5
            metal_sash(g, y, z, width, 2.44, 201, 178, 3, 3)
            block(g, 0.01, y, z - 0.15, width + 0.21, 0.22, 0.15, 172)
            if k < 4:
                for i in (-1, 0, 1):
                    block(g, 0.01, y + i * width / 3, z + 2.56, width / 3 - 0.1, 0.054, 0.58, 171)
        for side in (-1, 1):
            block(g, 0.016, y + side * (step / 2 - 0.133), 5.24, 0.26, 0.152, h - 9.43, 198)
        entrance = principal and abs(j - n // 2) <= 1
        depth = 3.41 if entrance else 0.52
        metal_sash(g, y, 0.32, step - 0.1, 4.32, 201, 181, 3, 2, x=depth)
        block(g, depth + 0.12, y, 0.225, step, 0.132, 4.51, 201)
        block(g, depth + 0.02, y, 0.01, step, depth + 0.15, 0.232, 200)
        block(g, depth + 0.02, y, 4.64, step, depth + 0.15, 0.48, 200)
        if entrance:
            block(g, depth - 0.04, y, 4.608, 1.91, 2.13, 0.044, 253)
            for side in (-1, 1):
                block(g, depth - 0.08, y + side * 0.118, 1.03, 0.042, 0.092, 0.68, 181)
            if j != n // 2:
                s = 1 if y > 0 else -1
                block(g, depth + 0.01, y + s * (step / 2 - 0.18), 0.22, 0.36, depth + 0.31, 4.45, 255)
                for k in range(7):
                    block(g, 0, y + s * (step / 2 - 0.33 + 0.048 * k), 0.28, 0.025, 0.36, 4.28, 181)
        else:
            block(g, depth + 0.03, y, 0.18, step, depth + 0.16, 0.33, 255)
            for s in (-1, 1):
                block(g, depth + 0.03, y + s * (step / 2 - 0.128), 0.42, 0.256, depth + 0.23, 4.27, 198)
            for u in range(7):
                block(g, 0.02, y + (u - 3) * 0.29, 3.47, 0.022, 0.121, 1.088, 181)
            block(g, 0.035, y, 3.38, step - 0.45, 0.155, 0.094, 181)
    if principal:
        block(g, 0.04, 0, 4.246, step * 3.22, 0.964, 0.584, 255)
        block(g, -0.91, 0, 4.239, step * 3.22, 0.04, 0.058, 181)
        letters(g, "80 STRAND", -0.94, 0, 4.37, 3.65, 0.31, 253, weight=0.108)
        print("Eighty Strand entrance", round(g.x, 2), round(g.y, 2), n)
    return rect(g, 1.54, 0, 4.12, w)
