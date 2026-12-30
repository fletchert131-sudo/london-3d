"""St Paul's west portico, belfries and drum. Units follow the Wren orders."""

from math import cos, sin, tau
from wren import around, block, panel, bezel, TRIM, ASH, SHADE, BRONZE, IRON, GILT


def carved_neck(f, x, y, z, h, r):
    # Two tiers of splayed leaves spring from the moulding.
    for j in range(12):
        a = j * tau / 12
        for k in (0, 1):
            u, v = cos(a + 0.26 * k), sin(a + 0.26 * k)

            def point(l, d, t):
                return (x + r * (u * l - v * d), y + r * (v * l + u * d), z + h + t * r)

            f.face(
                point(0.892, -0.12, -1.36),
                point(0.892, 0.12, -1.36),
                point(1.13 + 0.156 * k, 0.221, -0.864 + 0.321 * k),
                point(1.13 + 0.156 * k, -0.221, -0.864 + 0.321 * k),
                ASH,
            )
            f.rail(
                point(1.13 + 0.156 * k, 0.017, -0.913 + 0.321 * k),
                point(1.239 + 0.146 * k, 0, -0.819 + 0.321 * k),
                r * 0.141,
                TRIM,
            )


def gallery_relief(f):
    for j, g in enumerate(around(f, 32, 19.02, 0.5)):
        if j % 4:
            carved_neck(g, 0, 0, 42, 11.56, 0.827)
        else:
            # Paired blind niches occupy every fourth bay.
            panel(g, -0.893, 0, 44.31, 1.359, 6.11, SHADE)
            panel(g, -0.919, 0, 44.6, 1.184, 5.583, ASH)
            bezel(g, -0.95, 0, 49.215, 0.412, 0.122, TRIM, 12)
            block(g, -0.913, 0, 44.25, 1.619, 0.226, 0.181, TRIM)
        for s in (-1, 1):
            x = -1.226
            for k in range(4):
                block(g, x, s * (0.238 + 0.481 * k), 54.78, 0.271, 0.243, 0.399, TRIM)
        block(g, -1.213, 0, 54.603, 3.989, 0.185, 0.152, SHADE)
    for g in around(f, 32, 16.94):
        for s in (-1, 1):
            block(g, -0.263, 0.659 * s, 58.254, 0.109, 0.128, 2.968, ASH)
            block(g, -0.282, 0.224 * s, 58.308, 0.04, 0.061, 2.695, BRONZE)
            g.rail((-0.436, 1.626 * s, 58.115), (-0.252, 1.626 * s, 60.716), 0.172, TRIM)
        for k in range(1, 5):
            block(g, -0.286, 0, 58.31 + 0.539 * k, 1.282, 0.069, 0.043, BRONZE)
        block(g, -0.281, 0, 58.224, 1.694, 0.288, 0.112, TRIM)
        block(g, -0.203, 0, 61.466, 1.661, 0.238, 0.091, ASH)
        bezel(g, -0.352, 1.626, 60.68, 0.194, 0.095, TRIM, 10)
        for k in range(6):
            block(g, -0.384, (k - 2.5) * 0.567, 63.33, 0.241, 0.269, 0.411, TRIM)
        for k in [-1, 1]:
            g.rail((-0.989, k * 0.724, 61.276), (-0.425, k * 0.724, 61.463), 0.125, TRIM)


def bell_tower(f):
    for j, g in enumerate(around(f, 4, 6.94)):
        if j == 0:
            for dx in range(-3, 4):
                block(g, -0.274, 0.471 * dx, 19.555, 0.058, 0.12, 6.633, BRONZE)
            for k in range(10):
                block(g, -0.28, 0, 19.579 + k * 0.726, 3.667, 0.093, 0.067, BRONZE)
            for s in (-1, 1):
                block(g, -0.229, s * 2.145, 18.971, 0.286, 0.416, 7.48, ASH)
                g.rail((-0.562, 0, 27.962), (-0.562, s * 2.858, 26.462), 0.196, TRIM)
                for k in range(7):
                    t = k / 6
                    g.ball(
                        -0.717, s * (0.229 + 1.949 * t), 18.117 + 0.59 * t * t, 0.255, 0.242, 0.27, TRIM, 7, 4
                    )
            block(g, -0.321, 0, 18.86, 4.934, 0.584, 0.253, TRIM)
        for s in [-1, 1]:
            block(g, -0.009, s * 6.357, 17.212, 0.419, 0.283, 12.086, TRIM)
            for k in range(11):
                block(g, -0.021, s * 6.328, 2.21 + k * 1.14, 0.812, 0.32, 0.987, ASH)
        for k in range(16):
            a = k * tau / 16
            g.rail(
                (-0.448, 2.817 * cos(a), 36.182 + 2.817 * sin(a)),
                (-0.476, 3.239 * cos(a), 36.182 + 3.239 * sin(a)),
                0.102,
                TRIM,
            )
        for k in range(12):
            block(g, 1.51, 0, 40.178 + k * 0.46, 2.956, 1.041, 0.128, IRON)
        for s in [-1, 1]:
            g.rail((1.452, 0, 51.298), (1.452, 3.534 * s, 49.58), 0.203, TRIM)


def portico(f):
    for s in (-1, 1):
        for y in [3.081, 9.13, 14.455]:
            for d in (-1.146, 1.146):
                carved_neck(f, 0, (y + d) * s, 1.963, 13.446, 0.812)
        for y in [3.884, 10.46]:
            for d in (-1.061, 1.061):
                carved_neck(f, 0.571, (y + d) * s, 17.273, 11.902, 0.688)
    # Deeply coffered soffits above the door bays.
    for x in [1.324, 3.198]:
        for k in range(-7, 8):
            y = k * 1.869
            f.block(x, y, 15.282, 1.806, 1.806, 0.118, ASH)
            f.block(x, y, 15.238, 1.424, 1.424, 0.052, SHADE)
            f.block(x, y, 15.163, 1.214, 1.214, 0.082, TRIM)
            f.lathe(x, y, [(15.067, 0.088), (15.171, 0.229)], ASH, 8)
    for j in [-1, 0, 1]:
        for s in [-1, 1]:
            y = j * 9.625 + s * (1.14 if j == 0 else 0.94)
            for k in range(4):
                z = 2.391 + 1.824 * k
                for d in [-0.514, 0.514]:
                    block(f, 4.608, y + d, z, 0.079, 0.11, 1.422, BRONZE)
                for dz in [0.08, 1.29]:
                    block(f, 4.6, y, z + dz, 1.121, 0.113, 0.071, BRONZE)
            bezel(f, 4.467, y - 0.602 * s, 3.279, 0.146, 0.036, GILT, 10)
