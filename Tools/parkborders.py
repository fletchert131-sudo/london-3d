"""Summer borders in six mapped public gardens. See Tests/Gardens.md.

These are independent of the district tree pass. All leaves, flowers and
mulch use the existing non-colliding planting materials.
"""

from math import ceil, cos, pi, radians, sin, tau
from random import Random

import shapely as sh
from brockwell import bench
from district import clean, data
from fulham import Frame
from mesh import cap, pieces, plan, shell, tri
from shapely.affinity import affine_transform

MARY = Frame(-4669.82, 1957.73, radians(-15), 56561)
BATTERSEA = Frame(-5390.51, -3266.75, radians(27.53), 56562)
VICTORIA = Frame(3409.39, 3296.97, radians(10.73), 56563)
GREENWICH = Frame(5775.21, -4046.466, radians(34), 56564)
BROCKWELL = Frame(-1708.72, -6694.97, radians(31.81), 56565)
DUTCH = Frame(-8261.41, -856.58, radians(21.44), 56566)

CAMERAS = [
    MARY.view("Queen Mary’s Gardens", (24, -35, 46), (0, 1, 0.45), 49),
    MARY.view("The rose wheel", (1.25, -15.7, 1.82), (8.14, -12.14, 0.73), 51),
    BATTERSEA.view(
        "Battersea Old English Garden", (-13.97, -5.82, 1.82), (-25.3, -2.4, 0.974), 48
    ),
    VICTORIA.view(
        "Victoria Park borders", (9.465, 2.544, 1.80), (12.29, -3.9, 0.549), 44
    ),
    GREENWICH.view(
        "The Ranger’s House roses", (33.022, 0.089, 1.83), (24.763, -3.757, 0.669), 45
    ),
    BROCKWELL.view("Brockwell Walled Garden", (29, 18, 61), (0, 3, 0.2), 54),
    BROCKWELL.view("The garden pool", (-6.27, 12.97, 1.80), (2.42, 12.45, 0.69), 47),
    DUTCH.view(
        "Holland Park Dutch Garden", (-26.56, 7.826, 6.86), (-9.747, -0.166, 0.51), 45
    ),
]

# Source polygon and adjoining paths in the December district extract.
SITES = {
    MARY: (26747355, {125015935, 534497276}),
    BATTERSEA: (
        60698551,
        {
            60697849,
            60698546,
            60698547,
            60698548,
            60698550,
            60698552,
            60698553,
            83015973,
        },
    ),
    VICTORIA: (
        221542453,
        {
            221542452,
            221542454,
            221542455,
            221542456,
            221542458,
            221542459,
            531680571,
            531682875,
            531682876,
            531682877,
            531682879,
            531682881,
            531682882,
            531682883,
            531682884,
            531682885,
            542171111,
            576911740,
            937765766,
            1382566561,
        },
    ),
    GREENWICH: (
        288309856,
        {
            158042190,
            372520426,
            812443201,
            1066368097,
            1427731567,
            1427744850,
        },
    ),
    BROCKWELL: (
        317411464,
        {*range(132068377, 132068391), 317411463, 317411683, 1481405371},
    ),
    DUTCH: (
        1081006204,
        {
            27790291,
            58430210,
            58433267,
            58433268,
            58433271,
            58433273,
            78336686,
            78347345,
            78347354,
            78347363,
            78349014,
            542411283,
        },
    ),
}

# Additional trunk positions emitted by parkland.run within 2 m of the sites.
# Cut a collar around each. Giving the entire garden to district.CLEARANCE
# would delete the trees which already give these gardens their setting.
EXTRA = [
    (-4686.09, 1946.8),
    (-4681.21, 1948.85),
    (-4675.89, 1957.41),
    (-4654.9, 1971.28),
    (-4656.71, 1956.57),
    (-5356.01, -3257.29),
    (-5397.55, -3295),
    (-5374.22, -3232.14),
    (-5361.04, -3273.29),
    (-5409.65, -3291.93),
    (-5421.33, -3276.82),
    (-5395.98, -3294.17),
    (5757.07, -4036.19),
    (5748.98, -4026.83),
    (5772.48, -4007.85),
    (5785.15, -4069.12),
    (5791.17, -4052.68),
    (5768.22, -4002.49),
    (-8277.58, -871.29),
]
LEAF, CRIMSON, GOLD, CREAM, MAUVE, SOIL, YEW, LIME = range(42, 50)
PINK, VIOLET, BLUE = 224, 223, 225
BLOSSOM = (PINK, CREAM, CRIMSON, GOLD)
BORDER = (VIOLET, CREAM, MAUVE, BLUE)
ROCK = (MAUVE, GOLD, PINK, CREAM)


def local(f, p):
    return affine_transform(
        p,
        [
            f.c,
            f.s,
            -f.s,
            f.c,
            -f.c * f.x - f.s * f.y,
            f.s * f.x - f.c * f.y,
        ],
    )


def world(f, p):
    return affine_transform(p, [f.c, -f.s, f.s, f.c, f.x, f.y])


def disk(x, y, r):
    return sh.Point(x, y).buffer(r, quad_segs=12)


def spray(f, x, y, z, r, h, angle, length, level, key, lift=0.0):
    """A small forked shoot. Keep cutout area low for views across several beds."""
    u, v = r * cos(angle), r * sin(angle)
    tilt = sin(key * 2.19)
    reach = length - 0.111 * abs(tilt)
    ex, ey = x + reach * u, y + reach * v
    w = 0.318 + 0.072 * sin(key * 1.53)
    ez = z + h * level
    dz = 0.209 * tilt * h
    tri(
        f.p(x + 0.281 * u, y + 0.281 * v, z + h * lift),
        f.p(ex - w * v, ey + w * u, ez + dz),
        f.p(ex + w * v, ey - w * u, ez - dz),
        41,
        key,
    )


def crown(f, x, y, z, r, h, rng, material):
    """An opaque centre catches shadow behind the shorter, splayed leaf tips."""
    a = rng.random() * tau
    stone = material == 173
    belt, base = [], []
    for j in range(6):
        b = a + j * pi / 3
        u, v = r * cos(b) * rng.uniform(0.8, 1), r * sin(b) * rng.uniform(0.76, 1)
        rise = rng.uniform(0.43, 0.79)
        if stone:
            belt.append(f.p(x + u, y + v, z + rise * h))
            base.append(f.p(x + 0.68 * u, y + 0.68 * v, z))
        else:
            belt.append(
                f.p(x + 0.739 * u, y + 0.739 * v, z + (0.098 + 0.81 * rise) * h)
            )
    peak = f.p(
        x + 0.11 * r * cos(a), y + 0.11 * r * sin(a), z + h * (1 if stone else 0.82)
    )
    if stone:
        shell(base, belt, 175, f.k)
    else:
        foot = f.p(x, y, z + 0.015 * h)
        for j in range(6):
            tri(foot, belt[j - 1], belt[j], YEW, f.k)
    for j in range(6):
        tri(belt[j - 1], belt[j], peak, material if stone else LEAF, f.k)
    if stone:
        return
    key = int(a * 10231)
    # Offset each shoot along a shoulder, so the leaves sprout above,
    # across and over the edges of the plant instead of meeting in a fan.
    count = 4 if r < 0.45 else 2
    for j in range(count):
        t, b = j / (count - 1), a + 2.4 * j
        u, v = x + 0.447 * r * cos(b), y + 0.447 * r * sin(b)
        heading = b + 1.18 * sin(7.93 * j + a)
        spray(
            f,
            u,
            v,
            z,
            0.478 * r,
            0.634 * h,
            heading,
            0.852,
            0.517 + 0.723 * t,
            key + j,
            0.512 + 0.371 * t,
        )


def flower(f, x, y, z, size, a, mat, full):
    """A cupped flower with a turned outer rim and shorter overlapping inner petals."""
    # The extra garden petal colours share the non-solid flower material.
    key = f.k
    if mat in (VIOLET, PINK, BLUE):
        key, mat = 56567 + mat - VIOLET, MAUVE
    phase = 2.57 * x + 7.62 * y + 5.12 * z
    size *= 0.748 + 0.114 * cos(phase)
    tilt = 0.424 * sin(phase * 1.87)
    base = f.p(x, y, z - 0.51 * size)

    def rim(b, reach, height):
        r = reach * size
        return f.p(
            x + r * cos(b), y + r * sin(b), z + size * height + r * tilt * cos(b - a)
        )

    if not full:
        lip = [
            rim(
                a + j * tau / 4,
                0.94 + 0.123 * cos(phase + j),
                0.29 + 0.22 * sin(a + 2 * j),
            )
            for j in range(4)
        ]
        for j in range(4):
            tri(base, lip[j - 1], lip[j], mat, key)
        return
    for j in range(6):
        b = a + tau * j / 6
        height = 0.243 + 0.178 * sin(b * 3.23 + phase)
        l = rim(b - 0.721, 0.624, height + 0.109)
        m = rim(b - 0.412, 0.86, height + 0.076)
        n = rim(b - 0.127, 1.012, height + 0.038)
        o = rim(b + 0.317, 0.95, height - 0.076)
        r = rim(b + 0.624, 0.741, height + 0.039)
        tri(base, l, m, mat, key)
        tri(base, m, n, mat, key)
        tri(base, n, o, mat, key)
        tri(base, o, r, mat, key)
    middle = f.p(x, y, z - 0.127 * size)
    for j in range(4):
        b = a + 0.36 + j * pi / 2
        u = rim(b - 0.96, 0.34, 0.394)
        v = rim(b, 0.621, 0.54 + 0.079 * cos(phase + j))
        w = rim(b + 0.823, 0.415, 0.419)
        fold = rim(b - 0.557, 0.57, 0.559 + 0.072 * sin(phase + j))
        tri(middle, u, fold, mat, key)
        tri(middle, fold, v, mat, key)
        tri(middle, v, w, mat, key)
    tri(
        rim(a, 0.234, 0.265),
        rim(a + 2.17, 0.271, 0.439),
        rim(a + 4.11, 0.198, 0.514),
        CREAM if mat == GOLD or key == 56568 else GOLD,
        f.k,
    )


def shrub(f, x, y, r, height, rng, mat, close, spike):
    """Compound foliage, with splayed stems bearing rosettes or narrow flower spikes."""
    h = height * rng.uniform(0.87, 1.12)
    z = 0.084
    crown(f, x, y, z, r, h * 0.84, rng, rng.choice((LIME, LEAF, LEAF, YEW)))
    a = rng.random() * tau
    key = int(a * 10231)
    for j in range(9 if close else 5):
        b = a + j * 2.4
        length = rng.uniform(0.452, 0.702)
        reach = rng.uniform(0.62, 0.979)
        u, v = r * cos(b), r * sin(b)
        # Tilted, overlapping leaf clusters around the shoulder are opaque.
        # Restrict the fine cutout tips to the silhouette and the bud stems.
        if not close:
            left = f.p(
                x + 0.54 * u - 0.245 * v,
                y + 0.54 * v + 0.245 * u,
                z + (0.22 + 0.17 * length) * h,
            )
            right = f.p(
                x + 0.59 * u + 0.323 * v,
                y + 0.59 * v - 0.323 * u,
                z + (0.24 + 0.27 * length) * h,
            )
            high = f.p(x + length * u, y + length * v, z + 0.924 * reach * h)
            mid = f.p(
                x + 0.758 * u, y + 0.758 * v, z + h * (0.394 + 0.152 * sin(3 * b))
            )
            tri(high, mid, left, LEAF, f.k)
            tri(high, right, mid, LEAF, f.k)
        else:
            # Two drooping leaflets turn away from the central shoot.
            # Keep them tucked inside the planting radius on both sides.
            for k in (-1, 0, 1):
                heading = b + k * 0.914 + 0.373 * sin(2 * b)
                ux, uy = r * cos(heading), r * sin(heading)
                x0, y0 = x + 0.49 * u, y + 0.49 * v
                start = z + h * (0.487 + 0.086 * sin(2 * b))
                z1 = z + h * (
                    (0.64 * reach + 0.175) if not k else 0.389 + 0.136 * cos(4 * b + k)
                )
                span = 0.359 + 0.079 * cos(k + 3 * b)
                end = (x0 + ux * span, y0 + uy * span, z1)
                mid = 0.67 * z1 + 0.33 * start + 0.069 * h
                f.plate(
                    (x0, y0, start),
                    (x0 + 0.208 * ux - 0.097 * uy, y0 + 0.208 * uy + 0.097 * ux, mid),
                    end,
                    (
                        x0 + 0.221 * ux + 0.107 * uy,
                        y0 + 0.221 * uy - 0.107 * ux,
                        mid - 0.087 * h,
                    ),
                    LEAF if not k else YEW,
                )
            px, py = x + 0.567 * u, y + 0.567 * v
            spray(
                f,
                px,
                py,
                z,
                0.391 * r,
                0.577 * h,
                b + 1.19,
                0.854,
                0.789 + 0.289 * cos(2 * b),
                key + j + 16,
                0.918,
            )
            if j % 3 == 0:
                spray(
                    f,
                    px,
                    py,
                    z,
                    0.351 * r,
                    0.396 * h,
                    b - 0.891,
                    0.842,
                    1.21 + 0.327 * sin(2 * b),
                    key + j + 27,
                    0.85,
                )

    if spike:
        for j in range(3 if close else 2):
            b = a + 2.4 * j
            u, v = x + 0.34 * r * cos(b), y + 0.34 * r * sin(b)
            top = z + h * rng.uniform(1.18, 1.76)
            dx, dy = 0.162 * r * cos(b), 0.162 * r * sin(b)
            f.plate(
                (u - 0.009, v, z + 0.37 * h),
                (u + 0.009, v, z + 0.37 * h),
                (u + dx + 0.004, v + dy, top),
                (u + dx - 0.004, v + dy, top),
                LEAF,
            )
            if close:
                for k in range(2):
                    t = 0.427 + 0.135 * k
                    px, py, pz = (
                        u + dx * t,
                        v + dy * t,
                        z + 0.37 * h + t * (top - z - 0.37 * h),
                    )
                    spray(
                        f,
                        px,
                        py,
                        pz,
                        0.25 * r,
                        0.22 * h,
                        b + 2.4 * k,
                        0.756,
                        0.78,
                        key + j * 4 + k,
                    )
            for k in range(5 if close else 3):
                span = 0.034 + 0.006 * k
                t = 1 - k * (0.059 if close else 0.083)
                q = b + 2.4 * k
                flower(
                    f,
                    u + dx * t + 0.017 * cos(q),
                    v + dy * t + 0.017 * sin(q),
                    z + 0.37 * h + t * (top - z - 0.37 * h),
                    span,
                    q,
                    mat,
                    False,
                )
        return
    for j in range(6 if close else 4):
        b = a + 2.4 * j
        c = r * rng.uniform(0.21, 0.649)
        u, v = x + c * cos(b), y + c * sin(b)
        peak = z + h * (rng.uniform(0.938, 1.17) - 0.346 * c / r)
        size = r * rng.uniform(0.129, 0.209)
        # The stem leans outwards from the crown. Short shoots sit below each bud.
        dx, dy = 0.009 * cos(b), 0.009 * sin(b)
        f.plate(
            (x + 0.47 * (u - x) - dy, y + 0.47 * (v - y) + dx, z + 0.367 * h),
            (x + 0.47 * (u - x) + dy, y + 0.47 * (v - y) - dx, z + 0.367 * h),
            (u + 0.61 * dy, v - 0.61 * dx, peak),
            (u - 0.61 * dy, v + 0.61 * dx, peak),
            LEAF,
        )
        if close:
            s = 1 if j % 2 else -1
            spray(
                f,
                u,
                v,
                peak - 0.143 * h,
                0.292 * r,
                0.134 * h,
                b + s * 1.479,
                0.84,
                0.327,
                key + 2 * j + s,
            )
        flower(f, u, v, peak, size, b, mat, close)
        if close and j % 2 == 1:
            # A half-open neighbouring bud on a short fork.
            dx, dy = -0.792 * size * sin(b), 0.792 * size * cos(b)
            f.plate(
                (u - 0.006, v, peak - 0.135 * h),
                (u + 0.006, v, peak - 0.135 * h),
                (u + dx + 0.004, v + dy, peak + 0.019),
                (u + dx - 0.004, v + dy, peak + 0.019),
                LEAF,
            )
            flower(f, u + dx, v + dy, peak + 0.019, 0.632 * size, b + 1.33, mat, False)


class Garden:
    def __init__(self, f, plots, paths, trunks, masonry, pond):
        uid, links = SITES[f]
        self.f, self.rng = f, Random(uid)
        self.site = local(f, plots[uid])
        cut = [p for i, p in paths if i in links]
        cut.extend(g for g in masonry if plots[uid].distance(g) < 2)
        cut.extend(q.buffer(0.95) for q in trunks if plots[uid].distance(q) < 2)
        if f is BATTERSEA:
            cut.append(pond.buffer(0.32))
        self.land = self.site.buffer(-0.27).difference(local(f, sh.union_all(cut)))
        self.boundary = self.land
        self.eyes = [p[:2] for _, p, _, _ in CAMERAS if p[2] < 7]
        self.safe = {}

    def patch(self, shape, colour, z):
        for p in pieces(world(self.f, sh.set_precision(shape.simplify(0.026), 0.008))):
            cap(plan(p, z), colour, self.f.k)

    def plot(self, shape, palette, height=0.66, step=0.889, spires=False, offset=0):
        """Stagger rows and group colours by drift, leaving turf around the plot."""
        f, rng = self.f, self.rng
        p = self.land.intersection(shape).buffer(-0.073).buffer(0.069)
        p = sh.union_all(
            [
                part
                for part in pieces(p)
                if part.area > 0.49 and not part.buffer(-step * 0.367).is_empty
            ]
        )
        if p.is_empty or p.area < 0.53:
            return
        r = step * 0.631
        self.patch(p, SOIL, 0.083)
        self.land = self.land.difference(p.buffer(0.063))
        interior = p.buffer(-0.35 * step)
        if r not in self.safe:
            self.safe[r] = self.boundary.buffer(-r - 0.026)
            sh.prepare(self.safe[r])
        safe = self.safe[r]
        sh.prepare(interior)
        x0, y0, x1, y1 = p.bounds
        rows = max(1, round((y1 - y0) / (0.875 * step)))
        cols = max(1, round((x1 - x0) / step))
        for j in range(rows):
            y = y0 + (j + 0.5) * (y1 - y0) / rows
            for i in range(cols):
                u = x0 + (i + 0.305 + 0.398 * (j % 2)) * (x1 - x0) / cols
                x = u + step * rng.uniform(-0.074, 0.074)
                v = y + step * rng.uniform(-0.091, 0.091)
                if not (sh.contains_xy(interior, x, v) and sh.contains_xy(safe, x, v)):
                    continue
                ox, oy, _ = f.p(x, v, 0)
                detail = any(
                    (ox - u) ** 2 + (oy - w) ** 2 < 110.25 for u, w in self.eyes
                )
                group = (
                    int((x + 1.14 * sin(v * 0.662)) / 2.96) + int(v / 2.982) + offset
                )
                mat = palette[group % len(palette)]
                shrub(f, x, v, r, height, rng, mat, detail, spires and group % 3 != 1)

    def hedge(self, shape, height):
        f = self.f
        hedge = self.land.intersection(shape)
        for p in pieces(hedge.buffer(-0.097).buffer(0.091).simplify(0.072)):
            if p.area < 0.29:
                continue
            poly = world(f, p)
            for a, b in zip(plan(poly, 0.042), plan(poly, height)):
                shell(a, b, YEW, f.k)
            cap(plan(poly, height), LEAF, f.k)
            for j in range(ceil(p.exterior.length / 0.39)):
                q = p.exterior.interpolate(j * 0.39)
                x, y = q.x, q.y
                a = self.rng.random() * pi
                spray(f, x, y, height - 0.091, 0.119, 0.148, a, 0.764, 0.863, 363 + j)

        self.land = self.land.difference(hedge.buffer(0.134))


def arc(cx, cy, ri, ro, a, b):
    n = max(10, ceil(abs(a - b) * ro / 1.26))

    def ring(r, j):
        u = a + (b - a) * j / n
        return cx + r * cos(u), cy + r * sin(u)

    return sh.Polygon(
        [ring(ri, j) for j in range(n + 1)] + [ring(ro, j) for j in range(n, -1, -1)]
    )


def rose_chains(garden):
    """Paired runs of climbers on sagging chains, broken either side of the walk."""
    f = garden.f
    for side in (-1, 1):
        posts = []
        for j in range(12):
            a = 0.145 + (pi - 0.29) * j / 11
            x, y = 0.95 + side * 17.62 * sin(a), 17.62 * cos(a)
            if not garden.boundary.contains(disk(x, y, 0.37)):
                posts.append(None)
                continue
            posts.append((x, y))
            f.b(x, y, 0.034, 0.238, 0.239, 2.774, 173)
            f.b(x, y, 0.062, 0.325, 0.326, 0.324, 171)
            f.b(x, y, 2.794, 0.314, 0.311, 0.099, 171)
            f.b(x, y, 2.884, 0.186, 0.185, 0.093, 173)
            # Rambling stems wind up to the chains.
            old = x, y, 0.058
            for k in range(5):
                u, v = x + 0.133 * cos(k * 2.09), y + 0.133 * sin(k * 2.09)
                z = 0.427 + k * 0.44
                f.bar(old, (u, v, z), 0.031, 47)
                crown(f, u, v, z - 0.166, 0.187, 0.307, garden.rng, LEAF)
                if k % 2:
                    flower(f, u, v, z + 0.128, 0.063, k, CREAM, True)
                # Flowering side shoots spiral up the stone posts.
                for n in range(6):
                    b = k * 2.09 + n * 0.391
                    px, py, pz = x + 0.169 * cos(b), y + 0.169 * sin(b), z + 0.065 * n
                    spray(
                        f, px, py, pz, 0.154, 0.197, b + 0.94, 0.834, 0.756, 337 * k + n
                    )
                    spray(
                        f,
                        px,
                        py,
                        pz,
                        0.158,
                        0.142,
                        b - 0.83,
                        0.874,
                        -0.424,
                        541 * k + n,
                    )
                    if n == 3 and k % 2:
                        flower(
                            f,
                            px + 0.067 * cos(b),
                            py + 0.067 * sin(b),
                            pz + 0.08,
                            0.055,
                            b,
                            PINK,
                            True,
                        )
                for n in range(7):
                    b = k * 2.09 + 1.083 * n
                    shoot = z - 0.105 + 0.044 * n
                    spray(
                        f,
                        u,
                        v,
                        shoot,
                        0.181,
                        0.182,
                        b,
                        0.88,
                        0.271 + 0.725 * sin(b),
                        133 * k + n,
                    )
                old = u, v, z
        for j, b in enumerate(posts[1:]):
            a = posts[j]
            if (
                not a
                or not b
                or not garden.boundary.contains(sh.LineString([a, b]).buffer(0.214))
            ):
                continue
            for row in range(2):
                prev = (a[0], a[1], 2.743 - row * 0.491)
                for j in range(1, 13):
                    t = j / 12
                    x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                    z = 2.743 - 0.491 * row - 2.524 * t * (1 - t)
                    f.bar(prev, (x, y, z), 0.034, 204)
                    prev = (x, y, z)

                    # Follow the sagging chain with smaller leaflets and occasional
                    # loose trusses. Leave a few lengths of the metal exposed.
                    phi = 3.268 * x + 4.172 * y + 5.86 * j
                    for k in range(3):
                        t = (j - 0.25 * k - 0.205) / 12
                        px = a[0] + (b[0] - a[0]) * t
                        py = a[1] + (b[1] - a[1]) * t
                        pz = 2.743 - 0.491 * row - 2.524 * t * (1 - t)
                        if row or sin(phi + 1.31 * k) > 0.021:
                            for q in range(2):
                                angle = phi + 2.4 * q + 3.14 * k
                                spray(
                                    f,
                                    px,
                                    py,
                                    pz - 0.018,
                                    0.184,
                                    0.216,
                                    angle,
                                    0.922,
                                    0.117 + 0.874 * sin(angle),
                                    int(101 * phi) + q + 3 * k,
                                )
                    if row or sin(phi) > 0.01:
                        for k in range(4 if row else 3):
                            angle = phi + 2.4 * k
                            spray(
                                f,
                                x,
                                y,
                                z - 0.05,
                                0.192,
                                0.243,
                                angle,
                                0.86,
                                0.33 + 0.61 * cos(angle + phi),
                                int(1011 * phi) + k,
                            )
                        if sin(phi * 1.21) > 0.19:
                            flower(
                                f,
                                x + 0.071 * cos(phi),
                                y + 0.071 * sin(phi),
                                z + 0.078,
                                0.061,
                                phi,
                                PINK if row else CREAM,
                                True,
                            )
                    if row and j % 2 == 0:
                        crown(f, x, y, z - 0.118, 0.189, 0.226, garden.rng, LEAF)
                        flower(f, x + 0.03, y - 0.064, z + 0.099, 0.073, j, PINK, True)


def queen_mary(garden):
    # The paths at 109 mm overlap the circular walk at 72 mm. The
    # planting setback leaves a strip of turf if applied to the walk.
    garden.patch(
        disk(0.95, 0, 6.748).difference(disk(0.95, 0, 4.82)).intersection(garden.site),
        40,
        0.072,
    )
    rose_chains(garden)
    colours = (PINK, CRIMSON, CREAM, GOLD, CRIMSON, PINK, MAUVE, CREAM)
    for j in range(16):
        angle = -pi / 2 + j * pi / 8
        bed = arc(0.95, 0, 8.42, 15.411, angle + 0.062, angle + pi / 8 - 0.062)
        garden.plot(bed, [colours[j % 8]], 0.782, 0.98)
        bed = arc(0.95, 0, 18.74, 21.386, angle + 0.037, angle + pi / 8 - 0.037)
        garden.plot(bed, [colours[(j + 3) % 8]], 0.826, 1.084)
    for side in (0, pi):
        garden.hedge(arc(0.95, 0, 23.682, 24.708, side - 1.31, side + 1.31), 0.992)


def battersea(garden):
    # Keep the central mapped pond and its existing water surface.
    garden.hedge(sh.box(-32, -20, 32, 20).difference(sh.box(-31, -19, 31, 19)), 1.47)
    garden.hedge(
        sh.box(-14.1, -10.35, 10, 8.38).difference(sh.box(-13.5, -9.88, 9.39, 7.791)),
        0.426,
    )
    for i, p in enumerate(
        [
            sh.box(-14.74, 4.13, 10.163, 8.34),
            sh.box(-14.742, -10.3, 10.59, -6.663),
            sh.box(-25.853, -9.964, -22.231, 9.023),
            sh.box(-20.167, -9.471, -16.7, 9.051),
            sh.box(12.59, -10.64, 19.903, 9.382),
            sh.box(20.53, -14.997, 23.9, 14.86),
            sh.box(-14.68, 10.74, 10.376, 13.666),
        ]
    ):
        garden.plot(
            p,
            BORDER if i % 3 != 2 else (CREAM, PINK, MAUVE),
            0.761 if i % 2 else 0.61,
            0.813,
            True,
            i,
        )
    # Timber uprights with a light lattice behind the taller drifts.
    f = garden.f
    for x in (-23.99, -18.968):
        for j in range(5):
            y = -7.54 + j * 3.595
            f.b(x, y, 0.078, 0.121, 0.123, 2.357, 180)
            f.b(x, y, 2.438, 1.16, 0.117, 0.118, 180)
        for s in (-1, 1):
            f.b(x + s * 0.314, -0.354, 2.348, 0.098, 15.4, 0.146, 180)
        for j in range(20):
            f.b(x, -7.17 + j * 0.716, 2.514, 0.937, 0.072, 0.085, 180)
            if j % 5 != 2:
                crown(f, x, -7.17 + j * 0.716, 2.356, 0.418, 0.462, garden.rng, LEAF)


def victoria(garden):
    # Keep a lawn between the two clipped runs and the hub at the south end.
    garden.hedge(
        garden.site.buffer(-0.362).difference(garden.site.buffer(-1.436)), 1.277
    )
    for s in (-1, 1):
        garden.hedge(sh.box(14.74 * s, -7.74, 15.484 * s, 10.37), 0.858)
        garden.plot(
            sh.box(6.106 * s, -8.408, 9.117 * s, 10.366), BORDER, 0.78, 0.751, True
        )
        garden.plot(
            sh.box(10.203 * s, -8.337, 14.52 * s, 10.5), ROCK, 0.649, 0.862, True
        )
    for j in range(4):
        a = j * pi / 2
        garden.plot(
            arc(0, 12.47, 4.815, 7.824, a + 0.096, a + pi / 2 - 0.096),
            BORDER,
            0.576,
            0.743,
            True,
        )
        garden.plot(
            arc(0, 12.47, 11.312, 15.164, a + 0.167, a + pi / 2 - 0.167),
            BLOSSOM,
            0.71,
            0.946,
        )
        garden.plot(
            arc(0, -10.14, 11.8, 15.33, a + 0.168, a + pi / 2 - 0.168),
            BLOSSOM,
            0.658,
            0.899,
        )
    garden.plot(disk(0.094, -10.094, 3.056), (PINK, CREAM), 0.913, 0.746)


def climbing_rose(garden, x, y, mat):
    """Tapered steel obelisk with a sequence of short rambling stems."""
    f = garden.f.at(x, y, pi / 4)
    rng = garden.rng
    for j in range(4):
        g = f.at(0, 0, j * pi / 2)
        g.bar((-0.441, -0.441, 0.017), (-0.167, -0.167, 2.204), 0.031, 181)
        g.bar((-0.167, -0.167, 2.204), (0, 0, 2.559), 0.026, 181)
        for i in range(4):
            z = 0.464 + i * 0.572
            r = 0.441 - 0.125 * z
            g.bar((-r, -r, z), (r, -r, z), 0.029, 181)
        for i in range(2):
            u, v = 0.442 + i * 0.893, 1.335 + i * 0.893
            l, r = 0.441 - 0.125 * u, 0.441 - 0.125 * v
            g.bar((-l, -l, u), (r, -r, v), 0.019, 181)
            g.bar((l, -l, u), (-r, -r, v), 0.019, 181)
    prev = (0.164, 0.021, 0.056)
    for j in range(10):
        a = j * 0.84
        r = 0.48 - 0.026 * j
        x, y, z = r * cos(a), r * sin(a), 0.237 + j * 0.205
        f.bar(prev, (x, y, z), 0.031, 47)
        crown(f, x, y, z - 0.11, 0.244, 0.288, rng, LEAF)
        flower(f, x + 0.049, y, z + 0.162, 0.062, a, mat, True)
        flower(f, x - 0.064, y + 0.053, z + 0.124, 0.058, 0.32 + a, mat, False)
        prev = x, y, z
    f.b(0, 0, 2.531, 0.082, 0.082, 0.124, 166)


def greenwich(garden, plots):
    # The grass outlines interlock with the formal beds. Keep the meadow on
    # the west (behind the house) out of the bedding plan.
    grass = sh.union_all(
        [
            local(garden.f, plots[i])
            for i in (
                1013873650,
                1427731552,
                1427731564,
                1427731565,
                1427764751,
            )
        ]
    )
    for a, b in ((0.176, 1.476), (-1.493, -0.188)):
        garden.hedge(arc(0.12, -1.84, 48.26, 49.64, a, b), 1.286)
    for s in (-1, 1):
        for j, x in enumerate((15.66, 27.56, 41)):
            y = s * 3.266
            if garden.boundary.contains(disk(x, y, 0.851)):
                climbing_rose(garden, x, y, (CREAM, PINK, CRIMSON)[j])
        inner = sh.box(2.83, s * 1.48, 51, s * 10.155).difference(grass)
        garden.plot(inner, (CREAM, PINK, CREAM, MAUVE), 0.668, 0.926)
        outer = sh.box(3.16, s * 10.106, 48.56, s * 47.439).difference(grass)
        # Plant the front of the urn-shaped forms in crescents around the walk.
        ring = disk(0, -1.83, 36.94).difference(disk(0, -1.83, 28.17))
        garden.plot(outer.intersection(ring), (CREAM, GOLD, PINK), 0.635, 0.967)
        for j in (0, 1):
            a = 0.426 + j * 0.571
            band = arc(0.24, -1.86, 12.38, 26.913, s * (a - 0.083), s * (a + 0.107))
            garden.plot(outer.intersection(band), BORDER, 0.697, 0.91, True)
        # Timber seats along the quieter outside of the sweep.
        for j in range(3):
            a = s * (0.386 + 0.425 * j)
            x, y = 45.281 * cos(a), 45.281 * sin(a) - 1.84
            if not garden.boundary.contains(disk(x, y, 1.231)):
                continue
            f = garden.f.at(x, y, a - pi / 2)
            for h in range(5):
                f.b(0, -0.224 + h * 0.106, 0.468, 1.836, 0.084, 0.046, 186)
            for t in (-1, 1):
                f.b(t * 0.719, 0.096, 0.014, 0.094, 0.13, 0.49, 180)
                f.b(t * 0.719, -0.229, 0.014, 0.086, 0.093, 0.47, 180)
                f.b(t * 0.719, 0.188, 0.488, 0.093, 0.106, 0.541, 180)
            for n in range(14):
                f.b(-0.809 + 0.124 * n, 0.22, 0.509, 0.079, 0.05, 0.412, 186)
            f.b(0, 0.218, 0.917, 1.864, 0.086, 0.151, 186)


def rushes(f, x, y, z, height, rng):
    for i in range(23):
        a = i * 2.4
        reach = rng.uniform(0.069, 0.296)
        h = height * rng.uniform(0.596, 1.032)
        w = rng.uniform(0.016, 0.041)
        u, v = reach * cos(a), reach * sin(a)
        p = f.p(x + 0.3 * u, y + 0.3 * v, z)
        q = f.p(x + u - 0.2 * v, y + v + 0.2 * u, z + h * 0.74)
        t = f.p(x + u * 1.39, y + v * 1.39, z + h)
        a, b = (
            f.p(x + u - w * sin(a), y + v + w * cos(a), z + h * 0.644),
            f.p(x + u + w * sin(a), y + v - w * cos(a), z + h * 0.644),
        )
        tri(p, a, b, LEAF, f.k)
        tri(a, b, q, LEAF, f.k)
        tri(q, b, t, LIME, f.k)


def pool(garden, cx, cy):
    """A ring of reeds around the island and a thin iron guard."""
    f, rng = garden.f, garden.rng
    pond = disk(cx, cy, 2.389)
    cap(plan(world(f, pond), 0.197), 229, 60041)
    garden.patch(disk(cx, cy, 2.876).difference(pond), SOIL, 0.132)
    garden.patch(disk(cx, cy, 0.695), SOIL, 0.317)
    for j in range(48):
        a, b = tau * j / 48, tau * (j + 1) / 48
        g = f.at(cx + 2.479 * cos(a), cy + 2.479 * sin(a), a)
        g.b(0, 0, 0.062, 0.293, 0.329, 0.139, 173)
        if j % 3 != 1:
            rushes(g, 0.041, 0, 0.172, rng.uniform(0.29, 0.588), rng)
        for z in (0.218, 0.787):
            f.bar(
                (cx + 2.948 * cos(a), cy + 2.948 * sin(a), z),
                (cx + 2.948 * cos(b), cy + 2.948 * sin(b), z),
                0.028,
                204,
            )
        for phi in (a, (a + b) * 0.5):
            h = 0.812 if j % 4 else 0.907
            r = 0.018 if j % 4 else 0.047
            f.b(cx + 2.948 * cos(phi), cy + 2.948 * sin(phi), 0.047, r, r, h, 204)
        if j % 3 == 0:
            x, y = cx + 0.661 * cos(a), cy + 0.661 * sin(a)
            crown(f, x, y, 0.19, 0.225, rng.uniform(0.18, 0.327), rng, 173)
            rushes(
                f,
                cx + 0.423 * cos(a),
                cy + 0.423 * sin(a),
                0.309,
                rng.uniform(0.43, 0.812),
                rng,
            )
    for j in range(6):
        a = j * 2.4
        rushes(f, cx + 0.17 * cos(a), cy + 0.17 * sin(a), 0.285, 0.812, rng)
    seats = []
    for angle in (22, 76, 105, 152, 204, 286, 334):
        a = radians(angle)
        x, y = cx + 7.677 * cos(a), cy + 7.677 * sin(a)
        q = f.at(x, y, a - pi / 2)
        pad = q.outline(
            [(-1.062, -0.493), (1.062, -0.493), (1.062, 0.508), (-1.062, 0.508)]
        )
        pad = local(f, pad)
        if garden.boundary.contains(pad):
            q.flat(0, 0, 0.14, 2.124, 1, 40)
            bench(q)
            seats.append(pad.buffer(0.51))
    return sh.union_all([disk(cx, cy, 3.06), *seats])


def clipped(garden, x, y, r, h):
    """Barrel-shaped clipped yew with a rounded shoulder and dense small leaves."""
    f = garden.f
    p = disk(x, y, r + 0.175)
    if not garden.land.contains(p):
        return
    garden.land = garden.land.difference(p)
    rows = []
    for z, rad in (
        (0.034, 0.56),
        (0.16, 0.86),
        (0.764, 0.992),
        (0.927, 0.941),
        (0.987, 0.805),
    ):
        rows.append(
            [
                f.p(
                    x + r * rad * cos(tau * j / 12),
                    y + r * rad * sin(tau * j / 12),
                    z * h,
                )
                for j in range(12)
            ]
        )
    for k, b in enumerate(rows[1:]):
        a = rows[k]
        shell(a, b, YEW if k < 2 else LEAF, f.k)
    cap([rows[-1]], LEAF, f.k)
    for j in range(46):
        t = 2.4 * j
        q = f.at(x + 0.98 * r * cos(t), y + 0.98 * r * sin(t), t)
        z = (0.263 + 0.654 * garden.rng.random()) * h
        q.plate(
            (-0.14, -0.096, z - 0.08),
            (0.048, -0.096, z),
            (0.09, 0, z + 0.109),
            (-0.069, 0.09, z),
            LEAF if j % 3 else YEW,
        )


def brockwell(garden):
    f = garden.f
    # Fit the low circular coping within the small mapped path loop.
    cx, cy = 1.239, 12.602
    seats = pool(garden, cx, cy)
    # The wall follows the surveyed garden outline and breaks for the gates.
    rim = garden.site.buffer(-0.463, join_style="mitre")
    rim = rim.difference(rim.buffer(-0.379, join_style="mitre"))
    for p in pieces(rim.intersection(garden.land).simplify(0.04)):
        wall = world(f, p)
        for a, b in zip(plan(wall, 0.031), plan(wall, 2.177)):
            shell(a, b, 196, f.k)
        cap(plan(wall, 2.177), 200, f.k)
        coping = wall.buffer(0.045, join_style="mitre")
        for a, b in zip(plan(coping, 2.173), plan(coping, 2.279)):
            shell(a, b, 173, f.k)
        cap(plan(coping, 2.279), 171, f.k)
    garden.land = garden.land.intersection(garden.site.buffer(-1.04)).difference(seats)
    for i, (x, y) in enumerate(
        (
            (-6.1, 16.101),
            (9.832, 16.197),
            (-10.254, 8.76),
            (10.287, 9.887),
            (0.75, 20.065),
            (-9.331, 27.713),
            (9.751, 26.853),
            (-9.618, -6.413),
            (9.366, -5.822),
            (-9.33, -24.603),
            (9.271, -22.472),
        )
    ):
        clipped(garden, x, y, 0.708, 1.63 + 0.133 * (i % 3))
    # Tapering yew runs stop before the central paths.
    for s in (-1, 1):
        garden.hedge(sh.box(18.961 * s, -23.78, 20.223 * s, 23.91), 1.813)
        garden.plot(
            sh.box(12.206 * s, -22.33, 16.119 * s, 26.216), ROCK, 0.691, 0.824, True
        )
    garden.plot(
        sh.box(-16, -27.8, 18, -21.114), (GOLD, CREAM, MAUVE), 0.564, 0.93, True
    )
    for j in range(6):
        a = j * pi / 3
        garden.plot(
            arc(cx, cy, 6.044, 11.613, a + 0.085, a + pi / 3 - 0.085),
            BLOSSOM,
            0.62,
            0.876,
        )
    for x, y in ((-6.31, -9.1), (7.53, -10.157), (-6.135, -1.17), (7.833, -1.114)):
        garden.plot(disk(x, y, 4.195), BORDER, 0.767, 0.838, True)


def dutch(garden):
    # The oblique cross walk divides two runs of clipped annual beds.
    for s in (-1, 1):
        for j, x in enumerate((-22.632, -16.477, -10.322, -4.167, 21.317, 27.472)):
            box = sh.box(x - 2.74, 2.132 * s, x + 2.74, 8.881 * s)
            garden.hedge(box.difference(box.buffer(-0.371, join_style="mitre")), 0.363)
            colours = (CRIMSON, GOLD, CREAM, MAUVE)
            garden.plot(
                box, [colours[(j + s) % 4], colours[(j + 1 + s) % 4]], 0.45, 0.747
            )
        garden.hedge(sh.box(-24.84, s * 9.72, 30.1, s * 10.517), 0.559)
    garden.hedge(disk(8.551, 0.707, 2.88).difference(disk(8.551, 0.707, 2.273)), 0.45)
    garden.plot(disk(8.551, 0.707, 2.24), (CRIMSON, CREAM), 0.57, 0.716)


def run():
    db = data()
    ids = {uid for uid, _ in SITES.values()} | {
        1013873650,
        1427731552,
        1427731564,
        1427731565,
        1427764751,
    }
    plots = {i: clean(r) for i, r, *_ in db["parks"] if i in ids}
    links = set().union(*(p for _, p in SITES.values()))
    paths = [
        (i, sh.LineString(q).buffer(w + 0.329, cap_style="square", join_style="mitre"))
        for i, q, w, *_ in db["roads"]
        if i in links
    ]
    trunks = [sh.Point(p) for p in EXTRA]
    for k, x, y, *_ in db["points"]:
        if k == "tree" and any(abs(x - f.x) < 99 and abs(y - f.y) < 99 for f in SITES):
            trunks.append(sh.Point(x, y))
    pond = next(clean(r) for i, r, *_ in db["water"] if i == 452117377)
    nearby = {53099372, 540879639, 1435712000, 1435712001, 317411466, 1481405370}
    masonry = [clean(r).buffer(0.62) for i, r, *_ in db["buildings"] if i in nearby]
    for f, build in (
        (MARY, queen_mary),
        (BATTERSEA, battersea),
        (VICTORIA, victoria),
        (GREENWICH, greenwich),
        (BROCKWELL, brockwell),
        (DUTCH, dutch),
    ):
        garden = Garden(f, plots, paths, trunks, masonry, pond)
        if f is GREENWICH:
            build(garden, plots)
        else:
            build(garden)
