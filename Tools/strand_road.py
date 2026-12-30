"""Existing Strand block. Distances run west along the local centreline in metres.
Fittings are projected to the simplified kerb. The paint is a reconstruction.
"""

from math import pi
from bank_street import signal, bollard
from fleet import rect, face
from fleet_roads import stop_post, stripe
from howland_roads import stand
from cheapside import bicycle
from route import strand, station, roads
from lettering import letters
from shapely.geometry import Point

# Projected street furniture and crossing nodes from the 30 December extract.
STOPS = [(776, -1), (896, 1)]
CROSS = (720, 752, 971)
W = 5.35


def here(p, j):
    return p is strand and 704 <= j <= 1050


def street(d, s=1):
    return station(strand, d).child(0, 0, pi if s < 0 else 0)


def exclusions():
    return [rect(street(d, s), 0, W - 0.5, 23.6, 1.44) for d, s in STOPS]


def marks(d, s, fit):
    g = street(d, s)
    # Short transverse dashes and the broad kerbside clearway stripe.
    for x in (-11.04, 11.04):
        for j in range(4):
            face(rect(g, x, 1.871 + 0.856 * j, 0.13, 0.581), 0.182, 108)
    for j in range(-8, 9):
        face(rect(g, j * 1.30, 1.516, 0.903, 0.123), 0.181, 108)
    face(rect(g, 0, W - 0.38, 22.13, 0.244), 0.181, 108)
    for x, n in [(-6.07, "BUS"), (-2.03, "STOP")]:
        letters(g, n, x, 3.16, 0.182, 1.896, 2.718, 108, road=True, weight=0.061)
    for x in (4.7, 7.9, 6.4, 2.6):
        if fit(g, x, W + 0.91, 0.54):
            stop_post(g.child(x, W + 0.91), "STRAND")
            break
    # A real seat with armrests, timetable light box and red TfL-style valance.
    if not fit(g, -0.69, W + 1.948, 1.68):
        return False
    q = g.child(-0.69, W + 1.948)
    for side in [-1, 1]:
        for y in (-0.577, 0.577):
            q.block(side * 1.938, y, 0.23, 0.068, 0.078, 2.427, 178)
        q.block(side * 1.944, 0, 0.436, 0.045, 1.1, 1.621, 229 if side == 1 else 237)
        for z in (0.437, 1.27, 2.042):
            q.block(side * 1.942, 0, z, 0.078, 1.13, 0.051, 242)
    for x in (-0.938, 0, 0.938):
        q.block(x, 0.336, 0.224, 0.101, 0.137, 0.463, 178)
        q.block(x, 0.301, 0.69, 0.041, 0.333, 0.048, 178)
    for k in range(4):
        q.block(0, 0.076 + 0.104 * k, 0.659, 2.65, 0.093, 0.07, 223)
    q.block(0, 0.487, 0.89, 2.65, 0.085, 0.171, 223)
    q.block(0, 0, 2.646, 4.312, 1.56, 0.09, 242)
    q.block(0, -0.699, 2.55, 4.298, 0.166, 0.144, 225)
    q.block(0, -0.438, 2.599, 3.62, 0.15, 0.042, 253)
    for x in [-1.58, -0.791, 0, 0.791, 1.58]:
        q.block(x, 0, 2.733, 0.05, 1.439, 0.04, 178)
    return True


def crossing(d, foot, fit):
    g = street(d)
    for s in (-1, 1):
        t = g.child(0, 0, 0 if s > 0 else pi)
        face(rect(t, 0, W + 1.064, 3.914, 1.431).intersection(foot), 0.245, 109)
        face(rect(t, 0, W + 0.155, 3.88, 0.295), 0.249, 106)
        for dx in (-2.49, 2.46):
            if fit(t, dx, W + 0.784, 0.261):
                if dx < 0:
                    signal(t.child(dx, W + 0.784), 2)
                else:
                    bollard(t, dx, W + 0.784)
        # Reflective studs on both edges, a stop line and local direction.
        for k in range(15):
            face(rect(t, -1.968, (k - 7) * 0.643, 0.116, 0.124), 0.18, 107)
        face(rect(t, -3.192, 2.57, 0.208, 4.78), 0.18, 107)
        letters(
            t.child(0, W - 0.971, -pi / 2),
            "LOOK RIGHT",
            -0.13,
            0,
            0.18,
            2.8,
            0.349,
            107,
            road=True,
            weight=0.115,
        )
        for off in (0.30, W - 0.96):
            pts = [(-3.8 - j * 1.574, off + (0.412 if j % 2 else 0)) for j in range(8)]
            stripe(t, pts, 0.115)


def furnishings(foot, fit, telephone):
    shelters = sum(marks(d, s, fit) for d, s in STOPS)
    for d in CROSS:
        crossing(d, foot, fit)
    phones = racks = 0
    for d in (776, 778, 812, 919, 924, 1010):
        g = street(d)
        if fit(g, 0, W + 1.235, 0.69):
            telephone(g.child(0, W + 1.235, pi / 2))
            phones += 1
    for d in (790, 917):
        g = street(d)
        for j in (-1, 0, 1):
            if fit(g, 1.87 * j, W + 1.24, 0.809):
                v = g.child(1.87 * j, W + 1.24, pi * 0.36)
                stand(v)
                if j != 0:
                    bicycle(v.child(0, -0.131, z=0.235))
                racks += 1
    print(
        "Theatre district stops, shelters, crossings, kiosks, cycle stands",
        len(STOPS),
        shelters,
        len(CROSS),
        phones,
        racks,
    )


def channels(foot):
    # Recessed iron gullies, repair collars and individual kerb blocks.
    drains = covers = 0
    for s in (-1, 1):
        for j in range(705, 1049):
            if min(abs(j - t) for t in CROSS) < 3:
                continue
            g = street(j, s)
            face(rect(g, 0, W + 0.149, 0.017, 0.277).intersection(foot), 0.251, 113)
            if (j + 4 * s) % 14 == 0 and min(abs(j - t[0]) for t in STOPS) > 12:
                u = g.child(0, W - 0.212)
                face(rect(u, 0, 0, 0.719, 0.399).intersection(roads), 0.191, 110)
                for a in range(-4, 5):
                    face(rect(u, a * 0.072, 0, 0.04, 0.317).intersection(roads), 0.194, 113)
                drains += 1
            if (j + 7 * s) % 21 == 0:
                c = g.child(0, W + 1.632)
                table = rect(c, 0, 0, 1.27, 0.658)
                if not foot.contains(table):
                    continue
                face(table, 0.238, 113)
                for dx in (-0.309, 0.309):
                    face(rect(c, dx, 0, 0.579, 0.589), 0.24, 110)
                    for k in (-1, 1):
                        face(rect(c, dx + 0.214 * k, 0, 0.041, 0.129), 0.241, 113)
                covers += 1
            if (
                (j + 2 * s) % 36 == 0
                and min(abs(j - t) for t in CROSS) > 15
                and min(abs(j - t[0]) for t in STOPS) > 13
            ):
                # A circular cover and cutback around the utility trench.
                u = g.child(0, 1.03)
                plate = Point(*u.p(0, 0)[:2])
                seam = rect(u, 0, 0, 2.8, 1.12)
                face(seam, 0.158, 104)
                face(seam.difference(seam.buffer(-0.036)), 0.161, 113)
                for r, z, m in (
                    (0.39, 0.173, 113),
                    (0.35, 0.175, 110),
                    (0.278, 0.176, 113),
                    (0.264, 0.177, 110),
                ):
                    face(plate.buffer(r, quad_segs=6), z, m)
                for k in (-1, 1):
                    face(rect(u, 0, 0.173 * k, 0.088, 0.039), 0.18, 113)
    print("Strand gullies and utility covers", drains, covers)
