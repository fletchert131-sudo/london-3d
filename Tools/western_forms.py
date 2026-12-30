"""Individual envelopes for three western skyline buildings, dimensioned in metres."""

from math import atan2, cos, hypot, pi, sin, tan, tau

from bank_forms import GLASS, Frame
from mesh import prism, shell
from park_fittings import planter
from shapely import Point, Polygon
from shapely.geometry.polygon import orient
from wren import ASH, BRONZE, IRON, LEAD, SHADE, TRIM

PORTLAND, WESTMARK, BRUNEL = range(60500, 60503)


def truss(f, w, h, a, b):
    """Tapered webs with splice sleeves, clipped to the two corner bisectors."""
    d, base = 0.95, 0.2
    zs = [base] + [8 + 43 * k / 6 for k in range(7)] + [h]  # shared by every face; 51 = terrace
    lo, hi = -w / 2 - d * a, w / 2 + d * b
    short = w < 6
    n = 1 if short else max(2, round(w / 8.4))

    def size(z):
        return 0.68 - 0.26 * z / h  # sections slim continuously with height

    def pt(x, y, z):  # trim everything to the corner mitre planes, ground and top
        return x, max(-w / 2 + x * a, min(w / 2 - x * b, y)), max(base, min(h, z))

    def bar(p, q, s0, s1, x0, x1, m, sides=(0, 1, 2, 3)):
        ty, tz = q[0] - p[0], q[1] - p[1]
        t = hypot(ty, tz)
        A, B = [
            [
                pt(x, y + tz / t * s * size(z), z - ty / t * s * size(z))
                for x, s in ((x0, s0), (x1, s0), (x1, s1), (x0, s1))
            ]
            for y, z in (p, q)
        ]
        for k in sides:
            j = (k + 1) % 4
            f.face(A[k], A[j], B[j], B[k], m)

    def plate(y, z, ry, rz, x0, x1, m, c, back=True):
        A, B = [
            [pt(x, y + ry * cos(pi / c + tau * k / c), z + rz * sin(pi / c + tau * k / c)) for k in range(c)]
            for x in (x0, x1)
        ]
        for k in range(c):
            j = (k + 1) % c
            f.face(A[k], A[j], B[j], B[k], m)
        for k in range(1, c - 2, 2):
            f.face(A[0], A[k + 2], A[k + 1], A[k], m)
            if back:
                f.face(B[0], B[k], B[k + 1], B[k + 2], m)

    def member(p, q, bands=True):  # recessed web between two edge flanges
        bar(p, q, -0.40, 0.40, -d - 0.06, -d + 0.06, IRON, (1, 3))
        bar(p, q, -0.50, -0.36, -d - 0.24, -d + 0.24, LEAD)
        bar(p, q, 0.36, 0.50, -d - 0.24, -d + 0.24, LEAD)
        t = hypot(q[0] - p[0], q[1] - p[1])
        for u in ((1.25 / t, 1.5 / t), (1 - 1.5 / t, 1 - 1.25 / t)) if bands else ():
            r, s = [(p[0] + (q[0] - p[0]) * v, p[1] + (q[1] - p[1]) * v) for v in u]
            bar(r, s, -0.57, 0.57, -d - 0.28, -d + 0.28, LEAD)  # splice sleeves

    def node(j, k):
        return lo + (hi - lo) * j / (2 * n), zs[k]

    if short:  # narrow returns: one long brace, alternating between corner nodes
        for k in range(0, 8, 2):
            j = 0 if k % 4 == 0 else 2
            member(node(j, k), node(2 - j, k + 2))
    else:
        for k in range(8):
            for j in range(2 * n):
                s = (j + k) % 2
                member(node(j + s, k), node(j + 1 - s, k + 1))
    for z in (zs[7], h - 0.22):  # terrace-edge and crown ties
        member((lo, z), (hi, z), False)
    for k, z in enumerate(zs):
        for j in range(k % 2, 2 * n + 1, 2):
            if short and j == 1:
                continue
            (y, _), s = node(j, k), size(z)
            plate(y, z, 1.22 * s, 1.45 * s, -d - 0.32, -d + 0.32, LEAD, 8)
            plate(y, z, 0.55 * s, 0.62 * s, -d - 0.41, -d - 0.32, BRONZE, 6, False)
            if j == 2 * n:
                continue  # the next face draws this corner's shared foot or link
            if k == 0:
                f.block(-d, y, base, 1.1, 1.3, 0.35, ASH)
            elif k < 8:  # slab links stop at the terrace, leaving the crown open
                f.rail((-d + 0.2, y, z), pt(0, y, z), 0.24, LEAD)
                if j:
                    f.block(-0.08, y, z - 0.3, 0.16, 0.7, 0.6, IRON)


def sides(p, key):
    # Positive winding puts local +X inside. Local Y goes from b back
    # towards a, so the lower mitre belongs to the end of each edge.
    pts = list(orient(p).exterior.coords)[:-1]
    edges = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:] + pts[:1])]

    def mitre(u, v):
        return tan(atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]) / 2)

    for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
        dx, dy = edges[i]
        f = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(dx, -dy), key=key)
        yield f, hypot(dx, dy), mitre(edges[i], edges[(i + 1) % len(edges)]), mitre(edges[i - 1], edges[i])


def reveal(f, y, z, width, height, depth, bevel):
    # Four splayed precast reveals. Real depth gives the openings shadows
    # at an oblique angle, even when the reflection is almost sky-white.
    def ring(x, y0, z0, w, h):
        return [f.p(x, y0 + s * w / 2, z0 + t * h / 2) for s, t in [(-1, -1), (-1, 1), (1, 1), (1, -1)]]

    centre = z + height / 2
    a = ring(-depth, y, centre, width, height)
    b = ring(-depth, y, centre, width - 0.38, height - 0.68)
    c = ring(-0.13, y, centre, width - 0.38 - 2 * bevel, height - 0.68 - 2 * bevel)
    shell(a, b, ASH, f.key)
    shell(b, c, TRIM, f.key)
    shell(c, ring(-0.003, y, centre, width - 0.38 - 2 * bevel, height - 0.68 - 2 * bevel), BRONZE, f.key)


def headhouse(p, z, h, key):
    core = p.buffer(-4, join_style="mitre")
    prism(core, z, h, IRON, key, LEAD)
    for f, w, _, _ in sides(core, key):
        for i in range(1, int((h - z) * 5)):
            f.block(-0.07, 0, z + i * 0.2, 0.19, w, 0.063, LEAD)
        for i in range(max(1, round(w / 2.2))):
            f.block(-0.142, -w / 2 + 2.2 * i, z, 0.14, 0.085, h - z, SHADE)
    # Maintenance rails, ventilation cowls and protective grilles.
    c = core.centroid
    ring = list(core.minimum_rotated_rectangle.exterior.coords)
    a, b = max(zip(ring, ring[1:]), key=lambda ab: hypot(ab[0][0] - ab[1][0], ab[0][1] - ab[1][1]))
    f = Frame(c.x, c.y, atan2(b[1] - a[1], b[0] - a[0]) - pi / 2, h, key)
    # Recessed plant and linked service ducts follow the long axis.
    # Clip each module to the changing width of the actual roof.
    for row in (-1, 1):
        for k in range(7):
            y = row * (4.6 + 3.36 * k)
            t = f.child(0, y)
            if not core.contains(Point(t.x, t.y).buffer(2.76)):
                continue
            t.block(0, 0, 0, 4.95, 3.13, 0.072, IRON)
            if k % 3 == 1:
                for i in range(6):
                    t.block(-2.06 + i * 0.82, 0, 0.07, 0.68, 2.75, 0.05, BRONZE)
                    t.block(-2.06 + i * 0.82, 0, 0.119, 0.59, 2.65, 0.036, IRON)
                continue
            for side in (-1, 1):
                u = t.child(side * 1.23, 0)
                u.block(0, 0, 0.072, 1.91, 2.74, 0.241, SHADE)
                u.block(0, 0, 0.313, 1.72, 2.61, 0.03, IRON)
                for i in range(-5, 6):
                    u.block(0, i * 0.217, 0.343, 1.75, 0.094, 0.067, LEAD)
            for x in (-2.31, 2.31):
                t.block(x, 0, 0.077, 0.18, 3.38, 0.24, LEAD)
                t.block(x, 0, 0.315, 0.23, 0.14, 0.039, TRIM)
    for t, w, a, b in sides(core, key):
        t.block(-0.12, 0, h - 0.018, 0.28, w, 0.136, SHADE)
        t.block(-0.11, 0, h + 0.108, 0.31, w, 0.051, TRIM)
    for x in [-1.41, 1.41]:
        f.lathe(x, 0, [(0, 1.19), (0.46, 1.13), (0.46, 0.05)], IRON, 20)
        for i in range(-5, 6):
            f.block(x, i * 0.19, 0.47, 2.1 - 0.039 * i * i, 0.046, 0.043, LEAD)


def lobby(f, w, z):
    n = max(2, round(w / 1.56))
    for i in range(n + 1):
        f.block(-0.13, -w / 2 + i * w / n, 0.15, 0.3, 0.095, z - 0.15, BRONZE)
    for t in [0.27, 2.69, z - 0.35]:
        f.block(-0.126, 0, t, 0.29, w, 0.11, BRONZE)
    if w < 12:
        return
    f.block(-1.19, 0, 3.39, 2.64, 7.71, 0.179, BRONZE)
    f.block(-1.25, 0, 3.31, 2.39, 7.53, 0.094, TRIM)
    for s in (-1, 1):
        f.block(-1.1, 3.56 * s, 0.135, 0.189, 0.189, 3.31, BRONZE)
        f.block(-0.31, 1.36 * s, 0.165, 0.64, 0.134, 2.57, BRONZE)
        f.rail((-0.49, 0.159 * s, 0.81), (-0.49, 0.159 * s, 1.8), 0.047, TRIM)


def portland(p, h):
    # Thirty High. Preserve the alternating shallow changes of plane
    # along the long elevations, including the narrow end returns.
    foot, roof = 6.56, h - 5.1
    pitch = (roof - foot) / 26
    prism(p, 0.01, roof, GLASS, PORTLAND, LEAD)
    for f, w, a, b in sides(p, PORTLAND):
        lobby(f, w, foot)
        count = round(w / 2.33)
        pitch_y = w / count
        for j in range(count):
            y = (j + 0.5) * pitch_y - w / 2
            for k in range(26):
                reveal(f, y, foot + pitch * k, pitch_y, pitch, 0.552, 0.139)
            f.block(-0.287, y + pitch_y / 2, foot, 0.576, 0.066, roof - foot, SHADE)
        for z in (foot - 0.29, roof - 0.05):
            f.block(-0.22, 0, z, 0.89, w + 0.22, 0.32, TRIM)
        for y, s in ((-w / 2, -1), (w / 2, 1)):
            f.block(-0.23, y, foot - 0.1, 0.67, 0.26, roof - foot + 0.22, ASH)
            f.block(-0.31, y + s * 0.07, 0.175, 0.76, 0.42, foot - 0.14, ASH)
    # A setback glazed top floor and screened plant below the roof line.
    inset = p.buffer(-0.97, join_style="mitre")
    prism(inset, roof, h - 1.63, GLASS, PORTLAND, LEAD)
    prism(inset.buffer(0.38), h - 1.67, h - 1.32, ASH, PORTLAND, TRIM)
    for f, w, _, _ in sides(inset, PORTLAND):
        n = max(1, round(w / 1.31))
        for j in range(n):
            f.block(-0.11, j * w / n - w / 2, roof, 0.2, 0.081, 3.47, BRONZE)
        f.block(-0.58, 0, roof + 0.97, 0.086, w, 0.085, IRON)
    headhouse(p, h - 1.32, h - 0.48, PORTLAND)


def westmark(p, h):
    # Reconstruct a smoothly changing tangent from the mapped chords.
    # Sample entire bays around the curve instead of restarting at corners.
    pts = list(orient(p).exterior.coords)[:-1]
    for _ in range(3):
        pts = [
            (a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t)
            for a, b in zip(pts, pts[1:] + pts[:1])
            for t in (0.176, 0.824)
        ]
    curve = Polygon(pts).exterior
    outline = Polygon([curve.interpolate(i / 48, normalized=True) for i in range(48)])
    foot, shoulder = 5.82, h - 3.79
    pitch = (shoulder - foot) / 28
    prism(outline, 0.012, shoulder, GLASS, WESTMARK, LEAD)
    # Double-height stone piers set the rhythm. Projecting curved edges
    # at each tier run through the thin bronze intermediate frames.
    outer = outline.buffer(0.457, join_style="mitre")
    for k in range(29):
        z = foot + k * pitch
        prominent = k in (0, 28) or k % 2 == 0
        prism(
            outer if prominent else outline.buffer(0.17, join_style="mitre"),
            z - 0.429,
            z + 0.048,
            ASH if prominent else BRONZE,
            WESTMARK,
            TRIM if prominent else BRONZE,
        )
    for j, (f, w, a, b) in enumerate(sides(outline, WESTMARK)):
        y = w / 2
        f.block(-0.27, y, 0.16, 0.63, 0.477, shoulder + 0.06 - 0.16, ASH)
        f.block(-0.579, y, 0.247, 0.047, 0.235, shoulder - 0.22, TRIM)
        f.block(-0.082, 0, 0.179, 0.21, 0.103, shoulder - 0.179, BRONZE)
        f.block(-0.118, 0, 2.89, 0.28, w, 0.1, BRONZE)
        for k in range(28):
            z = foot + k * pitch
            f.block(-0.083, 0, z + pitch - 0.71, 0.192, w, 0.106, BRONZE)
            # Bronze recessed ventilation slots on the return of each pier.
            f.block(-0.104, y - 0.341, z + 0.155, 0.223, 0.183, pitch - 0.705, IRON)
            if k % 2:
                f.block(-0.564, y, z - 0.05, 0.104, 0.47, 0.068, SHADE)
        if j in (10, 11, 12, 34, 35):
            f.block(-0.82, 0, 3.32, 1.82, w + 0.12, 0.173, BRONZE)
            f.block(-1.58, 0, 0.16, 0.145, 0.145, 3.18, BRONZE)
    # A dark glazed lantern behind a continuous pale coping.
    roof = outline.buffer(-1.06, join_style="mitre")
    prism(roof, shoulder, h - 0.96, GLASS, WESTMARK, IRON)
    for f, w, _, _ in sides(roof, WESTMARK):
        f.block(-0.11, w * 0.5, shoulder, 0.28, 0.308, h - 0.95 - shoulder, TRIM)
        f.block(-0.04, 0, shoulder, 0.119, 0.077, h - 0.95 - shoulder, BRONZE)
        f.block(-1.14, 0, shoulder + 1.029, 0.066, w + 0.17, 0.07, BRONZE)
        f.block(-1.14, w * 0.5, shoulder, 0.07, 0.07, 1.09, BRONZE)
    prism(roof.buffer(0.26), h - 0.97, h - 0.63, ASH, WESTMARK, TRIM)
    headhouse(roof, h - 0.63, h - 0.52, WESTMARK)


def brunel(p, h):
    # The upper frame stands clear. Two terraces step back independently
    # behind the last row of steel diamonds.
    foot, terrace = 8, 51
    step = (terrace - foot) / 12
    prism(p, 0.012, terrace, GLASS, BRUNEL, SHADE)
    for f, w, a, b in sides(p, BRUNEL):
        truss(f, w, h, a, b)
        if w > 22:
            lobby(f, w, foot)
        n = max(1, round(w / 1.48))
        for j in range(n):
            f.block(-0.043, j * w / n - w / 2, 0.154, 0.107, 0.052, terrace - 0.154, IRON)
        for k in range(13):
            z = foot + step * k
            f.block(-0.063, 0, z - 0.49, 0.152, w, 0.42, IRON)
            f.block(-0.137, 0, z - 0.107, 0.078, w, 0.134, LEAD)
        f.block(-0.094, 0, terrace + 0.97, 0.115, w, 0.09, LEAD)
        for j in range(n):
            f.block(-0.081, j * w / n - w / 2, terrace, 0.094, 0.047, 0.98, IRON)
    upper = p.buffer(-5.1, join_style="mitre")
    prism(upper, terrace, h - 0.93, GLASS, BRUNEL, LEAD)
    prism(upper.buffer(0.29), h - 1.02, h - 0.82, IRON, BRUNEL, LEAD)
    for f, w, _, _ in sides(upper, BRUNEL):
        f.block(-0.081, 0, terrace + step - 0.31, 0.22, w, 0.34, IRON)
        n = max(1, round(w / 1.5))
        for j in range(n):
            f.block(-0.06, j * w / n - w / 2, terrace, 0.137, 0.085, h - 0.94 - terrace, IRON)
        if w > 8:
            for x in [-0.24, 0.24]:
                for i in range(3):
                    planter(f.child(-2.61, x * w + (i - 1) * w * 0.087, z=terrace + 0.461), False)
                f.block(-2.61, x * w, terrace, 0.613, w * 0.31, 0.47, BRONZE)
                for i in range(4):
                    f.block(-2.61, x * w + (i - 1.5) * w * 0.074, terrace + 0.46, 0.531, w * 0.068, 0.05, 47)
    headhouse(upper, h - 0.82, h - 0.54, BRUNEL)


SITES = {25337197: portland, 1099946405: westmark, 731835173: brunel}
