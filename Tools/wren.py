"""Shared masonry, metalwork and clock faces for the two Wren churches.

Local x points into the front of a facade. All dimensions are metres.
"""

from math import cos, sin, pi, tau

from mesh import tri

ASH, TRIM, SHADE, BRICK, LEAD, EDGE, GILT, IRON, PANE, OAK, BRONZE, MARBLE = range(171, 183)


def around(f, n, r=0, offset=0):
    for k in range(n):
        a = (k + offset) * tau / n
        yield f.child(-r * cos(a), -r * sin(a), a)


def block(f, x, y, z, w, d, h, m=ASH):
    """A face with its back set into the wall at x."""
    f.block(x - d / 2, y, z, d, w, h, m)


def order(f, x, y, z, h, r, n=12, ornate=False):
    # The drums narrow at the neck. Capitals take the load on square abaci.
    f.block(x, y, z, 2.68 * r, 2.68 * r, 0.32 * r, SHADE)
    f.lathe(
        x,
        y,
        [
            (z + 0.3 * r, 1.27 * r),
            (z + 0.52 * r, 1.26 * r),
            (z + 0.61 * r, 1.09 * r),
            (z + 0.83 * r, 1.17 * r),
            (z + 0.99 * r, r),
            (z + 0.34 * h, 0.994 * r),
            (z + h - 1.54 * r, 0.818 * r),
            (z + h - 1.48 * r, 0.96 * r),
            (z + h - 1.32 * r, 0.86 * r),
            (z + h - 0.47 * r, 1.22 * r),
            (z + h - 0.36 * r, 1.34 * r),
        ],
        TRIM,
        n,
    )
    f.block(x, y, z + h - 0.37 * r, 2.74 * r, 2.74 * r, 0.37 * r, TRIM)
    if ornate:
        for j in range(8):
            a = j * pi / 4
            f.limb(
                (x + 0.85 * r * cos(a), y + 0.85 * r * sin(a), z + h - 1.49 * r),
                (x + 1.23 * r * cos(a), y + 1.23 * r * sin(a), z + h - 0.61 * r),
                0.11 * r,
                0.25 * r,
                TRIM,
                5,
            )
        for s in [-1, 1]:
            f.ball(x - r, s * r + y, z + h - 0.55 * r, 0.33 * r, 0.32 * r, 0.31 * r, TRIM, 7, 4)


def cornice(f, x, y, z, w, k=1, dentils=False):
    for dz, d, h, m in [
        (0, 0.19, 0.34, SHADE),
        (0.33, 0.31, 0.11, TRIM),
        (0.437, 0.22, 0.24, ASH),
        (0.673, 0.51, 0.13, TRIM),
        (0.788, 0.64, 0.16, TRIM),
        (0.94, 0.53, 0.093, EDGE),
    ]:
        block(f, x, y, z + dz * k, w + d * k, d * k, h * k, m)
    if dentils:
        count = int(w / (k * 0.43))
        for j in range(count):
            f.block(
                x - 0.338 * k,
                y + w * ((j + 0.5) / count - 0.5),
                z + 0.44 * k,
                0.212 * k,
                0.21 * k,
                0.24 * k,
                TRIM,
            )


def panel(f, x, y, z, w, h, m):
    f.face((x, y - w / 2, z), (x, y + w / 2, z), (x, y + w / 2, z + h), (x, y - w / 2, z + h), m)


def bezel(f, x, y, z, r, w, m, n=32):
    for j in range(n):
        a = j * tau / n
        b = (j + 1) * tau / n
        f.rail((x, y + r * cos(a), z + r * sin(a)), (x, y + r * cos(b), z + r * sin(b)), w, m)


def fan(f, x, y, z, r, h, t=0.18, m=PANE, divisions=5, blinds=False):
    # Alternating projecting voussoirs, continuous gilded or lead cames.
    panel(f, x - 0.026, y, z, r * 2, h, m)
    origin = f.p(x - 0.026, y, z + h)
    for j in range(20):
        a, b = pi * j / 20, pi * (j + 1) / 20
        tri(
            origin,
            f.p(x - 0.026, y + r * cos(a), z + h + r * sin(a)),
            f.p(x - 0.026, y + r * cos(b), z + h + r * sin(b)),
            m,
            f.key,
        )
    f.arch(x - t * 1.21, y, z + h, r, t, t * 1.26, TRIM, 15)
    for s in (-1, 1):
        block(f, x + 0.014, y + s * (r + 0.5 * t), z, t, 1.22 * t, h, TRIM)
        block(f, x, y + s * (r + 0.5 * t), z + h - t, 0.256 * t + t, 1.46 * t, t, TRIM)
    block(f, x + 0.015, y, z - 0.72 * t, 2 * r + 3 * t, 1.54 * t, 0.79 * t, TRIM)
    if divisions == 0:
        return
    bars = IRON if m != OAK else BRONZE
    if blinds:
        for j in range(int((h + r) / 0.204) + 1):
            v = j * 0.204
            block(
                f,
                x - 0.04,
                y,
                z + v,
                2 * max(0.01, r * r - max(v - h, 0) ** 2) ** 0.5,
                0.125,
                0.121,
                OAK if f.key == 2001 else LEAD,
            )
        return
    t0 = min(0.056, t * 0.245)
    for k in range(1, divisions):
        u = r * (2 * k / divisions - 1)
        block(f, x - 0.037, y + u, z, t0, t0, h + (r * r - u * u) ** 0.5, bars)
    n = max(3, int(h / 0.624))
    for k in range(1, n + 1):
        block(f, x - 0.039, y, z + k * h / n, 2 * r, t0, t0 * (1.7 if k == n else 1), bars)
    for j in range(1, 8):
        a = pi * j / 8
        f.rail((x - 0.067, y, z + h), (x - 0.067, y + r * cos(a), z + h + r * sin(a)), t0 * 0.73, bars)


def pediment(f, x, z, w, rise, depth=1, mat=ASH):
    f.gable(x, 0, z, w / 2, rise, depth, mat)
    cornice(f, x + 0.23, 0, z - 0.76, w, 0.79, True)
    for s in (-1, 1):
        for off, d, t in [(0, 0.12, 0.22), (0.24, 0.2, 0.32), (0.46, 0.14, 0.18)]:
            f.rail((x - d, 0, z + rise + off), (x - d, s * w * 0.515, z + off), t, TRIM)
        for j in range(int(w * 1.09)):
            t = (j + 0.32) / int(w * 1.09)
            block(f, x, s * t * w / 2, z + (1 - t) * rise - 0.24, 0.178, 0.21, 0.25, TRIM)


def clock(f, r):
    # Both hands and all twelve Roman numerals are actual metalwork.
    f.disk(-0.019, 0, 0, r, IRON, 48)
    for k, d, m in [(1, 0.095, BRONZE), (0.909, 0.025, GILT), (0.582, 0.018, GILT)]:
        bezel(f, -0.055, 0, 0, r * k, d * r, m, 48)
    for j in range(60):
        a = tau * j / 60

        def pt(u, v):
            return (-0.106, -r * (v * sin(a) + u * cos(a)), r * (v * cos(a) - u * sin(a)))

        f.rail(pt(0, 0.803 if j % 5 == 0 else 0.852), pt(0, 0.889), 0.018 * r, GILT)
        if j % 5:
            continue
        label = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"][j // 5]
        for k, ch in enumerate(label):
            q = (k - (len(label) - 1) / 2) * 0.073
            if ch == "I":
                f.rail(pt(q, 0.613), pt(q, 0.795), 0.022 * r, GILT)
            else:
                for s in [-1, 1]:
                    f.rail(
                        pt(q + s * 0.046, 0.795),
                        pt(q - s * (0.04 if ch == "X" else 0), 0.613),
                        0.018 * r,
                        GILT,
                    )
    for a, k in [(-1.01, 0.518), (1.04, 0.793)]:
        f.rail(
            (-0.136, 0.15 * r * sin(a), -0.15 * r * cos(a)),
            (-0.136, -k * r * sin(a), k * r * cos(a)),
            r * 0.051,
            GILT,
        )
    f.ball(-0.151, 0, 0, 0.061 * r, 0.094 * r, 0.094 * r, GILT, 9, 5)


def railings(f, x, y, z, w, h, step=0.193):
    count = max(2, round(w / step))
    for j in range(count + 1):
        a = y + w * (j / count - 0.5)
        f.block(x, a, z, 0.037, 0.037, h, IRON)
        if j % 5 == 0:
            f.lathe(x, a, [(z + h - 0.02, 0.036), (z + h + 0.06, 0.079), (z + h + 0.19, 0.007)], GILT, 5)
    for t in [0.17, 0.84, 0.943]:
        f.block(x, y, z + h * t, 0.077, w, 0.06, IRON)


def figure(f, h, m):
    # Draped figure on a plinth with folds, shoulders and a turned head.
    f.lathe(
        0,
        0,
        [
            (h * z, h * r)
            for z, r in [
                (0, 0.185),
                (0.13, 0.173),
                (0.45, 0.11),
                (0.59, 0.103),
                (0.761, 0.149),
                (0.81, 0.092),
                (0.844, 0.054),
            ]
        ],
        m,
        10,
    )
    f.ball(-0.018 * h, 0, 0.906 * h, 0.086 * h, 0.08 * h, 0.106 * h, m, 9, 6)
    for j in [-1, 1]:
        f.limb((0, 0.106 * h * j, 0.744 * h), (-0.089 * h, 0.188 * h * j, 0.552 * h), 0.063 * h, 0.046 * h, m)
        f.limb(
            (-0.089 * h, 0.188 * h * j, 0.552 * h),
            (-0.174 * h, 0.048 * h * j, 0.612 * h),
            0.043 * h,
            0.037 * h,
            m,
        )
        f.rail((-0.131 * h, 0.059 * h * j, 0.61 * h), (-0.171 * h, j * 0.094 * h, 0.058 * h), 0.04 * h, m)
