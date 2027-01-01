"""London plane crowns with tapered leaders, twig sprays and a generated leaf atlas."""

from mesh import root, tri, quad, shell, ring, beam, cos, sin, pi, box
from PIL import Image, ImageDraw
import math, random


def foliage():
    from mesh import data

    for j, (x, y) in enumerate(data["trees"]):
        plane(x, y, j)
    canvas = Image.new("RGBA", (1024, 1024))
    draw = ImageDraw.Draw(canvas)
    for j in range(4):
        rng = random.Random(4218 + j)

        def P(x, y, j=j):
            return (int((x + j % 2) * 512), int((y + j // 2) * 512))

        def blade(x, y, r, a, rng=rng):
            colour = rng.randint(74, 241)
            u = rng.uniform(0.38, 0.97)
            pts = []
            for m in range(24):
                t = m * pi / 12
                length = r * (1 + 0.25 * cos(5 * t) + 0.113 * cos(11 * t))
                dx = length * (cos(t) + 0.41)
                dy = length * sin(t) * u
                pts.append(P(x + cos(a) * dx - sin(a) * dy, y + sin(a) * dx + cos(a) * dy))
            draw.polygon(pts, fill=(255, colour, rng.randint(88, 222), 255))
            draw.line(
                (P(x, y), P(x + cos(a) * r, y + sin(a) * r)),
                fill=(255, min(255, colour + 28), 209, 255),
                width=1,
            )

        draw.line((P(0.5, 0), P(0.5, 0.88)), fill=(255, 18, 10, 255), width=4)
        for m in range(1, 13):
            u = 0.085 + m * 0.057
            for side in (-1, 1):
                width = (u + 0.055) * rng.uniform(0.23, 0.44)
                dy = rng.uniform(0.08, 0.234)
                prev = (0.5, u)
                for q in range(1, 11):
                    t = q * 0.1
                    nx = 0.5 + side * t * width
                    ny = u + dy * (1 - (1 - t) ** 2)
                    draw.line((P(*prev), P(nx, ny)), fill=(255, 30, 13, 255), width=3 if q < 4 else 1)
                    for k in (-1, 1):
                        a = (pi if side < 0 else 0) + k * rng.uniform(0.46, 1.51)
                        for l in range(2):
                            x = nx + cos(a) * l * 0.032
                            y = ny + sin(a) * l * 0.046
                            if 0.135 < y < 0.93 and abs(x - 0.5) < y * 0.451 - 0.037:
                                blade(x, y, rng.uniform(0.014, 0.04), a + rng.uniform(-0.54, 0.54))
                    prev = (nx, ny)
    (root / "Model" / "leaves.bin").write_bytes(canvas.tobytes())


def plane(x, y, j, growth=1, scaffold=None):
    rng = random.Random(9912 + j)
    h = rng.uniform(6.5, 12.1) * growth
    r = h * rng.uniform(0.231, 0.345) * (1.23 if growth > 1 else 1)
    # Trees along the power station park, Coaling Jetty and both river walks.
    if -4367 < x < -3942 and -3340 < y < -2370 and growth > 1:
        from riverside import crown

        young = y < -2870
        height = h * (0.83 if young else 1.04)
        radius = min(r, height * (0.287 if young else 0.375))
        crown(x, y, 0.015, height, radius, j)
        return
    near = any(
        math.dist((x, y), p) < 143
        for p in [(66, 144), (634, -493), (-140, -610), (221, -376), (-230, -210), (289, 503), (140, -163)]
    )

    def shoot(a, u, v, w):
        return (a[0] + cos(u) * v, a[1] + sin(u) * v, a[2] + w)

    fork = (x + rng.uniform(-0.18, 0.18), y + rng.uniform(-0.18, 0.18), h * 0.334)
    thick = 0.018 * h
    # Replay the exact random stream to recover the anchors on an existing
    # crown without changing the order or IDs of the packed leaf triangles.
    if scaffold:
        scaffold.stem(x, y, fork, thick)
    else:
        shell(ring(x, y, 0.015, thick * 1.46, 8), ring(*fork, thick * 0.74, 8), 69, j)
        if near:
            box(x, y, 0.055, 1.14, 1.14, 0.037, 74, j)
    n = 9 if near else 7
    for k in range(n):
        theta = 2.39996 * k + j
        base = shoot(fork, theta, r * 0.25, rng.uniform(0.36, 1.17))
        reach = r * rng.uniform(0.35, 0.72) * (1.0 - 0.55 * k / n)
        end = shoot(fork, theta, reach, h * (0.212 + 0.301 * k / n))
        if scaffold:
            scaffold.limb(fork, base, end, thick)
        elif near:
            beam(fork, base, thick * 0.89, 69, j)
            beam(base, end, thick * 0.58, 69, j)
        else:
            beam(fork, end, thick * 0.66, 69, j)
        branches = 6 if near else 4
        for b in range(branches):
            phi = theta + b * 2.399
            tip = shoot(end, phi, r * rng.uniform(0.17, 0.362), r * rng.uniform(0.008, 0.404))
            if scaffold:
                scaffold.shoot(end, tip, thick)
            elif near:
                beam(end, tip, thick * 0.24, 69, j)
            close = math.dist((x, y), (289, 503)) < 72 or math.dist((x, y), (66, 144)) < 69
            if close:
                for j0 in range(4):
                    mid = shoot(tip, phi + j0 * 1.57, r * 0.218, r * rng.uniform(-0.18, 0.243))
                    if scaffold:
                        continue
                    for axis in (0, 1):

                        def shift(pt, v, axis=axis):
                            return pt[0] + axis * v, pt[1] + (1 - axis) * v, pt[2]

                        quad(
                            shift(tip, -0.018), shift(tip, 0.018), shift(mid, 0.007), shift(mid, -0.007), 69, j
                        )
            for s in range(12 if close else 8 if near else 5):
                angle = phi + s * 2.399
                start = tip if s > 0 else end
                if close and s > 1:
                    start = shoot(tip, phi + s * 1.57, r * 0.149, 0.035 * r)
                length = r * rng.uniform(0.291, 0.591) * (1.31 if not near else 0.883 if close else 1)
                elev = rng.uniform(-0.78, 1.16) if s else 0.96
                if k > n - 3:
                    elev += 0.35
                centre = shoot(start, angle, length * cos(elev), length * sin(elev))
                tilt = rng.uniform(0.0, pi)
                side = (
                    cos(angle) * sin(elev) * sin(tilt) - sin(angle) * cos(tilt),
                    sin(angle) * sin(elev) * sin(tilt) + cos(angle) * cos(tilt),
                    -cos(elev) * sin(tilt),
                )
                w = length * rng.uniform(0.47, 0.899)

                def edge(sign, w=w, centre=centre, side=side):
                    return tuple(q + w * v * sign for q, v in zip(centre, side))

                if scaffold:
                    if s > 1 and close:
                        scaffold.spur(tip, start, s)
                    continue
                tri(start, edge(-1), edge(1), 41, (j * 48 + (k * 3 + b * 5 + s) % 48))
