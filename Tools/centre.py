"""One square mile across the river. Layered roofs, streets, quays and major buildings."""

import retail
import math, random
from mesh import LineString, Point, beam, box, cap, data, loft, plan, poly, quad, rectangle, ring, save, shaft
from mesh import prism, unary_union, pieces
from landmarks import towers
from bridge import tower_bridge
from angel_court import angel_court
import bank
import mansion
import poultry
import cheapside
from frontage import frontage, relief, rooftop
from detail import watercraft
from railway import station

parts = {i: (poly(p), h, b) for i, p, h, b in data["parts"]}
landmarks = {
    5006061,
    31248849,
    367652741,
    367652746,
    4959489,
    31110737,
    201247295,
    309413981,
    498820075,
    367652787,
    367652791,
    367654296,
    367654912,
    934173812,
    934173814,
    3374550,
}
groups = {
    717332347: [717373628, 717373629, 717373630, 717374379, 717374380],
    1136851840: [1136851842, 1136851843, 1136851844, 1136851847],
    166431059: [309500200, 309500201, 309500202, 309500203],
    96937598: [346331364, 346331365, 346331366, 363753984],
    143113934: [1354946224, 1354946225, 1354946233],
    665615923: [665615924],
}


def upper(i, material, seed, base=0):
    if i not in parts:
        return
    p, h, b = parts[i]
    prism(p, max(base, b), h, material, seed)
    if h > 185:
        x, y = max(list(p.exterior.coords), key=lambda xy: xy[1])
        shaft(x, y, h, 0.84, 0.092, 14, 818, 6)
        shaft(x, y, h + 0.82, 0.48, 0.275, 21, 818, 8)
    for ring0 in plan(p, h):
        for a, j in enumerate(ring0):
            beam(ring0[a - 1], j, 0.46, 13, seed)
    if h > 150:
        for x, y in list(p.exterior.coords)[:-1]:
            box(x, y, max(base, b), 0.33, 0.33, h - max(base, b), 13, seed)


def structures():
    towers()

    for i in [309064676, 775567682, 775567683]:
        upper(i, 34, 72)
    for i in (1366764631, 1366764632):
        upper(i, 10, 71, 24)
    for i in parts:
        if 1254723834 <= i <= 1254723856:
            upper(i, 36, 143, 23)
    import bishopsgate
    for i, r, h, k, n, source, material in data["buildings"]:
        if i in landmarks or i in (369135772,369135775):
            continue
        p = poly(r)
        if i in bank.replaced or i == 90244113:
            continue
        if i == 958434668:
            tower_plan, height, _ = parts[164593125]
            angel_court(p, tower_plan, height)
            continue
        if i in cheapside.retail:
            prism(p, 5.13, h, 31 if h < 24 else 32, i, 19)
            continue
        if i in (166436974, 166437431):
            import cornhill
            if i == cornhill.MICHAEL:
                cornhill.michael(p,h)
            else:
                cornhill.peter(p,h)
            continue
        if i == 143113935:
            import arcade
            arcade.draw(p)
            continue
        if i in (101717595, 140087010, 231202433):
            import taverns
            taverns.draw(i,p,h)
            continue
        if i in (bishopsgate.HELEN, bishopsgate.ANDREW):
            bishopsgate.church(i,p,h)
            continue
        if i in groups:
            prism(p, 0, 24 if i != 166431059 else 15, 11, i)
            mat = {717332347: 10, 1136851840: 36, 166431059: 35, 96937598: 10, 143113934: 11, 665615923: 36}[
                i
            ]
            for j in groups[i]:
                upper(j, mat, i, 0)
            if i == 96937598:
                shaft(233, 694, 202.5, 27.6, 0.56, 13, 8)
                for z in range(14, 170, 20):
                    beam((240, 681, z), (265, 681, z + 20), 0.6, 13, 8)
            if i in (717332347,1136851840,166431059,665615923,96937598):
                bishopsgate.curtain(i,parts,groups[i])
            if i == 717332347:
                bishopsgate.entrance(p,i)
            if i == 1136851840:
                # Lower south block, confined to the parent footprint.
                south = p.difference(unary_union([parts[j][0] for j in groups[i]]))
                for plot in pieces(south):
                    if plot.area > 85:
                        prism(plot,23.99,67,36,i)
            if i == 166431059:
                for j in range(3):
                    shaft(48 + j * 3, 580, 183, 8 - j, 0.28, 13, 9)
            continue
        rng = random.Random(i)
        A = p.area

        def choose(seq):
            return rng.choice(seq)

        isChurch = k in ("church", "cathedral", "chapel")
        mat = choose([30, 31, 31, 32, 33, 34, 35]) if h < 26 else choose([31, 32, 33, 34, 35, 36, 10, 11])
        if k in ("residential", "house", "apartments") or material == "brick":
            mat = 30
        if isChurch or i in (369135772, 553472, 367646970, 1924304):
            mat = 32
        if i == 140152277:
            mat = 14
        if i == 23988892:
            mat = 35
            h = 71
        if i in (171614694, 694050807, 42584600, 42584605, 42584609, 42584610):
            mat = 10
        if i == 150335048:
            h = 57
            upper(309499453, 11, 18)
            upper(309499454, 11, 18)
        if i == 140152277:
            h = 12.5
        roof = choose([19, 19, 19, 23, 24])
        # Keep the National Westminster Bank shell behind the custom stone frontage.
        opposite = i == 143412657
        mat = 32 if opposite else frontage(i, p, h, k, mat)
        prism(p, 0, h, mat, i, roof)
        if not opposite:
            relief(i, p, h, k, mat)
        if mat in (80, 84):
            continue

        if A > 240:
            pts = plan(p, h + 0.17)[0]
            for j, end in enumerate(pts):
                if math.dist(pts[j - 1], end) > 2:
                    beam(pts[j - 1], end, 0.43, 18 if mat != 30 else 14, i)
        if isChurch:
            x, y = p.representative_point().coords[0]
            if i == 26183417:
                x, y = -360, -422
            w = min(12, math.sqrt(A) * 0.32)
            ht = min(30, w * 2.1)
            box(x, y, h - 0.5, w, w, ht, 32, i)
            for u in (-1, 1):
                for v in (-1, 1):
                    shaft(x + u * w * 0.45, y + v * w * 0.45, h + ht - 0.5, 3, w * 0.062, 17, i, 6)
            if i != 26183417 and (i % 3 != 0 or i == 90244113):
                loft([ring(x, y, h + ht, w * 0.48, 8), ring(x, y, h + ht + 16, 0.18, 8)], 14, i)
        if i == 369135772:
            for x, y in [(566, -224), (568, -193), (600, -228), (602, -194)]:
                shaft(x, y, 20, 10, 3.2, 17, i)
                loft([ring(x, y, 30, 3.3), ring(x, y, 36, 0.25)], 14, i)
        if i == 23988892:
            for x, y in [(121, 335), (152, 302), (171, 353), (139, 371)]:
                shaft(x, y, 0, 80, 5, 13, i)
                for j in range(18):
                    shaft(x, y, 4 * j + 5, 0.7, 5.25, 14, i)
            for j in range(9):
                shaft(151 + 2 * j, 367, 3, 82, 0.72, 13, i)
        if A < 110 or isChurch or i in (140152277, 1247252815, 556687378, 952004362, 23988892):
            continue

        ring0 = r[0]
        a, b = max(zip(ring0, ring0[1:]), key=lambda ab: math.dist(*ab))
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        x0, y0, x1, y1 = p.bounds
        inner = p.buffer(-1.8)
        if inner.is_empty:
            continue
        for j in range(min(22, 3 + int(A / 148))):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if j == 0:
                x, y = inner.representative_point().coords[0]
            if not inner.contains(Point(x, y)):
                continue
            w = min(14, math.sqrt(A) * 0.32) if not j else rng.uniform(1.6, 6.4)
            w = min(w, p.exterior.distance(Point(x, y)) * 1.65)
            d = w * 0.68
            up = rng.uniform(0.65, 1.7) if j else min(4, w * 0.5)
            rooftop(i, j, x, y, h, w, d, up, choose([18, 19, 14, 24]), ang)
    shaft(-100.5, 21.5, 0, 6, 5, 17, 11)
    shaft(-100.5, 21.5, 6, 46, 2.25, 17, 11, 24)
    shaft(-100.5, 21.5, 52, 3, 3.5, 18, 11)
    shaft(-100.5, 21.5, 55, 5, 1.8, 17, 11)
    shaft(-100.5, 21.5, 60, 2, 1, 15, 11)
    station()
    watercraft()


def streets():
    import public_realm

    roads = []
    markings = []
    board = rectangle(*data["bounds"])
    river = unary_union([poly(p) for p in data["river"]])
    for p in pieces(board.difference(river).difference(bank.station_cut)):
        prism(p, -7, 0, 18, 6, 1)
    for p in pieces(river):
        pts = plan(p, 0.42)[0]
        for j, b in enumerate(pts):
            a = pts[j - 1]
            if math.dist(a, b) > 0.55 and max(abs(a[0]), abs(b[0])) < 739.98:
                public_realm.rail(a, b, river)
                beam(a, b, 0.52, 17, 7)
                beam((*a[:2], 1.05), (*b[:2], 1.05), 0.08, 14, 7)
        if p.area > 160000:
            banks = LineString(p.exterior)
            for d in range(4, int(banks.length), 25):
                q = banks.interpolate(d)
                if abs(q.x) > 735:
                    continue
                box(q.x, q.y, 0.55, 0.136, 0.136, 3.3, 14, 2)
                box(q.x, q.y, 3.84, 0.52, 0.52, 0.54, 61, 2)
                box(q.x, q.y, 4.38, 0.68, 0.68, 0.15, 14, 2)
    for park in data["green"]:
        cap(plan(poly(park), 0.019), 2, 0)
    for i, pts, k, bridge, width, lanes in data["roads"]:
        if k in ("footway", "cycleway", "service", "rail") or bridge or len(pts) < 2:
            continue
        w = width or (
            float(lanes) * 3.1
            if lanes
            else {"trunk": 13, "primary": 10, "secondary": 8, "tertiary": 7, "unclassified": 5}.get(k, 4)
        )
        g = (
            LineString(pts)
            .buffer(min(9, w * 0.48), cap_style=2, join_style=3)
            .intersection(board)
            .difference(river)
        )
        if k != "pedestrian":
            roads.append(g)
            markings.append((LineString(pts),min(9,w*.48),k,i))
        for p in pieces(g):
            cap(plan(p, 0.047), 3 if k != "pedestrian" else 1, i)
        if w >= 6:
            if k in ("primary", "secondary", "trunk", "tertiary") and g.length > 39:
                for j in range(14, int(LineString(pts).length) - 4, 29):
                    line = LineString(pts)
                    a = line.interpolate(j)
                    b = line.interpolate(j + 1)
                    dx = b.x - a.x
                    dy = b.y - a.y
                    for sg in (-1, 1):
                        sx = a.x + sg * dy * (w * 0.49 + 0.5)
                        sy = a.y - sg * dx * (w * 0.49 + 0.5)
                        if river.contains(Point(sx, sy)) or bank.in_patch(sx, sy) or cheapside.contains(sx,sy):
                            continue
                        from fittings import mast, STREETS
                        if i in STREETS or min(math.hypot(sx-x,sy-y) for x,y in
                                [(289,503),(66,144),(-139,-610),(69,317),(152,-610),(370,266)])<128:
                            if math.hypot(sx-11.32,sy-329.27)<2.8:
                                continue
                            mast(sx,sy,math.atan2(dx*sg,-dy*sg),i)
                            continue
                        box(sx, sy, 0, 0.145, 0.145, 6.15, 14, i)
                        box(sx, sy, 0, 0.27, 0.27, 0.94, 14, i)
                        beam((sx, sy, 5.85), (sx - dy * sg, sy + dx * sg, 6.34), 0.104, 14, i)
                        beam(
                            (sx - dy * sg, sy + dx * sg, 6.34),
                            (sx - dy * sg * 1.82, sy + dx * sg * 1.82, 6.34),
                            0.18,
                            26,
                            i,
                        )
    from lining import paint
    paint(roads,markings)

    from fittings import join_ways
    public_realm.pavement(join_ways(roads, markings, board, river), river)
    import trees

    trees.foliage()


def bridges():
    for (x, y), (X, Y), w, z, count, k in [
        ((-707, -229), (-623, -12), 16, 3, 4, 0),
        ((-533, -310), (-470, -56), 46, 4.5, 5, 1),
        ((-251, -359), (-189, -77), 31, 2.4, 3, 2),
        ((575, -635), (695, -345), 19, 3, 3, 3),
    ]:
        dx = X - x
        dy = Y - y
        L = math.hypot(dx, dy)
        dx /= L
        dy /= L
        angle = math.atan2(-dx, dy)

        def P(u, v, H):
            return (x + dy * u + dx * v, y - dx * u + dy * v, H)

        def B(u, v, H, W, D, h, m):
            box(*P(u, v, H), W, D, h, m, k, angle)

        if k == 2:

            from omnibuses import london_bus
            from bank_forms import Frame

            for u, v, direction in [(-8.36, 226, 1), (8.42, 65, -1)]:
                northbound = direction == 1
                bus = Frame(
                    *P(u, v, 0)[:2],
                    math.atan2(-dy * direction, -dx * direction),
                    z,
                    212 if northbound else 213
                )
                london_bus(
                    bus, "21" if northbound else "141", "CALEDONIAN RD" if northbound else "LONDON BRIDGE"
                )
        if k == 2:
            for sg in (-1, 1):
                B(sg * 15.53, L * 0.5, z - 0.486, 0.23, L, 0.48, 90)
                for span in range(3):
                    for band in range(22):

                        def arc(i, t):
                            u = i / 22
                            return P(sg * 15.42, (u + span) * L / 3.0, 0.426 - 1.29 * (2 * u - 1) ** 2 + t)

                        quad(arc(band, 0), arc(band + 1, 0), arc(band + 1, 1.5), arc(band, 1.5), 90, 2)
        B(0, L / 2, z - 2.1, w, L, 2.1, 90 if k == 2 else 18)
        B(0, L / 2, z, w - 3, L, 0.06, 3)
        for sig in [-1, 1]:
            B(sig * (w / 2 - 0.67), L / 2, z, 1.5, L, 0.29, 17)
            for H in [z + 0.52, z + 1.23]:
                B(sig * (w / 2 - 0.14), L / 2, H, 0.15, L, 0.14, 37 if k == 3 else 14)
            for j in range(2, int(L), 5):
                B(sig * (w / 2 - 0.14), j, z, 0.16, 0.13, 1.36, 14)
            if k == 2:
                B(sig * 13.15, L / 2, z, 4.12, L, 0.23, 18)
                B(sig * 11.15, L / 2, z, 0.19, L, 0.27, 17)
                for v in range(1, int(L), 2):
                    B(sig * 13.15, v, z + 0.23, 3.96, 0.018, 0.01, 14)
                for v in range(1, int(L), 6):
                    for u in [3.4, 6.8]:
                        B(sig * u, v, z + 0.067, 0.112, 2.1, 0.012, 4)
                for u in (10.78, 10.92):
                    B(sig * u, L / 2, z + 0.07, 0.082, L, 0.018, 8)
                for j in range(1, int(L), 1):
                    B(sig * 15.27, j, z + 0.22, 0.092, 0.064, 1.11, 14)
                B(sig * 15.27, L / 2, z + 0.8, 0.075, L, 0.07, 14)
                for j in range(10, int(L) - 8, 24):
                    B(sig * 11.8, j, z, 0.17, 0.17, 7.65, 14)
                    B(sig * 11.8, j, z, 0.29, 0.29, 1.12, 14)
                    B(sig * 10.95, j, z + 7.42, 1.68, 0.25, 0.14, 14)
                    B(sig * 10.15, j, z + 7.35, 0.96, 0.38, 0.18, 26)
            if k == 1:
                for j in range(10):
                    B(sig * (j * 2.1 + 0.85), L / 2, z + 0.08, 0.23, L, 0.22, 13)
            elif k == 2:
                B(sig * 0.11, L / 2, z + 0.08, 0.12, L, 0.012, 4)
            else:
                B(sig * 3, L / 2, z + 0.08, 0.16, L, 0.012, 4)
        for j in range(1, count):
            if k != 3:
                B(0, L * j / count, -6, w + 2, 8, z + 5, 91 if k == 2 else 18)
        if k != 3:
            continue

        for v in (14, L - 22):
            for sg in [-1, 1]:
                B(sg * 9.65, v, z, 5.5, 10.5, 13, 38)
                B(sg * 9.65, v, z + 13, 6.2, 11.2, 1.1, 17)
                for dx0 in (-2.3, 2.3):
                    B(sg * 9.65 + dx0, v, z, 1.1, 11.3, 15, 18)
                    for dy0 in (-5, 5):
                        a, b, _ = P(sg * 9.65 + dx0, v + dy0, 0)
                        loft([ring(a, b, 18, 1.22, 4), ring(a, b, 22, 0.04, 4)], 14, k)
            B(0, v, z + 8.15, 14, 10.25, 5.55, 38)
            B(0, v, z + 13.7, 19, 11, 0.6, 17)
            B(0, v, z + 8, 14.1, 10.55, 0.46, 17)
        tower_bridge(P, B)


def run():
    structures()
    import streetfront
    print("Street-facing plots", len(streetfront.visible), "elevations and bays", *streetfront.counts)
    streets()
    bridges()
    import horizon

    horizon.draw()
    bank.draw()
    mansion.draw()
    poultry.draw()
    import ned

    ned.draw()
    import bow, cathedral
    bow.draw()
    cathedral.draw()
    cheapside.draw()
    import fleet
    fleet.draw()
    import west
    west.draw()
    import fitzrovia
    fitzrovia.draw()
    import royal
    royal.draw()
    import riverlight
    riverlight.details()
    retail.write()
    save()


if __name__ == "__main__":
    run()
