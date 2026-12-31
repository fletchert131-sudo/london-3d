"""Domestic joinery details at surveyed street approaches. Local minus Y faces out."""

from math import atan2, hypot

import district
import frontyards
import homes
from mesh import quad, tri

STONE = 203
PAINT = 222
BLACK = 205
SLATE = 19
IRON = 204
NORTH = {"Messina Avenue", "Gascony Avenue"}
BAY = NORTH | {"Upland Road"}


CAMERAS = [
    (
        "Messina Avenue",
        (-7831.6717, 3642.1129, 1.88),
        (-7835.4297, 3629.9241, 2.12),
        52,
    ),
    ("Balfe Street", (-2522.7957, 2470.6063, 1.88), (-2527.8315, 2478.1721, 2.12), 57),
    ("Park Row", (5690.1374, -3092.9053, 1.88), (5696.0689, -3094.9132, 2.12), 57),
    ("Offley Road", (-1937.8592, -3284.7539, 1.88), (-1935.492, -3291.9493, 2.12), 57),
    (
        "Coldharbour Lane",
        (-765.3991, -4444.0949, 1.88),
        (-768.4732, -4458.7925, 2.12),
        52,
    ),
    ("Rymer Street", (-1327.712, -6332.4981, 1.88), (-1329.082, -6324.1802, 2.12), 57),
    ("Upland Road", (1103, -5869, 1.83), (1101, -5861, 2.87), 57),
]


def canopy(f, base, uid, arch):
    # Small projecting soffit, shadow line and two stone console brackets.
    for s in (-1, 1):
        f.block(0.643 * s, -0.085, base - 0.273, 0.096, 0.176, 0.296, STONE)
        f.rail(
            (0.644 * s, -0.051, base - 0.296),
            (0.644 * s, -0.251, base + 0.021),
            0.092,
            STONE,
        )
    f.block(0, -0.158, base, 1.59, 0.346, 0.097, STONE)
    if arch:
        for s in (-1, 1):
            f.rail(
                (s * 0.836, -0.253, base + 0.137),
                (0.0, -0.253, base + 0.418),
                0.071,
                PAINT,
            )
        tri(
            f.p(-0.793, -0.132, base + 0.097),
            f.p(0, -0.132, base + 0.38),
            f.p(0.793, -0.132, base + 0.097),
            STONE,
            f.key,
        )
    else:
        f.block(0, -0.185, base + 0.097, 1.702, 0.412, 0.047, PAINT)
    if uid % 5:
        for sign in (-1, 1):
            f.block(sign * 0.676, -0.097, 0.227, 0.149, 0.194, base - 0.511, STONE)
            f.block(sign * 0.676, -0.123, 0.138, 0.222, 0.246, 0.219, STONE)


def bay(f, depth, w, height, uid):
    # Canted cheek windows. The opaque lower panels and upper cornice close
    # the original opening, with a reflective pane on each new face.
    sill = 0.697
    top = min(height - 0.354, 2.928)
    half = 0.5 * w
    lo, hi = 0.33 * w, half
    pts = [(-hi, 0.003), (-lo, -depth), (lo, -depth), (hi, 0.003)]
    for j, (u, v) in enumerate(pts[1:]):
        x, y = pts[j]
        axis = atan2(v - y, u - x)
        r = f.child((x + u) * 0.5, (v + y) * 0.5, axis, key=f.key + 31 * j)
        span = hypot(u - x, v - y)
        r.block(
            0, 0.039, 0.045, span + 0.012, 0.097, sill - 0.045, 197 if uid % 2 else 196
        )
        r.block(0, -0.022, sill - 0.124, span + 0.087, 0.178, 0.125, STONE)
        r.block(0, 0.032, sill, span + 0.015, 0.083, top - sill, 202)
        # All three panes face one room. Material 201 lights the room by
        # its key alone, leaving reflections to vary with the angle of each face.
        r.child(0, 0, key=f.key).block(
            0,
            -0.023,
            sill + 0.044,
            span - 0.064,
            0.027,
            top - sill - 0.066,
            201,
        )
        for x1 in (-1, 1):
            r.block(
                x1 * (span * 0.5 - 0.041), -0.044, sill, 0.081, 0.142, top - sill, PAINT
            )
        for pct in (0.0, 0.517, 0.946):
            r.block(0, -0.069, sill + (top - sill) * pct, span, 0.066, 0.068, PAINT)
        if j == 1 or span > 0.786:
            r.block(0, -0.068, sill, 0.038, 0.064, top - sill, PAINT)
        r.block(0, -0.053, top - 0.06, span + 0.14, 0.241, 0.153, STONE)
        r.block(0, -0.092, top + 0.086, span + 0.153, 0.304, 0.077, PAINT)
        r.block(0, -0.099, top + 0.163, span + 0.189, 0.322, 0.036, SLATE)
    for x, y in pts[1:-1]:
        f.block(x, y, 0.061, 0.132, 0.138, sill - 0.044, STONE)
        f.block(x, y, sill, 0.141, 0.156, top - sill, STONE)
    quad(*[f.p(x, y, top + 0.191) for x, y in pts], SLATE, f.key)


def moulding(f, w, z, uid):
    f.block(0, -0.091, z - 0.078, w, 0.182, 0.078, STONE)
    if uid % 3:
        for s in (-1, 1):
            f.block(
                s * (0.5 * w - 0.199), -0.056, z - 0.184, 0.076, 0.118, 0.107, STONE
            )


def run():
    from prima_houses import JOINERY

    records = {r[0]: r for r in district.data()["buildings"]}
    bays = canopies = ledges = 0
    for p in frontyards.plots():
        if p.uid in JOINERY:
            continue
        rec = records[p.uid]
        z, m, k, *_ = district.envelope(rec)
        code = homes.finish(rec, z, m, k) - homes.FIRST
        levels = (code // 10) % 5 + 1
        h = z / levels
        if not 2.76 < h < 4.42 or p.half < 1.919:
            continue
        f = p.frame
        front = p.street in BAY
        if front or p.uid % 3:
            top = min(h - 0.146, 2.852)
            if top + 0.166 < h - 0.018:
                canopy(
                    f.child(p.door, 0), top + 0.017, p.uid, front and top + 0.501 < h
                )
                canopies += 1
        bayed = front and p.depth > 2.536 and p.half > 2.198
        if bayed:
            span = min(2.54, p.half - 0.238)
            bay(f.child(-p.door, 0), min(0.835, p.depth * 0.294), span, h, p.uid)
            bays += 1
        # Match the exact opening heights in dwelling(), including the top
        # row. The two front bays are centred at ± one quarter wall width.
        for storey in range(levels):
            for x in (p.door, -p.door):
                if storey == 0 and (x == p.door or bayed):
                    continue
                centre = f.child(x, 0)
                base = storey * h + max(0.43, h * (0.244 if storey == 0 else 0.206))
                top = storey * h + min(h - 0.33, h * (0.818 if storey == 0 else 0.79))
                width = min(p.half * 0.78, 1.641 if storey else 1.855)
                moulding(centre, width, base, p.uid)
                ledges += 1
                if front or code >= 150 or (storey == 1 and p.uid % 5 == 1):
                    centre.block(0, -0.071, top + 0.023, width, 0.157, 0.156, STONE)
                    centre.block(
                        0, -0.098, top + 0.178, width + 0.136, 0.205, 0.06, PAINT
                    )
        if front or (code >= 150 and p.uid % 2):
            f.block(0, -0.095, z - 0.143, p.half * 2, 0.199, 0.129, STONE)
            f.block(0, -0.123, z - 0.037, p.half * 2 + 0.035, 0.267, 0.056, PAINT)
        if p.uid % 4 == 0 and not front:
            side = 1 if p.door < 0 else -1
            x = side * (p.half - 0.1)
            f.block(x, -0.063, 0.271, 0.087, 0.121, z - 0.298, IRON)
            for j in range(levels * 2):
                f.block(x, -0.073, 0.42 + j * h * 0.5, 0.119, 0.15, 0.052, BLACK)
    print(
        bays,
        "canted bays,",
        canopies,
        "door hoods,",
        ledges,
        "window ledges",
        flush=True,
    )
