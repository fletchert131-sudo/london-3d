"""Two former banking and booking halls. Set-outs and dates in Tests/Broadway.md."""

from math import cos, sin, pi, dist, tau
from merchants import (
    ASH,
    BRONZE,
    BRICK,
    GILT,
    IRON,
    LEAD,
    SHADE,
    TRIM,
    GLASS,
    WHITE,
    GREEN,
    BLUE,
    SASH,
    RED,
    LAMP,
    front,
    pane,
    arch,
    light,
    door,
    lettering,
)
from mesh import shaft, tri

ALLOY, TILE = 227, 174


def course(f, x, z, w, h, d, m):
    """Project a bed or pier from the survey line. Leave the reveals in shade."""
    f.b(x, 0.012 - d / 2, z, w, d + 0.024, h, m)


def surround(f, x, z, w, h, m=TRIM, d=0.21):
    for s in (-1, 1):
        course(f, x + s * (w + 0.114) / 2, z, 0.114, h, d, m)
    course(f, x, z - 0.104, w + 0.38, 0.104, d + 0.073, m)
    course(f, x, z + h, w + 0.32, 0.135, d + 0.02, m)
    course(f, x, z + h + 0.135, w + 0.43, 0.063, d + 0.088, m)


def pediment(f, x, z, w, h, d, m):
    for s in (-1, 1):
        f.bar((x + s * w / 2, d, z), (x, d, z + h), 0.109, m)
        f.bar((x + s * w * 0.45, d + 0.027, z), (x, d + 0.027, z + h * 0.84), 0.064, m)
    f.b(x, d + 0.07, z - 0.081, w + 0.11, 0.251, 0.083, m)


def circ(f, x, y, z, r, w, m, fill=None, n=32):
    def pt(i, r):
        return x + r * cos(i * tau / n), y, z + r * sin(i * tau / n)

    for i in range(n):
        a, b = pt(i, r), pt(i + 1, r)
        f.plate(a, b, pt(i + 1, r + w), pt(i, r + w), m)
        if fill is not None:
            tri(f.p(x, y, z), f.p(*a), f.p(*b), fill, f.k)


def board(f, x, z, w, h, y, ink, name, letter, sz):
    f.b(x, y, z, w, 0.104, h, ink)
    for top in (z + 0.027, z + h - 0.044):
        f.b(x, y - 0.056, top, w - 0.036, 0.03, 0.017, letter)
    if name:
        lettering(
            f,
            name,
            x,
            y - 0.066,
            z + (h - sz) / 2,
            min(w * 0.907, len(name) * sz * 1.04),
            sz,
            letter,
        )


def walham():
    # 472 Fulham Road, OSM 87853299. Paired outer windows, central three.
    f = front((-7702.03, -3319.80), (-7686.27, -3320.42), 61541)
    f.b(0, 3.09, 7.62, 15.77, 6.25, 1.63, TILE)
    course(f, 0, 0.11, 15.75, 9.04, 0.071, TILE)
    for z, h, d in [
        (0.13, 0.51, 0.192),
        (3.94, 0.204, 0.25),
        (8.36, 0.09, 0.173),
        (8.57, 0.18, 0.249),
        (8.918, 0.177, 0.452),
        (9.095, 0.142, 0.38),
    ]:
        course(f, 0, z, 15.86, h, d, TILE)
    for i in range(-20, 21):
        f.b(0.379 * i, -0.212, 8.757, 0.157, 0.31, 0.159, TILE)
    for s in (-1, 1):
        x = 5.598 * s
        for u in (x - 0.824, x + 0.824):
            pane(f, u, 4.292, 1.175, 2.46, WHITE, SASH, 3, 6, -0.107)
            surround(f, u, 4.292, 1.22, 2.46, TILE, 0.243)
        for u in (3.071, 3.557):
            course(f, s * u, 4.12, 0.395, 4.195, 0.24, TILE)
            course(f, s * u, 8.048, 0.49, 0.232, 0.297, TILE)
            for k in (-1, 1):
                circ(f, s * u + 0.161 * k, -0.306, 8.132, 0.055, 0.039, TILE, SHADE, 12)
        for u in (7.51, 3.176):
            for j in range(10):
                course(
                    f,
                    s * u,
                    0.17 + 0.375 * j,
                    0.717 if u > 6 else 1.75,
                    0.356,
                    0.19,
                    TILE,
                )
        course(f, x, 0.151, 3.18, 3.74, 0.166, GREEN)
        pane(f, x, 0.771, 2.978, 2.397, IRON, GLASS, 3, 2, -0.211)
        board(
            f,
            x,
            3.243,
            3.28,
            0.56,
            -0.271,
            GREEN,
            "WETHERSPOON" if s < 0 else "FREE HOUSE",
            GILT,
            0.201,
        )
        for j in (-1, 0, 1):
            f.b(x + j * 0.98, -0.192, 0.216, 0.89, 0.051, 0.427, GREEN)
        board(f, 3.155 * s, 0.805, 1.334, 2.298, -0.229, GREEN, "", GILT, 0)
        for j in range(5):
            for k in range(3):
                f.b(
                    s * 3.155,
                    -0.288,
                    1.124 + j * 0.343 + 0.054 * k,
                    0.747 if (j + k) % 2 else 0.529,
                    0.014,
                    0.012,
                    GILT,
                )
        lettering(f, "OPEN", s * 3.155, -0.295, 2.824, 0.583, 0.112, GILT)
    for x in (-1.69, 0, 1.69):
        pane(f, x, 4.292, 1.164, 2.46, WHITE, SASH, 3, 6, -0.101)
        surround(f, x, 4.292, 1.21, 2.46, TILE, 0.205)
    pediment(f, 0, 6.992, 1.584, 0.523, -0.299, TILE)
    for i in range(-5, 6):
        f.b(i * 0.14, -0.164, 7.693 + 0.009 * i * i, 0.131, 0.225, 0.152, TILE)
    f.b(0, 0.245, 9.211, 7.45, 0.563, 0.82, TILE)
    f.b(0, 0.19, 9.224, 5.193, 0.58, 1.261, TILE)
    course(f, 0, 10.441, 5.45, 0.139, 0.214, TILE)
    board(f, 0, 9.382, 4.351, 0.831, -0.155, GREEN, "WALHAM GREEN", GILT, 0.329)
    pane(f, 0, 0.234, 4.67, 2.291, GREEN, GLASS, 4, 2, -0.095)
    for s in (-1, 1):
        door(f, s * 0.47, 0.91, GREEN, -0.179, 2.366)
    arch(f, 0, 2.318, 2.33, 0.146, -0.211, TILE, GLASS, 0.41)
    for k in range(11):
        a = k * pi / 10
        f.bar(
            (2.32 * cos(a), -0.218, 2.318 + 0.946 * sin(a)),
            (2.52 * cos(a), -0.218, 2.318 + 1.044 * sin(a)),
            0.025,
            BRONZE,
        )
    for x in (-1.716, 1.716):
        course(f, x, 0.142, 1.363, 0.532, 0.232, GREEN)
        pane(f, x, 0.735, 1.243, 1.63, IRON, GLASS, 2, 2, -0.191)
    for x in (-0.5, 0.5):
        course(f, x, 0.211, 0.794, 0.617, 0.297, GREEN)
        course(f, x, 0.988, 0.681, 1.221, 0.283, GLASS)
    f.b(0, -0.411, 0.158, 1.912, 0.749, 0.067, SHADE)
    board(f, 0, 3.215, 7.46, 0.66, -0.361, GREEN, "WALHAM GREEN", GILT, 0.361)
    for s in (-1, 1):
        f.sign("472", s * 2.979, -0.426, 3.45, 0.533, 0.178, GILT)
        light(f.at(0, -0.2), s * 3.519, 4.468)
    circ(f, 0, -0.411, 3.961, 0.416, 0.049, GILT, GREEN)
    f.sign("W", 0, -0.431, 3.85, 0.433, 0.32, GILT)
    # The old gated exit, slightly behind the main face.
    e = front((-7686.249, -3320.04), (-7682.533, -3320.191), 61542)
    e.b(0, 1.7, 0.095, 3.73, 3.51, 4.907, TILE)
    e.b(0, 1.59, 4.912, 3.87, 3.83, 0.162, TILE)
    pane(e, 0, 0.18, 2.839, 2.411, IRON, LEAD, 12, 3, -0.118)
    arch(e, 0, 2.6, 1.439, 0.151, -0.189, TILE, IRON, 0.49)
    lettering(e, "EXIT", 0, -0.094, 3.914, 1.361, 0.372, BRONZE)
    for s in (-1, 1):
        course(e, s * 1.105, 3.84, 0.091, 0.571, 0.161, TILE)


def gracechurch():
    # 7 and 9. The west wall bends 0.42 m forward at the centre.
    left = (-21.76, 289.49)
    bend = (-14.04, 303.48)
    right = (-6.25, 319.14)
    pitch = (dist(left, bend) + dist(bend, right)) / 7
    mid = front(left, right, 61548)
    halves = [front(left, bend, 61548), front(bend, right, 61548)]

    def plane(t):
        # The middle entrance bridges the change in bearing.
        if t == 0:
            return mid.at(0, -0.418)
        if t < 0:
            return halves[0].at(
                dist(left, bend) / 2 + pitch * t + (pitch * 3.5 - dist(left, bend)), 0
            )
        return halves[1].at(
            -dist(bend, right) / 2 + pitch * t + (pitch * 3.5 - dist(left, bend)), 0
        )

    for f, w in zip(halves, [dist(left, bend), dist(bend, right)]):
        course(f, 0, 0.08, w, 26.64, 0.055, ASH)
        for z, h, d, m in [
            (0.12, 0.47, 0.16, SHADE),
            (7.387, 0.281, 0.361, TRIM),
            (20.34, 0.29, 0.266, TRIM),
            (20.68, 0.611, 0.22, ASH),
            (21.51, 0.149, 0.41, TRIM),
            (21.82, 0.291, 0.747, TRIM),
            (22.15, 0.159, 0.661, LEAD),
            (26.38, 0.219, 0.27, TRIM),
        ]:
            course(f, 0, z, w, h, d, m)

    for i in range(-3, 4):
        f = plane(i)
        # Reveal backing at the break in the street line.
        if i == 0:
            f.b(0, 0.136, 0.125, 4.79, 0.373, 26.049, ASH)
        entry = i in (-3, 0, 3)
        if entry:
            # Represent the depth of Bell Yard at its existing wall. Do not
            # cut an unverified through route in the original collision mesh.
            arch(f, 0, 5.123, 1.459, 0.31, -0.355, ASH, IRON)
            course(f, 0, 0.136, 2.874, 5.009, 0.096, IRON)
            for s in (-1, 1):
                course(f, 1.48 * s, 0.13, 0.114, 5.044, 0.291, SHADE)
                door(f, s * 0.589, 1.151, BRONZE, -0.182, 3.229)
                if not i:
                    for k in range(5):
                        circ(
                            f,
                            s * (0.69 + 0.039 * k),
                            -0.339,
                            5.26 + 0.119 * k,
                            0.089,
                            0.024,
                            GILT,
                            None,
                            12,
                        )
            pane(f, 0, 3.46, 2.693, 0.821, IRON, GLASS, 4, 1, -0.158)
            board(
                f,
                0,
                4.383,
                2.843,
                0.663,
                -0.305,
                IRON,
                {-3: "BELL YARD", 0: "THE CROSSE KEYS", 3: "7"}[i],
                GILT,
                0.219,
            )
            if i == 0:
                for r in (0.412, 0.519):
                    circ(f, 0, -0.298, 5.734, r, 0.045, GILT)
                for k in range(22):
                    a = tau * k / 22
                    f.bar(
                        (0.396 * cos(a), -0.291, 5.734 + 0.396 * sin(a)),
                        (
                            0.568 * cos(a + 0.175),
                            -0.299,
                            5.734 + 0.568 * sin(a + 0.175),
                        ),
                        0.039,
                        GILT,
                    )
                light(f.at(0, -0.217), 0, 4.013)
        else:
            pane(f, 0, 1.871, 2.825, 4.627, IRON, SASH, 6, 6, -0.126)
            surround(f, 0, 1.869, 2.91, 4.621, ASH, 0.289)
            pane(f, 0, 0.294, 2.807, 1.32, IRON, BRONZE, 15, 6, -0.142)
        for s in (-1, 1):
            for j in range(12):
                course(
                    f,
                    s * 1.976,
                    0.16 + 0.598 * j,
                    0.829,
                    0.578,
                    0.217,
                    ASH if j % 2 else TRIM,
                )
            for k in range(5):
                course(
                    f,
                    s * (0.183 - k * 0.017),
                    6.569 + k * 0.157,
                    0.21 + k * 0.067,
                    0.162,
                    0.366 + 0.053 * k,
                    TRIM,
                )
        circ(f, 0, -0.578, 7.055, 0.174, 0.069, TRIM, SHADE)
        for j in range(3):
            z = 8.034 + j * 4.142
            pane(f, 0, z, 3.075, 3.009, IRON, SASH, 6, 4, -0.126)
            for s in (-1, 1):
                course(f, s * 1.475, z, 0.06, 3.016, 0.232, BRONZE)
            course(f, 0, z - 0.153, 3.38, 0.141, 0.246, TRIM)
            course(f, 0, z + 3.14, 3.211, 0.709, 0.159, SHADE)
            for s in (-1, 0, 1):
                course(f, s * 0.944, z + 3.209, 0.838, 0.582, 0.214, ASH)
                circ(f, s * 0.944, -0.233, z + 3.502, 0.161, 0.045, TRIM)
        pane(f, 0, 22.833, 2.746, 2.987, IRON, SASH, 5, 4, -0.108)
        surround(f, 0, 22.833, 2.883, 2.987, ASH)
        for k in range(-3, 4):
            course(f, k * pitch / 7, 21.47, 0.206, 0.364, 0.565, TRIM)
    for i in range(8):
        f = plane(i - 3.5)
        for x in (-0.331, 0.331) if i in (1, 6) else (0,):
            course(f, x, 7.671, 0.554, 12.527, 0.357, ASH)
            course(f, x, 7.74, 0.695, 0.406, 0.421, TRIM)
            course(f, x, 19.734, 0.78, 0.481, 0.497, TRIM)
            for s in (-1, 1):
                circ(f, x + s * 0.259, -0.517, 19.891, 0.117, 0.062, TRIM, SHADE, 16)
            for j in range(-2, 3):
                course(f, x + 0.108 * j, 8.183, 0.026, 11.361, 0.372, TRIM)
        course(f, 0, 22.32, 0.723, 3.829, 0.283, ASH)
        for j in range(4):
            course(
                f,
                0,
                22.35 + j * 0.252,
                0.814 - 0.043 * j,
                0.255,
                0.554 - 0.059 * j,
                TRIM,
            )


def station():
    a, b = (-7673.14, -3320.94), (-7602.68, -3311.18)
    length = dist(a, b)
    f = front(a, b, 61543).at(-length / 2, 0)
    # Fulham Road elevation. Retain the existing sets of display glass either
    # side. The projecting entrance head replaces the former flower signage.
    entrance = 40.48
    g = f.at(entrance, 0)
    course(f, length / 2, 4.27, length, 13.937, 0.121, 240)
    for i in range(12):
        x = (i + 0.5) * length / 12
        for j in range(5):
            course(
                f,
                x,
                4.339 + j * 1.04,
                length / 12 - 0.03,
                1.018,
                0.223,
                240 if i % 3 else TRIM,
            )
        pane(f, x, 9.54, length / 12 - 0.14, 3.137, ALLOY, GLASS, 3, 2, -0.216)
        for j in range(5):
            course(f, x, 12.793 + j * 1.058, length / 12 - 0.025, 1.034, 0.249, 241)
    for j in range(13):
        x = j * length / 12
        if abs(x - entrance) > 5.34:
            course(f, x, 0.173, 0.265, 12.596, 0.458, ALLOY)
            course(f, x - 0.159, 0.218, 0.025, 12.481, 0.501, IRON)
    for z, h, d, m in [
        (4.222, 0.194, 0.544, ALLOY),
        (12.726, 0.178, 1.19, LEAD),
        (12.911, 0.117, 1.233, ALLOY),
        (18.122, 0.336, 0.36, ALLOY),
    ]:
        course(f, length / 2, z, length + 0.28, h, d, m)
    for i in range(85):
        f.b(i * length / 84, -0.587, 12.594, 0.08, 1.116, 0.136, 241)
    # Doorways and lettering. Piers sit forward of recessed glazing.
    course(g, 0, 0.15, 11.03, 4.236, 0.384, IRON)
    pane(g, 0, 0.205, 10.658, 3.768, ALLOY, GLASS, 10, 2, -0.419)
    for i in range(-3, 4):
        x = i * 1.114
        pane(g, x, 0.209, 1.084, 2.356, ALLOY, 237, 1, 1, -0.537)
        g.b(x + 0.383, -0.641, 0.939, 0.037, 0.078, 0.55, ALLOY)
        g.b(x, -0.623, 0.237, 1.025, 0.034, 0.14, LEAD)
    pane(g, 0, 4.415, 10.902, 8.143, ALLOY, GLASS, 5, 3, -0.399)
    for j in (-1, 1):
        course(g, j * 5.564, 0.099, 0.364, 12.612, 0.757, ALLOY)
        course(g, j * 5.47, 0.102, 0.074, 12.601, 0.838, WHITE)
    g.b(-0.64, -0.648, 3.653, 9.611, 0.208, 0.742, BLUE)
    lettering(
        g, "FULHAM BROADWAY STATION", -1.315, -0.764, 3.866, 7.299, 0.331, WHITE, False
    )
    # The clock and the projecting roundel are readable from either approach.
    for z in (9.631, 11.675):
        g.b(4.12, -0.689, z, 2.631, 0.164, 0.115, ALLOY)
    circ(g, 3.05, -0.83, 10.659, 0.965, 0.114, IRON, WHITE, 48)
    for k in range(12):
        a = k * pi / 6
        g.bar(
            (3.05 + 0.77 * cos(a), -0.849, 10.659 + 0.77 * sin(a)),
            (3.05 + 0.919 * cos(a), -0.849, 10.659 + 0.919 * sin(a)),
            0.029,
            IRON,
        )
    for x, z in ((2.668, 10.971), (3.681, 11.069)):
        g.bar((3.05, -0.859, 10.659), (x, -0.859, z), 0.056, IRON)
    g.b(3.538, -0.891, 4.652, 0.129, 1.211, 0.151, IRON)
    g.bar((3.538, -1.421, 4.701), (3.538, -0.512, 5.692), 0.071, ALLOY)
    for turn in (0, pi):
        u = g.at(3.538, -1.421, turn)
        circ(u, 0, -0.117, 4.61, 0.632, 0.239, RED, WHITE, 40)
        u.b(0, -0.171, 4.435, 2.127, 0.129, 0.352, BLUE)
        lettering(u, "UNDERGROUND", 0, -0.249, 4.536, 1.955, 0.158, WHITE, False)
    # The two ends use the existing Aldi and clinic units. Fill in between.
    for start, end in [(0, 10.75), (21.03, 34.876), (45.98, 46.14), (56.06, length)]:
        w = end - start
        if w < 1:
            continue
        x = (start + end) / 2
        course(f, x, 0.194, w, 4.083, 0.211, 240)
        pane(f, x, 0.411, w - 0.495, 3.32, LEAD, 237, round(w / 1.903), 2, -0.269)
        for s in (-1, 1):
            pane(f, x + s * 0.59, 0.204, 1.146, 2.558, ALLOY, GLASS, 1, 1, -0.386)
            course(f, x + s * 0.191, 0.99, 0.046, 0.527, 0.496, ALLOY)
        if start == 21.03:
            f.b(x, -0.385, 3.249, w - 0.139, 0.185, 0.913, BLUE)
            lettering(f, "METRO BANK", x, -0.493, 3.468, 5.89, 0.43, WHITE, False)
            f.b(x, -0.489, 3.244, w - 0.136, 0.029, 0.078, RED)
    # Low end bay alongside the station exit.
    h = front((-7682.54, -3320.57), (-7673.14, -3320.94), 61544)
    course(h, 0, 0.123, 9.404, 18.077, 0.096, 240)
    pane(h, 0, 0.343, 8.882, 3.683, ALLOY, 237, 6, 2, -0.161)
    pane(h, 0, 4.491, 8.882, 8.168, ALLOY, GLASS, 4, 3, -0.158)
    for i in range(6):
        course(h, 0, 12.736 + i * 0.914, 9.421, 0.889, 0.194, 241)
    for j in (-1, 1):
        course(h, j * 4.521, 0.161, 0.26, 12.632, 0.374, ALLOY)
    course(h, 0, 12.657, 9.73, 0.239, 1.091, LEAD)


def hall():
    # Fulham Road, rather than the later Harwood Road extension. The
    # measured roof is higher than the outer parapets on the street face.
    f = front((-7638.84, -3333.15), (-7666.36, -3336.4), 61545)
    w = 27.709
    course(f, 0, 0.09, w, 18.809, 0.048, LEAD)
    # Slate mansard shoulders behind the parapet. The ridge stays within
    # the envelope recorded by the roof survey.
    for s in (-1, 1):
        u, v = s * 6.358, s * 13.849
        f.plate(
            (u, -0.785, 14.286),
            (v, -0.785, 14.286),
            (v, -0.076, 18.91),
            (u, -0.076, 18.91),
            221,
        )
        for j in range(9):
            x = u + (v - u) * j / 8
            f.bar((x, -0.797, 14.306), (x, -0.091, 18.909), 0.047, LEAD)
        for j in range(2):
            x = s * (8.303 + j * 3.477)
            course(f, x, 14.416, 1.719, 2.122, 0.782, LEAD)
            pane(f, x, 14.697, 1.273, 1.558, TRIM, SASH, 2, 3, -0.802)
            course(f, x, 16.529, 1.873, 0.128, 0.944, 221)
            pediment(f, x, 16.703, 1.867, 0.39, -0.834, LEAD)
        course(f, s * 6.13, 17.184, 0.596, 1.59, 0.53, TRIM)
    course(f, 0, 18.739, 12.746, 0.201, 0.41, TRIM)
    course(f, 0, 0.087, w, 14.318, 0.166, ASH)
    course(f, 0, 14.4, 12.691, 3.593, 0.279, TRIM)
    for z, h, d, m in [
        (0.126, 0.41, 0.249, SHADE),
        (5.97, 0.251, 0.391, TRIM),
        (6.229, 0.15, 0.431, ASH),
        (12.41, 0.126, 0.416, TRIM),
        (13.727, 0.348, 0.493, TRIM),
        (14.09, 0.246, 0.725, ASH),
    ]:
        course(f, 0, z, w + 0.118, h, d, m)
    # Rustication, keystones and moulded surrounds. The centre breaks forward.
    for i in range(-3, 4):
        x = i * 3.83
        g = f.at(x, -0.399 if abs(i) <= 1 else -0.176)
        course(g, 0, 0.136, 3.832, 13.959, 0.094, ASH)
        for j in range(14):
            for s in (-1, 1):
                course(g, 1.489 * s, 0.263 + j * 0.401, 0.864, 0.385, 0.168, TRIM)
        if i == 0:
            for s in (-1, 1):
                door(g, 0.654 * s, 1.262, BRONZE, -0.21, 3.348)
            arch(g, 0, 3.442, 1.34, 0.211, -0.39, TRIM, GLASS)
        elif abs(i) == 3:
            pane(g, 0, 0.42, 2.04, 3.275, IRON, GLASS, 2, 4, -0.182)
            arch(g, 0, 3.71, 1.034, 0.259, -0.38, TRIM, SASH)
            pediment(g, 0, 4.986, 2.992, 0.732, -0.432, TRIM)
        else:
            pane(g, 0, 0.902, 1.953, 3.046, TRIM, SASH, 3, 3, -0.151)
            surround(g, 0, 0.875, 2.018, 3.089, TRIM, 0.301)
            if abs(i) == 1:
                arch(g, 0, 4.176, 1.097, 0.163, -0.333, TRIM, SHADE)
                circ(g, 0, -0.332, 4.576, 0.318, 0.104, TRIM, ASH)
        course(g, 0, 5.816, 3.876, 0.397, 0.366, TRIM)
        course(g, 0, 6.239, 3.848, 0.173, 0.418, TRIM)
        pane(g, 0, 7.029, 2.019, 3.875, TRIM, SASH, 2, 3, -0.169)
        surround(g, 0, 7.029, 2.132, 3.875, TRIM, 0.367)
        if abs(i) > 1:
            pediment(g, 0, 11.233, 2.91, 0.687, -0.377, TRIM)
        else:
            for s in (-1, 1):
                shaft(*g.p(1.492 * s, -0.437, 6.41), 5.051, 0.214, TRIM, g.k, 14)
                for z in (6.432, 11.221):
                    g.b(s * 1.492, -0.451, z, 0.662, 0.645, 0.241, TRIM)
        for k in range(-2, 3):
            circ(g, k * 0.649, -0.142, 12.941, 0.117, 0.055, SHADE, ASH, 12)
            course(g, k * 0.689, 13.729, 0.235, 0.368, 0.599, TRIM)
        if abs(i) <= 1:
            course(g, 0, 14.123, 3.849, 2.756, 0.137, TRIM)
            pane(g, 0, 14.607, 1.352, 1.306, TRIM, SASH, 2, 2, -0.21)
            arch(g, 0, 15.937, 0.691, 0.153, -0.367, TRIM, GLASS)
            for s in (-1, 1):
                course(g, s * 1.59, 14.352, 0.443, 2.526, 0.368, ASH)
                circ(g, s * 1.17, -0.27, 15.573, 0.242, 0.098, SHADE, TRIM, 16)
    for z, h, d in [
        (5.724, 0.449, 1.074),
        (6.187, 0.16, 1.153),
        (11.558, 0.392, 0.981),
        (13.994, 0.401, 1.064),
        (16.886, 0.438, 0.806),
        (17.363, 0.214, 1.027),
    ]:
        course(f, 0, z, 12.632, h, d, TRIM)
    for k in range(-13, 14):
        course(f, k * 0.443, 11.931, 0.21, 0.362, 0.919, ASH)
    board(f, 0, 12.488, 10.68, 0.916, -0.699, ASH, "FULHAM TOWN HALL", BRONZE, 0.434)
    arch(f, 0, 17.438, 1.101, 0.249, -0.716, TRIM, ASH, 0.767)
    circ(f, 0, -0.729, 17.651, 0.411, 0.09, TRIM, SHADE)
    # Wrought iron canopy, double pitched glass roof and fascia along the eaves.
    for s in (-1, 1):
        a, b = 2.447 * s, 2.034 * s
        f.plate(
            (a, -0.73, 3.6),
            (a, -2.788, 3.6),
            (0, -2.788, 4.444),
            (0, -0.73, 4.444),
            GLASS,
        )
        for k in range(6):
            y = -0.76 - k * 0.409
            f.bar((a, y, 3.606), (0, y, 4.452), 0.078, IRON)
        f.b(a, -1.791, 3.477, 0.118, 2.18, 0.173, IRON)
        f.bar((b, -0.703, 2.977), (b, -1.77, 3.521), 0.075, IRON)
        for k in range(5):
            circ(f, s * (0.255 + 0.437 * k), -2.79, 3.404, 0.189, 0.026, IRON, None, 12)
        f.bar((b, -2.673, 3.562), (b, -0.717, 5.57), 0.044, IRON)
        light(f.at(b, -2.481), 0, 3.994)
    f.b(0, -2.759, 3.532, 5.03, 0.117, 0.121, IRON)
    f.bar((0, -2.845, 4.479), (0, -0.664, 4.479), 0.089, IRON)


def grill():
    # 474 and 476 keep their uneven sash intervals and shared cornice.
    f = front((-7724.38, -3318.92), (-7705.25, -3319.68), 61546)
    course(f, 0, 0.142, 19.137, 10.518, 0.127, BRICK)
    f.b(0, 1.541, 10.461, 19.12, 3.141, 0.364, LEAD)
    for s in (-1, 1):
        u = f.at(s * 9.476, 0, pi / 2 * s)
        # Short returns cover the original curtain wall at each party line.
        course(u, s * 2.276, 0.1, 4.741, 10.52, 0.124, BRICK)
        for z in (4.29, 7.38, 10.38):
            course(u, s * 2.32, z, 4.744, 0.134, 0.244, TRIM)
        course(f, s * 9.378, 0.138, 0.354, 10.431, 0.194, BRICK)
    for z, h, d in [
        (4.29, 0.203, 0.356),
        (7.38, 0.144, 0.287),
        (10.384, 0.16, 0.44),
        (10.604, 0.246, 0.346),
    ]:
        course(f, 0, z, 19.253, h, d, TRIM)
    for i, x in enumerate([-8.18, -5.74, -3.14, -0.774, 1.384, 3.68, 6.328, 8.234]):
        for z in (4.854, 7.899):
            pane(f, x, z, 1.164, 1.838, WHITE, SASH, 2, 3, -0.158)
            arch(f, x, z + 1.841, 0.623, 0.169, -0.218, BRICK, SASH, 0.427, 12)
            course(f, x, z - 0.112, 1.433, 0.119, 0.31, TRIM)
        course(f, x, 10.144, 0.133, 0.244, 0.25, TRIM)
    for k in range(8):
        x = -8.295 + k * 2.37
        course(f, x, 0.159, 2.373, 4.122, 0.39, BRONZE)
        if k in (2, 6):
            door(f.at(0, -0.419), x, 1.625, IRON)
            pane(f, x, 2.929, 1.744, 0.433, IRON, GLASS, 3, 1, -0.49)
        else:
            pane(f, x, 0.63, 2.085, 2.632, BRONZE, GLASS, 3, 3, -0.413)
            course(f, x, 0.214, 1.961, 0.317, 0.47, IRON)
        for s in (-1, 1):
            course(f, x + s * 1.075, 0.165, 0.156, 3.519, 0.502, IRON)
            course(f, x + s * 1.075, 3.262, 0.224, 0.262, 0.57, BRONZE)
        if k in (1, 4, 7):
            light(f.at(0, -0.465), 0.96, 3.05)
    board(
        f, 0, 3.523, 19.141, 0.661, -0.441, IRON, "BROADWAY BAR AND GRILL", GILT, 0.292
    )
    f.b(0, 0.039, 10.777, 3.63, 0.487, 0.789, TRIM)
    f.b(0, -0.037, 11.548, 3.842, 0.693, 0.147, ASH)
    f.sign("474   476", 0, -0.224, 11.021, 1.643, 0.304, BRONZE)


def paving():
    # Running surfaces, lane marks, traffic signals and tactile aprons stay
    # on their surveyed alignments. Stop well short of crossing approaches.
    axes = [
        ((-7714.3, -3331.2), (-7692.9, -3331.1), [(1.8, 9.6), (16.45, 20.8)]),
        ((-7692.9, -3331.1), (-7649.8, -3326.3), [(1.3, 42.26)]),
        ((-7649.8, -3326.3), (-7601, -3318.5), [(0.52, 25.81), (35.01, 45.5)]),
    ]
    for i, (a, b, spans) in enumerate(axes):
        r = front(a, b, 61547).at(-dist(a, b) / 2, 0)
        for lo, hi in spans:
            for s in (-1, 1):
                # The southern return flares open at Harwood Road.
                if s < 0 and i == 0:
                    continue
                n = round((hi - lo) / 0.876)
                for k in range(n):
                    x = lo + (hi - lo) * (k + 0.5) / n
                    w = (hi - lo) / n
                    r.b(
                        x,
                        s * 5.483,
                        0.131,
                        w - 0.016,
                        0.238,
                        0.082,
                        173 if k % 8 == 3 else 106,
                    )
                    r.b(x, s * 5.387, 0.199, w - 0.025, 0.042, 0.015, 171)
                for k in range(int((hi - lo) / 11)):
                    x = lo + 5.04 + 10.29 * k
                    r.b(x, s * 5.142, 0.152, 0.589, 0.332, 0.013, IRON)
                    for j in range(-4, 5):
                        r.b(x + j * 0.059, s * 5.142, 0.166, 0.024, 0.293, 0.011, LEAD)
                    r.b(x, s * 6.119, 0.128, 0.663, 0.601, 0.023, BRONZE)
                    r.b(x, s * 6.119, 0.151, 0.611, 0.549, 0.012, LEAD)
                    for j in range(-3, 4):
                        r.b(x + j * 0.073, s * 6.119, 0.162, 0.017, 0.521, 0.011, IRON)
    # Cast bollards in the old station photograph. The signal and the
    # crossing are already present, so leave their approaches open.
    for x in (-7697.73, -7690.32, -7686.63):
        y = -3325.11 + 0.094 * max(0, x + 7692.9)
        for z, h, r, m in [
            (0.128, 0.181, 0.109, IRON),
            (0.302, 0.623, 0.071, IRON),
            (0.89, 0.041, 0.087, ALLOY),
            (0.947, 0.165, 0.075, IRON),
            (1.116, 0.052, 0.096, IRON),
            (1.166, 0.054, 0.064, IRON),
        ]:
            shaft(x, y, z, h, r, m, 61547, 10)
    # Cast thresholds and external ventilation grilles parallel to each building.
    for a, b, n in [
        ((-7724.38, -3318.92), (-7705.25, -3319.68), 5),
        ((-7702.03, -3319.8), (-7686.27, -3320.42), 3),
        ((-7673.14, -3320.94), (-7602.68, -3311.18), 13),
        ((-7638.84, -3333.15), (-7666.36, -3336.4), 7),
    ]:
        f = front(a, b, 61547)
        w = dist(a, b) / n
        for j in range(n):
            x = w * (j - (n - 1) / 2)
            f.b(x, -0.731, 0.113, w - 0.026, 0.464, 0.052, 173)
            for k in (-1, 1):
                f.b(x + k * w * 0.338, -0.688, 0.164, 0.468, 0.186, 0.012, IRON)
                for u in range(-3, 4):
                    f.b(
                        x + k * w * 0.338 + u * 0.061,
                        -0.688,
                        0.176,
                        0.021,
                        0.171,
                        0.011,
                        LEAD,
                    )


def joinery(f, kind, name, ink, pos, pitch):
    # Ventilating brass screens, cast spandrels and painted transoms. Work
    # in the existing reveal, retaining clear sight of the display glass.
    side = 1 if pos > 0 else -1
    centre = -side * 0.42
    if kind in (0, 4, 5) and name:
        # Shallow segment heads and stepped timber over small counters.
        for j in range(3):
            x = centre + (j - 1) * 0.833
            arch(f, x, 2.784, 0.394, 0.042, -0.271, GILT, None, 0.727, 10)
        f.b(centre, -0.312, 2.661, 2.624, 0.11, 0.126, ink)
        f.b(centre, -0.371, 2.696, 2.557, 0.036, 0.033, GILT)
    elif kind == 3:
        # Leaded diamonds at the wine merchants.
        for j in range(-4, 5):
            x = centre + j * 0.26
            for s in (-1, 1):
                f.bar((x, -0.241, 2.764), (x + s * 0.237, -0.241, 3.11), 0.022, GILT)
    else:
        for j in range(4):
            x = centre + (j - 1.5) * 0.62
            f.b(x, -0.218, 2.751, 0.031, 0.062, 0.376, BRONZE)
            if name:
                circ(f, x + 0.263, -0.264, 2.936, 0.129, 0.021, GILT, None, 10)
    if kind in (0, 3, 4, 6):
        f.b(centre, -0.271, 0.267, 2.52, 0.041, 0.46, IRON)
        count = 13 if kind in (0, 3) else 10
        for j in range(count):
            x = centre + (j - (count - 1) * 0.5) * (2.412 / count)
            for s in (-1, 1):
                f.bar((x, -0.306, 0.307), (x + s * 0.084, -0.306, 0.523), 0.019, BRONZE)
                f.bar((x, -0.306, 0.683), (x + s * 0.084, -0.306, 0.523), 0.019, BRONZE)
        for z in (0.276, 0.694):
            f.b(centre, -0.324, z, 2.511, 0.047, 0.023, GILT)
    if name:
        for s in (-1, 1):
            t = (pitch / 2 - 0.349) * s
            f.b(t, -0.429, 3.894, 0.14, 0.529, 0.081, IRON)
            f.b(t, -0.707, 3.79, 0.212, 0.211, 0.164, BRONZE)
            f.b(t, -0.707, 3.753, 0.167, 0.166, 0.048, LAMP)
        f.b(pos + side * 0.217, -0.366, 1.007, 0.042, 0.061, 0.526, GILT)
        for z in (1.013, 1.509):
            f.b(pos + side * 0.217, -0.321, z, 0.076, 0.116, 0.043, GILT)


def run():
    walham()
    station()
    hall()
    grill()
    paving()
    gracechurch()
