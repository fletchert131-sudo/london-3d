"""Local coordinate frame for a group of panes. The geometry retains the original collision surfaces."""

import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from shapely import Point, STRtree

root = Path(__file__).resolve().parents[1] / "Model"
units = []
FIRST = 62500
# Room styles. Known uses take priority over a mixed assortment.
USES = [
    (
        "COFFEE",
        "COFFEE",
        "CAFE",
        "CAFFE",
        "ESPRESSO",
        "BLANK STREET",
        "PRET",
        "TEA",
        "STARBUCKS",
        "COSTA",
        "TWG TEA",
    ),
    ("PLAYBILL", "FINE PRINT", "ANTIQUE MAPS", "GALLERY", "BOOK", "STATIONER", "FOYLES", "DAUNT", "NEWS", "PAPER"),
    ("TAILOR", "LEATHER", "FASHION", "SHOE", "CLOTH", "LOUBOUTIN", "BURBERRY", "BALENCIAGA"),
    ("ARMS", "WINE", "PUB", "TAVERN", "ALE HOUSE", "BREW", "DISTILL", "WHISK", "VINTNER"),
    ("BAKE", "BREAD", "PASTRY", "GREGGS", "CAKE", "CHOCOLATE", "PATISS", "BOULANGER", "DONUT", "BAGEL"),
    ("BOOTS", "PERFUME", "WATCH", "CHEMIST", "JEWEL", "PHARMA", "APOTHEC", "BEAUTY", "OPTIC", "COSMETIC"),
    ("FLORIST", "FLOWER", "GARDEN CENTRE", "BLOOM"),
    (
        "SCOTTS",
        "BRASSERIE",
        "GRILL",
        "AUBAINE",
        "PIZZA",
        "RESTAURANT",
        "INDIA",
        "ITALIA",
        "TANDOOR",
        "KITCHEN",
        "SUSHI",
        "RAMEN",
        "BURGERS",
    ),
]


@lru_cache(None)
def locations():
    places = json.loads((root / "trades.json").read_bytes())
    return places, STRtree([Point(x, y) for _, x, y, _ in places])


def nearby(f, w):
    places, tree = locations()
    point = Point(*f.p(2.4, 0)[:2])
    hits = tree.query(point, predicate="dwithin", distance=6.8)
    for i in sorted(hits, key=lambda i: (point.distance(tree.geometries[i]), i)):
        osm, x, y, k = places[i]
        u = (x - f.x) * f.c + (y - f.y) * f.s
        v = (y - f.y) * f.c - (x - f.x) * f.s
        if -0.45 < u < 7.85 and abs(v) < min(5.4, w * 0.49):
            return osm, k
    return 0, None


def room(f, w, source, label=None, default=None, recess=0, height=3.2):
    """Glazing across a door and its neighbouring sashes shares one projection."""
    i = FIRST + len(units)
    if i >= 65515:
        raise ValueError("Shop index exceeds its reserved range")
    label = (label or "").upper()
    seed = (int(f.x * 91) ^ int(f.y * 53) ^ int(f.key) * 65537) & 0xFFFFFFFF
    node, match = nearby(f, w)
    trade = next((kind for kind, words in enumerate(USES) if any(s in label for s in words)), None)
    if trade is None:
        trade = match if match is not None else default
    else:
        node = 0
    if trade is None:
        trade = (2, 7, 1, 0, 4, 6, 3, 5)[(seed * 2654435761 >> 13) % 8]
    variant = (seed >> 4) & 1
    neighbours = {
        (u["kind"], u["variant"])
        for u in units
        if (u["origin"][0] - f.x) ** 2 + (u["origin"][1] - f.y) ** 2 < 12**2
    }
    if source == "Harrods":
        # Two provisional West End rooms on the return of Fitzroy Square
        # were retired. Keep the approved Harrods stock sequence.
        ordinal = len(units) + (2 if i >= 63292 else 0)
        node, trade = 0, (2 if ordinal % 3 else 5)
    if not node and not label and source != "Harrods":
        choices = (2, 5, 2, 0, 7) if source == "Regent Street" else (trade, 7, 2, 0, 1, 3, 6, 4, 5)
        used = {k for k, v in neighbours}
        if trade in used:
            trade = next((k for k in choices if k not in used), trade)
    if (trade, variant) in neighbours:
        variant ^= 1
    units.append(
        dict(
            id=i,
            group=source,
            origin=[round(f.x, 4), round(f.y, 4)],
            axis=[round(f.s, 7), round(-f.c, 7)],
            width=round(w, 3),
            height=height,
            kind=int(trade),
            variant=variant,
            node=node,
            label=label,
            depth=recess,
        )
    )
    return f.child(0, 0, key=i)


def pane(f, x, y, z, w, h):
    a, b = y - w * 0.5, y + w * 0.5
    f.face((x, b, z), (x, a, z), (x, a, z + h), (x, b, z + h), 120)


def bead(f, x, y, z, w, h, metal, wood):
    # Two narrow mitred reveals with a recessed gasket and a bullnose sill.
    if w < 0.34 or h < 0.75:
        return
    for s in (-1, 1):
        u = y + s * (w * 0.5 - 0.018)
        f.block(x - 0.016, u, z, 0.055, 0.037, h, wood)
        f.block(x - 0.031, u - s * 0.022, z, 0.027, 0.011, h, metal)
        f.block(x - 0.026, y, z + (h - 0.026 if s == 1 else 0), 0.081, w, 0.025, metal)
    f.block(x - 0.05, y, z - 0.019, 0.133, w, 0.025, wood)


# Named premises take precedence over a nearby POI across the dividing wall.
# A service desk or a grocer is a better fit than arbitrary bar or pastry stock.
SIGNS = {
    10: ["SUTTONS", "KIMAI", "WATCH", "JEWEL", "BREITLING", "SAMER HALIMEH", "PRAGNELL", "MONICA VINADER"],
    0: ["KRISPY", "JUICE", "SNACKS", "BURGER KING", "PAUL", "WAFFLE"],
    1: ["SCRIBBLER", "RYMAN", "FABRIANO", "MONOCLE"],
    2: ["DRY CLEAN", "JEEVES", "CANCER RESEARCH", "OCTAVIA FOUNDATION", "A.SOCIETY"],
    3: ["EUROCAVE", "EL VINO", "THE OLD BELL", "TIPPERARY"],
    4: ["PIERRE MARCOLINI", "HOTEL CHOCOLAT", "VENCHI"],
    5: [
        "HAIR",
        "BARBER",
        "BILLI CURRIE",
        "SALON",
        "BLOOBLOOM",
        "PRAGNELL",
        "ESTHETIQUE",
        "R.W. WOLF",
        "KIMAI",
        "SAMER HALIMEH",
        "MONICA VINADER",
        "POLISH THE PRETTY",
        "DR POWER",
    ],
    7: ["ITSU", "ZIZZI", "WASABI", "KOKORO", "MCDONALDS"],
    8: [
        "HARDWARE",
        "WILLIAM HILL",
        "JENNINGSBET",
        "MOBILE",
        "CARPHONE",
        "CITCO",
        "VODAFONE",
        "SURVEYORS",
        "CENTRAL WASH",
        "EXCHANGE",
        "VAPES",
        "PURE ELECTRIC",
        "NIWAKI",
        "GLAMARAMA",
        "SOUVENIR",
        "BRITISH COLLECTIONS",
        "BRITANNIA GIFTS",
        "PRETTY PAWS",
        "LONDON STORE",
    ],
    9: [
        "NISA LOCAL",
        "SAINSBURYS",
        "BUDGENS",
        "EUROPAFOOD",
        "ALLDAY",
        "TESCO",
        "MINIMARKET",
        "FOODS",
        "PANTRY",
        "FOOD AND WINE",
        "POUND SHOP",
        "BAYLEY AND SAGE",
    ],
}


def choose_stock():
    for u in units:
        if u["group"] == "Harrods" and u["kind"] == 5:
            u.update(kind=10)
        for k, words in SIGNS.items():
            if any(word in u["label"] for word in words):
                u.update(kind=k, node=0)
                break


def write():
    import struct

    choose_stock()
    counts = Counter(a["group"] for a in units)
    print(
        "Retail elevations",
        len(units),
        dict(counts),
        "local trade matches",
        sum(bool(a["node"]) for a in units),
        flush=True,
    )
    (root / "fronts.json").write_text(json.dumps(units, ensure_ascii=False, separators=(",", ":")) + "\n")
    with (root / "fronts.bin").open("wb") as out:
        for a in units:
            out.write(
                struct.pack(
                    "<8f",
                    *a["origin"],
                    *a["axis"],
                    a["width"],
                    a["height"],
                    2 * a["kind"] + a["variant"],
                    a["depth"],
                )
            )
