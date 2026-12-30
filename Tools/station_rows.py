"""Infill at existing station-side addresses. Match only outward-facing plots."""

from collections import Counter

import praed
import terraces
from bank_forms import AMBER, BLACK, ENAMEL, GLASS, GOLD, GREEN, RUBY
from lettering import glyphs
from park_edge import SITES, pane, sash
from park_fittings import hanging
from shapely import Point, STRtree
from shop_windows import shop
from wren import ASH, BRICK, BRONZE, IRON, LEAD, SHADE, TRIM

RETAIL = {
    "Praed Street",
    "London Street",
    "Spring Street",
    "Craven Road",
    "Queensway",
    "Wilton Road",
    "Victoria Street",
    "Buckingham Palace Road",
    "Vauxhall Bridge Road",
    "Craven Terrace",
    "Leinster Terrace",
}
RESIDENTIAL = {"Sussex Gardens", "Westbourne Terrace", "Chilworth Street", "Gloucester Terrace"}
OMIT = (
    set(SITES)
    | set(praed.SITES)
    | set(praed.NEIGHBOURS)
    | {
        107160897,
        219800264,
        140328710,
        170332136,
        451259201,
        107063630,
        16409717,
        130385024,
        130873534,
        307895771,
    }
)


def fitout(f, w, h, shopfront, style, label):
    # An uninterrupted backing masks the old procedural window field. All
    # reveals, transoms and sills follow the new pitch, including attic lights.
    course = BRICK if style == 1 else SHADE if style == 3 else ASH
    f.block(-0.043, 0, 0.061, 0.127, w - 0.016, h - 0.07, course)
    t = f.child(-0.114, 0)
    bays = max(2, round(w / (2.28 if style == 3 else 2.83)))
    pitch = w / bays
    levels = max(1, round((h - 4.29) / 3.37))
    step = (h - 4.39) / levels
    for j in range(levels):
        z = 4.35 + j * step
        for i in range(bays):
            y = (i + 0.5) * pitch - w / 2
            if style == 3:
                pane(t, -0.039, y, z + 0.398, pitch - 0.393, step - 0.793)
                t.block(-0.118, y, z + 0.352, 0.261, 0.071, step - 0.697, BRONZE)
                t.block(-0.108, y, z + 0.383, 0.234, pitch - 0.25, 0.13, LEAD)
                pane(t, -0.073, y, z + step - 0.896, pitch - 0.391, 0.083, IRON)
            else:
                width = min(pitch * 0.564, 1.46)
                sill = 0.39 + 0.086 * j
                sash(
                    t,
                    y,
                    z + sill,
                    width,
                    step - sill - (0.881 if j == 0 else 0.598),
                    2 if style == 0 and j == 0 else int(style != 1 and j == 0),
                )
        if style != 1 or j == 0:
            t.block(-0.067, 0, z - 0.145, 0.21, w, 0.132, TRIM)
    if style != 3:
        t.block(0.02, w * 0.5 - 0.116, 0.211, 0.204, 0.099, h - 0.225, IRON)
        t.block(-0.125, 0, h - 0.37, 0.318, w, 0.165, TRIM)
        t.block(0.096, 0, h - 0.168, 0.445, w, 0.588, course)
        t.block(0.052, 0, h + 0.414, 0.63, w, 0.135, LEAD)
        if style == 1:
            for i in range(bays):
                y = (i + 0.5) * pitch - w / 2
                t.block(-0.177, y, 4.371, 0.458, 1.72, 0.109, ASH)
                t.block(-0.387, y, 5.092, 0.054, 1.69, 0.066, IRON)
                for k in range(-5, 6):
                    pane(t, -0.39, y + k * 0.158, 4.48, 0.029, 0.63, IRON)
    if shopfront:
        finish = [BLACK, ENAMEL, RUBY, BRONZE, GREEN, BLACK][f.key % 6]
        finish = {
            "BLANK STREET COFFEE": AMBER,
            "MIHBAJ": BLACK,
            "BRITISH COLLECTIONS": ENAMEL,
            "CLEOPATRA UK": RUBY,
            "BELLA ITALIA": GREEN,
            "TASTE OF INDIA": RUBY,
            "HYDE VAPES": BLACK,
        }.get(label, finish)
        shop(
            t,
            w - 0.13,
            label,
            finish,
            style != 3 and label not in {"BLANK STREET COFFEE", "HYDE VAPES", "MIHBAJ"},
        )
        if label and w >= 5.01:
            brief = "".join(q[0] for q in label.split() if q[0].isalpha())[:2]
            hanging(t.child(-0.763, -w / 2 + 0.16, z=3.84), brief or None)
    else:
        # Raised entrance and fanlight, low front rail with a gap at the door.
        t.block(-0.384, 0, 4.047, 0.838, w, 0.211, TRIM)
        for i in range(bays):
            y = (i + 0.5) * pitch - w / 2
            if i == 0:
                pane(t, -0.046, y, 0.183, 1.32, 3.181, BLACK)
                pane(t, -0.061, y, 2.726, 1.196, 0.49, GLASS)
                t.block(-0.116, y, 2.612, 0.214, 1.411, 0.127, ASH)
                t.block(-0.091, y - 0.38, 1.26, 0.11, 0.085, 0.369, GOLD)
                for s in (-1, 1):
                    t.block(-0.126, y + s * 0.733, 0.161, 0.278, 0.162, 3.35, TRIM)
                t.block(-0.318, y, 3.413, 0.741, 1.861, 0.222, TRIM)
                t.block(-0.391, y, 0.164, 0.826, 1.786, 0.144, SHADE)
            else:
                sash(t, y, 0.856, 1.287, 2.486)
                t.block(-0.783, y, 1.147, 0.069, pitch, 0.071, IRON)
                for k in range(11):
                    t.block(-0.783, y + pitch * (k / 11 - 0.499), 0.168, 0.034, 0.034, 1.03, IRON)


def draw(tile, plots, lines, points):
    shops = points["shops"]
    tree = STRtree([Point(x, y) for x, y, _ in shops])
    counts = Counter()
    used = set()
    from fleet import rect

    paths = STRtree([c for _, _, c in lines if not c.is_closed])
    for road, index, f, w, dist in terraces.candidates(plots, lines, RETAIL | RESIDENTIAL):
        way, _, h = tile["plots"][index]
        if not 8.5 <= h < 29 or way in OMIT:
            continue
        if road == "Gloucester Terrace" and not 397 < f.y < 586:
            continue
        # The public front may have a mews crossing its opposite end.
        if len(paths.query(rect(f, -0.57, 0, 1.31, w), predicate="dwithin", distance=1.066)):
            continue
        label = None
        retail = road in RETAIL
        near = tree.query(Point(f.x, f.y), predicate="dwithin", distance=8.8)
        for k in sorted(near, key=lambda j: (shops[j][0] - f.x) ** 2 + (shops[j][1] - f.y) ** 2):
            x, y, name = shops[k]
            u = (x - f.x) * f.c + (y - f.y) * f.s
            v = (y - f.y) * f.c - (x - f.x) * f.s
            if k in used or not retail or not -0.93 < u < 7.5 or abs(v) > w * 0.49:
                continue
            label = name.upper().replace("'", "").replace("&", " AND ")
            label = " ".join(label.split())
            if not all(c in glyphs for c in label) or len(label) > 20:
                label = None
            if label:
                used.add(k)
                break
        if not label and road in RETAIL:
            # A restaurant point is not evidence for a whole row of invented shops.
            continue
        retail = bool(label)
        f.key = 61700 + (way * 13 + round(f.x * 7) + round(f.y * 11)) % 253
        style = (
            0
            if road in RESIDENTIAL
            else (
                3
                if road == "Victoria Street" or (h > 19.4 and way % 4 == 1)
                else 1
                if way % 3 == 1
                else 2
                if way % 4
                else 0
            )
        )
        fitout(f, w, h, retail, style, label)
        counts[road] += 1
        if label:
            print("Shop", way, round(f.x, 1), round(f.y, 1), label, flush=True)
    print(
        "Station sides", sum(counts.values()), "including", len(used), "shopfronts", dict(counts), flush=True
    )
