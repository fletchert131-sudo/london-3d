"""North Dock, North Quay and the eastern offices. See Tests/NorthQuay.md."""

import gzip
import json
from math import cos, pi, sin
from random import Random

import mesh
from bank_forms import Frame
from eastbank import edges, lantern, seat
from pancras import course, panel, prism
from riverlight import plant
from riverside import crown
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

GLASS, WARM, COOL, LOBBY, SHADE, RUST, CLAY, FILM, FRIT, OAK, YARD, STRIP = range(64640, 64652)
SPECIAL, STEEL, INK, LOUVRE, PALE, SLATE = 235, 227, 228, 229, 222, 221
ANGLE = -0.17225


def finish(g, m):
    return g.child(0, 0, key=m)


def lights(g, x, z, w, h, mat, depth=0.095):
    panel(finish(g, mat), x, -depth, z, w, h, SPECIAL)


def rectangle(w, d):
    return [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]


def line_of_windows(g, w, lo, hi, bays, rng, occupation):
    # Adjacent rooms share a tenant. A blind, recess and return line break the reflections.
    bay = w / bays
    k = 0
    while k < bays:
        run = min(bays - k, rng.randint(1, 4))
        light = rng.random()
        mat = GLASS if light > occupation else (COOL if light < occupation * 0.39 else WARM)
        for j in range(k, k + run):
            x = bay * (j + 0.5) - w / 2
            lights(g, x, lo, bay - 0.14, hi - lo, mat, 0.123)
            if mat != GLASS:
                lights(g, x, hi - 0.266, bay - 0.55, 0.129, STRIP, 0.141)
            if rng.random() < 0.31:
                lights(g, x, hi - 0.87, bay - 0.24, 0.82, SHADE, 0.155)
        k += run


def roof(g, w, z, mat):
    course(g, 0, -0.14, z - 0.52, w, 0.51, 0.82, mat)
    course(g, 0, -0.16, z + 0.27, w + 0.1, 0.61, 0.111, STEEL)
    panel(g, 0, -0.667, z - 0.43, w, 0.105, INK)


def lobby(g, w, z, entrance=False):
    n = max(1, round(w / 4.72))
    lights(g, 0, 0.22, w, z - 0.39, LOBBY, 0.138)
    course(g, 0, 0, z - 0.53, w, 0.66, 0.54, INK)
    for j in range(n):
        x = w * ((j + 0.5) / n - 0.5)
        course(g, x, 0, 0.15, 0.24, 0.39, z - 0.61, STEEL)
        if j % 2 == 0:
            lights(g, x, 2.87, w / n - 0.62, 0.09, STRIP, 0.176)
    if entrance and w > 12:
        g.block(0, -1.16, 4.17, 11.4, 2.63, 0.37, INK)
        for x in (-4.75, -2.68, 2.68, 4.75):
            g.block(x, -0.675, 0.085, 0.207, 1.16, 4.12, STEEL)
        for j in range(7):
            finish(g, STRIP).block((j - 3) * 1.54, -1.37, 4.132, 0.146, 1.83, 0.065, SPECIAL)
        lights(g, 0, 4.26, 10.99, 0.085, STRIP, 2.501)
        for x in (-1.15, 1.15):
            lights(g, x, 0.18, 2.22, 3.89, GLASS, 0.327)
            course(g, x, 0, 1.1, 0.081, 0.4, 0.51, STEEL)


def offices(site):
    # Adapt the Opus 5.6 paired-storey study to measured floor counts and real wall spans.
    # Thin floors, paired fins and deep frames deliberately vary from plot to plot.
    profiles = [
        (177143626, 16, 1, 7.2, 0.28),
        (193611490, 13, 2, 6.05, 0.24),
        (31106556, 12, 0, 6.16, 0.295),
        (5986920, 15, 1, 5.35, 0.25),
        (140124689, 17, 2, 5.19, 0.24),
        (175512094, 15, 3, 7.06, 0.26),
        (183242126, 17, 1, 6.19, 0.183),
        (26629535, 5, 4, 4.81, 0.31),
        (140124688, 4, 0, 4.38, 0.16),
        (435655381, 3, 4, 3.8, 0.147),
    ]
    for uid, floors, style, base, amount in profiles:
        shape, h = site[uid]
        rng = Random(uid)
        f = Frame(0, 0, 0, key=64520 + style)
        ring = list(orient(shape).exterior.coords)[:-1]
        faces = list(edges(f, ring))
        # Keep entrance canopies on the forecourt, inside the pavement.
        main = max(range(len(faces)), key=lambda i: faces[i][1] if faces[i][0].c > 0 else 0)
        for face, (g, w) in enumerate(faces):
            if w < 3:
                continue
            mat = [STEEL, INK, LOUVRE, PALE, STEEL][style]
            n = max(1, round(w / [5.3, 4.6, 6.1, 6.55, 4.3][style]))
            pitch = (h - 0.68 - base) / (floors - 1)
            lobby(g, w, base, face == main and uid in (31106556, 175512094, 26629535))
            lights(g, 0, base, w, h - base, GLASS, 0.047)
            for k in range(floors - 1):
                z = base + k * pitch
                deep = (k % 2 == 0 and style in (0, 3)) or (style == 2 and k % 4 == 0)
                depth = 0.51 if deep else 0.266
                high = 0.773 if deep else 0.439
                course(g, 0, -0.08, z, w, depth, high, mat)
                line_of_windows(g, w, z + high + 0.011, z + pitch - 0.087, n, rng, amount)
                if style == 1:
                    panel(g, 0, -0.366, z + 0.126, w, 0.098, STEEL)
            for k in range(n + 1):
                x = w * (k / n - 0.5)
                course(g, x, 0, base, 0.43 if style in (0, 3) else 0.218, 0.54, h - base, mat)
                if k < n:
                    panel(g, x + w / (2 * n), -0.191, base, 0.111, h - base, INK)
                if style == 2:
                    course(g, x + 0.327, 0, base, 0.134, 0.71, h - base, STEEL)
            roof(g, w, h, mat)
        plant(shape, h, 64520 + style, 4 if h > 30 else 1)
        # A high-level screened plant room on the broad east offices.
        if uid in (31106556, 5986920, 140124689, 175512094, 183242126):
            x, y = shape.representative_point().coords[0]
            t = Frame(x, y, ANGLE, key=64521)
            if not shape.contains(Polygon([t.p(i, j)[:2] for i, j in rectangle(17, 12)])):
                continue
            t.block(0, 0, h - 0.04, 16.78, 11.69, 2.91, LOUVRE)
            for g, w in edges(t, rectangle(16.9, 11.8)):
                for k in range(6):
                    course(g, 0, 0, h + 0.21 + k * 0.423, w, 0.19, 0.143, STEEL)
            for j in [-5.1, 0, 5.1]:
                for k in (-2.65, 2.65):
                    t.lathe(j, k, [(h + 2.8, 1.96), (h + 3.53, 1.71)], STEEL, 12)
                    t.lathe(j, k, [(h + 3.54, 1.57), (h + 3.61, 1.57)], INK, 12)


def laboratory():
    # One North Quay, 23 levels with a deep street base, two cut-backs and screened services.
    f = Frame(4498.6, -312.36, ANGLE, key=64535)
    rng = Random(18041)
    for x, y, w, d, b, h, n in [
        (0, 0, 56.0, 66.9, 0.12, 11.42, 2),
        (0, 0, 55.8, 66.7, 11.42, 43.72, 6),
        (-1.2, 2.8, 52.9, 60.35, 43.72, 86.62, 8),
        (-2.8, 4.15, 49.7, 56.9, 86.62, 117.21, 7),
    ]:
        t = f.child(x, y)
        ring = rectangle(w, d)
        prism(t, ring, b, h, INK, SLATE)
        pitch = (h - b) / n
        for i, (g, length) in enumerate(edges(t, ring)):
            if b < 1:
                lobby(g, length, 5.67, i == 0)
            bays = round(length / 3.02)
            for k in range(n):
                if b < 1 and not k:
                    continue
                z = b + pitch * k
                lights(g, 0, z, length, pitch, GLASS, 0.071)
                line_of_windows(g, length, z + 0.54, z + pitch - 0.19, bays, rng, 0.18)
                course(g, 0, -0.097, z, length, 0.25, 0.45, INK)
                panel(g, 0, -0.36, z + 0.074, length, 0.103, STEEL)
            for j in range(bays + 1):
                x = length * (j / bays - 0.5)
                warm = abs(x) / length < 0.215 and i in (0, 2) or j % 7 in (0, 1)
                ceramic = finish(g, RUST if warm else CLAY)
                course(
                    ceramic,
                    x,
                    -0.084,
                    b,
                    0.55 if j % 4 == 0 else 0.367,
                    0.84 if j % 4 == 0 else 0.706,
                    h - b,
                    SPECIAL,
                )
                if j % 4 == 0:
                    course(g, x + 0.33, -0.087, b, 0.112, 0.636, h - b, LOUVRE)
            course(g, 0, -0.092, h - 0.65, length, 0.906, 0.591, STEEL)
            if b > 1:
                lights(g, 0, h - 0.228, length - 0.94, 0.086, STRIP, 1.02)
            if 11 < h < 110 and i in (0, 1):
                course(g, 0, 0, h, length, 0.128, 1.09, LOUVRE)
                course(g, 0, 0, h + 1.09, length, 0.185, 0.105, STEEL)
    r = f.child(-4, 4.3)
    r.block(0, 0, 117.18, 44, 49.73, 6.24, LOUVRE)
    for g, w in edges(r, rectangle(44, 49.73)):
        for j in range(12):
            course(g, 0, 0, 117.31 + j * 0.49, w, 0.28, 0.176, STEEL)
        for k in range(10):
            course(g, w * (k / 10 - 0.5), 0, 117.21, 0.289, 0.429, 6.27, INK)
        course(g, 0, 0, 123.4, w, 0.328, 0.4, STEEL)
    for x in [-18, 18]:
        for y in [-20, 20]:
            r.lathe(x, y, [(123.42, 0.19), (123.63, 0.19)], 125, 7)


def canopy(site):
    # Bearings follow the dock wall. The bow overhangs the stepped west end.
    f = Frame(4643.04, -428.22, ANGLE, key=64532)
    ring = list(orient(site).exterior.coords)[:-1]
    for g, w in edges(Frame(0, 0, 0, key=64532), ring):
        if w < 1:
            continue
        lights(g, 0, 0.08, w, 12.13, GLASS, 0.122)
        for j in range(3):
            course(g, 0, -0.102, 3.86 * j + 0.73, w, 0.306, 0.67, STEEL)
            n = round(w / 7.23)
            for i in range(n):
                x = w * ((i + 0.5) / n - 0.5)
                if (i + j * 3) % 7 in (0, 1, 4):
                    lights(g, x, 3.86 * j + 1.58, w / n - 0.33, 2.52, WARM if j != 1 else COOL, 0.188)
        for j in range(round(w / 3.57)):
            x = w * (j / round(w / 3.57) - 0.5)
            course(g, x, -0.1, 0.43, 0.244, 0.388, 11.71, INK)
        course(g, 0, -0.07, 11.69, w, 0.52, 0.629, STEEL)
        lights(g, 0, 11.59, w, 0.088, STRIP, 0.53)
    # Public roof garden on the lower deck. The open diamonds span real planting.
    f.block(1, 0, 12.154, 267.12, 30.91, 0.204, 105)
    for sign in [-1, 1]:
        f.block(6, sign * 15.24, 12.37, 275, 0.42, 1.01, SLATE)
        for i in range(-8, 9):
            x = i * 7.7
            y = sign * (8.43 + 1.1 * cos(i * 1.91))
            f.block(x, y, 12.35, 7.52, 6.28, 0.49, LOUVRE)
            f.block(x, y, 12.841, 7.19, 5.87, 0.051, 41)
            crown(
                *f.p(x, y, 12.884),
                5.13 + 1.54 * sin(i * 3.76 + sign),
                2.824,
                5015 + i * 5 + sign,
                small=True,
            )
        for i in [-1, 1]:
            wing = f.child(99 * i, 0)
            wing.block(0, 0, 12.36, 64, 26.55, 5.13, INK)
            g = wing.child(0, sign * 13.28, pi if sign > 0 else 0)
            line_of_windows(g, 64, 12.74, 17.1, 18, Random(17311 + i + sign), 0.58)
            for j in range(17):
                course(g, 3.72 * (j - 8), 0, 12.19, 0.22, 0.36, 5.3, STEEL)
            wing.block(0, 0, 17.53, 64.4, 27, 0.28, SLATE)
    # Alternately offset timber nodes. Edge strips taper toward the tips of both cantilevers.
    timber = finish(f, OAK)

    def pt(i, j):
        angle = (j - 6) * pi / 14
        half = 151 - 16 * (1 - cos(angle))
        u = i / 48
        return (
            (2 * u - 1) * half + (j % 2) * 3.04 * sin(pi * u),
            18.65 * sin(angle),
            13.1 + 14.9 * cos(angle),
        )

    for j in range(13):
        for i in range(49):
            a = pt(i, j)
            if i < 48:
                timber.rail(a, pt(i + 1, j), 0.26 if j not in (0, 12) else 0.51, SPECIAL)
            if j == 12:
                continue
            d = pt(i, j + 1)
            timber.rail(a, d, 0.346 if i and i < 48 else 0.57, SPECIAL)
            if i == 48:
                continue
            b, c = pt(i + 1, j), pt(i + 1, j + 1)
            if (i + j) % 2:
                timber.rail(b, d, 0.294, SPECIAL)
                tris = [(a, b, d), (d, b, c)]
            else:
                timber.rail(a, c, 0.294, SPECIAL)
                tris = [(a, b, c), (a, c, d)]
            if (17 <= i <= 30 and 3 <= j <= 8 and (4 <= j <= 7 or i % 3 != 0)) or (
                i in (15, 16, 31, 32) and 5 <= j <= 6
            ):
                continue
            for k, tri in enumerate(tris):
                mid = tuple(sum(p[h] for p in tri) / 3 for h in range(3))
                bulge = f.p(mid[0], mid[1] * 1.009, mid[2] + 0.14)
                for m in range(3):
                    mesh.tri(
                        f.p(*tri[m - 1]),
                        f.p(*tri[m]),
                        bulge,
                        SPECIAL,
                        FRIT if (i * 11 + j * 3 + k) % 5 == 0 else FILM,
                    )
    for i in range(-21, 22):
        for s in (-1, 1):
            x = i * 6.15
            timber.rail((x, 15.27 * s, 12.31), (x, 18.207 * s, 16.425), 0.37, SPECIAL)
            finish(f, STRIP).block(x, 16.23 * s, 14.09, 5.58, 0.119, 0.154, SPECIAL)


def works():
    # Keep service road 199827373 / 704736118 and the existing Skills Centre free.
    f = Frame(0, 0, 0, key=64531)
    hard = finish(f, YARD)
    area = [
        (4536, -362),
        (4694, -390),
        (4699, -354),
        (4659, -345),
        (4614, -344),
        (4614, -334),
        (4657, -336),
        (4661, -309),
        (4548, -284),
        (4534, -289),
    ]
    mesh.cap([[hard.p(x, y, 0.103) for x, y in area]], SPECIAL, YARD)
    for g, w in edges(f, area):
        if w < 6:
            continue
        course(g, 0, 0, 0.135, w, 0.219, 2.33, LOUVRE)
        course(g, 0, 0, 2.42, w, 0.312, 0.164, STEEL)
        n = round(w / 3.32)
        for i in range(n):
            course(g, w * (i / n - 0.5), 0, 0.117, 0.127, 0.273, 2.37, STEEL)
            if i % 5 == 2:
                lights(g, w * (i / n - 0.5), 2.312, 0.96, 0.122, STRIP, 0.33)
    # Shallow site pads follow the local development parcels. Services and lighting are indicative.
    for j, (x, y, w, d, a) in enumerate(
        [
            (4547, -344, 31, 14, ANGLE),
            (4569, -304, 27, 22, -0.233),
            (4600, -313, 18, 23, -0.24),
            (4634, -317, 27, 15, -0.17),
            (4644, -365, 42, 13, ANGLE),
        ]
    ):
        t = f.child(x, y, a)
        t.block(0, 0, 0.113, w, d, 0.224, SLATE)
        for side, width in edges(t, rectangle(w, d)):
            side.block(0, 0, 0.315, width, 0.785, 0.77, STEEL)
        for i in range(-2, 3):
            t.block(i * w * 0.171, 0, 0.343, 0.204, d, 0.091, LOUVRE)
            t.lathe(i * w * 0.175, d * 0.33, [(0.39, 0.85), (1.39, 0.7)], INK, 8)
        if j in (1, 4):
            for k in (-1, 1):
                t.block(w * 0.246 * k, 0, 0.44, 10.3, 4.1, 3.42, PALE)
                t.block(w * 0.246 * k, 0, 3.86, 10.55, 4.36, 0.24, STEEL)
                for i in range(-2, 3):
                    lights(
                        t.child(w * 0.246 * k, -2.06), i * 1.85, 1.66, 1.36, 1.54, COOL if i % 3 else GLASS
                    )
    # Quayside stone coping, interrupted guardrail and service lights.
    quay = Frame(4580.8, -377.59, -0.1746, key=64531)
    quay.block(0, 0, 0.078, 229, 5.38, 0.071, 105)
    for j in range(-17, 18):
        x = j * 6.47
        g = quay.child(x, -2.12)
        g.block(0, 0, 0.152, 6.42, 0.84, 0.366, STEEL)
        g.block(0, 0, 1.28, 6.47, 0.111, 0.115, INK)
        g.block(0, 0, 0.51, 0.157, 0.132, 0.71, INK)
        if j % 2 == 0:
            g.block(0, 0.79, 0.155, 0.211, 0.214, 5.19, INK)
            g.block(0, 0.79, 5.32, 0.66, 0.68, 0.18, STEEL)
            finish(g, STRIP).block(0, 0.79, 4.76, 0.451, 0.489, 0.554, SPECIAL)
        if j % 4 == 1:
            seat(g, 0, 1.12, pi)
    for i in range(10):
        x = 4512 + i * 14.69
        y = -269.5 - (x - 4512) * 0.252
        g = f.child(x, y, -0.247)
        if i % 2 == 0 and i > 1:
            lantern(g, 0, -1.51)
        if i >= 2:
            crown(x, y, 0.088, 6.75 + sin(i * 3.1), 2.35, 50340 + i, small=True)
    for x in (4552, 4593, 4621, 4663):
        t = f.child(x, -304 - (x - 4552) * 0.389)
        t.block(0, 0, 0.14, 0.19, 0.19, 9.88, INK)
        t.block(0, 0, 9.91, 2.34, 0.78, 0.39, STEEL)
        finish(t, STRIP).block(0, 0, 9.81, 2.2, 0.73, 0.15, SPECIAL)


def canada_square(site, garden):
    # The trading floors at 20 Canada Square have a fine, projecting metal brise soleil.
    p, h = site[177143626]
    f = Frame(0, 0, 0, key=64528)
    for g, w in edges(f, list(orient(p).exterior.coords)[:-1]):
        if w < 4:
            continue
        for j in range(14):
            z = 12.2 + j * 4.148
            course(g, 0, -0.39, z, w, 1.07, 0.23, STEEL)
            course(g, 0, -1.392, z - 0.28, w, 0.081, 0.083, LOUVRE)
        n = round(w / 3.18)
        for j in range(n):
            x = w * ((j + 0.5) / n - 0.5)
            panel(g, x, -1.423, 11.81, 0.124, h - 9.4, STEEL)
            if j % 3 == 1:
                g.rail((x, -1.46, 12.05), (x, -1.46, h + 2.4), 0.126, STEEL)
            g.rail((x, -0.24, h + 1.05), (x, -2.71, h + 2.13), 0.168, STEEL)
        course(g, 0, -2.59, h + 2.01, w, 0.171, 0.31, STEEL)
        course(g, 0, -1.74, h + 1.64, w, 0.124, 0.221, SLATE)
    plant(p, h, 64528, 4)
    # Stretch bronze branches over the terraces of YY London at South Colonnade.
    p, h = site[193611490]
    for g, w in edges(f, list(orient(p).exterior.coords)[:-1]):
        if w < 6:
            continue
        n = round(w / 6.34)
        for j in range(n):
            x = w * ((j + 0.5) / n - 0.5)
            for b in [0, 20, 40]:
                g.rail((x, -0.72, b + 0.3), (x, -0.72, b + 10.1), 0.53, 215)
                for sign in [-1, 1]:
                    g.rail((x, -0.72, b + 10), (x + sign * w / (2 * n), -0.72, b + 16.37), 0.44, 215)
                    g.rail(
                        (x + sign * w / (2 * n), -0.72, b + 16.37),
                        (x + sign * w / (2 * n), -0.72, b + 19.91),
                        0.412,
                        215,
                    )
    # The ends and raised ridge of the shopping centre roof are visible below the offices.
    f = Frame(4737.63, -597.24, ANGLE, key=64526)
    for y in (-9, 9):
        for i in range(-2, 3):
            g = f.child(i * 14, y)
            g.block(0, 0, 25.01, 13.73, 7.96, 1.18, LOUVRE)
            for s in (-1, 1):
                g.face((-6.6, 0, 28.1), (6.6, 0, 28.1), (6.6, 3.92 * s, 26.2), (-6.6, 3.92 * s, 26.2), 191)
                for j in range(-3, 4):
                    g.rail((j * 2.14, 0, 28.16), (j * 2.14, 3.94 * s, 26.21), 0.157, STEEL)
                for x in (-6.61, 6.61):
                    mesh.tri(g.p(x, 0, 28.1), g.p(x, 3.92 * s, 26.2), g.p(x, 0, 26.2), STEEL, g.key)
            g.block(0, 0, 28.04, 13.38, 0.21, 0.196, STEEL)
    # Contain all tree bases and seats within the oval lawn. Leave the centre open.
    inset = garden.buffer(-2.37)
    for i in range(17):
        # Preserve the eastern lawn's existing trees and open view along the park.
        if i in (9, 10):
            continue
        p = inset.exterior.interpolate(i / 17, normalized=True)
        if i % 4 != 0:
            crown(p.x, p.y, 0.074, 6.9 + 2.12 * cos(i), 2.59, 51043 + i, small=True)
        else:
            g = Frame(p.x, p.y, ANGLE, key=64530)
            seat(g, 0, 0, 0)
            lantern(g, 1.41, 0)


def draw():
    with gzip.open(mesh.root / "Model/districts.json.gz") as source:
        raw = json.load(source)
        records = raw["buildings"]
        garden = next(Polygon(p[0]) for i, p, *_ in raw["parks"] if i == 183242125)
    ids = {
        177143626,
        193611490,
        281015404,
        31106556,
        5986920,
        140124689,
        175512094,
        183242126,
        26629535,
        140124688,
        435655381,
    }
    site = {
        uid: (Polygon(p[0]), 9.86 if uid == 435655381 else h) for uid, p, h, *_ in records if uid in ids
    }
    assert set(site) == ids
    offices(site)
    canada_square(site, garden)
    laboratory()
    canopy(site[281015404][0])
    works()
