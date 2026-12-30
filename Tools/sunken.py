"""Kensington Palace Sunken Garden: pond court, terraces, borders, gates and leafy walk.

Court level is z .147; the plinth site at x 22.9, y 0 is left clear.
"""

from math import asin, cos, hypot, pi, sin, tau
from random import Random

from bank_forms import IVORY
from wren import BRONZE, IRON, LEAD, OAK, TRIM

LAWN, GRAVEL, LEAF, LEAF2, STEM = 2, 40, 42, 49, 69
WHITE, MAUVE, PINK, BLUE, BOX, JET, SOIL = range(222, 229)
GAP = 1.7


def _stone(f, x0, x1, y0, y1, z0, z1, m=TRIM, c=0.018):
    """Dressed stone with an arris chamfer; 18 triangles."""
    rows = [
        [(x0 + d, y0 + d, z), (x1 - d, y0 + d, z), (x1 - d, y1 - d, z), (x0 + d, y1 - d, z)]
        for d, z in ((0, z0), (0, z1 - c), (c, z1))
    ]
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            f.face(a[i], a[j], b[j], b[i], m)
    f.face(*rows[-1], m)


def _course(f, hx, hy, w, z0, z1):
    """Individually jointed stones around a rectangle."""
    for half, near, turn in ((hx + w, hy, 0), (hy, hx, 1)):
        n = max(1, round(2 * half / 1.13))
        for i in range(n):
            a, b = -half + 2 * half * i / n + 0.007, -half + 2 * half * (i + 1) / n - 0.007
            for lo, hi in ((near, near + w), (-near - w, -near)):
                _stone(f, *((lo, hi, a, b) if turn else (a, b, lo, hi)), z0, z1)


def _band(f, section, gap):
    """Sweep a terrace section round four corners, leaving the axes open."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            rows = [
                ((sx * gap, sy * v, z), (sx * u, sy * v, z), (sx * u, sy * gap, z)) for u, v, z, _ in section
            ]
            for a, b, q in zip(rows, rows[1:], section[1:]):
                for i in (0, 1):
                    p = (a[i], a[i + 1], b[i + 1], b[i])
                    f.face(*(p if sx * sy < 0 else p[::-1]), q[3])
                for i in (0, 2):
                    if gap and a[i][:2] != b[i][:2]:
                        f.face((*a[i][:2], 0.05), (*b[i][:2], 0.05), b[i], a[i], TRIM)


def _petal(f, p, q, w, m):
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = hypot(dx, dy)
    u, v = (-dy / d * w, dx / d * w) if d > 1e-5 else (w, 0)
    x, y, z = (p[i] + (q[i] - p[i]) * 0.58 for i in range(3))
    f.face(p, (x - u, y - v, z + w * 0.3), q, (x + u, y + v, z + w * 0.3), m)


def _ray(p, a, t, d):
    return p[0] + d * cos(t) * cos(a), p[1] + d * cos(t) * sin(a), p[2] + d * sin(t)


def _plant(f, r, x, y, z, h, kind, m):
    root = (x, y, z)
    for i in range(6):
        tip = _ray(root, i * 1.05 + r.random(), r.uniform(0.35, 1.15), r.uniform(0.22, 0.42))
        _petal(f, root, tip, r.uniform(0.025, 0.065), r.choice((LEAF, LEAF2, LEAF)))
    if kind == 0:  # delphinium and foxglove spires
        top = _ray(root, r.random() * tau, 1.5, h * 1.35)
        _petal(f, root, top, 0.012, STEM)
        for i in range(15):
            u = 0.36 + i / 23
            p = tuple(a + (b - a) * u for a, b in zip(root, top))
            _petal(f, p, _ray(p, i * 2.4, 0.25, 0.14 - 0.1 * i / 15), 0.042, m)
    elif kind == 2:  # allium globe
        top = _ray(root, r.random() * tau, 1.45, h * 1.2)
        _petal(f, root, top, 0.01, STEM)
        for i in range(18):
            _petal(f, top, _ray(top, i * 2.4, asin(1 - (2 * i + 1) / 18), 0.12), 0.03, m)
    elif kind == 3:  # lavender and catmint wands
        for i in range(5):
            a, t = i * 1.26 + r.random(), r.uniform(0.9, 1.35)
            _petal(f, root, _ray(root, a, t, h), 0.008, STEM)
            for j in range(4):
                p = _ray(root, a, t, h * (0.55 + j * 0.14))
                _petal(f, p, _ray(p, a + j * 2.4, 0.6, 0.075), 0.027, m)
    elif kind == 5:  # gypsophila froth
        for i in range(20):
            p = _ray(root, i * 2.4, r.uniform(0.6, 1.5), h * r.uniform(0.6, 0.95))
            _petal(f, p, _ray(p, r.random() * tau, 0.5, 0.065), 0.03, IVORY if i % 9 == 0 else m)
    else:  # cosmos opened flat, or cupped roses
        for i in range(3):
            p = _ray(root, i * 2.1 + r.random(), r.uniform(0.95, 1.4), h * r.uniform(0.75, 1.05))
            _petal(f, root, p, 0.009, STEM)
            for j in range(6):
                t = 0.2 if kind == 1 else 0.25 + 0.75 * (j % 2)
                _petal(f, p, _ray(p, j * tau / 6 + i, t, 0.105), 0.042, m)


def _hedge(f, r, a, b, w, z0, z1):
    d = hypot(b[0] - a[0], b[1] - a[1])
    u, v = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    n, rows = max(2, round(d / 0.5)), []
    for i in range(n + 1):
        s, k, row = d * i / n, w * r.uniform(0.93, 1.05), []
        for o, h in ((-0.5, 0), (-0.5, 0.72), (-0.33, 1), (0.33, 1), (0.5, 0.72), (0.5, 0)):
            z = z0 + (z1 - z0) * h * r.uniform(0.98, 1.02)
            row.append((a[0] + u * s - v * o * k, a[1] + v * s + u * o * k, z))
        rows.append(row)
    for p, q in zip(rows, rows[1:]):
        for i in range(5):
            f.face(p[i], q[i], q[i + 1], p[i + 1], BOX)
    for p in (rows[0], rows[-1]):
        f.face(p[0], p[1], p[4], p[5], BOX)
        f.face(p[1], p[2], p[3], p[4], BOX)
    for _ in range(int(d * 8)):
        s, o = r.uniform(0, d), r.choice((-0.49, 0.49, r.uniform(-0.33, 0.33)))
        z = z1 - 0.01 if abs(o) < 0.4 else z0 + (z1 - z0) * r.uniform(0.2, 0.75)
        p = (a[0] + u * s - v * o * w, a[1] + v * s + u * o * w, z)
        _petal(f, p, _ray(p, r.random() * tau, 0.5, 0.07), 0.025, r.choice((BOX, LEAF)))


def _fountain(f, r, x, height):
    f.lathe(x, 0, [(0.10, 0.24), (0.17, 0.27), (0.21, 0.16), (0.30, 0.07), (0.34, 0.09)], LEAD, 16)
    f.lathe(x, 0, [(0.34, 0.05), (0.39, 0.035), (0.42, 0.02)], BRONZE, 10)
    for count, reach, top in ((18, 1.55, height * 0.62), (9, 0.72, height * 0.86), (4, 0.16, height)):
        for i in range(count):
            a = tau * (i + 0.3 * r.random()) / count
            c, s, rows = cos(a), sin(a), []
            for j in range(9):
                t = j / 8
                d, w = 0.03 + reach * t, 0.013 + 0.012 * t
                z = 0.40 - 0.25 * t + 4 * top * t * (1 - t)
                rows.append(
                    [(x + d * c - o * s, d * s + o * c, z + e) for o, e in ((-w, 0), (w, 0), (0, w * 1.7))]
                )
            for p, q in zip(rows, rows[1:]):
                for j in range(3):
                    k = (j + 1) % 3
                    f.face(p[j], q[j], q[k], p[k], JET)
            e = (x + reach * c, reach * s, 0.15)
            for _ in range(3):
                _petal(f, e, _ray(e, r.random() * tau, r.uniform(0.3, 1.2), r.uniform(0.07, 0.2)), 0.022, JET)
            if i % 2 == 0:
                f.ball(e[0], e[1], 0.145, r.uniform(0.06, 0.12), 0.07, 0.03, WHITE, 6, 4)
    for k, rad in enumerate((0.5, 1.05, 1.72, 2.15, 2.65)):
        rows = [
            [
                (x + (rad + d) * (1 + 0.012 * sin(5 * a + k)) * cos(a), (rad + d) * sin(a), z)
                for a in (tau * i / 40 for i in range(40))
            ]
            for d, z in ((0, 0.137), (0.035, 0.153 - k * 0.002), (0.08, 0.137))
        ]
        for p, q in zip(rows, rows[1:]):
            for i in range(40):
                j = (i + 1) % 40
                # Wind breaks the reflected highlights into short crescents.
                if (i + 7 * k) % 11 < 5 and k > 0:
                    f.face(p[i], q[i], q[j], p[j], 229)


def _axis(f, r, d1, d2, edge, out):
    """One ceremonial axis: two flights, urns, open gates and steps out."""
    for d, z, rise in ((d1, 0.15, 0.298), (d2, 0.44, 0.35)):
        for i in range(3):
            _stone(f, d + 0.34 * i, d + 0.34 * i + 0.37, -1.48, 1.48, 0.05, z + rise * (i + 1) / 3)
    _stone(f, d1 + 1.02, d2 + 0.02, -1.72, 1.72, 0.05, 0.444, GRAVEL, 0.006)
    _stone(f, d2 + 1.02, out, -1.72, 1.72, 0.05, 0.784, GRAVEL, 0.006)
    for i in range(4):
        _stone(f, out + 0.26 * i, out + 0.26 * (i + 1), -1.72, 1.72, 0.04, 0.645 - 0.135 * i)
    for s in (-1, 1):
        y0, y1 = sorted((1.46 * s, 1.75 * s))
        _stone(f, d1 - 0.08, d1 + 1.6, y0, y1, 0.05, 0.57)
        _stone(f, d2 - 0.08, edge, y0, y1, 0.05, 0.96)
        u, v = d2 + 0.13, 1.605 * s
        urn = [(0.955, 0.12), (1.0, 0.12), (1.03, 0.05), (1.1, 0.05), (1.2, 0.15), (1.33, 0.18), (1.36, 0.21)]
        f.lathe(u, v, urn, LEAD, 14)
        f.ball(u, v, 1.42, 0.19, 0.19, 0.17, BOX, 12, 6)
        y0, y1 = sorted((1.31 * s, 1.67 * s))
        _stone(f, out - 0.36, out - 0.01, y0, y1, 0.7, 2.3)
        _stone(f, out - 0.41, out + 0.04, y0 - 0.05, y1 + 0.05, 2.29, 2.41, TRIM, 0.035)
        f.lathe(out - 0.185, 1.49 * s, [(2.4, 0.12), (2.45, 0.06), (2.5, 0.06)], TRIM, 12)
        f.ball(out - 0.185, 1.49 * s, 2.63, 0.15, 0.15, 0.15, TRIM, 14, 8)

        def at(t, z, s=s):
            return out - 0.18 - 0.95 * t, s * (1.29 - 0.31 * t), z

        def crest(t):
            return 1.82 + 0.38 * sin(t * pi / 2.4)

        for z in (0.88, 1.3):
            f.rail(at(0, z), at(1.2, z), 0.03, IRON)
        for i in range(9):
            t = 0.15 * i
            f.rail(at(t, 0.84), at(t, crest(t)), 0.032 if i in (0, 8) else 0.018, IRON)
            if i < 8:
                f.rail(at(t, crest(t)), at(t + 0.15, crest(t + 0.15)), 0.028, IRON)
        for t, z, rad, turn in (
            (0.3, 1.09, 0.17, 1),
            (0.88, 1.09, 0.17, -1),
            (0.36, 1.58, 0.19, -1),
            (0.86, 1.62, 0.2, 1),
            (0.95, 2.28, 0.13, -1),
        ):
            pts = [
                at(t + turn * rad * (1 - 0.085 * i) * cos(i * 0.9), z + rad * (1 - 0.085 * i) * sin(i * 0.9))
                for i in range(11)
            ]
            for a, b in zip(pts, pts[1:]):
                f.rail(a, b, 0.017, IRON)


def _tunnel(f, r):
    def arch(u):
        v = 6.204 * u
        if v < 1.06:
            return -1.3, 0.78 + v
        if v > 5.144:
            return 1.3, 0.78 + 6.204 - v
        a = (v - 1.06) / 1.3
        return -1.3 * cos(a), 1.84 + 1.3 * sin(a)

    for s in (-1, 1):
        for i in range(16):
            x = s * (2.1 + 1.46 * i)
            pts = [(x, -16.1 + y, z) for y, z in (arch(j / 14) for j in range(15))]
            for a, b in zip(pts, pts[1:]):
                f.rail(a, b, 0.05, OAK)
        for u in (0.17, 0.3, 0.42, 0.5, 0.58, 0.7, 0.83):
            y, z = arch(u)
            f.rail((s * 2.1, y - 16.1, z), (s * 24, y - 16.1, z), 0.026, OAK)
        for _ in range(4700):
            x, (y, z) = r.uniform(2.05, 24.05), arch(r.random())
            bay = ((x - 2.1) / 1.46) % 1
            if y > 0.8 and 0.12 < bay < 0.88 and z < 1.45 + 0.8 * sin(pi * bay):
                continue  # arched windows towards the pond
            p = (s * x, y - 16.1 + r.uniform(-0.09, 0.09), z + r.uniform(-0.04, 0.1))
            tip = _ray(p, r.random() * tau, r.uniform(-0.9, 0.5), r.uniform(0.2, 0.33))
            _petal(f, p, tip, r.uniform(0.07, 0.11), r.choice((LEAF, LEAF2)))


def sunken(f):
    r = Random(1908)
    _course(f, 15.8, 4.9, 0.54, 0.09, 0.36)
    _course(f, 16.36, 5.46, 0.71, 0.11, 0.162)
    _course(f, 17.08, 6.18, 0.71, 0.11, 0.162)
    _band(
        f,
        [
            (16.3, 5.4, 0.125, 0),
            (17.77, 6.87, 0.125, GRAVEL),
            (17.8, 6.9, 0.147, GRAVEL),
            (24.32, 7.52, 0.147, GRAVEL),
        ],
        0,
    )
    section = [(24.3, 7.5, 0.1, TRIM)]
    for x, y, z in ((24.3, 7.5, 0.48), (27.5, 11.4, 0.84)):
        section += [
            (x, y, z - 0.12, TRIM if z < 0.5 else LAWN),
            (x - 0.06, y - 0.06, z - 0.1, TRIM),
            (x - 0.06, y - 0.06, z - 0.02, TRIM),
            (x - 0.04, y - 0.04, z, TRIM),
            (x + 0.34, y + 0.34, z, TRIM),
            (x + 0.38, y + 0.38, z - 0.1, TRIM),
        ]
        if z < 0.5:
            section += [(25.9, 9.4, 0.39, SOIL), (26.1, 9.6, 0.43, SOIL), (27.5, 11.4, 0.44, LAWN)]
    section += [
        (29.1, 13.7, 0.76, SOIL),
        (29.4, 14.0, 0.78, SOIL),
        (30.9, 17.8, 0.78, GRAVEL),
        (31.5, 18.4, 0.76, SOIL),
        (31.95, 18.75, 0.08, LAWN),
    ]
    _band(f, section, GAP)
    for k in range(4):
        dims = (7.5, 11.4, 14.0, 17.65) if k % 2 else (24.3, 27.5, 29.4, 30.9)
        _axis(f.child(0, 0, k * pi / 2), r, *dims)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for x, y, w, z0, z1 in (
                (26.02, 9.52, 0.28, 0.37, 0.68),
                (29.25, 13.85, 0.3, 0.72, 1.1),
                (31.2, 18.1, 0.56, 0.7, 1.72),
            ):
                _hedge(f, r, (sx * 1.8, sy * y), (sx * x, sy * y), w, z0, z1)
                _hedge(f, r, (sx * x, sy * y), (sx * x, sy * 1.8), w, z0, z1)
            for i, (x, y) in enumerate(((4.6, 10.5), (9.8, 10.5), (15, 10.5), (20.2, 10.5), (26.8, 5.2))):
                cone = [(0.43, 0.4), (0.55, 0.47), (0.85, 0.36), (1.2, 0.2), (1.5, 0.05)]
                dome = [(0.43, 0.3), (0.56, 0.46), (0.75, 0.48), (0.95, 0.33), (1.04, 0.06)]
                f.lathe(sx * x, sy * y, dome if i % 2 else cone, BOX, 14)
            x, y = sx * 20.8, sy * 5.8
            f.lathe(x, y, [(0.14, 0.3), (0.2, 0.33), (0.24, 0.29), (0.6, 0.38), (0.66, 0.43)], LEAD, 18)
            f.ball(x, y, 0.88, 0.32, 0.32, 0.34, BOX, 14, 8)
            for i in range(7):
                a = i * tau / 7
                _plant(f, r, x + 0.3 * cos(a), y + 0.3 * sin(a), 0.62, 0.3, 5, (WHITE, PINK)[i % 2])
    # Mirrored colour drifts, with loose individual plants and taller growth behind.
    drifts = (
        (0, WHITE),
        (3, MAUVE),
        (4, PINK),
        (5, WHITE),
        (0, BLUE),
        (1, PINK),
        (2, MAUVE),
        (1, WHITE),
        (3, BLUE),
    )
    for n, x0, y0, x1, y1, z, tall in (
        (640, 24.82, 8.02, 25.76, 9.26, 0.375, 0.38),
        (1060, 28.02, 11.92, 28.96, 13.56, 0.745, 0.5),
    ):
        for i in range(n):
            t = r.random()
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            s = (i // 4 + r.random()) / (n // 4) * (x + y - 3.9)
            x, y = (1.95 + s, y) if s < x - 1.95 else (x, y - (s - x + 1.95))
            wave = x * 0.43 - y * 0.31 + 0.55 * sin(x * 1.3 + t * 2) + r.uniform(-0.22, 0.22)
            kind, m = drifts[int(wave + 20) % len(drifts)]
            h = (tall + 0.24 * t) * r.uniform(0.8, 1.15)
            _plant(f, r, x * (1 if i & 1 else -1), y * (1 if i & 2 else -1), z, h, kind, m)
    for x, height in ((-10.5, 1.75), (0, 2.45), (10.5, 1.95)):
        _fountain(f, r, x, height)
    _tunnel(f, r)
