"""Shallow glazed shop rooms for the repaired shopping streets.

Each window has an opaque, reflective interior behind solid merchandise,
set back from the public edge. The occupations come from the atlas. The
layouts and colours are representative.
"""

from random import Random
from unicodedata import normalize
from lettering import glyphs

GLASS, RECESS, CREAM, IRON, JET, LIT, BRASS = 201, 202, 203, 204, 205, 207, 208
GREEN, BERRY, GOLD, BLUE, WHITE, WOOD = 224, 223, 217, 215, 222, 145
RESTAURANT = {"bakery", "fast_food", "restaurant", "cafe", "catering", "deli", "pub"}
APPAREL = {"charity", "clothes", "household_linen", "dry_cleaning"}
GROCER = {"supermarket", "convenience", "alcohol", "grocery"}
SALON = {"cosmetics", "beauty", "massage", "hairdresser", "wigs"}


def linen(f, side, y, z, pigment, h):
    f.plate(
        (side - 0.224, y, z - 0.067),
        (side - 0.096, y, z),
        (side + 0.091, y, z),
        (side + 0.219, y, z - 0.067),
        pigment,
    )
    f.plate(
        (side - 0.192, y, z - 0.067),
        (side + 0.192, y, z - 0.067),
        (side + 0.144, y, z - 0.251),
        (side - 0.143, y, z - 0.251),
        pigment,
    )
    f.plate(
        (side - 0.101, y, z - 0.188),
        (side + 0.112, y, z - 0.188),
        (side + 0.162, y, z - h),
        (side - 0.158, y, z - h),
        pigment,
    )
    f.wall(side, y - 0.008, z - 0.247, 0.257, 0.021, BRASS)


def display(f, w, base, high, k, r):
    # Leave room for the real window rails in front of the reflected interior.
    def shelf(z, d=0.221):
        f.b(0, -0.138, z, w - 0.042, d, 0.047, WOOD)
        f.wall(0, -0.254, z + 0.022, w - 0.067, 0.012, BRASS)

    if k in GROCER or k in SALON or k == "stationery":
        beauty = k in SALON
        for j in range(2 if beauty else 3):
            z = base + 0.14 + j * 0.322
            shelf(z)
            n = max(3, int(w / (0.192 if beauty else 0.15)))
            for i in range(n):
                if r.random() < 0.14:
                    continue
                x = w * ((i + 0.5) / n - 0.5)
                height = r.uniform(0.122, 0.254)
                colour = r.choice(
                    (CREAM, WHITE, GOLD, IRON)
                    if beauty
                    else (GREEN, GOLD, BERRY, CREAM, WOOD)
                )
                f.wall(x, -0.201, z + 0.046, 0.076 if beauty else 0.106, height, colour)
                f.wall(
                    x,
                    -0.211,
                    z + 0.099,
                    0.071,
                    0.064,
                    WHITE if colour != CREAM else IRON,
                )
                if k != "stationery":
                    f.wall(
                        x,
                        -0.201,
                        z + 0.046 + height,
                        0.043,
                        0.046,
                        BRASS if beauty else colour,
                    )
    elif k in APPAREL:
        bar = min(high - 0.16, base + 1.17)
        f.b(0, -0.101, bar, w - 0.069, 0.022, 0.027, BRASS)
        for i in (-1, 0, 1):
            x = i * 0.281 * w
            f.wall(x, -0.164, bar - 0.09, 0.013, 0.096, IRON)
            linen(
                f,
                x,
                -0.194,
                bar - 0.091,
                r.choice((GREEN, WHITE, CREAM, BERRY, BLUE, IRON)),
                r.uniform(0.479, 0.835),
            )
    elif k in RESTAURANT:
        f.b(0, -0.117, base + 0.135, w - 0.072, 0.164, 0.211, WOOD)
        shelf(base + 0.35)
        for i in (-1, 0, 1):
            a = w * 0.293 * i
            if k in ("cafe", "restaurant", "pub"):
                f.b(a, -0.138, base + 0.391, 0.099, 0.077, 0.122, CREAM)
                f.wall(a, -0.2, base + 0.484, 0.111, 0.021, JET)
                f.wall(a, -0.201, base + 0.36, 0.153, 0.018, WHITE)
            else:
                for q in range(3):
                    f.wall(
                        a + (q - 1) * 0.044,
                        -0.203,
                        base + 0.397,
                        0.039,
                        0.096 - abs(q - 1) * 0.027,
                        GOLD,
                    )
        if w > 1.1:
            # Small freestanding printed menu beneath the transom.
            f.b(w * 0.213, -0.209, base + 0.381, 0.27, 0.04, 0.387, JET)
            for j in range(6):
                f.wall(
                    w * 0.213,
                    -0.238,
                    base + 0.463 + 0.047 * j,
                    0.179 if j < 5 else 0.11,
                    0.008 if j < 5 else 0.018,
                    CREAM,
                )
    elif k in ("jewelry", "gift", "mobile_phone", "computer", "appliance"):
        for i in range(3):
            x = w * (i - 1) * 0.277
            z = base + 0.137 + 0.084 * (i % 2)
            f.b(x, -0.156, base, 0.222, 0.139, z - base, IRON)
            f.b(
                x,
                -0.163,
                z,
                0.186,
                0.137,
                0.138 if k == "jewelry" else 0.208,
                CREAM if k == "jewelry" else JET,
            )
            f.wall(x, -0.234, z + 0.065, 0.085, 0.056, GOLD if k == "jewelry" else BLUE)
    elif r.random() > 0.25:
        # Unidentified stores retain a shade and a low display plinth.
        f.b(0, -0.102, base, 0.719 * w, 0.12, r.uniform(0.132, 0.269), WOOD)
        for j in (-1, 1):
            f.wall(
                0.263 * w * j,
                -0.128,
                base + 0.272,
                0.121,
                0.217,
                GOLD if j > 0 else CREAM,
            )
    if k in RESTAURANT | SALON | APPAREL and r.random() < 0.71:
        x = r.uniform(-0.12, 0.12)
        f.wall(x, -0.171, high - 0.419, 0.013, 0.415, JET)
        f.plate(
            (x - 0.06, -0.174, high - 0.401),
            (x + 0.06, -0.174, high - 0.401),
            (x + 0.177, -0.174, high - 0.548),
            (x - 0.177, -0.174, high - 0.548),
            WOOD if k in RESTAURANT else IRON,
        )
        f.wall(x, -0.176, high - 0.562, 0.308, 0.024, 207)


def counter(g, w, h, seed, name, k):
    r = Random(seed)
    paint = r.choice(
        (GREEN, WOOD, IRON, BERRY)
        if k in RESTAURANT
        else (JET, IRON, WOOD, BLUE, CREAM)
    )
    gild = JET if paint == CREAM else CREAM
    trim = BRASS if seed % 3 else gild
    head = h - r.uniform(0.57, 0.747)
    g.wall(w / 2, -0.014, 0.053, w - 0.011, h - 0.03, RECESS)
    jamb = 0.175
    clear = min(1.187, w * 0.262)
    left = 0.214 if seed % 2 else w - clear - 0.214
    door = left + clear / 2
    g.b(door, -0.074, 0.234, clear, 0.108, head - 0.238, paint)
    g.wall(door, -0.131, 0.608, clear - 0.178, head - 0.83, GLASS)
    g.wall(door, -0.133, 0.329, clear - 0.24, 0.189, RECESS)
    g.b(door - clear * 0.331, -0.173, 1.044, 0.046, 0.072, 0.521, BRASS)
    g.wall(door, -0.135, head - 0.321, clear, 0.051, paint)
    g.b(door, -0.264, 0.126, clear, 0.521, 0.135, CREAM)
    a, b = (clear + 0.317, w - jamb) if seed % 2 else (jamb, left - 0.094)
    panes = max(1, round((b - a) / r.uniform(1.43, 1.95)))
    base = r.uniform(0.483, 0.687)
    for i in range(panes):
        span = (b - a) / panes
        f = g.at(a + (i + 0.5) * span, 0, index=33 + i * 2)
        f.wall(
            0,
            -0.033,
            base,
            span - 0.041,
            head - base - 0.023,
            LIT if i % 2 or k in RESTAURANT else GLASS,
        )
        f.b(0, -0.168, 0.127, span - 0.007, 0.327, base - 0.101, paint)
        f.wall(0, -0.342, 0.261, span - 0.158, base - 0.332, RECESS)
        f.wall(0, -0.349, 0.288, span - 0.217, base - 0.39, paint)
        f.b(0, -0.224, base, span - 0.018, 0.319, 0.063, trim)
        f.b(0, -0.281, head - 0.387, span - 0.006, 0.115, 0.051, paint)
        if i:
            f.b(
                -span / 2,
                -0.261,
                base + 0.043,
                0.086,
                0.121,
                head - base - 0.047,
                paint,
            )
            f.wall(-span / 2, -0.33, base + 0.067, 0.015, head - base - 0.13, trim)
        display(f, span, base + 0.074, head - 0.168, k, r)
    for x in (
        jamb * 0.6,
        w - jamb * 0.6,
        left + clear + 0.05 if seed % 2 else left - 0.05,
    ):
        g.b(x, -0.183, 0.094, 0.137, 0.35, h - 0.114, paint)
        g.b(x, -0.213, 0.127, 0.165, 0.382, 0.283, paint)
        g.wall(x, -0.371, 0.412, 0.056, head - 0.452, trim)
        g.b(x, -0.246, head - 0.046, 0.187, 0.376, 0.153, trim)
    g.b(w / 2, -0.219, head, w - 0.028, 0.376, h - head - 0.02, paint)
    g.b(w / 2, -0.241, h - 0.046, w - 0.026, 0.451, 0.071, trim)
    g.wall(w / 2, -0.411, head + 0.054, w - 0.225, 0.022, trim)
    if name:
        safe = "".join(
            c
            for c in normalize("NFKD", name.upper()).replace("&", " AND ")
            if c in glyphs or c == " "
        ).strip()
        if safe:
            ht = min(0.237, (w - 0.569) / len(safe) * 0.93)
            g.sign(
                safe,
                w / 2,
                -0.419,
                (h + head) * 0.5,
                min(w - 0.459, 0.245 * len(safe)),
                ht,
                gild,
            )
    if k in RESTAURANT or k in ("clothes", "charity", "grocery") and seed % 2:
        # Folded, striped valances catch the light without covering the sign.
        n = max(5, round((b - a) / 0.193))
        for j in range(n):
            lo = a + (b - a) * j / n
            hi = a + (b - a) * (j + 1) / n
            paint2 = paint if j % 2 or seed % 3 else CREAM
            g.plate(
                (lo, -0.297, head - 0.009),
                (hi, -0.297, head - 0.009),
                (hi, -0.618, head - 0.176),
                (lo, -0.618, head - 0.176),
                paint2,
            )
            g.wall((lo + hi) / 2, -0.618, head - 0.262, hi - lo, 0.086, paint2)
