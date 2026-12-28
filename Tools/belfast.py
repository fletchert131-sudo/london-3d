"""The permanently moored cruiser, bow to the west."""

from mesh import box, loft, beam, shell, cap, quad, pi, cos, sin


def belfast():
    grey, hull, deck, dark, pale, glass, buff = range(62, 69)
    theta = -0.291

    def P(x, y, z):
        return (221 + x * cos(theta) - y * sin(theta), -376.8 + x * sin(theta) + y * cos(theta), z)

    def cube(x, y, z, w, d, h, m=grey):
        box(*P(x, y, z), w, d, h, m, 512, theta)

    def tube(a, b, r, m=grey):
        beam(P(*a), P(*b), r, m, 512)

    def ring(x, y, z, w, d, n=14):
        return [P(x + w * cos(i * 2 * pi / n), y + d * sin(i * 2 * pi / n), z) for i in range(n)]

    def roundel(x, y, z, w, d, h, m=grey, n=14):
        loft([ring(x, y, z, w, d, n), ring(x, y, z + h, w, d, n)], m, 512)

    def cabin(x, y, z, w, d, h, mat=grey, bevel=0.85):
        def course(z, w, d):
            a, b = w * 0.5, d * 0.5
            r = min(a * 0.75, b * 0.75, bevel)
            return [
                P(x + u, y + v, z)
                for u, v in [
                    (-a, -b + r),
                    (-a + r, -b),
                    (a - r, -b),
                    (a, -b + r),
                    (a, b - r),
                    (a - r, b),
                    (-a + r, b),
                    (-a, b - r),
                ]
            ]

        loft([course(z, w, d), course(z + h, w, d)], mat, 512)
        loft([course(z + h, w + 0.32, d + 0.32), course(z + h + 0.18, w + 0.32, d + 0.32)], pale, 512)

    stations = [
        (-93, 0.1, 3.65),
        (-88, 2.13, 3.04),
        (-81, 3.89, 2.5),
        (-69, 6.53, 1.66),
        (-58, 8.36, 1.23),
        (-41, 9.83, 1.08),
        (-25, 10.45, 1.04),
        (18, 10.54, 1.04),
        (36, 10.02, 0.88),
        (54, 9.26, 0.65),
        (67, 8.61, 0.43),
        (76, 7.72, 0.33),
        (84, 6.57, 0.33),
        (89, 5.02, 0.48),
        (92, 2.78, 0.66),
        (92.75, 0.1, 0.68),
    ]

    def section(scale, height, length):
        return [
            P(x * length, y * s * scale, height if height is not None else z)
            for s in (-1, 1)
            for x, y, z in (stations if s < 0 else reversed(stations))
        ]

    keel = section(0.72, -7.3, 0.956)
    low = section(0.89, -5.17, 0.975)
    high = section(0.96, -3.38, 0.988)
    rim = section(1, None, 1)
    shell(keel, low, dark, 512)
    shell(low, high, hull, 512)
    shell(high, rim, hull, 512)
    cap([rim], deck, 512)
    for j, a in enumerate(rim):
        b = rim[j - 1]
        for dz, w, m in [(0, 0.19, pale), (0.92, 0.064, grey), (0.45, 0.048, grey)]:
            beam((a[0], a[1], a[2] + dz), (b[0], b[1], b[2] + dz), w, m, 512)
        n = max(1, round(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 / 2.65))
        for t in range(n):
            v = tuple(a[i] + (b[i] - a[i]) * t / n for i in range(3))
            beam(v, (v[0], v[1], v[2] + 0.96), 0.063, grey, 512)
    cabin(-6, 0, 1, 102, 14.2, 2.65, hull, 1.65)
    cabin(-11, 0, 3.77, 68, 11.5, 2.46, grey, 1.35)
    for x, h, w, d, z in [
        (-34, 2.7, 19, 12, 6.35),
        (-35, 2.36, 13, 14, 9.2),
        (-35, 2.5, 10.2, 10.5, 11.7),
        (-34, 1.16, 9.1, 8.9, 14.27),
        (32, 2.24, 16, 11.9, 3.85),
        (32, 2.7, 10, 8.1, 6.2),
        (32, 1.7, 8, 6.1, 9.1),
    ]:
        cabin(x, 0, z, w, d, h, grey, 1.68)
        cabin(x, 0, z + h - 0.72, w + 0.14, d + 0.1, 0.54, glass, 1.68)
        for side in [-1, 1]:
            for j in range(1, int(w) - 1):
                cube(x - w / 2 + j, side * (d * 0.5 + 0.11), z + h - 0.75, 0.087, 0.10, 0.63, pale)
    for x, z in [(-34, 15.51), (32, 10.96)]:
        roundel(x, 0, z, 2, 2, 1.75)
        cabin(x, 0, z + 1.67, 3.65, 5, 1.4)
        cube(x, 0, z + 1.98, 1.1, 7.7, 0.6)
        cube(x, 0, z + 3, 1.63, 1.81, 0.44, dark)
    for x, h in [(-14, 17.8), (12, 16.1)]:

        def funnel(z, f):
            return ring(x + 0.067 * (z - 6), 0, z, 3.51 * f, 2.48 * f, 22)

        loft([funnel(4, 1.16), funnel(h - 1, 1)], grey, 512)
        loft([funnel(h - 1, 1.025), funnel(h, 1.012)], dark, 512)
        for z in [8.3, 10.9, 13.7]:
            loft([funnel(z, 1.135), funnel(z + 0.11, 1.135)], pale, 512)
        for s in (-1, 1):
            tube((x - 2, 2.32 * s, 5), (x - 1, 2.32 * s, h - 1.1), 0.27, grey)
            tube((x - 1, 2.32 * s, h - 1.1), (x - 0.5, 1.98 * s, h), 0.25, dark)
            for j in range(7):
                tube((x - 2.12 + j * 0.61, s * 2.33, 6.4), (x - 1.52 + j * 0.61, s * 2.14, h - 1), 0.085)
        for j in range(-5, 6):
            w = 2.03 * (1 - (j / 6) ** 2) ** 0.5
            tube(
                (x + 0.067 * (h - 6) + j * 0.53, -w, h + 0.05),
                (x + 0.067 * (h - 6) + j * 0.53, w, h + 0.05),
                0.08,
                grey,
            )
        for j in range(2, 22):
            zz = 6 + j * 0.47
            if zz > h:
                break
            tube((x + 4.04 + zz * 0.027, -0.36, zz), (x + 4.04 + zz * 0.027, 0.36, zz), 0.047, dark)
        for side in (-0.36, 0.36):
            tube((x + 4.2, side, 6), (x + 4.04 + h * 0.027, side, h), 0.082)
    for pos, h in [(-24, 35.25), (24, 30.4)]:

        def corner(i, j):
            step = i / 8.0
            d = 2.64 - 1.94 * step
            return (
                pos + 0.66 * step + (-0.76 if j % 4 in (0, 3) else 0.76) * d,
                (-1 if j % 4 < 2 else 1) * d,
                5.4 + (h - 9.2) * step,
            )

        for j in range(4):
            for i in range(8):
                a, b = corner(i, j), corner(i + 1, j)
                c, d = corner(i, j + 1), corner(i + 1, j + 1)
                m = dark if i >= 5 else grey
                tube(a, b, 0.237 - 0.014 * i, m)
                tube(b, d, 0.139, m)
                tube(a, d, 0.085, m)
                tube(b, c, 0.085, m)
        for sign in (-1, 1):
            tube((pos + sign * 17, sign * 6, 5.4), (pos + 0.7, 0, h - 3), 0.063, dark)
            for k in (0, 1):
                z = h - 9.4 + k * 4.61
                y = (9.25 - 3.06 * k) * sign
                tube((pos + 0.6, 0, z), (pos + 0.6, y, z), 0.181, pale)
                tube((pos + 0.6, 0, z - 2.1), (pos + 0.6, y, z), 0.117, grey)
                tube((pos + 0.6, 0, z + 3.3), (pos + 0.6, y, z), 0.048, dark)
                for t in range(1, 6):
                    tube((pos + 0.6, y * t / 6, z - 2.1 * (1 - t / 6)), (pos + 0.6, y * t / 6, z + 0.43), 0.067)
                tube((pos + 0.6, y, z - 0.51), (pos + 0.6, y, z + 1.85), 0.065)
                cube(pos + 0.6, y, z + 0.038, 0.175, 0.25, 0.24, 89)
        for z, r in [(h - 11.5, 2.23), (h - 6.3, 1.8), (h - 3.76, 1.47)]:
            roundel(pos + 0.62, 0, z, r, r, 0.36)
            for j in range(10):

                def A(j, dz):
                    return pos + 0.62 + r * cos(j * pi / 5), r * sin(j * pi / 5), z + dz

                tube(A(j, 0.25), A(j, 1.15), 0.066)
                tube(A(j, 1.15), A(j + 1, 1.15), 0.063)
        cube(pos + 0.65, 0, h - 3.6, 1.2, 1.2, 2.35, grey)
        for j in range(-12, 13):
            yy = j * 0.283
            xx = pos + 0.64 - 0.057 * yy * yy
            tube((xx, yy, h - 1.94), (xx - 0.23, yy, h + 0.22), 0.076, dark)
            if j < 12:
                for k in range(5):
                    z = h - 1.92 + k * 0.535
                    tube(
                        (xx - 0.057 * k, yy, z),
                        (pos + 0.64 - 0.057 * (yy + 0.283) ** 2 - 0.057 * k, yy + 0.283, z),
                        0.07,
                        grey,
                    )
        tube((pos + 1.42, 0, h - 3.55), (pos + 1.42, 0, h + 4.14), 0.147, dark)
        cube(pos + 1.42, 0, h + 4.14, 0.19, 0.19, 0.26, 21)
    for s in range(-2, 3):
        tube((-23.7, s, 30), (24.6, s, 26), 0.041, dark)
    for x, z, sign in [(-65, 1.75, -1), (-51, 4.22, -1), (48, 3.73, 1), (63, 0.8, 1)]:
        roundel(x, 0, z - 0.54, 3.86, 3.86, 1.66, grey)

        def turret(t, h):
            return [
                P(x + sign * a * t, b * t, z + h)
                for a, b in [
                    (-4, -2.7),
                    (-2.8, -4),
                    (1, -4),
                    (3.5, -2.57),
                    (3.5, 2.57),
                    (1, 4),
                    (-2.8, 4),
                    (-4, 2.7),
                ]
            ]

        loft([turret(1.0, 0.86), turret(1.04, 1.84), turret(0.87, 4.08)], grey, 512)
        for b in (-1.58, 0, 1.58):
            tube((x + sign * 2.8, b, z + 2.14), (x + sign * 6.12, b, z + 2.71), 0.69, dark)
            tube((x + sign * 5.2, b, z + 2.55), (x + sign * 14.5, b, z + 4.13), 0.314, grey)
            tube((x + sign * 14.48, b, z + 4.13), (x + sign * 14.96, b, z + 4.21), 0.347, dark)
        for b in (-2.7, 2.7):
            cube(x, b, z + 4.07, 0.77, 0.65, 0.34, pale)
    for s in (-1, 1):
        for x in [-27, 0, 28, 40]:
            roundel(x, 7.88 * s, 1.04, 2.06, 2.03, 3.13, grey)
            roundel(x, 7.88 * s, 4.16, 2.5, 2.42, 1.13, pale)
            cabin(x, 7.88 * s, 5.32, 2.74, 2.47, 1.33)
            for j in (-1, 1):
                tube((x, 7.88 * s + j * 0.48, 6.28), (x - 2, 10.36 * s + j * 0.48, 7.65), 0.165, dark)
        for x in (-9, 4, 16):
            loft([ring(x, s * 7.4, 4.53, 3.65, 0.77), ring(x, s * 7.4, 5.43, 4.33, 1.3)], pale, 512)
            cabin(x, s * 7.4, 5.51, 4.79, 1.69, 0.57, buff)
        for x in (-44, -19, 19, 36):
            cube(x, s * 6, 6.2, 1.19, 1.1, 3.42)
            tube((x, s * 6, 9.5), (x + 6, s * 8.3, 12.74), 0.37)
            tube((x + 6, s * 8.3, 12.74), (x, s * 6, 7.5), 0.13, dark)
        for x in (-80, 78):
            roundel(x, 2.52 * s, 1.45, 0.59, 0.55, 1.9, dark)
            tube((x, 2.52 * s, 2.95), (x + 23 * s, -13, -5.32), 0.16, dark)
    tube((-91, 0, 4), (-91, 0, 10.8), 0.146, dark)
    tube((91, 0, 0.52), (91, 0, 10.75), 0.128, grey)
    for x in (-81, -78, -75, 72, 77):
        cube(x, 0, 1.1, 2, 3.3, 1.25)
    for x in (-73, 69):
        tube((x, -5, 0.4), (x + 5, -16, -4.5), 0.22, dark)
        roundel(x + 5, -16, -6, 1.24, 1.24, 2.48, buff)
    for side in (-1, 1):
        for u in [-43, -33, -21, -10, 1, 12, 23, 34]:
            y = side * 7.18
            cube(u, y, 1.1, 0.87, 0.11, 1.77, dark)
            cube(u, y + side * 0.07, 1.18, 0.78, 0.077, 1.61)
            cube(u, y + side * 0.14, 2.21, 0.26, 0.084, 0.28, glass)
            tube((u - 0.27, y + side * 0.16, 2.03), (u - 0.08, y + side * 0.16, 2.03), 0.054, pale)
            cube(u, y + side * 0.29, 3.06, 0.64, 0.55, 0.15, dark)
            cube(u, y + side * 0.29, 2.95, 0.36, 0.26, 0.106, 89)
            for k in range(6):
                cube(u + 2.51, y, 1.72 + k * 0.163, 1.6, 0.124, 0.103, dark)
        for x in (-17, 8):
            for j in range(5):
                y = side * 5.78
                xx = x + j * 1.15
                roundel(xx, y, 6.31, 0.507, 0.507, 1.48, pale, 9)
                roundel(xx, y, 6.96, 0.532, 0.532, 0.128, dark, 9)
        for x in [-54, -42, -25, -5, 14, 26, 40, 56]:
            y = side * (8.17 if abs(x) > 49 else 9.23)
            z = 0.76 if x > 49 else 1.04
            cube(x, y, z, 1.68, 0.59, 0.23)
            for u in [-0.46, 0.46]:
                roundel(x + u, y, z + 0.17, 0.188, 0.188, 0.51, dark, 8)
                roundel(x + u, y, z + 0.68, 0.24, 0.24, 0.078, dark, 8)
        for x in (-9, 4, 16):
            for j in (-1, 1):
                xx = x + j * 3.07
                tube((xx, side * 6.2, 4.24), (xx, side * 6.41, 8.97), 0.192)
                tube((xx, side * 6.37, 8.8), (xx, side * 7.43, 9.08), 0.165)
                tube((xx, side * 7.43, 9.08), (xx, side * 7.43, 5.23), 0.041, dark)
        for x in (-44, -19, 19, 36):
            for j in range(6):

                def boom(i, r):
                    return (x + i, side * (6.0 + i * 0.383), 9.53 + i * 0.54 + r * (1 - i / 6))

                tube(boom(j, -1.48), boom(j + 1, 0), 0.084)
                tube(boom(j, -1.48), boom(j, 0), 0.09)
            tube(boom(6, 0), (x + 6, side * 8.3, 6.92), 0.047, dark)
        for j in range(6):
            x = -87 + j * 2.0
            y = side * (1.1 + 0.145 * j)
            z = 3.16 - j * 0.123
            tube((x, y, z), (x + 2, y + 0.145 * side, z - 0.123), 0.225, dark)
            for k in range(5):
                cube(x + 0.39 * k, y + 0.03 * k * side, z - 0.024 * k, 0.16, 0.36, 0.23, grey)
        for x in [-86, -82]:
            y = side * (2.59 + (x + 86) * 0.244)
            tube((x, y, 1.51), (x, y + 0.46 * side, 0.86), 0.52, dark)
            tube((x - 0.63, y + 0.3 * side, 0.94), (x + 0.56, y + 0.48 * side, 0.94), 0.224, dark)
    for i in range(24):

        def ensign(u, v):
            return 91.0 + u * 0.19, 0.38 * sin(u * 1.45), 10.5 - v * 0.19 - 0.01 * u

        for j in range(12):
            colour = 60 if i in (11, 12) or j in (5, 6) else (58 if j < 5 and i < 11 else pale)
            quad(ensign(i, j), ensign(i + 1, j), ensign(i + 1, j + 1), ensign(i, j + 1), colour, 512)
    for v in range(10, 75, 5):
        z = 1.07 - (v - 10) * 0.016
        cube(11, -v, z, 3, 5.04, 0.38, dark)
        for side in [-1, 1]:
            cube(11 + side * 1.44, -v, z + 0.34, 0.122, 5.1, 0.93, pale)
            cube(11 + side * 1.44, -v, z + 0.4, 0.118, 0.156, 1.66, grey)
    for v in [23, 53]:
        cube(11, -v, -6, 7.6, 3.6, 6.21, 14)
