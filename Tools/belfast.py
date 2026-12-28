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
    for pos, h in [(-24, 35.25), (24, 30.4)]:
        tube((pos, 0, 4), (pos + 0.7, 0, h), 0.7)
        for sign in (-1, 1):
            tube((pos + 4, 4.6 * sign, 4.5), (pos + 0.31, 0, h - 9), 0.61)
            tube((pos + sign * 17, sign * 6, 5.4), (pos + 0.7, 0, h - 3), 0.072, dark)
        for k in range(4):
            y = 7.4 - k
            z = h - 13 + 3 * k
            tube((pos, -y, z), (pos, y, z), 0.24)
            roundel(pos, 0, z - 0.14, 2.38 - k * 0.24, 2.12 - k * 0.21, 0.47)
            for s in (-1, 1):
                tube((pos + 0.4, s * y, z), (pos + 0.4, 0, z + 3.41), 0.097, dark)
                tube((pos + 0.4, s * y, z), (pos + 0.4, s * y, z + 0.98), 0.085)
        cube(pos + 0.72, 0, h - 0.9, 1.14, 6, 0.75, dark)
        for j in range(7):
            cube(pos + 0.79, j - 0.3 * 10, h - 0.3, 0.13, 0.14, 1.63, grey)
        tube((pos + 0.8, 0, h), (pos + 0.8, 0, h + 2.7), 0.152, dark)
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
    for v in range(10, 75, 5):
        z = 1.07 - (v - 10) * 0.016
        cube(11, -v, z, 3, 5.04, 0.38, dark)
        for side in [-1, 1]:
            cube(11 + side * 1.44, -v, z + 0.34, 0.122, 5.1, 0.93, pale)
            cube(11 + side * 1.44, -v, z + 0.4, 0.118, 0.156, 1.66, grey)
    for v in [23, 53]:
        cube(11, -v, -6, 7.6, 3.6, 6.21, 14)
