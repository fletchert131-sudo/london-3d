"""Stamford Bridge, assembled around the centre spot in the present four-stand bowl."""

from math import atan2, cos, hypot, pi, sin

from fulham import (
    ALLOY,
    BLACK,
    GLASS,
    IRON,
    LIGHT,
    STEEL,
    WHITE,
    Frame,
    perimeter,
    pitch,
    terraces,
)
from mesh import beam, prism, shaft, tri

BLUE = 185
GROUND = Frame(-7390.15, -3140.30, 0.6213, 52000)
EXCLUDE = {124553662, 128651338, 715157652, 5986169, 306370311, *range(1312905892, 1312905896)}
CLEARANCE = GROUND.outline(
    [
        (-22.5, -76),
        (-22.6, -104.7),
        (-36.5, -104.6),
        (-36.4, -93.6),
        (-55.5, -87.5),
        (-87.2, -61.2),
        (-89, -45.3),
        (-99.3, -18),
        (-104.7, -1),
        (-98.5, 9.8),
        (-96.8, 25.9),
        (-89.5, 52.9),
        (-72.4, 53.6),
        (-52.3, 79.8),
        (-40.8, 84.6),
        (25.6, 80.5),
        (42.5, 86.7),
        (55.5, 80.4),
        (71.1, 60.3),
        (76.7, 46.3),
        (76.2, -53.8),
        (58.6, -53.8),
        (58.6, -67.6),
        (49.9, -76.4),
    ]
)
CAMERAS = [
    GROUND.view("Stamford Bridge", (124, 148, 173), (-7, -1, 15), 48),
    GROUND.view("The West Stand", (31, -24, 2), (-52, 0, 13.8), 48),
    GROUND.view("Matthew Harding Stand", (-14, -38, 2.1), (3, 51, 8), 53),
    GROUND.view("East Stand trusses", (-24, 24, 2.4), (34, 4, 16), 61),
    GROUND.view("Millennium Reception", (-128, -28, 1.8), (-98, 1, 13.91), 63),
    GROUND.view("Stamford Bridge roof", (83, -105, 102), (36, 0, 30), 49),
    GROUND.view("Stamford Gate", (30.11, -182.22, 2.16), (35.29, -165.31, 4.19), 47),
    GROUND.view("Britannia Gate", (-169.91, -80.68, 2.01), (-155, -64, 3.74), 45),
    GROUND.view("The Shed End", (-33, 14, 2.1), (1, -55, 9), 54),
]


def white_seats(u, j):
    masks = {
        "C": (14, 17, 16, 16, 16, 17, 14),
        "H": (17, 17, 17, 31, 17, 17, 17),
        "E": (31, 16, 16, 30, 16, 16, 31),
        "L": (16, 16, 16, 16, 16, 16, 31),
        "S": (15, 16, 16, 14, 1, 1, 30),
        "A": (14, 17, 17, 31, 17, 17, 17),
    }
    index = round(u / 14.14) + 3
    if not 0 <= index < 7 or not 1 <= j <= 16:
        return False
    x = (u - (index - 3) * 14.14 + 4.83) / 1.93
    if not 0 <= x < 5:
        return False
    return masks["CHELSEA"[index]][6 - min(6, (j - 1) // 2)] & (1 << (4 - int(x)))


def ribbon(f, v, z, length, text):
    f.b(0, v, z, length, 0.446, 1.12, BLUE)
    f.b(0, v - 0.205, z + 1.07, length, 0.198, 0.12, ALLOY)
    for i in (-1, 0, 1):
        f.sign(text, i * length * 0.331, v - 0.251, z + 0.32, min(length * 0.27, 18.3), 0.504, WHITE)
    for i in range(-8, 9):
        f.b(i * length / 18, v + 0.102, z - 0.04, 0.816, 0.21, 0.075, LIGHT)


def portals(f, v, z, w, n):
    for j in range(1, n):
        u = (j / n - 0.5) * w
        f.b(u, v, z, 1.97, 1.031, 1.92, IRON)
        f.wall(u, v - 0.53, z + 0.084, 1.64, 1.734, BLACK)
        f.b(u, v - 0.38, z + 1.94, 2.17, 0.56, 0.17, ALLOY)
        f.wall(u, v - 0.74, z + 1.67, 0.49, 0.192, LIGHT)
        for s in (-1, 1):
            f.bar((u + s * 1.053, v - 1.61, z - 0.24), (u + s * 1.053, v + 0.13, z + 0.86), 0.062, WHITE)
            f.b(u + s * 1.04, v - 0.01, z - 0.31, 0.072, 0.076, 1.24, WHITE)


def end(side):
    f = GROUND.at(0, 0, 0 if side > 0 else pi, 10 + side)
    width = 73.24
    front = 55.16 if side > 0 else 55.89
    terraces(f, front, 0.62, width, 16, 0.764, 0.317, 7, BLUE, nosings=177)
    terraces(f, front + 5.27, 7.82, width, 21, 0.729, 0.469, 7, BLUE, nosings=177)
    ribbon(f, front + 5.19, 6.54, width, "THE PRIDE OF LONDON" if side > 0 else "CHELSEA FOOTBALL CLUB")
    portals(f, front + 12, 11.97, width, 7)
    f.b(0, 77.36, 0.18, 74.95, 4.46, 20.34, STEEL)
    f.wall(0, 75, 17.48, 74.04, 2.79, 173)
    for i in range(8):
        x = (i - 3.5) * width / 7
        f.b(x, 75.27, 13.03, 0.213, 0.316, 7.79, BLUE)
        if i in (0, 7):
            f.b(x, 55.12, 18.56, 0.89, 1.03, 3.16, IRON)
            f.wall(x, 54.56, 18.97, 1.14, 2.14, BLACK)
    # Double-height corner balconies turn the seating round to the side stands.
    for s in (-1, 1):
        corner = f.at(36.62 * s, front, -pi * s * 0.25)
        for j in range(31):
            r = j * 0.734 + 0.61
            z = 0.54 + j * 0.435
            for i in range(8):
                a = -pi / 4 + i * pi / 16
                b = a + pi / 16

                def edge(t, rad, h):
                    return (sin(t) * rad, cos(t) * rad, h)

                corner.plate(edge(a, r, z), edge(b, r, z), edge(b, r + 0.738, z), edge(a, r + 0.738, z), BLUE)
                corner.plate(
                    edge(a, r, z - 0.437),
                    edge(b, r, z - 0.437),
                    edge(b, r, z),
                    edge(a, r, z),
                    IRON if j % 5 else BLUE,
                )
                if j % 2 == 0:
                    count = max(1, round(r * 0.195 / 0.64))
                    for col in range(count):
                        p = a + (b - a) * col / count
                        q = p + (b - a) * 0.91 / count
                        corner.plate(
                            edge(p, r + 0.31, z),
                            edge(q, r + 0.31, z),
                            edge(q, r + 0.427, z + 0.61),
                            edge(p, r + 0.427, z + 0.61),
                            BLUE,
                        )
        for i in range(12):
            a, b = i * pi / 24, (i + 1) * pi / 24
            x, y = 36.62 * s, front
            r = 26 if side > 0 else 20.18
            c, d = (x + s * r * sin(a), y + r * cos(a)), (x + s * r * sin(b), y + r * cos(b))
            f.plate((*c, 0.17), (*d, 0.17), (*d, 20.62), (*c, 20.62), 241)
            f.plate((*c, 4), (*d, 4), (*d, 8.23), (*c, 8.23), GLASS)
            f.b(*c, 0.15, 0.421, 0.492, 20.74, BLUE)
            tri(f.p(x, y, 21.39), f.p(*c, 20.63), f.p(*d, 20.63), 230, f.k)
            f.bar((x, y, 21.47), (*c, 20.72), 0.191, BLUE)
        x = s * 35.62
        f.b(x, 56.78, 14.87, 6.41, 0.66, 4.59, BLUE)
        f.wall(x, 56.43, 15.16, 5.98, 4.05, BLACK)
        f.sign("CHELSEA", x, 56.4, 16.62, 4.84, 0.75, WHITE)
    rear = 80.94 if side > 0 else 76.15
    f.plate(
        (-36.86, front - 0.28, 21.89),
        (36.86, front - 0.28, 21.89),
        (36.86, rear, 20.64),
        (-36.86, rear, 20.64),
        230,
    )
    f.b(0, front - 0.28, 21.38, 74.5, 0.54, 0.94, BLUE)
    for j in range(20):
        x = (j - 9.5) * 3.847
        f.bar((x, front, 21.974), (x, rear, 20.73), 0.21, BLUE)
        f.bar((x, front, 21.26), (x, rear, 19.96), 0.185, IRON)
        for i in range(6):
            y = front + (rear - front) * i / 6
            f.bar((x, y, 21.91 - i * 0.21), (x, y + 2.04, 21.23 - i * 0.21), 0.084, IRON)
    for i in range(11):
        y = front + (rear - front) * i / 10
        f.b(0, y, 21.96 - i * 0.124, 73.8, 0.179, 0.164, ALLOY)
        if i % 2 == 0:
            f.b(0, y, 21.13 - i * 0.124, 73.8, 0.145, 0.182, IRON)
    for x in (-34, 34):
        f.b(x, 75.44, 20.64, 0.45, 0.45, 4.02, BLUE)
        f.bar((x, 75.44, 24.53), (x, front, 21.97), 0.166, STEEL)
        f.bar((x, 75.44, 24.53), (x, 79.32, 20.64), 0.297, BLUE)
    if side < 0:
        f.b(0, 61.68, 17.31, 12.66, 4.81, 3.17, ALLOY)
        f.wall(0, 59.22, 18.17, 12.62, 2.19, GLASS)
        f.b(29.53, 90.13, 0.117, 13.81, 28.71, 28.48, 197)
        for i in range(8):
            f.wall(29.53, 75.71, 2.71 + i * 3.43, 11.63, 1.77, 207)
        f.b(29.53, 90.13, 28.56, 14.18, 28.77, 0.59, 175)
    else:
        f.b(0, 78.66, 0.24, 78.46, 4.65, 19.43, 241)
        g = f.at(0, 81.02, pi)
        for j in range(12):
            x = (j - 5.5) * 6.49
            g.wall(x, -0.022, 0.218, 6.39, 3.59, STEEL)
            g.b(x, -0.134, 0.22, 3.32, 0.36, 2.87, BLUE)
            g.b(x, -0.24, 3.07, 4.12, 0.32, 0.53, BLUE)
            g.sign("NORTH LOWER", x, -0.414, 3.208, 3.53, 0.261, WHITE)
            g.wall(x, -0.077, 4.33, 6.18, 2.45, GLASS)
            for i in range(-2, 3):
                g.b(x + 1.24 * i, -0.11, 4.34, 0.11, 0.18, 2.46, 240)
            g.b(x, -1.17, 11.51, 6.47, 2.39, 3.42, 240)
            g.bar((x + 3.14, -0.31, 0.17), (x + 3.14, -0.31, 20.3), 0.284, BLUE)
            g.bar((x + 3.14, -0.31, 3.67), (x + 3.14, -2.47, 11.59), 0.263, BLUE)
            g.bar((x + 3.14, -0.31, 17.51), (x + 3.14, -2.47, 11.59), 0.25, BLUE)


def main_stand(west):
    f = GROUND.at(0, 0, pi / 2 if west else -pi / 2, 30 if west else 40)
    length = 105.7 if west else 99.62
    front = 37.5 if west else 37.2
    n = 7 if west else 8
    terraces(f, front, 0.61, length, 19, 0.751, 0.31, n, BLUE, white_seats if west else None, nosings=177)
    terraces(f, front + 9.66, 8.27, length, 9 if west else 11, 0.72, 0.402, n, BLUE, nosings=177)
    terraces(f, front + 13.02, 15.53, length, 28 if west else 25, 0.763, 0.481, n, BLUE, nosings=177)
    portals(f, front + 11, 5.04, length, n)
    portals(f, front + 20.29, 19.64, length, n)
    ribbon(f, front + 9.45, 6.91, length, "CHELSEA")
    ribbon(f, front + 12.85, 13.84, length, "CHELSEA FOOTBALL CLUB")
    f.b(0, front + 15.21, 11.73, length, 3.84, 2.38, GLASS)
    for j in range(36):
        x = (j - 17.5) * length / 36
        f.wall(x, front + 13.24, 11.82, length / 36 - 0.13, 2.03, 237)
        f.b(x + length / 72, front + 13.14, 11.8, 0.083, 0.252, 2.11, ALLOY)
    f.b(0, 73.14, 0.09, length, 6.42, 30.16, STEEL)
    f.wall(0, 69.91, 27.31, length, 3.88, GLASS)
    for s in (-1, 1):
        side = f.at(s * length / 2, 0, s * pi / 2)
        f.plate(
            (s * length / 2, front, 21.64),
            (s * length / 2, 70, 20.31),
            (s * length / 2, 70, 32.82),
            (s * length / 2, front, 32.24),
            191,
        )
        for i in range(14):
            side.b(s * (39.13 + i * 2.416), -0.082, 21.64, 0.106, 0.174, 10.85, ALLOY)
    for j in range(29):
        x = (j - 14) * length / 28
        f.b(x, front + 3.5, 30.22, 2.97, 0.52, 0.36, BLACK)
        for i in range(-2, 3):
            f.b(x + 0.535 * i, front + 3.21, 30.17, 0.41, 0.24, 0.312, 240)
            f.wall(x + i * 0.535, front + 3.062, 30.18, 0.336, 0.284, LIGHT)
    return f


def west_roof(f):
    def z(x):
        return 35.41 - 2.94 * (x / 53) ** 2

    for i in range(16):
        a = (i - 8) * 6.62
        b = a + 6.62
        for y, v, m in [(37.53, 56.41, 230), (56.41, 88.83, 240)]:
            f.plate((a, y, z(a)), (b, y, z(b)), (b, v, z(b)), (a, v, z(a)), m)
        for j in range(14):
            v = 37.57 + j * 3.941
            f.bar((a, v, z(a) + 0.04), (b, v, z(b) + 0.04), 0.251 if j else 0.77, ALLOY if j else BLUE)
        for v in (41.07, 59.11):
            f.bar((a, v, z(a) - 1.1), (b, v, z(b) - 1.1), 0.312, STEEL)
            f.bar((a, v, z(a)), (b, v, z(b) - 1.08), 0.174, STEEL)
    for i in range(17):
        x = (i - 8) * 6.62
        f.b(x, 63.23, z(x) - 0.73, 0.34, 51.33, 0.78, BLUE)
        f.b(x, 63.23, z(x) - 0.97, 0.47, 51.33, 0.207, IRON)
        f.b(x, 63.23, z(x), 0.16, 51.33, 0.179, ALLOY)
        for j in range(7):
            f.bar((x, 38.91 + j * 6.42, z(x) - 0.62), (x, 42.83 + j * 6.42, z(x) - 1.31), 0.123, STEEL)
        f.b(x, 41.09, 30.51, 0.149, 0.144, z(x) - 30.61, ALLOY)
    for s in (-1, 1):
        x = s * 50.71
        apex = (x, 67.61, 47.09)
        f.bar((x, 67.61, 21.11), apex, 0.687, BLUE)
        for end in [(x, 37.51, 32.55), (x, 88.64, 33.51), (x * 0.53, 38, 34.85), (x * 0.53, 88.52, 35.26)]:
            f.bar(apex, end, 0.412, ALLOY)
        f.bar(apex, (x * 0.64, 69, 34.84), 0.226, STEEL)
        f.b(x, 88.35, 28.77, 0.47, 0.55, 5.01, BLUE)
    f.b(0, 88.51, 31.82, 104.41, 0.59, 1.25, 240)


def east_roof(f):
    # White cross-braced roof over the 1970s stand and the rear service elevation.
    f.b(0, 56.87, 30.97, 100.15, 39.34, 0.71, 240)
    for i in range(13):
        x = (i - 6) * 8.298
        f.b(x, 56.86, 31.65, 0.41, 39.59, 0.38, WHITE)
        f.bar((x, 37.18, 32.14), (x, 63.78, 36.97), 0.41, WHITE)
        f.bar((x, 63.78, 36.97), (x, 76.34, 31.93), 0.393, WHITE)
        f.bar((x, 37.47, 30.95), (x, 69.92, 29.67), 0.275, ALLOY)
        for j in range(8):
            u = 37.32 + 4.76 * j
            v = 32 + (u + 4.76 - 37.18) * 0.182 if u < 60 else 36.9 - (u + 4.76 - 63.8) * 0.394
            f.bar((x, u, 31.86), (x, u + 4.76, v), 0.196, WHITE)
            f.bar((x, u, 30.91), (x, u + 4.76, 30.14), 0.122, ALLOY)
        f.b(x, 76.61, 0.212, 0.433, 0.427, 31.71, 240)
        f.bar((x, 76.34, 18.42), (x, 76.34, 31.83), 0.25, IRON)
    for y, z in [(37.12, 31.65), (40.17, 32.2), (53.37, 34.98), (63.78, 36.97), (76.21, 31.9)]:
        f.b(0, y, z, 100.15, 0.306, 0.311, WHITE)
    f.b(0, 76.57, 0.072, 99.91, 0.352, 31.46, 241)
    for j in range(7):
        z = 3.09 + 3.81 * j
        f.wall(0, 76.78, z, 99.83, 1.71, GLASS if j % 2 else 237)
        f.b(0, 76.79, z + 1.72, 99.84, 0.33, 0.128, WHITE)
    for i in range(12):
        x = (i - 6) * 8.298
        f.bar((x, 76.88, 21.74), (x + 8.29, 76.88, 31.31), 0.253, ALLOY)
        f.bar((x + 8.29, 76.88, 21.74), (x, 76.88, 31.31), 0.253, ALLOY)
        f.bar((x, 76.92, 0.137), (x, 76.92, 31.63), 0.279, ALLOY)


def west_front(f):
    # Seven shallow facets on either side wrap the convex glazed entrance.
    def depth(u):
        return 99.68 - 10.4 * (u / 44) ** 2

    f.b(0, 82.3, 0.146, 105.6, 13.16, 31.67, 240)
    f.b(0, 87.9, 30.56, 105.9, 2.02, 1.44, ALLOY)
    for s in (-1, 1):
        x = s * 47.5
        f.b(x, 87.79, 0.13, 10.62, 3.16, 23.89, 197)
        for i in range(5):
            f.wall(x, 89.41, 4.12 + i * 3.71, 4.74, 2.4, 188)
            f.b(x, 89.47, 4.01 + i * 3.71, 5.08, 0.34, 0.176, 182)
        for i in range(7):
            a, b = s * (9.3 + i * 4.98), s * (14.28 + i * 4.98)
            u, v = depth(a), depth(b)
            g = f.at((a + b) / 2, (u + v) / 2, pi + atan2((v - u) * s, abs(b - a)))
            span = ((b - a) ** 2 + (v - u) ** 2) ** 0.5
            g.b(0, 4.11, 5.11, span + 0.38, 8.22, 16.79, 240)
            g.b(0, 5.48, 21.89, span + 0.02, 7.96, 5.31, GLASS)
            g.b(0, 5.12, 27.09, span + 0.04, 7.51, 0.216, 240)
            g.b(0, 1.47, 22.48, span, 0.102, 0.187, ALLOY)
            for j in range(4):
                g.b((j - 1.5) * span / 4, 1.42, 21.87, 0.088, 0.177, 5.34, IRON)
            for j in range(8):
                g.wall(0, -0.023, 6.38 + j * 2.08, span, 0.041, ALLOY)
            if i in (1, 3, 5):
                g.b(0, -0.018, 7.02, 4.143, 0.162, 12.42, STEEL)
                g.wall(0, -0.117, 7.11, 3.94, 12.23, 188)
                for j in range(1, 5):
                    g.wall(0, -0.152, 7.08 + 2.45 * j, 4.02, 0.108, IRON)
                for j in (-1, 1):
                    g.b(j * 0.664, -0.137, 7.08, 0.073, 0.118, 12.38, IRON)
            g.b(0, 6.27, 0.16, span + 0.35, 2.31, 5.03, 197)
            g.wall(0, 5.03, 0.22, span - 0.62, 3.17, BLACK)
            g.b(0, 4.97, 3.37, span + 0.09, 0.49, 0.673, BLUE)
            g.sign("GATES " + str(2 * i + 1), 0, 4.712, 3.584, 3.06, 0.236, WHITE)
            if i % 2 == 0:
                shaft(*g.p(1.28, 1.38, 0.166), 5.18, 0.246, 173, g.k, 10)
    g = f.at(0, 100.78, pi)
    g.b(0, 6.02, 0.076, 19.44, 12.43, 25.58, 197)
    for s in (-1, 1):
        for j in range(5):
            g.b(s * 7.21, -0.231, 4.9 + j * 3.98, 2.076, 0.17, 1.92, 182)
            g.wall(s * 7.21, -0.333, 5.06 + j * 3.98, 1.91, 1.74, 188)
        g.b(s * 6.81, -1.121, 3.87, 5.51, 2.36, 0.29, STEEL)
        g.wall(s * 6.81, -0.235, 0.16, 4.65, 3.43, GLASS)
        for i in range(-2, 3):
            g.b(s * 6.81 + i * 0.81, -0.34, 0.202, 0.074, 0.11, 3.47, ALLOY)
        g.plate((0, -0.32, 27.91), (s * 9.87, -0.32, 25.81), (s * 9.87, 10, 25.81), (0, 10, 27.91), 181)
        tri(g.p(0, -0.289, 27.81), g.p(s * 9.61, -0.289, 25.61), g.p(0, -0.289, 25.61), 197, g.k)
        g.bar((0, -0.419, 27.91), (s * 9.88, -0.419, 25.81), 0.371, 181)
    for i in range(12):
        a, b = (i - 6) * 0.832, (i - 5) * 0.832
        u, v = -3.96 + 0.086 * a * a, -3.96 + 0.086 * b * b
        for z, t, m in [
            (0.136, 1.02, 173),
            (1.02, 5.18, 171),
            (5.18, 20.36, 188 if abs((a + b) / 2) < 2.05 else 172),
            (20.36, 23.37, 171),
            (23.37, 23.76, 173),
            (23.76, 24.86, STEEL),
        ]:
            g.plate((a, u, z), (b, v, z), (b, v, t), (a, u, t), m)
        if abs(a) < 2.21:
            g.b(a, u - 0.06, 5.27, 0.083, 0.13, 15.11, IRON)
    for j in range(1, 6):
        g.wall(0, -4.04, 5.21 + j * 2.51, 3.43, 0.067, IRON)
    g.b(0, -3.497, 23.56, 9.28, 1.082, 1.24, STEEL)
    g.sign("CHELSEA FOOTBALL CLUB", 0, -4.082, 23.959, 8.81, 0.436, WHITE)
    g.b(0, -3.98, 20.67, 2.02, 0.156, 2.03, BLUE)
    g.sign("CFC", 0, -4.078, 21.326, 1.67, 0.632, WHITE)
    g.sign("MILLENNIUM", 6.83, -0.39, 8.03, 4.26, 0.43, IRON)
    g.sign("RECEPTION", 6.83, -0.39, 7.41, 4.07, 0.43, IRON)
    g.b(0, -0.52, 24.75, 6.05, 6.51, 0.137, 175)


def run():
    district_line()
    perimeter_walk()
    hotels()
    GROUND.flat(0, 0, 0.19, 114, 146, 105)
    pitch(GROUND, 67.5, 103)
    for s in (-1, 1):
        end(s)
    west = main_stand(True)
    west_roof(west)
    west_front(west)
    east_roof(main_stand(False))
    perimeter(GROUND, 67.5, 103, "CHELSEA", BLUE)


def hotel_bay(f, w, n, levels, central=False):
    h = levels * 3.14
    for j in range(n):
        x = (j + 0.5 - n * 0.5) * w / n
        f.wall(x, -0.073, 5.12, 1.377, h - 0.426, 172)
        for t in range(levels):
            z = 5.229 + t * 3.14
            f.wall(x, -0.092, z, 1.133, 1.871, 207)
            f.wall(x, -0.105, z + 1.246, 1.144, 0.074, IRON)
        f.wall(x, -0.08, 0.366, w / n - 0.515, 4.22, GLASS)
        f.b(x + w / n * 0.5, -0.073, 0.156, 0.43, 0.287, 4.71, 196)
    for z in (4.668, 5 + h):
        f.b(0, -0.105, z, w, 0.312, 0.213, 173)
    if central:
        f.b(0, -0.305, 4.638, 6.712, 0.778, h + 0.71, 240)
        f.wall(0, -0.709, 4.812, 4.83, h + 0.142, 188)
        for j in range(levels * 2):
            f.wall(0, -0.743, 4.921 + j * 1.567, 4.838, 0.067, IRON)
        for i in range(7):
            f.b((i - 3) * 0.796, -0.736, 4.69, 0.065, 0.072, h + 0.226, IRON)


def hotels():
    # Hotel footprints follow the survey. Tall central sections project above the Shed roof.
    f = GROUND.at(0, 0, 0, 121)
    for path, levels in [
        (
            [
                (49.9, -76.4),
                (50.1, -106.3),
                (31.5, -106.3),
                (31.5, -100.4),
                (21.8, -100.4),
                (21.9, -120.8),
                (4.4, -120.9),
                (4.4, -109.8),
                (-16.9, -109.9),
                (-16.9, -105),
                (-22.6, -104.7),
                (-22.5, -76),
            ],
            7,
        ),
        (
            [
                (60.6, -105.8),
                (60.7, -126.9),
                (47.9, -127),
                (48.1, -144.2),
                (61.1, -144.1),
                (61.1, -149.7),
                (76.6, -149.6),
                (76.2, -105.7),
            ],
            5,
        ),
    ]:
        h = levels * 3.14 + 5.462
        plot = f.outline(path)
        prism(plot, 0.073, h, 197, f.k, 175)
        prism(plot.buffer(-1.091, join_style=2), h - 0.017, h + 2.647, 196, f.k, 175)
        for j, (x, y) in enumerate(path):
            u, v = path[j - 1]
            w = hypot(u - x, v - y)
            if w < 5:
                continue
            angle = atan2(y - v, x - u) if plot.exterior.is_ccw else atan2(v - y, u - x)
            g = f.at((x + u) * 0.5, (y + v) * 0.5, angle)
            hotel_bay(g, w, round(w / 3.471), levels, w > 14.51 and w < 29)
            g.b(0, 0, h - 0.093, w, 0.238, 0.293, 175)
            for i in range(max(1, round(w / 4))):
                a = ((i + 0.5) / max(1, round(w / 4)) - 0.5) * w
                g.wall(a, 1.042, h + 0.511, 1.67, 1.224, GLASS)
    for x, y, z in [(13.159, -105.61, 30.03), (41.11, -91.21, 29.41), (67.888, -135.019, 23.64)]:
        g = f.at(x, y)
        g.b(0, 0, z - 0.436, 13.803, 15.41, 2.874, 197)
        for j in range(16):
            a, b = j * pi / 16, (j + 1) * pi / 16
            g.plate(
                (6.969 * cos(a), -8.149, z + 2.392 + 1.341 * sin(a)),
                (6.969 * cos(b), -8.149, z + 2.392 + 1.341 * sin(b)),
                (6.969 * cos(b), 8.149, z + 2.392 + 1.341 * sin(b)),
                (6.969 * cos(a), 8.149, z + 2.392 + 1.341 * sin(a)),
                181,
            )
            for s in (-1, 1):
                tri(
                    g.p(0, 8.149 * s, z + 2.371),
                    g.p(6.969 * cos(a), 8.149 * s, z + 2.392 + 1.341 * sin(a)),
                    g.p(6.969 * cos(b), 8.149 * s, z + 2.392 + 1.341 * sin(b)),
                    196,
                    g.k,
                )
        for y0 in (-7.726, 7.726):
            for i in range(3):
                g.wall(0, y0, z + 0.41 + i * 0.559, 4.149, 0.242, STEEL)
    g = f.at(13.18, -120.95)
    g.b(0, -0.81, 4.326, 16.19, 1.94, 0.713, BLUE)
    g.sign("STAMFORD BRIDGE HOTEL", 0, -1.803, 4.525, 13.819, 0.302, WHITE)
    g = f.at(48.01, -135.47, -pi * 0.5)
    g.sign("MILLENNIUM", 0, -0.228, 4.123, 11.66, 0.561, WHITE)
    # The museum and the north service yard.
    g = f.at(49.7, 91.32)
    path = [
        (-30.6, 27.1),
        (-30.2, 6.2),
        (-28.2, 2.1),
        (-24.9, 0),
        (24.8, 0.48),
        (28, 2.08),
        (30.1, 5.1),
        (30.8, 8.08),
        (30.3, 28.78),
        (28.3, 33.28),
        (25.4, 34.88),
        (-24.9, 34.18),
        (-29.4, 31.18),
    ]
    plot = g.outline(path)
    prism(plot, 0.103, 8.16, BLUE, g.k, 175)
    prism(plot.buffer(-0.53), 8.134, 8.58, 173, g.k, 175)
    for j, (x, y) in enumerate(path):
        u, v = path[j - 1]
        w = hypot(u - x, v - y)
        h = g.at((x + u) / 2, (y + v) / 2, atan2(y - v, x - u))
        count = max(1, round(w / 2.46))
        h.b(0, -0.089, 7.49, w, 0.362, 0.231, ALLOY)
        for t in range(count):
            h.wall(((t + 0.5) / count - 0.5) * w, -0.067, 0.514, w / count - 0.139, 5.416, GLASS)
    g.b(-9, -0.393, 3.75, 17.7, 1.443, 0.922, STEEL)
    g.sign("STADIUM TOURS AND MUSEUM", -9, -1.142, 4.05, 14.836, 0.376, WHITE)
    for i in range(4):
        x = i * 10.7 - 16.58
        g.b(x, 15, 8.53, 4.137, 6.73, 1.12, ALLOY)
        for j in range(2):
            shaft(*g.p(x, 13.25 + j * 3.51, 9.621), 0.144, 1.44, IRON, g.k, 14)


def railings(f, w, z, h):
    for t in (0.14, h - 0.184):
        f.b(0, 0, z + t, w, 0.064, 0.088, IRON)
    n = round(w / (0.256 if w > 40 else 0.164))
    for i in range(n):
        f.wall(((i + 0.5) / n - 0.5) * w, 0, z, 0.051, h, BLACK)
    for i in range(round(w / 3.46)):
        f.b(i * w / max(1, round(w / 3.46)) - w * 0.5, 0, z, 0.119, 0.135, h + 0.094, IRON)


def entrance(f, w, name):
    for s in (-1, 1):
        x = s * (w / 2 + 0.514)
        f.b(x, 0, 0.123, 0.884, 1.163, 3.765, 196)
        f.b(x, 0, 3.868, 1.054, 1.344, 0.229, 171)
        f.b(x, 0, 4.09, 0.48, 0.438, 0.672, LIGHT)
        f.b(x, 0, 4.742, 0.607, 0.603, 0.13, IRON)
        railings(f.at(s * (w * 0.5 + 0.338), 2.198, s * pi / 2), 4.336, 0.213, 3.366)
        f.b(s * (w * 0.5 + 1.727), 0.256, 0.125, 2.336, 1.779, 2.837, BLUE)
        f.b(s * (w * 0.5 + 1.727), 0.079, 2.854, 2.804, 2.63, 0.28, STEEL)
        f.wall(s * (w * 0.5 + 1.727), -0.68, 1.237, 1.722, 1.147, GLASS)
    for j in range(9):
        x = (j - 4) * w / 9
        shaft(*f.p(x, -0.101, 0.172), 1.029, 0.104, ALLOY, f.k, 8)
        shaft(*f.p(x, -0.101, 0.989), 0.088, 0.108, BLUE, f.k, 8)
    f.b(0, 0.132, 3.341, w + 0.437, 0.391, 0.661, BLUE)
    f.sign(name, 0, -0.093, 3.477, w * 0.769, 0.368, WHITE)


def wall(a, b, h, material=196, iron=False):
    x, y = a
    u, v = b
    w = hypot(u - x, v - y)
    g = GROUND.at((x + u) * 0.5, (y + v) * 0.5, atan2(v - y, u - x), 134)
    g.b(0, 0, 0.126, w + 0.14, 0.289, h, material)
    g.b(0, 0, h + 0.119, w + 0.114, 0.379, 0.122, 173)
    if iron:
        railings(g, w, h + 0.24, 1.19)
    else:
        count = max(1, round(w / 4.44))
        for i in range(count):
            g.b((i / count - 0.5) * w, 0, 0.142, 0.496, 0.439, h + 0.248, material)
    return g


def walkway(points, width, road=False):
    for j, (x, y) in enumerate(points[:-1]):
        u, v = points[j + 1]
        w = hypot(u - x, v - y)
        g = GROUND.at((u + x) / 2, (v + y) / 2, atan2(v - y, u - x), 143)
        g.flat(0, 0, 0.191 + j * 0.0008, w + 1.246, width, 104 if road else 111)
        for s in (-1, 1):
            g.b(0, s * width * 0.5, 0.123, w + 0.297, 0.217, 0.113, 106)
            if road:
                g.flat(0, s * (width / 2 - 0.273), 0.224, w + 0.095, 0.041, 177)
        if w > 28 and road:
            for i in range(1, round(w / 5.39)):
                g.flat(w * (i / round(w / 5.39) - 0.5), 0, 0.218, 1.064, 0.102, 107)


def wayfinding(f, name):
    f.b(0, 0, 0.184, 1.221, 0.279, 2.358, BLUE)
    f.wall(0, -0.156, 0.394, 0.995, 1.46, WHITE)
    f.sign(name, 0, -0.18, 2.056, 1.04, 0.178, WHITE)
    for i in range(6):
        f.wall(-0.063, -0.171, 0.681 + i * 0.164, 0.759, 0.067, BLUE)


def lantern(f):
    shaft(*f.p(0, 0, 0.139), 4.927, 0.091, IRON, f.k, 8)
    shaft(*f.p(0, 0, 0.155), 1.145, 0.161, IRON, f.k, 8)
    f.b(0, 0, 4.621, 1.387, 0.094, 0.09, IRON)
    for s in (-1, 1):
        f.b(s * 0.617, 0, 4.647, 0.368, 0.377, 0.593, LIGHT)
        f.b(s * 0.617, 0, 5.214, 0.493, 0.487, 0.128, IRON)
    f.b(0, 0, 2.365, 0.772, 0.113, 1.869, BLUE)
    f.sign("CFC", 0, -0.069, 3.102, 0.604, 0.267, WHITE)


def plane(x, y, key, growth):
    # The foliage shader selects one of four leaf sprays from the low seed bits.
    h = growth * (8.826 + 1.772 * sin(key * 17))
    shaft(x, y, 0.166, h * 0.412, 0.137, 69, key, 7)
    for j in range(7):
        a = key + 2.4 * j
        r = h * (0.213 - 0.019 * j)
        tx, ty, tz = x + cos(a) * r, y + sin(a) * r, h * (0.533 + 0.064 * j)
        beam((x, y, h * 0.373), (tx, ty, tz), 0.12, 69, key)
        for i in range(19):
            t = a + i * 2.393
            v = h * (0.127 + 0.086 * sin(i * 4.171))
            z = tz + h * sin(i * 31.97) * 0.116
            u, w = h * 0.102 * sin(t), -h * 0.102 * cos(t)
            tri(
                (tx, ty, tz),
                (tx + v * cos(t) + u, ty + v * sin(t) + w, z + h * 0.034),
                (tx + v * cos(t) - u, ty + v * sin(t) - w, z - h * 0.034),
                41,
                key + 2 * j + i,
            )


def perimeter_walk():
    f = GROUND.at(0, 0, 0, 129)
    site = [
        (-153.3, -83.1),
        (-174.5, -66.1),
        (-137.1, -21.9),
        (-86.8, 80.7),
        (-15.9, 95.4),
        (-16.3, 108.7),
        (8.6, 117.8),
        (31.1, 130.5),
        (79.6, 127.7),
        (83, 126.6),
        (82.1, -178.7),
        (49.6, -189.4),
        (12.1, -187.4),
        (19.7, -157),
        (28.6, -157.6),
        (27.5, -129.7),
        (1.6, -126.8),
        (-27.3, -114.6),
        (-53, -102),
        (-124.8, -39.1),
    ]
    prism(f.outline(site), 0.076, 0.174, 106, f.k, 105)
    walkway(
        [
            (-164.52, -74.52),
            (-156.5, -64.7),
            (-120.6, -10.6),
            (-90.9, 62.7),
            (-84.1, 69.9),
            (-75.9, 74.5),
            (-41.2, 85.8),
            (19.9, 86),
            (28.3, 87.4),
            (57.9, 88.4),
            (66.6, 83.8),
            (73, 75.5),
            (76.4, 66.6),
            (78, 54.3),
            (78, -64.1),
            (75.9, -82.1),
            (62.4, -90.7),
            (53.1, -112),
            (36.5, -127.4),
        ],
        4.28,
        True,
    )
    walkway(
        [
            (-120.6, -10.6),
            (-116.7, -23.2),
            (-108.6, -41.8),
            (-99.1, -54.8),
            (-63.6, -88.2),
            (-47.7, -101.2),
            (-38.8, -107),
            (-20.6, -114.8),
            (7.7, -124.8),
            (36.5, -127.4),
        ],
        5.42,
    )
    walkway([(-56, -94.9), (-65.8, -164.5)], 6.18)
    walkway([(35.46, -183.21), (35.61, -128.22)], 10.18, True)
    entrance(f.at(-157.714, -66.345, -0.641), 8.492, "BRITANNIA GATE")
    entrance(f.at(-65.17, -159.89, -0.139), 5.311, "BOVRIL GATE")
    entrance(f.at(35.57, -166.31), 11.42, "STAMFORD GATE")
    for x, y, a, name in [
        (-110, -4.88, -pi / 2, "WEST STAND"),
        (-91.97, -54.7, -0.62, "SHED END"),
        (26.3, -126.31, 0, "TICKETS"),
        (68.87, -82.86, 0.471, "EAST STAND"),
        (-46.33, 87.583, pi, "MUSEUM"),
    ]:
        wayfinding(f.at(x, y, a), name)
    for x, y in [
        (-157, -58),
        (-143.111, -45.99),
        (-132, -21),
        (-112, 2),
        (-109, 24),
        (-99, 52),
        (-101, -42),
        (-92, -55),
        (-76, -71),
        (-47, -96),
        (-16, -112),
        (27, -123),
        (43, -158),
        (44, -131),
        (71, -90),
        (80, -16),
        (80, 36),
        (42, 90),
        (-27, 82),
        (-73, 78),
    ]:
        lantern(f.at(x, y))
    for a, b in [
        ((-159, -48.6), (-137.1, -21.9)),
        ((-137.1, -21.9), (-86.8, 80.7)),
        ((-86.8, 80.7), (-15.9, 95.4)),
        ((-16.3, 108.7), (8.6, 117.8)),
        ((8.6, 117.8), (31.1, 130.5)),
        ((31.1, 130.5), (79.6, 127.7)),
    ]:
        wall(a, b, 1.37, 196, True)
    wall((83, 126.6), (82.1, -178.7), 1.91, 200, True)
    wall((-61.45, -157.4), (-52.71, -99.76), 2.4, 200)
    wall((-60.29, -98.27), (-69.49, -158.13), 2.71, 196)
    shed = wall((-123.741, -39.12), (-63.78, -91.76), 2.879, 200)
    for j in range(17):
        x = (j - 8) * 4.43
        shed.b(x, 0.267, 1.017, 3.24, 0.179, 1.86, BLUE)
        shed.at(x, 0.387, pi).sign("CHELSEA", 0, -0.021, 1.757, 2.471, 0.317, WHITE)
    infoboard = wall((-142.33, -56.77), (-124.8, -39.1), 2.786, 183)
    infoboard.at(0, 0.234, pi).sign("WE ARE CHELSEA", 0, -0.072, 1.097, 18.521, 1.237, WHITE)
    # Metal stanchions, gratings, low shrub beds and lines of young plane trees.
    for x, y, a in [(-110, -22, -0.247), (-106, 28, 0.21), (-154, -59, -0.612), (40, -163, 0)]:
        g = f.at(x, y, a)
        for i in range(9):
            shaft(*g.p(0, (i - 4) * 1.417, 0.171), 0.982, 0.092, ALLOY, g.k, 8)
            shaft(*g.p(0, (i - 4) * 1.417, 1.041), 0.066, 0.096, BLUE, g.k, 8)
    for x, y in [
        (-132, -31),
        (-103, -59),
        (-72, -89),
        (-39, -104),
        (-35, 91),
        (10, 105),
        (54, 89),
        (70, -95),
        (47, -156),
        (-96, 69),
        (-109, 41),
        (-121, 13),
        (-126, -0.45),
    ]:
        f.b(x, y, 0.166, 3.811, 1.36, 0.396, 173)
        f.b(x, y, 0.559, 3.594, 1.162, 0.085, 47)
        for i in range(7):
            shaft(*f.p(x + (i - 3) * 0.485, y, 0.624), 0.338 + 0.109 * cos(i), 0.437, 48 + i % 2, f.k, 7)
    for i, (x, y) in enumerate(
        [
            (-157, -57),
            (-148, -49),
            (-142, -36),
            (-133, -20),
            (-128, -10),
            (-121, 5),
            (-116, 17),
            (-111, 28),
            (-101, 48),
            (-95, 61),
            (-85, 74),
            (-71, 79),
            (-53, 85),
            (-39, 88),
            (-21, 92),
            (-7, 108),
            (15, 116),
            (-103, -58),
            (-88, -74),
            (-76, -84),
            (-64, -121),
            (-68, -143),
            (45, -161),
            (53, -158),
            (73, -157),
            (77, -92),
            (79, 78),
        ]
    ):
        f.flat(x, y, 0.218, 1.91, 1.918, 113)
        plane(*f.p(x, y, 0)[:2], 52200 + i, 0.793 + 0.201 * sin(i))
    f.flat(1.65, 98.191, 0.193, 32.661, 18.821, 104)
    for i in range(12):
        f.flat((i - 5.5) * 2.62, 101.48, 0.218, 0.123, 5.662, 107)
    f.flat(0, 98.65, 0.218, 28.92, 0.099, 107)


def district_line():
    # The two visible pieces of track north of the ground. Keep both tunnel intervals clear.
    f = GROUND.at(0, 0, 0, 160)
    verge = [(-211.2, 90.5), (-165.4, 100.4), (-17, 131.6), (-15.9, 95.4), (-202.1, 56.6)]
    prism(f.outline(verge), 0.042, 0.088, 18, f.k, 2)
    for (x, y), (u, v) in [
        ((-162.1, 84.9), (-16.3, 114.8)),
        ((-161.4, 81.3), (-16.2, 111.9)),
        ((-205.9, 75.7), (-174.8, 81.8)),
        ((-205.3, 72.1), (-174.2, 78.2)),
    ]:
        g = f.at((x + u) / 2, (y + v) / 2, atan2(v - y, u - x))
        w = hypot(u - x, v - y)
        g.flat(0, 0, 0.13, w, 3.516, 175)
        for j in range(round(w / 0.761)):
            g.flat((j + 0.5) * 0.761 - w / 2, 0, 0.157, 0.197, 2.451, BLACK)
        for side in (-1, 1):
            g.b(0, side * 0.718, 0.161, w, 0.116, 0.118, STEEL)
            g.b(0, side * 1.635, 0.141, w, 0.097, 0.261, 173)
    for x, y, a in [
        (-16.27, 113.339, -pi / 2),
        (-161.61, 83.07, pi / 2 + 0.21),
        (-174.5, 80, -pi / 2 + 0.21),
        (-205.6, 73.94, pi / 2 + 0.21),
    ]:
        g = f.at(x, y, a)
        g.b(0, 0.21, 0.101, 11.81, 0.537, 4.989, 200)
        g.wall(0, -0.074, 0.143, 7.791, 4.318, BLACK)
        g.b(0, 0.117, 5.041, 12.372, 0.841, 0.344, 173)
        for side in (-1, 1):
            g.b(side * 4.372, -1.917, 0.116, 0.42, 4.39, 3.281, 200)
    for s in (-1, 1):
        g = f.at(-88, 98, 0.207)
        g.flat(0, s * 5.97, 0.109, 146.21, 2.237, 111)
        for i in range(7):
            h = g.at((i - 3) * 19.83, s * 12.79)
            h.b(0, 0, 0.092, 17.67, 2.74, 0.669, 48 if i % 2 else 49)
            if (i + s) % 4 == 1:
                plane(h.x, h.y, 52243 + i + 8 * s, 0.766)
    wall((-153.1, 102.87), (-17, 131.6), 1.81, 200)
