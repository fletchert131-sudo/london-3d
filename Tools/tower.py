# Design contribution, Claude Opus 5.6
from math import cos, sin, pi
from mesh import quad, shell, ring, shaft, beam, box

TAU = 2 * pi
TEAL, WHITE, GREY, STEEL = 239, 240, 241, 242
CONC, LED, WARM, LAMP = 243, 244, 245, 246


def draw(x, y):
    """BT Tower, 2020s. x, y = tower centre in metres, z up from 0 to 189."""

    def p(r, a, z):
        return (x + r * cos(a), y + r * sin(a), z)

    def lathe(prof, mat, seed, n=48):
        # (radius, z) pairs, ordered underside -> outside -> top
        rs = [ring(x, y, z, r, n) for r, z in prof]
        for a, b in zip(rs, rs[1:]):
            shell(a, b, mat, seed)

    def band(r0, r1, z0, z1, mat, seed, n=48, closed=False):
        prof = [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]
        if closed:
            prof.append((r0, z0))
        lathe(prof, mat, seed, n)

    def spokes(n, r0, z0, r1, z1, w, mat, seed, off=0.0, twist=0.0):
        for i in range(n):
            a = off + i * TAU / n
            beam(p(r0, a, z0), p(r1, a + twist, z1), w, mat, seed)

    def arc(r0, r1, z0, z1, a0, a1, mat, seed, k=6):
        # closed curved slab, used for split decks and rails
        secs = []
        for i in range(k + 1):
            a = a0 + (a1 - a0) * i / k
            secs.append([p(r0, a, z0), p(r0, a, z1), p(r1, a, z1), p(r1, a, z0)])
        for s, t in zip(secs, secs[1:]):
            shell(s, t, mat, seed)
        s, t = secs[0], secs[-1]
        quad(s[3], s[2], s[1], s[0], mat, seed)
        quad(t[0], t[1], t[2], t[3], mat, seed)

    def core():
        lathe([(5.35, 0), (4.35, 34), (3.55, 110), (3.55, 146)], CONC, 3080)
        # cast construction joints on the exposed lower shaft
        for z in (5, 10, 15, 20, 30):
            r = 5.35 - z / 34.0
            band(r - 0.1, r + 0.035, z, z + 0.12, CONC, 3081)
        # low collar
        lathe(
            [(4.5, 23.5), (6.45, 24.1), (6.65, 24.3), (6.65, 26.2), (6.45, 26.4), (4.4, 26.75)],
            GREY,
            3082,
        )
        spokes(24, 6.67, 24.35, 6.67, 26.15, 0.1, WHITE, 3083)
        spokes(12, 4.65, 22.4, 6.3, 23.98, 0.16, STEEL, 3084)
        # flared underside of the equipment drum
        lathe([(4.2, 33.4), (7.55, 35.03)], GREY, 3085)
        spokes(24, 4.4, 33.42, 7.5, 34.93, 0.12, STEEL, 3086)

    def drum():
        pitch = 73 / 16.0
        for i in range(16):
            z, s = 35 + i * pitch, 3088 + i
            lathe(
                [(7.5, z), (7.93, z), (8, z + 0.08), (8, z + 1.37), (7.93, z + 1.45), (7.5, z + 1.45)],
                GREY,
                s,
            )
            lathe([(7.62, z + 1.4), (7.62, z + pitch + 0.04)], TEAL, s)
            band(7.58, 7.73, z + 3.55, z + 3.62, WHITE, s)
            spokes(48, 7.7, z + 1.4, 7.7, z + pitch + 0.04, 0.085, WHITE, s)
            spokes(24, 8, z + 0.1, 8, z + 1.35, 0.03, STEEL, s)
        band(7.5, 8, 108, 109, WHITE, 3105, closed=True)
        lathe([(7.55, 108.55), (3.4, 108.55)], STEEL, 3105)
        for i in range(4):
            q = p(7.75, pi / 4 + i * pi / 2, 0)
            shaft(q[0], q[1], 108.98, 0.26, 0.1, LAMP, 3106, 8)

    def gantries():
        radii = (7.9, 7.5, 7.9, 7.3, 7.7, 7.2, 6.8)
        rise = 5.1
        for i, r in enumerate(radii):
            z, s, off = 110.6 + i * rise, 3108 + i, i * pi / 8
            # Hood, diffuser, bracket and cable conduit are paired with
            # the two maintenance pools calculated in btTower.
            for angle in (off + pi / 4, off + 5 * pi / 4):
                x0, y0, _ = p(4.26, angle, z)
                beam(p(4.26, angle, z + 0.1), p(4.26, angle, z + 1.51), 0.055, STEEL, 3117)
                box(x0, y0, z + 1.41, 0.32, 0.62, 0.09, STEEL, 3117, angle)
                box(x0, y0, z + 1.26, 0.23, 0.49, 0.15, 253, 3117, angle)
                beam(p(3.55, angle, z + 0.32), p(4.26, angle, z + 0.32), 0.038, STEEL, 3117)
            # walkway at the core, open slot, then four split decks
            band(3.5, 4.5, z, z + 0.14, STEEL, s, closed=True)
            for j in range(4):
                a0 = off + j * pi / 2 + 0.11
                a1 = a0 + pi / 2 - 0.22
                arc(5.05, r, z, z + 0.16, a0, a1, GREY, s)
                arc(r - 0.12, r - 0.06, z + 1.1, z + 1.17, a0, a1, WHITE, s)
                arc(r - 0.11, r - 0.07, z + 0.6, z + 0.64, a0, a1, WHITE, s)
                for k in range(7):
                    a = a0 + (a1 - a0) * k / 6
                    beam(p(r - 0.09, a, z + 0.1), p(r - 0.09, a, z + 1.13), 0.045, STEEL, s)
            spokes(12, 3.5, z - 0.06, r - 0.1, z - 0.06, 0.14, STEEL, s, off)
            spokes(12, 3.5, z - 1.6, r - 0.5, z - 0.1, 0.09, STEEL, s, off)
            if i < 6:
                spokes(8, 6.35, z + 0.1, 6.35, z + rise + 0.06, 0.13, STEEL, s, pi / 8)
                spokes(
                    8,
                    6.35,
                    z + 0.15,
                    6.35,
                    z + rise,
                    0.06,
                    STEEL,
                    s,
                    pi / 8,
                    pi / 4 if i % 2 else -pi / 4,
                )
            # the few small aerials left after the dishes were removed
            for j in range(3):
                a = off + 0.5 + j * 2.1
                q = p(r + 0.2, a, 0)
                box(q[0], q[1], z + 0.45, 0.14, 0.36, 1.2 + 0.25 * j, WHITE, s, a)
                beam(p(r - 0.5, a, z + 0.85), p(r + 0.16, a, z + 0.85), 0.06, STEEL, s)
                b = a + 0.3
                beam(p(r - 0.2, b, z + 0.1), p(r - 0.2, b, z + 2.3 + 0.3 * j), 0.05, WHITE, s)
        # cable runs clipped to the concrete, in two loose groups
        for i in range(10):
            a = 0.3 + i * 0.075 + (2.6 if i > 5 else 0)
            beam(p(3.62, a, 108.5), p(3.62, a, 143.1), 0.055, STEEL, 3116)

    def crown():
        lathe([(3.5, 142.8), (6.25, 145.02)], WHITE, 3120, 72)
        spokes(24, 3.6, 142.83, 6.2, 144.92, 0.09, STEEL, 3121)
        for i, r in enumerate((7.6, 8.4, 9.2, 9.9, 9.1, 7.7)):
            z, s = 145 + 3.5 * i, 3122 + i * 4
            # shallow projecting cone, crisp fascia and sill
            lathe(
                [(r - 1.4, z - 0.02), (r, z + 0.4), (r, z + 1), (r - 0.1, z + 1.1), (r - 0.6, z + 1.1)],
                WHITE,
                s,
                72,
            )
            # outward-leaning panoramic glass
            lathe([(r - 0.42, z + 1.05), (r - 0.16, z + 3.3)], WARM, s + 1, 72)
            band(r - 0.3, r - 0.17, z + 2.55, z + 2.61, WHITE, s + 2, 72)
            spokes(36, r - 0.38, z + 1.05, r - 0.12, z + 3.3, 0.085, WHITE, s + 2)
            spokes(36, r, z + 0.42, r, z + 0.98, 0.03, STEEL, s + 3)
            spokes(24, r - 1.3, z - 0.03, r - 0.03, z + 0.35, 0.07, STEEL, s + 3)
            # recessed shadow line and roof over each level
            lathe(
                [(r - 0.6, z + 3.25), (r - 0.02, z + 3.25), (r - 0.02, z + 3.5), (3.4, z + 3.5)],
                GREY,
                s + 3,
                72,
            )
            if i == 3:
                # revolving floor track, exactly 20 m across
                band(r - 0.05, r + 0.1, z + 0.64, z + 0.74, STEEL, s + 3, 72)

    def ribbon_and_plant():
        lathe([(6.2, 165.98), (6.2, 166.5)], STEEL, 3150, 72)
        band(5.6, 6.76, 166.45, 166.7, WHITE, 3151, 72)
        lathe([(6.6, 166.65), (6.6, 170.85)], LED, 3152, 72)
        spokes(36, 6.6, 166.65, 6.6, 170.85, 0.035, STEEL, 3153)
        band(3, 6.76, 170.8, 171.05, WHITE, 3154, 72)
        for i, (z, r, h) in enumerate(((171.05, 6.1, 2.15), (173.2, 4.9, 2.1), (175.3, 3.6, 1.7))):
            s, t = 3156 + i * 3, z + h
            lathe([(r - 0.25, z - 0.35), (r - 0.25, t - 0.5)], STEEL, s)
            spokes(36, r - 0.21, z - 0.3, r - 0.21, t - 0.5, 0.06, GREY, s + 1)
            lathe(
                [
                    (r - 0.3, t - 0.55),
                    (r, t - 0.55),
                    (r, t),
                    (r - 0.15, t),
                    (r - 0.15, t - 0.3),
                    (0.4, t - 0.3),
                ],
                WHITE,
                s + 2,
            )
        for i in range(4):
            q = p(3.525, i * pi / 2, 0)
            shaft(q[0], q[1], 176.98, 0.24, 0.1, LAMP, 3166, 8)

    def mast():
        shaft(x, y, 176.6, 0.5, 1.15, STEEL, 3170, 24)
        bays = 8

        def node(j, k):
            return p(0.85 - 0.52 * j / bays, pi / 4 + k * pi / 2, 177.05 + 10.35 * j / bays)

        for j in range(bays):
            s = 3172 + j
            for k in range(4):
                beam(node(j, k), node(j + 1, k), 0.11, WHITE, s)
                beam(node(j + 1, k), node(j + 1, k + 1), 0.06, WHITE, s)
                d = (j + k) % 2
                beam(node(j, k + d), node(j + 1, k + 1 - d), 0.05, WHITE, s)
        shaft(x, y, 187.38, 0.13, 0.58, WHITE, 3182, 20)
        shaft(x, y, 187.45, 1.28, 0.07, WHITE, 3183, 10)
        # short whip aerials around the beacon platform
        spokes(4, 0.48, 187.45, 0.48, 188.3, 0.035, STEEL, 3184)
        shaft(x, y, 188.7, 0.3, 0.13, LAMP, 3190, 12)

    core()
    drum()
    gantries()
    crown()
    ribbon_and_plant()
    mast()
