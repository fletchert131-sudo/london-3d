"""Street-facing elevations on the existing footprint edges. Local X runs into the plot."""

from collections import Counter
from math import atan2, hypot

import park_fittings as fittings
import parlours
from bank_forms import Frame
from shapely import LineString, Point, STRtree
from shapely.geometry.polygon import orient
from wren import ASH, BRICK, IRON, LEAD, SHADE, TRIM

STUCCO = {
    "Ennismore Gardens",
    "Princes Gate",
    "Princes Gardens",
    "Queen's Gate",
    "Queen's Gate Terrace",
    "Stanhope Terrace",
    "Lancaster Gate",
    "Beaufort Gardens",
    "Lowndes Square",
    "Chester Square",
    "Eaton Square",
    "Belgrave Square",
    "Belgrave Place",
    "Hyde Park Gardens",
    "Westbourne Terrace",
    "Sussex Gardens",
    "Kensington Gore",
    "Queen's Gate Place",
    "Gloucester Road",
    "Wilton Crescent",
}
SHOPS = {
    "Beauchamp Place",
    "Brompton Road",
    "Knightsbridge",
    "Exhibition Road",
    "Mount Street",
    "South Audley Street",
    "Marylebone High Street",
    "Motcomb Street",
    "Connaught Street",
    "Bute Street",
    "Chiltern Street",
    "Shepherd Market",
    "George Street",
    "Elizabeth Street",
}
GEORGIAN = {
    "Baker Street",
    "Seymour Street",
    "Upper Brook Street",
    "Harley Street",
    "Wimpole Street",
    "Grosvenor Street",
    "Brook Street",
    "Manchester Square",
    "Montagu Square",
    "Bryanston Square",
    "Gloucester Place",
    "Charles Street",
    "Seymour Place",
    "Duke Street",
    "Queen Anne Street",
}


def candidates(plots, lines, streets=None):
    use = streets or SHOPS | STUCCO | GEORGIAN
    roads = [(n, w, q) for n, w, q in lines if n in use]
    tree = STRtree([q for _, _, q in roads])
    walls = STRtree(plots)
    for i, p in enumerate(plots):
        if p.geom_type != "Polygon" or p.area < 42 or p.area > 2750:
            continue
        if not len(tree.query(p, predicate="dwithin", distance=19)):
            continue
        points = list(orient(p.simplify(0.09)).exterior.coords)
        for a, b in zip(points, points[1:]):
            span = hypot(b[0] - a[0], b[1] - a[1])
            if span < (3.92 if streets else 5.98) or span > (73 if streets else 51):
                continue
            f = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[0] - a[0], a[1] - b[1]))
            mid = Point(f.x, f.y)
            n, w, q = roads[tree.nearest(mid)]
            dist = q.distance(mid)
            if (
                dist - w < (1.6 if streets or n in SHOPS else 2.48)
                or dist > 21
                or q.distance(Point(*f.p(-4, 0)[:2])) > dist - 3.7
            ):
                continue
            if not all(p.contains(Point(f.p(1, u * span)[:2])) for u in (-0.42, 0.42)):
                continue
            segment = LineString([f.p(-0.9, u * span)[:2] for u in (-0.46, 0.46)])
            if len(walls.query(segment, predicate="dwithin", distance=0.6)):
                continue
            if segment.distance(q) < w + 0.48:
                continue
            count = max(1, round(span / (6.53 if streets else 8.7)))
            for j in range(count):
                m = f.child(0, span * ((j + 0.5) / count - 0.5))
                yield n, i, m, span / count, dist


def silhouette(f, width, h, style):
    e = width / 2
    stone = TRIM if style == 1 else ASH
    # Lead cappings and masonry party walls cast readable long shadows from above.
    f.block(-0.125, 0, h - 0.28, 0.32, width, 0.28, stone)
    f.block(-0.065, 0, h, 0.26, width, 0.42, BRICK if style == 2 else stone)
    f.block(-0.065, 0, h + 0.42, 0.37, width, 0.082, LEAD)
    f.block(-0.085, 0, 3.67, 0.204, width, 0.18, stone)
    f.block(-0.058, -e + 0.12, 0.17, 0.12, 0.1, h - 0.42, IRON)
    if f.key % 3 == 0:
        return
    y = (e - 0.59) * (1 if f.key % 2 else -1)
    f.block(2.2, y, h, 1.42, 0.61, 1.53, BRICK if style == 2 else SHADE)
    f.block(2.2, y, h + 1.49, 1.53, 0.72, 0.16, stone)
    for u in (1.76, 2.17, 2.59):
        f.block(u, y, h + 1.64, 0.19, 0.19, 0.37, BRICK)


def frontages(tile, plots, lines, points):
    import unicodedata

    from lettering import glyphs

    shops = points["shops"]
    tree = STRtree([Point(x, y) for x, y, _ in shops])
    taken = set()
    names = []
    counts = Counter()
    # Select whole continuous runs rather than randomly picking houses.
    premium = {
        "Mount Street",
        "Chiltern Street",
        "Brompton Road",
        "Connaught Street",
        "Beauchamp Place",
        "Ennismore Gardens",
        "Queen's Gate Terrace",
        "Beaufort Gardens",
        "Chester Square",
        "Charles Street",
        "Upper Brook Street",
        "Montagu Square",
        "Elizabeth Street",
        "Kensington Gore",
        "Marylebone High Street",
        "South Audley Street",
        "Knightsbridge",
        "Motcomb Street",
        "Exhibition Road",
        "Bute Street",
        "Eaton Square",
        "Belgrave Square",
        "Wilton Crescent",
        "Harley Street",
    }
    scenes = []
    plaques = []
    for n, index, f, w, dist in candidates(plots, lines):
        key, _, h = tile["plots"][index]
        if not 10.8 <= h <= 25 or key in (54478457, 4266524, 120316250, 211484721, 26706806, 3848545):
            continue
        f.key = 29100 + (key * 7 + int(f.x * 11) + int(f.y * 5)) % 16200
        kind = 1 if n in STUCCO else 2 if n in SHOPS else 0
        if n in {"Westbourne Terrace", "Sussex Gardens"}:
            continue
        if n not in premium:
            silhouette(f, w, h, kind)
            counts["rooflines"] += 1
            continue
        sign = None
        if n in SHOPS:
            mid = Point(f.p(1.16, 0)[:2])
            k = tree.nearest(mid)
            x, y, name = shops[k]
            u = (x - f.x) * f.c + (y - f.y) * f.s
            v = (y - f.y) * f.c - (x - f.x) * f.s
            if k not in taken and -1.65 < u < 7.7 and abs(v) < w * 0.49:
                name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii").upper()
                name = name.replace("'", "").replace("&", " AND ")
                name = " ".join(name.split())
                if name != "TOPSHOP" and 2 <= len(name) <= 19 and all(ch in glyphs for ch in name):
                    sign = name
                    taken.add(k)
                    names.append(name)
        if sign:
            counts["matched signs"] += 1
            label = "".join(q[0] for q in sign.split() if q[0].isalpha())[:3]
            fittings.hanging(f.child(-0.62, -w / 2 + 0.18, 0, 3.49), label or None)
        if (sign or f.key % 8 == 3) and dist > 7.28:
            fittings.planter(f.child(-1.076, w / 2 - 0.56, 0, 0.125), bool(f.key % 3))
        if n not in SHOPS and not any(n == name and hypot(f.x - x, f.y - y) < 85 for name, x, y in plaques):
            from bank_forms import BLACK, ENAMEL, RED
            from lettering import letters

            addr = n.upper().replace("'", "")
            g = f.child(-0.492, -w * 0.5 + 1.495, 0, 3.816)
            f.block(-0.382, -w * 0.5 + 1.495, 3.818, 0.215, 2.51, 0.533, BLACK)
            g.block(-0.01, 0, 0.012, 0.025, 2.456, 0.488, ENAMEL)
            letters(g, addr, -0.029, 0, 0.228, 2.26, 0.162, BLACK)
            letters(
                g,
                "W1"
                if n in GEORGIAN
                else "SW1"
                if n in ("Chester Square", "Eaton Square", "Belgrave Square", "Wilton Crescent")
                else "SW3"
                if n == "Beaufort Gardens"
                else "SW7",
                -0.032,
                -0.925,
                0.079,
                0.339,
                0.098,
                RED,
            )
            plaques.append((n, f.x, f.y))
        parlours.facade(f, w, h, kind, sign)
        counts[n] += 1
        scenes.append([n, sign, f.x, f.y, f.a, w, h, dist])
    print("Elevations", len(scenes), dict(counts), flush=True)
    return scenes
