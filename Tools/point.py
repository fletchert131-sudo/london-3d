# Design contribution, Claude Opus 5.6
from math import pi
from bank_forms import Frame
from mesh import quad, shell, beam
from lettering import letters

KEY = 3210
GLASS, WHITE, PALE, DARK, STONE, LOBBY, SIGN = 239, 240, 241, 242, 243, 245, 247
BASE, CROWN, FLOORS = 10.0, 108.6, 31


def hw(y):
    return 8.8 - 2.7 * (y / 20.4) ** 2


def perimeter():
    # Anticlockwise from above: x, y and mitred outward direction.
    out = []
    for s in (1, -1):
        for i in range(25):
            y = s * 20.4 * (i / 12 - 1)
            ny = -s if i == 0 else s if i == 24 else 0
            out.append((s * hw(y), y, s, ny))
        for x, y in ((3.7, 20.4), (2.3, 19.2), (0, 19.2), (-2.3, 19.2), (-3.7, 20.4)):
            out.append((s * x, s * y, 0, s))
    return out


def draw():
    f = Frame(-3140.59, 693.755, 0.21733, key=KEY)
    v = perimeter()
    n = len(v)

    def pt(j, u, z, d):
        a, b = v[j % n], v[(j + 1) % n]
        x, y = (a[i] + (b[i] - a[i]) * u + d * (a[i + 2] + (b[i + 2] - a[i + 2]) * u) for i in (0, 1))
        return f.p(x, y, z)

    def ring(d, z):
        return [pt(j, 0, z, d) for j in range(n)]

    def band(d0, z0, d1, z1, mat):
        shell(ring(d0, z0), ring(d1, z1), mat, KEY)

    def face(points, mat, up=True):
        q = [f.p(*p) for p in points]
        quad(*(q if up else q[::-1]), mat, KEY)

    def cap(d, z, mat, up=True):
        end = 19.2 + d
        for i in range(12):
            y0, y1 = end * (i / 6 - 1), end * ((i + 1) / 6 - 1)
            x0, x1 = hw(y0) + d, hw(y1) + d
            face([(x0, y0, z), (x1, y1, z), (-x1, y1, z), (-x0, y0, z)], mat, up)
        for s in (1, -1):
            for t in (1, -1):
                tab = [(hw(end) + d, end), (6.1 + d, 20.4 + d), (3.7, 20.4 + d), (2.3, end)]
                face([(s * x, t * y, z) for x, y in tab], mat, up == (s * t > 0))

    def prism(x, y, z0, z1, a, b, mat):
        r = [(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)]
        shell([f.p(*p, z0) for p in r], [f.p(*p, z1) for p in r], mat, KEY)
        face([(*p, z1) for p in r], mat)

    def leg(x0, y0, x1, y1):
        def diamond(x, y, z, a, b):
            return [f.p(x + a, y, z), f.p(x, y + b, z), f.p(x - a, y, z), f.p(x, y - b, z)]

        shell(diamond(x0, y0, 0.15, 0.42, 0.48), diamond(x1, y1, 9.75, 0.68, 0.72), STONE, KEY)

    # Folded precast skin: mullion ridges, spandrel valleys, recessed glazing.
    step = (CROWN - BASE) / FLOORS
    for k in range(FLOORS):
        z0 = BASE + k * step
        z1, zm = z0 + step, z0 + step / 2
        for j in range(n):
            if j % 30 in (25, 28):
                quad(pt(j, 0, z0, -0.5), pt(j, 1, z0, -0.5), pt(j, 1, zm, 0), pt(j, 0, zm, 0), STONE, KEY)
                quad(pt(j, 0, zm, 0), pt(j, 1, zm, 0), pt(j, 1, z1, -0.5), pt(j, 0, z1, -0.5), STONE, KEY)
                continue

            def hexagon(side, waist, rise, dc, dm):
                return [
                    pt(j, side, z0 + rise, dc),
                    pt(j, 1 - side, z0 + rise, dc),
                    pt(j, 1 - waist, zm, dm),
                    pt(j, 1 - side, z1 - rise, dc),
                    pt(j, side, z1 - rise, dc),
                    pt(j, waist, zm, dm),
                ]

            edge = hexagon(0, 0, 0, -0.5, 0)
            rim = hexagon(0.24, 0.09, 0.48, -0.22, -0.13)
            pane = hexagon(0.27, 0.13, 0.56, -0.72, -0.72)
            shell(edge, rim, STONE, KEY)
            shell(rim, pane, STONE, KEY)
            seed = KEY + j * 37 + k * 101
            quad(pane[0], pane[1], pane[2], pane[5], GLASS, seed)
            quad(pane[5], pane[2], pane[3], pane[4], GLASS, seed)
            quad(
                pt(j, 0.22, z0 + 0.94, -0.68),
                pt(j, 0.78, z0 + 0.94, -0.68),
                pt(j, 0.79, z0 + 1.01, -0.68),
                pt(j, 0.21, z0 + 1.01, -0.68),
                DARK,
                KEY,
            )

    # Zig-zag valance, with a folded return to the soffit.
    for j in range(n):
        for u0, u1, l0, l1, d0, d1 in ((0, 0.5, 9.65, 8.85, -0.5, -0.04), (0.5, 1, 8.85, 9.65, -0.04, -0.5)):
            a, b = pt(j, u0, l0, d0), pt(j, u1, l1, d1)
            quad(a, b, pt(j, u1, BASE, -0.5), pt(j, u0, BASE, -0.5), STONE, KEY)
            quad(a, pt(j, u0, 9.65, -1.2), pt(j, u1, 9.65, -1.2), b, STONE, KEY)
    cap(-1.15, 9.68, STONE, False)

    # Double-height lobby behind the splayed legs.
    band(-2.1, 0.15, -2.1, 0.3, PALE)
    cap(-2.1, 0.3, PALE)
    band(-2.4, 0.3, -2.4, 9.68, LOBBY)
    for z0, z1 in ((0.3, 0.48), (4.78, 5.0), (9.3, 9.65)):
        band(-2.34, z0, -2.34, z1, DARK)
    for j in range(0, n, 2):
        beam(pt(j, 0, 0.3, -2.34), pt(j, 0, 9.65, -2.34), 0.1, DARK, KEY)
    for s in (1, -1):
        for i in range(6):
            y = -17 + i * 6.8
            for t in (1, -1):
                top = y + t * 1.7
                leg(s * (hw(y) - 0.85), y, s * (hw(top) - 0.8), top)
        for t in (1, -1):
            leg(t * 0.25, s * 18.35, t * 1.7, s * 18.35)

    # Viewing gallery and oversailing roof.
    band(-0.5, CROWN, 0, 109.15, STONE)
    band(0, 109.15, 0, 109.5, STONE)
    cap(0, 109.5, PALE)
    band(-1.3, 109.5, -1.3, 112.25, LOBBY)
    band(-1.24, 109.5, -1.24, 109.62, DARK)
    for j in range(0, n, 2):
        beam(pt(j, 0, 109.5, -1.22), pt(j, 0, 112.25, -1.22), 0.1, DARK, KEY)
    cap(-0.12, 112.25, STONE, False)
    band(-0.12, 112.25, 0, 112.5, STONE)
    band(0, 112.5, 0, 113, STONE)
    cap(0, 113, PALE)

    # Finned plant screen and restrained rooftop equipment.
    band(-2.5, 113, -2.5, 116.75, DARK)
    band(-2.38, 116.75, -2.38, 117, WHITE)
    cap(-2.38, 117, PALE)
    for j in range(n):
        beam(pt(j, 0, 113, -2.42), pt(j, 0, 116.75, -2.42), 0.12, PALE, KEY)
    prism(0, -6.5, 117, 118.8, 2.7, 4.2, PALE)
    prism(0, 5.8, 117, 118.35, 2.3, 3.2, DARK)
    prism(0, 12, 117, 117.9, 1.5, 1.7, PALE)
    for y in (-8.7, -6.5, -4.3):
        prism(0, y, 118.8, 119.05, 0.75, 0.75, DARK)

    # Raised lettering on braced steelwork, readable from either broad side.
    for g in (f, f.child(0, 0, pi)):
        for z in (113.65, 116.25):
            g.rail((-7.48, -12.5, z), (-7.48, 12.5, z), 0.1, DARK)
        for i in range(11):
            y = -12.5 + i * 2.5
            back = -(hw(y) - 2.5)
            g.rail((-7.48, y, 113), (-7.48, y, 116.4), 0.1, DARK)
            g.rail((-7.48, y, 116.1), (back, y, 114.2), 0.07, DARK)
        letters(g, "CENTRE POINT", -7.6, 0, 113.5, 24.5, 2.9, WHITE, weight=0.18)
        letters(g, "CENTRE POINT", -7.7, 0, 113.5, 24.5, 2.9, SIGN, weight=0.1)
