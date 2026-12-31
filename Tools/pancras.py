"""Scott and Barlow at St Pancras, Cubitt and McAslan at King's Cross.

Local X follows each frontage from west to east, Y runs up the tracks.
See Tests/Pancras.md for the two plans, photo references and estimates.
"""

from math import atan2, cos, hypot, pi, sin, sqrt, tau

from bank_forms import Frame
from lettering import letters
from mesh import cap, shell, tri

EXCLUDE = {4256246, 15694166, 260720558, 429266904, 416601715, 971709486}
PAN = Frame(-2821.7, 2243.4, atan2(38, 75), key=50000)
KX = Frame(-2694.8, 2332.5, atan2(-3, 68), key=50200)
BRICK, RED, STONE, PALE, DIRT, STOCK = 174, 158, 114, 172, 138, 147
IRON, LEAD, SLATE, GOLD, BLUE, STEEL = 124, 175, 122, 119, 188, 232
GLASS, ROOM, SHOP, OPAL, LAMP, SCREEN = 121, 165, 237, 128, 123, 179


def adjacent(points):
    # Build environment still supports Python 3.9.
    return ((points[i], points[i + 1]) for i in range(len(points) - 1))


def camera(f, title, eye, look, lens):
    return title, f.p(*eye), f.p(*look), lens


CAMERAS = [
    camera(PAN, "St Pancras International", (105, -102, 52), (-10, -18, 27), 52),
    camera(PAN, "The Midland Grand", (19, -36, 8.6), (-51, -16, 22), 55),
    camera(PAN, "St Pancras clock tower", (69, -48, 46), (40, -16, 49), 61),
    camera(PAN, "Barlow train shed", (23, 29, 8.9), (-2, 2, 20), 61),
    camera(PAN, "Pancras Road", (54, 21, 2.1), (41, 68, 9), 59),
    camera(KX, "King’s Cross Square", (14, -44, 2.2), (-1, 2, 12), 61),
    camera(KX, "Western concourse", (-85, 55, 2.3), (-51, 72, 10), 60),
]


def panel(f, x, y, z, w, h, mat):
    l, r = x - w / 2, x + w / 2
    f.face((l, y, z), (r, y, z), (r, y, z + h), (l, y, z + h), mat)


def course(f, x, y, z, w, d, h, mat):
    """Return the edges of an applied course to the wall at y."""
    a, b = x - w / 2, x + w / 2
    p = [(a, z), (b, z), (b, z + h), (a, z + h)]
    panel(f, x, y - d, z, w, h, mat)
    for i, (u, v) in enumerate(p):
        s, t = p[i - 1]
        f.face((s, y, t), (u, y, v), (u, y - d, v), (s, y - d, t), mat)


def ribbon(f, a, b, width, mat):
    """Narrow visible face of a member lying in an elevation."""
    dx, dz = b[0] - a[0], b[2] - a[2]
    t = width / (2 * hypot(dx, dz))

    def p(q, s):
        return q[0] - s * t * dz, q[1], q[2] + s * t * dx

    f.face(p(a, -1), p(b, -1), p(b, 1), p(a, 1), mat)


def front(f, a, b, key=None):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return f.child(a[0], a[1], atan2(dy, dx), key=key), hypot(dx, dy)


def prism(f, pts, lo, hi, mat, lid=SLATE):
    a, b = [[f.p(x, y, z) for x, y in pts] for z in (lo, hi)]
    shell(a, b, mat, f.key)
    cap([b], lid, f.key)
    if lo > 0.18:
        cap([a], DIRT, f.key)


def disk(f, x, y, z, r, mat, n=12):
    f.child(x, y, pi / 2).disk(0, 0, z, r, mat, n)


def dial(f, z, r, dent=False):
    for i, (scale, mat) in enumerate([(1.15, DIRT), (1.1, GOLD), (1.05, IRON), (1, OPAL)]):
        disk(f, 0, -0.12 - i * 0.045, z, r * scale, mat, 40)

    def polar(a, t, u, y):
        return r * (sin(a) * t + cos(a) * u), y, z + r * (cos(a) * t - sin(a) * u)

    for i in range(60):
        a = i * tau / 60
        if i % 5:
            ribbon(f, polar(a, 0.9, 0, -0.29), polar(a, 0.98, 0, -0.29), 0.017 * r, IRON)
            continue
        text = ("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")[i // 5]
        if dent:
            f.face(
                *(polar(a, t, u, -0.29) for t, u in [(0.59, 0), (0.8, -0.075), (0.979, 0), (0.8, 0.075)]),
                IRON,
            )
        for j, ch in enumerate(text):
            u = 0.062 * (j - (len(text) - 1) * 0.5)
            for s in [0] if ch == "I" else [-1, 1]:
                ribbon(
                    f,
                    polar(a, 0.88, u + 0.028 * s, -0.31),
                    polar(a, 0.694, u - (0.028 * s if ch == "X" else 0), -0.31),
                    0.016 * r,
                    GOLD if dent else IRON,
                )
    if dent:
        letters(f.child(0, 0, pi / 2), "DENT", -0.342, 0, z + 0.26 * r, 0.64 * r, 0.106 * r, IRON)
    for a, t in [(-0.967, 0.57), (1.047, 0.85)]:
        p = [polar(a, v, u, -0.38) for v, u in [(-0.12, 0), (0.42, -0.046), (t, 0), (0.42, 0.046)]]
        f.face(*p, GOLD if dent else IRON)
    disk(f, 0, -0.42, z, r * 0.06, GOLD)


def head(x, z, r, rise, pointed, n):
    # Equal-angle steps on two circular arcs, or a single round arch.
    for j in range(2 * n + 1):
        a = (pi / 3 if pointed else pi / 2) * (1 - abs(j - n) / n)
        q = 2 * cos(a) - 1 if pointed else cos(a)
        yield x + (r * q if j < n else -r * q), z + rise * sin(a) / (sqrt(0.75) if pointed else 1)


def band(f, x, y, spring, r, rise, width, d, mat=STONE, pointed=True, n=4, striped=False):
    inner = list(head(x, spring, r, rise, pointed, n))
    outer = list(head(x, spring, r + width, rise + width, pointed, n))
    for j, ((u, v), (s, t)) in enumerate(adjacent(inner)):
        i, k = outer[j], outer[j + 1]
        m = RED if striped and j % 2 else mat
        f.face((u, y - d, v), (s, y - d, t), (k[0], y - d, k[1]), (i[0], y - d, i[1]), m)
        if d:
            f.face((u, y - d, v), (s, y - d, t), (s, y, t), (u, y, v), DIRT)
            f.face((i[0], y, i[1]), (k[0], y, k[1]), (k[0], y - d, k[1]), (i[0], y - d, i[1]), m)
    return inner


def window(f, x, z, r, h, rise, typ=1, glass=ROOM, y=0, trim=STONE):
    """Ground-floor round heads, paired traceried lights and cusped top lights."""
    spring = z + h
    ornate = typ in (0, 1)
    t = min(0.19, 0.16 * r)
    edge = band(
        f,
        x,
        y - 0.066 if typ == 3 and f.key == 50282 else y,
        spring,
        r,
        rise,
        t,
        0.22 if ornate else 0 if typ == 3 and f.key == 50282 else 0.13,
        trim,
        typ != 0,
        4 if ornate else 3,
        ornate,
    )
    panel(f, x, y - 0.035, z, 2 * r, h, glass)
    for a, b in adjacent(edge):
        tri(f.p(x, y - 0.035, spring), f.p(a[0], y - 0.035, a[1]), f.p(b[0], y - 0.035, b[1]), glass, f.key)
    if typ == 3:
        panel(f, x, y - 0.07, z, 0.08, h + 0.51 * rise, IRON)
        return
    for s in (-1, 1):
        course(f, x + s * (r + t * 0.5), y, z, t, 0.19, h, trim if typ else RED)
        if ornate:
            course(f, x + s * (r + t * 0.5), y, spring - 0.13, t + 0.16, 0.255, 0.16, trim)
    course(f, x, y, z - 0.15, 2 * (r + t + 0.14), 0.32, 0.17, trim)
    panel(f, x, y - 0.073, z + h * 0.67, 2 * r, 0.067, IRON)
    if typ == 1:
        course(f, x, y - 0.047, z, 0.146, 0.156, h, PALE)
        for s in (-1, 1):
            band(f, x + s * r * 0.5, y - 0.119, spring - 0.28, r * 0.45, rise * 0.44, 0.09, 0, trim, True, 3)
        disk(f, x, y - 0.114, spring + 0.48 * rise, 0.266 * r, STONE)
        disk(f, x, y - 0.138, spring + 0.48 * rise, 0.176 * r, GLASS)
    else:
        panel(f, x, y - 0.093, z, 0.088, h, IRON)


def stack(f, x, y, z):
    f.block(x, y, z, 0.99, 1.63, 5.1, BRICK)
    for h, w, m in [(4.3, 1.22, RED), (4.78, 1.27, DIRT)]:
        f.block(x, y, z + h, w, 1.93, 0.21, m)
    for q in [-0.48, 0, 0.48]:
        f.lathe(x, y + q, [(z + 5, 0.223), (z + 5.68, 0.17)], RED, 5)


def dormer(f, x, y, z, scale=1):
    g = f.child(x, y, z=z)
    s = scale
    g.block(0, 1.45 * s, 0, 1.61 * s, 2.91 * s, 1.67 * s, SLATE)
    g.child(0, -0.06, pi / 2).gable(0, 0, 1.66 * s, 0.963 * s, 1.2 * s, 3.4 * s, SLATE)
    for q in [-1, 1]:
        g.rail((0, -0.11, 2.9 * s), (q * 0.99 * s, -0.11, 1.64 * s), 0.119 * s, STEEL)
    panel(g, 0, -0.09, 0.09 * s, 1.12 * s, 1.39 * s, ROOM)
    panel(g, 0, -0.132, 0.09 * s, 0.104 * s, 1.43 * s, STEEL)
    band(g, 0, -0.115, 1.43 * s, 0.56 * s, 0.55 * s, 0.14 * s, 0, STEEL, False, 3)


def gable(f, x, y, z, r, rise):
    g = f.child(x, y, z=z)
    for i in range(5):
        w = r * (1 - i * 0.185)
        g.block(0, 2.6, i * rise * 0.2, w * 2, 5.3, rise * 0.201, BRICK)
        for s in (-1, 1):
            g.block(s * w, 0.01, i * rise * 0.2, 0.2, 0.37, 0.21 * rise, STONE)
            g.block(s * (w - 0.09 * r), 0.01, (i + 1) * rise * 0.2, 0.215 * r, 0.37, 0.13, PALE)
    window(g, 0, 0.2, 0.445 * r, rise * 0.27, rise * 0.22, y=-0.055)
    g.rail((0, 0, rise), (0, 0, rise + 1.97), 0.105, IRON)
    g.rail((-0.52, 0, rise + 1.25), (0.52, 0, rise + 1.25), 0.11, GOLD)


def ridge(f, w, depth, z, rise=7.6):
    for side in [0, depth]:
        f.face((0, side, z), (w, side, z), (w, depth * 0.5, z + rise), (0, depth * 0.5, z + rise), SLATE)
    for side in [0, w]:
        tri(f.p(side, 0, z), f.p(side, depth, z), f.p(side, depth * 0.5, z + rise), BRICK, f.key)
    f.block(w * 0.5, depth * 0.5, z + rise, w, 0.265, 0.26, LEAD)


def hotel_row(f, a, b, count, key, depth=17, main=True, stepped=()):
    g, w = front(f, a, b, key)
    g.block(w / 2, depth / 2, 0.12, w, depth, 26.85, BRICK)
    ridge(g, w, depth, 26.95)
    for z, d, h, m in [
        (0.18, 0.34, 0.7, DIRT),
        (5.65, 0.27, 0.43, STONE),
        (9.13, 0.17, 0.15, STONE),
        (11.1, 0.72, 0.38, STONE),
        (14.6, 0.19, 0.18, STONE),
        (16.95, 0.23, 0.2, STONE),
        (21.94, 0.22, 0.22, STONE),
        (25.57, 0.36, 0.25, DIRT),
        (26.2, 0.57, 0.31, STONE),
        (27.34, 0.42, 0.201, PALE),
    ]:
        course(g, w / 2, 0, z, w, d, h, m)
    g.block(w / 2, -0.12, 26.42, w, 0.29, 0.92, RED)
    pitch = w / count
    for i in range(count):
        x = (i + 0.5) * pitch
        u = g.child(x, 0, key=key + i)
        r = min(pitch * 0.365, 1.32)
        if not main:
            window(u, 0, 1.13, r, 2.32, 1.12, 0, SHOP)
        window(u, 0, 6.43, r, 2.7, 1.34, 0, SHOP)
        window(u, 0, 11.65, r, 2.97, 1.71)
        window(u, 0, 17.5, 0.87 * r, 2.41, 1.23, 2)
        for j in (-1, 0, 1):
            window(u, j * pitch * 0.256, 22.48, 0.108 * pitch, 1.825, 0.56, 3)
        course(u, 0, 0, 17.12, 2.26 * r, 0.61, 0.24, STONE)
        for z, width, d in [(11.49, pitch, 0.74), (17.34, 2.16 * r, 0.58)]:
            panel(u, 0, -d, z + 0.78, width, 0.085, IRON)
            panel(u, 0, -d, z + 0.14, width, 0.065, IRON)
            for k in range(7 if width == pitch else 8):
                panel(u, (k / 7 - 0.5) * width, -d - 0.02, z, 0.046, 0.83, IRON)
        for j in range(4):
            course(u, (j - 1.5) * pitch * 0.25, 0, 25.68, 0.29, 0.51, 0.526, STONE)
        if i in stepped:
            gable(u, 0, -0.69, 26.5, pitch * 1.33, 8.8)
        elif not any(abs(i - j) == 1 for j in stepped):
            dormer(u, 0, 0.51, 27.23)
            dormer(u, 0, 4.2, 30.53, 0.76)
        if i % 3 == 0:
            stack(u, 0, depth * 0.41, 32.1)
            u.block(-pitch * 0.47, -0.28, 5.1, 0.109, 0.109, 20.46, 180)


def turret(f, x, y, z, h, r, slate):
    f.lathe(
        x,
        y,
        [(z, r * 0.37), (z + 0.11 * h, r), (z + 0.53 * h, r), (z + 0.55 * h, r * 1.16)],
        BRICK,
        8,
        pi / 8,
    )
    for k in (0.12, 0.355, 0.52):
        f.lathe(x, y, [(z + k * h, 1.09 * r), (z + k * h + 0.235, 1.12 * r)], STONE, 8, pi / 8)
    f.lathe(x, y, [(z + 0.555 * h, r * 1.16), (z + 0.94 * h, 0.07 * r)], slate, 8, pi / 8)
    for k in range(8):
        a = k * pi / 4
        g = f.child(x, y, a)
        panel(g, 0, -0.946 * r, z + 0.38 * h, r * 0.36, 0.113 * h, IRON)
        g.rail((0, -1.11 * r, z + 0.55 * h), (0, -0.05 * r, z + 0.935 * h), 0.074, PALE)
    f.block(x, y, z + 0.929 * h, 0.093, 0.093, h * 0.071, GOLD)


def clock_tower():
    g = PAN.child(39.8, -15.85, key=50071)
    g.block(0, 0, 0.14, 11.94, 11.94, 47.61, BRICK)
    for z, d, h, m in [
        (5.68, 12.3, 0.46, DIRT),
        (11.18, 12.8, 0.36, STONE),
        (17.03, 12.31, 0.22, STONE),
        (22.1, 12.16, 0.22, STONE),
        (28.1, 12.35, 0.32, STONE),
        (29.11, 12.89, 0.35, PALE),
        (36.27, 12.31, 0.18, STONE),
        (40.39, 12.33, 0.26, DIRT),
        (41.4, 12.98, 0.47, STONE),
    ]:
        g.block(0, 0, z, d, d, h, m)
    for j in range(4):
        u = g.child(0, 0, j * pi / 2).child(0, -5.97)
        for s in [-1, 1]:
            if j in (0, 1):
                window(u, s * 2.53, 0.49, 1.85, 2.73, 1.47, 0, SHOP)
                window(u, s * 1.5, 6.51, 1.11, 2.43, 1.5, 0)
                window(u, s * 1.5, 11.71, 1.23, 3, 1.87)
                window(u, s * 1.5, 17.66, 1.09, 2.5, 1.12, 2)
                window(u, s * 1.47, 23, 1.2, 3, 1.34)
            window(u, s * 1.68, 29.62, 1.39, 6.68, 2.23, 1, SCREEN)
            course(u, s * 4.78, 0, 29.36, 0.24, 0.164, 7.1, STONE)
        for i in range(-6, 7):
            course(u, i * 0.86, 0, 40.49, 0.39, 0.558, 0.91, STONE)
        u.child(0, -0.014, pi / 2).gable(0, 0, 47.66, 5.97, 6.99, 4.35, BRICK)
        for s in [-1, 1]:
            u.rail((s * 5.81, -0.14, 47.76), (0, -0.14, 54.82), 0.265, STONE)
        disk(u, 0, -0.07, 50.28, 0.71, STONE)
        disk(u, 0, -0.09, 50.28, 0.49, SCREEN)
        dial(u, 45.77, 2.59)
        turret(u, -5.54, 0.43, 39.98, 15.73, 1.09, STONE)
    # A projecting, canted oriel on the Euston Road face.
    g.lathe(0, -5.54, [(10.1, 1.06), (11.26, 2.55), (22.08, 2.55)], RED, 8, pi / 8)
    for j in [-1, 0, 1]:
        u = g.child(0, -5.54, j * pi / 4).child(0, -2.37)
        for z in (11.72, 17.54):
            window(u, 0, z, 0.791, 2.68, 1.2)
    g.lathe(0, -5.54, [(21.82, 2.87), (23.76, 0.51)], STONE, 8, pi / 8)
    for z, z1, a, b, m in [
        (47.67, 58.4, 8.19, 3.53, SLATE),
        (58.37, 60.6, 3.7, 3.6, IRON),
        (60.55, 69.93, 3.82, 0.186, STEEL),
    ]:
        g.lathe(0, 0, [(z, a), (z1, b)], m, 4, pi / 4)
        for k in range(4):
            t = pi / 4 + k * pi / 2
            g.rail((a * cos(t), a * sin(t), z), (b * cos(t), b * sin(t), z1), 0.165, PALE)
    for k in range(4):
        u = g.child(0, 0, k * pi / 2)
        for x in [-1.9, -0.64, 0.64, 1.9]:
            u.block(x, -2.61, 58.31, 0.38, 0.49, 2.54, STONE)
        turret(u, -2.49, -2.49, 58.11, 4.67, 0.36, LEAD)
    g.block(0, 0, 69.58, 0.164, 0.164, 2.72, GOLD)
    g.block(0, 0, 71.1, 1.94, 0.136, 0.12, GOLD)


def gate(f, width, high):
    """Three open tunnels through the wall, with a recessed cast-iron bridge."""
    d = 13
    f.block(0, d / 2, 18.21, width, d, high - 18.21, BRICK)
    x0 = -width * 0.5
    for x, r, spring, rise in [(-5.29, 1.06, 9.55, 1.51), (0, 3.42, 12.38, 4.32), (5.29, 1.06, 9.55, 1.51)]:
        edge = band(f, x, 0, spring, r, rise, 0.348, 0.31, PALE, True, 8, True)
        for a, b in adjacent(edge):
            for y in (0, d):
                f.face((a[0], y, a[1]), (b[0], y, b[1]), (b[0], y, 18.21), (a[0], y, 18.21), BRICK)
            f.face((a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], d, b[1]), (a[0], d, a[1]), DIRT)
        f.block((x - r + x0) / 2, d / 2, 0.149, x - r - x0, d, 18.061, BRICK)
        x0 = x + r
        for s in (-1, 1):
            course(f, x + s * (r + 0.18), 0, 6, 0.36, 0.26, spring - 6, DIRT)
            course(f, x + s * (r + 0.18), 0, spring - 0.2, 0.57, 0.38, 0.27, STONE)
        f.block(x, d * 0.67, spring - 0.527, 2 * r, 0.92, 0.16, LAMP)
    f.block((x0 + width / 2) / 2, d / 2, 0.149, width / 2 - x0, d, 18.061, BRICK)
    f.block(0, 3.8, 11.49, 7.44, 2.6, 0.58, IRON)
    letters(f.child(0, 0, pi / 2), "ST PANCRAS", 2.47, 0, 11.54, 5.3, 0.41, OPAL)
    for i in range(-4, 5):
        window(f, i * 0.679, 12.13, 0.263, 0.84, 0.42, 3, SCREEN, 2.77)
    panel(f, 0, d - 0.09, 6.01, width, 12.21, SHOP)
    for j in range(-5, 6):
        course(f, j * 1.28, d - 0.09, 6.03, 0.089, 0.18, 11.95, IRON)
    for s in [-1, 1]:
        f.block(s * 2.85, 4.7, 6.04, 0.19, 0.19, 5.49, STEEL)
        f.block(s * 2.85, 3.12, 10.6, 0.31, 1.66, 0.15, OPAL)
    for z in (18.23, 23.95, 26.91):
        course(f, 0, 0, z, width, 0.48, 0.37, STONE)
    for x in (-3.04, 0, 3.04):
        window(f, x, 18.93, 1.211, 2.79, 1.65)
        window(f, x, 24.49, 0.898, 1.12, 0.78, 2)
        if high > 30:
            window(f, x, 28.54, 1.289, 4.08, 1.67)
    if high > 30:
        for z in (27.89, 34.84, 35.96):
            course(f, 0, 0, z, width, 0.59, 0.31, STONE)
        for s in [-1, 1]:
            for y in [1.01, d - 1]:
                turret(f, s * (width / 2 - 0.59), y, 26.68, 20.17, 0.99, SLATE)
        f.lathe(0, d / 2, [(high, 9.19), (high + 5.48, 4.91), (high + 6.81, 2.61)], SLATE, 4, pi / 4)
        for x in (-3.67, 0, 3.67):
            dormer(f, x, 1.51, high + 0.53)
    else:
        ridge(f.child(-width / 2, 0), width, d, high)
        for i in range(-2, 3):
            dormer(f, i * 2.78, 0.49, 27.6)


def terrace():
    f = PAN.child(0, 0, key=50110)
    a, b = (-86.4, -51.2), (27.4, -39.91)
    prism(f, [a, b, (27.4, -20), (-54, -13), (-75, -12), (-88, -33)], 0.12, 6.04, BRICK, 234)
    g, w = front(f, a, b)
    # The forecourt is raised above the pavement, with a separate approach ramp.
    for x in [w * (j + 0.5) / 14 for j in range(14)]:
        window(g, x, 0.284, 2.69, 2.41, 1.81, 0, SHOP)
        for s in (-1, 1):
            course(g, x + s * 2.75, 0, 0.28, 0.39, 0.39, 2.45, DIRT)
        panel(g, x, -0.137, 2.58, 5.39, 0.125, IRON)
    for k in [g, f.child(*b, pi / 2)]:
        length = w if k is g else 18.39
        k.block(length / 2, 0, 5.63, length, 0.66, 0.47, STONE)
        k.block(length / 2, 0, 6.06, length, 0.148, 0.98, 181)
        k.block(length / 2, 0, 7, length, 0.24, 0.123, DIRT)
        for i in range(1, round(length / 8) + 1):
            k.block(i * 7.85, -0.05, 6.06, 0.39, 0.49, 1.16, STONE)
    for x in [-81.1, -66, -46, -29, -10, 9, 23]:
        y = -39 + 0.083 * x
        f.lathe(x, y, [(6.06, 0.24), (6.79, 0.16), (10.61, 0.066)], IRON, 7)
        f.lathe(x, y, [(10.59, 0.13), (11.34, 0.31)], LAMP, 6)
        f.lathe(x, y, [(11.34, 0.39), (11.63, 0.038)], IRON, 6)
    # Retain an unobstructed southern kerb and a flight up onto the apron.
    for i in range(6):
        g.block(13.9 + i * 7.39, 8, 6.058, 6.76, 1.25, 0.155, STONE)
        g.block(13.9 + i * 7.39, 8, 6.205, 6.56, 0.99, 0.096, DIRT)
    for j in range(33):
        f.block(-82.65, -54.73 + j * 0.29, 0.14, 6.73, 0.3, 0.1787 * (j + 1), DIRT)


def hotel():
    terrace()
    f = PAN
    hotel_row(f, (-87.4, -44.6), (-87.8, -31.4), 3, 50001, 15)
    hotel_row(f, (-87.8, -31.4), (-81.5, -20.6), 3, 50004, 15)
    hotel_row(f, (-81.5, -20.6), (-74.9, -14.3), 2, 50007, 15)
    hotel_row(f, (-74.9, -14.3), (-65.8, -14.3), 2, 50009, 15)
    gate(f.child(-58.6, -15.73, key=50012), 14.42, 36.21)
    hotel_row(f, (-51.4, -15.54), (-20.8, -20.6), 8, 50013, stepped=(3,))
    hotel_row(f, (-20.8, -20.6), (-5.4, -20.76), 4, 50022)
    gate(f.child(1.8, -21.13, key=50026), 14.42, 27.21)
    hotel_row(f, (9, -20.93), (34, -21.35), 7, 50027, stepped=(3,))
    hotel_row(f, (41.7, -9.88), (41.7, 6.44), 5, 50035, 12, False)
    turret(f, 41.12, 5.74, 22.96, 15.27, 1.13, SLATE)
    hotel_row(f, (-107.1, -46.1), (-87.4, -44.6), 5, 50041, 13, False, (2,))
    hotel_row(f, (-87.2, 31), (-108, -34), 16, 50048, 15, False, (6, 12))
    for x in [-104.2, -89.8]:
        turret(f, x, -45.48, 19.44, 22.51, 1.13, SLATE)
    u = f.child(-96.73, -51.07, 0.078, key=50067)
    u.block(0, 2.84, 5.97, 13.57, 5.8, 1.12, BRICK)
    for i in [-1, 0, 1]:
        band(u, 4.33 * i, 0, 4.05, 1.91, 2.21, 0.42, 0.33, STONE, True, 6, True)
        window(u, i * 4.35, 7.18, 1.34, 2.15, 1.77, y=4.87)
    for x in [-6.5, -2.17, 2.17, 6.5]:
        u.lathe(x, 0.06, [(0.14, 0.44), (0.83, 0.34), (3.87, 0.28), (4.16, 0.46)], STONE, 8)
    # Rear spine of the Chambers with lean-to roofs facing the trains.
    prism(
        f,
        [
            (-92.6, -33),
            (-82.2, -8),
            (-60, -2),
            (-20, -5),
            (35, -6),
            (35, 2),
            (-39, 3),
            (-39, 66),
            (-76, 70),
            (-86, 35),
            (-77, 28),
        ],
        0.14,
        21.33,
        BRICK,
    )
    for a, b, n in [((-76, 70), (-86, 35), 10), ((-39, 3), (-39, 66), 18), ((35, 2), (-39, 3), 18)]:
        g, w = front(f, a, b, 50069)
        for i in range(n):
            for z in [6.71, 11.65, 16.57]:
                window(g, w * (i + 0.5) / n, z, 1.07, 2.38, 1.31, 3)
        course(g, w / 2, 0, 21.08, w, 0.59, 0.35, STONE)
    clock_tower()


def trains(f, x, y, z, cars, color):
    """Short sample sets. The rounded nose rises to the windscreen."""
    u = f.child(x, y, z=z)
    rows = []
    for depth, w, h in [(0, 0.79, 1.73), (0.82, 1.23, 2.09), (2.46, 1.41, 3.29), (4.94, 1.46, 3.84)]:
        rows.append(
            [
                u.p(a * w, depth, b * h)
                for a, b in [
                    (-0.85, 0.12),
                    (-1, 0.58),
                    (-0.83, 0.89),
                    (-0.56, 1),
                    (0.56, 1),
                    (0.83, 0.89),
                    (1, 0.58),
                    (0.85, 0.12),
                ]
            ]
        )
    for a, b, m in zip(rows, rows[1:], [156, 156, color]):
        shell(a, b, m, u.key)
    for i in range(1, 7):
        tri(rows[0][0], rows[0][i], rows[0][i + 1], 156, u.key)
    u.face((-1.07, 0.774, 1.91), (1.07, 0.774, 1.91), (0.87, 2.46, 3.33), (-0.87, 2.46, 3.33), IRON)
    for s in (-1, 1):
        disk(u, s * 0.55, -0.034, 1.08, 0.12, LAMP, 8)
    for j in range(cars):
        g = u.child(0, 4.94 + j * 23.2)
        g.block(0, 11.42, 0.34, 2.89, 22.92, 3.15, color)
        g.block(0, 11.42, 3.48, 2.47, 22.84, 0.35, LEAD)
        for s in (-1, 1):
            side = g.child(s * 1.45, 11.42, s * pi / 2)
            panel(side, 0, 0, 1.5, 22.9, 1.24, IRON)
            panel(side, 0, -0.014, 1.34, 22.9, 0.127, 156)
            for i in range(-5, 6):
                panel(side, i * 1.83, -0.024, 1.71, 1.59, 0.83, SHOP)
            for i in [-1, 1]:
                panel(side, i * 10.51, -0.026, 0.66, 0.98, 2.34, BLUE)
                panel(side, i * 10.51, -0.046, 1.71, 0.64, 1.04, GLASS)


def barlow():
    f = PAN.child(0, 0, key=50121)
    # The through roads at y=349 and 435–445 run below the new deck.
    prism(f, [(-39.4, 2.22), (40, 2.22), (40, 213), (-39.4, 213)], 0.14, 5.91, BRICK, DIRT)
    f.block(0, 18.1, 5.91, 79, 32, 1.04, 171)
    f.block(-23, 123.1, 5.91, 32, 179, 1.02, 171)
    f.block(37.3, 123.1, 5.91, 4.8, 179, 1.02, 171)
    for x, w in [(0.05, 6.88), (15, 7.47), (32.3, 5.6)]:
        f.block(x, 123.2, 5.91, w, 179, 1.04, 172)
        for s in [-1, 1]:
            f.block(x + s * (w * 0.5 - 0.47), 123.2, 6.959, 0.164, 179, 0.022, 156)
        f.block(x, 123.2, 12.04, w + 0.76, 178, 0.36, LEAD)
        for j in range(12):
            y = 39 + j * 14.5
            f.block(x, y, 6.9, 0.26, 0.26, 5.21, STEEL)
            for s in [-1, 1]:
                f.block(x + s * w * 0.46, y, 11.97, 0.153, 12.76, 0.1, OPAL)
                f.rail((x, y, 10.3), (x + s * w * 0.44, y, 12.07), 0.17, STEEL)
    for x in [-5.46, 6.01, 9.05, 21.01, 24.02, 27.15]:
        for s in [-1, 1]:
            f.block(x + s * 0.72, 123.1, 5.91, 0.117, 179, 0.18, STEEL)
        f.block(x, 34.84, 5.96, 2.47, 0.55, 0.84, IRON)
    for x, y in [(-5.46, 39), (9.05, 52), (24.02, 38)]:
        trains(f, x, y, 6.06, 7, 133)
    # Lattice ribs, top chords and running purlins. Both sides rise to a point.
    for s in [-1, 1]:

        def vault(i, y, offset=0, s=s):
            a = i / 16 * 1.361
            return (
                1.8 + s * (37.64 - offset) * cos(a) / (1 + 0.272 * i / 16) - s * 6.16 * i / 16,
                y,
                7.03 + (30.86 - offset) * sin(a),
            )

        for i in range(16):
            a, b = vault(i, 2), vault(i + 1, 2)
            c, d = vault(i, 212.9), vault(i + 1, 212.9)
            f.face(a, b, d, c, 230 if i >= 7 else SLATE)
            f.rail(a, c, 0.167, STEEL)
            for j in range(26):
                y = 2 + j * 8.43
                # A continuous member with crossed diagonal ties, seen above and below.
                u, v = vault(i, y, 0.31), vault(i + 1, y, 0.31)
                m, n = vault(i, y, 1.58), vault(i + 1, y, 1.58)
                f.face(u, v, (v[0], y + 0.27, v[2]), (u[0], y + 0.27, u[2]), BLUE)
                f.face(m, n, (n[0], y + 0.28, n[2]), (m[0], y + 0.28, m[2]), STEEL)
                for p, q, w in [(u, v, 0.35), (m, n, 0.31), (u, n, 0.104), (v, m, 0.104), (m, u, 0.128)]:
                    ribbon(f, p, q, w, BLUE)
                if j % 2 == 0:
                    ribbon(f, (a[0], y, a[2] + 0.12), (b[0], y, b[2] + 0.12), 0.33, STEEL)
            for y in (2.01, 212.88):
                p, q = vault(i, y), vault(i + 1, y)
                if q[2] <= 12.64:
                    continue
                f.face(p, q, (q[0], y, 10.67), (p[0], y, 10.67), 230)
                f.rail((q[0], y - 0.105, 10.67), q, 0.227, BLUE)
        for y in [2.01, 212.88]:
            for z in [11.59, 17.56, 23.39, 29.27]:
                t = min(range(17), key=lambda i: abs(vault(i, y)[2] - z))
                f.block((vault(t, y)[0] + 1.8) / 2, y, z, abs(vault(t, y)[0] - 1.8), 0.42, 0.24, BLUE)
    f.block(1.8, 107.41, 36.245, 0.97, 211.11, 1.16, STEEL)
    for x in [-38.36, 39.49]:
        f.block(x, 107.23, 6.21, 0.92, 210.67, 5.35, BRICK)
    # End screen and Dent clock seen from the buffer stops.
    g = f.child(1.8, 3.77, pi)
    g.block(0, 0.34, 6.91, 75.52, 0.68, 12.27, BRICK)
    for i in range(-8, 9):
        for z in [7.22, 13.22]:
            window(g, i * 4.06, z, 1.43, 2.91, 1.87, 1 if z > 9 else 0, SHOP)
    for h in [12.21, 18.74, 19.33]:
        course(g, 0, 0, h, 75.51, 0.6, 0.348, STONE)
    for i in range(-7, 8):
        g.block(i * 3.64, 0, 19.17, 0.18, 0.21, 6.73, BLUE)
    g.block(0, 0, 25.65, 69, 0.33, 0.39, BLUE)
    dial(g.child(0, -0.25), 25.74, 2.575, True)
    # Open second deck under the pale contemporary extension.
    t = PAN.child(0, 0, key=50122)
    prism(t, [(-43.4, 212), (62.48, 212), (68.9, 446.44), (-40.3, 447)], 5.37, 6.91, STEEL, DIRT)
    for i in range(14):
        y = 216 + i * 17.34
        t.block(11, y, 18.79, 106, 0.59, 0.68, STEEL)
        for x in [-39.8, -18.4, 2.8, 24, 45.2, 61.9]:
            t.block(x, y, 6.91, 0.413, 0.59, 11.96, STEEL)
            if y < 338 or 358 < y < 426:
                t.block(x, y, 0.12, 0.89, 1.05, 5.26, DIRT)
            for s in (-1, 1):
                t.rail((x, y, 15), (x + s * 2.3, y, 18.86), 0.28, STEEL)
    for i in range(10):
        x = -42.4 + i * 10.61
        t.face(
            (x, 212, 19.33),
            (x + 10.61, 212, 19.33),
            (x + 10.61, 446.36, 19.33),
            (x, 446.36, 19.33),
            230 if i % 2 else STEEL,
        )
        t.block(x, 329.3, 19.27, 0.52, 234.2, 0.39, LEAD)
        t.block(x + 4.16, 329.3, 6.94, 5.12, 234.2, 0.66, STONE)
        for s in (-1, 1):
            t.block(x + 8.44 + s * 0.72, 329.22, 6.936, 0.13, 234.2, 0.18, STEEL)
    for y in [216 + i * 5.78 for i in range(40)]:
        t.block(10.6, y, 19.36, 106.13, 0.25, 0.19, STEEL)
    for x in [-42.25, 63.57]:
        t.block(x, 329.2, 6.96, 0.31, 232.66, 11.85, GLASS)
        g = t.child(x, 329.2, pi / 2 if x > 0 else -pi / 2)
        for i in range(-22, 23):
            course(g, i * 5.14, -0.14, 6.73, 0.163, 0.34, 12.21, STEEL)
        for z in [7.34, 12.26, 15.67, 18.19]:
            course(g, 0, -0.13, z, 232.64, 0.33, 0.32, STEEL)
        for lo, hi in [(212, 341), (357, 428)]:
            t.block(x + (1 if x < 0 else -1), (lo + hi) / 2, 0.14, 1.9, hi - lo, 5.4, SHOP)


def side_ranges():
    f = PAN.child(0, 0, key=50130)
    for a, b, n in [
        ((41.7, 6.44), (45.1, 102.5), 21),
        ((45.1, 102.5), (45.9, 215.3), 24),
        ((-49.6, 210.2), (-65.5, 102.1), 21),
        ((-56.2, 101.6), (-56, 69.7), 7),
    ]:
        g, w = front(f, a, b)
        depth = 5.49 if a[0] > 0 else 12
        g.block(w / 2, depth / 2, 0.147, w, depth, 11.56, BRICK)
        g.face((0, 0, 11.69), (w, 0, 11.69), (w, depth, 15.1), (0, depth, 15.1), SLATE)
        for x in [0, w]:
            tri(g.p(x, 0, 11.69), g.p(x, depth, 11.69), g.p(x, depth, 15.1), BRICK, g.key)
        for z in [0.45, 3.69, 6.17, 9.31, 11.6]:
            course(g, w / 2, 0, z, w, 0.32, 0.208, STONE)
        for j in range(n):
            u = g.child(w * (j + 0.5) / n, 0, key=50130 + j)
            window(u, 0, 0.42, 1.69, 3.26, 1.63, 2, SHOP)
            window(u, 0, 6.72, 1.32, 2.58, 1.61, 2)
            u.block(0, -0.149, 0.38, 0.096, 0.097, 3.38, IRON)
            course(u, -w / (2 * n), 0, 0.23, 0.47, 0.29, 11.18, BRICK)
            if j % 2 == 0:
                stack(u, 0, depth * 0.82, 12.5)
    prism(
        f,
        [(-66, 69.55), (-39, 64), (-37, 212), (-49.3, 210.2), (-63.7, 105), (-56, 102), (-56, 69.5)],
        0.18,
        11.41,
        BRICK,
    )
    for y in range(76, 212, 7):
        f.block(-43.78, y, 11.42, 5.79, 4.56, 1.05, LEAD)
        f.block(-43.78, y, 12.47, 4.02, 3.33, 0.15, 230)


def fan():
    # The western concourse sits against the old range. The shop glazing
    # follows the inner radius, leaving a covered walk about eight metres deep.
    g = KX.child(-49.9, 72, key=50230)
    count = 32

    def at(j, r, z):
        a = pi * j / count
        edge = 1 - 0.116 * min(1, max(0, (1.26 - a) * 2))
        return -r * sin(a) * edge, -r * cos(a) * edge, z

    levels = [
        (3.4, 0.21),
        (3.91, 4.85),
        (5.69, 9.23),
        (8.84, 13.31),
        (12.46, 16.58),
        (16.6, 18.52),
        (21.2, 19.64),
        (26, 20.06),
        (31.4, 19.96),
        (36.7, 19.43),
        (41.32, 18.5),
        (46.06, 17.22),
        (50.36, 15.43),
        (54.84, 13.13),
        (58.6, 10.26),
        (61.5, 7.16),
        (62.1, 5.64),
    ]

    def node(i, j):
        return at(min(count, max(0, j + 0.5 * (i % 2))), *levels[i])

    for i in range(len(levels) - 1):
        for j in range(-1, count + 1):
            k = j if not i % 2 else j + 1
            if i < 5 and j % 4:
                continue
            if i < 5:
                for direction in (-1, 1):
                    a = j + (2 if i % 2 else 0)
                    b = a + 2 * direction
                    if 0 <= a <= count and 0 <= b <= count:
                        g.rail(at(a, *levels[i]), at(b, *levels[i + 1]), 0.23, PALE)
                continue
            p = node(i, j)
            for q in dict.fromkeys((node(i + 1, k), node(i + 1, k - 1))):
                if p != q and 0 <= j <= count:
                    g.rail(p, q, 0.215 if i > 5 else 0.297, PALE)
    # The upper shell springs free of the open lattice around the funnel.
    for j in range(count):
        tri(g.p(0, 0, 19.01), g.p(*at(j, 16.6, 18.76)), g.p(*at(j + 1, 16.6, 18.76)), 230, g.key)
    for i in range(5, len(levels) - 1):
        for j in range(count):

            def sheet(l, m):
                r, z = levels[l]
                return at(m, r, z + 0.24)

            m = 230 if i < 8 or i > 13 or (i == 11 and j % 5 == 2) else STEEL
            g.face(sheet(i, j), sheet(i + 1, j), sheet(i + 1, j + 1), sheet(i, j + 1), m)
    for j in range(count):
        a, b = at(j, 62, 5.39), at(j + 1, 62, 5.39)
        g.rail(a, b, 0.51, STEEL)
        g.rail(at(j, 70, 5.28), at(j + 1, 70, 5.28), 0.266, STEEL)
        if 5 <= j < 29:
            g.face(a, b, at(j + 1, 70, 5.28), at(j, 70, 5.28), 230)
            g.rail(a, at(j, 70, 5.28), 0.179, STEEL)
        if j % 2 == 0:
            p = at(j, 61, 3.61)
            g.rail(at(j, 61, 0.15), p, 0.53, STEEL)
            for k in [-1, 1]:
                g.rail(p, at(j + k, 62, 5.59), 0.296, STEEL)
        if j not in [10, 11, 12, 20, 21, 22]:
            t, w = front(g, at(j, 59, 0), at(j + 1, 59, 0), 50240 + j)
            panel(t, w / 2, 0, 0.136, w, 5.13, SHOP)
            course(t, w / 2, 0, 4.21, w, 0.47, 0.7, IRON)
            for i in [0.02, 0.333, 0.667]:
                t.block(w * i, 0, 0.14, 0.15, 0.17, 4.31, LEAD)
            t.block(0.5 * w, 0, 4.33, w * 0.48, 0.51, 0.24, OPAL)
    # Glazed returns along the west range, above the old cornice.
    for j in (0, count):
        for i in range(5, 12):
            a = at(j, *levels[i])
            b = at(j, *levels[i + 1])
            g.face(a, b, (0, b[1], 14.56), (0, a[1], 14.56), 230)
            g.rail(a, (0, a[1], 14.56), 0.142, PALE)
    for j in range(8):
        g.face(
            (0, -14.68 + j * 3.91, 14.49),
            (0, -14.68 + j * 3.91, 18.998),
            (0, -10.77 + j * 3.91, 18.998),
            (0, -10.77 + j * 3.91, 14.49),
            230,
        )
        g.rail((-0.09, -14.68 + j * 3.91, 14.49), (-0.09, -14.68 + j * 3.91, 19.06), 0.17, STEEL)
    # C-shaped public concourse with shop lighting and a mezzanine rail.
    footprint = [at(j, 61, 0.24) for j in range(count + 1)]
    cap([[g.p(*p) for p in footprint]], 172, g.key)
    for j in list(range(10)) + list(range(23, 32)):
        g.face(at(j, 43, 5.18), at(j + 1, 43, 5.18), at(j + 1, 59, 5.18), at(j, 59, 5.18), LEAD)
        for z, width, mat in [(5.1, 0.47, STEEL), (6.14, 0.123, IRON), (4.82, 0.164, OPAL)]:
            g.rail(at(j, 43, z), at(j + 1, 43, z), width, mat)
        g.rail(at(j, 43, 5.1), at(j, 43, 6.18), 0.135, STEEL)
        g.rail(at(j, 44, 0.21), at(j, 44, 5.16), 0.326, LEAD)
    for sign, wording in [(-1, "ARRIVALS"), (1, "DEPARTURES")]:
        h = g.child(-0.6, sign * 30, -pi / 2)
        h.block(0, 0, 5.11, 21.67, 0.55, 2.85, IRON)
        letters(h.child(0, 0, pi / 2), wording, -0.33, 0, 7.11, 6.3, 0.53, OPAL)
        for row in range(6):
            for col in range(15):
                panel(
                    h,
                    1.422 * (col - 7),
                    -0.327,
                    5.38 + row * 0.24,
                    0.48 + 0.19 * ((row + col) % 4),
                    0.079,
                    177,
                )


def cubitt():
    f = KX.child(-0.33, 0, key=50201)
    # Recessed half-rounds in a thick masonry screen with iron glazing bars.
    for s in [-1, 1]:
        x = 15.46 * s
        g = f.child(x, 0)
        g.block(0, 3.55, 0.15, 26.83, 6.45, 6.87, STOCK)
        for j in [-1, 0, 1]:
            window(g, j * 8.42, 0.2, 3.26, 2.59, 2.42, 0, SHOP, 0.325, STOCK)
            for i in [-2, -1, 0, 1, 2]:
                panel(g, j * 8.42 + i * 1.03, 0.184, 0.21, 0.112, 2.65, IRON)
        curve = band(g, 0, 1.02, 7.02, 12.52, 12.54, 0.49, 0.79, STOCK, False, 22)
        band(g, 0, 2.01, 7.02, 12.09, 12.08, 0.43, 1.02, STOCK, False, 22)
        band(g, 0, 2.7, 7.02, 11.64, 11.63, 0.45, 0.71, DIRT, False, 22)
        for a, b in adjacent(curve):
            for y in [0.34, 6.73]:
                g.face((a[0], y, a[1]), (b[0], y, b[1]), (b[0], y, 21.96), (a[0], y, 21.96), STOCK)
            g.face((a[0], 0.34, a[1]), (b[0], 0.34, b[1]), (b[0], 6.73, b[1]), (a[0], 6.73, a[1]), STOCK)
            tri(g.p(0, 2.59, 7.02), g.p(a[0], 2.59, a[1]), g.p(b[0], 2.59, b[1]), GLASS, g.key)
        for j in range(-12, 13):
            x1 = j * 0.912
            course(g, x1, 2.59, 7.02, 0.123 if j % 4 == 0 else 0.056, 0.156, sqrt(11.62**2 - x1**2), STEEL)
        for j in range(1, 10):
            h = j * 1.21
            panel(g, 0, 2.36, 7.02 + h, 2 * sqrt(11.62**2 - h**2), 0.075, STEEL)
        for z, dep in [(6.45, 0.27), (6.88, 0.53), (20.91, 0.34), (21.9, 0.42)]:
            g.block(0, 0.34, z, 26.84, dep, 0.257, STOCK if z > 7 else DIRT)
        g.block(0, 3.51, 21.89, 26.84, 6.41, 0.236, STOCK)
        g.block(s * 12.86, 3.52, 6.99, 1.02, 6.41, 15, STOCK)
        f.block(s * 30.87, 3.47, 0.142, 5.75, 6.66, 22.49, STOCK)
        for z in [0.71 + i * 0.547 for i in range(11)]:
            course(f, s * 30.87, 0.135, z, 5.81, 0.138, 0.094, DIRT)
        window(f, s * 30.87, 10.01, 0.41, 4.93, 0.93, 2, GLASS, 0.14, STOCK)
        f.block(s * 30.87, 3.48, 22.6, 6.11, 7.01, 0.41, DIRT)
        f.block(s * 30.87, 3.49, 22.92, 0.101, 0.101, 5.12, PALE)
    f.block(0, 3.4, 0.13, 6.06, 6.83, 22.95, STOCK)
    window(f, 0, 0.3, 1.23, 3.28, 1.32, 0, SHOP, -0.018, STOCK)
    window(f, 0, 10.04, 0.42, 4.98, 0.92, 2, GLASS, -0.018, STOCK)
    for z, w, h, m in [
        (6.43, 6.36, 0.58, DIRT),
        (21.71, 6.55, 0.31, DIRT),
        (22.1, 6.3, 0.85, STOCK),
        (22.94, 5.32, 5.49, STOCK),
        (28.4, 5.84, 0.38, DIRT),
        (28.93, 6.35, 0.35, STOCK),
    ]:
        f.block(0, 3.37, z, w, w, h, m)
    for i in range(4):
        g = f.child(0, 3.37, i * pi / 2).child(0, -2.68)
        dial(g, 25.68, 1.53)
        for j in range(-4, 5):
            course(g, 0.617 * j, 0, 28.12, 0.267, 0.43, 0.354, STOCK)
    f.lathe(0, 3.37, [(29.27, 4.93), (31.51, 0.37)], LEAD, 4, pi / 4)
    f.block(0, 3.37, 31.4, 0.104, 0.104, 4.38, IRON)
    f.block(0, 3.37, 34.4, 1.92, 0.124, 0.16, GOLD)
    for s in [-1, 1]:
        for j in range(4):
            f.rail((0.74 * s, j * 1.6 + 0.95, 29.38), (0, 3.37, 31.65), 0.139, STEEL)
    # Continuous modern canopy and the two lower flanks.
    f.block(-0.2, -2.19, 3.75, 68.22, 4.83, 0.19, GLASS)
    f.block(-0.2, -4.56, 3.64, 68.22, 0.18, 0.28, STEEL)
    for j in range(-10, 11):
        f.rail((j * 3.34, -4.54, 3.82), (j * 3.34, 0.34, 3.83), 0.151, LEAD)
    for x, w in [(-41.8, 16.14), (39.51, 11.54)]:
        f.block(x, 9.4, 0.14, w, 5.86, 15.12, STOCK)
        for z in [1.04, 6.33, 11]:
            for j in [-1, 0, 1]:
                window(f, x + w * 0.278 * j, z, 1.16, 2.36, 1.07, 0, SHOP, 6.46, DIRT)
        for z in [5.34, 10.26, 15.06]:
            course(f, x, 6.46, z, w, 0.542, 0.29, PALE)
    f.block(-41.06, -4.1, 4.07, 13.49, 10.29, 0.51, LEAD)
    f.block(32.83, -1.3, 0.15, 6.21, 3.75, 4.11, IRON)
    for s in [-1, 1]:
        f.block(-41.06 + s * 6.21, -8.54, 0.14, 0.32, 0.32, 4.16, STEEL)


def kings_cross():
    cubitt()
    fan()
    f = KX.child(0, 0, key=50282)
    for left, right in [(-50, -33), (33, 44.2)]:
        g = f.child((left + right) / 2, 128.14)
        g.block(0, 0, 0.142, right - left, 236.61, 14.51, STOCK)
        ridge(g.child((right - left) / 2, -118.3, pi / 2), 236.6, right - left, 14.61, 3.61)
        u = g.child((left - right) / 2, 0, -pi / 2) if left < 0 else g.child((right - left) / 2, 0, pi / 2)
        for i in range(48):
            x = (i - 23.5) * 4.91
            for z in [1.21, 6.15, 10.45]:
                window(u, x, z, 1.18, 2.16, 1.13, 3, ROOM if z > 2 else SHOP, trim=DIRT)
            if i % 5 == 0:
                stack(g, 0, x, 16.8)
        for z in [0.7, 5.32, 9.79, 14.57]:
            course(u, 0, 0, z, 236.6, 0.423, 0.26, DIRT)
    for y in range(12, 251, 12):
        f.block(0, y, 0.14, 0.75, 0.76, 6.07, STOCK)
    for s in [-1, 1]:

        def arch(i, y, s=s):
            t = i * pi / 24
            return s * 16.44 + 16.51 * cos(t), y, 6.06 + 15.8 * sin(t)

        for j in range(24):
            f.face(
                arch(j, 6.4), arch(j + 1, 6.4), arch(j + 1, 255), arch(j, 255), 230 if 4 <= j <= 19 else LEAD
            )
            f.rail(arch(j, 6.4), arch(j, 255), 0.19, STEEL)
            for i in range(41):
                y = 6.64 + 6.2 * i
                a, b = arch(j, y), arch(j + 1, y)
                f.face(a, b, (b[0], y + 0.26, b[2] + 0.16), (a[0], y + 0.26, a[2] + 0.16), LEAD)
        for x in [3.1, 16, 30.1]:
            f.block(s * x, 130, 0.14, 5.6, 245, 0.76, STONE)
            for k in [-1, 1]:
                f.block(s * x + k * 2.46, 130, 0.904, 0.1, 245, 0.025, 156)
        for x in [7.18, 11.49, 21.11, 25.17]:
            for k in [-1, 1]:
                f.block(s * x + k * 0.72, 130, 0.17, 0.14, 245, 0.14, LEAD)
        trains(f, s * 11.49, 45 if s > 0 else 34, 0.24, 8, STEEL)
    prism(f, [(-86.5, 131.3), (-56.6, 254.3), (-35, 249.7), (-50, 131.3)], 7.4, 8.15, STEEL)
    for i in range(12):
        x, y = -85 + 2.55 * i, 134 + i * 10.6
        f.block(x, y, 0.15, 0.41, 0.41, 7.31, LEAD)
        f.block((x - 47) * 0.5, y, 8.15, 22.3, 0.31, 0.16, STEEL)


def run():
    hotel()
    barlow()
    side_ranges()
    kings_cross()
