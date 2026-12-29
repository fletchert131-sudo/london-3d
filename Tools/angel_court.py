"""One Angel Court. OSM part 164593125 sits above the roofs of way 958434668.

Focchi, Angel Court, pp. 2–3, 10–19: eight flat faces with bent glass returns,
inclined lobby, alternating clear and opal panels and screened plant enclosure.
https://www.focchi.it/downloads/4948/66/Angel_Court_brochure.pdf
The garden beds, step depths, service equipment and fit-out are interpretations.
"""

import math
import random
from shapely.geometry import Point, Polygon, box as clip
from shapely.geometry.polygon import orient
from mesh import beam, box, cap, pieces, plan, prism, quad, ring, shaft, shell, tri

SEED = 873
GARDEN = 28.7
SCREEN = 96.38


def panels(footprint):
    # Fillet the surveyed corner intersections. Each return spans one curved bay.
    p = orient(footprint.simplify(1.0), 1.0)
    corners = [complex(x, y) for x, y in list(p.exterior.coords)[:-1]]
    assert len(corners) == 8 and p.equals(p.convex_hull)
    radius = 2.75
    turns = []
    for j, b in enumerate(corners):
        a, c = corners[j - 1], corners[(j + 1) % 8]
        left, right = (b - a) / abs(b - a), (c - b) / abs(c - b)
        theta = math.acos((right / left).real)
        origin = b - left * radius * math.tan(theta / 2) + left * 1j * radius
        arc = [
            origin - 1j * radius * left * complex(math.cos(t), math.sin(t))
            for t in (theta * i / 12 for i in range(13))
        ]
        turns.append((arc, theta))
    strips = []
    bay = 0
    for j, (arc, theta) in enumerate(turns):
        # Store bay, twelfth of curved panel and normal turn per strip in the seed.
        # The renderer uses barycentrics so joints stay anchored around the bends.
        step = round(theta / 12 * 500)
        assert 0 < step < 63
        for k in range(12):
            strips.append((arc[k], arc[k + 1], 1024 * step + 16 * bay + k))
        bay += 1
        a, b = arc[-1], turns[(j + 1) % 8][0][0]
        count = round(abs(b - a) / 3)
        for k in range(count):
            strips.append((a + (b - a) * k / count, a + (b - a) * (k + 1) / count, 16 * bay))
            bay += 1
    assert bay < 64
    return strips


def glass(pt, z):
    # Only the west entrance recedes. Its two returns carry the taper back to the wings.
    weight = min(1, max(0, (-pt.real - 203) / 9))
    return pt.real + weight * max(0, GARDEN - z) * math.tan(math.radians(5)), pt.imag, z


def support(x, y, z, h, r, count):
    # The deck and railing close both ends of each spacer.
    shell(ring(x, y, z, r, count), ring(x, y, z + h, r, count), 14, SEED)


def tower(p, height):
    strips = panels(p)
    levels = [0] + [5.6 + j * 3.85 for j in range(6)] + [GARDEN + i * 3.76 for i in range(19)]
    assert abs(levels[-1] - SCREEN) < 0.001
    for a, b, key in strips:
        for z, top in zip(levels, levels[1:]):
            quad(glass(a, z), glass(b, z), glass(b, top), glass(a, top), 96, key)
        quad(glass(a, SCREEN), glass(b, SCREEN), glass(b, height), glass(a, height), 97, key)
        # Silver folded lip, sill joint and screen stiles. The top is open to the sky.
        for z, w, m in [(SCREEN, 0.113, 14), (height - 0.068, 0.136, 13)]:
            beam(glass(a, z), glass(b, z), w, m, SEED)
        if key % 16 == 0:
            shaft(a.real, a.imag, SCREEN, height - SCREEN - 0.07, 0.047, 13, SEED, 4)
    cap([[glass(a, SCREEN - 0.06) for a, _, _ in strips]], 19, SEED)
    # Inside the perimeter screen, keep the plant and lifting rail below the parapet.
    shape = Polygon([(a.real, a.imag) for a, _, _ in strips])
    for inset in (1.1, 1.56):
        path = plan(shape.buffer(-inset).simplify(0.11), SCREEN + 0.17)[0]
        for i, end in enumerate(path):
            beam(path[i - 1], end, 0.102, 13, SEED)
            support(*end[:2], SCREEN - 0.06, 0.23, 0.093, 4)
    box(-197, 598, SCREEN - 0.06, 12.4, 16.7, 3.14, 17, SEED)
    box(-197, 598, SCREEN + 3.08, 12.61, 16.89, 0.17, 13, SEED)
    # Silvers over the lift core: seams, raised access hatch, louvers and two pipe runs.
    for j in range(8):
        box(-202.4 + j * 1.54, 598, SCREEN + 3.25, 0.036, 16.85, 0.046, 14, SEED)
    for y in [593.2, 600.8]:
        box(-195, y, SCREEN + 3.25, 5.22, 3.68, 0.31, 95, SEED)
        for j in range(12):
            box(-195, y - 1.61 + j * 0.29, SCREEN + 3.56, 4.9, 0.17, 0.076, 14, SEED)
    box(-200.1, 603, SCREEN + 3.25, 2.6, 2.12, 0.24, 14, SEED)
    box(-200.1, 603, SCREEN + 3.49, 2.44, 1.96, 0.19, 17, SEED)
    for x in (-201.7, -201.3):
        box(x, 595, SCREEN + 3.25, 0.18, 9.73, 0.29, 13, SEED)
    for x in [-207.2, -186.7]:
        for j in range(4):
            y = 591.3 + j * 4.23
            box(x, y, SCREEN - 0.06, 5.45, 3.98, 2.11, 95, SEED)
            for dx in [-1.27, 1.27]:
                shaft(x + dx, y, SCREEN + 2.05, 0.16, 1.08, 13, SEED)
                shaft(x + dx, y, SCREEN + 2.21, 0.06, 0.935, 14, SEED)
                for k in range(-3, 4):
                    box(
                        x + dx,
                        y + k * 0.2,
                        SCREEN + 2.27,
                        2 * math.sqrt(0.9 - (0.2 * k) ** 2),
                        0.036,
                        0.035,
                        13,
                        SEED,
                    )
    for y in (586.5, 608.9):
        for k in range(6):
            box(-202 + k * 2, y, SCREEN - 0.06, 1.86, 2.6, 1.47, 95, SEED)
    lobby()
    return shape


def lobby():
    # Frame the double-height west door. The side cheeks meet the sloping curtain wall.
    # The lower west wall leans out as it rises. Follow its surveyed bearing.
    rot = -math.atan2(2.70, 17.31)
    u = complex(math.sin(rot), math.cos(rot))
    normal = 1j * u

    def local(x, y, z):
        pt = complex(-212.16, 595.4) + x * u + y * normal
        return pt.real, pt.imag, z

    def block(x, y, z, w, d, h, mat):
        box(*local(x, y, z), d, w, h, mat, SEED, -rot)

    # Recessed light reveals and a folded dark metal frame.
    block(0, 1.37, 0, 10.5, 3.25, 0.12, 99)
    block(0, 1.42, 7.65, 10.5, 2.38, 0.38, 14)
    block(0, 2.57, 7.97, 10.53, 0.13, 0.13, 13)
    block(0, 2.12, 7.61, 10.00, 0.046, 0.04, 26)
    block(0, 1.29, 3.48, 10.15, 0.48, 0.14, 14)
    block(0, 1.54, 3.57, 10.15, 0.08, 0.04, 13)
    for i in range(-4, 5):
        block(i * 1.075, 1.16, 7.635, 0.096, 0.096, 0.018, 26)
    for side in (-1, 1):
        block(side * 5.10, 1.18, 0.12, 0.30, 2.86, 7.53, 14)
        block(side * 5.12, 2.61, 0.12, 0.24, 0.038, 7.54, 13)
        block(side * 4.94, 2.12, 0.18, 0.03, 0.046, 7.45, 26)
        block(side * 4.94, 2.36, 0.12, 0.05, 0.36, 7.53, 14)
        block(side * 3.77, 1.24, 0.12, 0.062, 0.24, 3.36, 14)
        # Each barrel has a ribbed mat, a landing, a three-wing glass rotor and
        # two curved cheeks. The unobstructed arc faces out into the court.
        x, y, z = local(side * 2.26, 1.56, 0.12)
        for zz, h, r, m in [
            (z, 0.044, 1.46, 103),
            (3.19, 0.045, 1.46, 13),
            (3.235, 0.235, 1.46, 103),
            (3.47, 0.042, 1.46, 13),
        ]:
            shaft(x, y, zz, h, r, m, SEED, 30)
        shaft(x, y, 0.16, 3.03, 0.073, 13, SEED, 10)

        def at(t, h, r=1.42):
            return local(side * 2.26 + r * math.cos(t), 1.56 + r * math.sin(t), h)

        for a in (0, math.pi):
            arc = [a + j * math.pi / 36 for j in range(-10, 11)]
            for lo, hi in zip(arc, arc[1:]):
                quad(at(lo, 0.16), at(hi, 0.16), at(hi, 3.19), at(lo, 3.19), 101, SEED)
            for t in (arc[0], arc[-1]):
                beam(at(t, 0.16), at(t, 3.19), 0.046, 14, SEED)
        for k in range(3):
            a = 0.58 + k * math.tau / 3 + 0.26 * side
            quad((x, y, 0.18), at(a, 0.18, 1.35), at(a, 3.18, 1.35), (x, y, 3.18), 101, SEED)
            beam(at(a, 0.17, 1.35), at(a, 3.19, 1.35), 0.046, 14, SEED)
            for h, width, mat in [(0.22, 0.084, 14), (1.21, 0.052, 13), (3.11, 0.066, 14)]:
                beam((x, y, h), at(a, h, 1.37), width, mat, SEED)


def wing(poly, z, top):
    # Recess the glass behind stone-faced piers with thin anodised returns.
    poly = orient(poly, 1)
    prism(poly, z, top, 98, SEED, 18)
    line = list(poly.exterior.coords)
    # Mitre every offset band at the adjoining return, including the short
    # west cheek. Share the same coordinates on both sides of the corner.
    edges = [complex(*b) - complex(*a) for a, b in zip(line, line[1:])]
    mitres = []
    for j, v in enumerate(edges):
        u = edges[j - 1]
        a, b = -1j * u / abs(u), -1j * v / abs(v)
        d = (a + b) / max(0.01, 1 + (a / b).real)
        # Limit a spike on a tiny clipped bay, leaving room for its neighbour.
        d /= max(1.0, abs(d) / 2.4, abs((d / a).imag) * 1.26 / min(abs(v), abs(u)))
        mitres.append(d)
    mitres.append(mitres[0])

    for j, (a, b) in enumerate(zip(line, line[1:])):
        length = math.dist(a, b)
        rot = math.atan2(b[1] - a[1], b[0] - a[0])

        def pt(s, out, h):
            if s == 0 or abs(s - length) < 1e-7:
                vertex, adjust = (a, mitres[j]) if s == 0 else (b, mitres[j + 1])
                return (vertex[0] + out * adjust.real, vertex[1] + out * adjust.imag, h)
            return (
                a[0] + s * math.cos(rot) + out * math.sin(rot),
                a[1] + s * math.sin(rot) - out * math.cos(rot),
                h,
            )

        def frame(x, y, base, h, out, m):
            quad(pt(x, out, base), pt(y, out, base), pt(y, out, h), pt(x, out, h), m, SEED)

        def shelf(x, y, h, out, m):
            quad(pt(x, 0, h), pt(y, 0, h), pt(y, out, h), pt(x, out, h), m, SEED)

        count = max(1, round(length / 3.46))
        w = length / count
        frame(0, length, top - 0.7, top, 0.47, 99)
        shelf(0, length, top - 0.7, 0.47, 13)
        shelf(0, length, top, 0.47, 99)
        frame(0, length, z, z + 0.19, 0.5, 99)
        shelf(0, length, z + 0.19, 0.5, 13)
        if length < 1.3:
            frame(0, length, z + 0.19, top - 0.7, 0.47, 99)
            for r in (0, length):
                quad(
                    pt(r, 0, z + 0.19),
                    pt(r, 0.47, z + 0.19),
                    pt(r, 0.47, top - 0.7),
                    pt(r, 0, top - 0.7),
                    13,
                    SEED,
                )
            continue
        for k in range(count):
            x, y = w * k, w * k + 0.58
            frame(x, y, z + 0.19, top - 0.7, 0.47, 99)
            for s in (x, y):
                quad(
                    pt(s, 0, z + 0.19),
                    pt(s, 0.47, z + 0.19),
                    pt(s, 0.47, top - 0.7),
                    pt(s, 0, top - 0.7),
                    13,
                    SEED,
                )
            mid = (y + w * (k + 1)) * 0.5
            frame(mid - 0.038, mid + 0.038, z + 0.19, top - 0.7, 0.04, 14)
            if z > 0:
                shelf(y, w * (k + 1), top - 1.23, 0.49, 13)
                frame(y, w * (k + 1), top - 1.25, top - 1.18, 0.49, 13)


def tree(x, y, z, h, seed):
    rng = random.Random(seed)
    shaft(x, y, z, h * 0.61, 0.022 * h, 69, seed, 7)
    for j in range(8):
        angle = 2.39996 * j
        radius = h * (0.263 - 0.016 * j)
        end = (x + radius * math.cos(angle), y + radius * math.sin(angle), z + h * (0.53 + 0.052 * j))
        beam((x, y, z + h * (0.26 + 0.036 * j)), end, h * 0.015, 69, seed)
        for k in range(36):
            t = k * 2.4 + angle
            r = h * rng.uniform(0.056, 0.116)
            slope = rng.uniform(-0.68, 0.88)
            offset = h * rng.uniform(0.021, 0.151)
            # Place the spray centre inside a rounded crown, with independently
            # angled leaves so the outer tips don't form radial spikes.
            start = (
                end[0] + offset * math.cos(t),
                end[1] + offset * math.sin(t),
                end[2] + h * rng.uniform(-0.13, 0.14),
            )
            t += rng.uniform(-1.83, 1.83)
            tilt = rng.uniform(-1.5, 1.5)

            def tip(sign):
                dx = 0.76 * sign * math.cos(tilt)
                return (
                    start[0] + r * (math.cos(t) - dx * math.sin(t)),
                    start[1] + r * (math.sin(t) + dx * math.cos(t)),
                    start[2] + r * (slope + sign * 0.81 * math.sin(tilt)),
                )

            tri(start, tip(-1), tip(1), 41, seed * 48 + k)


def garden_rooms(garden, z):
    """Connected paved walks through clipped lawns and outdoor rooms."""
    from shapely.geometry import LineString

    paths = [
        [(-187, 583), (-187, 573), (-184, 567), (-185, 561), (-184, 554), (-182, 548)],
        [(-199, 571), (-188, 571), (-181, 573), (-174, 573)],
        [(-198, 557), (-187, 560), (-168, 560)],
    ]
    lawns = garden.buffer(-1.49, join_style=2)
    for walk in paths:
        lawns = lawns.difference(LineString(walk).buffer(1.04, join_style=2))
    prism(garden, z, z + 0.12, 99, SEED, 18)
    hedges = []
    rng = random.Random(703)

    for patch in pieces(lawns.buffer(-0.38).buffer(0.38, quad_segs=2).simplify(0.14)):
        if patch.area > 3:
            prism(patch, z + 0.12, z + 0.185, 17, SEED, 102)
            for bank in pieces(patch.difference(patch.buffer(-0.64, join_style=2))):
                runs = bank.difference(clip(-195, 559, -181, 566)).difference(clip(-195, 569, -176, 574))
                for flank in pieces(runs.simplify(0.12)):
                    if flank.area > 0.42:
                        hedges.append(flank)
                        # Ragged leaf sprays along the top of each clipped hedge.
                        rim = flank.exterior
                        for i in range(int(rim.length * 6)):
                            pt = rim.interpolate(i / 6)
                            a = rng.random() * math.tau
                            r = rng.uniform(0.085, 0.162)
                            dx, dy = r * math.cos(a), r * math.sin(a)
                            tri(
                                (pt.x, pt.y, z + 0.84),
                                (pt.x + dx - dy, pt.y + dy + dx, z + 0.92 + r * 0.39),
                                (pt.x + dx + dy, pt.y + dy - dx, z + 0.92 + r * 0.68),
                                41,
                                i,
                            )
                        prism(flank, z + 0.185, z + 0.92, 100, SEED, 100)

    # Slatted seats, low footlights, round bistro tables and paired chairs.
    def available(x, y, w, d):
        footprint = clip(x - w, y - d, x + w, y + d)
        return garden.contains(footprint) and all(footprint.disjoint(h) for h in hedges)

    for x, y in [(-192, 569.45), (-192, 572.53), (-192, 560.05), (-178, 563.82), (-179, 569.44)]:
        assert available(x, y, 1.21, 0.36), (x, y)
        for side in (-0.94, 0.94):
            box(x + side, y, z + 0.175, 0.09, 0.53, 0.37, 14, SEED)
        for j in range(6):
            box(x, y - 0.26 + j * 0.107, z + 0.55, 2.4, 0.089, 0.074, 17, SEED)
        for side in (-0.94, 0.94):
            box(x + side, y + 0.26, z + 0.62, 0.056, 0.059, 0.47, 14, SEED)
        for j in range(3):
            box(x, y + 0.26, z + 0.73 + j * 0.125, 2.4, 0.078, 0.104, 17, SEED)
    for x, y in [(-193, 575), (-183, 577), (-180, 555), (-177, 556), (-192, 552)]:
        assert available(x, y, 0.64, 1.2), (x, y)
        shaft(x, y, z + 0.18, 0.69, 0.057, 14, SEED, 6)
        shaft(x, y, z + 0.87, 0.085, 0.62, 17, SEED, 12)
        for s in (-1, 1):
            box(x, y + s * 0.89, z + 0.18, 0.31, 0.36, 0.42, 14, SEED)
            box(x, y + s * 0.89, z + 0.6, 0.53, 0.52, 0.076, 13, SEED)
            box(x, y + s * 1.13, z + 0.665, 0.49, 0.064, 0.34, 13, SEED)
    for i, (x, y) in enumerate(
        [
            (-195, 548),
            (-193, 555),
            (-195, 565),
            (-194, 576),
            (-191, 577),
            (-181, 577),
            (-177.8, 575.4),
            (-176, 563),
            (-172, 556),
            (-181.5, 555.1),
            (-189, 550),
        ]
    ):
        tree(x, y, z + 0.18, 3.5 + (i % 4) * 0.57, 741 + i)
    for i in range(1, 7):
        y = 548 + i * 4.75
        for x in (-197.18, -187.88 if y >= 573 else -184.9):
            if not available(x, y, 0.09, 0.09):
                continue
            box(x, y, z + 0.12, 0.105, 0.105, 0.53, 14, SEED)
            box(x, y, z + 0.65, 0.105, 0.105, 0.085, 26, SEED)


def terrace(area, boundary, z, seed):
    rng = random.Random(seed)
    # Guard and cap rails only on a roof edge, never across the next floor's windows.
    edge = boundary.exterior.coords
    for a, b in zip(edge, edge[1:]):
        length = math.dist(a, b)
        if length < 0.48 or area.distance(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) > 0.03:
            continue
        quad((*a, z), (*b, z), (*b, z + 1.07), (*a, z + 1.07), 101, SEED)
        beam((*a, z + 1.08), (*b, z + 1.08), 0.058, 13, SEED)
        count = math.ceil(length / 2.2)
        for k in range(count):
            x, y = (s + (t - s) * k / count for s, t in zip(a, b))
            shaft(x, y, z, 1.07, 0.026, 13, SEED, 4)
    for garden in pieces(area.buffer(-0.83).simplify(0.16)):
        if garden.area < 3:
            continue
        if seed == 6 and garden.area > 100:
            garden_rooms(garden, z)
            continue
        prism(garden, z, z + 0.26, 17, SEED, 100)
        for hedge in pieces(garden.difference(garden.buffer(-0.68, join_style=2)).simplify(0.12)):
            prism(hedge, z + 0.26, z + 0.94, 100, SEED, 100)
        x, y, X, Y = garden.bounds
        used = []
        for j in range(200):
            pt = Point(rng.uniform(x, X), rng.uniform(y, Y))
            if not garden.contains(pt) or min((pt.distance(q) for q in used), default=10) < 5.3:
                continue
            used.append(pt)
            tree(pt.x, pt.y, z + 0.26, rng.uniform(2.5, 4.45), seed * 250 + j)
            if len(used) >= min(9, math.ceil(garden.area / 33)):
                break


def angel_court(site, part, height):
    shape = tower(part, height)
    # Keep both wings inside the parcel. Recede at floors 2, 4, 5, 6 and 7.
    for north in (False, True):
        x, y = (-215, 629) if north else (-207, 535)
        inset = site.buffer(-0.56, join_style=2).simplify(0.65)
        floor = []
        for dx, dy in [(0, 0), (0, 0), (1, 2.5), (1, 2.5), (4, 4.2), (6, 6.3), (8.5, 9.4)]:
            if north:
                bounds = clip(x + dx, 604, -168, y - dy)
            else:
                bounds = Polygon(
                    [
                        (x + dx, y + dy + (-9 + dx) * 0.29),
                        (-161, y + dy + 37 * 0.29),
                        (-161, 590),
                        (x + dx, 590),
                    ]
                )
            floor.append(max(pieces(inset.intersection(bounds)), key=lambda g: g.area))
        for j, slab in enumerate(floor):
            z, top = (0 if j == 0 else 5.6 + (j - 1) * 3.85), 5.6 + j * 3.85
            wing(slab, z, top)
            space = slab.difference(shape.buffer(0.63))
            if j < 6:
                space = space.difference(floor[j + 1].buffer(0.53, join_style=2))
            if space.area > 1:
                terrace(space, slab, top, j + 20 * int(north))
