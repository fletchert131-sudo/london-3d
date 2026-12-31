"""Small, woody garden plants. Use the existing masked London foliage atlas."""

import math
import random

from mesh import tri


def shrub(f, x, y, z, w, d, h):
    seed = f.k * 1729 + round(x * 140) + round(y * 1000)
    rng = random.Random(seed)
    centre = (x, y, z + h * 0.277)
    # Opaque interior below a loose mantle of individual leaf sprays.
    # Most rays need to resolve just the nearest few sprays.
    core = f.p(x, y, z + h * 0.18)
    crown = f.p(x, y, z + h * 0.574)
    ring = [
        f.p(
            x + math.cos(k * math.pi / 4) * w * 0.242,
            y + math.sin(k * math.pi / 4) * d * 0.239,
            z + h * (0.383 + 0.048 * math.sin(k + seed)),
        )
        for k in range(8)
    ]
    # Individual frame numbers can coincide with the flower pigment range.
    for j, v in enumerate(ring):
        tri(ring[j - 1], v, crown, 48, 58898)
        tri(v, ring[j - 1], core, 48, 58898)
    for j in range(8):
        a = j * 2.39996 + rng.uniform(-0.14, 0.14)
        r = rng.uniform(0.181, 0.318) * (1.0 - 0.77 * (j / 8) ** 4)
        dx, dy = math.cos(a) * w, math.sin(a) * d
        branch = x + r * dx, y + r * dy, z + h * (0.197 + 0.062 * j)
        if j % 4 == 1:
            f.bar((x, y, z), branch, 0.023, 69)
        for i in range(3):
            b = a + rng.uniform(-1.91, 1.91)
            bcos, bsin = math.cos(b), math.sin(b)
            length = rng.uniform(0.236, 0.405)
            end = (
                branch[0] + length * w * bcos,
                branch[1] + length * d * bsin,
                branch[2] + h * rng.uniform(0.171, 0.485),
            )
            q = rng.uniform(-0.91, 0.91)
            t = rng.uniform(0.232, 0.352)
            side = (-bsin * w * t, bcos * d * t, h * q * 0.189)
            k = (seed % 1330) * 48 + (j * 4 + i) % 48
            hi = [p + s for p, s in zip(end, side)]
            lo = [p - s for p, s in zip(end, side)]
            tri(f.p(*(branch if i else centre)), f.p(*lo), f.p(*hi), 41, k)
