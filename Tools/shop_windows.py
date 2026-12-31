import retail
from bank_forms import (
    BLACK,
    BRONZE,
    FLUTE,
    GLASS,
    GOLD,
    GREEN,
    IVORY,
    PALE,
    RECESS,
    RED,
    RUBY,
    STONE,
    TRIM,
    WHITE,
)
from lettering import letters


def shop(f, w, name, finish, classic):
    """Unit centred on y=0. Striped canopy appears when finish is GREEN, RUBY or RED.
    Widths and the ground datum are in metres."""

    window = retail.room(f, w, "station", name) if name else None

    def b(y, z0, z1, wy, d, m):
        back = 0.01 + d * 0.04
        f.block((back - d) / 2, y, z0, d + back, wy, z1 - z0, m)

    def q(lo, hi, z0, z1, x, m):  # flat panel facing the pavement
        if m == GLASS and window is not None:
            retail.pane(window, x, (lo+hi)*.5, z0, hi-lo, z1-z0)
            retail.bead(f, x, (lo+hi)*.5, z0, hi-lo, z1-z0, metal, trim)
            return
        f.face((x, hi, z0), (x, lo, z0), (x, lo, z1), (x, hi, z1), m)

    e, pw = w / 2 - 0.015, 0.32 if classic else 0.14
    i, pc = e - pw - 0.03, e - pw / 2 - 0.03
    trim, metal = (finish, GOLD) if classic else (BLACK, TRIM)
    dw = 1.7 if w >= 5.5 else 1.0
    dc = 0 if w >= 4.8 else -(i - dw / 2 - 0.08)
    zs, hd, fd = (0.78, 0.34, 0.30) if classic else (0.36, 0.20, 0.44)
    for s in (-1, 1):  # end piers, plinths, consoles
        y = s * pc
        b(
            y,
            0.20,
            0.62 if classic else 0.34,
            pw + 0.05,
            0.42 if classic else 0.38,
            STONE if classic else BLACK,
        )
        b(y, 0.50 if classic else 0.30, 3.20, pw, 0.36 if classic else 0.34, finish)
        if classic:
            q(y - 0.09, y + 0.09, 0.78, 3.02, -0.37, FLUTE)
            b(y, 3.18, 3.50, pw - 0.04, 0.42, finish)
            b(y, 3.46, 3.90, pw + 0.02, 0.52, finish)
            f.rail((-0.50, y - pw / 2 - 0.02, 3.50), (-0.50, y + pw / 2 + 0.02, 3.50), 0.10, metal)
        b(s * (dw / 2 + 0.04) + dc, 0.21, 3.06, 0.10, 0.27, trim)  # door jambs
    b(0, 3.04, 3.18, 2 * i + 0.04, hd, trim if classic else IVORY)  # window head / light strip
    b(0, 3.16, 3.90 if classic else 4.02, 2 * i + 0.04 if classic else 2 * e, fd, finish)
    if classic:
        b(0, 3.88, 3.99, 2 * e - 0.04, 0.56, finish)
    b(0, 3.97 if classic else 4.00, 4.10, 2 * e, 0.64 if classic else 0.48, finish if classic else BLACK)
    sw = 2 * i - 0.24  # framed sign
    if not name:
        # Use recessed ventilation above unlettered units.
        q(-sw / 2, sw / 2, 3.277, 3.827, -fd - 0.017, BLACK)
        for j in range(6):
            f.block(-fd - 0.046, 0, 3.302 + j * 0.092, 0.088, sw, 0.026, metal)
    else:
        b(0, 3.27, 3.81, sw, fd + 0.025, metal)
        q(-sw / 2 + 0.035, sw / 2 - 0.035, 3.305, 3.775, -fd - 0.035, finish)
        h = 0.28 if classic else 0.32
        ink = BLACK if finish in (IVORY, PALE, WHITE, GOLD, STONE) else GOLD if classic else IVORY
        letters(f, name, -fd - 0.047, 0, 3.54 - h / 2, min(sw - 0.3, len(name) * h * 0.75), h, ink)
    b(0, 2.46, 2.55, 2 * i + 0.04, 0.22, trim)  # transom
    q(-i - 0.01, i + 0.01, 2.50, 3.08, -0.15, GLASS)  # fanlights
    for lo, hi in ((-i - 0.02, dc - dw / 2 - 0.04), (dc + dw / 2 + 0.04, i + 0.02)):
        if hi - lo < 0.3:
            continue
        mid, wy = (lo + hi) / 2, hi - lo
        b(mid, 0.19, zs, wy, 0.24, finish if classic else BLACK)
        b(mid, zs - 0.03, zs + 0.05, wy, 0.30, BRONZE)
        q(lo, hi, zs, 2.50, -0.15, GLASS)
        if classic:
            q(lo + 0.18, hi - 0.18, 0.32, 0.68, -0.25, RECESS)
            q(lo + 0.22, hi - 0.22, 0.36, 0.64, -0.26, finish)
        n = max(1, round(wy / 1.55))
        for k in range(1, n):
            b(lo + wy * k / n, zs, 3.06, 0.065, 0.20, trim)
        bars = n * max(1, round(wy / n / 0.5)) if classic else 0
        for k in range(1, bars):
            if k % (bars // n):
                q(lo + wy * k / bars - 0.02, lo + wy * k / bars + 0.02, 2.54, 3.05, -0.17, trim)
    q(dc - dw / 2, dc + dw / 2, 0.25, 2.48, -0.07, GLASS)  # recessed door
    b(dc, 0.20, 0.255, dw + 0.02, 0.30, STONE if classic else BRONZE)
    b(dc, 0.24, 0.50 if classic else 0.36, dw + 0.02, 0.11, trim)
    double = dw > 1.2
    sy = dc if double else dc + dw / 2 - 0.05
    b(sy, 0.23, 2.48, 0.16 if double else 0.10, 0.12, trim)
    for o in (-0.045, 0.045) if double else (0,):
        f.rail(
            (-0.135, sy + o, 0.98 if classic else 0.75),
            (-0.135, sy + o, 1.48 if classic else 1.95),
            0.035,
            metal,
        )
    if finish in (GREEN, RUBY, RED):  # fabric canopy, lowest point 2.69
        c, xi, xo = i + 0.04, -hd - 0.005, -1.15
        n = min(11, 2 * int(c / 0.6) + 1)
        for k in range(n):
            lo, hi, m = -c + 2 * c * k / n, -c + 2 * c * (k + 1) / n, IVORY if k % 2 else finish
            f.face((xo, hi, 2.87), (xo, lo, 2.87), (xi, lo, 3.13), (xi, hi, 3.13), m)
            q(lo, hi, 2.73 if k % 2 else 2.69, 2.87, xo, m)
        f.face((xi, c, 3.118), (xi, -c, 3.118), (xo + 0.01, -c, 2.858), (xo + 0.01, c, 2.858), IVORY)
        f.face(
            (xo + 0.01, -c, 2.73), (xo + 0.01, c, 2.73), (xo + 0.01, c, 2.858), (xo + 0.01, -c, 2.858), IVORY
        )
        f.rail((-1.11, -c + 0.01, 2.84), (-1.11, c - 0.01, 2.84), 0.03, BLACK)
        for s in (-1, 1):
            f.rail((-0.30, s * (i + 0.02), 2.74), (-1.10, s * (i + 0.02), 2.84), 0.025, BLACK)
