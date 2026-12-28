"""Tower Bridge in local coordinates across and along the deck."""

from mesh import beam, box, loft, quad, tri, cap, shell, pi, sin, cos, math


def tower_bridge(P, B):
    stone, facing, slate, window, gold, blue, ivory, red, lamp = range(53, 62)

    def bar(a, b, w, m):
        beam(P(*a), P(*b), w, m, 903)

    def rect(u, v, z, r, s):
        return [P(u + i * r, v + j * s, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    def spire(u, v, r):
        levels = [
            (3, 0.86),
            (4, 0.86),
            (4.35, 1),
            (4.66, 0.94),
            (32, 0.82),
            (32.24, 0.94),
            (32.7, 0.87),
            (43, 0.89),
            (43.42, 1.05),
            (43.9, 0.94),
            (48.65, 1),
            (49, 1.14),
            (49.43, 0.96),
        ]

        def oct(z, k):
            return [
                P(u + r * k * cos((i + 0.5) * pi / 4), v + r * k * sin((i + 0.5) * pi / 4), z) for i in range(8)
            ]

        for i, ((h, k), (h2, k2)) in enumerate(zip(levels, levels[1:])):
            shell(oct(h, k), oct(h2, k2), facing if h2 - h < 1 else stone, 903)
        loft([oct(49.42, 0.98), oct(56.7, 0.073)], slate, 903)
        for i, a in enumerate(oct(49.42, 0.98)):
            beam(a, oct(56.7, 0.07)[i], 0.113, facing, 903)
            if i % 2:
                beam(oct(45, 0.96)[i], oct(48, 0.99)[i], 0.24, window, 903)
        bar((u, v, 56.5), (u, v, 58.9), 0.14, gold)
        bar((u - 0.39, v, 57.7), (u + 0.39, v, 57.7), 0.12, gold)
        B(u, v, 57, 0.39, 0.39, 0.43, gold)

    def portal(v):
        for s in [-1, 1]:
            B(9.8 * s, v, 3, 6.65, 17.85, 14, stone)
        for i in range(18):
            a = pi * i / 18
            b = pi * (i + 1) / 18

            def at(t, side, d=0):
                return (6.54 * cos(t), v + side * d, 9.5 + 5.32 * sin(t))

            for s in (-1, 1):
                A, D = at(a, s, 8.94), at(b, s, 8.94)
                quad(P(*A), P(*D), P(D[0], D[1], 17.1), P(A[0], A[1], 17.1), stone, 903)
                bar(A, D, 0.58, facing)
                bar((A[0] * 1.09, A[1], A[2] + 0.48), (D[0] * 1.09, D[1], D[2] + 0.48), 0.24, stone)
            quad(P(*at(a, -1, 8.94)), P(*at(b, -1, 8.94)), P(*at(b, 1, 8.94)), P(*at(a, 1, 8.94)), stone, 903)
        B(0, v, 17, 26.25, 17.85, 26.5, stone)
        for s in (-1, 1):
            B(s * 13.14, v, 3, 1.4, 16.7, 2.4, stone)
            for h in (15.75, 24, 33, 42.5):
                B(0, v, h, 27.33, 18.77, 0.51, facing)
                B(0, v, h - 0.39, 26.91, 18.52, 0.18, stone)
            for t in (-1, 1):
                spire(s * 12.94, v + t * 8.6, 1.82)
                B(s * 7, v + t * 9.04, 4, 1.35, 0.86, 38, stone)
                B(s * 7, v + t * 9.04, 31, 1.7, 1.24, 0.77, facing)
            for x in range(-12, 13, 2):
                B(x, v + s * 9.05, 43, 0.82, 0.58, 0.88, facing)
            for y in range(-8, 9, 2):
                B(s * 13.16, v + y, 43, 0.65, 0.75, 0.84, facing)
        for axis, wide in [(0, 13.13), (1, 8.94)]:
            for s in [-1, 1]:

                def Q(t, z, offset):
                    if axis == 0:
                        return (s * (wide + offset), v + t, z)
                    return (t, v + s * (wide + offset), z)

                def panel(t, z, w, h, d, m):
                    a, b, c = Q(t, z, d * 0.42)
                    B(a, b, c, d if axis == 0 else w, w if axis == 0 else d, h, m)

                for level, (z, h) in enumerate([(6.3, 6.6), (17.2, 4.9), (26.5, 4.4), (34.7, 5.6)]):
                    xs = [-4.75, 0, 4.75] if axis == 0 else [-9.3, 0, 9.3]
                    for t in xs:
                        if level == 0 and (axis or t != 0):
                            continue
                        centre = t == 0
                        w = 3.42 if centre else 2.03
                        if level == 0:
                            w = 5.1
                        count = 4 if centre else 2
                        if centre:
                            panel(t, z - 0.4, w + 0.78, h + 0.7, 0.38, stone)

                        def pt(x, k):
                            return Q(x, k, 0.49 if centre else 0.19)

                        for i in range(count):
                            x = t + w * ((i + 0.5) / count - 0.5)
                            a = w / count * 0.43
                            tip = z + h - (0 if centre else 0.25)
                            l = tip - a * 1.76
                            quad(
                                P(*pt(x - a, z)),
                                P(*pt(x + a, z)),
                                P(*pt(x + a, l)),
                                P(*pt(x - a, l)),
                                window,
                                903,
                            )
                            tri(P(*pt(x - a, l)), P(*pt(x + a, l)), P(*pt(x, tip)), window, 903)
                            bar(pt(x - a, z), pt(x - a, l), 0.132, facing)
                            bar(pt(x - a, l), pt(x, tip), 0.14, facing)
                            bar(pt(x, tip), pt(x + a, l), 0.14, facing)
                            bar(pt(x - a, z + 0.46 * h), pt(x + a, z + 0.46 * h), 0.14, facing)
                        panel(t, z - 0.26, w + 0.53, 0.23, 1.02 if centre else 0.64, facing)
                        panel(t, z + h, w + 0.32, 0.18, 0.78, facing)
                        if centre:
                            for k in (-1, 1):
                                bar(
                                    pt(t + k * (w / 2 + 0.15), z),
                                    pt(t + k * (w / 2 + 0.15), z + h),
                                    0.34,
                                    facing,
                                )
                            if level in (1, 3):
                                for j in range(7):
                                    bar(
                                        pt(t - 1.65 + j * 0.55, z + 0.02),
                                        pt(t - 1.65 + j * 0.55, z + 0.94),
                                        0.1,
                                        facing,
                                    )
                                bar(pt(t - 1.95, z + 0.94), pt(t + 1.95, z + 0.94), 0.15, facing)
                panel(0, 41.3, 5.32, 6.42, 0.56, stone)
                A = Q(-2.68, 47.72, 0.5)
                C = Q(2.68, 47.72, 0.5)
                D = Q(0, 50.25, 0.5)
                tri(P(*A), P(*C), P(*D), stone, 903)
                bar(A, D, 0.38, facing)
                bar(C, D, 0.38, facing)
                for t in [-1.18, 1.18]:
                    panel(t, 43.7, 1.46, 3.12, 0.85, window)
                    bar(Q(t, 43.7, 0.81), Q(t, 47.1, 0.81), 0.12, facing)
                    for k in [-1, 1]:
                        bar(Q(t + k * 0.72, 46.85, 0.82), Q(t, 47.98, 0.82), 0.22, facing)
                panel(0, 43.1, 5.43, 0.44, 1.06, facing)
        loft(
            [rect(0, v, 43.32, 12.9, 8.76), rect(0, v, 45.1, 11.94, 8.27), rect(0, v, 58.27, 3.66, 0.84)],
            slate,
            903,
        )
        B(0, v, 58.2, 7.65, 2.02, 0.5, gold)
        for j in range(-5, 6):
            x = 0.71 * j
            bar((x, v, 58.43), (x, v, 59.73 + 1.05 * (j % 5 == 0)), 0.135, gold)
            if j > -5:
                bar((x - 0.71, v, 58.64), (x, v, 59.68), 0.12, gold)
        bar((-3.5, v, 59.45), (3.5, v, 59.45), 0.16, gold)
        for j in (-1, 1):
            bar((3.55 * j, v, 58.7), (3.55 * j, v, 62), 0.16, gold)
            B(3.55 * j, v, 59.85, 0.55, 0.55, 0.44, gold)

    def pier(v):
        for base, wid, ht, mat in [
            (-6.1, 10.5, 2.35, 14),
            (-3.75, 10.38, 6.38, stone),
            (2.62, 10.5, 0.52, facing),
        ]:

            def cut(z):
                return [
                    P(
                        t * 15.6 + wid * cos((i - 6) * pi / 12 + (0 if t == 1 else pi)),
                        v + wid * sin((i - 6) * pi / 12 + (0 if t == 1 else pi)),
                        z,
                    )
                    for t in (1, -1)
                    for i in range(13)
                ]

            loft([cut(base), cut(base + ht)], mat, 902)
        for s in (-1, 1):
            for j in range(24):
                a, b = j * pi / 12, (j + 1) * pi / 12
                bar(
                    (s * 15.6 + 10.32 * cos(a), v + 10.32 * sin(a), 3.73),
                    (s * 15.6 + 10.32 * cos(b), v + 10.32 * sin(b), 3.73),
                    0.085,
                    14,
                )
                bar(
                    (s * 15.6 + 10.32 * cos(a), v + 10.32 * sin(a), 3),
                    (s * 15.6 + 10.32 * cos(a), v + 10.32 * sin(a), 3.8),
                    0.083,
                    14,
                )

    for v, sign in [(112, -1), (194, 1)]:
        pier(v)
        portal(v)
        for s in [-1, 1]:
            u = s * 6.95
            for j in range(28):

                def curve(i, h):
                    t = i / 28
                    return (
                        u,
                        v + sign * (9 + 91 * t),
                        34.4 - 50.4 * t + 26.5 * t * t + h * (1.68 + 1.47 * sin(pi * t)),
                    )

                for k in [0, 1]:
                    bar(curve(j, k), curve(j + 1, k), 0.55, blue)
                bar(curve(j, 0), curve(j + 1, 1), 0.245, ivory)
                bar(curve(j, 1), curve(j + 1, 0), 0.245, ivory)
                if j % 2 == 1:
                    q = curve(j, 0)
                    bar(q, (q[0], q[1], 3.25), 0.237, ivory)
                    bar(curve(j, 1), q, 0.37, blue)
                if j in (5, 13, 21):
                    q = curve(j, 0.5)
                    for side in (-1, 1):
                        for r, m, off in [(1.43, blue, 0.28), (1.2, ivory, 0.33), (0.85, red, 0.35)]:
                            for k in range(12):

                                def circle(a):
                                    return P(
                                        u + side * off, q[1] + r * sin(a * pi / 6), q[2] + r * cos(a * pi / 6)
                                    )

                                tri(P(u + side * off, q[1], q[2]), circle(k), circle(k + 1), m, 903)
    for s in [-1, 1]:
        u = s * 7.35
        B(u, 153, 36.62, 3.25, 65, 3.55, window)
        for z in (36.16, 40.35):
            B(u, 153, z, 4.41, 65, 0.5, blue)
            B(u, 153, z + 0.46, 4.44, 65, 0.16, ivory)
        for side in [-1, 1]:
            x = u + side * 2.05
            for i in range(22):
                a = 120.25 + i * 65.5 / 22
                b = 120.25 + (i + 1) * 65.5 / 22
                bar((x, a, 36.6), (x, b, 40.36), 0.27, ivory)
                bar((x, a, 40.36), (x, b, 36.6), 0.27, ivory)
                bar((x, a, 36.5), (x, a, 40.3), 0.14, blue)
                if i % 5 == 1:
                    bar((x, a, 36.4), (x, a, 40.44), 0.09, lamp)
        for k in (132, 153, 174):
            B(u + s * 2.29, k, 36.4, 0.74, 2.56, 5.21, ivory)
            B(u + s * 2.73, k, 37.45, 0.18, 1.57, 2.24, red)
            B(u + s * 2.87, k, 37.5, 0.135, 0.3, 2.22, gold)
            B(u + s * 2.87, k, 38.72, 0.135, 1.62, 0.32, gold)
        for y in range(15, 293, 3):
            B(s * 9.44, y, 3.26, 0.19, 2.9, 0.93, ivory)
            B(s * 9.46, y, 3.27, 0.28, 0.21, 1.2, blue)
            B(s * 9.49, y, 4.31, 0.24, 3.02, 0.21, blue)
            B(s * 9.51, y, 1.31, 0.4, 3.02, 0.56, blue)
            if y % 12 == 3:
                B(s * 8.78, y, 3.32, 0.13, 0.13, 3.54, 14)
                B(s * 8.78, y, 6.86, 0.43, 0.43, 0.57, lamp)
                B(s * 8.78, y, 7.43, 0.58, 0.58, 0.13, 14)
        for i in range(40):
            y = 13 + 7 * i
            B(s * 9.5, y, 2, 0.52, 7, 1.14, blue)
            bar((s * 9.83, y - 3.5, 1.8), (s * 9.83, y, 3), 0.14, ivory)
            bar((s * 9.83, y, 3), (s * 9.83, y + 3.5, 1.8), 0.14, ivory)
