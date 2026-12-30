# Design contribution, Claude Opus 5.6
"""Old fire station, 139-141 Tooley Street (NHLE 1385970): street front, roof and stacks.
The street runs across local y with the rear range toward positive x."""

import math
from mesh import tri
from wren import ASH, TRIM, SHADE, BRICK, LEAD, GILT, IRON
from lettering import letters

BLACK, CLARET, DARK, SHINE, WARM = 228, 223, 201, 179, 231
ROOF = 236
P = -0.45  # face of the projecting bays
BANDS = [
    (1.45, BLACK),
    (1.72, BRICK),
    (1.94, BLACK),
    (2.4, BRICK),
    (2.54, BLACK),
    (3.05, BRICK),
    (3.13, BLACK),
    (99, BRICK),
]
PROFILE = [(-0.35, 13.62), (4.9, 18.4), (10.3, 14.4), (15.8, 17.6), (21.2, 13.6)]
PITCH = (18.4 - 13.62) / 5.25
# centre, half width, foot, eaves and peak of everything that breaks the front slope
CUTS = [
    (6.3, 2.25, 13.6, 13.6, 18.15),
    (2, 0.95, 14.26, 15.75, 16.9),
    (-2, 0.95, 14.26, 15.75, 16.9),
    (-6.3, 1.45, 13.6, 15.1, 17.45),
]


def _roofx(z):
    return -0.35 + (z - 13.62) / PITCH


def _t(f, a, b, c, m):
    tri(f.p(*a), f.p(*b), f.p(*c), m, f.key)


def _box(f, x0, x1, y0, y1, z0, z1, m):
    f.block((x0 + x1) / 2, (y0 + y1) / 2, z0, abs(x1 - x0), abs(y1 - y0), z1 - z0, m)


def _q(f, x, a, b, c, d, m):
    f.face((x, *a), (x, *b), (x, *c), (x, *d), m)


def _side(f, s, y, xa, xb, z0, ta, tb, m):
    q = [(xb, y, z0), (xa, y, z0), (xa, y, ta), (xb, y, tb)]
    f.face(*(q if s > 0 else q[::-1]), m)


def _ext(f, x0, x1, p, m, back=False):
    """Extrude a convex (y, z) polygon from its street face x0 back to x1."""
    p = list(p)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) > 0:
        p.reverse()
    for i in range(1, len(p) - 1):
        _t(f, (x0, *p[0]), (x0, *p[i]), (x0, *p[i + 1]), m)
        if back:
            _t(f, (x1, *p[0]), (x1, *p[i + 1]), (x1, *p[i]), m)
    for a, b in zip(p, p[1:] + p[:1]):
        f.face((x0, *b), (x0, *a), (x1, *a), (x1, *b), m)


def _arc(yc, w, zs, rise, n=7, off=0):
    h = w / 2
    if rise <= 0:
        return [(yc + (h + off * 0.3) * (1 - 2 * i / n), zs + off) for i in range(n + 1)]
    r = (h * h + rise * rise) / (2 * rise)
    a = math.asin(h / r)
    return [
        (yc + (r + off) * math.sin(a - 2 * a * i / n), zs + rise - r + (r + off) * math.cos(a - 2 * a * i / n))
        for i in range(n + 1)
    ]


def _point(yc, h, zs, n=9, off=0):
    r = 2 * h + off
    e = math.acos(h / r)
    left = [(yc - h + r * math.cos(e * i / n), zs + r * math.sin(e * i / n)) for i in range(n + 1)]
    return left + [(2 * yc - y, z) for y, z in left[-2::-1]]


def _ring(f, x0, x1, inner, outer, ms):
    for i in range(len(inner) - 1):
        _ext(f, x0, x1, [inner[i], inner[i + 1], outer[i + 1], outer[i]], ms[i % len(ms)])


def _split(a, b, m):
    if not isinstance(m, list):
        return [(a, b, m)]
    out = []
    for top, mat in m:
        if top > a and a < b:
            out.append((a, min(top, b), mat))
            a = min(top, b)
    return out


def _wall(f, x, y0, y1, z0, top, holes, m):
    """Wall plane from y0 (left) to y1 with real openings; top may be a gable function."""
    t = top if callable(top) else (lambda y: top)

    def strip(a, b):
        if a - b < 0.001:
            return
        if callable(top):
            c = (a + b) / 2
            for u, v in ((a, c), (c, b)):
                _q(f, x, (u, z0), (v, z0), (v, t(v)), (u, t(u)), m)
        else:
            for lo, hi, mat in _split(z0, top, m):
                _q(f, x, (a, lo), (b, lo), (b, hi), (a, hi), mat)

    y = y0
    for pts, sill in holes:
        strip(y, pts[0][0])
        y = pts[-1][0]
        if sill > z0 + 0.001:
            for lo, hi, mat in _split(z0, sill, m):
                _q(f, x, (pts[0][0], lo), (y, lo), (y, hi), (pts[0][0], hi), mat)
        for a, b in zip(pts, pts[1:]):
            _q(f, x, a, b, (b[0], t(b[0])), (a[0], t(a[0])), BRICK if isinstance(m, list) else m)
    strip(y, y1)


def _recess(f, x, d, pts, sill, m, glass=None):
    loop = [(pts[0][0], sill)] + pts + [(pts[-1][0], sill)]
    for a, b in zip(loop, loop[1:]):
        f.face((x + d, *a), (x + d, *b), (x, *b), (x, *a), m)
    if glass is not None:
        for a, b in zip(pts, pts[1:]):
            _q(f, x + d, (a[0], sill), (b[0], sill), b, a, glass)


def _win(f, x, yc, w, z0, zs, rise, glass=DARK, ring=0.26, d=0.24, jamb=BRICK):
    pts, g, h = _arc(yc, w, zs, rise), x + d, w / 2
    _recess(f, x, d, pts, z0, jamb, glass)
    for s in (-1, 1):
        _box(f, g - 0.1, g, yc + s * h, yc + s * (h - 0.07), z0, zs, ASH)
    mid = (z0 + zs + rise) / 2
    _box(f, g - 0.09, g, yc - h, yc + h, z0, z0 + 0.09, ASH)
    _box(f, g - 0.12, g, yc - h, yc + h, mid - 0.035, mid + 0.035, ASH)
    _box(f, g - 0.05, g, yc - 0.016, yc + 0.016, z0, zs + rise - 0.03, ASH)
    _ring(f, g - 0.11, g, _arc(yc, w, zs, rise, 7, -0.07), pts, [ASH])
    _box(f, x - 0.12, g, yc - h - 0.08, yc + h + 0.08, z0 - 0.13, z0, TRIM)
    outer = _arc(yc, w, zs, rise, 7, ring)
    _ring(f, x - 0.05, x, pts, outer, [TRIM, BRICK, BRICK, TRIM, BRICK, BRICK, TRIM])
    if ring > 0.2:
        _ring(f, x - 0.1, x, outer, _arc(yc, w, zs, rise, 7, ring + 0.07), [TRIM])
    return pts, z0


def _shaft(f, x, y, z0, z1, r, m=TRIM):
    f.lathe(
        x,
        y,
        [
            (z0, r * 1.7),
            (z0 + 0.1, r * 1.7),
            (z0 + 0.16, r),
            (z1 - 0.34, r),
            (z1 - 0.3, r * 1.35),
            (z1 - 0.26, r),
            (z1 - 0.12, r * 1.75),
            (z1 - 0.08, r * 1.8),
        ],
        m,
        10,
    )
    _box(f, x - r * 1.9, x + r * 1.9, y - r * 1.9, y + r * 1.9, z1 - 0.08, z1, m)


def _pair(f, x, yc, g, w, z0, zs, rise, glass=(DARK, SHINE), **k):
    holes = [_win(f, x, yc + s * g, w, z0, zs, rise, glass[s < 0], **k) for s in (1, -1)]
    _shaft(f, x - 0.02, yc, z0, zs, min(0.085, (g - w / 2) * 0.45))
    return holes


def _flower(f, x, y, z, r, m, n=4):
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        _ext(
            f,
            x - 0.05,
            x,
            [(y, z)]
            + [
                (y + q * r * math.cos(a + e), z + q * r * math.sin(a + e))
                for q, e in ((0.6, -0.42), (1, 0), (0.6, 0.42))
            ],
            m,
        )
    f.ball(x - 0.04, y, z, r * 0.22, r * 0.22, r * 0.22, m, 6, 4)


def _roundel(f, x, y, z, r, m=TRIM, leaf=BRICK, n=6):
    c = [
        [(y + q * r * math.cos(math.tau * i / 16), z + q * r * math.sin(math.tau * i / 16)) for i in range(17)]
        for q in (0.78, 1)
    ]
    _ext(f, x - 0.02, x, c[0][:-1], CLARET)
    _ring(f, x - 0.09, x, c[0], c[1], [m])
    _flower(f, x - 0.02, y, z, r * 0.72, leaf, n)


def _frieze(f, x, y0, y1, z0, z1):
    _box(f, x - 0.025, x + 0.02, y0, y1, z0, z1, CLARET)
    n = max(1, round((y0 - y1) / ((z1 - z0) * 1.15)))
    for i in range(n):
        _flower(f, x - 0.025, y0 + (y1 - y0) * (i + 0.5) / n, (z0 + z1) / 2, (z1 - z0) * 0.54, BRICK)


def _band(f, z0, z1, p, m, ground=False, left=True):
    if left:
        _box(f, P - p, 0, 8.56, 4.05 - p, z0, z1, m)
    _box(f, -p, 0.05, 4.05, -4.05 if ground else -8.56, z0, z1, m)
    if ground:
        _box(f, P - p, 0, -4.05 + p, -8.56, z0, z1, m)


def _slope(f, a, b, c, d, n, m=ROOF):
    """Lapped tile courses; a-b is the lower edge and d-c the upper."""
    mix = lambda u, v, t, up=0: (
        u[0] + (v[0] - u[0]) * t,
        u[1] + (v[1] - u[1]) * t,
        u[2] + (v[2] - u[2]) * t + up,
    )
    for i in range(n):
        lo, hi = i / n, (i + 1) / n
        al, bl = mix(a, d, lo, 0.04), mix(b, c, lo, 0.04)
        f.face(mix(a, d, lo), mix(b, c, lo), bl, al, m)
        f.face(al, bl, mix(b, c, hi), mix(a, d, hi), m)


def _cross(f, xf, xr, yc, h, zb, zp, n):
    """Dormer or gable roof run back to the main slope; xr > xf gives a hipped front."""
    xb, xt = max(xf + 0.01, _roofx(zb)), _roofx(zp)
    tf, tb = (xr, yc, zp), (xt, yc, zp)
    for s in (1, -1):
        bf, bb = (xf, yc + s * h, zb), (xb, yc + s * h, zb)
        _slope(f, *((bb, bf, tf, tb) if s > 0 else (bf, bb, tb, tf)), n)
        f.rail((bb[0], bb[1], zb + 0.03), (xt, yc, zp + 0.02), 0.07, LEAD)
        if xr > xf:
            f.rail((xf, yc + s * h, zb + 0.04), (xr, yc, zp + 0.04), 0.09, BRICK)
    if xr > xf:
        _slope(f, (xf, yc + h, zb), (xf, yc - h, zb), tf, tf, n)
    f.rail((xr, yc, zp + 0.05), (xt, yc, zp + 0.05), 0.13, BRICK)


def _coping(f, x0, x1, yc, h, zb, zp):
    for s in (1, -1):
        e = yc + s * h
        _ext(f, x0, x1, [(e, zb), (yc, zp), (yc, zp + 0.28), (e, zb + 0.28)], TRIM, True)
        _box(f, x0 - 0.04, x1, e, e - s * 0.34, zb - 0.3, zb + 0.32, TRIM)
        _flower(f, x0 - 0.04, e - s * 0.17, zb, 0.15, TRIM)
    x = (x0 + x1) / 2
    f.lathe(
        x,
        yc,
        [
            (zp + 0.15, 0.16),
            (zp + 0.35, 0.16),
            (zp + 0.42, 0.07),
            (zp + 0.62, 0.06),
            (zp + 0.7, 0.17),
            (zp + 0.78, 0.06),
            (zp + 0.95, 0.1),
            (zp + 1.15, 0.01),
        ],
        TRIM,
        8,
    )


def _cheeks(f, x, yc, h, z0, z1, m):
    for s in (1, -1):
        a, b, c = [(u, yc + s * h, v) for u, v in ((x, z0), (x, z1), (_roofx(z1), z1))]
        _t(f, *((a, b, c) if s > 0 else (a, c, b)), m)


def _doors(f, yc):
    w, zs, rise, g = 3.35, 3.45, 0.42, 0.42
    pts = _arc(yc, w, zs, rise, 13)
    _recess(f, 0, g, pts, 0.13, BRICK, DARK)
    _ring(f, g - 0.12, g, _arc(yc, w, zs, rise, 13, -0.1), pts, [CLARET])
    _box(f, g - 0.16, g, yc - w / 2, yc + w / 2, 2.95, 3.1, CLARET)
    for k in range(-3, 4):
        dy = k * 0.42
        _box(f, g - 0.07, g, yc + dy - 0.025, yc + dy + 0.025, 3.1, zs + rise * (1 - (dy * 2 / w) ** 2), CLARET)
    for s in (-1, 1):
        c = yc + s * 0.835
        _box(f, g - 0.05, g, c - 0.8, c + 0.8, 0.16, 1.35, CLARET)
        for e in (-1, 1):
            _box(f, g - 0.11, g, c + e * 0.82, c + e * 0.69, 0.16, 2.95, CLARET)
        for z, h in ((0.16, 0.22), (1.3, 0.17), (2.8, 0.15)):
            _box(f, g - 0.1, g, c - 0.8, c + 0.8, z, z + h, CLARET)
        for k in range(-3, 4):
            _box(f, g - 0.075, g, c + k * 0.19 - 0.018, c + k * 0.19 + 0.018, 0.38, 1.3, CLARET)
        for dy in (-0.23, 0.23):
            _box(f, g - 0.07, g, c + dy - 0.02, c + dy + 0.02, 1.47, 2.8, CLARET)
        _box(f, g - 0.07, g, c - 0.7, c + 0.7, 2.12, 2.16, CLARET)
        for z in (0.27, 1.38, 2.87):
            _box(f, g - 0.13, g, c + s * 0.8, c + s * 0.2, z - 0.03, z + 0.03, IRON)
        f.ball(g - 0.15, yc + s * 0.1, 1.4, 0.045, 0.045, 0.045, GILT, 8, 5)
        _shaft(f, -0.02, yc + s * (w / 2 + 0.12), 0.35, zs, 0.075)
    outer = _arc(yc, w, zs, rise, 13, 0.33)
    _ring(f, -0.07, 0, pts, outer, [TRIM, BRICK])
    _ring(f, -0.13, 0, outer, _arc(yc, w, zs, rise, 13, 0.38), [TRIM])
    _ext(f, -0.17, 0, [(yc + 0.13, 3.84), (yc - 0.13, 3.84), (yc - 0.2, 4.26), (yc + 0.2, 4.26)], TRIM)
    _flower(f, -0.17, yc, 4.06, 0.15, TRIM)
    return pts, 0.13


def _stack(f, x, y, top, lx=1.75, ly=0.82):
    def tier(z0, z1, g, m):
        _box(f, x - lx / 2 - g, x + lx / 2 + g, y - ly / 2 - g, y + ly / 2 + g, z0, z1, m)

    tier(16.7, top - 0.1, 0, BRICK)
    tier(16.7, 18.75, 0.08, BRICK)
    tier(18.75, 18.87, 0.12, TRIM)
    for k in (-1, 0, 1):
        c = x + k * lx * 0.36
        _box(f, c - 0.1, c + 0.1, y - ly / 2 - 0.055, y + ly / 2 + 0.055, 18.87, top - 0.85, BRICK)
    for a, b, g, m in (
        (0.85, 0.73, 0.08, TRIM),
        (0.6, 0.46, 0.06, BRICK),
        (0.46, 0.32, 0.11, BRICK),
        (0.32, 0.18, 0.16, BRICK),
        (0.18, 0, 0.2, TRIM),
    ):
        tier(top - a, top - b, g, m)
    for k in range(4):
        f.lathe(
            x + (k - 1.5) * lx / 4.2,
            y,
            [
                (top, 0.15),
                (top + 0.1, 0.15),
                (top + 0.15, 0.11),
                (top + 0.56, 0.1),
                (top + 0.63, 0.14),
                (top + 0.7, 0.14),
                (top + 0.7, 0.02),
            ],
            BRICK,
            10,
        )


def _ground(f):
    for yc, s in ((6.3, 1), (-6.3, -1)):
        glass = (WARM, DARK, SHINE) if s > 0 else (DARK, SHINE, DARK)
        holes = [_win(f, P, yc + dy, 0.92, 1.45, 3.35, 0.2, g) for dy, g in zip((1.35, 0, -1.35), glass)]
        _wall(f, P, yc + 2.25, yc - 2.25, 0.13, 4.86, holes, BANDS)
        for dy in (-0.675, 0.675):
            _shaft(f, P - 0.02, yc + dy, 1.45, 3.35, 0.08)
        _box(f, P - 0.09, 0, yc + 2.26, yc - 2.26, 0.13, 0.4, SHADE)
        _frieze(f, P, yc + 2.0, yc - 2.0, 4.2, 4.6)
        for lo, hi, m in _split(0.13, 4.86, BANDS):
            _side(f, s, s * 8.55, P, 0.7, lo, hi, hi, m)
            _side(f, -s, s * 4.05, P, 0, lo, hi, hi, m)
    _wall(f, 0, 4.05, -4.05, 0.13, 4.86, [_doors(f, 2), _doors(f, -2)], BANDS)
    for y, h in ((3.865, 0.185), (0, 0.325), (-3.865, 0.185)):
        _box(f, -0.07, 0.05, y - h, y + h, 0.13, 0.35, SHADE)
    for y in (3.72, 0, -3.72):
        f.lathe(-0.25, y, [(0.13, 0.17), (0.5, 0.14), (0.62, 0.09), (0.67, 0.01)], SHADE, 10)
    _roundel(f, 0, 0, 3.98, 0.16, n=4)
    _box(f, -0.08, 0.02, 4.04, -4.04, 4.26, 4.86, TRIM)
    letters(f, "FIRE STATION", -0.09, 0, 4.42, 4.6, 0.3, SHADE, weight=0.07, serif=True)
    _band(f, 4.86, 5.0, 0.12, TRIM, True)
    _band(f, 5.0, 5.07, 0.18, TRIM, True)
    f.face((P - 0.15, -4.0, 5.07), (P - 0.15, -8.55, 5.07), (0, -8.55, 5.45), (0, -4.0, 5.45), TRIM)
    _t(f, (0, -4.0, 5.07), (P - 0.15, -4.0, 5.07), (0, -4.0, 5.45), TRIM)
    _t(f, (P - 0.15, -8.55, 5.07), (0, -8.55, 5.07), (0, -8.55, 5.45), TRIM)
    # wrought bracket and lantern on the pier between the engine doors
    f.rail((0, 0, 3.62), (-0.8, 0, 3.62), 0.045, IRON)
    f.limb((0, 0, 3.15), (-0.5, 0, 3.6), 0.02, 0.02, IRON)
    f.lathe(-0.78, 0, [(2.86, 0.09), (3.26, 0.17)], WARM, 6)
    f.lathe(-0.78, 0, [(3.26, 0.2), (3.4, 0.09), (3.5, 0.05), (3.62, 0.02)], IRON, 6)
    f.lathe(-0.78, 0, [(2.76, 0.01), (2.82, 0.06), (2.87, 0.11)], IRON, 6)


def _upper(f):
    first = [
        _pair(f, x, y, 0.72, 1.0, 5.75, 7.85, 0.16, g)
        for y, x, g in (
            (6.3, P, (DARK, SHINE)),
            (2, 0, (SHINE, DARK)),
            (-2, 0, (DARK, WARM)),
            (-6.3, 0, (SHINE, DARK)),
        )
    ]
    second = [
        _pair(f, 0, y, 0.72, 1.0, 9.85, 11.95, 0.16, g)
        for y, g in ((2, (DARK, SHINE)), (-2, (SHINE, DARK)), (-6.3, (DARK, SHINE)))
    ]
    _wall(f, P, 8.55, 4.05, 4.86, 9.1, first[0], BRICK)
    _wall(f, 0, 4.05, -8.55, 4.86, 9.1, sum(first[1:], []), BRICK)
    _wall(f, 0, 4.05, -8.55, 9.1, 13.6, sum(second, []), BRICK)
    _side(f, 1, 8.55, P, 0.7, 4.86, 13.6, 13.6, BRICK)
    _side(f, -1, 4.05, P, 0, 4.86, 13.6, 13.6, BRICK)
    _side(f, -1, -8.55, 0, 0.7, 4.86, 13.6, 13.6, BRICK)
    for a, b, x in (
        (8.55, 7.52, P),
        (5.08, 4.05, P),
        (4.05, 3.22, 0),
        (0.78, -0.78, 0),
        (-3.22, -5.08, 0),
        (-7.52, -8.55, 0),
    ):
        for z in (7.73, 11.83)[: 1 if x else 2]:
            _box(f, x - 0.04, x + 0.02, a, b, z, z + 0.12, TRIM)
            _box(f, x - 0.02, x + 0.02, a, b, z - 0.22, z - 0.12, BLACK)
    _band(f, 8.47, 8.55, 0.07, TRIM)
    _frieze(f, P, 8.55, 4.05, 8.55, 9.0)
    _frieze(f, 0, 4.05, -8.55, 8.55, 9.0)
    _band(f, 9.0, 9.12, 0.1, TRIM)
    _band(f, 9.12, 9.2, 0.16, TRIM)
    _roundel(f, 0, 0, 6.85, 0.42, n=8)
    _roundel(f, 0, 0, 10.9, 0.36)
    for k in range(20):  # stone quoins on the tall bay
        z, w = 5.1 + k * 0.42, (0.24, 0.38)[k % 2]
        if not 8.1 < z < 9.2:
            _box(f, P - 0.03, P + 0.2, 8.56, 8.55 - w, z, z + 0.4, TRIM)
            _box(f, P - 0.03, P + 0.2, 4.04, 4.05 + w, z, z + 0.4, TRIM)
    _band(f, 12.52, 12.6, 0.07, TRIM, left=False)  # frieze, corbels and eaves
    _frieze(f, 0, 4.05, -8.55, 12.6, 12.95)
    for k in range(30):
        y = 3.84 - k * 0.42
        _box(f, -0.14, 0.02, y - 0.08, y + 0.08, 13.0, 13.42, TRIM)
        _box(f, -0.27, 0.02, y - 0.08, y + 0.08, 13.2, 13.42, TRIM)
    _band(f, 13.42, 13.6, 0.32, TRIM, left=False)
    f.rail((-0.4, 4.0, 13.6), (-0.4, -8.5, 13.6), 0.11, IRON)
    for y, z in ((3.95, 0.2), (-4.25, 5.4)):
        f.limb((-0.2, y, 13.2), (-0.2, y, z), 0.045, 0.045, IRON)
        f.lathe(-0.2, y, [(12.95, 0.05), (13.15, 0.13), (13.35, 0.13)], IRON, 8)


def _great_gable(f):
    yc, top = 6.3, lambda y: 18.2 - 4.6 * abs(y - 6.3) / 2.25
    arch, x = _point(yc, 1.75, 12.4), -0.12
    _wall(f, P, 8.55, 4.05, 9.1, top, [(arch, 9.5)], BRICK)
    _recess(f, P, x - P, arch, 9.5, BRICK)
    _box(f, P - 0.14, x, yc + 1.85, yc - 1.85, 9.37, 9.5, TRIM)
    _wall(f, x, yc + 1.75, yc - 1.75, 9.5, 12.9, _pair(f, x, yc, 0.72, 1.0, 9.85, 12.2, 0, (SHINE, DARK)), BRICK)
    _wall(
        f,
        x,
        yc + 1.75,
        yc - 1.75,
        12.9,
        lambda y: top(y) - 0.25,
        _pair(f, x, yc, 0.42, 0.62, 13.42, 14.4, 0, (DARK, SHINE), ring=0.16),
        BRICK,
    )
    _frieze(f, x, yc + 1.55, yc - 1.55, 12.72, 13.12)
    _roundel(f, x, yc, 14.84, 0.23, n=3)
    outer = _point(yc, 1.75, 12.4, 9, 0.31)
    _ring(f, P - 0.06, P, arch, outer, [TRIM, BRICK] * 4 + [TRIM, TRIM] + [BRICK, TRIM] * 4)
    _ring(f, P - 0.15, P, outer, _point(yc, 1.75, 12.4, 9, 0.4), [TRIM])
    for s in (-1, 1):
        _shaft(f, P + 0.13, yc + s * 1.64, 9.5, 12.4, 0.085)
        f.ball(P - 0.1, yc + s * 2.1, 12.36, 0.09, 0.09, 0.09, TRIM, 8, 5)
    _roundel(f, P, yc, 16.5, 0.3)
    _coping(f, P - 0.12, -0.08, yc, 2.25, 13.6, 18.2)
    _cross(f, -0.15, -0.15, yc, 2.25, 13.6, 18.15, 22)


def _dormers(f):
    yc = -6.3
    holes = _pair(f, 0, yc, 0.56, 0.82, 14.05, 15.0, 0.13, (DARK, SHINE), ring=0.21)
    _wall(f, 0, yc + 1.45, yc - 1.45, 13.6, lambda y: 17.5 - 2.4 * abs(y - yc) / 1.45, holes, BRICK)
    _cheeks(f, 0, yc, 1.45, 13.6, 15.1, BRICK)
    _roundel(f, 0, yc, 16.05, 0.29)
    _coping(f, -0.12, 0.25, yc, 1.45, 15.1, 17.5)
    _cross(f, 0.15, 0.15, yc, 1.45, 15.1, 17.45, 12)
    for yc in (2, -2):
        holes = _pair(f, 0.35, yc, 0.4, 0.62, 14.52, 15.42, 0.1, (SHINE, DARK), ring=0.12, d=0.15, jamb=TRIM)
        _wall(f, 0.35, yc + 0.95, yc - 0.95, 14.2, 15.75, holes, TRIM)
        _cheeks(f, 0.35, yc, 0.95, 14.2, 15.75, LEAD)
        _box(f, 0.2, 0.4, yc + 1.05, yc - 1.05, 15.66, 15.76, TRIM)
        _cross(f, 0.18, 1.1, yc, 1.07, 15.76, 16.9, 7)
        f.lathe(1.1, yc, [(16.9, 0.1), (17.05, 0.05), (17.15, 0.1), (17.25, 0.03), (17.6, 0.01)], IRON, 8)


def _roof(f):
    n = 24
    for i in range(n):  # front slope, trimmed round the dormers
        za, zb = (13.62 + 4.78 * k / n for k in (i, i + 1))
        spans, y = [], 8.55
        for yc, h, foot, eave, peak in CUTS:
            w = h if zb <= eave else h * (peak - zb) / (peak - eave) - 0.06
            if za >= foot - 0.02 and w > 0:
                spans.append((y, yc + w))
                y = yc - w
        for a, b in spans + [(y, -8.55)]:
            if a - b > 0.01:
                xa, xb = _roofx(za), _roofx(zb)
                _slope(f, (xa, a, za), (xa, b, za), (xb, b, zb), (xb, a, zb), 1)
    for (xa, za), (xb, zb) in zip(PROFILE[1:], PROFILE[2:]):
        lo, hi = ((xa, za), (xb, zb)) if za < zb else ((xb, zb), (xa, za))
        s = 1 if lo[0] < hi[0] else -1
        _slope(
            f,
            (lo[0], s * 8.55, lo[1]),
            (lo[0], -s * 8.55, lo[1]),
            (hi[0], -s * 8.55, hi[1]),
            (hi[0], s * 8.55, hi[1]),
            22,
        )
    ends = [(0, 13.62 + 0.35 * PITCH)] + PROFILE[1:]
    for s in (1, -1):
        for (xa, za), (xb, zb) in zip(ends, ends[1:]):
            _side(f, s, s * 8.55, xa, xb, 13.6, za, zb, BRICK)
            f.rail((xa, s * 8.43, za + 0.08), (xb, s * 8.43, zb + 0.08), 0.22, TRIM)
    for x, z in (PROFILE[1], PROFILE[3]):
        f.rail((x, 8.4, z + 0.05), (x, -8.4, z + 0.05), 0.17, BRICK)
        for k in range(36):
            y = 8.2 - k * 0.4685
            _ext(f, x - 0.03, x + 0.03, [(y + 0.15, z + 0.1), (y - 0.15, z + 0.1), (y, z + 0.3)], BRICK, True)
    f.rail((10.3, 8.4, 14.43), (10.3, -8.4, 14.43), 0.2, LEAD)
    f.rail((21.2, 8.5, 13.6), (21.2, -8.5, 13.6), 0.12, IRON)
    for x, y, top in ((5.3, 7.9, 21.5), (5.3, 0, 21.2), (5.3, -7.9, 21.5)):
        _stack(f, x, y, top)


def draw(f):
    _ground(f)
    _upper(f)
    _great_gable(f)
    _dormers(f)
    _roof(f)
