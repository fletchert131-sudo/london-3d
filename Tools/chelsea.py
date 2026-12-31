"""Stamford Bridge, assembled around the centre spot in the present four-stand bowl."""

from itertools import pairwise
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
from lettering import letters
from mesh import beam, loft, prism, shaft, tri
from stockedge import casting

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
# Additional comparison views are separate from the existing camera directory.
STUDY = [
    GROUND.view("West facade", (-153.842, -9.554, 15.74), (-92.591, 0, 14.478), 43),
    GROUND.view("The clock and plinth", (-115.76, -4.29, 2.07), (-105, 0.178, 4.294), 55),
    GROUND.view("The crest", (-121.39, 1.774, 25.379), (-104, 0.547, 25.23), 32),
    GROUND.view("Megastore", (-89.821, -65.673, 2.154), (-78.69, -70.5, 5.663), 64),
    GROUND.view("From the old Shed wall", (-75.23, -79.23, 2.08), (-81.521, -66.426, 4.397), 63),
    GROUND.view("East Stand approach", (67.04, -79.016, 2.21), (65.19, -54.294, 13.66), 66),
    GROUND.view("The Shed corner", (-113.3, -113.917, 61.73), (-56.19, -53.22, 18.018), 49),
    GROUND.view("Westview", (-64.63, 5.319, 26.94), (41, 5.724, 8.179), 58),
    GROUND.view("Lower seats", (-28.31, 51.419, 2.563), (-10.56, 57.331, 2.156), 43),
    GROUND.view("Screen and trusses", (6.182, -7.601, 2.114), (33.16, -56.401, 18.965), 45),
    GROUND.view("Ticket office", (-12.11, -116.45, 2.21), (-6.9, -109.89, 2.104), 51),
    GROUND.view("Stamford Gate approach", (30.93, -178.255, 2.263), (27.6, -151.251, 3.108), 56),
    GROUND.view("West Stand roof", (-189.836, 9.23, 118.22), (-28, 0.93, 15.241), 40),
    GROUND.view("Bovril Gate", (-67.28, -168.661, 2.13), (-65.17, -159.8, 3.649), 56),
    GROUND.view("Fulham Road frontage", (-195.45, -64.49, 2.338), (-184.62, -44.39, 7.84), 63),
    GROUND.view("East Stand tunnel", (16.47, 4.261, 1.984), (37.76, 1.959, 3.642), 37),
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
    terraces(f, front + 5.27, 7.82, width, 21, 0.729, 0.469, 7, BLUE, tick, nosings=177)
    seating(f, front, 0.62, width, 16, 0.764, 0.317, 7, rail=True)
    seating(f, front + 5.27, 7.82, width, 21, 0.729, 0.469, 7, tick)
    ribbon(
        f,
        front + 5.19,
        6.54,
        width,
        "THE PRIDE OF LONDON" if side > 0 else "CHELSEA FOOTBALL CLUB",
    )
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

                corner.plate(
                    edge(a, r, z),
                    edge(b, r, z),
                    edge(b, r + 0.738, z),
                    edge(a, r + 0.738, z),
                    BLUE,
                )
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
            c, d = (
                (x + s * r * sin(a), y + r * cos(a)),
                (x + s * r * sin(b), y + r * cos(b)),
            )
            f.plate((*c, 0.17), (*d, 0.17), (*d, 20.62), (*c, 20.62), 241)
            f.plate((*c, 4), (*d, 4), (*d, 8.23), (*c, 8.23), GLASS)
            f.b(*c, 0.15, 0.421, 0.492, 20.74, BLUE)
            tri(f.p(x, y, 21.39), f.p(*c, 20.63), f.p(*d, 20.63), 230, f.k)
            f.bar((x, y, 21.47), (*c, 20.72), 0.191, BLUE)
    rear = 80.94 if side > 0 else 76.15
    end_cap(f, front, rear, side)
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
    terraces(
        f,
        front,
        0.61,
        length,
        19,
        0.751,
        0.31,
        n,
        BLUE,
        white_seats if west else None,
        nosings=177,
    )
    terraces(
        f,
        front + 9.66,
        8.27,
        length,
        9 if west else 11,
        0.72,
        0.402,
        n,
        BLUE,
        nosings=177,
    )
    terraces(
        f,
        front + 13.02,
        15.53,
        length,
        28 if west else 25,
        0.763,
        0.481,
        n,
        BLUE,
        nosings=177,
    )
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
    seating(f, front, 0.61, length, 19, 0.751, 0.31, n, white_seats if west else None)
    light_bridge(f, west)
    if not west:
        match_tunnel(f)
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
            label = (
                ("WEST MIDDLE SOUTH" if s < 0 else "WEST MIDDLE NORTH")
                if i == 6
                else ("UPPER TIER" if i % 3 else "LOWER TIER")
            )
            g.sign(label, 0, 4.712, 3.584, 3.343, 0.236, WHITE)
            for j in range(3):
                u = (j - 1) * 1.21
                g.wall(u, 4.921, 0.29, 1.108, 2.858, 241)
                g.wall(u, 4.883, 1.046, 0.593, 0.892, IRON)
                g.b(u + 0.436, 4.861, 1.159, 0.058, 0.081, 0.186, ALLOY)
                g.flat(u, 4.918, 3.354, 0.788, 0.13, 214)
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
        g.plate(
            (0, -0.32, 27.91),
            (s * 9.87, -0.32, 25.81),
            (s * 9.87, 10, 25.81),
            (0, 10, 27.91),
            181,
        )
        tri(
            g.p(0, -0.289, 27.81),
            g.p(s * 9.61, -0.289, 25.61),
            g.p(0, -0.289, 25.61),
            197,
            g.k,
        )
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
    portico(g)
    westview(f)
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
    eastern_portal()
    megastore()
    hotel_edge()
    approach()
    historic_front()
    return_wing()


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
    gate(f, w, name)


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
            (-149.54, -47.96),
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


# The upper crest sits on a pair of slender mounts above the convex stone
# drum, distinct from the flagpole and from the smaller signs on the gates.
NAVY, BRASS, SCARLET = 215, 186, 225


def ring_face(f, x, y, z, r0, r1, m, n=32):
    def p(j, r):
        return x + r * cos(2 * pi * j / n), y, z + r * sin(2 * pi * j / n)

    for i in range(n):
        if r0:
            f.plate(p(i, r0), p(i, r1), p(i + 1, r1), p(i + 1, r0), m)
        else:
            tri(f.p(x, y, z), f.p(*p(i, r1)), f.p(*p(i + 1, r1)), m, f.k)


def relief(f, x, y, z, k, m, strokes):
    for width, pts in strokes:
        for (a, b), (c, d) in pairwise(pts):
            s = width * 0.5 / hypot(c - a, d - b)
            u, v = s * (b - d), s * (c - a)

            def pt(t, h):
                return (x + k * t, y, z + k * h)

            f.plate(
                pt(a + u, b + v),
                pt(c + u, d + v),
                pt(c - u, d - v),
                pt(a - u, b - v),
                m,
            )


def heraldry(f, x, y, z, k, m):
    # A simplified rampant lion, tail and crozier cut into the face.
    relief(
        f,
        x,
        y,
        z,
        k,
        m,
        [
            (
                0.057,
                [
                    (-0.467, -0.487),
                    (-0.467, 0.441),
                    (-0.56, 0.52),
                    (-0.554, 0.629),
                    (-0.459, 0.685),
                    (-0.374, 0.66),
                    (-0.349, 0.559),
                    (-0.42, 0.501),
                ],
            ),
            (
                0.214,
                [
                    (0.206, -0.239),
                    (-0.036, -0.071),
                    (-0.171, 0.232),
                    (-0.103, 0.359),
                    (0.077, 0.327),
                ],
            ),
            (
                0.085,
                [
                    (0.06, 0.39),
                    (0.136, 0.463),
                    (0.068, 0.539),
                    (-0.035, 0.499),
                    (-0.177, 0.582),
                    (-0.187, 0.48),
                    (-0.248, 0.442),
                    (-0.264, 0.324),
                    (-0.197, 0.175),
                ],
            ),
            (0.091, [(-0.16, 0.16), (-0.362, 0.311), (-0.45, 0.288), (-0.527, 0.366)]),
            (0.09, [(-0.086, 0.062), (-0.33, 0.004), (-0.521, 0.101)]),
            (
                0.13,
                [(0.001, -0.128), (-0.25, -0.308), (-0.148, -0.577), (-0.34, -0.574)],
            ),
            (0.143, [(0.174, -0.174), (0.38, -0.136), (0.32, -0.45), (0.12, -0.527)]),
            (
                0.068,
                [
                    (0.216, -0.165),
                    (0.568, -0.029),
                    (0.452, 0.17),
                    (0.268, 0.056),
                    (0.201, 0.213),
                    (0.397, 0.341),
                    (0.181, 0.485),
                    (0.297, 0.58),
                ],
            ),
            (0.094, [(0.408, 0.338), (0.441, 0.45), (0.379, 0.579)]),
        ],
    )


def badge(f, x, y, z, r, large=False):
    ring_face(f, x, y, z, 0, r, BRASS, 44)
    ring_face(f, x, y - 0.009, z, 0, r * 0.965, BLUE, 44)
    ring_face(f, x, y - 0.016, z, 0, r * 0.731, WHITE, 40)
    ring_face(f, x, y - 0.023, z, r * 0.708, r * 0.731, BRASS)
    heraldry(f, x, y - 0.033, z, r * 0.951, BLUE)
    for sign in (-1, 1):
        for h in (-0.165, 0.165):
            ring_face(f, x + 0.826 * sign * r, y - 0.031, z + h * r, 0, 0.073 * r, SCARLET, 10)
        if large:
            text = "CHELSEA" if sign > 0 else "FOOTBALL CLUB"
            arc = 1.453 if sign > 0 else 2.018
            for i, char in enumerate(text):
                if char == " ":
                    continue
                a = (i / (len(text) - 1) - 0.5) * arc

                class Arc:
                    key = f.k

                    def p(_, depth, u, v, a=a, sign=sign):
                        return f.p(
                            x + r * (sin(a) * (0.839 + v * sign) - u * cos(a)),
                            depth,
                            z + r * (cos(a) * (0.839 * sign + v) + u * sin(a) * sign),
                        )

                letters(Arc(), char, y - 0.039, 0, -0.068, 0.108, 0.136, WHITE, weight=0.194)
    if large:
        for j in range(44):
            a = 2 * pi * j / 44
            b = 2 * pi * (j + 1) / 44

            def edge(q, v):
                return x + r * cos(q), v, z + r * sin(q)

            f.plate(edge(a, y), edge(b, y), edge(b, y + 0.221), edge(a, y + 0.221), BRASS)
        ring_face(f, x, y + 0.221, z, 0, r, IRON, 44)


def honour(f, x, y, z, w, count):
    # Individual white cups stand out on the narrow vertical strips.
    f.b(x, y, z, w, 0.137, 3.045 * count + 0.199, BLUE)
    for i in range(count):
        v = z + 0.79 + 3.045 * i
        a = y - 0.08
        r = w * (0.143 + 0.026 * (i % 3))
        f.wall(x, a, v, 0.693, 0.1, WHITE)
        f.wall(x, a, v + 0.134, 0.334, 0.112, WHITE)
        f.wall(x, a, v + 0.251, 0.106, 0.461, WHITE)
        f.plate(
            (x - 0.116, a, v + 0.497),
            (x + 0.116, a, v + 0.497),
            (x + r, a, v + 1.144),
            (x - r, a, v + 1.144),
            WHITE,
        )
        f.wall(x, a, v + 1.19, r * 2.43, 0.071, WHITE)
        for s in (-1, 1):
            relief(
                f,
                x,
                a,
                v,
                1,
                WHITE,
                [
                    (
                        0.053,
                        [
                            (s * r, 0.989),
                            (s * (r + 0.175), 1.052),
                            (s * (r + 0.152), 0.837),
                            (s * 0.112, 0.65),
                        ],
                    )
                ],
            )
        f.wall(x, a, v - 0.204, 0.563, 0.048, ALLOY)


def statue(f):
    """The bronze, including the characteristic low ball and bent left arm."""
    g = f.at(0.07, -5.01)
    metal, shadow = 118, 183
    g.b(0, 0, 0.181, 1.897, 1.412, 0.224, 114)
    g.b(0, 0, 0.41, 1.484, 1.082, 1.031, 198)
    g.b(0, 0, 1.444, 1.398, 1.003, 0.082, metal)
    g.sign("PETER OSGOOD", 0, -0.549, 1.084, 1.154, 0.105, IRON, 0.175)
    g.wall(0, -0.557, 0.692, 0.43, 0.223, metal)

    def form(rows, m=metal, n=10):
        loft(
            [
                [g.p(x + w * cos(2 * pi * i / n), y + d * sin(2 * pi * i / n), z) for i in range(n)]
                for x, y, z, w, d in rows
            ],
            m,
            g.k,
        )

    for s in (-1, 1):
        dx = s * 0.284
        form(
            [
                (dx, -0.074, 1.529, 0.1, 0.234),
                (dx, -0.075, 1.606, 0.12, 0.213),
                (dx, 0.016, 1.696, 0.087, 0.135),
            ],
            shadow,
        )
        form(
            [
                (dx, 0.022, 1.666, 0.083, 0.113),
                (dx * 0.93, 0.037, 1.857, 0.085, 0.11),
                (dx * 0.89, 0.051, 2.12, 0.118, 0.145),
                (dx * 0.85, 0.034, 2.235, 0.112, 0.133),
                (dx * 0.82, 0, 2.345, 0.099, 0.132),
                (dx * 0.66, 0.021, 2.73, 0.182, 0.161),
            ]
        )
        form(
            [
                (dx * 0.765, 0.01, 2.52, 0.189, 0.212),
                (dx * 0.64, 0.032, 2.759, 0.195, 0.234),
                (dx * 0.585, 0.02, 2.956, 0.158, 0.18),
            ],
            shadow,
        )
    form(
        [
            (0, 0, 2.865, 0.34, 0.252),
            (0, 0, 2.969, 0.391, 0.234),
            (0, 0.02, 3.11, 0.307, 0.169),
            (0, 0, 3.399, 0.353, 0.205),
            (0, 0.015, 3.547, 0.401, 0.197),
            (0, 0.053, 3.647, 0.365, 0.155),
            (0, 0.024, 3.727, 0.147, 0.119),
            (0, 0.019, 3.872, 0.132, 0.109),
        ]
    )
    form(
        [
            (0, -0.077, 3.742, 0.084, 0.113),
            (0, -0.042, 3.873, 0.163, 0.174),
            (0, -0.032, 4.04, 0.162, 0.18),
            (0, -0.015, 4.128, 0.132, 0.144),
        ]
    )
    form(
        [
            (0, 0.034, 4.02, 0.178, 0.149),
            (0, 0.023, 4.14, 0.158, 0.166),
            (0, -0.022, 4.19, 0.11, 0.132),
            (0, -0.039, 4.236, 0.042, 0.062),
        ],
        shadow,
    )
    g.b(0.015, -0.217, 3.865, 0.057, 0.095, 0.087, metal)
    for s, elbow, hand in (
        (-1, (-0.466, -0.053, 3.17), (-0.632, -0.242, 2.982)),
        (1, (0.569, -0.053, 3.27), (0.359, -0.143, 3.019)),
    ):
        shoulder = (s * 0.352, 0, 3.582)
        sleeve = (s * 0.428, -0.037, 3.369)
        c = casting(g)
        c.limb(shoulder, sleeve, 0.154, 0.132, metal)
        c.limb(sleeve, elbow, 0.12, 0.103, metal)
        c.limb(elbow, hand, 0.108, 0.064, metal)
        x, y, z = hand
        form(
            [
                (x, y, z - 0.072, 0.087, 0.075),
                (x, y, z, 0.089, 0.1),
                (x, y, z + 0.059, 0.071, 0.072),
            ]
        )
    form(
        [
            (-0.564, -0.217, 2.774 + 0.196 * sin(a), 0.196 * cos(a), 0.196 * cos(a))
            for a in (-1.43, -0.936, -0.459, 0, 0.459, 0.936, 1.43)
        ],
        shadow,
        12,
    )


def portico(g):
    # The crest, clock and paired honours are permanent architecture.
    # Campaign artwork and the electronic content on the screens vary.
    g.b(0, -3.822, 24.854, 8.317, 0.315, 0.238, 240)
    for s in (-1, 1):
        g.b(0.896 * s, -3.461, 24.78, 0.125, 0.145, 2.369, IRON)
        honour(g, 5.512 * s, -0.42, 4.541, 1.22, 6)
        honour(g, 8.976 * s, -0.419, 6.281, 1.197, 5)
        for j in range(9):
            x = 6.836 * s
            g.b(x + (j - 4) * 0.522, -0.296, 4.163, 0.068, 0.084, 0.548, ALLOY)
    for j in range(14):
        # Curved cladding bands, individually returned at each joint.
        a = (j - 7) * 0.701
        b = a + 0.701
        u = -3.99 + 0.086 * a * a
        v = -3.99 + 0.086 * b * b
        for k in range(1, 34):
            z = 1.075 + k * 0.675
            if abs(a + b) < 4.14 and 5.15 < z < 20.41:
                continue
            fz = 0.022 if k % 3 else 0.043
            g.plate((a, u, z), (b, v, z), (b, v, z + fz), (a, u, z + fz), 172)
    g.b(0, -4.103, 23.354, 9.181, 0.152, 1.093, 241)
    g.sign("CHELSEA FC", 0, -4.195, 23.561, 8.211, 0.712, IRON, 0.213)
    g.sign("CHELSEA FC", -0.035, -4.211, 23.603, 8.213, 0.71, WHITE, 0.152)
    badge(g, 0, -3.561, 27.068, 2.135, True)
    shaft(*g.p(0, 0.936, 27.83), 6.117, 0.04, ALLOY, g.k, 8)
    for j in range(12):
        u = j * 0.194
        v = u + 0.194

        def cloth(t, top):
            return (
                t,
                0.939 + 0.177 * sin(t * 5),
                32.48 + top - 0.137 * t - 0.121 * sin(t * 3),
            )

        g.plate(cloth(u, 0), cloth(v, 0), cloth(v, 1.311), cloth(u, 1.311), BLUE)
    for j in range(4):
        g.b(0, -4.113, 5.391 + j * 4.511, 3.804, 0.154, 0.075, STEEL)
    # Small round clock alongside the entrance.
    x = 7.14
    ring_face(g, x, -0.469, 9.927, 0, 1.024, IRON)
    ring_face(g, x, -0.476, 9.927, 0.891, 0.962, ALLOY)
    for i in range(12):
        a = i * pi / 6
        ring_face(g, x + 0.796 * cos(a), -0.503, 9.927 + 0.796 * sin(a), 0, 0.046, WHITE, 6)
    relief(
        g,
        x,
        -0.517,
        9.927,
        1,
        WHITE,
        [(0.057, [(-0.582, 0.361), (0, 0), (0.382, 0.218)])],
    )
    g.b(6.879, -1.184, 3.657, 5.498, 2.427, 0.374, BLUE)
    for x in (4.47, 9.28):
        g.b(x, -2.166, 0.166, 0.164, 0.191, 3.572, IRON)
    for x in (5.694, 8.011):
        g.flat(x, -1.178, 3.648, 1.143, 0.218, 214)
    statue(g)


def westview(f):
    # Curved roof above the hospitality gallery and the recessed lift plant.
    f.b(0, 86.809, 31.889, 31.13, 11.581, 3.436, 240)
    f.b(0, 86.817, 35.33, 31.419, 11.754, 0.131, ALLOY)
    for x in (-11.136, -5.216, 5.216, 11.136):
        f.b(x, 88.71, 35.45, 3.19, 2.632, 0.93, STEEL)
        fan = casting(f)
        fan.lathe(x, 88.71, [(36.373, 1.068), (36.509, 1.06)], IRON, 16)
        for j in range(10):
            a = j * pi / 5
            f.flat(x + cos(a) * 0.728, 88.71 + sin(a) * 0.711, 36.523, 0.334, 0.128, ALLOY)
    for s in (-1, 1):
        for u in range(7):
            x = s * (20.822 + u * 4.282)
            f.b(x, 88.972, 29.417, 3.827, 0.101, 1.325, 241)
            for h in range(4):
                f.wall(x, 89.051, 29.52 + h * 0.31, 3.772, 0.083, IRON)
        edge = f.at(s * 49.681, 89.445, pi)
        edge.b(0, -0.136, 8.019, 1.723, 0.256, 8.63, BLUE)
        for j, c in enumerate("WEST STAND"):
            if c != " ":
                edge.sign(c, 0, -0.286, 15.62 - j * 0.765, 0.56, 0.53, WHITE, 0.163)


def tick(mid, row):
    """Seat colours in the upper ends, as seen across the Westview deck."""
    u = (mid + 16.7) / 33.4
    if not 0.023 < u < 0.981:
        return False
    upper = 5.453 + 10.674 * u + 8.776 * max(0, 1 - u / 0.153) ** 1.36
    lower = 3.697 + 12.182 * u * u + 7.316 * max(0, 1 - u / 0.153) ** 2.4
    return lower < row < upper


def seating(f, v, z, length, rows, depth, rise, n, pattern=None, rail=False):
    """Retain all tread and backrest geometry. Add kick rails and seat edges."""
    step = length / n
    count = round((step - 1.18) / 0.54)
    pitch = (step - 1.18) / count
    for i in range(n):
        u = (i + 0.5 - n * 0.5) * step
        for j in range(rows):
            y = v + j * depth
            h = z + j * rise
            if j < 3:
                for c in range(count):
                    x = u + (c + 0.5 - count * 0.5) * pitch
                    w = 0.448 * pitch
                    m = WHITE if pattern and pattern(x, j) else BLUE
                    f.plate(
                        (x - w + 0.021, y + 0.503, h + 0.583),
                        (x + w - 0.021, y + 0.503, h + 0.583),
                        (x + w - 0.043, y + 0.558, h + 0.618),
                        (x - w + 0.043, y + 0.558, h + 0.618),
                        m,
                    )
                    if j == 0:
                        f.plate(
                            (x - w, y + 0.182, h + 0.234),
                            (x + w, y + 0.182, h + 0.234),
                            (x + w, y + 0.379, h + 0.295),
                            (x - w, y + 0.379, h + 0.295),
                            m,
                        )
            if rail:
                # Darker blue lower rail seating with a clear break at each aisle.
                y0 = y + 0.686
                f.b(u, y0, h + 0.845, step - 1.281, 0.047, 0.046, BLUE)
                posts = max(2, round(step / 1.975))
                for col in range(posts + 1):
                    x = u + (col / posts - 0.5) * (step - 1.34)
                    f.wall(x, y0, h, 0.049, 0.855, BLUE)
                    f.plate(
                        (x, y0 - 0.025, h),
                        (x, y0 + 0.021, h),
                        (x, y0 + 0.021, h + 0.851),
                        (x, y0 - 0.025, h + 0.851),
                        BLUE,
                    )
        if i:
            # Two low head rails flank the opening, clear of the stairs.
            for s in (-1, 1):
                x = u - step / 2 + s * 0.62
                f.b(x, v + 0.023, z - 0.193, 0.06, 0.064, 1.127, BLUE)
                f.bar(
                    (x, v + 0.01, z + 0.932),
                    (x, v + depth * 3.31, z + 0.932 + rise * 3),
                    0.052,
                    BLUE,
                )


def score(f, front):
    # The north-west and south-east screens face diagonally across the pitch.
    g = f.at(-33.419, front - 3.187, 0.442)
    g.b(0, 0.09, 17.381, 12.211, 0.792, 7.001, IRON)
    g.b(0, -0.321, 17.491, 12.066, 0.145, 6.807, BLUE)
    g.wall(0, -0.409, 17.617, 11.872, 6.554, 205)
    for i in (-1, 1):
        g.b(i * 4.611, 0.536, 15.31, 0.137, 0.218, 9.513, STEEL)
        g.bar((i * 4.611, 0.641, 24.58), (i * 4.611, 5.896, 21.39), 0.184, STEEL)
    # An idle screen. Other match, sponsor and fan art is temporary.
    g.wall(0, -0.417, 17.686, 11.727, 6.413, BLUE)
    badge(g, 0, -0.424, 20.914, 2.242, True)
    for i in (-1, 1):
        g.wall(4.56 * i, -0.431, 20.919, 0.927, 0.052, WHITE)


def end_cap(f, front, rear, side):
    # The curved banks of seats tuck under the straight side deck at both ends.
    # Fill the narrow gap between surveyed roof sections with a supported return.
    for s in (-1, 1):
        edge = 71.09 if side > 0 else 58.32 if s < 0 else 84.79
        run = 52.598 if side * s < 0 else 49.705
        old_edge = 62.62 if side > 0 else 56.8
        inner = 36.73
        a, b, c, d = (
            (s * inner, run, 21.789),
            (s * edge, run, 20.92),
            (s * old_edge, front + 0.14, 20.627),
            (s * inner, front + 0.14, 21.422),
        )
        f.plate(a, b, c, d, 230)
        f.bar(a, b, 0.232, BLUE)
        f.bar(a, d, 0.331, BLUE)
        f.bar(c, b, 0.397, 240)
        f.plate((b[0], run, 0.187), (c[0], c[1], 0.187), c, b, 241)
        for j in range(7):
            x = s * (inner + (edge - inner) * j / 7)
            xx = s * (inner + (old_edge - inner) * j / 7)
            f.bar(
                (x, run, 21.779 - 0.123 * j),
                (xx, front + 0.14, 21.41 - 0.114 * j),
                0.134,
                IRON,
            )
        if side > 0:
            # Wider wedge between the side supports and the splayed north corners.
            f.plate(
                (s * edge, run, 0.17),
                (s * edge, front + 6, 0.17),
                (s * edge, front + 6, 20.766),
                b,
                241,
            )
            f.plate(
                b,
                (s * edge, front + 6, 20.766),
                (s * old_edge, front + 6, 20.61),
                c,
                240,
            )
            f.plate(
                (s * edge, front + 6, 0.17),
                (s * old_edge, front + 6, 0.17),
                (s * old_edge, front + 6, 20.61),
                (s * edge, front + 6, 20.766),
                STEEL,
            )
        for j in range(11):
            a1 = j * pi / 22
            a2 = (j + 1) * pi / 22

            def curve(a, r, z, s=s):
                return (s * (36.62 + r * sin(a)), front + r * cos(a), z)

            for r in (8.56, 15.68):
                f.bar(
                    curve(a1, r, 21.201 - 0.026 * r),
                    curve(a2, r, 21.201 - 0.026 * r),
                    0.143,
                    STEEL,
                )
            for r in (17.5,):
                f.bar(curve(a1, r, 20.124), curve(a2, r, 20.124), 0.133, BLUE)
                f.bar(curve(a1, r, 20.124), curve(a2, r, 20.825), 0.085, IRON)
        # Twin stays carried at the corners of the two-tier roofs.
        top = (s * 35.613, front + 20.1, 26.725)
        f.bar((s * 35.613, front + 20.1, 20.701), top, 0.275, BLUE)
        f.bar(top, (s * 25.618, front + 0.031, 21.953), 0.221, STEEL)
        f.bar(top, (s * 42.174, front + 5.423, 21.003), 0.214, STEEL)
        f.bar(top, (s * 35.613, rear - 2.721, 20.761), 0.148, STEEL)
    # Three banks of floodlights run below the shallow eave.
    for j in range(3):
        u = 19.18 * (j - 1)
        f.b(u, front - 0.06, 20.677, 7.361, 0.647, 0.747, IRON)
        for idx in range(12):
            x = u + 0.591 * (idx - 5.5)
            f.wall(x, front - 0.41, 20.772, 0.522, 0.511, LIGHT)
    score(f, front)


def light_bridge(f, west):
    front = 37.524 if west else 37.206
    if west:
        # Perforated blue rafters below the translucent pitch-side roof.
        for i in range(17):
            x = (i - 8) * 6.62
            z = 35.41 - 2.94 * (x / 53) ** 2
            f.b(x, 48.04, z - 1.446, 0.107, 20.674, 0.124, BLUE)
            for j in range(12):
                y = 37.634 + j * 1.724
                f.bar((x, y, z - 0.836), (x, y + 0.836, z - 1.397), 0.086, IRON)
                f.bar((x, y + 0.836, z - 1.397), (x, y + 1.724, z - 0.836), 0.086, IRON)
        for s in (-1, 1):
            x = s * 50.706
            f.bar((x, 39.011, 32.059), (x, 89.236, 32.312), 0.292, BLUE)
            f.bar((x, 67.61, 47.019), (s * 31.67, 62.702, 34.614), 0.259, ALLOY)
            f.bar((x, 67.61, 47.019), (s * 27.031, 75.777, 34.61), 0.228, ALLOY)
            f.b(36.213 * s, 69.441, 30.388, 1.079, 0.98, 6.658, STEEL)
        for x in (-32, 0, 32):
            f.b(x, 43.12, 29.592, 6.914, 0.386, 3.377, IRON)
            f.wall(x, 43.342, 29.718, 6.682, 3.112, 191)
            f.b(x, 43.142, 32.951, 0.193, 0.183, 1.718, STEEL)
    else:
        # A second chord and verticals connect to the substantial outer truss.
        for j in range(13):
            u = (j - 6) * 8.298
            f.b(u, 52.181, 30.176, 0.133, 29.611, 0.386, STEEL)
            for y in (42.08, 46.84, 51.6, 56.36, 61.12, 65.88, 70.64):
                z = 32 + (y - 37.18) * 0.182 if y < 63.78 else 36.9 - (y - 63.8) * 0.394
                f.b(u, y, 31.826, 0.138, 0.142, z - 31.795, ALLOY)
            if j < 12:
                for y in (38.12, 60.253):
                    a = u + 0.15
                    b = u + 8.147
                    f.bar((a, y, 31.954), (b, y + 3.212, 32.015), 0.143, 240)
                    f.bar((a, y + 3.212, 32.015), (b, y, 31.954), 0.143, 240)
                f.plate(
                    (u + 0.19, 37.211, 32.066),
                    (u + 8.117, 37.211, 32.066),
                    (u + 8.117, 45.281, 33.487),
                    (u + 0.19, 45.281, 33.487),
                    240,
                )
                for i in range(10):
                    x = u + 0.811 * (i + 0.567)
                    f.plate(
                        (x, 37.211, 32.083),
                        (x + 0.057, 37.211, 32.083),
                        (x + 0.057, 45.28, 33.507),
                        (x, 45.28, 33.507),
                        STEEL,
                    )
            if j in (0, 12):
                f.b(u, 64.16, 36.81, 0.116, 0.191, 1.221, IRON)
        # The short fascia carries the club name at the middle of the East Stand.
        f.b(0, 37.031, 30.561, 36.122, 0.25, 1.871, 240)
        f.sign("CHELSEA FOOTBALL CLUB", 0, 36.885, 30.873, 32.429, 1.256, BLUE, 0.182)
        for i in range(5):
            f.b(0, 43.952 + i * 4.97, 30.37, 99.119, 0.154, 0.218, IRON)
    length = 105.42 if west else 99.4
    for h in (29.82, 30.953):
        f.b(0, front + 2.768, h, length, 0.144, 0.134, IRON)
    for i in range(29):
        u = (i - 14) * length / 28
        f.b(u, front + 2.751, 29.85, 0.084, 0.124, 1.206, ALLOY)
        if not west or i not in (5, 6, 13, 14, 15, 22, 23):
            f.wall(u, front + 2.49, 29.897, 2.771, 0.171, 240)
    for y, z, width in (
        (front + 9.382, 6.615, length),
        (front + 12.579, 13.335, length),
    ):
        f.b(0, y + 0.931, z, width, 1.662, 0.23, 241)
        f.b(0, y + 0.04, z + 0.088, width, 0.129, 0.137, ALLOY)
        for i in range(28):
            x = (i - 13.5) * length / 28
            f.b(x, y + 0.932, z - 0.105, 1.121, 0.316, 0.115, IRON)
            f.flat(x, y + 0.94, z - 0.118, 1.02, 0.174, 214)


def match_tunnel(f):
    # Blue retractable canopy under the central East Stand section.
    f.b(0, 40.397, 0.217, 5.069, 7.976, 3.059, BLUE)
    f.wall(0, 36.385, 0.249, 4.554, 2.564, 205)
    f.wall(0, 36.374, 2.786, 4.681, 0.14, IRON)
    f.sign("CHELSEA FC", 0, 36.356, 2.944, 2.952, 0.281, WHITE, 0.168)
    for i in range(9):
        v = 36.439 + i * 0.912
        f.b(0, v, 3.286, 5.184, 0.049, 0.066, ALLOY)
        for s in (-1, 1):
            f.b(s * 2.568, v, 0.231, 0.041, 0.062, 3.056, ALLOY)
    for s in (-1, 1):
        f.b(s * 2.371, 36.346, 0.226, 0.126, 0.092, 2.673, WHITE)
        f.b(s * 1.424, 36.298, 0.232, 0.09, 0.118, 2.514, IRON)
        f.wall(s * 1.427, 36.223, 0.276, 0.057, 2.433, 240)
        f.b(s * 10.041, 37.294, 2.016, 10.881, 0.17, 0.29, BLUE)
        for j in range(8):
            x = s * (4.747 + 1.469 * j)
            f.b(x, 38.293, 2.032, 0.062, 1.826, 0.063, ALLOY)
            if j % 2 == 1:
                f.b(x, 38.494, 1.737, 0.097, 0.194, 0.323, IRON)
    f.flat(0, 35.364, 0.262, 4.331, 2.031, 185)


def eastern_portal():
    """Southern end wall with the twin striped stacks and projecting press box."""
    g = GROUND.at(67.09, -53.771, 0, 40)
    g.b(0, 1.95, 10.69, 17.312, 4.046, 20.64, 241)
    g.b(-5.538, 1.939, 0.168, 6.232, 4.02, 10.64, 243)
    g.b(5.942, 1.934, 0.172, 5.283, 4, 10.62, 243)
    g.wall(0.41, 3.577, 0.171, 7.991, 10.71, 205)
    g.wall(0.42, -0.133, 4.076, 7.84, 7.214, BLUE)
    for j in range(9):
        x = 0.416 + (j - 4) * 0.826
        g.wall(x, -0.168, 6.411, 0.765, 2.032, 188)
        g.wall(x, -0.177, 6.411, 0.059, 2.032, IRON)
    g.sign("EAST STAND", 0.441, -0.19, 4.81, 5.762, 0.88, WHITE, 0.151)
    g.b(0.491, -0.181, 3.644, 7.999, 0.312, 0.608, BLUE)
    g.sign("LOWER TIER", 0.416, -0.348, 3.816, 2.847, 0.237, WHITE, 0.17)
    # Folded corrugated skin, with a chamfer either side of the opening.
    g.b(0.099, -0.16, 9.06, 17.37, 0.421, 10.922, 243)
    for i in range(58):
        g.wall(0.103, -0.39, 9.122 + i * 0.186, 17.356, 0.045, 241)
    for s in (-1, 1):
        u = 4.65 * s + 0.31
        g.b(u, -0.254, 4.324, 1.639, 0.214, 5.333, 243)
        g.b(u, -0.124, 0.213, 1.168, 0.22, 4.057, IRON)
        g.b(u, -0.42, 0.39, 0.242, 0.25, 3.763, BLUE)
        for j in range(4):
            g.flat(0.447 + s * 2.806, 0.784 + j * 0.803, 4.02, 0.251, 0.282, 214)
    for i, (name, x, w) in enumerate(
        (("CHELSEA", -0.88, 9.93), ("FOOTBALL", 0.741, 11.39), ("CLUB", 4.877, 5.689))
    ):
        g.sign(name, x, -0.427, 15.534 - i * 2.348, w, 1.739, WHITE, 0.169)
    g.wall(0, -0.159, 20.031, 17.325, 11.221, 172)
    for j in range(84):
        g.wall((j - 41.5) * 0.205, -0.164, 20.067, 0.052, 11.071, ALLOY)
    for j in range(6):
        g.b(0, -0.219, 20.03 + j * 2.226, 17.41, 0.134, 0.107, STEEL)
    for j in range(5):
        g.b((j - 2) * 4.289, -0.227, 20.051, 0.088, 0.122, 11.142, IRON)
    for s in (-1, 1):
        a = -7.40 + s * 0.585
        c = casting(g)
        for i in range(7):
            start = 0.166 + 4.27 * i
            c.lathe(
                a,
                -0.798,
                [(start, 0.466), (start + 4.263, 0.466)],
                BLUE if i % 2 == 0 else 240,
                12,
            )
            c.lathe(a, -0.798, [(start + 0.24, 0.48), (start + 0.3, 0.48)], ALLOY, 12)
        c.lathe(a, -0.798, [(30.057, 0.479), (30.403, 0.518), (30.61, 0.439)], 241, 12)
        c.lathe(a, -0.798, [(30.615, 0.433), (31.407, 0.433)], IRON, 12)
    # The ramp, retaining wall and finial return toward the Shed.
    g.flat(-0.471, -8.243, 0.204, 10.11, 17.319, 111)
    for s in (-1, 1):
        u = -0.47 + s * 5.109
        g.b(u, -9.09, 0.19, 0.201, 14.996, 0.532, BLUE)
        g.b(u, -9.09, 0.734, 0.062, 14.996, 0.054, BLACK)
        g.b(u, -9.09, 1.325, 0.067, 14.996, 0.071, BLACK)
        for j in range(10):
            g.b(u, -1.663 - j * 1.631, 0.634, 0.055, 0.054, 0.725, IRON)
    h = GROUND.at(58.54, -61.54, pi * 0.5, 40)
    h.b(0, 3.606, 0.173, 13.681, 7.116, 12.942, 241)
    h.b(0, -0.161, 4.142, 13.651, 0.376, 0.918, BLUE)
    h.sign("DICKIES", 0, -0.361, 4.337, 4.331, 0.527, WHITE, 0.163)
    for i in range(5):
        x = (i - 2) * 2.55
        h.b(x, -0.072, 0.22, 2.39, 0.16, 3.8, IRON)
        h.wall(x, -0.179, 0.42, 2.167, 3.12, BLUE)
        h.b(x - 0.81, -0.214, 1.219, 0.049, 0.093, 0.74, ALLOY)
        h.wall(x, -0.141, 6.126, 1.853, 3.918, 188)
        for j in range(6):
            h.wall(x - 0.947 + j * 0.374, -0.155, 6.128, 0.036, 3.921, ALLOY)
        for j in range(10):
            h.wall(x, -0.155, 6.126 + j * 0.433, 1.91, 0.052, ALLOY)
    h.b(0, 1.83, 13.123, 13.797, 4.24, 0.286, STEEL)


def swoosh(g, x, y, z, w, m):
    curve = [
        (0.025, 0.267, 0.264),
        (0.009, 0.189, 0.22),
        (0.019, 0.12, 0.194),
        (0.091, 0.055, 0.159),
        (0.169, 0.046, 0.146),
        (0.236, 0.066, 0.152),
        (0.321, 0.09, 0.168),
        (0.998, 0.33, 0.331),
    ]

    def p(a, k):
        return x + w * (a[0] - 0.5), y, z + w * (a[k] - 0.193)

    for a, b in pairwise(curve):
        g.plate(p(a, 1), p(b, 1), p(b, 2), p(a, 2), m)


def megastore():
    """The missing diagonal of the south-west corner follows way 1312905892."""
    g = GROUND.at(-74.663, -72.821, -pi / 4, 9)
    # The old section already has the inner corner bowl. Stop behind its back.
    footprint = [
        (-86.71, -52.879),
        (-86.711, -60.762),
        (-62.548, -84.94),
        (-60.309, -82.695),
        (-55.503, -87.484),
        (-41.729, -93.509),
        (-36.525, -93.535),
        (-36.512, -75.835),
        (-51.237, -72.045),
        (-57.162, -53.092),
    ]
    f = GROUND.at(0, 0, 0, 9)
    prism(f.outline(footprint), 0.155, 9.276, 241, f.k, 175)
    # White reveal and paired glass doors in the blue skin.
    g.b(0.019, 0.486, 0.18, 34.091, 1.121, 9.033, BLUE)
    g.b(-11.681, -0.274, 0.189, 9.631, 0.475, 6.918, 240)
    g.b(-11.681, -0.538, 0.196, 8.879, 0.109, 3.733, IRON)
    for j in range(6):
        x = -11.666 + 1.434 * (j - 2.5)
        g.wall(x, -0.618, 0.276, 1.341, 3.375, 191 if j in (2, 3) else 188)
        g.b(x + 0.699, -0.635, 0.264, 0.058, 0.092, 3.402, ALLOY)
        if j in (1, 2, 3, 4):
            g.b(x - 0.46, -0.756, 0.894, 0.047, 0.095, 1.064, ALLOY)
            ring_face(g, x, -0.633, 1.963, 0.168, 0.203, WHITE, 12)
    badge(g, -13.073, -0.534, 5.407, 1.031)
    swoosh(g, -10.431, -0.561, 5.245, 2.193, BLUE)
    for i in range(8):
        x = -7.086 + 2.528 * i
        g.wall(x, -0.108, 0.343, 0.029, 8.809, 215)
    for i in range(4):
        g.wall(2.961, -0.121, 1.59 + i * 2.192, 19.222, 0.032, 215)
    heraldry(g, 3.296, -0.141, 4.489, 5.05, NAVY)
    g.b(14.074, -0.117, 0.32, 5.767, 0.221, 8.254, GLASS)
    for i in range(6):
        g.b(11.317 + i * 1.131, -0.258, 0.33, 0.064, 0.119, 8.218, ALLOY)
    for j in range(2):
        g.wall(14.07, -0.316, 2.95 + 2.746 * j, 5.762, 0.072, ALLOY)
    g.b(0.036, -0.17, 9.123, 34.328, 0.635, 0.223, ALLOY)
    # Four sweeping returns of club accommodation over the shop.
    path = [
        (-86.478, -52.728),
        (-86.323, -60.734),
        (-62.268, -84.581),
        (-55.484, -86.465),
        (-41.278, -92.54),
        (-36.699, -92.66),
        (-36.687, -75.373),
        (-51.214, -71.892),
        (-57.294, -53.061),
    ]
    prism(f.outline(path), 9.283, 21.317, 197, f.k, 175)
    for p, q in pairwise(path[:6]):
        u, v = q[0] - p[0], q[1] - p[1]
        span = hypot(u, v)
        face = f.at((p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5, atan2(v, u))
        for j in range(4):
            z = 9.711 + j * 2.91
            face.b(0, -0.182, z - 0.107, span + 0.037, 0.622, 0.227, 240)
            face.wall(0, -0.024, z + 0.127, span - 0.479, 1.877, 188 if j % 2 else 191)
            face.b(0, -0.027, z + 1.787, span, 0.064, 0.071, ALLOY)
            n = max(2, round(span / 1.752))
            for t in range(n):
                x = (t + 0.5 - n / 2) * span / n
                face.wall(x, -0.106, z + 0.126, 0.09, 1.88, IRON)
                if t % 4 == 0:
                    face.wall(x + 0.248, -0.059, z + 0.219, 0.368, 1.5, 207)
        face.b(0, -0.098, 21.251, span + 0.032, 0.517, 0.366, ALLOY)
        railings(face.at(0, 0.281), span - 0.094, 21.601, 0.916)
    g.b(0, 4.656, 21.31, 23.419, 4.673, 1.779, 241)
    g.b(0, 4.697, 23.088, 23.638, 4.784, 0.187, ALLOY)
    for j in range(7):
        g.wall(0, 2.293, 21.518 + j * 0.184, 22.577, 0.069, STEEL)


def hotel_edge():
    """Ground-floor ticket hatches, the 1905 frontage and hotel thresholds."""
    g = GROUND.at(-6.271, -109.88, 0, 121)
    g.b(0, -0.337, 3.416, 17.89, 1.395, 0.854, BLUE)
    g.sign("TICKET OFFICE", 0, -1.045, 3.652, 9.061, 0.397, WHITE, 0.167)
    for i in range(7):
        x = (i - 3) * 2.381
        g.b(x, -0.223, 0.18, 2.166, 0.326, 3.202, BLUE)
        g.wall(
            x,
            -0.401,
            1.186 if i != 6 else 0.936,
            1.832,
            1.816 if i != 6 else 2.066,
            191,
        )
        g.b(x, -0.536, 1.033 if i != 6 else 0.769, 1.996, 0.401, 0.156, ALLOY)
        g.sign(str(i + 1), x, -0.433, 3.031, 0.196, 0.266, WHITE)
        g.wall(x - 0.616, -0.419, 1.59, 0.371, 0.517, 207)
        g.flat(x, -0.752, 3.401, 0.688, 0.17, 214)
    g = GROUND.at(40.769, -106.305, 0, 121)
    g.b(0, -0.391, 0.238, 18.151, 0.664, 4.031, 243)
    for j in range(5):
        x = (j - 2) * 3.498
        g.wall(x, -0.754, 0.409, 3.285, 3.494, 191)
        for i in range(3):
            g.b(x + (i - 1) * 1.074, -0.813, 0.349, 0.052, 0.071, 3.61, ALLOY)
        g.wall(x, -0.886, 2.659, 3.345, 0.071, ALLOY)
    g.b(0, -0.795, 3.563, 17.783, 0.322, 0.889, IRON)
    g.sign("1905", 0, -0.983, 3.703, 2.175, 0.604, WHITE, 0.18)
    g = GROUND.at(47.919, -135.514, -pi * 0.5, 121)
    for x in (-5.926, -2.947, 2.947, 5.926):
        g.b(x, -0.368, 0.192, 0.718, 0.641, 4.012, 196)
    g.b(0, -0.818, 3.413, 14.239, 1.871, 0.351, 173)
    for i in range(6):
        g.flat((i - 2.5) * 2.184, -1.109, 3.382, 0.777, 0.171, 214)


def approach():
    # The rounded green pavilion and corner shop retain their original
    # street walls. Dimension these facings from the packed district outlines.
    from district import data
    from stockedge import elevation

    targets = {113320177, 128651339}
    plots = {i: p[0] for i, p, *_ in data()["buildings"] if i in targets}
    assert set(plots) == targets
    for uid, ring in plots.items():
        small = uid == 113320177
        for j in range(1, 7) if small else range(6):
            f, w = elevation(ring[j], ring[j + 1], 52129)
            if small:
                f.wall(w * 0.5, -0.069, 0.132, w - 0.179, 2.945, 224)
                f.wall(w * 0.5, -0.059, 3.109, w - 0.118, 1.462, 191)
                f.wall(w * 0.5, -0.076, 3.108, 0.056, 1.555, WHITE)
                f.wall(w * 0.5, -0.136, 4.67, w + 0.021, 0.438, BLUE)
                f.b(w * 0.5, -0.074, 3, w + 0.033, 0.218, 0.096, ALLOY)
                f.b(w * 0.5, -0.067, 5.116, w + 0.049, 0.284, 0.076, ALLOY)
                if j in (1, 3, 6):
                    badge(f, w * 0.5, -0.107, 1.632, min(w * 0.313, 0.632))
            else:
                f.wall(w * 0.5, -0.062, 0.133, w + 0.011, 17.552, 197)
                f.wall(w * 0.5, -0.107, 0.172, w - 0.236, 3.57, 188)
                for h in (1.231, 2.841, 3.552):
                    f.wall(w * 0.5, -0.142, h, w - 0.146, 0.071, ALLOY)
                for i in range(3):
                    f.wall(w * (i + 0.5) / 3, -0.137, 0.18, 0.092, 3.484, IRON)
                f.b(w * 0.5, -0.156, 3.702, w + 0.067, 0.281, 0.648, BLUE)
                if j in (1, 3):
                    f.sign(
                        "CHELSEA FC",
                        w * 0.5,
                        -0.311,
                        3.863,
                        w * 0.731,
                        0.349,
                        WHITE,
                        0.147,
                    )
                f.b(w * 0.5, -0.139, 4.349, w + 0.084, 0.366, 0.167, 240)
                f.b(w * 0.5, -0.146, 17.597, w + 0.084, 0.389, 0.222, 173)
                for i in range(4):
                    z = 5.243 + i * 3.109
                    f.wall(w * 0.5, -0.109, z, w * 0.629, 1.931, 188)
                    f.wall(w * 0.5, -0.131, z, w * 0.032, 1.938, ALLOY)
                    f.wall(w * 0.5, -0.159, z + 1.371, w * 0.639, 0.062, ALLOY)
                    f.b(w * 0.5, -0.121, z - 0.069, w * 0.673, 0.291, 0.102, 240)


def gate(f, w, name):
    """Detail the existing signed approach, keeping openings and sightlines."""
    # The end markers and lanterns frame the retained opening.
    for s in (-1, 1):
        u = s * (w * 0.5 + 0.517)
        if name == "STAMFORD GATE" and s == 1:
            # The east footway curves alongside the existing gatehouse.
            # Confine the new fittings here to the lantern and the fascia.
            casting(f).lathe(u, 0, [(4.872, 0.334), (5.032, 0.093), (5.124, 0.034)], IRON, 7)
            continue
        f.b(u, -0.617, 0.235, 0.893, 0.127, 0.362, 114)
        f.b(u, -0.612, 3.564, 0.956, 0.158, 0.183, 114)
        f.wall(u, -0.604, 0.645, 0.638, 2.743, BLUE)
        badge(f, u, -0.651, 2.749, 0.306)
        f.wall(u, -0.626, 1.037, 0.353, 1.117, 240)
        for i in range(4):
            f.wall(u, -0.638, 1.213 + i * 0.217, 0.284, 0.057, BLUE)
        for side in (-1, 1):
            f.b(u + side * 0.246, -0.24, 4.061, 0.038, 0.051, 0.687, IRON)
        f.b(u, -0.286, 4.448, 0.537, 0.042, 0.058, IRON)
        c = casting(f)
        c.lathe(u, 0, [(4.872, 0.334), (5.032, 0.093), (5.124, 0.034)], IRON, 7)
        f.b(s * (w * 0.5 + 1.767), -0.692, 1.827, 0.067, 0.063, 1.129, IRON)
        f.b(s * (w * 0.5 + 1.767), -0.713, 2.041, 1.827, 0.053, 0.044, ALLOY)
        f.b(s * (w * 0.5 + 1.767), -0.813, 1.163, 1.867, 0.256, 0.077, 240)
        for j in range(4):
            f.wall(s * (w * 0.5 + 1.739), -0.659, 0.421 + 0.142 * j, 1.716, 0.071, NAVY)
        f.b(s * (w * 0.5 + 1.694), -0.973, 2.831, 2.169, 0.064, 0.036, ALLOY)
    f.b(0, -0.117, 3.961, w + 0.16, 0.151, 0.039, ALLOY)
    f.b(0, -0.115, 3.29, w + 0.286, 0.109, 0.067, ALLOY)
    for x in (-w * 0.439, w * 0.439):
        badge(f, x, -0.12, 3.66, 0.244)
    # Existing tarmac, paving and directional markings are retained.
    f.flat(0, -0.881, 0.23, w - 0.495, 0.246, 110)
    for j in range(round(w / 0.158)):
        f.flat((j - round(w / 0.158) * 0.5) * 0.158, -0.881, 0.233, 0.036, 0.203, 106)


def sash(f, x, z, w, h):
    f.wall(x, -0.027, z - 0.07, w + 0.106, h + 0.154, 114)
    f.wall(x, -0.048, z, w, h, 207)
    for j in range(5):
        f.wall(x + (j - 2) * w / 4, -0.075, z, 0.049 if j % 2 == 0 else 0.024, h, 240)
        f.wall(x, -0.081, z + h * j / 4, w, 0.057 if j % 2 == 0 else 0.025, 240)
    f.b(x, -0.156, z - 0.161, w + 0.239, 0.311, 0.118, 114)


def historic_front():
    """Fulham Road. Retain the original shells behind two fitted street faces."""
    from district import data
    from stockedge import elevation

    ids = {2136327, 113245473}
    plots = {i: p[0] for i, p, *_ in data()["buildings"] if i in ids}
    p = plots[2136327]
    base, w = elevation(p[19], p[20], 52129)
    assert 48 < w < 48.08
    g = base.at(w * 0.5, -0.135)
    g.wall(0, 0.076, 0.042, w - 0.079, 6.901, 196)
    # The return at the stadium end is oblique, following the actual flank.
    end, depth = elevation(p[20], p[21], 52129)
    assert 7.49 < depth < 7.52
    e, offset = cos(end.a - base.a) * depth, sin(end.a - base.a) * depth
    block = g.outline(
        [
            (-w * 0.5, -0.034),
            (w * 0.5, -0.034),
            (w * 0.5 + e, offset + 0.138),
            (-w * 0.5, offset + 0.138),
        ]
    )
    prism(block, 6.797, 14.349, 196, g.k, 175)
    prism(block.buffer(0.154, join_style=2), 14.36, 14.61, 114, g.k, 175)
    prism(block.buffer(-0.413, join_style=2), 14.622, 14.771, 173, g.k, 175)
    for j in range(8):
        g.b(0, -0.058, 0.113 + j * 0.422, w - 0.021, 0.236, 0.394, 114)
    for z, h in (
        (3.41, 0.227),
        (10.221, 0.237),
        (10.537, 0.313),
        (13.869, 0.224),
        (14.192, 0.243),
    ):
        g.b(0, -0.117, z, w + 0.312, 0.53, h, 198)
    for j in range(90):
        g.wall((j - 44.5) * 0.523, -0.331, 10.419, 0.142, 0.123, 114)
    for s in (-1, 1):
        for x in (6.123, 12.401, 23.64):
            g.b(s * x, -0.139, 3.33, 0.731, 0.361, 11.609, 114)
            g.b(s * x, -0.336, 3.723, 0.5, 0.061, 6.371, 198)
            for z in (3.428, 10.013, 13.748, 14.898):
                g.b(s * x, -0.259, z, 0.916, 0.743, 0.218, 198)
        for k in range(4):
            z = 0.743 + k * 3.384
            for x in (4.471, 14.033, 16.61, 19.26, 21.829):
                sash(g.at(0, -0.155), s * x, z, 1.38, 2.171)
            if k == 3:
                for x in (7.984, 10.423):
                    sash(g.at(0, -0.16), s * x, z, 1.482, 2.103)
        # The arches are recessed relief against the existing solid street wall.
        x = s * 9.203
        g.wall(x, -0.215, 0.052, 4.751, 6.97, 205)
        for j in range(16):

            def arch(t, r, y, x=x):
                return (x + r * cos(t), y, 7.012 + r * sin(t))

            a = j * pi / 16
            b = (j + 1) * pi / 16
            tri(
                g.p(x, -0.216, 7.012),
                g.p(*arch(a, 2.401, -0.216)),
                g.p(*arch(b, 2.401, -0.216)),
                205,
                g.k,
            )
            g.plate(
                arch(a, 2.334, -0.31),
                arch(a, 2.763, -0.31),
                arch(b, 2.763, -0.31),
                arch(b, 2.334, -0.31),
                114,
            )
            g.plate(
                arch(a + 0.005, 2.751, -0.329),
                arch(a + 0.005, 3.016, -0.329),
                arch(b - 0.004, 3.016, -0.329),
                arch(b - 0.004, 2.751, -0.329),
                198,
            )
        g.b(x, -0.344, 9.331, 0.527, 0.251, 0.697, 114)
        for i in (-1, 1):
            for j in range(13):
                g.b(x + i * 2.694, -0.274, 0.139 + 0.533 * j, 0.677, 0.376, 0.479, 114)
        for k in (-1, 1):
            g.b(x + k * 2.126, -0.435, 0.091, 0.341, 0.499, 6.92, 173)
            g.wall(x + k * 1.807, -0.229, 0.091, 0.253, 5.868, 241)
            g.wall(x + k * 0.874, -0.222, 2.094, 1.317, 3.971, 191)
        g.wall(x, -0.224, 6.081, 3.607, 0.162, ALLOY)
        g.wall(x, -0.227, 7.79, 1.417, 0.109, 214)
        railings(g.at(x, -0.744), 4.073, 0.113, 2.99)
        for j in range(6):
            g.b(x + (j - 2.5) * 0.79, -0.254, 3.109, 0.07, 0.068, 2.193, IRON)
    # Canted sash bay and inscribed segmental parapet on the centre axis.
    for side in (-1, 0, 1):
        face = g.at(2.188 * side, -0.717, -side * 0.498)
        d = 1.924 if side else 2.747
        face.b(0, 0.067, 0.211, d, 0.262, 13.614, 198)
        for j in range(4):
            sash(face.at(0, -0.104), 0, 0.766 + j * 3.361, d - 0.31, 2.205)
            face.b(0, -0.093, 3.273 + j * 3.403, d + 0.066, 0.391, 0.197, 114)
    g.b(0, -1.211, 13.944, 10.538, 0.393, 0.945, 114)
    g.sign("SIR OSWALD STOLL FOUNDATION", 0, -1.431, 14.212, 9.73, 0.406, IRON, 0.144)
    for j in range(20):
        a = (j - 10) * 0.53
        b = a + 0.53

        def height(x):
            return 15.861 - 0.035 * x * x

        g.plate(
            (a, -1.372, 14.878),
            (b, -1.372, 14.878),
            (b, -1.372, height(b)),
            (a, -1.372, height(a)),
            114,
        )
        g.bar((a, -1.396, height(a)), (b, -1.396, height(b)), 0.146, 198)
    ring_face(g, 0, -1.438, 15.323, 0.232, 0.344, 173, 14)
    # The mouldings turn onto the eastern flank. The tablet faces west.
    stoll_gate(g)
    side = end.at(depth * 0.5, -0.145)
    side.wall(0, -0.064, 0.25, 7.046, 14.062, 196)
    for z in (3.446, 10.243, 10.561, 13.955, 14.246):
        side.b(0, -0.142, z, 7.539, 0.404, 0.209, 114)
    for j in range(8):
        side.b(0, -0.142, 0.117 + j * 0.419, 7.049, 0.213, 0.391, 114)
    west, span = elevation(p[18], p[19], 52129)
    side = west.at(span - 3.722, -0.142)
    side.b(0, -0.222, 4.324, 4.067, 0.413, 4.841, 114)
    for i in range(3):
        side.wall((i - 1) * 1.3, -0.441, 4.576, 1.106, 4.119, 198)
        for j in range(12):
            side.wall(
                (i - 1) * 1.3,
                -0.456,
                4.996 + j * 0.277,
                0.769 + 0.112 * sin(j),
                0.034,
                173,
            )
    # End of the Hilary Close group, in the stock-brick and dormer vocabulary
    # visible in the street. Leave the mapped service access untouched.
    p = plots[113245473]
    e, w = elevation(p[-1], p[0], 52129)
    assert 10.64 < w < 10.73
    e.wall(w / 2, -0.042, 0.117, w - 0.156, 7.303, 197)
    e.b(w / 2, -0.163, 7.238, w - 0.18, 0.219, 0.238, 198)
    e.b(w / 2, -0.143, 7.451, w - 0.131, 0.262, 0.112, IRON)
    e.plate(
        (0.069, -0.235, 7.572),
        (w - 0.07, -0.235, 7.572),
        (w - 0.07, -0.059, 11.197),
        (0.069, -0.059, 11.197),
        19,
    )
    for x in (2.66, 7.693):
        sash(e.at(0, -0.047), x, 0.919, 2.449, 1.731)
        sash(e.at(0, -0.048), x, 4.484, 2.117, 1.717)
        e.b(x, -0.249, 8.069, 2.247, 0.393, 2.257, 198)
        sash(e.at(0, -0.46), x, 8.419, 1.987, 1.749)
        e.b(x, -0.288, 10.244, 2.616, 0.872, 0.104, 240)
    for x in (0.393, w - 0.373):
        e.b(x, -0.161, 0.103, 0.066, 0.077, 7.326, IRON)


def stoll_gate(g):
    # The tripartite west entrance, with lanterns over carved stone piers.
    g.flat(0, -1.328, 0.077, 47.964, 2.258, 111)
    railings(g.at(4.716, -1.879), 36.974, 0.158, 1.824)
    for x in (-13.721, -7.69, -1.432, 4.856, 11.12, 17.41, 23.21):
        g.b(x, -1.882, 0.08, 0.395, 0.412, 1.975, 114)
        g.b(x, -1.887, 2.061, 0.511, 0.532, 0.164, 198)
    p = g.at(-18.827, -1.875)
    for s in (-1, 1):
        x = s * 2.171
        p.b(x, 0, 0.071, 0.899, 0.671, 3.646, 114)
        p.b(x, -0.367, 0.531, 0.734, 0.097, 2.984, 198)
        for i in range(10):
            p.wall(x, -0.431, 1.061 + i * 0.191, 0.249 + 0.075 * cos(i), 0.029, 173)
        p.b(x, 0.018, 3.669, 1.037, 0.86, 0.152, 114)
        p.b(x, 0.014, 3.801, 1.09, 0.941, 0.107, 198)
        c = casting(p)
        c.lathe(x, 0, [(3.91, 0.214), (4.137, 0.112), (4.203, 0.224)], IRON, 8)
        c.lathe(x, 0, [(4.205, 0.179), (4.612, 0.262)], 214, 6)
        c.lathe(x, 0, [(4.624, 0.313), (4.71, 0.266), (4.913, 0.041)], IRON, 8)
        for j in range(6):
            t = j * pi / 3
            p.bar(
                (x + 0.182 * cos(t), 0.182 * sin(t), 4.206),
                (x + 0.264 * cos(t), 0.264 * sin(t), 4.611),
                0.035,
                IRON,
            )
        u = x + 1.446 * s
        railings(p.at(u, 0), 1.799, 0.091, 2.585)
        for direction in (-1, 1):
            c.lathe(
                u + direction * 0.796,
                -0.194,
                [
                    (0.09, 0.181),
                    (0.261, 0.142),
                    (2.319, 0.119),
                    (2.414, 0.176),
                    (2.488, 0.169),
                ],
                114,
                8,
            )
        p.b(u, -0.032, 2.423, 1.807, 0.453, 0.584, 114)
        p.wall(u, -0.263, 2.467, 1.749, 0.491, 198)
        # Historic England 1457123 gives different dedications on the two gates.
        texts = (
            ("IN HONOUR", "OF ALL OUR", "BRAVE MEN")
            if s < 0
            else ("THE EMPIRE S", "TRIBUTE TO", "THE VALIANT")
        )
        for row, line in enumerate(texts):
            p.sign(line, u, -0.277, 2.811 - 0.153 * row, 1.342, 0.109, IRON, 0.149)
        if s > 0:
            p.wall(u + 0.492, -0.281, 2.884, 0.012, 0.032, IRON)
        for j in range(10):
            a = j * 0.195 - 0.975
            b = a + 0.195
            p.bar(
                (u + a, -0.118, 3.263 - 0.32 * a * a),
                (u + b, -0.118, 3.263 - 0.32 * b * b),
                0.156,
                114,
            )
    railings(p, 3.592, 0.104, 2.778)
    for j in range(13):
        x = (j - 6) * 0.275
        p.b(x, -0.026, 2.718, 0.047, 0.062, 0.527 - 0.136 * abs(x), IRON)


def return_wing():
    """The short hotel return above Bovril Gate and its blue service doors."""
    rear = GROUND.at(-29.532, -104.493, 0, 9)
    for g, w in ((rear, 13.811), (GROUND.at(-36.49, -90.13, -pi * 0.5, 9), 28.706)):
        g.b(0, -0.241, 4.243, w, 0.468, 0.211, 173)
        g.b(0, -0.234, 26.367, w, 0.306, 0.279, 114)
        n = round(w / 3.49)
        for i in range(n):
            u = (i + 0.5 - n * 0.5) * w / n
            g.wall(u, -0.216, 0.397, w / n - 0.189, 3.693, 188)
            for j in range(6):
                z = 5.901 + 3.424 * j
                g.wall(u, -0.135, z - 0.213, 1.477, 2.097, 114)
                g.wall(u, -0.164, z, 1.287, 1.709, 207)
                g.wall(u, -0.174, z + 1.081, 1.291, 0.061, IRON)
                g.b(u, -0.213, z - 0.144, 1.592, 0.276, 0.153, 198)
    rear.b(0, -0.661, 3.664, 9.719, 1.413, 0.536, BLUE)
    rear.sign("SHED END", 0, -1.391, 3.792, 4.442, 0.287, WHITE, 0.162)
