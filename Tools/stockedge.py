"""The two ends of Stockwell Terrace and the memorial garden on the junction."""

from math import atan2, cos, dist, pi, sin, tau
from random import Random

from bank_forms import Frame as Round
from district import data
from fulham import Frame
from mesh import cap, shell, tri
from shrubs import shrub
from wardian import tree

TYPE, ERICA, SHAFT, ESTATE = 421558176, 24598776, 166869011, 24095725
EXCLUDE = {TYPE, ERICA, SHAFT, ESTATE}
# Frontage frames start on the mapped street wall. The clock is centred on
# way 166869010, which falls below the district building area threshold.
PRINT = Frame(-2503.97, -4029.89, -2.162141329383714, 58600)
COURT = Frame(-2639.97, -4097.27, 1.6702294228275367, 58700)
CLOCK = Frame(-2605.7, -4112.026, -0.22774959886077972, 58800)
GARDENS = Frame(-2536.0, -4075.67, -2.104278376420831, 58900)
CAMERAS = [
    GARDENS.view("Stockwell Gardens", (21.1, -20.5, 3.8), (11.7, 0, 6.354), 58),
    PRINT.view("Clapham Road", (62, -22, 4.4), (24, 0, 6.2), 51),
    PRINT.view("The Typographic Building", (1.4, -15, 2.23), (17, -1, 4.14), 58),
    COURT.view("Erica Court", (12, -14, 2.12), (39, 0, 5.28), 54),
    COURT.view("South Lambeth Road", (58, -15.6, 3.3), (20, 0, 5.28), 52),
    CLOCK.view("Stockwell War Memorial", (1.62, -15.3, 2.19), (-1, 0, 6.13), 53),
    CLOCK.view("Stockwell Memorial Gardens", (-17, 18, 2.35), (-4.4, 10.5, 4.57), 66),
]
PAVING, GRANITE, WHITE_LINE, SETTS = 105, 106, 107, 111
RED, STOCK, ASHLAR, TILE, BROWN = 196, 197, 198, 199, 200
WINDOW, RECESS, IVORY, SLATE, IRON, SILVER, LIT, OAK = range(201, 209)
STONE, PALE, SOOT, BLACK, WOOD = 114, 115, 173, 202, 145
WHITE, WINE, GREEN, SCARLET = 222, 223, 224, 225
GOLD, BLUE, LAMP = 217, 215, 214


def casting(f):
    return Round(f.x, f.y, f.a, key=f.k)


def elevation(a, b, k):
    return Frame(*a, atan2(b[1] - a[1], b[0] - a[0]), k), dist(a, b)


def body(r, z, h, m, key, roof=19):
    low = [(*p, z) for p in r]
    high = [(*p, h) for p in r]
    shell(low, high, m, key)
    cap([high], roof, key)


def disc(f, x, y, z, r, m, n=32):
    pts = [f.p(x + cos(j * tau / n) * r, y, z + sin(j * tau / n) * r) for j in range(n)]
    for i, b in enumerate(pts):
        tri(pts[i - 1], b, f.p(x, y, z), m, f.k)


def pane(f, x, z, w, h, paint, split=0.5, fan=False):
    f.wall(x, -0.012, z - 0.055, w + 0.11, h + 0.11, BLACK)
    f.wall(x, -0.023, z, w, h, LIT if f.k % 9 in (0, 3, 4) else WINDOW)
    if f.k % 8 in (1, 5):
        f.wall(x, -0.033, z + h * 0.76, w, 0.24 * h, (173, 182)[f.k % 2])
    for s in (-1, 1):
        f.b(x + s * (w - 0.058) * 0.5, -0.054, z, 0.058, 0.072, h, paint)
    for k in (0, 1):
        f.wall(x, -0.088, z + k * (h - 0.061), w, 0.061, paint)
    if split:
        f.b(x + w * (split - 0.5), -0.054, z + 0.061, 0.045, 0.063, h - 0.122, paint)
    if fan:
        f.wall(x, -0.093, z + h * 0.732, w, 0.047, paint)
    f.b(x, -0.081, z - 0.076, w + 0.125, 0.193, 0.076, paint)


def fence(f, a, b, height, z=0.096):
    w = b - a
    for k in (0.11, height - 0.115):
        f.b((a + b) * 0.5, 0, k + z, w, 0.053, 0.036, IRON)
    n = max(1, round(w / 0.144))
    for i in range(n + 1):
        x = a + w * i / n
        r = 0.018 if i % 12 else 0.031
        f.wall(x, 0, z, r * 2, height, IRON)
        f.plate((x, -r, z), (x, r, z), (x, r, z + height), (x, -r, z + height), IRON)


def bench(f, x, y, z, w):
    for i in (-1, 1):
        f.b(x + i * 0.39 * w, y, z, 0.114, 0.412, 0.387, SLATE)
    for j in range(5):
        f.b(x, y + (j - 2) * 0.093, z + 0.387, w, 0.083, 0.058, OAK)


def brand(f, x):
    # Paired blue signs sit in the silver panel above the sliding doors.
    f.b(x, -0.176, 2.903, 1.358, 0.117, 1.358, BLUE)
    disc(f, x, -0.241, 3.582, 0.651, SCARLET, 42)
    disc(f, x, -0.243, 3.582, 0.611, GOLD, 42)
    f.sign("L", x - 0.397, -0.25, 3.423, 0.219, 0.281, BLUE, 0.29)
    f.sign("DL", x + 0.259, -0.25, 3.423, 0.483, 0.281, BLUE, 0.27)
    disc(f, x - 0.114, -0.251, 3.79, 0.076, SCARLET, 13)
    f.plate(
        (x - 0.168, -0.251, 3.328),
        (x - 0.076, -0.251, 3.402),
        (x - 0.266, -0.251, 3.675),
        (x - 0.355, -0.251, 3.601),
        SCARLET,
    )


def shop(f):
    # The glazed span occupies the left portion of the mapped shop strip.
    f.b(21.53, -0.055, 2.784, 18.412, 0.16, 1.565, 206)
    for i in range(13):
        x = 12.348 + i * 1.53
        f.wall(x, -0.141, 2.827, 0.02, 1.48, 204)
        if i < 12:
            g = f.at(x + 0.765, 0, index=i)
            g.wall(0, -0.027, 0.135, 1.533, 2.662, 201)
            g.wall(0, -0.042, 0.135, 1.483, 0.163, 204)
            g.wall(0, -0.046, 2.538, 1.49, 0.053, 206)
            if i in (1, 2, 9, 10):
                g.wall(0, -0.056, 1.04, 1.486, 0.047, IVORY)
                for j in range(3):
                    disc(g, (j - 1) * 0.313, -0.064, 1.35, 0.032, WHITE, 8)
                g.b(0, -0.102, 2.638, 1.52, 0.164, 0.132, SILVER)
            else:
                # Produce boxes and shelf tickets behind dark horizontal bars.
                for k in range(3):
                    z = 0.342 + k * 0.329
                    g.wall(0, -0.038, z, 1.465, 0.318, RECESS)
                    for j in range(5):
                        m = (OAK, 184, 187, 181, 199, 224)[(i + k + j) % 6]
                        g.wall(
                            (j - 2) * 0.283,
                            -0.049,
                            z + 0.032,
                            0.246,
                            0.176 + 0.04 * (j % 3),
                            m,
                        )
                    g.b(0, -0.059, z, 1.47, 0.034, 0.053, SLATE)
                    g.wall(0.282, -0.084, z + 0.03, 0.12, 0.084, IVORY)
            g.b(0, -0.126, 2.738, 1.126, 0.033, 0.034, LAMP)
        f.b(x, -0.087, 0.116, 0.065, 0.124, 2.67, 204)
    for x in (15.28, 27.7):
        brand(f, x)
    for x in (12.26, 18.435, 24.64, 30.755):
        f.b(x, -0.098, 0.04, 0.363, 0.229, 4.362, STOCK)
    # Timber screen and the access opening facing the service spur.
    for a, b in ((6.35, 12.1), (31, 35.25), (40.36, 44.53)):
        f.wall((a + b) / 2, -0.019, 0.128, b - a, 4.256, WOOD)
        for j in range(round((b - a) / 0.161)):
            f.wall(a + 0.061 + j * 0.161, -0.037, 0.137, 0.033, 4.213, BROWN)
    f.wall(37.82, -0.023, 0.13, 4.965, 4.21, RECESS)
    for j in range(19):
        f.wall(37.82, -0.036, 0.19 + j * 0.211, 4.873, 0.028, 204)
    f.b(37.82, -0.12, 4.247, 5.042, 0.238, 0.103, SLATE)
    for x in (35.414, 40.194):
        f.b(x, -0.161, 0.117, 0.159, 0.31, 4.18, 204)
        for j in range(4):
            f.wall(x, -0.322, 0.24 + j * 0.31, 0.156, 0.149, GOLD)


def typographic(f, r):
    # Keep the surveyed T-shaped return. The inner wing shares a party wall.
    # A 30 mm joint at the three party-wall vertices avoids coincident walls.
    r = list(r)
    for i in (3, 4, 5):
        dx = -0.03 if i in (3, 4) else 0.03
        r[i] = (
            r[i][0] + dx * cos(f.a) + 0.03 * sin(f.a),
            r[i][1] + dx * sin(f.a) - 0.03 * cos(f.a),
        )
    body(r, -0.052, 11.326, STOCK, f.k)
    for i in range(8):
        if i in (3, 4):
            continue
        g, w = elevation(r[i], r[i + 1], f.k + 31 + i)
        back = i in (1, 2, 5, 6)
        g.wall(w / 2, -0.004, 4.44, w, 6.857, WOOD if back else STOCK)
        if back:
            for j in range(1, round(w / 0.294)):
                g.wall(j * 0.294, -0.008, 4.46, 0.013, 6.82, 200)
        n = max(1, round(w / 3.19))
        for j in range(n):
            x = w * (j + 0.5) / n
            for k in range(2):
                pane(
                    g.at(0, 0, index=j * 2 + k),
                    x,
                    4.955 + 3.182 * k,
                    1.73 if j % 2 else 1.41,
                    2.145,
                    204,
                )
        if i in (0, 7):
            g.b(w * 0.5, -0.013, 4.415, w, 0.047, 0.089, 204)
            for j in range(5):
                x = 2.14 + j * 3.12
                g.wall(x, -0.026, 0.314, 2.15, 3.71, BROWN if j % 3 else 204)
                for k in range(16):
                    g.wall(x, -0.03, 0.44 + k * 0.217, 2.05, 0.039, IRON)
    for i in range(7):
        x = 6.392 * i
        for j in (0, 1):
            for k in (0, 1):
                g = f.at(0, 0, index=4 * i + j + 2 * k)
                centre = x + (1.672 if j == 0 else 4.831)
                wid = 2.132 if (i % 2 == j or i == 2 and j) else 1.495
                z = 4.948 + 3.144 * k
                pane(g, centre, z, wid, 2.19, 204, 0.5 if wid > 2 else 0.36)
                if wid < 2:
                    g.wall(centre + 0.258, -0.052, z + 0.072, 0.881, 2.033, 145)
                    for n in range(7):
                        g.wall(
                            centre - 0.104 + 0.12 * n,
                            -0.057,
                            z + 0.082,
                            0.027,
                            2.014,
                            200,
                        )
                else:
                    g.b(centre, -0.121, z + 0.724, wid, 0.037, 0.032, 204)
                    for sign in (-1, 1):
                        g.b(
                            centre + sign * (wid * 0.5 - 0.028),
                            -0.112,
                            z + 0.061,
                            0.05,
                            0.052,
                            0.684,
                            204,
                        )
        if i:
            f.b(x, -0.09, 4.352, 0.088, 0.119, 6.966, 204)
            for j in (4.724, 7.568, 10.765):
                f.b(x, -0.102, j, 0.125, 0.143, 0.055, SILVER)
    f.b(22.4, -0.071, 11.276, 44.82, 0.174, 0.071, SLATE)
    f.b(22.46, 9.332, 11.326, 41.68, 15.314, 3.19, 204)
    # Setback upper flats behind a glazed parapet.
    for g, w in [
        (f.at(1.62, 1.675), 41.68),
        (f.at(43.3, 1.675, pi / 2), 15.314),
        (f.at(43.3, 16.989, pi), 41.68),
        (f.at(1.62, 16.989, -pi / 2), 15.314),
    ]:
        n = round(w / 3.126)
        for j in range(n):
            x = (j + 0.5) * w / n
            pane(g.at(0, 0, index=40 + j), x, 11.491, 1.884, 2.554, 204)
            g.wall((j + 0.16) * w / n, -0.049, 11.328, 0.034, 3.173, IRON)
        g.b(w * 0.5, -0.61, 14.49, w + 1.52, 1.711, 0.193, 204)
        for z in (11.365, 12.217):
            g.b(w * 0.5, -1.356, z, w, 0.076, 0.054, SILVER)
        for j in range(n * 2):
            g.wall(
                (j + 0.5) * w / (n * 2), -1.355, 11.407, w / (2 * n) - 0.028, 0.81, 227
            )
    f.b(12.12, 25, 11.326, 7.94, 16.002, 3.28, 145)
    for i in range(5):
        pane(
            f.at(16.09, 17, pi * 0.5, 64 + i),
            1.48 + i * 3.11,
            11.852,
            1.721,
            2.19,
            SLATE,
        )
    for i in range(6):
        f.b(25, 11.3, 14.524 + i * 0.127, 9.66, 2.6, 0.067, 204)
    # 187 has its own set-back entrance and fire box, left of the shop.
    f.wall(2.02, -0.043, 0.136, 2.315, 2.812, SLATE)
    for x in (1.544, 2.496):
        f.wall(x, -0.061, 0.247, 0.88, 2.158, WINDOW)
        f.b(x, -0.121, 0.954, 0.048, 0.084, 0.347, SILVER)
    f.sign("187", 2.02, -0.053, 2.58, 0.642, 0.236, IVORY)
    f.b(4.02, -0.106, 1.186, 0.525, 0.201, 0.665, 225)
    f.wall(4.02, -0.21, 1.56, 0.318, 0.046, IVORY)
    f.b(3.116, -0.234, 4.078, 6.08, 0.49, 0.131, 204)
    shop(f)


def typographic_walk(f):
    rng = Random(187)
    f.flat(6.17, -5.124, 0.091, 12.276, 10.231, PAVING)
    f.flat(22.63, -1.185, 0.101, 20.652, 2.351, PAVING)
    # The service lane bends across the apron. Leave the full swept width free.
    for a, b in ((-0.01, 0.98), (3.29, 11.256)):
        x = (a + b) * 0.5
        f.b(x, -9.177, 0.059, b - a, 0.223, 0.394, STOCK)
        fence(f.at(0, -9.177), a, b, 1.216, 0.423)
        for u in (a, b):
            f.b(u, -9.177, 0.055, 0.421, 0.411, 1.744, STOCK)
            f.b(u, -9.177, 1.799, 0.471, 0.465, 0.085, STONE)
        f.flat(x, -4.824, 0.102, b - a, 8.177, 47)
        for i in range(max(1, round(b - a))):
            xx = a + 0.53 + i
            for j in range(4):
                shrub(
                    f, xx, -2.35 - j * 1.86, 0.104, 1.326, 1.82, rng.uniform(1.08, 1.61)
                )
    for x, y, h in ((7.2, -6.14, 6.19), (24.3, -8.984, 5.54)):
        tree(casting(f), x, y, 0.087, h, rng)
    for x in (1.41, 2.74):
        f.b(x, -9.234, 0.095, 0.102, 0.111, 0.776, 204)
        f.b(x, -9.234, 0.745, 0.122, 0.125, 0.075, SILVER)
    for x in (14.4, 19.8, 25.2, 30.6):
        f.b(x, -1.416, 0.067, 0.638, 0.48, 0.733, 173)
        f.b(x, -1.416, 0.80, 0.617, 0.46, 0.043, STONE)
    # Shopping trolley rails, protective hoops and a parking plate.
    for x in (31.2, 32.1, 33, 33.9):
        for y in (-1.31, -0.51):
            f.b(x, y, 0.104, 0.049, 0.049, 0.751, SILVER)
        f.b(x, -0.91, 0.855, 0.049, 0.842, 0.043, SILVER)
    for x in (10.44, 28.27):
        f.b(x, -9.224, 0.041, 0.063, 0.068, 2.512, 204)
        f.b(x, -9.224, 2.286, 0.43, 0.065, 0.531, IVORY)
        f.wall(x, -9.264, 2.48, 0.315, 0.237, BLUE)
        f.sign("P", x, -9.27, 2.513, 0.131, 0.159, WHITE)


def courtyard(f):
    # Return deck visible in the survey from about 5 m, between the wings.
    f.b(24.99, 25.554, 0.02, 17.184, 13.344, 5.025, BROWN)
    f.flat(24.99, 25.554, 5.052, 17.188, 13.346, OAK)
    for i in range(1, 81):
        f.flat(24.99, 18.91 + i * 0.165, 5.056, 17.18, 0.013, 145)
    for i in range(10):
        u = 17.148 + i * 1.684
        f.b(u, 32.206, 5.072, 0.074, 0.078, 1.081, 204)
        f.wall(u, 32.21, 5.085, 1.645, 1.046, 227)
    f.b(24.99, 32.206, 6.12, 17.183, 0.088, 0.063, 204)
    g = f.at(33.54, 18.92, pi / 2)
    fence(g, 0, 13.254, 1.107, 5.07)
    for x in (20.91, 28.11):
        for y in (22.62, 29.21):
            f.b(x, y, 5.054, 4.151, 1.24, 0.704, IVORY)
            f.flat(x, y, 5.761, 4.025, 1.113, 47)
            for j in (-1, 0, 1):
                shrub(f, x + 1.25 * j, y, 5.767, 1.51, 1.437, 0.98 + 0.162 * j)
            bench(f, x, y - 0.901, 5.054, 4.4)
    for i in range(2):
        z = 5.15 + i * 3.146
        f.b(17.604, 20.215, z, 2.447, 2.622, 0.158, 204)
        fence(f.at(0, 21.527), 16.414, 18.744, 1.062, z + 0.158)
        fence(f.at(18.817, 18.99, pi / 2), 0, 2.51, 1.062, z + 0.158)


def estate_window(f, x, z, w, h):
    pane(f, x, z, w, h, IVORY, 0.337, True)
    f.wall(x + 0.161 * w, -0.102, z + 0.04, 0.044, h - 0.077, IVORY)
    f.b(x, -0.105, z - 0.087, w + 0.184, 0.224, 0.079, STONE)
    f.wall(x, -0.011, z + h + 0.068, w + 0.216, 0.173, BROWN)


def erica(f, r):
    body(r, -0.035, 10.263, STOCK, f.k)
    length = dist(*r[2:4])
    depth = dist(*r[1:3])
    # Hipped grey roof with a narrow planted gutter line and chimney stacks.
    for sign in (-1, 1):
        y = depth * (sign + 1) / 2
        f.plate(
            (-0.21, y + 0.18 * sign, 10.308),
            (length + 0.21, y + 0.18 * sign, 10.308),
            (length - 3.75, depth * 0.5, 13.116),
            (3.75, depth * 0.5, 13.116),
            19,
        )
        x = (length + 0.42) * (sign + 1) / 2 - 0.21
        tri(
            f.p(x, -0.18, 10.308),
            f.p(x, depth + 0.18, 10.308),
            f.p(x - sign * 3.96, depth * 0.5, 13.116),
            19,
            f.k,
        )
        f.b(length * 0.5, y + 0.151 * sign, 10.162, length + 0.467, 0.138, 0.166, 204)
        f.b(x, depth * 0.5, 10.162, 0.159, depth + 0.36, 0.166, 204)
    f.b(length * 0.5, depth * 0.5, 13.089, length - 7.518, 0.238, 0.103, 204)
    for i in range(4):
        x = (i + 0.5) * length / 4
        f.b(x, depth * 0.5, 12.462, 0.679, 1.057, 1.172, BROWN)
        f.b(x, depth * 0.5, 13.634, 0.744, 1.134, 0.092, STONE)
        for sign in (-1, 1):
            f.b(x, depth * 0.5 + sign * 0.214, 13.726, 0.223, 0.234, 0.272, 184)
    for g in (f, f.at(length, depth, pi, 38)):
        for i in range(4):
            centre = (i + 0.5) * length / 4
            h = g.at(centre, 0, index=i)
            for j in range(3):
                z = 0.827 + 3.156 * j
                for k in (-1, 1):
                    estate_window(h.at(0, 0, index=j + k), k * 6.147, z, 1.467, 1.735)
                    estate_window(
                        h.at(0, 0, index=8 + j + k), k * 3.468, z, 1.461, 1.735
                    )
                if j:
                    estate_window(h.at(0, 0, index=j * 3), 0, z - 0.073, 3.39, 1.834)
            # Dark green infill below the grouped white stair lights.
            h.b(0, -0.083, 5.772, 3.709, 0.186, 1.187, 224)
            h.b(0, -0.086, 2.68, 3.708, 0.185, 1.137, 181)
            for k in range(11):
                h.wall((k - 5) * 0.314, -0.179, 5.83, 0.023, 1.084, 181)
            for side in (-1, 1):
                h.b(1.914 * side, -0.17, 0.061, 0.232, 0.348, 9.924, STOCK)
                h.b(7.52 * side, -0.061, 0.067, 0.072, 0.098, 10.014, 204)
                h.wall(0.987 * side, -0.041, 0.223, 0.451, 2.27, 201)
            h.b(0, -0.497, 2.612, 3.627, 1.051, 0.135, 204)
            h.b(0, -0.543, 2.747, 3.79, 1.106, 0.086, 171)
            h.wall(0, -0.032, 0.14, 1.744, 2.431, IRON)
            h.wall(0, -0.046, 0.319, 1.327, 2.003, 207)
            h.b(0.531, -0.096, 0.998, 0.041, 0.108, 0.512, 206)
            h.wall(-1.53, -0.044, 0.881, 0.348, 0.684, SLATE)
            for j in range(5):
                h.wall(-1.53, -0.048, 1 + j * 0.102, 0.213, 0.033, 206)
            h.b(0, -0.493, 0.051, 2.118, 0.99, 0.113, STONE)
            h.wall(0, -0.014, 9.852, 15.75, 0.118, BROWN)
            for k in (-1, 1):
                h.wall(k * 4.93, -0.031, 1.395, 0.568, 0.294, 173)
                for l in range(5):
                    h.wall(k * 4.93, -0.039, 1.43 + l * 0.053, 0.522, 0.027, SLATE)
        g.wall(7.919, -1.08, 2.63, 1.704, 0.216, IRON)
        g.sign("ERICA COURT", 7.919, -1.086, 2.657, 1.391, 0.144, IVORY)
    for side in (-1, 1):
        g = f.at(0 if side < 0 else length, depth if side < 0 else 0, side * pi / 2)
        for j in range(3):
            for k in (2.81, 8.547):
                estate_window(
                    g.at(0, 0, index=round(k) + j), k, 0.913 + j * 3.156, 1.334, 1.613
                )
    # Long hedge follows the frontage, with repeated gaps at the porches.
    f.flat(length * 0.5, -1.812, 0.064, length - 0.037, 3.604, 2)
    rng = Random(24598776)
    for i in range(4):
        x = (i + 0.5) * length / 4
        f.flat(x, -2.269, 0.094, 2.015, 4.516, PAVING)
        for s in (-1, 1):
            u = x + s * 4.577
            f.b(u, -3.46, 0.011, 6.633, 0.274, 0.346, BROWN)
            f.b(u, -3.46, 0.357, 6.714, 0.317, 0.079, STONE)
            for j in range(5):
                shrub(
                    f,
                    u + (j - 2) * 1.246,
                    -2.613,
                    0.061,
                    1.893,
                    1.419,
                    rng.uniform(0.85, 1.341),
                )
        if i % 2 == 0:
            bench(f, x - 4.03, -1.154, 0.073, 2.036)


def dial(g):
    """The four faces show 3.25, the time the memorial clock was set going."""
    z = 9.91
    disc(g, 0, -1.831, z, 0.678, 118, 64)
    disc(g, 0, -1.839, z, 0.662, 214, 64)
    for i in range(60):
        t = i * tau / 60
        a, b = sin(t), cos(t)
        x, y = a * 0.643, b * 0.643
        g.plate(
            (x - 0.022 * b, -1.851, z + y + 0.022 * a),
            (x + 0.022 * b, -1.851, z + y - 0.022 * a),
            (x + 0.022 * b - 0.032 * a, -1.851, z + y - 0.022 * a - 0.032 * b),
            (x - 0.022 * b - 0.032 * a, -1.851, z + y + 0.022 * a - 0.032 * b),
            119 if i % 5 else 205,
        )
        g.bar(
            (a * 0.607, -1.846, z + b * 0.607),
            (
                a * (0.562 if i % 5 else 0.514),
                -1.846,
                z + b * (0.562 if i % 5 else 0.514),
            ),
            0.008 if i % 5 else 0.012,
            205,
        )
    for j, num in enumerate(
        ("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")
    ):
        a, b = sin(j * tau / 12), cos(j * tau / 12)
        # Roman numerals follow the dial instead of the building axes.
        for k, ch in enumerate(num):
            u = 0.069 * (k - (len(num) - 1) * 0.5)
            steps = {
                "I": [(0, 0)],
                "X": [(-0.026, 0.026), (0.026, -0.026)],
                "V": [(0, -0.027), (0, 0.027)],
            }[ch]
            for l, r in steps:
                g.bar(
                    (a * 0.406 + b * (u + l), -1.854, z + b * 0.406 - a * (u + l)),
                    (a * 0.529 + b * (u + r), -1.854, z + b * 0.529 - a * (u + r)),
                    0.013,
                    205,
                )
    for j, (t, l, w) in enumerate(
        ((25 * tau / 60, 0.556, 0.029), ((3 + 25 / 60) * tau / 12, 0.421, 0.045))
    ):
        y = -1.876 - j * 0.047
        g.bar(
            (-0.083 * sin(t), y, z - 0.083 * cos(t)),
            (l * sin(t), y, z + l * cos(t)),
            w,
            205,
        )
    disc(g, 0, -1.95, z, 0.052, 118, 16)


def wreath(f, x):
    # A raised ring of red silk poppies and a small card at the foot of the doors.
    for j in range(22):
        a = j * tau / 22
        disc(
            f,
            x + 0.198 * sin(a),
            -2.206,
            0.339 + 0.198 * cos(a),
            0.056,
            225 if j % 3 else WINE,
            8,
        )
    f.wall(x, -2.212, 0.276, 0.125, 0.126, IVORY)


def remembrance(g):
    # Small inset stone relief. The carved folds and leaf sprays are schematic.
    g.wall(0, -1.825, 3.26, 0.838, 2.032, SOOT)
    disc(g, 0, -1.828, 5.292, 0.419, SOOT, 32)
    f = casting(g)
    f.lathe(
        0,
        -1.822,
        [
            (3.384, 0.324),
            (4.477, 0.204),
            (4.628, 0.245),
            (4.988, 0.216),
            (5.072, 0.107),
        ],
        STONE,
        12,
    )
    f.lathe(
        0,
        -1.886,
        [(5.024, 0.086), (5.091, 0.131), (5.271, 0.143), (5.349, 0.052)],
        PALE,
        12,
    )
    for j in range(6):
        g.bar(
            ((j - 2.5) * 0.108, -2.024, 3.396),
            ((j - 2.5) * 0.046, -2.021, 4.595),
            0.029,
            IVORY,
        )
    for s in (-1, 1):
        f.limb(
            (0.158 * s, -1.89, 4.932), (0.259 * s, -1.932, 4.594), 0.064, 0.061, PALE
        )
        f.limb(
            (0.259 * s, -1.932, 4.594), (0.061 * s, -2.041, 4.769), 0.061, 0.037, PALE
        )
        g.b(s * 0.543, -1.962, 3.162, 0.238, 0.166, 0.151, STONE)
        for i in range(8):
            x = s * (0.46 + 0.058 * i)
            z = 3.238 + 0.198 * sin(i * 0.367)
            g.bar((x, -1.942, z), (x + 0.084 * s, -2.03, z + 0.099), 0.052, 118)
    g.b(0, -1.898, 3.139, 1.232, 0.296, 0.131, PALE)


def tower(f):
    # The 1922 account gives 45 feet. The plan is just under 4 by 4 metres.
    levels = [
        (0.016, 4.074, 4.08, 0.309, 173),
        (0.325, 4.003, 4.019, 0.226, STONE),
        (0.551, 3.946, 3.98, 2.097, 198),
        (2.648, 4.118, 4.13, 0.136, STONE),
        (2.784, 3.965, 4.016, 0.296, 171),
        (3.08, 4.092, 4.123, 0.086, 173),
        (3.166, 3.633, 3.64, 8.415, 198),
        (11.581, 3.847, 3.866, 0.128, PALE),
        (11.709, 3.738, 3.754, 0.717, 198),
        (12.426, 4.129, 4.152, 0.162, SOOT),
        (12.588, 4.319, 4.361, 0.188, STONE),
        (12.776, 3.521, 3.54, 0.784, 173),
        (13.56, 3.331, 3.378, 0.156, STONE),
    ]
    for z, w, d, h, m in levels:
        f.b(0, 0, z, w, d, h, m)
    for i in range(4):
        g = f.at(0, 0, i * pi / 2, index=i + 1)
        dial(g)
        for s in (-1, 1):
            x = s * 1.436
            g.b(x, -1.84, 3.17, 0.621, 0.124, 7.746, 198)
            for z, d in ((10.725, 0.16), (11.234, 0.167), (11.344, 0.211)):
                g.b(x, -1.854, z, 0.664, d, 0.079, PALE)
            for j in range(7):
                g.b(x + 0.081 * (j - 3), -1.89, 10.815, 0.039, 0.091, 0.411, STONE)
            g.b(x, -1.819, 10.785, 0.635, 0.124, 0.471, ASHLAR)
            g.b(s * 0.662, -1.869, 10.948, 0.224, 0.244, 0.19, STONE)
            g.b(s * 0.662, -1.912, 10.861, 0.129, 0.19, 0.114, PALE)
        g.b(0, -1.909, 11.129, 2.143, 0.266, 0.091, STONE)
        g.b(0, -1.914, 11.22, 2.197, 0.291, 0.076, PALE)
        # Stone Greek key band below the shaft.
        for j in range(21):
            x = 0.184 * (j - 10)
            for dx, dz, w, h in (
                (0, 0, 0.159, 0.026),
                (-0.069, 0.094, 0.026, 0.175),
                (0, 0.182, 0.164, 0.028),
                (0.069, 0.139, 0.026, 0.073),
                (0.03, 0.092, 0.089, 0.026),
            ):
                g.wall(x + dx, -2.023, 2.835 + dz, w, h, SOOT)
        if i == 0:
            remembrance(g)
            for sign in (-1, 1):
                g.b(sign * 0.687, -2.02, 0.14, 0.148, 0.169, 2.405, PALE)
                x = 0.299 * sign
                g.wall(x, -2.047, 0.15, 0.586, 2.201, WOOD)
                for z, h in ((0.262, 0.951), (1.321, 0.352), (1.822, 0.354)):
                    g.wall(x, -2.054, z, 0.446, h, BROWN if z < 1.5 else RECESS)
                for j in range(6):
                    g.wall(x + (j - 2.5) * 0.071, -2.069, 1.813, 0.019, 0.407, 118)
                g.b(sign * 0.105, -2.113, 0.964, 0.031, 0.069, 0.239, 119)
                g.sign(
                    "1914" if sign < 0 else "1919",
                    sign * 1.411,
                    -2.01,
                    1.654,
                    0.486,
                    0.144,
                    173,
                )
            g.b(0, -2.044, 2.384, 1.592, 0.183, 0.189, PALE)
            g.b(0, -2.088, 0.115, 1.636, 0.263, 0.089, STONE)
            for x in (-1.584, -1.047, 1.047, 1.584):
                wreath(g, x)
        else:
            g.wall(0, -1.831, 4.828, 0.391, 1.154, IRON)
            for j in range(3):
                for k in range(5):
                    g.wall(
                        0.118 * (j - 1), -1.844, 4.869 + 0.216 * k, 0.089, 0.183, 201
                    )
            g.wall(0, -2.011, 0.661, 3.658, 1.858, 173)
            g.wall(0, -2.019, 0.695, 3.586, 1.791, 172)
            # Suggest inscription panels without inventing individual names.
            for j in range(10):
                for k in range(35):
                    g.wall(
                        (j - 4.5) * 0.353,
                        -2.022,
                        0.803 + 0.046 * k,
                        0.184 + 0.019 * ((13 * k + j) % 7),
                        0.009,
                        173,
                    )


def bloom(g, x, z, size, y, colour):
    for i in range(4):
        a = tau * i / 4 + 0.496
        disc(
            g,
            x + size * 0.366 * cos(a),
            y - 0.0014 * i,
            z + size * 0.405 * sin(a),
            size * 0.545,
            colour,
            6,
        )
    disc(g, x, y - 0.008, z, size * 0.184, 118, 7)


def shelter(f, r):
    """Mapped shaft under a two-diameter painted drum, with a lower louvre ring."""
    rng = Random(166869011)
    body(r, -0.021, 2.891, 200, f.k + 20, 204)
    centre = sh_center(r)
    upper = [
        (centre[0] + 5.274 * cos(tau * i / 48), centre[1] + 5.274 * sin(tau * i / 48))
        for i in range(48)
    ]
    body(upper, 2.891, 5.546, 203, f.k + 22, 19)
    for j, b in enumerate(r):
        g, w = elevation(r[j - 1], b, 58897)
        g.wall(w / 2, -0.016, 0.126, w, 1.899, (215, 213, 224, 185)[j % 4])
        for k, m in enumerate((215, 188, 213, 224, 187, 217, 189, 184)):
            g.b(w / 2, -0.028, 2.062 + k * 0.091, w, 0.1, 0.065, m)
        g.b(w / 2, -0.02, 2.802, w, 0.092, 0.076, IRON)
        # Curved coloured bands and dots take their cue from the mural.
        for i in range(12):
            x = w * i / 12
            v = sin(tau * (j + i / 12) * 5 / len(r))
            u = sin(tau * (j + (i + 1) / 12) * 5 / len(r))
            for k, m in enumerate((188, 45, 224, 217, 189)):
                z = 1.208 - 0.121 * k
                g.plate(
                    (x, -0.038, z + v * 0.615),
                    (x + w / 12, -0.038, z + u * 0.615),
                    (x + w / 12, -0.038, z + u * 0.615 + 0.117),
                    (x, -0.038, z + v * 0.615 + 0.117),
                    m,
                )
            if i % 2:
                disc(g, x, -0.044, 0.564 if v > 0.44 else 1.761, 0.037, 187, 6)
        for k in (0.035, 0.494, 0.965):
            g.b(w * k, -0.086, 2.005, 0.035, 0.038, 0.778, SLATE)
    for j, b in enumerate(upper):
        g, w = elevation(upper[j - 1], b, 58897)
        g.wall(w * 0.5, -0.012, 2.896, w, 1.182 + 0.256 * sin(0.349 * j), 216)
        g.wall(
            w * 0.5,
            -0.011,
            3.84 + 0.256 * sin(0.349 * j),
            w,
            1.656 - 0.256 * sin(0.349 * j),
            (188, 187, 203, 187, 188, 182)[j // 8],
        )
        g.b(w * 0.5, -0.017, 5.466, w, 0.083, 0.097, 204)
        for k in range(4):
            u = w * (0.195 + 0.515 * (k % 2)) + rng.uniform(-0.064, 0.061)
            z = 3.146 + (0.433 if k > 1 else 0) + rng.uniform(-0.123, 0.152)
            bloom(g, u, z, rng.uniform(0.071, 0.142), -0.028, 225 if k % 3 else 184)
        if j % 3 == 1:
            g.wall(w * 0.5, -0.022, 4.067, 0.218, 0.182, 173)
            for n in range(4):
                g.wall(w * 0.5, -0.033, 4.088 + n * 0.04, 0.193, 0.018, SLATE)
    # Projecting rectangular vent at the south entry, next to the clock.
    g = f.at(-4.785, 3.069)
    g.b(0, 0.997, 0.064, 3.942, 2.057, 3.578, 203)
    g.b(0, 0.996, 3.642, 4.012, 2.153, 0.091, 204)
    for x, z, size in (
        (-0.886, 1.621, 0.984),
        (0.864, 2.634, 0.806),
        (1.304, 0.81, 0.497),
    ):
        disc(g, x, -0.044, z, size, 184, 24)
        for i in range(14):
            a = tau * i / 14
            tri(
                g.p(x, -0.051, z),
                g.p(x + size * 0.98 * cos(a), -0.051, z + size * 0.98 * sin(a)),
                g.p(
                    x + size * 0.93 * cos(a + 0.228),
                    -0.051,
                    z + size * 0.93 * sin(a + 0.228),
                ),
                189 if i % 2 else 223,
                g.k,
            )


def sh_center(points):
    return tuple(sum(p[j] for p in points) / len(points) for j in range(2))


def bronze(f):
    """Small sculptural group on the mapped plinth, simplified for the street view."""
    g = f.at(-16.83, 15.73, -2.16, 71)
    g.b(0, 0, 0.053, 0.94, 0.922, 0.623, 173)
    g.b(0, 0, 0.676, 0.997, 0.989, 0.062, STONE)
    g.sign("BRONZE WOMAN", 0, -0.466, 0.489, 0.709, 0.061, 118)
    t = casting(g)
    t.lathe(0, 0, [(0.737, 0.379), (0.812, 0.392), (0.898, 0.317)], 118, 18)
    t.limb((-0.184, -0.056, 0.882), (-0.118, -0.032, 1.547), 0.049, 0.117, 118)
    t.limb((0.223, 0.093, 0.837), (0.116, 0.028, 1.482), 0.052, 0.117, 118)
    # Drapery, with a slightly irregular hem and a twist at the waist.
    last = None
    for z, rx, ry, dx in (
        (1.129, 0.303, 0.236, 0.042),
        (1.511, 0.229, 0.197, 0),
        (1.777, 0.153, 0.138, -0.052),
        (2.114, 0.187, 0.151, -0.135),
        (2.201, 0.148, 0.129, -0.161),
    ):
        pts = []
        for i in range(18):
            a = i * tau / 18
            fold = 1 + 0.118 * cos(8 * a + 3.06 * z)
            pts.append(
                g.p(
                    dx + rx * cos(a) * fold,
                    ry * sin(a) * fold,
                    z + (0.077 * cos(a) if z < 1.2 else 0),
                )
            )
        if last:
            shell(last, pts, 118, g.k)
        last = pts
    cap([last], 118, g.k)
    t.limb((-0.175, 0, 2.141), (-0.185, 0, 2.334), 0.092, 0.074, 118)
    t.lathe(
        -0.166,
        0,
        [(2.256, 0.071), (2.319, 0.114), (2.487, 0.133), (2.527, 0.092), (2.54, 0.013)],
        118,
        14,
    )
    t.lathe(-0.283, 0, [(2.308, 0.061), (2.454, 0.114), (2.51, 0.062)], 118, 12)
    t.limb((-0.054, 0, 2.38), (-0.027, 0, 2.415), 0.03, 0.019, 118)
    for sign in (-1, 1):
        y = 0.153 * sign
        t.limb((-0.136, y, 2.153), (0.201, y, 2.292), 0.078, 0.058, 118, 9)
        t.limb((0.201, y, 2.292), (0.451, y * 0.786, 2.559), 0.063, 0.042, 118, 9)
        t.limb((0.451, y * 0.786, 2.559), (0.494, y * 0.611, 2.673), 0.041, 0.035, 118)
        t.limb((0.507, y * 0.385, 2.501), (0.424, y * 0.57, 2.374), 0.045, 0.039, 118)
        t.limb((0.424, y * 0.57, 2.374), (0.57, y * 0.58, 2.223), 0.04, 0.02, 118)
        t.limb((0.406, y * 0.537, 2.665), (0.273, y * 0.654, 2.529), 0.035, 0.022, 118)
    t.limb((0.507, 0, 2.484), (0.392, 0, 2.707), 0.103, 0.088, 118, 12)
    t.lathe(
        0.328,
        0,
        [(2.671, 0.017), (2.727, 0.088), (2.815, 0.086), (2.862, 0.029)],
        118,
        12,
    )


def garden(f):
    # The hard standing stops before the traffic island kerbs. The return
    # paths skirt the cylinder. The trees here belong to district.planting.
    from district import fill

    plaza = [
        (-18.51, 16.99),
        (-16.72, 8.46),
        (-10.711, -6.1),
        (-7.84, -7.19),
        (2.063, -7.19),
        (4.246, -1.147),
        (5.56, 6.44),
        (7.411, 11.871),
        (3.311, 15.477),
        (-2.61, 18.322),
        (-12.831, 20.477),
        (-15.209, 20.11),
    ]
    turf = [
        (-7.84, -7.19),
        (-10.711, -6.1),
        (-6.703, -25.11),
        (-5.041, -25.11),
        (2.063, -7.19),
    ]
    fill(f.outline(plaza), 0.088, PAVING, 58895)
    fill(f.outline(turf), 0.231, 2, 58896)
    for a, b in zip(turf, turf[1:] + turf[:1]):
        g, w = elevation(f.p(*a, 0)[:2], f.p(*b, 0)[:2], f.k + 55)
        g.b(w / 2, 0, 0.019, w, 0.19, 0.294, PALE)
    for u, v in ((-14.984, 9.1), (-15.39, 14.224)):
        bench(f.at(u, v, -1.35), 0, 0, 0.089, 2.09)
    # Evergreen band traced from hedge 1006810302.
    for i in range(12):
        a = 2.09 + 0.171 * i
        shrub(
            f,
            -5.04 + 8.11 * cos(a),
            10.15 + 8.11 * sin(a),
            0.089,
            1.827,
            1.691,
            0.949 + 0.134 * cos(i),
        )
    for i in range(7):
        shrub(
            f,
            2.633 + 0.334 * i,
            -4.32 + 0.926 * i,
            0.052,
            1.378,
            1.519,
            1 + 0.139 * sin(i),
        )
    # Tapered black lamp posts with flared glass caps.
    g = casting(f)
    for x, y in ((-13.7, 2.73), (3.74, 1.189), (-8.482, 19.29)):
        g.lathe(
            x,
            y,
            [
                (0.087, 0.134),
                (0.369, 0.11),
                (1.034, 0.073),
                (3.615, 0.052),
                (3.862, 0.147),
            ],
            205,
            9,
        )
        g.lathe(x, y, [(3.857, 0.147), (4.16, 0.266)], 214, 10)
        g.lathe(x, y, [(4.158, 0.268), (4.212, 0.286), (4.227, 0.067)], 205, 10)
    bronze(f)


def multi_light(g, x, z, w, h, bars=3):
    g.wall(x, -0.008, z - 0.042, w + 0.12, h + 0.103, 202)
    g.wall(x, -0.024, z, w, h, 207 if g.k % 7 < 2 else 201)
    for k in range(bars + 1):
        u = x + (w - 0.053) * (k / bars - 0.5)
        g.b(u, -0.057, z, 0.056 if k % bars == 0 else 0.027, 0.067, h, IVORY)
    for j in range(5):
        g.wall(
            x, -0.093, z + (h - 0.033) * j / 4, w, 0.036 if j % 2 == 0 else 0.019, IVORY
        )
    g.b(x, -0.079, z - 0.083, w + 0.14, 0.16, 0.069, STONE)
    g.wall(x, -0.019, z + h + 0.067, w + 0.116, 0.151, 174)


def estate_balcony(g, x, w):
    # The first floor has pale projecting slabs and groups of vertical slots.
    g.b(x, -0.587, 3.486, w, 1.192, 0.185, 171)
    g.b(x, -1.11, 3.671, w, 0.142, 0.167, IVORY)
    g.b(x, -1.117, 4.474, w, 0.148, 0.106, WHITE)
    for s in (-1, 1):
        g.b(x + s * (w - 0.158) * 0.5, -0.557, 3.667, 0.15, 1.142, 0.819, IVORY)
    for i in range(round(w / 2.68)):
        pitch = w / round(w / 2.68)
        u = x - w * 0.5 + (i + 0.5) * pitch
        for sign in (-1, 1):
            g.b(
                u + sign * (pitch + 0.87) / 4,
                -1.109,
                3.838,
                (pitch - 0.87) / 2,
                0.137,
                0.636,
                IVORY,
            )
        for j in range(6):
            g.b(u + (j - 2.5) * 0.149, -1.111, 3.838, 0.067, 0.104, 0.636, IVORY)


def estate_door(g, x):
    g.b(x, -0.358, 0.093, 1.908, 0.731, 0.134, STONE)
    g.b(x, -0.697, 0.074, 2.073, 0.442, 0.082, 173)
    g.wall(x, -0.019, 0.226, 1.766, 2.776, BLACK)
    for side in (-1, 1):
        g.b(x + side * 0.934, -0.122, 0.217, 0.166, 0.244, 2.81, 174)
        g.wall(x + side * 0.394, -0.065, 0.247, 0.762, 2.265, 181)
        g.wall(x + side * 0.394, -0.081, 0.94, 0.603, 1.477, 201)
        g.b(x + side * 0.139, -0.123, 0.981, 0.048, 0.064, 0.362, 119)
        for j in range(4):
            g.wall(x + 0.394 * side, -0.091, 1.178 + j * 0.303, 0.596, 0.023, 181)
    g.b(x, -0.477, 3.035, 2.383, 1.016, 0.149, STONE)
    g.b(x, -0.246, 2.68, 1.922, 0.481, 0.299, IVORY)
    g.sign("STOCKWELL GARDENS", x, -0.492, 2.746, 1.65, 0.147, IRON)


def lcc_roof(f, r):
    # The ridge follows the bend across the back wing. The outside of
    # every roof facet meets an edge of the actual mapped eaves.
    p = [(*v, 12.966) for v in r]
    a, b, c, d, e = [
        f.p(x, y, z)
        for x, y, z in (
            (5, 5.05, 16.461),
            (17.51, 5.23, 16.884),
            (18.071, 17.9, 16.893),
            (24.36, 37.8, 16.703),
            (30.33, 57.178, 16.825),
        )
    ]
    faces = [
        (p[10], p[0], b, a),
        (p[0], p[1], c, b),
        (p[1], p[2], e, d, c),
        (p[2], p[3], e),
        (p[3], p[4], p[5], e),
        (p[5], p[6], d, e),
        (p[6], p[7], c, d),
        (p[7], p[8], b, c),
        (p[8], p[9], a, b),
        (p[9], p[10], a),
    ]
    for j, face in enumerate(faces):
        for i in range(1, len(face) - 1):
            tri(face[0], face[i], face[i + 1], 19, f.k + j)
    for x, y in (
        (4.127, 3.49),
        (11.691, 3.48),
        (18.98, 8.41),
        (18.41, 16.88),
        (19.922, 24.31),
        (22.2, 32.15),
        (24.74, 40.327),
        (27.234, 48.821),
        (30.272, 57.148),
    ):
        f.b(x, y, 13.44, 0.897, 1.226, 4.223, 174)
        f.b(x, y, 17.559, 0.987, 1.337, 0.152, BROWN)
        f.b(x, y, 17.711, 1.036, 1.397, 0.093, STONE)
        for j in range(3):
            f.b(x, y + (j - 1) * 0.356, 17.803, 0.279, 0.248, 0.312, 199)


def lcc(f, r):
    rng = Random(128)
    body(r, -0.067, 12.966, RED, f.k)
    lcc_roof(f, r)
    for i, b in enumerate(r):
        g, w = elevation(r[i - 1], b, f.k + 5 + 3 * i)
        g.b(w / 2, -0.046, 12.826, w, 0.192, 0.146, STONE)
        g.b(w / 2, -0.026, 12.538, w, 0.069, 0.084, 174)
        g.wall(w / 2, -0.011, 0.166, w, 0.447, BROWN)
        if w < 2.56:
            continue
        n = max(1, round(w / 2.638))
        if i == 0:
            n = 8
        step = w / n
        doors = {n // 2} if i in (1, 7, 9) else {3, 11} if i == 2 else set()
        for k in range(n):
            x = step * (k + 0.5)
            width = 1.403 if k in (0, n - 1) or k % 5 == 3 else 1.154
            for j in range(4):
                if k in doors and j == 0:
                    estate_door(g, x)
                    continue
                multi_light(
                    g.at(0, 0, index=4 * k + j), x, 0.914 + j * 3.046, width, 1.723
                )
            if k % 4 == 2 and x > w * 0.12:
                u = k * step
                g.b(u, -0.073, 0.22, 0.075, 0.129, 12.342, IRON)
                g.b(u, -0.106, 12.314, 0.244, 0.187, 0.276, 204)
                for j in range(6):
                    g.b(u, -0.081, 0.71 + j * 1.948, 0.11, 0.145, 0.059, 204)
        if i == 0:
            for frac, span in ((0.086, 2.647), (0.515, 6.54), (0.914, 2.655)):
                estate_balcony(g, w * frac, span)
        if i == 2:
            for k in (3, 11):
                estate_balcony(g, step * (k + 0.5), 5.608)
        if i in (0, 1, 2, 6, 7, 9):
            for j in range(max(1, n // 2)):
                x = (j + 0.528) * w / (n // 2)
                g.b(x, 1.824, 13.121, 1.568, 2.141, 1.456, 204)
                g.b(x, 1.756, 14.577, 1.707, 2.409, 0.101, 19)
                multi_light(g.at(x, 0.751, index=j), 0, 13.298, 1.328, 1.141, 3)
    # Forecourt and gate return. The through footway lies further out.
    f.flat(10.926, -4.147, 0.077, 22.127, 8.212, 2)
    fence(f.at(0, -8.054), 0.23, 22.436, 1.229)
    fence(f.at(0.24, 0, -pi / 2), 0, 8.04, 1.229)
    fence(f.at(22.466, -8.044, pi / 2), 0, 7.97, 1.229)
    f.b(11.3, -8.044, 0.034, 22.357, 0.18, 0.237, 174)
    for x in (2.718, 11.3, 19.84):
        f.b(x, -8.047, 0.041, 0.355, 0.318, 1.421, RED)
        f.b(x, -8.047, 1.462, 0.391, 0.398, 0.107, STONE)
        tree(casting(f), x, -5.774, 0.088, rng.uniform(5.812, 7.034), rng)
    for j in range(14):
        shrub(
            f, 0.961 + j * 1.561, -6.921, 0.084, 1.947, 1.624, rng.uniform(0.954, 1.421)
        )
    g, w = elevation(r[0], r[1], f.k + 88)
    g.flat(w / 2, -2.37, 0.097, 2.483, 4.685, PAVING)
    for s in (-1, 1):
        x = w * 0.5 + s * 2.502
        g.b(x, -4.387, 0.069, 0.449, 0.423, 1.436, RED)
        g.b(x, -4.387, 1.505, 0.496, 0.485, 0.093, PALE)
        for j in range(4):
            shrub(g, x, -3.512 + j * 0.963, 0.063, 1.48, 1.671, 0.912)
    fence(g.at(0, -4.385), 0, w * 0.5 - 2.502, 1.278)
    fence(g.at(0, -4.385), w * 0.5 + 2.502, w - 0.38, 1.278)


def run():
    rings = {rec[0]: rec[1][0] for rec in data()["buildings"] if rec[0] in EXCLUDE}
    typographic(PRINT, rings[TYPE])
    courtyard(PRINT)
    typographic_walk(PRINT)
    erica(COURT, rings[ERICA])
    lcc(GARDENS, rings[ESTATE])
    tower(CLOCK)
    shelter(CLOCK, rings[SHAFT])
    garden(CLOCK)
