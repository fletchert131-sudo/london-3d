# Design contribution, Claude Opus 5.6
"""Carved stone for the west front of St Paul's, after Bird and Gibbons.

Conversion of St Paul: Paul and his horse beneath the light, with mounted and
foot soldiers either side. The secondary poses and the position of Damascus are
interpreted, not surveyed. Carvings are bedded into the masonry or stand proud
of it, so no carved face is meant to share a plane with a wall.
"""

from math import cos, exp, hypot, pi, sin, sqrt, tau

from mesh import shell
from wren import MARBLE, SHADE, TRIM

FACE = -0.433  # tympanum plane
BASE = 31.0  # top of the ledge in front of it
_count = [0]


# Vectors and surfaces


def add(a, b, k=1.0):
    return tuple(p + k * q for p, q in zip(a, b))


def mix(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    size = sqrt(dot(a, a)) or 1.0
    return tuple(p / size for p in a)


def bell(v, w):
    return exp(-((v / w) ** 2))


def chip(i, k=0):
    """Repeatable irregularity from -1 to 1."""
    return 2 * ((sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1) - 1


def skin(f, rows, m):
    """Join closed sections, wound outwards whichever way the form was posed."""
    k = len(rows) // 2
    row = rows[k]
    area = (0, 0, 0)
    for a, b in zip(row[1:], row[2:]):
        area = add(area, cross(add(a, row[0], -1), add(b, row[0], -1)))
    after, before = rows[min(k + 1, len(rows) - 1)], rows[k - 1]
    advance = tuple(sum(p[j] for p in after) - sum(p[j] for p in before) for j in range(3))
    if dot(area, advance) < 0:
        rows = [r[::-1] for r in rows]
    placed = [[f.p(*p) for p in r] for r in rows]
    for a, b in zip(placed, placed[1:]):
        shell(a, b, m, f.key)
        _count[0] += 2 * len(a)


def spline(knots, sub):
    out = []
    end = len(knots) - 1
    for i in range(end):
        a, b, c, d = knots[max(i - 1, 0)], knots[i], knots[i + 1], knots[min(i + 2, end)]
        for j in range(sub):
            t = j / sub
            out.append(
                tuple(
                    0.5
                    * (
                        2 * q
                        + (r - p) * t
                        + (2 * p - 5 * q + 4 * r - s) * t * t
                        + (3 * q - p - 3 * r + s) * t**3
                    )
                    for p, q, r, s in zip(a, b, c, d)
                )
            )
    out.append(tuple(knots[-1]))
    return out


def sweep(f, knots, m=MARBLE, n=8, sub=2, folds=0, depth=0.0):
    """Round-ended form through (x, y, z, half width across, half depth)."""
    pts = spline(knots, sub)
    end = len(pts) - 1
    frames = []
    last = None
    for i, q in enumerate(pts):
        t = unit(add(pts[min(i + 1, end)][:3], pts[max(i - 1, 0)][:3], -1))
        e = add((1, 0, 0), t, -t[0])
        if dot(e, e) < 0.09:
            ref = last or (0, 0, 1)
            e = add(ref, t, -dot(ref, t))
        e = unit(e)
        if last and dot(e, last) < 0:
            e = tuple(-v for v in e)
        last = e
        frames.append((q[:3], cross(e, t), e, t, max(q[3], 0.004), max(q[4], 0.004)))

    def ring(frame, push, size, groove):
        p, w, e, t, a, b = frame
        o = add(p, t, push * min(a, b))
        row = []
        for i in range(n):
            v = tau * i / n
            k = size * (1 + groove * cos(folds * v))
            row.append(add(add(o, w, a * k * cos(v)), e, b * k * sin(v)))
        return row

    rows = [ring(frames[0], -1, 0.08, 0), ring(frames[0], -0.7, 0.7, 0)]
    for i, frame in enumerate(frames):
        rows.append(ring(frame, 0, 1, depth * (0.3 + 0.7 * i / end)))
    rows += [ring(frames[-1], 0.7, 0.7, 0), ring(frames[-1], 1, 0.08, 0)]
    skin(f, rows, m)


def ball(f, p, rx, ry, rz, m=MARBLE, n=6, rings=4):
    f.ball(*p, rx, ry, rz, m, n, rings)
    _count[0] += 2 * n * rings


def brick(f, x, y, z, l, w, h, m):
    f.block(x, y, z, l, w, h, m)
    _count[0] += 12


def leaf(f, base, way, out, length, width, m=TRIM, curl=0.22, steps=4):
    """A solid ribbed leaf, petal or feather that lifts from its bed."""
    way = unit(way)
    out = unit(add(out, way, -dot(out, way)))
    side = cross(way, out)
    rows = []
    for i in range(steps + 1):
        s = i / steps
        c = add(add(base, way, length * s), out, curl * length * sin(pi * s * 0.85))
        w = width * max(0.04, sin(pi * s**0.75))
        rows.append([add(c, side, -w), add(c, out, 0.45 * w), add(c, side, w), add(c, out, -0.3 * w)])
    skin(f, rows, m)


# Heads

LON = (0, 0.17, 0.36, 0.62, 0.95, 1.4, 2.0, 2.6, pi, -2.6, -2.0, -1.4, -0.95, -0.62, -0.36, -0.17)
LAT = (-1.55, -1.1, -0.82, -0.56, -0.42, -0.28, -0.1, 0.05, 0.16, 0.34, 0.6, 0.95, 1.3, 1.55)


def head(f, c, look, up, r, m=MARBLE, style="helm"):
    fw = unit(look)
    up = unit(add(up, fw, -dot(up, fw)))
    lf = cross(up, fw)

    def q(a, b, h):
        return add(add(add(c, fw, a * r), lf, b * r), up, h * r)

    rows = []
    for lat in LAT:
        row = []
        for th in LON:
            a = 0.86 * cos(lat) * cos(th)
            a += 0.26 * bell(th, 0.16) * bell(lat + 0.04, 0.2)
            a -= 0.13 * bell(abs(th) - 0.36, 0.16) * bell(lat - 0.12, 0.13)
            a += 0.07 * bell(lat - 0.33, 0.11) * bell(th, 0.75)
            a -= 0.07 * bell(lat + 0.42, 0.07) * bell(th, 0.35)
            a += 0.05 * bell(lat + 0.56, 0.09) * bell(th, 0.25)
            a += 0.12 * bell(lat + 0.85, 0.2) * bell(th, 0.4)
            b = 0.74 * (1 - 0.2 * max(0, -sin(lat))) * cos(lat) * sin(th)
            row.append(q(a, b, sin(lat)))
        rows.append(row)
    skin(f, rows, m)

    if style == "helm":
        rows = []
        for lat, k in [(0.3, 0.9), (0.28, 1.24), (0.4, 1.16), (0.75, 1.14), (1.1, 1.14), (1.5, 1.13)]:
            rows.append(
                [
                    q(
                        0.88 * k * cos(lat) * cos(tau * i / 14),
                        0.78 * k * cos(lat) * sin(tau * i / 14),
                        k * sin(lat),
                    )
                    for i in range(14)
                ]
            )
        skin(f, rows, m)
        for s in (-1, 1):
            leaf(
                f,
                q(0.28, 0.74 * s, 0.36),
                add(tuple(-v for v in up), fw, 0.25),
                tuple(s * v for v in lf),
                1.05 * r,
                0.25 * r,
                m,
                0.06,
            )
        crest = []
        for i in range(6):
            v = 0.55 + 2.7 * i / 5
            crest.append((*q(1.12 * cos(v), 0, 1.27 * sin(v)), 0.2 * r, 0.14 * r))
        sweep(f, crest, m, 6, 2)
        return

    for i in range(12):
        lat = 0.3 + 1.1 * ((i * 0.618) % 1)
        th = i * 2.39996
        if cos(th) > 0.35 and lat < 0.8:
            lat = 0.8
        p = q(0.9 * cos(lat) * cos(th), 0.79 * cos(lat) * sin(th), 1.02 * sin(lat))
        k = r * (0.27 + 0.035 * chip(i))
        ball(f, p, k, k, k, m, 5, 3)
    if style == "beard":
        for i in range(7):
            b = (i - 3) / 3
            way = add(add(tuple(-v for v in up), fw, 0.3), lf, 0.32 * b)
            leaf(
                f,
                q(0.68 - 0.3 * b * b, 0.5 * b, -0.5 + 0.18 * b * b),
                way,
                fw,
                r * (0.85 - 0.22 * abs(b)),
                0.18 * r,
                m,
                0.14,
                3,
            )


# Relief space


class Clay:
    """Posing space: u to the viewer's right, v up, d out from the tympanum."""

    def __init__(self, f, u, v, d, s=1.0, flip=1):
        self.f, self.u, self.v, self.d, self.s, self.flip = f, u, v, d, s, flip

    def p(self, u, v, d=0.0):
        s = self.s
        return FACE - self.d - d * s, -(self.u + self.flip * u * s), BASE + self.v + v * s

    def way(self, u, v, d=0.0):
        return -d, -self.flip * u, v

    def tube(self, knots, m=MARBLE, n=8, sub=2, folds=0, depth=0.0):
        s = self.s
        sweep(self.f, [(*self.p(*q), a * s, b * s) for q, a, b in knots], m, n, sub, folds, depth)

    def blob(self, q, ru, rv, rd, m=MARBLE, n=6, rings=4):
        s = self.s
        ball(self.f, self.p(*q), rd * s, ru * s, rv * s, m, n, rings)

    def leaf(self, q, way, out, length, width, m=MARBLE, curl=0.15, steps=4):
        s = self.s
        leaf(self.f, self.p(*q), self.way(*way), self.way(*out), length * s, width * s, m, curl, steps)


def cloth(c, lines, folds=4, amp=0.04, m=MARBLE, sub=3, thin=0.011):
    """Heavy cloth: rounded ridges, narrow dark valleys and a closed hem."""
    rows = spline([(*a, *b) for a, b in lines], sub)
    cols = folds * 5
    end = len(rows) - 1
    loops = []
    for r, row in enumerate(rows):
        spread = amp * (0.35 + 0.65 * r / end)
        centre = []
        for i in range(cols + 1):
            t = i / cols
            u, v, d = mix(row[:3], row[3:], t)
            wave = abs(sin(pi * folds * t + 0.5 * sin(r * 0.9))) ** 0.8
            centre.append((u, v, d + spread * wave))

        def loop(k):
            front = [c.p(u, v, d + k) for u, v, d in centre]
            back = [c.p(u, v, d - k) for u, v, d in centre]
            return front + back[::-1]

        if r == 0:
            loops.append(loop(0))
        loops.append(loop(thin))
        if r == end:
            loops.append(loop(0))
    skin(c.f, loops, m)


def hand(c, elbow, wrist, fingers):
    way = unit(add(wrist, elbow, -1))
    size = hypot(way[0], way[1])
    across = (-way[1] / size, way[0] / size, 0) if size > 0.2 else (1, 0, 0)
    c.tube(
        [
            (wrist, 0.018, 0.015),
            (add(wrist, way, 0.03), 0.027, 0.015),
            (add(wrist, way, 0.052), 0.023, 0.012),
        ],
        n=6,
        sub=1,
    )
    thumb = add(add(wrist, way, 0.018), across, 0.018)
    c.tube(
        [
            (thumb, 0.009, 0.009),
            (add(add(thumb, way, 0.018), across, 0.017), 0.009, 0.009),
            (add(add(thumb, way, 0.04), across, 0.021), 0.006, 0.006),
        ],
        n=4,
        sub=1,
    )
    if fingers:
        for j in (-1, 0, 1):
            root = add(add(wrist, way, 0.05), across, 0.016 * j)
            c.tube(
                [
                    (root, 0.009, 0.009),
                    (add(add(root, way, 0.026), across, 0.007 * j), 0.008, 0.008),
                    (add(add(root, way, 0.049), (across[0] * j, across[1] * j, 0.9), 0.009), 0.005, 0.005),
                ],
                n=4,
                sub=1,
            )


def person(
    c,
    pelvis,
    chest,
    skull,
    look,
    arms,
    legs,
    yoke=(0.112, 0, 0.015),
    seat=(0.055, 0, 0),
    style="helm",
    armour=True,
    skirt="cone",
    cloak=None,
    fingers=False,
):
    """A jointed figure in units of its own height.

    arms: (elbow, wrist) pairs. legs: (knee, ankle, toe vector), or None if hidden.
    """
    axis = add(chest, pelvis, -1)
    wide = 0.62 + 0.38 * min(1, hypot(yoke[0], yoke[1]) / 0.11)
    c.tube(
        [
            (add(pelvis, axis, -0.1), 0.075 * wide, 0.062),
            (add(pelvis, axis, 0.05), 0.09 * wide, 0.07),
            (add(pelvis, axis, 0.42), 0.073 * wide, 0.06),
            (add(pelvis, axis, 0.75), 0.104 * wide, 0.077),
            (add(pelvis, axis, 0.97), 0.098 * wide, 0.06),
            (mix(chest, skull, 0.35), 0.044, 0.042),
            (skull, 0.033, 0.033),
        ],
        n=10,
    )
    if armour:
        for s in (-1, 1):
            q = add(add(add(pelvis, axis, 0.78), yoke, 0.42 * s), (0, 0, 0.055))
            c.blob(q, 0.046, 0.036, 0.034)
        c.tube(
            [
                (add(pelvis, axis, 0.2), 0.092 * wide, 0.078),
                (add(pelvis, axis, 0.29), 0.088 * wide, 0.076),
            ],
            n=10,
            sub=1,
        )
        for k in range(6):
            t = (k - 2.5) / 2.5
            a = add(add(add(pelvis, axis, 0.16), yoke, 0.7 * t), (0, 0, 0.078 * sqrt(1 - 0.55 * t * t)))
            b = add(add(add(a, axis, -0.42), yoke, 0.14 * t), (0, 0, 0.024))
            c.tube([(a, 0.014, 0.009), (b, 0.018, 0.011)], n=4, sub=1)

    for s, arm in zip((1, -1), arms):
        if arm is None:
            continue
        elbow, wrist = arm
        shoulder = add(chest, yoke, s)
        c.tube(
            [
                (shoulder, 0.039, 0.039),
                (mix(shoulder, elbow, 0.45), 0.036, 0.036),
                (elbow, 0.027, 0.027),
                (mix(elbow, wrist, 0.35), 0.031, 0.029),
                (wrist, 0.019, 0.017),
            ]
        )
        c.tube(
            [(shoulder, 0.046, 0.046), (mix(shoulder, elbow, 0.58), 0.049, 0.049)],
            n=12,
            sub=1,
            folds=4,
            depth=0.14,
        )
        hand(c, elbow, wrist, fingers)

    thighs = []
    for s, leg in zip((1, -1), legs):
        if leg is None:
            continue
        knee, ankle, toe = leg
        hip = add(pelvis, seat, s)
        c.tube(
            [
                (hip, 0.052, 0.052),
                (mix(hip, knee, 0.4), 0.056, 0.055),
                (knee, 0.039, 0.039),
                (mix(knee, ankle, 0.35), 0.042, 0.041),
                (ankle, 0.023, 0.023),
            ]
        )
        c.tube(
            [
                (add(ankle, toe, -0.18), 0.024, 0.024),
                (add(ankle, toe, 0.5), 0.026, 0.026),
                (add(ankle, toe, 1.05), 0.017, 0.021),
            ],
            n=6,
        )
        if skirt == "thigh":
            c.tube(
                [
                    (hip, 0.066, 0.064),
                    (mix(hip, knee, 0.36), 0.07, 0.068),
                    (mix(hip, knee, 0.72), 0.071, 0.069),
                ],
                n=20,
                sub=1,
                folds=5,
                depth=0.16,
            )
        thighs.append(mix(hip, knee, 0.74))
    if skirt == "cone" and len(thighs) == 2:
        hem = mix(*thighs, 0.5)
        half = abs(thighs[0][0] - thighs[1][0]) / 2 + 0.062
        c.tube(
            [
                (add(pelvis, axis, 0.15), 0.076, 0.064),
                (mix(pelvis, hem, 0.5), 0.055 + half / 2, 0.084),
                (hem, half, 0.09),
            ],
            n=28,
            folds=7,
            depth=0.17,
        )
    if cloak:
        cloth(c, *cloak)
    head(c.f, c.p(*skull), c.way(*look), c.way(*add(skull, chest, -1)), 0.068 * c.s, MARBLE, style)


# Horses. Each leg runs top, elbow or stifle, knee or hock, fetlock, hoof.

REAR = [
    (0.11, True, [(-0.35, 0.74), (-0.2, 0.58), (-0.36, 0.36), (-0.3, 0.1), (-0.26, 0.02)]),
    (-0.06, True, [(-0.35, 0.74), (-0.25, 0.52), (-0.48, 0.34), (-0.46, 0.1), (-0.42, 0.02)]),
    (0.1, False, [(0.14, 1.1), (0.33, 1.07), (0.52, 1.12), (0.5, 0.9), (0.46, 0.82)]),
    (-0.05, False, [(0.14, 1.1), (0.32, 0.96), (0.47, 0.92), (0.4, 0.72), (0.35, 0.65)]),
]
PRANCE = [
    (0.11, True, [(-0.35, 0.76), (-0.27, 0.58), (-0.42, 0.36), (-0.36, 0.1), (-0.32, 0.02)]),
    (-0.06, True, [(-0.35, 0.76), (-0.3, 0.55), (-0.52, 0.36), (-0.5, 0.1), (-0.46, 0.02)]),
    (0.1, False, [(0.25, 0.84), (0.36, 0.68), (0.5, 0.66), (0.47, 0.46), (0.43, 0.38)]),
    (-0.05, False, [(0.25, 0.84), (0.28, 0.6), (0.33, 0.36), (0.3, 0.12), (0.32, 0.03)]),
]
CANTER = [
    (0.11, True, [(-0.35, 0.76), (-0.28, 0.56), (-0.46, 0.38), (-0.56, 0.14), (-0.53, 0.05)]),
    (-0.06, True, [(-0.35, 0.76), (-0.36, 0.55), (-0.6, 0.42), (-0.74, 0.2), (-0.72, 0.11)]),
    (0.1, False, [(0.28, 0.76), (0.4, 0.62), (0.55, 0.5), (0.64, 0.3), (0.7, 0.23)]),
    (-0.05, False, [(0.28, 0.76), (0.34, 0.58), (0.48, 0.52), (0.5, 0.32), (0.47, 0.25)]),
]


def horse(c, pitch, legs):
    """Horse facing +u, one unit at the withers. Returns the seat in u, v."""
    co, si = cos(pitch), sin(pitch)

    def r(u, v, d=0.0):
        u, v = u + 0.35, v - 0.74
        return u * co - v * si - 0.35, u * si + v * co + 0.74, d

    c.tube(
        [
            (r(-0.53, 0.84), 0.1, 0.1),
            (r(-0.38, 0.82), 0.19, 0.165),
            (r(-0.1, 0.765), 0.175, 0.17),
            (r(0.18, 0.775), 0.2, 0.17),
            (r(0.36, 0.86), 0.15, 0.12),
        ],
        n=14,
    )
    c.tube(
        [
            (r(0.22, 0.84), 0.19, 0.12),
            (r(0.4, 1.0), 0.155, 0.095),
            (r(0.53, 1.2), 0.115, 0.07),
            (r(0.585, 1.34), 0.085, 0.06),
        ],
        n=10,
    )
    c.tube(
        [
            (r(0.55, 1.37), 0.07, 0.06),
            (r(0.65, 1.31), 0.095, 0.065),
            (r(0.77, 1.17), 0.066, 0.048),
            (r(0.87, 1.04), 0.05, 0.043),
            (r(0.9, 0.99), 0.04, 0.036),
        ],
        n=10,
    )
    c.blob(r(0.635, 1.26, 0.035), 0.062, 0.062, 0.045)
    c.blob(r(0.7, 1.29, 0.054), 0.021, 0.017, 0.019)
    c.blob(r(0.885, 1.045, 0.034), 0.021, 0.018, 0.018)
    for d in (-0.035, 0.04):
        a, b = r(0.55, 1.41, d), r(0.54, 1.54, d * 1.4)
        c.leaf(a, add(b, a, -1), (0.3, 0, 1), 0.13, 0.034)
    for i in range(8):
        t = i / 7
        u, v = 0.22 + 0.32 * t, 1.02 + 0.39 * t
        swing = 0.025 * chip(i, 3)
        c.tube(
            [
                (r(u, v, 0.02), 0.028, 0.026),
                (r(u - 0.05 + swing, v - 0.045, 0.092 - 0.02 * t), 0.033, 0.024),
                (r(u - 0.035 + swing, v - 0.17, 0.125 - 0.035 * t), 0.012, 0.014),
            ],
            n=5,
        )
    for i in range(4):
        e = (i - 1.5) * 0.035
        c.tube(
            [
                (r(-0.55, 0.88, 0.02), 0.035, 0.034),
                (r(-0.68, 0.9 + e, 0.03 + 0.3 * e), 0.038, 0.036),
                (r(-0.77 + e, 0.68 + e, 0.05 + e), 0.036, 0.032),
                (r(-0.71 + 2 * e, 0.4 + 1.5 * e, 0.05 - e), 0.01, 0.012),
            ],
            n=5,
        )
    for d, hind, joints in legs:
        a, b, k, fetlock, hoof = [(u, v, d) for u, v in joints]
        a = (a[0], a[1], d * 0.55)
        top, mid = (0.14, 0.088) if hind else (0.1, 0.064)
        c.tube(
            [
                (a, top, 0.8 * top),
                (b, mid, 0.85 * mid),
                (k, 0.043, 0.04),
                (mix(k, fetlock, 0.5), 0.027, 0.027),
                (fetlock, 0.034, 0.033),
            ]
        )
        c.tube([(mix(fetlock, hoof, 0.35), 0.031, 0.031), (hoof, 0.049, 0.046)], n=8, sub=1)
    cloth(
        c,
        [
            (r(-0.2, 0.95, 0.09), r(0.12, 0.97, 0.09)),
            (r(-0.22, 0.8, 0.185), r(0.14, 0.8, 0.185)),
            (r(-0.24, 0.6, 0.19), r(0.16, 0.6, 0.19)),
        ],
        4,
        0.026,
    )
    for path in [
        [r(0.1, 0.87, 0.178), r(0.29, 0.75, 0.182), r(0.44, 0.8, 0.105)],
        [r(0.83, 1.07, 0.052), r(0.5, 1.02, 0.125), r(0.12, 1.06, 0.17)],
        [r(0.75, 1.24, 0.047), r(0.73, 1.17, 0.062), r(0.71, 1.12, 0.044)],
    ]:
        c.tube([(q, 0.013, 0.011) for q in path], n=4)
    return r(-0.02, 0.98)[:2]


def rider(c, seat, s, look, chest, skull, arms):
    u = c.u + c.flip * seat[0] * c.s
    v = c.v + seat[1] * c.s + 0.1 - 0.52 * s
    person(
        Clay(c.f, u, v, c.d, s, c.flip),
        (0, 0.52, 0),
        chest,
        skull,
        look,
        arms,
        [((0.13, 0.36, 0.15), (0.06, 0.16, 0.155), (0.1, -0.015, 0.015)), None],
        yoke=(0.1, 0, 0.045),
        seat=(0, 0, 0.065),
        skirt="thigh",
        cloak=(
            [
                ((-0.12, 0.83, 0.01), (-0.07, 0.66, 0.01)),
                ((-0.3, 0.8, 0.03), (-0.25, 0.52, 0.04)),
                ((-0.46, 0.7, 0.03), (-0.4, 0.42, 0.05)),
            ],
            4,
            0.045,
        ),
    )


# Pediment


def shield(w, u, v, d, ru, rv):
    w.blob((u, v, d), ru, rv, 0.075, MARBLE, 14, 6)
    w.tube(
        [
            ((u + ru * cos(tau * i / 12), v + rv * sin(tau * i / 12), d + 0.015), 0.032, 0.045)
            for i in range(13)
        ],
        n=4,
        sub=1,
    )
    w.blob((u, v, d + 0.07), 0.24 * ru, 0.24 * rv, 0.06)


def spear(w, u0, v0, u1, v1, d):
    w.tube([((u0, v0, d), 0.032, 0.032), ((u1, v1, d), 0.028, 0.028)], n=5, sub=1)
    w.leaf((u1, v1, d), (u1 - u0, v1 - v0, 0), (0, 0, 1), 0.3, 0.065, MARBLE, 0.02)


def glory(w):
    """Light breaking from the cloud, clipped beneath the raking dentils."""
    v0 = 4.75
    for i in range(21):
        a = (i - 10) * 0.225
        slope = 0.4847 * abs(sin(a)) - cos(a)
        reach = 2.5 if i % 2 else 3.5
        if slope > 0:
            reach = min(reach, 1.2 / slope)
        reach -= 0.12
        if reach < 0.75:
            continue
        w.tube(
            [
                ((0.45 * sin(a), v0 - 0.45 * cos(a), 0.035), 0.028, 0.05),
                ((reach * sin(a), v0 - reach * cos(a), 0.035), 0.055 + 0.022 * reach, 0.075),
            ],
            TRIM,
            4,
            1,
        )
    for i in range(15):
        a = tau * i / 15
        k = 0.24 + 0.05 * chip(i, 1)
        q = (0.72 * cos(a) * (1 + 0.12 * chip(i, 2)), v0 + 0.34 * sin(a), 0.12 + 0.07 * (i % 3))
        w.blob(q, 1.15 * k, k, 0.2, TRIM, 8, 5)
    w.blob((0, v0, 0.2), 0.42, 0.29, 0.22, TRIM, 10, 6)


def damascus(f):
    for u, h, width, domed in [
        (-5.85, 2.72, 0.52, True),
        (-6.42, 2.05, 0.7, False),
        (-7.05, 2.12, 0.42, True),
        (-7.6, 1.48, 0.72, False),
        (-8.15, 1.62, 0.36, False),
    ]:
        brick(f, FACE - 0.02, -u, BASE + 0.05, 0.17, width, h - 0.05, TRIM)
        brick(f, FACE - 0.03, -u, BASE + h - 0.06, 0.25, width + 0.11, 0.1, TRIM)
        brick(f, FACE - 0.045, -u, BASE + h - 0.62, 0.17, 0.12, 0.34, SHADE)
        if domed:
            ball(f, (FACE - 0.03, -u, BASE + h + 0.03), 0.14, 0.42 * width, 0.27, TRIM, 8, 5)
        else:
            for j in (-1, 0, 1):
                brick(f, FACE - 0.03, -u + j * 0.36 * width, BASE + h + 0.03, 0.19, 0.17 * width, 0.13, TRIM)


def ground(w):
    knots = []
    for i in range(25):
        u = i - 12
        taper = min(1, (12.9 - abs(u)) / 3)
        a = (0.2 + 0.05 * chip(i, 5)) * (0.35 + 0.65 * taper)
        knots.append(((u * 0.985, 0.02, 0.38), a, 0.28 + 0.02 * chip(i, 6)))
    w.tube(knots, TRIM, 10, 2)
    for i, u in enumerate((-10.95, -9.15, -5.9, -3.1, 1.95, 3.35, 6.2, 9.1, 10.9)):
        w.blob((u, 0.12, 0.56), 0.27 + 0.05 * chip(i), 0.15, 0.17, TRIM)


STAND_CLOAK = (
    [
        ((-0.11, 0.82, -0.03), (0.1, 0.82, -0.03)),
        ((-0.2, 0.5, -0.035), (0.12, 0.5, -0.035)),
        ((-0.27, 0.16, -0.015), (0.06, 0.2, -0.02)),
    ],
    4,
    0.045,
)
RUN_CLOAK = (
    [
        ((0.0, 0.8, -0.02), (0.03, 0.67, -0.02)),
        ((-0.2, 0.8, 0.0), (-0.16, 0.5, 0.0)),
        ((-0.4, 0.68, 0.02), (-0.34, 0.36, 0.02)),
    ],
    4,
    0.045,
)
KNEEL_CLOAK = (
    [
        ((-0.07, 0.59, -0.03), (0.1, 0.6, -0.03)),
        ((-0.22, 0.3, -0.03), (0.1, 0.3, -0.03)),
        ((-0.32, 0.02, 0.0), (0.05, 0.02, -0.02)),
    ],
    4,
    0.045,
)


def lunge(c):
    person(
        c,
        (-0.02, 0.49, 0),
        (0.06, 0.75, 0.02),
        (0.1, 0.875, 0.035),
        (0.8, 0.1, 0.55),
        [((0.28, 0.68, 0.08), (0.4, 0.74, 0.1)), ((-0.14, 0.62, 0.05), (-0.02, 0.54, 0.12))],
        [
            ((0.17, 0.31, 0.06), (0.15, 0.05, 0.03), (0.09, -0.02, 0.04)),
            ((-0.1, 0.26, 0), (-0.25, 0.07, -0.02), (0.06, -0.04, 0.05)),
        ],
        cloak=RUN_CLOAK,
    )


def kneel(c, style):
    person(
        c,
        (0, 0.3, 0),
        (0.03, 0.57, 0.01),
        (0.06, 0.69, 0.025),
        (0.7, 0.5, 0.5),
        [((0.2, 0.6, 0.07), (0.28, 0.72, 0.09)), ((-0.17, 0.46, 0.05), (-0.2, 0.32, 0.1))],
        [
            ((0.2, 0.3, 0.07), (0.18, 0.06, 0.05), (0.09, -0.02, 0.02)),
            ((0.02, 0.07, 0.06), (-0.2, 0.05, 0), (-0.06, -0.02, 0.01)),
        ],
        style=style,
        skirt="thigh",
        cloak=KNEEL_CLOAK,
    )


def recline(c, style="helm", armour=True, raised=None, cloak=None, fingers=False):
    """Thrown back on one arm, one knee drawn up and the face to the light."""
    person(
        c,
        (0.04, 0.095, 0),
        (-0.15, 0.24, 0.01),
        (-0.245, 0.385, 0.03),
        (0.42, 0.75, 0.5),
        [
            raised or ((-0.06, 0.36, 0.08), (-0.16, 0.47, 0.11)),
            ((-0.33, 0.14, 0.0), (-0.36, 0.02, 0.05)),
        ],
        [
            ((0.24, 0.27, 0.05), (0.35, 0.06, 0.05), (0.09, -0.025, 0.02)),
            ((0.27, 0.1, 0.03), (0.49, 0.05, 0.03), (0.045, 0.07, 0.03)),
        ],
        yoke=(0.055, 0.07, 0.045),
        seat=(0.012, 0.025, 0.04),
        style=style,
        armour=armour,
        skirt="thigh",
        cloak=cloak,
        fingers=fingers,
    )


def conversion(f):
    w = Clay(f, 0, 0, 0)
    glory(w)
    damascus(f)
    ground(w)

    # Paul in the foremost plane, below his rearing horse.
    horse(Clay(f, 0.1, 0.2, 0.2, 1.95), 0.66, REAR)
    recline(
        Clay(f, -0.25, 0.2, 0.6, 3.0),
        style="beard",
        armour=False,
        raised=((-0.02, 0.41, 0.06), (0.05, 0.55, 0.075)),
        cloak=(
            [
                ((-0.27, 0.32, -0.05), (-0.11, 0.3, -0.05)),
                ((-0.42, 0.14, -0.02), (0.1, 0.16, -0.04)),
                ((-0.5, 0.0, 0.03), (0.3, 0.02, 0.02)),
            ],
            6,
            0.032,
        ),
        fingers=True,
    )
    shield(w, 1.85, 0.5, 0.52, 0.36, 0.33)

    # Weapons and the standard lie behind the men.
    spear(w, -2.95, 0.3, -2.68, 4.1, 0.1)
    spear(w, -3.2, 0.3, -3.42, 3.75, 0.12)
    spear(w, 5.2, 1.2, 5.45, 2.95, 0.1)
    w.tube([((3.05, 0.2, 0.09), 0.04, 0.04), ((3.05, 4.32, 0.09), 0.035, 0.035)], n=5, sub=1)
    w.tube([((2.62, 4.08, 0.13), 0.035, 0.035), ((3.48, 4.08, 0.13), 0.035, 0.035)], n=5, sub=1)
    cloth(
        w,
        [
            ((2.68, 4.06, 0.12), (3.42, 4.06, 0.12)),
            ((2.7, 3.7, 0.13), (3.44, 3.66, 0.13)),
            ((2.64, 3.28, 0.15), (3.4, 3.22, 0.15)),
        ],
        4,
        0.09,
        thin=0.02,
    )

    # Standing guard shielding his eyes, and another lunging for the horse.
    person(
        Clay(f, -2.15, 0.2, 0.22, 2.85),
        (0, 0.52, 0),
        (-0.03, 0.8, 0),
        (-0.03, 0.925, 0.015),
        (0.7, 0.45, 0.55),
        [((0.2, 0.86, 0.05), (0.1, 0.98, 0.1)), ((-0.2, 0.68, 0.04), (-0.22, 0.52, 0.09))],
        [
            ((0.1, 0.28, 0.05), (0.09, 0.045, 0.02), (0.07, -0.02, 0.06)),
            ((-0.07, 0.28, 0), (-0.15, 0.05, -0.02), (-0.05, -0.02, 0.07)),
        ],
        cloak=STAND_CLOAK,
    )
    lunge(Clay(f, 2.4, 0.2, 0.24, 2.85, -1))

    # Two riders: one turns in with a sword, the other bolts and looks back.
    left = Clay(f, -4.35, 0.2, 0.3, 1.72)
    rider(
        left,
        horse(left, 0.21, PRANCE),
        2.7,
        (0.8, 0.45, 0.45),
        (-0.04, 0.8, 0),
        (-0.05, 0.925, 0.015),
        [((0.16, 0.92, 0.06), (0.2, 1.07, 0.08)), ((-0.17, 0.66, 0.1), (0.0, 0.58, 0.16))],
    )
    w.tube([((-4.08, 3.58, 0.54), 0.03, 0.04), ((-3.74, 3.74, 0.54), 0.03, 0.04)], n=5, sub=1)
    w.leaf((-3.92, 3.64, 0.54), (0.45, 0.75, 0), (0, 0, 1), 0.68, 0.055, MARBLE, 0.02)
    right = Clay(f, 4.5, 0.2, 0.3, 1.72)
    rider(
        right,
        horse(right, 0.07, CANTER),
        2.7,
        (-0.8, 0.35, 0.5),
        (0.02, 0.8, 0),
        (0.01, 0.925, 0.015),
        [((0.17, 0.67, 0.1), (0.2, 0.55, 0.15)), ((-0.18, 0.86, 0.06), (-0.08, 0.98, 0.11))],
    )

    # A guard runs for the city. Another catches the bolting horse's bridle.
    person(
        Clay(f, -7.0, 0.15, 0.32, 2.25, -1),
        (0, 0.5, 0),
        (0.08, 0.765, 0),
        (0.11, 0.885, 0.02),
        (-0.8, 0.35, 0.5),
        [((0.28, 0.72, 0.06), (0.36, 0.84, 0.1)), ((-0.14, 0.7, 0.03), (-0.21, 0.84, 0.08))],
        [
            ((0.17, 0.3, 0.07), (0.2, 0.06, 0.03), (0.09, -0.02, 0.03)),
            ((-0.08, 0.26, 0), (-0.27, 0.16, -0.03), (-0.03, -0.09, 0.02)),
        ],
        cloak=RUN_CLOAK,
    )
    lunge(Clay(f, 7.0, 0.15, 0.36, 2.2, -1))

    # Kneeling and fallen men step the composition down into the corners.
    for s in (-1, 1):
        kneel(Clay(f, 8.45 * s, 0.12, 0.38, 2.1, -s), "helm" if s < 0 else "hair")
        recline(Clay(f, 10.0 * s, 0.1, 0.45, 1.95, s), "hair" if s < 0 else "helm")
        shield(w, 11.52 * s, 0.21, 0.42, 0.29, 0.17)


# Garlands


def rosette(f, p, r, m=TRIM, petals=5, turn=0.0):
    for i in range(petals):
        a = turn + tau * i / petals
        leaf(f, p, (-0.38, cos(a), sin(a)), (-1, 0, 0), r, 0.44 * r, m, 0.12, 3)
    ball(f, add(p, (-0.16 * r, 0, 0)), 0.26 * r, 0.27 * r, 0.27 * r, m, 6, 3)


GRAPES = [(-0.3, 0.05), (0, 0.1), (0.3, 0.05), (-0.16, -0.22), (0.16, -0.22), (0, -0.48)]


def garland(f, x, line, girth, count, seed, m=TRIM):
    """Leaves, flowers and fruit packed on a rope bedded in the wall plane x."""
    core = []
    for i in range(count + 1):
        y, z = line(i / count)
        r = girth(i / count)
        core.append((x - 0.5 * r, y, z, 0.62 * r, 0.62 * r))
    sweep(f, core, m, 8, 1)
    for i in range(count):
        t = (i + 0.5) / count
        y, z = line(t)
        r = girth(t)
        a, b = line(t - 0.01), line(t + 0.01)
        along = unit((0, b[0] - a[0], b[1] - a[1]))
        across = (0, -along[2], along[1])
        c = (x - 0.55 * r, y, z)
        k = i + 11 * seed
        for s in (-1, 1):
            way = add(
                add((-0.32, 0, 0), across, s),
                along,
                0.35 + 0.4 * chip(k, s),
            )
            leaf(f, add(c, across, 0.3 * s * r), way, (-1, 0, 0), 1.3 * r, 0.42 * r, m)
        way = add(add((-0.6, 0, 0), along, 1), across, 0.45 * chip(k, 4))
        leaf(f, add(c, along, 0.2 * r), way, (-1, 0, 0), 1.25 * r, 0.4 * r, m)

        front = add(c, (-0.5 * r, 0, 0))
        kind = k % 4
        if kind == 0:
            rosette(f, front, 0.86 * r, m, 5, chip(k, 5))
        elif kind == 1:
            for u, v in GRAPES:
                q = add(front, (-0.12 * r * (1 - abs(u)), u * r, v * r))
                ball(f, q, 0.21 * r, 0.21 * r, 0.21 * r, m, 5, 3)
        elif kind == 2:
            for s in (-1, 1):
                q = add(add(front, across, 0.3 * s * r), along, 0.2 * s * r)
                ball(f, q, 0.38 * r, 0.37 * r, 0.42 * r, m, 7, 4)
        else:
            rosette(f, front, 0.72 * r, m, 6, chip(k, 6))
        s = 1 if k % 2 else -1
        q = add(add(add(c, across, 0.52 * s * r), along, -0.55 * r), (-0.25 * r, 0, 0))
        ball(f, q, 0.29 * r, 0.29 * r, 0.31 * r, m)


def bow(f, x, y, z, s, m=TRIM):
    for k in (-1, 1):
        loop = [(0, 0), (0.5, 0.36), (0.88, 0.12), (0.5, -0.12), (0, 0)]
        sweep(
            f,
            [(x - 0.24 * s, y + k * u * s, z + v * s, 0.065 * s, 0.17 * s) for u, v in loop],
            m,
            4,
        )
        tail = [(0, 0), (0.32, -0.38), (0.24, -0.78), (0.48, -1.15)]
        sweep(
            f,
            [(x - 0.13 * s, y + k * u * s, z + v * s, 0.1 * s, 0.05 * s) for u, v in tail],
            m,
            4,
        )
    ball(f, (x - 0.3 * s, y, z), 0.17 * s, 0.16 * s, 0.17 * s, m, 6, 3)


def cherub(f, x, y, z, r, m=TRIM):
    for s in (-1, 1):
        for k in range(4):
            a = 0.52 - 0.36 * k
            leaf(
                f,
                (x - (0.16 + 0.05 * k) * r, y + 0.4 * s * r, z - 0.12 * r),
                (-0.12, s * cos(a), sin(a)),
                (-1, 0, 0),
                r * (2.2 - 0.27 * k),
                0.34 * r,
                m,
                0.13,
            )
    head(f, (x - 0.62 * r, y, z), (-1, 0, -0.22), (0, 0, 1), r, m, "child")


def swag(f, x, a, b, sag, r, count, seed):
    garland(
        f,
        x,
        lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 4 * sag * t * (1 - t)),
        lambda t: r * (0.62 + 0.38 * sin(pi * min(1, max(0, t)))),
        count,
        seed,
    )


def drop(f, x, y, top, bottom, r, count, seed):
    garland(
        f,
        x,
        lambda t: (y + 0.035 * sin(9 * t), top + (bottom - top) * t),
        lambda t: r * (1 - 0.4 * t),
        count,
        seed,
    )
    bow(f, x, y, top + 0.12, 0.42)


def window_apron(g, z, half, sag, seed):
    """Twin swags caught up on a winged cherub beneath a tower window."""
    for s in (-1, 1):
        swag(g, 0, (0.16 * s, z), (half * s, z), sag, 0.27, 6, seed + (s > 0))
        bow(g, 0, half * s, z + 0.02, 0.42)
    cherub(g, 0, 0, z - 0.12, 0.29)


def west_garlands(f):
    for s in (-1, 1):
        # West wall of each tower, between the columns.
        g = f.child(1.52, 20.536 * s)
        window_apron(g, 2.9, 2.3, 0.85, 1 + s)
        window_apron(g, 18.55, 2.6, 0.7, 4 + s)
    for j in (-1, 0, 1):
        g = f.child(4.841, 9.625 * j)
        # Between each door cornice and the portico ceiling.
        swag(g, 0, (-1.92, 14.72), (1.92, 14.72), 0.88, 0.31, 8, 7 + j)
        for s in (-1, 1):
            bow(g, 0, 1.92 * s, 14.75, 0.42)
            # The pilaster face is at -0.437. These stay clear of the lanterns.
            drop(g, -0.437, 3.021 * s, 11.45, 6.7, 0.27, 6, 10 + 2 * j + (s > 0))
    # Keystone and spandrels of the great west door.
    g = f.child(4.841, 0)
    cherub(g, -0.55, 0, 12.02, 0.29)
    for s in (-1, 1):
        rosette(g, (-0.06, 2.13 * s, 11.9), 0.3, TRIM, 6)


def draw(f):
    """Carve the west front. Returns the number of triangles added."""
    _count[0] = 0
    conversion(f)
    west_garlands(f)
    return _count[0]
