"""Anchor the high-street shop system to mapped trades and street-facing wall segments."""

import gzip
import json
import struct
import unicodedata
import zlib
from collections import Counter, defaultdict
from math import atan2, dist

import numpy as np
import shapely as sh
from bank_forms import Frame
from district import MOTOR, data, envelope, limits
from lettering import glyphs, letters
from mesh import root
from retail import USES
from shop_map import TRADE

PRIORITY = (
    "Brixton Road",
    "Brixton Hill",
    "Coldharbour Lane",
    "Mare Street",
    "Hackney Road",
    "Kilburn High Road",
    "Fulham Road",
    "Fulham Palace Road",
    "Stratford High Street",
    "George Street",
    "High Street",
    "Putney High Street",
    "Electric Avenue",
    "Atlantic Road",
    "Northcote Road",
    "Camden High Street",
    "Upper Street",
    "Holloway Road",
    "New Cross Road",
    "Greenwich Church Street",
    "Kingsland Road",
    "Tottenham Court Road",
    "Euston Road",
    "Pentonville Road",
    "Bethnal Green Road",
    "Kings Road",
    "King's Road",
    "Church Street",
    "The Broadway",
    "High Street Wimbledon",
    "Arthur Road",
    "Dalston Lane",
    "Broadway Market",
    "Stoke Newington Church Street",
    "Wandsworth Road",
    "Clapham High Street",
    "Chalk Farm Road",
    "Portobello Road",
    "Hammersmith Road",
    "Brick Lane",
    "Columbia Road",
    "Shoreditch High Street",
    "Victoria Park Road",
    "Upper Richmond Road",
    "Battersea Park Road",
    "Walworth Road",
    "Lordship Lane",
)
TYPES = {
    **TRADE,
    "fabric": 2,
    "cafe": 0,
    "coffee": 0,
    "books": 1,
    "stationery": 1,
    "shoes": 2,
    "clothes": 2,
    "tailor": 2,
    "pub": 3,
    "bar": 3,
    "bakery": 4,
    "confectionery": 4,
    "chemist": 5,
    "jewelry": 5,
    "cosmetics": 5,
    "optician": 5,
    "florist": 6,
    "greengrocer": 6,
    "restaurant": 7,
    "fast_food": 7,
}
FIRST = 26000


def labels(text):
    s = unicodedata.normalize("NFKD", text.upper().replace("&", " AND "))
    return " ".join("".join(c for c in s if c in glyphs).split())


# Complete hand-built displays in Camden and at the Electric Cinema.
# Suppress the extra frontage only after the trade has matched its plot,
# so that the shop cannot spill over onto a neighbouring building.
BESPOKE = {
    955830227,
    955830229,
    955830218,
    955830224,
    955830219,
    955830220,
    955830221,
    357556094,
    357556136,
}


def fits_shop(row):
    # Back panel starts at 0.14 m and rises 4.17 m. Keep its top under the eaves.
    return envelope(row)[0] >= 4.32


def carriageways():
    """Use both packed road triangles including junction mitres and end caps."""
    blocks = []
    for path in sorted((root / "Model/Outer").glob("streets-*.bin")):
        with path.open("rb") as stream:
            magic, n, m, _ = struct.unpack("<4sIII", stream.read(16))
            assert magic == b"LND2"
            xyz = np.fromfile(stream, "<f4", count=3 * n).reshape(-1, 3)
            faces = np.fromfile(stream, "<u4", count=3 * m).reshape(-1, 3)
            tags = np.fromfile(stream, "<u4", count=m)
        # Exclude cycle tracks. Include service roads.
        selected = faces[((tags & 255) == 104) & (xyz[faces[:, 0], 2] > 0.135)]
        blocks.append(xyz[selected, :2])
    return sh.STRtree(sh.polygons(np.concatenate(blocks)))


def clear_shop(index, f, width, depth):
    edge = width * 0.5 + 0.04
    corners = [
        f.p(x, y)[:2]
        for x, y in [(0, edge), (-depth, edge), (-depth, -edge), (0, -edge)]
    ]
    return not len(index.query(sh.Polygon(corners), predicate="dwithin", distance=0.06))


def frontages(index):
    db = data()
    exclude, mask = limits()
    roads = [row for row in db["roads"] if row[3] in MOTOR or row[3] == "pedestrian"]
    network = sh.STRtree([sh.LineString(q[1]) for q in roads])
    # Skip remote outlets and interiors of retail centres. No assignment to a back wall
    # just because a coordinate is closer to it than the pavement.
    outlets = []
    for k, x, y, t, n in db["points"]:
        if k == "shop" and not sh.contains_xy(mask, x, y):
            outlets.append((x, y, t, n))
    points = sh.points([(x, y) for x, y, *_ in outlets])
    nearest = {}
    for point, road in zip(*network.query_nearest(points, all_matches=True)):
        if point not in nearest or (roads[road][0], road) < (
            roads[nearest[point]][0],
            nearest[point],
        ):
            nearest[point] = road
    shopIndex = sh.STRtree(points)
    candidates = []
    for row in db["buildings"]:
        i, r, h, l, k, n, m, shape, addr = row
        if i in exclude or k in (
            "church",
            "school",
            "university",
            "hospital",
            "stadium",
            "train_station",
            "theatre",
            "industrial",
        ):
            continue
        if not fits_shop(row):
            continue
        candidates.append(row)
    choices = {}
    for start in range(0, len(candidates), 12000):
        batch = candidates[start : start + 12000]
        geoms = [sh.Polygon(row[1][0]) for row in batch]
        pairs = shopIndex.query(geoms, predicate="dwithin", distance=3.25)
        for j, pidx in zip(*pairs):
            row = batch[j]
            g = geoms[j]
            shop = points[pidx]
            idx = nearest[pidx]
            rd = network.geometries[idx]
            line = roads[idx]
            rname = line[4]
            distToRoad = rd.distance(shop)
            if distToRoad > 24 or distToRoad < 2:
                continue
            target = rd.interpolate(rd.project(shop))
            coords = list(g.exterior.coords)
            sign = 1 if g.exterior.is_ccw else -1
            inside = g.contains(shop)
            for a, b in zip(coords, coords[1:]):
                length = dist(a, b)
                if length < 3.13:
                    continue
                u, v = (b[0] - a[0]) / length, (b[1] - a[1]) / length
                nx, ny = sign * v, -sign * u
                setback = (target.x - a[0]) * nx + (target.y - a[1]) * ny
                if setback < line[2] + 0.93 or setback > line[2] + 15:
                    continue
                offset = (shop.x - a[0]) * u + (shop.y - a[1]) * v
                if offset < -0.65 or offset > length + 0.65:
                    continue
                back = -(shop.x - a[0]) * nx - (shop.y - a[1]) * ny
                if not -3.3 < back < 14:
                    continue
                drift = abs((target.x - shop.x) * u + (target.y - shop.y) * v)
                if drift > max(3.0, 0.63 * distToRoad):
                    continue
                score = (
                    abs(back)
                    + drift * 0.78
                    + (0 if inside else 2.8)
                    + (2 if min(offset, length - offset) < 1 else 0)
                )
                if pidx in choices and score >= choices[pidx][0]:
                    continue
                choices[pidx] = (
                    score,
                    (row[0], tuple(a), tuple(b)),
                    offset,
                    length,
                    rname,
                    (nx, ny),
                )
    grouped = defaultdict(list)
    for i, (_, key, *arg) in choices.items():
        grouped[key].append((*arg, outlets[i]))
    for key, items in sorted(grouped.items()):
        uid, a, b = key
        if uid in BESPOKE:
            continue
        slots = sorted(items)
        taken = 0
        for j, (offset, length, road, (nx, ny), (x, y, kind, text)) in enumerate(slots):
            end = (
                length
                if j == len(slots) - 1
                else min(length, (offset + slots[j + 1][0]) * 0.5)
            )
            if end - taken < 3.12:
                continue
            width = min(10.2, end - taken - 0.19)
            middle = min(
                end - width * 0.5 - 0.09, max(taken + width * 0.5 + 0.09, offset)
            )
            taken = middle + width * 0.5 + 0.095
            cx, cy = [a[j] + (b[j] - a[j]) * middle / length for j in (0, 1)]
            angle = atan2(-ny, -nx)
            f = Frame(cx, cy, angle)
            # A corner may have less space at the end of the bay than in the centre.
            # Keep the doorway centred while reducing width on constrained plots.
            depth = 0.73 if road in PRIORITY else 0.29
            while width >= 2.92 and not clear_shop(index, f, width, depth):
                width -= 0.48
            if width >= 2.92:
                yield cx, cy, angle, width, road, kind, text


def palette():
    # Preserve the original Boroughs colour and door choices at their
    # millimetre anchor, independent of subsequent buffer renumbering.
    with gzip.open(root / "Model/outer-palette.json.gz") as fp:
        return {tuple(xy): FIRST + i for i, xy in enumerate(json.load(fp))}


def design(anchors, x, y):
    xy = (round(round(x, 3) * 1000), round(round(y, 3) * 1000))
    return anchors.get(xy, zlib.crc32(struct.pack("<ii", *xy)))


def room_code(seed, flags):
    # The packed window slot can move. Keep the same lighting and crop at
    # its anchor. All integers below 2**24 survive the float32 upload.
    assert flags in (0, 2)
    return (max(1, seed & 0x3FFFFF) << 2) | flags


def run():
    anchors = palette()
    units = []
    packed = bytearray()
    signed = 0
    index = carriageways()
    for x, y, a, w, road, k, text in frontages(index):
        key = len(units) + FIRST
        assert key < 48000
        f = Frame(x, y, a, key=key)
        seed = design(anchors, x, y)
        sign = labels(text)
        style = TYPES.get(
            k,
            next(
                (i for i, words in enumerate(USES) if any(s in sign for s in words)),
                (1, 2, 4, 5, 6)[seed % 5],
            ),
        )
        if k in (
            "tattoo",
            "hairdresser",
            "barber",
            "beauty",
            "massage",
            "laundry",
            "travel_agency",
            "estate_agent",
            "copyshop",
        ):
            style = (
                1 if k in ("tattoo", "travel_agency", "estate_agent", "copyshop") else 5
            )
        if any(
            word in sign for word in ("FABRICS", "SILK", "BRIDAL", "TAILOR", "TEXTILES")
        ):
            style = 2
        accent = 2 * style + (seed % 2)
        packed.extend(
            struct.pack(
                "<8f",
                x,
                y,
                f.s,
                -f.c,
                w,
                3.16,
                accent,
                room_code(seed, 2 if k == "tattoo" or "TATTOO" in sign else 0),
            )
        )
        units.append(
            [
                key,
                round(x, 3),
                round(y, 3),
                round(a, 5),
                round(w, 2),
                road,
                k,
                text,
                accent,
            ]
        )
        paint = (183, 185, 118, 124, 184, 188, 189)[(seed * 13 + style) % 7]

        def panel(y, z, width, h, depth, mat, f=f):
            l, r = y - width / 2, y + width / 2
            f.face(
                (-depth, l, z),
                (-depth, r, z),
                (-depth, r, z + h),
                (-depth, l, z + h),
                mat,
            )

        # Outside faces only for low-cost stile and transom overlays on the larger network.
        panel(0, 0.14, w, 4.17, 0.07, paint)
        panel(0, 0.45, w - 0.32, 2.6, 0.102, 88)
        panel(0, 3.13, w, 0.85, 0.22, paint)
        # Avoid running the stone stallriser across the entrance.
        door = min(w * 0.5 - 0.76, 1.86) * (1 if seed % 2 else -1)
        bays = [(-w * 0.5, door - 0.58), (door + 0.58, w * 0.5)]
        for lo, hi in bays:
            if hi - lo > 0.12:
                panel((lo + hi) * 0.5, 0.38, hi - lo, 0.092, 0.24, 118)
        panel(0, 3.03, w, 0.097, 0.244, 118)
        panel(0, 2.48, w, 0.064, 0.166, 124)
        panel(0, 3.97, w, 0.126, 0.252, 114)
        panel(door, 0.181, 1.12, 2.24, 0.132, 88)
        for j in (-1, 1):
            panel(j * (w * 0.5 - 0.1), 0.154, 0.205, 3.84, 0.236, paint)
            panel(door + j * 0.557, 0.165, 0.085, 2.36, 0.19, paint)
        for j in range(1, int(w / 1.51)):
            shift = (j / int(w / 1.51) - 0.5) * w
            if abs(shift - door) > 0.65:
                panel(shift, 0.443, 0.054, 2.6, 0.157, paint)
        if 1 < len(sign) <= 24:
            h = min(0.416, w * 0.79 / (len(sign) * 0.896))
            letters(
                f,
                sign,
                -0.242,
                0,
                3.55 - h * 0.5,
                min(w * 0.79, h * len(sign) * 0.91),
                h,
                119 if seed % 5 == 0 else 128,
                weight=0.126,
            )
            signed += 1
        # A kick plate, latch stile and transom read in silhouette from the
        # opposite pavement even on side roads without detailed joinery.
        pull = door + (0.384 if door < 0 else -0.384)
        panel(door, 0.17, 1.056, 0.187, 0.187, paint)
        panel(door, 2.318, 1.058, 0.105, 0.186, paint)
        panel(pull, 0.93, 0.051, 0.511, 0.214, 119)
        if road in PRIORITY:
            for j in (-1, 1):
                f.block(-0.136, j * (w * 0.5 - 0.113), 0.173, 0.296, 0.21, 3.084, paint)
                f.block(-0.183, j * (w * 0.5 - 0.113), 2.991, 0.356, 0.258, 0.164, 118)
                f.block(-0.177, door + j * 0.566, 0.152, 0.178, 0.089, 2.32, 118)
            f.block(-0.233, pull, 0.921, 0.048, 0.048, 0.547, 119)
            for foot in (0.958, 1.412):
                f.block(-0.198, pull, foot, 0.105, 0.039, 0.029, 119)
            f.block(-0.202, door, 0.133, 0.344, 1.084, 0.056, 114)
            f.block(-0.509, door, 0.137, 0.405, 0.918, 0.018, 124)
            # Recessed timber panels and the small bead under each sill.
            for lo, hi in bays:
                span = hi - lo
                if span < 0.47:
                    continue
                f.block(-0.177, (lo + hi) / 2, 0.37, 0.296, span, 0.103, 114)
                count = max(1, round(span / 1.186))
                for pane in range(count):
                    pos = lo + (pane + 0.5) * span / count
                    panel(pos, 0.176, span / count - 0.117, 0.171, 0.129, 124)
                    panel(pos, 0.201, span / count - 0.168, 0.12, 0.142, paint)
            if w > 4.2:
                # Transom lights and brackets under the projecting cornice.
                for j in range(1, int(w / 0.52)):
                    panel(
                        w * (j / int(w / 0.52) - 0.5), 2.53, 0.026, 0.511, 0.16, paint
                    )
                for j in (-1, 1):
                    f.block(-0.257, j * (w / 2 - 0.138), 3.768, 0.238, 0.17, 0.221, 118)
            f.block(-0.221, 0, 3.984, 0.463, w + 0.05, 0.147, paint)
            f.block(-0.145, 0, 3.071, 0.259, w, 0.12, 118)
            if style in (0, 3, 4, 6, 7):
                depth = 0.94 if w < 5 else 1.32
                while depth > 0.73 and not clear_shop(index, f, w, depth):
                    depth = max(0.73, depth - 0.20)
                for j in range(11):
                    y0 = w * (j / 11 - 0.5)
                    y1 = y0 + w / 11
                    mat = paint if j % 2 or seed % 3 else 128
                    f.face(
                        (-0.207, y0, 3.052),
                        (-depth, y0, 2.75),
                        (-depth, y1, 2.75),
                        (-0.207, y1, 3.052),
                        mat,
                    )
                    f.face(
                        (-depth, y0, 2.75),
                        (-depth, y0, 2.61),
                        (-depth, y1, 2.61),
                        (-depth, y1, 2.75),
                        mat,
                    )
    (root / "Model/Outer/rooms.bin").write_bytes(packed)
    (root / "Model/outer-fronts.json").write_text(
        json.dumps(units, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
    print(
        len(units),
        "shopfronts,",
        signed,
        "signs",
        Counter(x[5] for x in units).most_common(10),
    )
