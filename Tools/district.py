"""Scenery in the same coordinates as the existing core. Areas are in square metres."""

import gc
import gzip
import importlib
import json
import math
from functools import lru_cache
from math import atan2, cos, hypot, pi, sin

import homes
import mesh
import shapely as sh
import surface_tags
from district_map import REGION
from mesh import box, cap, pieces, plan, poly, quad, root, shell, tri

LANDMARKS = (
    "battersea",
    "canary",
    "pancras",
    "wimbledon",
    "fulham",
    "stratford",
    "arsenal",
    "chelsea",
    "dome",
    "greenwich",
    "localities",
    "brockwell",
    "brixton",
    "kilburn",
    "loftus",
    "oval",
    "barnes",
    "lords",
    "marsh",
    "vauxhall",
    "wardian",
    "quayside",
    "electric",
    "stevenage",
    "bankquay",
    "stockwell",
    "eastbank",
    "parkside",
    "stockedge",
    "standard",
    "ranger",
    "corner",
    "dutch",
    "parkrow",
    "embassy",
    "pimlico",
)


@lru_cache(None)
def data():
    gc.disable()
    try:
        with gzip.open(root / "Model/districts.json.gz") as f:
            return json.load(f)
    finally:
        gc.enable()
        gc.collect()


@lru_cache(None)
def limits():
    excluded = set()
    masks = []
    for name in LANDMARKS:
        if not (root / "Tools" / (name + ".py")).exists():
            continue
        mod = importlib.import_module(name)
        excluded.update(getattr(mod, "EXCLUDE", ()))
        q = getattr(mod, "CLEARANCE", None)
        if q is not None:
            masks.append(q)
    clear = sh.union_all(masks)
    sh.prepare(clear)
    return excluded, clear


# These mapped structures support purpose-built fronts or roof gardens.
# The terrain survey predates several of these installations.
FITTED = {
    534219765,
    189241330,
    532616070,
    140129369,
    183373687,
    140144141,
    806991132,
    121750019,
    121750021,
    142371471,
    271641402,
    271641403,
    271641404,
    271641406,
    271641407,
    357556094,
    357556136,
    770558493,
    840995688,
    955830218,
    955830219,
    955830220,
    955830221,
    955830224,
    955830227,
    955830229,
}


@lru_cache(None)
def survey():
    with gzip.open(root / "Model/roof-survey.json.gz") as f:
        # Samples, P15, P40, P65, P90, roof direction, eaves, rise.
        return {
            uid: tuple(fields) for uid, *fields in json.load(f) if uid not in FITTED
        }


def measured(row):
    if row[2] or row[3]:
        return None
    return survey().get(row[0])


def mass(f):
    uid, r, h, levels, k, name, material, roof, street = f
    h = {
        534219765: 19,
        189241330: 9.9,
        532616070: 220,
        140129369: 27,
        183373687: 65,
        140144141: 68,
    }.get(uid, h)
    # The corner on Greswell Street has two full storeys beneath the ridge.
    # See the street photograph in Tests/Stevenage.md.
    if uid == 643505084 and not h and not levels:
        levels = 2
    v = (uid * 2654435761) % 65521
    cell = measured(f)
    if cell:
        h = cell[3] * 0.1
    small = k in {"house", "detached", "semidetached_house", "terrace", "bungalow"}
    office = k in {"office", "commercial", "hotel"}
    heavy = k in {
        "industrial",
        "warehouse",
        "service",
        "train_station",
        "transportation",
    }
    if not h:
        if not levels:
            if small:
                levels = 1 if k == "bungalow" else 2 + (v % 7 == 0)
            elif k in ("church", "cathedral", "mosque"):
                levels = 5
            elif k == "apartments":
                levels = 4 + v % 3
            elif heavy:
                levels = 1 + (v % 3 != 0)
            elif office:
                levels = 4 + v % 3
            else:
                levels = 2 + (v % 4 == 1) + (v % 11 == 0)
        h = levels * (3.61 if office else 4.42 if heavy else 3.06) + 0.68
    h = min(313, max(2.15, h))
    if material in ("glass", "mirror") or h > 55 and office:
        m = 36
    elif material in ("stone", "sandstone", "limestone", "plaster", "stucco"):
        m = 31
    elif material in ("brick", "brickwork"):
        m = 30
    elif material in ("concrete", "metal", "steel") or heavy:
        m = 34
    elif office or h > 36:
        m = (34, 36, 35, 33)[v % 4]
    elif small:
        m = (30, 30, 30, 31, 30, 32, 30)[v % 7]
    else:
        m = (30, 31, 33, 32, 30, 30, 34, 30, 31)[v % 9]
    return h, m, small


def terrace_height(b, c, z, cell):
    height = min(10.8, max(z, 6.85))
    crest = height + min(3.8, math.dist(b, c) * 0.245)
    if cell:
        if cell[5] > 0:
            height = cell[6] * 0.1
            crest = height + cell[7] * 0.1
        else:
            rise = min(
                3.8, math.dist(b, c) * 0.245, max(0.66, (cell[4] - cell[1]) * 0.131)
            )
            height = z - 0.65 * rise
            crest = height + rise

    return height, crest


def envelope(rec):
    """Resolved eaves and roof geometry for both walls and their attached shops."""
    i, r, h, _, k, _, _, shape, _ = rec
    z, m, small = mass(rec)
    key = 1000 + (i * 2654435761) % 46873
    f = r[0]
    # Measure the slope across the block, perpendicular to the ridge.
    slope = shape in ("gabled", "hipped", "pitched", "half-hipped") or (
        not shape
        and (small or k in ("yes", "residential") and key % 3)
        and 5.3 < z < 14.6
    )
    cell = measured(rec)
    profile = cell[5] if cell else 0
    if cell:
        if profile == -1 and not shape:
            slope = False
        if (
            profile > 0
            and shape in ("", "gabled", "hipped", "pitched", "half-hipped")
            and (small or k in ("residential", "apartments", "yes"))
            and z < 21
        ):
            slope = True
    roof = None
    # Many mapped streets are a single footprint spanning a row of houses.
    # Build bays across that long edge and a shared slate ridge with chimney stacks.
    if (
        len(r) == 1
        and len(f) == 4
        and k in ("yes", "terrace", "residential", "house")
        and 4.37 < z < 15
        and profile != -1
        and not shape
    ):
        a, b, c, d = f
        rotate = math.dist(a, b) < math.dist(a, d)
        if rotate:
            a, b, c, d = b, c, d, a
        w, depth = math.dist(a, b), math.dist(b, c)
        if (
            27 < w < 250
            and 6 < depth < 20.5
            and w > depth * 2.6
            and hypot(a[0] + c[0] - b[0] - d[0], a[1] + c[1] - b[1] - d[1]) < 2.5
        ):
            # Use a collective roof only when the fitted slope runs across
            # the short side. Keep conflicting surveys at the measured level.
            if profile == 0 or profile == (1 if rotate else 2):
                height, crest = terrace_height(b, c, z, cell)
                if h:
                    height, crest = z - min(crest - height, z * 0.31), z
                return height, m, key, None, (a, b, c, d, height, crest), cell
    if slope and len(r) == 1 and len(f) == 4:
        a, b, c, d = f
        w = hypot(b[0] - a[0], b[1] - a[1])
        depth = hypot(d[0] - a[0], d[1] - a[1])
        if (
            3.2 < min(w, depth)
            and max(w, depth) < 26
            and hypot(a[0] + c[0] - b[0] - d[0], a[1] + c[1] - b[1] - d[1]) < 1.45
        ):
            if profile == 2 or (profile <= 0 and w < depth):
                a, b, c, d = b, c, d, a
                w, depth = depth, w
            rise = min(3.15, w * 0.232, z * 0.31)
            if profile > 0:
                z, rise = cell[6] * 0.1, cell[7] * 0.1
            elif cell:
                rise = min(rise, max(0.51, (cell[4] - cell[1]) * 0.131))
                z -= rise * 0.65
            elif h:
                z -= rise
            roof = (a, b, c, d, rise)

    # At Crossrail Place the remaining 15.85 m are the garden and curved canopy in eastbank.
    if i == 281015404:
        z = 12.15
    return z, m, key, roof, None, cell


def fitted_plots():
    from kilnrow import EXCLUDE as kilburn_plots
    from narrowway import EXCLUDE as hackney_plots
    from warwick import EXCLUDE as warwick_plots
    from prima_houses import EXCLUDE as prima_plots
    from ovalvillage import EXCLUDE as gasworks
    from dulwich import EXCLUDE as dulwich_plots
    from lidoside import EXCLUDE as lido_pairs
    from boulevard import EXCLUDE as electric_boulevard
    from lordsview import EXCLUDE as lords_flats
    from ecoworld import EXCLUDE as embassy_flats
    from arcade import EXCLUDE as derry
    from heightstudy import EXCLUDE as towers
    from elephant import EXCLUDE as elephant

    return (
        kilburn_plots | prima_plots | gasworks | dulwich_plots | hackney_plots | warwick_plots
        | lido_pairs | electric_boulevard | lords_flats | embassy_flats | towers | elephant
        | derry  # Derry & Toms was clipped at the old boundary
    )


# The profile follows each uncut wall pair. A zero means no reassignment.
# The separate table leaves the mesh and all collision flags intact.
storeys = bytearray()


def profile(kind, levels, height):
    if kind in {"apartments", "house", "residential", "detached", "terrace",
                "semidetached_house", "bungalow", "dormitory"}:
        group = 1
    elif kind in {"office", "commercial", "civic", "public", "government"}:
        group = 2
    elif kind in {"service", "shed", "storage_tank", "garage", "garages",
                  "industrial", "warehouse", "roof", "electricity", "transformer_tower"}:
        group = 3
    elif kind in {"retail", "supermarket", "kiosk", "shop"}:
        group = 4
    elif kind in {"college", "school", "university", "hospital", "kindergarten"}:
        group = 5
    elif kind in {"hotel", "hostel"}:
        group = 6
    elif kind in {"church","cathedral","chapel","mosque","synagogue","religious",
                  "ruins","stadium","train_station","transportation","bridge"}:
        return 0
    else:
        group = 0
    # Use building:levels for a whole storey count when plausible under the
    # eaves. Zero preserves uncertainty and enables a height-based estimate.
    floors=0
    if 1<=levels<=15 and levels==round(levels) and 2.42<=height/levels<=5.83:
        floors=int(levels)
    return 128 | (group<<4) | floors


def fabric():
    storeys.clear()
    # One street-facing door on the recorded wall. The matching second
    # triangle holds its position, with 0 and 128..255 reserved.
    with gzip.open(root / "Model/entryways.json.gz") as stream:
        doors = {uid:(edge,fraction) for uid,edge,fraction,*_ in json.load(stream)}
    placed = 0
    excluded, clear = limits()
    addresses = homes.addresses(data(), excluded, MOTOR)
    # Preserve the address survey and fitted ground floors under the new elevations.
    excluded = excluded | fitted_plots()
    domestic = entrances = 0
    n = pitch = laser = fitted = flat = 0
    for rec in data()["buildings"]:
        i, r, h, _, k, _, _, shape, _ = rec
        if i in excluded:
            continue
        z, m, key, roof, terrace, cell = envelope(rec)
        if cell:
            laser += 1
            if cell[5] == -1 and not shape:
                flat += 1
            if cell[5] > 0 and (roof or terrace):
                fitted += 1
        house = i in addresses and 2.68 <= z < 15.4
        face = -1
        wall = None
        if house:
            face = homes.entrance(terrace[:4] if terrace else r[0], addresses[i])
            wall = homes.finish(rec, z, m, key)
            domestic += 1
            entrances += int(face >= 0 and (not terrace or face in (1, 3)))
        if terrace:
            terraces(*terrace, key, wall, face)
            n += 1
            continue
        top = []
        for f in r:
            ring = [(x, y, z) for x, y in f]
            if house:
                homes.walls(f, z, wall, face if f is r[0] else -1, quad, k == "terrace")
            else:
                if 30 <= m <= 35 and 2.15 <= z < 54.0:
                    code = profile(k, rec[3], z)
                    if code:
                        storeys.extend(bytes(len(mesh.buf)//48-len(storeys)))
                        start = len(storeys)
                        storeys.extend(bytes([code]) * (2 * len(f)))
                        if f is r[0] and i in doors:
                            edge, fraction = doors[i]
                            assert 0 <= edge < len(f) and 0 < fraction < 1
                            storeys[start + 2 * edge + 1] = 1 + round(126 * fraction)
                            placed += 1
                shell([(x, y, -0.05) for x, y in f], ring, m, key)
            top.append(ring)
        if roof:
            pitch += 1
            a, b, c, d, rise = roof
            fraction = 0.23 if shape == "hipped" or k == "detached" else 0.0

            def ridge(s, t, u, v, fraction=fraction, z=z, rise=rise):
                return (
                    *(
                        0.5
                        * ((s[j] + t[j]) * (1 - fraction) + (u[j] + v[j]) * fraction)
                        for j in (0, 1)
                    ),
                    z + rise,
                )

            u = ridge(a, b, c, d)
            v = ridge(c, d, a, b)
            a, b, c, d = [(*p, z) for p in (a, b, c, d)]
            tile = 23 if key % 5 == 0 else 19
            quad(a, d, v, u, tile, key)
            quad(c, b, u, v, tile, key)
            end = tile if fraction else 139 if house else m
            tri(a, b, u, end, key)
            tri(c, d, v, end, key)
        else:
            cap(top, 19 if key % 4 else 24, key)
        n += 1
    storeys.extend(bytes(len(mesh.buf)//48-len(storeys)))
    print(domestic, "residential plots,", entrances, "street elevations", flush=True)
    assert placed == len(doors), (placed,len(doors))
    print(placed,"entrances on street walls",flush=True)
    print(n, "mapped shells,", pitch, "ridged roofs", flush=True)
    print(
        laser,
        "survey heights,",
        fitted,
        "fitted ridges,",
        flat,
        "flat profiles",
        flush=True,
    )


@lru_cache(None)
def fields():
    return json.loads((root / "Model/fields.json").read_bytes())


def clean(r):
    p = poly(r)
    return p if p.is_valid else p.buffer(0)


def fill(p, z, m, key):
    for part in pieces(p):
        cap(plan(part, z), m, key)


def shore():
    thames = []
    docks = []
    for i, r, k, n in data()["water"]:
        p = clean(r)
        if i in (30917227, 199827370, 11511596, 70347, 28934):
            thames.append(p)
        elif k not in ("pool", "salt_pool", "fountain", "paddling_pool"):
            docks.append(p)
    return sh.union_all(thames), sh.union_all(docks)


def surface():
    excluded, clear = limits()
    river, docks = shore()
    docks = docks.difference(river)
    land = REGION.difference(river).difference(docks)
    sh.prepare(land)
    for x in range(-12000, 10500, 375):
        for y in range(-10125, 10501, 375):
            tile = sh.box(x, y, x + 375, y + 375)
            if land.contains(tile):
                quad(
                    (x, y, 0),
                    (x + 375, y, 0),
                    (x + 375, y + 375, 0),
                    (x, y + 375, 0),
                    1,
                    59500,
                )
            elif land.intersects(tile):
                fill(land.intersection(tile), 0, 1, 59500)
    pond = next(clean(r) for i, r, _, _ in data()["water"] if i == 21905)
    for p, z, key in ((river, -5.76, 59499), (docks, -1.39, 59201)):
        # Barnes Pond has a low timber shore, unlike the deep quays.
        # Keep its mapped island and water outline in the same mesh.
        for section in pieces(p):
            level = -0.235 if section.equals(pond) else z
            cap(plan(section, level), 2, key)
            for ring in (section.exterior, *section.interiors):
                coords = list(ring.coords)
                for a, b in zip(coords, coords[1:]):
                    # Don't close off the joining edge of central London with a wall.
                    if (
                        sh.Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2).distance(
                            REGION.boundary
                        )
                        < 0.03
                    ):
                        continue
                    quad(
                        (*a, level - 0.2),
                        (*b, level - 0.2),
                        (*b, 0),
                        (*a, 0),
                        18,
                        59004,
                    )
    sh.prepare(river)
    sh.prepare(docks)
    for i, r, k, n in data()["parks"]:
        if i in excluded or k == "pitch":
            continue
        p = clean(r)
        if river.intersects(p):
            p = p.difference(river)
        if docks.intersects(p):
            p = p.difference(docks)
        fill(p, 0.036, 2, 59003)
    for i, r, k, n in data()["piers"]:
        if i in excluded:
            continue
        for p in pieces(clean(r)):
            mesh.prism(p, -1.23, 0.086, 18, 59013, 105)
    for i, r, k, s, u, n in fields():
        if i in excluded:
            continue
        p = clean(r)
        if k == "bridge":
            for part in pieces(p):
                mesh.prism(part, -1.12, 0.071, 18, 59014, 105)
        elif k in ("pitch", "track", "swimming_pool") and not clear.intersects(p):
            fill(
                p,
                0.071,
                2 if k != "track" else 23,
                59201 if k == "swimming_pool" else 59007,
            )
    print("River and docks", int(river.area), int(docks.area), flush=True)


MOTOR = {
    "trunk",
    "primary",
    "tertiary",
    "secondary",
    "residential",
    "unclassified",
    "motorway",
    "living_street",
}
MAIN = {"trunk", "primary", "secondary", "tertiary", "motorway"}


def normal(a, b):
    x, y = b[0] - a[0], b[1] - a[1]
    t = max(0.0001, hypot(x, y))
    return (-y / t, x / t)


def join(a, b):
    w = 1 / max(0.72, 1 + a[0] * b[0] + a[1] * b[1])
    return ((a[0] + b[0]) * w, (a[1] + b[1]) * w)


def ribbon(
    pts,
    w,
    kind,
    lanes,
    oneway,
    nodes,
    priority,
    setback=None,
    finish=0,
    link=False,
    taper=None,
    cycle_apron=False,
    skip_first=False,
):
    motor = kind in MOTOR
    major = kind in MAIN
    rail = kind == "rail"
    utility = kind in ("service", "track")
    paved = 1.98 if major else 1.41
    if kind == "pedestrian":
        w = max(w, 2.6)
    if not lanes:
        lanes = max(1, int(w * 0.65 + 0.35)) if oneway else 2 if w >= 2.78 else 1
    if not major and w < 3.8:
        lanes = 0
    style = 0 if not lanes else min(4, lanes) if major else 5
    if kind in ("trunk", "motorway"):
        style += 5
    normals = [normal(a, b) for a, b in zip(pts, pts[1:])]
    sides = (
        [normals[0]]
        + [join(u, v) for u, v in zip(normals, normals[1:])]
        + [normals[-1]]
    )
    for j, (a, b) in enumerate(zip(pts, pts[1:])):
        # Retain the original joint on the second leg at Kiln Theatre.
        if skip_first and j == 0:
            continue
        nx, ny = normals[j]
        if abs(nx) + abs(ny) < 0.1:
            continue
        angle = atan2(-nx, ny) % pi
        key = 61000 + round(360 * angle / pi)
        # Each group of 361 keys retains the bearing to half a degree.
        surface = key if not finish else 62500 + (finish - 1) * 361 + key - 61000
        # The same mitred joint carries the paving, kerb and running
        # surface through changes of width at Stockwell Terrace.
        change = 0
        if taper:
            step, narrow, narrow_lanes = taper
            if j == step:
                change = narrow - w
            elif j > step:
                w = narrow
                style = narrow_lanes + 5
        start = j == 0
        last = j == len(pts) - 2
        endcap = min(0.86 * w, 1.88) if motor else min(0.47 * w, 0.8)
        pad = 0 if rail else min(endcap, 0.305) if link else endcap
        x, y = a[0] - ny * pad * start, a[1] + nx * pad * start
        X, Y = b[0] + ny * pad * last, b[1] - nx * pad * last
        ax, ay = sides[j]
        bx, by = sides[j + 1]

        def band(
            l, r, z, m, k, x=x, y=y, X=X, Y=Y, ax=ax, ay=ay, bx=bx, by=by, change=change
        ):
            A = (x + ax * l, y + ay * l, z)
            B = (x + ax * r, y + ay * r, z)
            R, L = (r + change, l - change) if change else (r, l)
            C = (X + bx * R, Y + by * R, z)
            D = (X + bx * L, Y + by * L, z)
            if setback is not None:
                # The two service entrances end at the apron in front of the mullions.
                pavement = sh.Polygon([v[:2] for v in (A, B, C, D)])
                fill(pavement.difference(setback), z, m, k)
                return
            # Each triangle begins with an across-road edge. The shader reconstructs
            # the lane offset at every sample without a district-sized lookup map.
            tri(A, B, C, m, k)
            tri(C, D, A, m, k)

        if rail:
            band(-1.4, 1.4, 0.101, 19, 58001)
            for shift in (-0.718, 0.718):
                band(shift - 0.053, shift + 0.053, 0.112, 13, 58001)
        elif motor:
            atA = start and nodes.get(tuple(a), 0) >= 3
            atB = last and nodes.get(tuple(b), 0) >= 3
            band(-w - paved, w + paved, 0.121, 105, key)
            band(-w - 0.233, w + 0.233, 0.134, 106, key)
            # Encode the half-turn to a tenth of a degree. Preserve full geometry
            # on the mitres and use a break in paint near junctions.
            lane = 21000 + round(1800 * angle / pi) % 1800 + 1800 * style
            if atA or atB:
                lane += 18000
            # The paved minor roads need no painted lane divider. Keep
            # traffic markings and courses on all the wider roads.
            level = 0.1457 + 0.0017 * priority
            # The higher of two overlapping approach caps wins consistently.
            # Preserve the side that is a junction on one-ended segments.
            # The encoded bearing runs from 0 to just under pi, irrespective
            # of the source direction. The vertex order reverses on face two.
            if style and atA != atB:
                theta = ((lane - 21000) % 1800) * pi / 1800
                forward = ny * math.cos(theta) - nx * math.sin(theta) > 0
                level += 0.00018 if forward == atA else 0.00044
            if not style and finish > 1 and kind in surface_tags.MINOR:
                lane = surface
                level += 0.00013 * (finish - 1)
            if change:
                # A reserved plane tells Street.metal to interpolate
                # between perpendicular end sections on this straight.
                level = 0.15069
            elif taper and j in (step + 1, step + 2):
                level = 0.15071
                lane += 18000
            band(-w, w, level, 104, lane)
        elif utility:
            # Keep block paving above a crossing patch of service asphalt.
            band(
                -w,
                w,
                0.141 + 0.00025 * (finish - 2) if finish >= 2 else 0.139,
                104,
                surface,
            )
        else:
            # Set a deterministic top surface for each crossing. Every short
            # join stays below the longer paths of its own kind.
            level = 0.109 if kind != "cycleway" else 0.114
            if cycle_apron:
                level = 0.122
            level += (-0.001 + 0.0001 * finish) if link else (0.00023 * finish)
            band(
                -w,
                w,
                level,
                105 if kind != "cycleway" else 104,
                surface,
            )


def streets():
    from collections import Counter

    import kiln_road
    from prima_houses import drive_masks

    masks = drive_masks()
    db = data()
    nodes = Counter()
    tags, links = surface_tags.read()
    for _, p, w, k, n, _, _, _ in db["roads"]:
        if k not in MOTOR:
            continue
        for q in (p[0], p[-1]):
            nodes[tuple(q)] += 1
    approach = next(r for r in db["roads"] if r[0] == 12147701)
    for uid, p, w, k, n, l, b, o in db["roads"]:
        if uid in (approach[0], kiln_road.CROSSING, kiln_road.SOUTH):
            continue
        taper = None
        if uid == 1068160884:
            # Four lanes towards the three-lane bend on South Lambeth
            # Road. Leave the surveyed axis and the side street in place.
            # Estimate an 11 m transition ending 3 m before the junction.
            _, bend, narrow, _, _, count, *_ = approach
            assert bend[0] == p[-1] and l == 4 and count == 3
            nx, ny = normal(p[-2], p[-1])
            x, y = p[-1]
            taper = (len(p) - 1, narrow, count)
            p = p[:-1] + [(x - ny * d, y + nx * d) for d in (14, 3)] + bend
        level = (
            3
            if k in ("primary", "trunk", "motorway")
            else 2
            if k in MAIN
            else 1
            if k == "unclassified"
            else 0
        )
        if uid == 969575645:
            # This spur stops at the Cottage wall. Recess its southern end
            # by the renderer's end cap and 0.60 m of clear apron.
            nx, ny = normal(p[0], p[1])
            trim = min(0.86 * w, 1.88) + 0.6
            p = [(p[0][0] + ny * trim, p[0][1] - nx * trim), *p[1:]]
        if uid == 925615272:
            # Fit the St George Wharf service loop beside the glazed drum.
            # The default four-metre band clips the columns on the west arc.
            # Keep mapped driveway junctions fixed. These kerbs are estimates.
            w = 1.49
            p = [(x + 1.53 * max(0, min(1, (-2993 - x) / 7.06)), y) for x, y in p]
        setback = masks.get(uid)
        if uid in (25157183, 1576180185):
            from marsh import ANNEX

            setback = sh.Polygon(ANNEX).buffer(0.43, join_style="mitre")
        ribbon(
            p,
            w,
            k,
            l,
            o,
            nodes,
            level,
            setback,
            tags.get(uid, 0),
            taper=taper,
            cycle_apron=uid == 1554766748,
            skip_first=uid == kiln_road.NORTH,
        )
    for _, p, w, k, finish in links:
        ribbon(p, w, k, 0, 0, nodes, 0, finish=finish, link=True)
    print("Short paths between existing endpoints", len(links))
    for uid, p, b in db["rails"]:
        ribbon(p, 1.4, "rail", 0, 0, nodes, 0)
    print("Streets, paths & tracks", len(db["roads"]), len(db["rails"]), flush=True)


def terraces(a, b, c, d, height, crest, key, wall=None, face=-1):
    width = math.dist(a, b)
    count = max(3, round(width / 5.9))
    theta = atan2(b[1] - a[1], b[0] - a[0])

    def interpolate(u, v, t, h):
        return (u[0] + t * (v[0] - u[0]), u[1] + t * (v[1] - u[1]), h)

    def row(t):
        lo = interpolate(a, b, t, height)
        hi = interpolate(d, c, t, height)
        return lo, interpolate(lo, hi, 0.5, crest), hi

    start = row(0)
    for j in range(count):
        end = row((j + 1) / count)
        seed = 1000 + (key + j * 311) % 42000
        tile = 23 if key % 7 == 0 else 19
        for side in (0, 2):
            u, v = start[side], end[side]
            if wall is None:
                mat, ident = 31 if seed % 8 == 2 else 30, seed
            else:
                mat = homes.WALL
                ident = (
                    wall
                    - (wall - homes.FIRST) % 10
                    + seed % 10
                    + 200 * (face == side + 1)
                )
            quad((*u[:2], 0), (*v[:2], 0), v, u, mat, ident)
            quad(u, v, end[1], start[1], tile, seed)
        if j % 2 == 1 and j < count - 1:
            x, y, h = end[1]
            box(x, y, h - 0.73, 0.61, 1.08, 1.39, 139, seed, theta)
            box(x, y, h + 0.58, 0.77, 1.19, 0.18, 115, seed, theta)
        start = end
    for t in (0, 1):
        u, v, w = row(t)
        quad((*u[:2], 0), (*w[:2], 0), w, u, 139, key)
        tri(u, v, w, 139, key)


def sapling(x, y, seed, height=None, profile=None):
    h = height if height is not None else 6.6 + ((seed * 379) % 85) * 0.087
    r = h * (0.24 + 0.001 * ((seed * 383) % 110))
    if profile is not None:
        h,r,start,tilt_scale=profile
    size = min(.297,h * .017)
    for vx, vy in ((1, 0), (0, 1)):
        quad(
            (x - vx * size, y - vy * size, 0.03),
            (x + vx * size, y + vy * size, 0.03),
            (x + vx * 0.06, y + vy * 0.06, h * 0.62),
            (x - vx * 0.06, y - vy * 0.06, h * 0.62),
            69,
            seed,
        )

    # Six sections of the same irregular crown. Retain every trunk face
    # and the 12 non-colliding leaf triangles used by the original tree.
    low = min(3.21, 0.408 * h) if height else max(3.81, h * 0.354)
    if profile is not None:
        low=start
    half = 0.515 * (h - low)
    middle = low + half
    for j in range(6):
        a = seed * 0.247 + j * 1.6174 + 0.174 * sin(seed * 1.371 + j)
        ca, sa = cos(a), sin(a)
        sway = sin(seed * 3.71 + j * 1.449)
        spread = cos(seed * 2.176 + j * 1.034)
        tilt = (0.27, 0.495, 0.451, 0.202, 1.235, -1.146)[j] + 0.135 * sway
        if profile is not None and j<4:
            tilt*=tilt_scale
        side = r * (1.051 + 0.152 * spread) * (1.0 if j < 4 else 0.94)
        reach = r * sin(tilt)
        up = half * cos(tilt)
        shift = reach * 0.848 if j < 4 else r * 0.095 * sway
        cx = x + ca * shift
        cy = y + sa * shift
        cz = middle + half * (0.13 * spread * sin(tilt) + (0.127 if j >= 4 else 0))
        dx, dy = ca * reach, sa * reach
        sx, sy = -sa * side, ca * side
        a0 = (cx - sx - dx, cy - sy - dy, max(low, cz - up))
        b = (cx + sx - dx, cy + sy - dy, max(low, cz - up))
        c = (cx + sx + dx, cy + sy + dy, cz + up)
        d = (cx - sx + dx, cy - sy + dy, cz + up)
        # mesh.tri reduces ordinary seeds modulo 65521. Use the spare
        # high range to identify the section and which half the ray hit.
        key = 65521 + 2 * j
        mesh.buf.extend(mesh.pack(*a0, 41, *b, key, *c, 0))
        mesh.buf.extend(mesh.pack(*a0, 41, *c, key + 1, *d, 0))
        mesh.stats[41] += 2


def sporting(p, k, surface, show):
    from bank_forms import Frame

    if p.area < 140 or p.area > 15000:
        return False
    rect = p.minimum_rotated_rectangle
    a, b, c, d = list(rect.exterior.coords)[:4]
    if math.dist(a, b) > math.dist(a, d):
        b, d = d, b
    w, l = math.dist(a, b), math.dist(a, d)
    f = Frame(p.centroid.x, p.centroid.y, atan2(b[1] - a[1], b[0] - a[0]), key=51310)

    def plane(x, y, w, d, z=0.194, m=107, key=51310):
        u, v = w / 2, d / 2
        quad(
            f.p(x - u, y - v, z),
            f.p(x + u, y - v, z),
            f.p(x + u, y + v, z),
            f.p(x - u, y + v, z),
            m,
            key,
        )

    if k == "tennis" and 8 < w < 24 and 20 < l < 47:
        grass = surface == "grass" or show
        if grass:
            for j in range(10):
                plane(0, (j - 4.5) * 3.41, 16.23, 3.41, 0.175, 194, 51300 + j % 2)
        else:
            plane(0, 0, min(w + 1.4, 15), min(l + 2, 31), 0.175, 87, 51304)
        for sign in (-1, 1):
            for xx in (5.485, 4.115):
                plane(sign * xx, 0, 0.058, 23.77)
            plane(0, sign * 11.885, 11.02, 0.078)
            plane(0, sign * 6.4, 8.25, 0.058)
            plane(0, sign * 11.83, 0.056, 0.156)
        plane(0, 0, 0.058, 12.82)
        if show:
            for j in (-1, 1):
                f.block(j * 6.4, 0, 0.171, 0.086, 0.086, 1.12, 183)
                f.rail((j * 6.4, 0, 1.247), (0, 0, 1.09), 0.052, 107)
                for n in range(1, 12):
                    z = 1.09 - 0.074 * n
                    f.rail((j * 6.4, 0, z + 0.157), (0, 0, z), 0.012, 14)
                for n in range(1, 55):
                    x = n * 0.117 * j
                    f.rail((x, 0, 0.251), (x, 0, 1.09 + n * 0.00283), 0.009, 14)
                f.block(0, 17.1 * j, 0.17, 16.29, 0.159, 1.37, 183)
                f.block(j * 8.06, 0, 0.17, 0.145, 34.2, 0.83, 183)
        else:
            f.face((-6, 0, 1.18), (6, 0, 1.18), (6, 0, 1.225), (-6, 0, 1.225), 107)
        return True
    if k == "soccer" and w > 39 and l > 63 and p.area > rect.area * 0.94:
        w, l = min(w - 0.38, 72), min(l - 0.38, 112)
        for sign in (-1, 1):
            plane(sign * w / 2, 0, 0.126, l)
            plane(0, sign * l / 2, w, 0.126)
            for depth, span in ((5.5, 18.32), (16.5, min(40.32, w * 0.87))):
                plane(0, sign * (l / 2 - depth), span, 0.136)
                for u in (-1, 1):
                    plane(u * span / 2, sign * (l - depth) / 2, 0.126, depth)
            for x in (-3.66, 3.66):
                f.block(x, sign * l / 2, 0.193, 0.116, 0.116, 2.44, 107)
            f.block(0, sign * l / 2, 2.63, 7.42, 0.116, 0.116, 107)
        plane(0, 0, w, 0.126)
        for i in range(40):
            a, b = i * pi / 20, (i + 1) * pi / 20
            quad(
                *(
                    f.p(r * cos(a0), r * sin(a0), 0.195)
                    for r, a0 in ((9.1, a), (9.1, b), (9.2, b), (9.2, a))
                ),
                107,
                51310,
            )
    return False


def planting():
    import numpy as np
    from trees import plane

    excluded, clear = limits()
    db = data()
    focal = [
        (-8992, -8478),
        (-9044, -8305),
        (-9511, -3900),
        (-7394, -3146),
        (4719, 3195),
        (4963, 3153),
        (4511, -558),
        (-2970, 2260),
        (-2079, -5300),
        (-2106, -4940),
        (-1523, -6330),
        (-1495, -6773),
        (-7885, 3489),
        (1990, 3954),
        (-3975, -3115),
        (5965, -787),
        (3720, -3040),
    ]
    for mod in LANDMARKS:
        if not (root / "Tools" / (mod + ".py")).exists():
            continue
        focal.extend(
            [
                t[:2]
                for _, _, t, _ in getattr(importlib.import_module(mod), "CAMERAS", [])
            ]
        )
    near = sh.union_all([sh.Point(p).buffer(142) for p in focal])
    sh.prepare(near)
    pitches = []
    count = tennis = fine = 0
    for i, r, k, s, u, n in fields():
        if i in excluded or k != "pitch":
            continue
        p = clean(r)
        if clear.contains(p.centroid):
            continue
        pitches.append(p)
        show = math.dist((p.centroid.x, p.centroid.y), (-9000, -8460)) < 380
        if sporting(p, s, u, show):
            tennis += 1
    avoid = sh.STRtree(pitches + [clear])
    xy = np.array([(x, y) for k, x, y, u, n in db["points"] if k == "tree"])
    points = sh.points(xy)
    exclude = set(avoid.query(points, predicate="intersects")[0])
    detailed = sh.contains_xy(near, xy[:, 0], xy[:, 1])
    # These two street trees are drawn at the same points with individually
    # pruned crowns by camden.py. Keep the index stable for all later trees.
    import verges
    import canopy
    from riverside import crown
    corrections = verges.previous()
    held = verges.raised()
    profiles = canopy.profiles()
    specimens = canopy.specimen_ids(profiles,held)
    measured_trees = mapped_shapes = leaders = 0
    pruned = {(-4119.16, 3394.30), (-4120.98, 3397.46)}
    for i, (x, y) in enumerate(xy.tolist()):
        if i in exclude or (x, y) in pruned:
            continue
        if i in held:
            assert held[i][:2]==(x,y),"Stale roof garden register"
            continue
        row=profiles.get(i)
        profile=None
        if row:
            assert row[:2]==(x,y),"Stale crown survey"
            profile=canopy.shape(row,i)
        if i in corrections:
            ox, oy, u, v = corrections[i]
            assert (x, y) == (ox, oy), "Stale street-tree survey"
            x, y = u, v
        if detailed[i]:
            # Retain the site-specific trees at the approved landmarks.
            plane(x, y, 12000 + i % 40000, 1.12)
            fine += 1
        else:
            if row:
                measured_trees+=int(row[4]>0)
                mapped_shapes+=int(row[2]>0)
            if i in specimens:
                h,r,_,_=profile
                # Keep the fork and foot within the same kerb clearance.
                crown(x,y,.03,min(17.45,h),min(5.51,r),i%47000,small=True,stem_limit=.222)
                leaders+=1
            else:
                sapling(x, y, i % 47000, profile=profile)
        count += 1
    print(measured_trees,"tree height readings,",mapped_shapes,"tagged forms,",leaders,"district specimens")
    print(
        count,
        "mapped trees including",
        fine,
        "full crowns and",
        tennis,
        "marked tennis courts",
    )
