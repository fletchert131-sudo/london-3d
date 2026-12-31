"""Representative service roofs inside large mapped commercial footprints.

Use a tested inset around an interior point. Never bridge a courtyard, add
furniture to a pitched roof or replace one of the independently drawn venues.
"""

from math import atan2, dist

from bank_forms import Frame
from district import data, limits, mass, poly

PLANT = {"office", "commercial", "hotel", "retail", "warehouse", "industrial"}
METAL, DARK, STONE, GLASS = 227, 228, 173, 191


def run():
    excluded, mask = limits()
    count = 0
    for row in data()["buildings"]:
        uid, rings, _, _, kind, _, _, roof, _ = row
        if kind not in PLANT or uid in excluded or roof not in ("", "flat"):
            continue
        z, _, _ = mass(row)
        if z < 8.9 or uid in (806991132, 121750019):
            continue
        footprint = poly(rings)
        if footprint.area < 275 or not footprint.is_valid or footprint.intersects(mask):
            continue
        pt = footprint.centroid
        if not footprint.contains(pt):
            pt = footprint.representative_point()
        safe = pt.distance(footprint.boundary)
        if safe < 4.8:
            continue
        loop = rings[0]
        a, b = max(zip(loop, loop[1:] + loop[:1]), key=lambda pair: dist(*pair))
        angle = atan2(b[1] - a[1], b[0] - a[0])
        f = Frame(pt.x, pt.y, angle, z, key=56000 + uid % 980)
        count += 1
        # Radius including the curb for the longest row is below 0.91 * safe.
        half = min(11.5, 0.681 * safe)
        if kind in ("warehouse", "industrial") or uid % 7 == 0:
            # Pairs of sloped patent-glazing bars with a raised ridge.
            for j in (-1, 1):
                g = f.child(0, j * 1.52)
                g.block(0, 0, -0.018, half * 2 + 0.16, 1.95, 0.253, DARK)
                for s in (-1, 1):
                    g.face(
                        (-half, 0, 0.568),
                        (half, 0, 0.568),
                        (half, s * 0.88, 0.235),
                        (-half, s * 0.88, 0.235),
                        GLASS,
                    )
                    g.rail((s * half, -0.88, 0.235), (s * half, 0, 0.568), 0.077, METAL)
                    g.rail((s * half, 0.88, 0.235), (s * half, 0, 0.568), 0.077, METAL)
                g.block(0, 0, 0.546, half * 2 + 0.094, 0.074, 0.051, METAL)
            continue
        # An offset lift overrun and one or two banks of mechanical plant.
        h = 0.67 if z < 13 else 1.46 + 0.21 * (uid % 5)
        side = 1 if uid % 2 else -1
        x = -0.55 * half * side
        f.block(x, 0, -0.033, 0.83 * half, 3.46, h, STONE if uid % 3 else METAL)
        f.block(x, 0, h - 0.04, 0.83 * half + 0.19, 3.63, 0.149, DARK)
        for j in range(min(4, int(half / 1.56))):
            y = side * (0.834 + j * 1.56)
            f.block(y, 0, -0.045, 1.367, 2.467, 0.978, METAL)
            for s in (-1, 1):
                f.block(y, s * 0.576, 0.935, 1.036, 0.967, 0.121, DARK)
        if half > 5.6:
            f.block(0, -1.707, 0.09, 1.36 * half, 0.358, 0.416, METAL)
    print(count, "inferred commercial roof installations")
