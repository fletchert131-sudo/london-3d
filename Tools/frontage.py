"""Build relief on mapped street elevations and the river-facing landmarks."""

import math, random
from shapely.geometry.polygon import orient
from mesh import box, beam, shaft, quad, tri, cos, sin, pi, prism

stone, lamp, brass, fascia, rail, bay, iron, wood, granite = range(75, 84)


def frontage(i, p, h, k, mat):
    if k == "castle" or (i in (369135026, 369136185, 925643342)):
        return 84
    if i == 1924304:
        return bay
    if i in (535306894, 474081623, 31799088, 160723046):
        return 11
    if i in (145631777, 143415208):
        return 32
    if mat == 30 and h > 21 and k == "apartments" and i % 2 == 1:
        return 35
    if mat == 31 and k in ("commercial", "office") and i % 4 == 0:
        return 36
    return mat


def custom_house():
    X, Y = 145.0, -143.0
    a = -0.197

    def pt(x, y, z):
        return X + cos(a) * x - sin(a) * y, Y + sin(a) * x + cos(a) * y, z

    def B(x, y, z, w, d, h, m=stone):
        box(*pt(x, y, z), w, d, h, m, 1924304, a)

    for cx in [-60.5, 0, 60.5]:
        front = -9.65 if cx == 0 else -5.74
        B(cx, front + 3.66, 0, 24.3, 8.2, 7.11, stone)
        for j in range(5):
            x = cx + (j - 2) * 4.16
            B(x, front - 0.48, 0.36, 2.42, 0.09, 3.45, 71)
            for t in range(10):

                def ar(m):
                    return pt(x + 1.21 * cos(m * pi / 10), front - 0.52, 3.81 + 1.21 * sin(m * pi / 10))

                tri(pt(x, front - 0.52, 3.81), ar(t), ar(t + 1), 71, 1924304)
                beam(ar(t), ar(t + 1), 0.26, stone, 1924304)
                if t % 2 == 0:
                    beam(pt(x, front - 0.62, 3.81), ar(t), 0.06, stone, 1924304)
            B(x, front - 0.57, 0.36, 0.095, 0.145, 3.45, stone)
            B(x, front - 0.57, 3.68, 2.48, 0.145, 0.123, stone)
        for j in range(6):
            x = cx + (j - 2.5) * 4.16
            B(x, front + 0.56, 7.11, 1.9, 1.9, 0.55)
            for z, ht, r in [(7.6, 0.38, 0.89), (7.98, 12.4, 0.63), (20.38, 0.39, 0.76), (20.75, 0.39, 0.9)]:
                shaft(*pt(x, front + 0.56, z), ht, r, stone, 1924304, 12)
            for s in [-1, 1]:
                shaft(*pt(x + s * 0.81, front - 0.13, 20.4), 0.65, 0.26, stone, 1924304, 8)
            B(x, front + 0.53, 21.02, 1.88, 1.88, 0.44)
            if j in (0, 5):
                for q in (1, 2):
                    shaft(*pt(x, front + 0.56 + q * 2.04, 7.11), 14.16, 0.65, stone, 1924304, 10)
        for z, w, d, t, m in [
            (6.1, 24.8, 8.9, 0.5, stone),
            (6.77, 25.3, 9.12, 0.44, stone),
            (21.31, 24.52, 8.2, 1.86, stone),
            (23.17, 25.6, 9.4, 0.55, stone),
            (23.72, 24.75, 8.1, 1.45, stone),
            (25.17, 25.38, 9, 0.34, stone),
        ]:
            B(cx, front + 3.54, z, w, d, t, m)
        for j in range(39):
            B(cx - 11.4 + j * 0.6, front - 0.71, 22.8, 0.24, 0.47, 0.42)
        if cx == 0:
            for j in range(10):
                B(0.21 + j * 0.434 - 2.1, front - 0.591, 21.85, 0.211, 0.086, 0.51, brass)
    for z, d, h, m in [
        (0, 0.8, 0.95, granite),
        (6.24, 0.78, 0.62, stone),
        (7, 1.16, 0.35, stone),
        (21.3, 0.85, 0.45, stone),
        (23.4, 1.1, 0.54, stone),
        (25.8, 0.94, 0.45, stone),
    ]:
        B(0, -0.32, z, 148, d, h, m)
    for j in range(-17, 18):
        x = j * 4.16
        B(x, -0.84, 8.64, 2.31, 0.24, 9.89, 71)
        B(x, -0.97, 18.52, 2.72, 0.61, 0.49, stone)
        B(x, -1.02, 8.3, 2.88, 0.77, 0.38, stone)
        for s in [-1, 1]:
            B(x + s * 1.32, -0.937, 8.56, 0.26, 0.58, 10, stone)
            B(x + s * 0.41, -1.0, 8.57, 0.088, 0.16, 9.99, stone)
        for y in range(10, 19, 2):
            B(x, -1.0, y, 2.44, 0.14, 0.092, stone)
    for j in range(-7, 8):
        B(j * 8.79, 14, 26.15, 1.46, 20, 0.52, 14)


def course(a, b, h, width, mat, i):
    beam((*a, h), (*b, h), width, mat, i)


def relief(i, p, h, k, mat):
    if h < 5 or p.area < 63:
        return
    x, y = p.centroid.coords[0]
    river = abs(y + 182 + 0.34 * x) < 221
    close = river or min(math.hypot(x - a, y - b) for a, b in [(289, 503), (-139, -610), (66, 144)]) < 138
    if i == 1924304:
        custom_house()
        return
    if k == "castle" or mat == 84:
        plan = list(orient(p.simplify(0.69)).exterior.coords)
        for a, b in zip(plan, plan[1:]):
            course(a, b, h - 0.3, 0.48, 75, i)
            count = round(math.dist(a, b) / 1.38)
            for t in range(count):
                f = (t + 0.5) / count
                box(
                    a[0] + (b[0] - a[0]) * f,
                    a[1] + (b[1] - a[1]) * f,
                    h,
                    0.74,
                    0.77,
                    0.78,
                    75,
                    i,
                    math.atan2(b[1] - a[1], b[0] - a[0]),
                )
        return
    if mat not in (30, 31, 32, 33, 34, 35, 36, 10, 11) or k in ("church", "cathedral"):
        return
    from streetfront import draw
    has_retail = draw(i, p, h, k, mat)
    rng = random.Random(i * 71)
    old = mat in (30, 31, 32)
    shade = stone if old else (13 if i % 3 else brass)
    steps = list(orient(p.simplify(0.48)).exterior.coords)
    if not close and p.area < 247:
        return
    balcony = i in (535306894, 474081623, 31799088) or (k == "apartments" and close and i % 4 == 1)
    for a, b in zip(steps, steps[1:]):
        length = math.dist(a, b)
        if length < (4.5 if close else 13):
            continue
        ux = (b[0] - a[0]) / length
        uy = (b[1] - a[1]) / length
        angle = math.atan2(uy, ux)

        def point(u, v, z):
            return a[0] + ux * u + uy * v, a[1] + uy * u - ux * v, z

        def B(u, v, z, w, d, ht, m):
            box(*point(u, v, z), w, d, ht, m, i, angle)

        for z, wd in [(h - 0.56, 0.5), (4.54, 0.41)]:
            course(a, b, z, wd, shade, i)
        if not close:
            continue
        B(length * 0.5, 0.044, 0.02, length, 0.172, 0.59, granite)
        if balcony:
            count = round((h - 4.6) / (4.02 if i == 31799088 else 3.34))
            w = (h - 4.6) / count
            for j in range(count):
                depth = (1.88 + 1.08 * sin(angle * 3 + j * 0.8)) if i == 31799088 else (1.54 if j % 3 else 1.01)
                z = 4.6 + j * w
                B(length * 0.5, depth / 2, z - 0.18, length + 0.1, depth, 0.245, 17 if i != 31799088 else brass)
                B(length * 0.5, depth - 0.126, z, length, 0.074, 1.16, rail)
                B(length * 0.5, depth - 0.126, z + 1.12, length, 0.1, 0.112, 13)
                n = math.ceil(length / 3.51)
                for t in range(n + 1):
                    u = length * t / n
                    B(u, depth - 0.126, z, 0.071, 0.081, 1.15, iron)
                    if t % 3 == 0 and j == 0:
                        B(u, depth - 0.126, z, 0.19, 0.21, h - 4.6, 13)
                    if rng.random() < 0.135:
                        B(u, 0.64, z + 0.08, 0.58, 0.671, 0.68, wood)
        if length > 8 and (old or i % 4 in (1, 2) or i in (160723046, 145631777)):
            n = max(2, round(length / (4.19 if i == 145631777 else 5.6 + 1.9 * (i % 3))))
            pier = 0.69 if old else 0.183
            for j in range(n + 1):
                u = min(length - pier / 2, max(pier / 2, j * length / n))
                B(u, 0.148, 4.5, pier, 0.46, h - 4.83, shade)
                if old:
                    B(u, 0.26, h - 1.72, pier + 0.35, 0.57, 0.57, stone)
                    B(u, 0.184, 4.59, pier + 0.25, 0.54, 0.62, stone)
                if j < n and not has_retail:
                    B(u, 0.15, 0.1, pier + 0.05, 0.48, 4.37, granite if old else iron)
        if i in (145631777, 143415208):
            for sh in (0.21, 0.5, 0.95, 1.31):
                course(a, b, h - sh, 0.54 + sh * 0.43, brass if sh < 0.6 else stone, i)
            if i == 143415208 and -ux < -0.5:
                for t in range(6):
                    u = length * (t + 1) / 7
                    shaft(*point(u, 1.28, 5.1), 15.2, 0.65, 75, i)
                    B(u, 1.28, 20, 1.87, 1.78, 0.73, 75)
                B(length / 2, 1.23, 20.62, length, 3, 1.15, 75)
        if length > 9 and h > 9 and not balcony:
            if old:
                B(length * 0.5, 0.13, h - 1.11, length, 0.41, 0.22, stone)
            if not has_retail and (abs(y + 222 + 0.32 * x) < 86 or i % 3):
                w = min(6.4, length * 0.44)
                u = length * 0.5
                B(u, 0.49, 3.51, w, 1.21, 0.195, fascia)
                B(u, 0.076, 0.08, 2.3, 0.27, 3.4, 71)
                for sign in (-1, 1):
                    B(u + sign * 1.21, 0.18, 0.1, 0.17, 0.33, 3.51, brass)
                    B(u + sign * 0.21, 0.28, 1.06, 0.055, 0.115, 0.65, 13)
                    beam(
                        point(u + sign * w * 0.38, 1.02, 3.64),
                        point(u + sign * w * 0.38, 0.08, 4.48),
                        0.051,
                        iron,
                        i,
                    )
                B(u, 0.75, 3.49, 2.48, 0.073, 0.038, lamp)
                B(u, 1.21, 0.133, 3.42, 1.5, 0.045, granite)
                B(u, 0.225, 0, 0.059, 0.092, 3.47, 13)
    if old and h < 27 and p.area > 370 and i % 4 == 1:
        roof = p.buffer(-1.6)
        if roof.geom_type == "Polygon" and roof.area > 160:
            prism(roof, h + 0.016, h + 1.63, 14, i, 24)
    if p.area > 266 and h > 12:
        c = p.representative_point()
        if c.distance(p.boundary) < 4.4:
            return
        for j in (-1, 1):
            if i % 3 == 2:
                shaft(c.x + j * 1.5, c.y, h, 3.25, 0.78, 14, i, 8)
                shaft(c.x + j * 1.5, c.y, h + 3.17, 0.28, 0.93, 13, i, 8)
            else:
                box(c.x + j * 1.61, c.y, h, 2.83, 6.15, 1.73, 86, i)
                for y0 in (-2, 0, 2):
                    shaft(c.x + j * 1.61, c.y + y0, h + 1.73, 0.16, 0.89, 14, i, 8)
                if i % 4 == 1:
                    beam((c.x + j * 2.7, c.y, h + 1.6), (c.x + j * 2.7, c.y, h + 7), 0.085, 13, i)


def rooftop(i, j, x, y, z, w, d, h, mat, angle):
    def pt(a, b, height):
        return x + cos(angle) * a - sin(angle) * b, y + sin(angle) * a + cos(angle) * b, z + height

    def unit(a, b, height, width, depth, tall, finish):
        box(*pt(a, b, height), width, depth, tall, finish, i + j, angle)

    variant = (i + 3 * j) % 11
    if variant in (1, 3, 9) and w > 3.2:
        eave = min(1.1, h * 0.68)
        rise = min(d * 0.32, h * 0.81)
        unit(0, 0, 0, w, d, eave, 83)
        for side in (-1, 1):
            a, b = side * w * 0.5, side * d * 0.5
            quad(pt(-a, b, eave), pt(a, b, eave), pt(a, 0, eave + rise), pt(-a, 0, eave + rise), 93, i)
            tri(pt(a, -b, eave), pt(a, b, eave), pt(a, 0, eave + rise), 86, i)
        beam(pt(-w * 0.5, 0, eave + rise), pt(w * 0.5, 0, eave + rise), 0.116, iron, i)
        return
    if variant in (2, 7) and j:
        unit(0, 0, 0, w, d, 0.277, 83)
        for side in (-1, 1):
            a, b = side * w * 0.5, side * d * 0.5

            def glass(x, y):
                return pt(x, y, 0.66 + y * 0.133)

            quad(glass(-a, b), glass(a, b), glass(a, b * 0.041), glass(-a, b * 0.041), 94, i)
            unit(0, b * 0.59, 0.25, w * 0.871, 0.08, 0.41 + b * 0.078, iron)
        return
    unit(0, 0, 0, w, d, h, 86 if variant in (4, 5, 8, 10) else mat)
    if w > 5:
        for side in (-0.24, 0.24):
            unit(side * w, 0, h, w * 0.31, d * 0.65, 0.26, 95 if variant % 2 else 14)
    if w > 8 and variant % 3 == 0:
        unit(0, -0.386 * d, h, w * 0.91, 0.183, 0.275, 13)
        for side in (-0.42, 0.42):
            unit(side * w, 0, h, 0.183, d * 0.81, 0.275, 13)
