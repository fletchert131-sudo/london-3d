"""Procedural, tileable shop interiors: paint(kind, variant, layer) -> RGBA."""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, S, PAD = 768, 384, 2, 12
FACE, FLAT = (1.18, 1, 0.78), (1, 1)
CYL = (0.36, 0.78, 1.45, 1.08, 0.72, 0.34)
METAL = (0.55, 1.35, 0.82, 1.65, 0.9, 0.42)
BALL = (1.5, 1.15, 0.82, 0.42)
FOLDS = (0.5, 1.02, 0.68, 1.2, 0.72, 1.08, 0.62, 1, 0.46)
BRASS, STEEL, DARK = (196, 142, 66), (158, 164, 166), (36, 30, 28)
CREAM, WARM, LEAF = (232, 218, 192), (255, 222, 164), (66, 104, 58)
CRUST, ZINC, WICKER = (196, 122, 52), (136, 146, 148), (164, 112, 62)

# wall, timber, accent for each variant
ROOMS = [
    (((40, 70, 61), (118, 71, 40), (198, 92, 52)), ((48, 62, 86), (170, 119, 70), (216, 160, 64))),
    (((66, 42, 36), (126, 73, 39), (38, 88, 90)), ((44, 66, 63), (98, 56, 34), (192, 121, 49))),
    (((178, 162, 142), (94, 60, 40), (154, 67, 47)), ((74, 82, 80), (152, 109, 71), (198, 150, 84))),
    (((68, 30, 32), (100, 50, 28), (142, 30, 45)), ((26, 58, 54), (86, 48, 29), (25, 98, 90))),
    (((194, 169, 133), (160, 104, 57), (62, 100, 94)), ((72, 95, 101), (140, 84, 43), (207, 143, 67))),
    (((206, 194, 177), (188, 150, 109), (66, 100, 88)), ((184, 195, 189), (122, 80, 54), (188, 106, 90))),
    (((68, 88, 73), (124, 86, 53), (208, 105, 112)), ((151, 143, 125), (98, 72, 51), (224, 157, 73))),
    (((88, 36, 34), (86, 47, 29), (160, 46, 44)), ((42, 63, 76), (106, 63, 37), (188, 123, 57))),
]
GOODS = [
    [(186, 84, 46), (38, 62, 58), (222, 196, 150), (46, 38, 36)],
    [
        (136, 38, 34),
        (28, 72, 82),
        (198, 142, 58),
        (46, 76, 52),
        (222, 204, 168),
        (62, 44, 78),
        (184, 88, 42),
    ],
    [(176, 126, 78), (54, 62, 74), (128, 44, 40), (206, 190, 164), (78, 88, 68)],
    [(186, 98, 30), (44, 98, 58), (208, 158, 66), (132, 40, 32), (150, 178, 170)],
    [(204, 130, 56), (178, 100, 42), (222, 160, 84)],
    [(176, 98, 36), (228, 206, 190), (76, 112, 100), (206, 146, 134), (238, 230, 214)],
    [(212, 98, 112), (238, 186, 84), (236, 222, 204), (150, 88, 142), (222, 120, 66)],
    [(48, 76, 48), (104, 30, 36), (62, 48, 34), (188, 150, 78)],
]


def tint(c, k):
    return tuple(np.clip(np.multiply(c, k), 0, 255))


def smooth(p, n=6):
    """Catmull-Rom curve through the control points."""
    p = np.asarray(p, float)
    q = np.vstack((2 * p[0] - p[1], p, 2 * p[-1] - p[-2]))
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    seg = [
        0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)
        for a, b, c, d in zip(q, q[1:], q[2:], q[3:])
    ]
    return np.vstack(seg + [p[-1:]])


class Art:
    """Premultiplied canvas; shapes wrap in x and shadows only touch painted pixels."""

    def __init__(self, seed):
        self.px = np.zeros((H * S, W * S, 4), np.float32)
        self.r = np.random.default_rng(seed)
        self.lights = []

    def pick(self, seq):
        return seq[int(self.r.integers(len(seq)))]

    def poly(self, pts, c, prof=FACE, ax="y", grain=0, a=1, bevel=0.7, drop=0.4):
        q = np.asarray(pts, float) * S
        lo = np.floor(q.min(0)).astype(int) - PAD
        w, h = (int(v) for v in np.ceil(q.max(0)).astype(int) + PAD - lo)
        top, end = max(lo[1], 0), min(lo[1] + h, H * S)
        if end <= top:
            return
        mask = Image.new("L", (w, h))
        ImageDraw.Draw(mask).polygon([tuple(v) for v in q - lo], fill=255)
        m, soft, shadow = (
            np.asarray(mask.filter(ImageFilter.GaussianBlur(b)), np.float32) / 255 for b in (0.6, S, 4)
        )
        y = np.clip((np.arange(h) - PAD) / (h - 2 * PAD), 0, 1)[:, None]
        x = np.clip((np.arange(w) - PAD) / (w - 2 * PAD), 0, 1)[None]
        t = {"x": x, "y": y}.get(ax)
        if t is None:
            t = np.clip(np.hypot(x - 0.36, y - 0.3) / 0.85, 0, 1)
        tone = np.broadcast_to(np.interp(t, np.linspace(0, 1, len(prof)), prof), (h, w))
        if grain:
            streak = self.r.normal(size=(h, 1) if w > h else (1, w))
            tone = tone * (1 + grain * (streak + 0.4 * self.r.normal(size=(h, w))))
        gy, gx = np.gradient(soft)
        rgb = np.asarray(c) * tone[..., None]
        rgb = np.clip(rgb + (255 * bevel * (gy + 0.55 * gx))[..., None] * (1, 0.94, 0.84), 0, 255)
        src = np.dstack((rgb, np.full((h, w), 255.0)))
        rows = slice(top - lo[1], end - lo[1])
        cols = slice(-lo[0], W * S - lo[0]) if w > W * S else slice(None)
        idx = (np.arange(w) + lo[0])[cols] % (W * S)
        cell = self.px[top:end, idx]
        cell[..., :3] *= 1 - drop * a * np.roll(shadow, (5, 3), (0, 1))[rows, cols, None]
        k = m[rows, cols, None] * a
        self.px[top:end, idx] = cell * (1 - k) + src[rows, cols] * k

    def box(self, x, y, w, h, c, r=1, **k):
        r, pts = min(r, w / 2, h / 2), []
        for i, (cx, cy) in enumerate(
            ((x + r, y + r), (x + w - r, y + r), (x + w - r, y + h - r), (x + r, y + h - r))
        ):
            t = np.linspace(np.pi * (1 + i / 2), np.pi * (1.5 + i / 2), 5)
            pts += list(zip(cx + r * np.cos(t), cy + r * np.sin(t)))
        self.poly(pts, c, **k)

    def oval(self, x, y, rx, ry, c, prof=BALL, ax="r", **k):
        t = np.linspace(0, 2 * np.pi, 32, endpoint=False)
        self.poly(np.c_[x + rx * np.cos(t), y + ry * np.sin(t)], c, prof, ax, **k)

    def line(self, pts, w, c, **k):
        p = smooth(pts)
        d = np.gradient(p, axis=0)
        d /= np.hypot(*d.T)[:, None] + 1e-6
        n = np.c_[-d[:, 1], d[:, 0]] * w / 2
        self.poly(np.vstack((p + n, (p - n)[::-1])), c, **k)

    def lathe(self, x, y, pr, c, prof=CYL, **k):
        p = smooth(pr)
        right = np.c_[x + p[:, 0], y - p[:, 1]]
        self.poly(np.vstack((right, np.c_[x - p[:, 0], y - p[:, 1]][::-1])), c, prof, "x", **k)

    def lamp_strip(self, x, y, w, k=0.55):
        self.box(x, y, w, 1.6, WARM, prof=FLAT, drop=0)
        self.lights.append((x + w / 2, y + 9, w * 0.55, 24, k))

    def finish(self, ambient, opaque):
        x, y = np.arange(W * S) / S, np.arange(H * S) / S
        gain = np.zeros((H * S, W * S), np.float32)
        for lx, ly, rx, ry, k in self.lights:
            dx = (x - lx + W / 2) % W - W / 2
            gain += k * np.outer(np.exp(-(((y - ly) / ry) ** 2)), np.exp(-((dx / rx) ** 2)))
        al = self.px[..., 3:]
        v = self.px[..., :3] / np.maximum(al, 1)
        v = v * (ambient * np.array((0.94, 1, 1.08)) + gain[..., None] * (1.1, 0.92, 0.68))
        v = np.where(v > 0.75, 0.75 + 0.25 * np.tanh((v - 0.75) / 0.25), v)
        out = np.dstack((v * 255 * (al > 0), np.full_like(al, 255) if opaque else al))
        out = Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))
        return out.resize((W, H), Image.Resampling.BOX)


# ---- merchandise -----------------------------------------------------------
def bottle(a, x, y, h, c, label=CREAM):
    r = h * 0.14
    a.lathe(x, y, [(r, 0), (r, 0.3 * h), (r, 0.56 * h), (r * 0.4, 0.74 * h), (r * 0.38, h)], c, a=0.93)
    a.box(x - r * 0.85, y - h * 0.46, r * 1.7, h * 0.27, label, prof=CYL[1:], ax="x", drop=0)
    a.box(x - r * 0.45, y - h, r * 0.9, h * 0.13, BRASS, prof=METAL, ax="x")
    a.box(x - r * 0.65, y - h * 0.57, 0.9, h * 0.5, (255, 246, 226), a=0.55, drop=0)


def cup(a, x, y, s, c=CREAM):
    a.line([(x + s * 0.4, y - s * 0.65), (x + s * 0.8, y - s * 0.5), (x + s * 0.35, y - s * 0.2)], 1.3, c)
    a.lathe(x, y, [(s * 0.26, 0), (s * 0.47, s * 0.3), (s * 0.52, s * 0.78)], c)
    a.oval(x, y - s * 0.78, s * 0.5, s * 0.1, (74, 42, 26), prof=FLAT, drop=0)


def glass(a, x, y, h, wine=None):
    a.oval(x, y - 0.5, h * 0.19, 1.3, (208, 218, 216), a=0.6)
    a.box(x - 0.6, y - h * 0.5, 1.2, h * 0.5, (226, 232, 226), a=0.7, drop=0)
    if wine:
        a.lathe(x, y - h * 0.46, [(0.5, 0), (h * 0.17, h * 0.13), (h * 0.19, h * 0.25)], wine)
    a.lathe(
        x,
        y - h * 0.46,
        [(0.5, 0), (h * 0.19, h * 0.15), (h * 0.15, h * 0.54)],
        (214, 226, 224),
        prof=(1.2, 0.7, 0.9, 0.7, 1.2),
        a=0.32,
        bevel=1.5,
        drop=0.1,
    )


def book(a, x, y, w, h, c):
    a.box(x, y - h, w, h, c, prof=CYL[1:5], ax="x", grain=0.03)
    for f in (0.14, 0.72):
        a.box(x + 0.4, y - h * (1 - f), w - 0.8, 1.2, (220, 174, 92), drop=0)


def bread(a, x, y, w, c=CRUST, croissant=False):
    if croissant:
        for i, f in enumerate((-0.4, 0.4, -0.23, 0.23, 0)):
            a.oval(x + f * w, y - w * (0.17 + 0.1 * (i / 4)), w * 0.15, w * (0.15 + 0.025 * i), c, grain=0.04)
        return
    a.oval(x, y - w * 0.22, w * 0.5, w * 0.23, c, grain=0.05)
    for f in (-0.22, 0, 0.22):
        a.line(
            [(x + w * (f - 0.05), y - w * 0.3), (x + w * (f + 0.05), y - w * 0.16)],
            1.6,
            (242, 206, 146),
            drop=0,
        )


def basket(a, x, y, w, h):
    a.poly([(x, y - h), (x + w, y - h), (x + w * 0.92, y), (x + w * 0.08, y)], WICKER, CYL[1:5], "x")
    for j in range(int(h / 4)):
        for i in range(int(w * 0.86 / 6)):
            a.box(
                x + w * 0.08 + i * 6 + (j % 2) * 2,
                y - h + 3 + j * 4,
                5,
                2.8,
                tint(WICKER, a.r.uniform(0.8, 1.3)),
                drop=0.25,
            )
    a.box(x - 1, y - h - 1, w + 2, 4, tint(WICKER, 1.2), r=2)


def bag(a, x, y, w, c):
    a.line(
        [
            (x - w * 0.25, y - w * 0.65),
            (x - w * 0.15, y - w * 1.08),
            (x + w * 0.15, y - w * 1.08),
            (x + w * 0.25, y - w * 0.65),
        ],
        2,
        tint(c, 0.75),
    )
    a.poly(
        [(x - w * 0.4, y - w * 0.72), (x + w * 0.4, y - w * 0.72), (x + w * 0.5, y), (x - w * 0.5, y)],
        c,
        (1.3, 0.95, 0.65),
        grain=0.03,
    )
    a.box(x - w * 0.41, y - w * 0.73, w * 0.82, w * 0.34, tint(c, 1.1), r=4)
    a.box(x - 2, y - w * 0.44, 4, 5, BRASS, prof=METAL)


def coat(a, x, y, n, c):
    def part(pts, k, side=1, **kw):
        a.poly([(x + side * u * n, y + v * n) for u, v in pts], tint(c, k), ax="x", **kw)

    a.line([(x, y + 2), (x, y - 5), (x + 4, y - 8), (x + 1, y - 11)], 1.3, BRASS)
    for side in (-1, 1):
        part(
            [(0.14, 0.03), (0.21, 0.07), (0.27, 0.38), (0.28, 0.63), (0.21, 0.64), (0.16, 0.3)],
            0.82,
            side,
            prof=(0.6, 1.2, 0.65),
        )
    part(
        [
            (-0.07, 0),
            (-0.19, 0.05),
            (-0.19, 0.2),
            (-0.165, 0.48),
            (-0.22, 1),
            (0.22, 1),
            (0.165, 0.48),
            (0.19, 0.2),
            (0.19, 0.05),
            (0.07, 0),
        ],
        1,
        prof=FOLDS,
        grain=0.03,
    )
    a.box(x, y + 0.32 * n, 1.2, 0.67 * n, tint(c, 0.35), drop=0)
    for side in (-1, 1):
        part([(0, 0.36), (0.115, 0.17), (0.065, -0.02), (0.01, 0.05)], 1.25, side, prof=(1.1, 0.8))
        a.box(x + side * 0.1 * n - 0.045 * n, y + 0.56 * n, 0.09 * n, 2.5, tint(c, 0.65))
    for f in (0.4, 0.5, 0.6):
        a.oval(x + 3, y + f * n, 1.4, 1.4, BRASS)


def plant(a, x, y, h, bloom=None, n=9, green=LEAF):
    for i in range(n):
        lean = (i / (n - 1) - 0.5) * h * 0.9 + a.r.normal() * 2
        tall = h * a.r.uniform(0.65, 1) * (1 - abs(i / (n - 1) - 0.5) * 0.5)
        stem = smooth([(x, y), (x + lean * 0.35, y - tall * 0.55), (x + lean, y - tall)], 5)
        a.line(stem[::3], 1.1, tint(green, 0.7), drop=0.15)
        for j, (px, py) in enumerate(stem[2::2]):
            t, l = -np.pi / 2 + (-1) ** j * a.r.uniform(0.5, 1.3), h * a.r.uniform(0.12, 0.2)
            u, v = np.array((np.cos(t), np.sin(t))) * l, np.array((-np.sin(t), np.cos(t))) * l * 0.24
            o = np.array((px, py))
            a.poly(
                smooth([o, o + u * 0.5 + v, o + u, o + u * 0.5 - v, o], 3),
                tint(green, a.r.uniform(0.7, 1.6)),
                (1.25, 0.75),
                drop=0.25,
            )
        if bloom:
            px, py = stem[-1]
            for t in range(5):
                a.oval(px + 2.6 * np.cos(t * 1.26), py + 2.6 * np.sin(t * 1.26), 2.6, 2.4, bloom, drop=0.15)
            a.oval(px, py, 1.5, 1.5, (240, 194, 92), drop=0.1)


def tub(a, x, y, r, h, c=ZINC):
    a.lathe(x, y, [(r * 0.76, 0), (r * 0.88, h * 0.5), (r, h)], c, prof=METAL, grain=0.03)
    for f in (0.25, 1):
        a.box(x - r * (0.76 + 0.24 * f), y - h * f, r * (1.52 + 0.48 * f), 2, tint(c, 1.2), prof=METAL, ax="x")


def merch(a, k, x, y, h):
    """One shelf item standing at (x, y); returns the width used."""
    c, u = a.pick(GOODS[k]), a.r.random()
    if k == 1:
        w = a.r.uniform(3.6, 7.5)
        if u < 0.05:
            for i in range(4):
                a.box(x, y - 5 * (i + 1), 25 - 2 * i, 4.6, a.pick(GOODS[1]))
            return 28
        book(a, x, y, w, h * a.r.uniform(0.72, 1), c)
        return w + 0.3
    if k == 0 and u < 0.4:
        for i in range(3):
            cup(a, x + 6, y - i * 6, 11, a.pick((CREAM, c)))
        return 17
    if k == 2:
        if u < 0.5:
            bag(a, x + 15, y, min(30, h * 0.8), c)
            return 38
        for i in range(5):
            a.box(x, y - 6 * (i + 1), 32, 5.6, tint(a.pick(GOODS[2]), 1.1), r=2.5, grain=0.04)
        return 39
    if k == 4:
        bread(a, x + 14, y, 27, c, u < 0.4)
        return 29
    if k == 6:
        tub(a, x + 9, y, 8, h * 0.36, a.pick((ZINC, (172, 92, 58), CREAM)))
        plant(a, x + 9, y - h * 0.34, h * 0.66, c if u < 0.6 else None, 6)
        return 25
    if k == 7 and u < 0.35 or k == 3 and u < 0.15:
        glass(a, x + 5, y, h * 0.72)
        return 12
    if k in (0, 5) and u < 0.7:
        w = h * 0.52
        a.box(x, y - h * 0.82, w, h * 0.82, c, prof=(0.75, 1.15, 1, 0.7), ax="x", grain=0.02)
        a.box(x + w * 0.16, y - h * 0.56, w * 0.68, h * 0.3, CREAM, drop=0.15)
        a.box(x + w * 0.3, y - h * 0.47, w * 0.4, 1.4, BRASS, drop=0)
        return w + 3
    bottle(a, x + h * 0.15, y, h * a.r.uniform(0.82, 1), c)
    return h * 0.31 + 1.5


def stock(a, k, x, y, w, h, gap=0.08):
    end = x + w
    while x < end - (8 if k in (1, 3) else 26):
        x += a.r.uniform(8, 18) if a.r.random() < gap else merch(a, k, x, y, h)


# ---- fittings --------------------------------------------------------------
def pendant(a, x, y, r, c):
    a.box(x - 0.6, -4, 1.2, y - r + 4, DARK)
    a.oval(x, y + 1, r * 0.34, r * 0.3, (255, 238, 200), prof=(1.3, 1), drop=0)
    a.lathe(x, y, [(r, 0), (r * 0.86, r * 0.3), (r * 0.35, r * 0.72), (r * 0.14, r)], c, prof=METAL)
    a.box(x - r, y - 1.5, 2 * r, 2.2, BRASS, prof=METAL, ax="x")
    a.lights.append((x, y + 28, r * 3, 62, 0.5))


def cabinet(a, k, x, y, w, h, n, wood, back):
    a.box(x, y, w, h, wood, r=2, grain=0.05)
    a.box(x + 6, y + 6, w - 12, h - 10, back, prof=(0.5, 0.8), bevel=-0.6)
    step = (h - 12) / n
    for i in range(n):
        base = y + 6 + (i + 1) * step
        a.lamp_strip(x + 9, base - step + 1, w - 18, 0.75 if k == 3 else 0.5)
        stock(a, k, x + 10, base - 3, w - 20, step * 0.8)
        a.box(x + 4, base - 3, w - 8, 4.5, tint(wood, 1.2), grain=0.05)


def counter(a, x, w, wood, top, y=258):
    a.box(x + 6, y + 5, w - 12, 116, wood, grain=0.05)
    n = max(2, int(w / 52))
    for i in range(n):
        a.box(
            x + 12 + i * (w - 20) / n,
            y + 14,
            (w - 20) / n - 6,
            88,
            tint(wood, 0.8),
            r=2,
            grain=0.05,
            bevel=-0.8,
        )
    a.box(x, y, w, 7, top, r=2, prof=(1.4, 1, 0.6), grain=0.02)


def espresso(a, x, y):
    a.box(x, y - 9, 94, 9, STEEL, prof=METAL, r=2)
    a.box(x + 7, y - 40, 80, 33, (76, 80, 82), prof=(0.45, 0.9, 1.2))
    for i in range(7):
        cup(a, x + 13 + i * 11, y - 61, 10)
    a.box(x - 1, y - 61, 96, 27, STEEL, prof=METAL, r=5, grain=0.015)
    for gx in (29, 65):
        a.box(x + gx - 7, y - 36, 14, 9, STEEL, prof=METAL, ax="x", r=2)
        a.line([(x + gx, y - 27), (x + gx + 6, y - 25), (x + gx + 15, y - 24)], 3.4, DARK)
        cup(a, x + gx, y - 9, 9)
    a.oval(x + 47, y - 48, 7, 7, BRASS, prof=METAL)
    a.oval(x + 47, y - 48, 5.4, 5.4, CREAM, prof=(1.1, 0.9), drop=0)
    a.line([(x + 47, y - 48), (x + 50, y - 51)], 1, (160, 34, 26), drop=0)
    for s in (2, 92):
        a.line([(x + s, y - 39), (x + s * 1.06 - 3, y - 24), (x + s, y - 10)], 1.8, STEEL)


def grinder(a, x, y):
    a.box(x - 11, y - 38, 22, 38, DARK, prof=METAL, ax="x", r=3)
    a.lathe(x, y - 38, [(6, 0), (12, 12), (13, 24)], (118, 70, 38), a=0.85)
    a.box(x - 14, y - 64, 28, 3, DARK)
    a.box(x - 4, y - 25, 8, 6, STEEL, prof=METAL)


def stool(a, x, y, c):
    for s in (-1, 1):
        a.line([(x + s * 9, y), (x + s * 14, y + 45), (x + s * 17, 378)], 3, DARK)
    a.box(x - 15, y + 62, 30, 2.5, BRASS, prof=METAL)
    a.box(x - 19, y - 5, 38, 11, c, r=5, prof=(1.4, 1, 0.5), grain=0.03)


def chair(a, x, y, c):
    a.line(
        [
            (x - 18, 380),
            (x - 18, y + 25),
            (x - 13, y + 4),
            (x, y - 3),
            (x + 13, y + 4),
            (x + 18, y + 25),
            (x + 18, 380),
        ],
        4,
        c,
        prof=CYL[1:5],
        ax="x",
    )
    a.line([(x - 10, y + 46), (x - 9, y + 16), (x, y + 8), (x + 9, y + 16), (x + 10, y + 46)], 2.6, c)
    a.box(x - 21, y + 46, 42, 6, tint(c, 1.2), r=3)


def table(a, x, y, w):
    a.box(x + w / 2 - 3, y + 8, 6, 108, DARK, prof=METAL, ax="x")
    a.poly(
        [
            (x, y),
            (x + w, y),
            (x + w + 3, y + 44),
            (x + w * 0.7, y + 38),
            (x + w * 0.3, y + 45),
            (x - 3, y + 39),
        ],
        CREAM,
        (0.8, 1.05, 0.88, 1.1, 0.9, 1.02, 0.72),
        "x",
    )
    a.box(x - 1, y - 2, w + 2, 4, (250, 242, 224), r=2)
    for f in (0.2, 0.8):
        a.oval(x + w * f, y - 2, 12, 2, (244, 240, 230))
        glass(a, x + w * (0.5 + (f - 0.5) * 0.45), y - 2, 25, (122, 22, 34))
    a.lathe(x + w / 2, y - 2, [(4, 0), (4.5, 6), (3.5, 9)], (255, 190, 96), prof=(1, 1.4, 1))
    a.lights.append((x + w / 2, y - 6, 40, 26, 0.4))


def mirror(a, x, y, w, h):
    t = np.linspace(np.pi, 2 * np.pi, 24)
    for d, c, prof in ((0, BRASS, METAL), (5, (112, 122, 122), (1.35, 0.9, 0.55, 0.8))):
        r = w / 2 - d
        arch = np.c_[x + w / 2 + r * np.cos(t), y + w / 2 + r * np.sin(t)]
        a.poly(np.vstack((arch, [(x + w - d, y + h - d), (x + d, y + h - d)])), c, prof)
    a.poly(
        [
            (x + w * 0.2, y + h - 8),
            (x + w * 0.55, y + 16),
            (x + w * 0.72, y + 20),
            (x + w * 0.4, y + h - 8),
        ],
        (232, 236, 226),
        a=0.16,
        drop=0,
        bevel=0,
    )


# ---- layers ----------------------------------------------------------------
def feature(a, k, x, w, wall, wood, accent):
    """The bay that identifies the trade at a glance."""
    mid = x + w / 2
    if k in (0, 4):
        for j in range(16):
            for i in range(int(w / 20)):
                a.box(
                    x + i * 20 + (j % 2) * 5,
                    48 + j * 12.5,
                    19,
                    11.5,
                    tint(accent if k == 0 else CREAM, a.r.uniform(0.72, 1.05)),
                    drop=0.12,
                )
    if k == 0:
        for y in (112, 172):
            a.lamp_strip(x + 8, y + 5, w - 16)
            stock(a, 0, x + 12, y, w - 24, 38)
            a.box(x + 4, y, w - 8, 5, wood, grain=0.05)
    elif k == 4:
        a.box(mid - 62, 92, 124, 150, STEEL, prof=METAL, r=4)
        for y in (104, 172):
            a.box(mid - 52, y, 104, 56, (92, 40, 18), prof=(0.5, 1.5), bevel=-1)
            for i in range(3):
                bread(a, mid - 32 + i * 32, y + 48, 28)
            a.box(mid - 44, y + 59, 88, 3, BRASS, prof=METAL)
            a.lights.append((mid, y + 34, 48, 24, 1))
    elif k == 2:
        a.box(x + 4, 76, w - 8, 3.5, BRASS, prof=METAL)
        for i in range(int((w - 30) / 27)):
            coat(a, x + 28 + i * 27, 89, a.r.uniform(108, 132), a.pick(GOODS[2]))
        a.lamp_strip(x + 6, 58, w - 12, 0.8)
    elif k == 6:
        a.box(x, 66, w, 4, wood, grain=0.05)
        for i in range(int(w / 32)):
            bx, c = x + 18 + i * 32, a.pick(GOODS[6])
            for f in np.linspace(-11, 11, 7):
                a.line([(bx, 70), (bx + f * 0.4, 92), (bx + f, 122)], 1.2, (134, 122, 74), drop=0.2)
                a.oval(bx + f, 122 + a.r.uniform(-9, 8), 3.6, 5, tint(c, 0.85))
        stock(a, 6, x + 4, 244, w - 8, 82)
    else:
        mirror(a, mid - 52, 58, 104, 158)
        for s in (-1, 1):
            a.box(mid + s * 70 - 2, 112, 4, 24, BRASS, prof=METAL, ax="x")
            a.lathe(mid + s * 70, 116, [(9, 0), (7, 9), (5, 17)], (255, 224, 168), prof=(1, 1.3, 0.9))
            a.lights.append((mid + s * 70, 108, 34, 46, 0.8))
        if k in (3, 7):
            for i in range(int(w / 24)):
                a.box(x + i * 24, 212, 23.5, 62, accent, r=6, prof=(0.55, 1.2, 0.95, 0.5), ax="x", grain=0.03)
        else:
            stock(a, k, x + 8, 246, w - 16, 27)


def back(a, k, v, wall, wood, accent):
    def band(y, h, c, **kw):
        a.box(-20, y, W + 40, h, c, **kw)

    band(-10, 380, wall, prof=(0.6, 1, 0.95, 0.7), grain=0.012)
    for x in range(0, W, 64):
        a.box(x + 5, 262, 54, 78, tint(wall, 0.88), r=2, bevel=-0.7)
    band(-10, 34, tint(wall, 1.15))
    band(26, 5, wood, grain=0.05)
    for x in range(48, W, 96):
        a.oval(x, 14, 7, 2.6, (255, 240, 206), prof=(1.2, 1), drop=0)
        a.lights.append((x, 58, 34, 66, 0.22 + 0.16 * ((x // 96) % 3)))
    bays = ((12, 216), (246, 208), (472, 288)) if v == 0 else ((-46, 212), (184, 272), (476, 232))
    for i, (x, w) in enumerate(bays):
        if i == 1:
            feature(a, k, x, w, wall, wood, accent)
        else:
            rows = {1: 6, 2: 3, 6: 3}.get(k, 5 - (i + v) % 2)
            cabinet(a, k, x, 42, w, 208, rows, wood, tint(accent if k == 3 else wall, 0.62))
        a.box(x - 3, 248, w + 6, 7, tint(wood, 1.25), r=2, grain=0.05)
        for j in range(4 if i != 1 or k not in (3, 7) else 0):
            q = w / 4
            a.box(x + j * q, 256, q - 2, 92, wood, grain=0.05)
            a.box(x + j * q + 6, 264, q - 14, 76, tint(wood, 0.85), bevel=-0.7, grain=0.05)
            a.box(x + j * q + q / 2 - 7, 270, 12, 2.4, BRASS, prof=METAL)
    if k == 1:
        for lx in (300, 326):
            a.line([(lx, 44), (lx + 5, 200), (lx + 10, 352)], 4, tint(wood, 1.5))
        for y in range(64, 340, 24):
            a.box(302 + y * 0.03, y, 27, 3.5, tint(wood, 1.5), grain=0.05)
    band(346, 9, tint(wood, 0.75))
    band(354, 40, tint(wood, 0.8), prof=(0.6, 1.1), grain=0.07)


def middle(a, k, v, wall, wood, accent):
    x = 70 if v == 0 else 250
    for i, d in enumerate((60, 190, 335)):
        pendant(a, x + d, 78 + (i % 2) * 12, 17 + 5 * (k in (3, 7)), (accent, DARK)[v])
    if k == 7:
        for tx in (x - 20, x + 170, x + 380):
            chair(a, tx - 22, 236, wood)
            chair(a, tx + 118, 236, wood)
            table(a, tx, 266, 94)
        return
    if k == 2:
        a.box(x, 128, 230, 3.5, BRASS, prof=METAL)
        for s in (4, 223):
            a.box(x + s, 128, 3.5, 250, BRASS, prof=METAL, ax="x")
        for i in range(5):
            coat(a, x + 34 + i * 40, 141, 126 - (i % 2) * 14, GOODS[2][(i + v) % 5])
        counter(a, x + 290, 180, wood, CREAM)
        stock(a, 2, x + 304, 258, 156, 40, 0.2)
        return
    w = 430
    counter(a, x, w, accent if k in (3, 5) else wood, CREAM if k in (0, 4, 5) else tint(wood, 1.5))
    if k == 0:
        espresso(a, x + 60, 258)
        grinder(a, x + 182, 258)
        grinder(a, x + 212, 258)
        stock(a, 0, x + 270, 258, 90, 28, 0.3)
        for i in range(3):
            stool(a, x + 250 + i * 66, 284, accent)
    elif k == 1:
        for i in range(6):
            for j in range(3 + (i * 2 + v) % 5):
                a.box(
                    x + 18 + i * 66 + j % 3,
                    252.5 - j * 5.5,
                    38 - j % 2 * 4,
                    5.2,
                    a.pick(GOODS[1]),
                    grain=0.02,
                )
        a.box(x + 66, 222, 2.4, 36, BRASS, prof=METAL, ax="x")
        a.lathe(x + 67, 224, [(17, 0), (14, 8), (6, 14)], (44, 110, 78))
        a.lights.append((x + 67, 240, 36, 26, 0.6))
    elif k == 3:
        a.box(x + 20, 66, w - 40, 5, wood, grain=0.05)
        for i in range(17):
            gx = x + 34 + i * 22
            a.lathe(gx, 94, [(5, 0), (6, 8), (0.8, 14), (0.8, 21), (5, 23)], (212, 226, 222), a=0.4, bevel=1.4)
        a.box(x + 150, 232, 92, 7, BRASS, prof=METAL, r=3)
        for i in range(4):
            tx = x + 162 + i * 23
            a.box(tx - 2.5, 238, 5, 20, BRASS, prof=METAL, ax="x")
            a.line([(tx, 240), (tx + 5, 242), (tx + 6, 249)], 2.4, BRASS)
            a.lathe(tx, 233, [(2, 0), (4, 14), (3, 25)], a.pick((DARK, accent, CREAM)))
        for i in range(4):
            glass(a, x + 280 + i * 18, 258, 27, (128, 24, 36) if i % 2 else (222, 178, 82))
            stool(a, x + 60 + i * 96, 282, accent)
    elif k == 4:
        for y in (257, 229):
            for i in range(9):
                bread(a, x + 42 + i * 28, y, 24, a.pick(GOODS[4]), (i + y) % 2 == 0)
            a.box(x + 22, y, 262, 2, STEEL, prof=METAL, a=0.85)
        a.box(x + 20, 200, 266, 58, (206, 224, 222), prof=(1.2, 0.8), a=0.13, bevel=1.4, drop=0)
        a.lamp_strip(x + 24, 201, 258, 0.6)
        for i in range(6):
            a.line(
                [(x + 330 + i * 9, 236), (x + 326 + i * 11, 212), (x + 320 + i * 14, 186)],
                8,
                CRUST,
                grain=0.05,
            )
        basket(a, x + 318, 258, 74, 30)
    elif k == 5:
        for i, d in enumerate((30, 128, 262)):
            a.box(x + d, 250 - i % 2 * 9, 82, 8 + i % 2 * 9, (218, 206, 188), r=2, grain=0.02)
            stock(a, 5, x + d + 5, 250 - i % 2 * 9, 84, 30)
        a.box(x + 382, 226, 3, 32, BRASS, prof=METAL, ax="x")
        a.oval(x + 383, 210, 19, 23, BRASS, prof=METAL)
        a.oval(x + 383, 210, 16, 20, (190, 204, 202), prof=(1.2, 0.7), drop=0)
    else:
        for i in range(6):
            tx = x + 36 + i * 68
            plant(a, tx, 230, 62 + i % 3 * 12, GOODS[6][(i + v) % 5], 10)
            tub(a, tx, 258, 17, 30)


def front(a, k, v, wall, wood, accent):
    a.box(-20, 290, W + 40, 9, wood, prof=(1.5, 0.9, 0.55), grain=0.06)
    x, y = (60 if v == 0 else 170), 290
    if k == 7:
        for d in (0, 370):
            chair(a, x + d + 10, 238, wood)
            glass(a, x + d + 70, y, 30, (126, 22, 34))
            glass(a, x + d + 88, y, 30)
            bottle(a, x + d + 112, y, 42, (40, 66, 42))
    elif k == 2:
        for d, c in ((30, GOODS[2][v]), (400, GOODS[2][v + 2])):
            a.box(x + d - 1.5, 118, 3, 172, BRASS, prof=METAL, ax="x")
            a.box(x + d - 20, 286, 40, 4, BRASS, prof=METAL)
            coat(a, x + d, 128, 136, c)
            a.box(x + d + 58, 262, 62, 28, CREAM, grain=0.02)
            bag(a, x + d + 89, 262, 38, accent)
    elif k == 6:
        for i, d in enumerate((0, 62, 330, 400, 560)):
            tall = 74 + (i * 37 + v * 20) % 50
            plant(a, x + d, 264, tall, a.pick(GOODS[6]) if i % 2 else None, 11)
            tub(a, x + d, y, 19, 32, ZINC if i % 3 else (176, 94, 60))
    else:
        for i, d in enumerate((0, 210, 440)):
            h = 18 + (i + v) % 3 * 11
            if k == 4:
                for j in range(5):
                    bread(a, x + d + 16 + j * 14, y - 24 - j % 2 * 6, 26, croissant=i % 2 == 0)
                basket(a, x + d, y, 88, 27)
                continue
            a.box(x + d, y - h, 88, h, CREAM if k == 5 else wood, r=2, grain=0.05)
            a.box(x + d + 5, y - h + 5, 78, max(4, h - 10), DARK if k != 5 else accent, bevel=-0.6, a=0.8)
            stock(a, k, x + d + 5, y - h, 86, 44 if k == 3 else 36, 0.12)
        if k in (0, 5):
            plant(a, x + 150, 272, 56)
            tub(a, x + 150, y, 13, 21, accent)
    if k == 3:
        for s in (-26, 742):
            a.box(s, 30, 50, 260, accent, prof=FOLDS, ax="x", grain=0.03)
            a.box(s - 1, 196, 52, 5, BRASS, prof=METAL)
    if k not in (2, 6):
        pendant(a, x + 300, 66, 15, BRASS)


def provisions(a, v, layer, food):
    """Service desks and small grocers. Keep neutral premises free of invented text."""
    wood, accent = ROOMS[2 if v else 0][v][1:]
    if layer == 2:
        a.box(-14, -4, W + 28, H + 8, (103, 97, 86) if v else (73, 82, 89), grain=0.05)
        a.box(-12, 8, W + 24, 23, DARK)
        for x in range(0, W, 192):
            a.lamp_strip(x + 8, 29, 176)
            a.box(x, 63, 192, 276, tint(wood, 0.39), r=0)
            if not food and x in (192, 384):
                a.box(x + 6, 70, 180, 225, tint(accent, 0.62), grain=0.04)
                for y in range(106, 258, 46):
                    a.box(x + 21, y, 148, 36, DARK)
                    a.box(x + 25, y + 4, 138, 28, (116, 145, 156), prof=(1.28, 0.68))
            else:
                for y in range(119, 322, 48):
                    for i in range(9):
                        q = x + 8 + 19 * i
                        if food and (i + y) % 3 == 1:
                            bottle(a, q + 8, y - 4, 35, a.pick(GOODS[3]))
                        else:
                            h = a.r.uniform(23, 39)
                            a.box(q, y - h, 17, h, a.pick(GOODS[1]), r=1, ax="x", prof=CYL)
                            a.box(q + 3, y - h + 6, 11, 9, CREAM, a=0.71)
                    a.box(x + 2, y, 188, 5, wood)
                    a.lamp_strip(x + 6, y + 4, 180, 0.29)
            a.box(x, 65, 7, 274, STEEL, prof=METAL, ax="x")
    elif layer == 1:
        counter(a, 76, 497, wood, CREAM)
        for x in (134, 369):
            a.box(x + 27, 216, 11, 41, STEEL)
            a.box(x, 195, 74, 46, DARK, r=3)
            a.box(x + 6, 202, 61, 33, (94, 130, 143))
            a.box(x + 75, 249, 36, 10, STEEL)
        if food:
            stock(a, 3, 605, 269, 109, 53)
        else:
            plant(a, 635, 301, 129)
            tub(a, 635, 344, 34, 57)
        for x in (198, 428, 656):
            pendant(a, x, 74, 16, accent)
    else:
        if food:
            for i, x in enumerate((34, 211, 509)):
                for j in range(18):
                    a.oval(
                        x + 14 + (j % 6) * 20,
                        280 - 13 * (j // 6) + a.r.uniform(-4, 3),
                        11,
                        11,
                        [(163, 46, 26), (171, 182, 73), (235, 146, 42)][i],
                    )
                basket(a, x, 319, 138, 48)
        else:
            a.box(113, 294, 230, 97, wood, grain=0.05)
            a.box(108, 291, 241, 7, CREAM)
            for i in range(5):
                a.box(129 + 41 * i, 222 + (i % 2) * 12, 33, 68 - (i % 2) * 12, a.pick(GOODS[1]))
                a.box(133 + 41 * i, 244, 24, 22, CREAM)
            stool(a, 572, 350, accent)


def goldsmith(a, v, layer):
    """Low velvet busts, wristwatch mounts and brass-edged vitrines."""
    velvet, panel = ((36, 56, 52), (124, 117, 92)) if v else ((46, 47, 61), (137, 107, 82))
    gold = (226, 184, 97)
    linen = (206, 188, 157)

    def bust(x, y, s, c):
        def scale(points):
            return [(x + u * s, y - v * s) for u, v in points]

        a.lathe(
            x,
            y,
            [
                (w * s, h * s)
                for w, h in [(0, 0), (24, 1), (20, 7), (19, 11), (34, 51), (16, 68), (12, 84), (0, 85)]
            ],
            c,
            grain=0.018,
        )
        a.line(scale([(-17, 70), (-19, 61), (-13, 50), (0, 39), (13, 50), (19, 61), (17, 70)]), 2.4 * s, gold)
        a.oval(x, y - 35 * s, 4 * s, 6 * s, gold)
        a.oval(x, y - 35 * s, 2.4 * s, 4 * s, (156, 207, 221))
        a.box(x - 25 * s, y, 50 * s, 4 * s, BRASS, prof=METAL)

    def watch(x, y, s):
        a.box(x - 16 * s, y - 43 * s, 32 * s, 43 * s, linen, r=4, prof=CYL)
        a.box(x - 8 * s, y - 46 * s, 16 * s, 48 * s, BRASS if v else DARK, r=3, prof=METAL)
        for i in range(11):
            a.box(x - 7 * s, y - (44 - i * 4) * s, 14 * s, 3 * s, STEEL if v else (95, 72, 55), prof=METAL)
        a.oval(x, y - 23 * s, 14 * s, 14 * s, gold, prof=METAL)
        a.oval(x, y - 23 * s, 11 * s, 11 * s, velvet)
        a.line([(x - 5 * s, y - 27 * s), (x, y - 23 * s), (x + 7 * s, y - 29 * s)], 1.7 * s, CREAM)

    if layer == 2:
        a.box(-15, -12, W + 30, H + 24, panel, grain=0.036)
        for x in range(0, W, 192):
            a.box(x + 5, 49, 182, 226, BRASS, prof=METAL)
            a.box(x + 9, 53, 174, 218, tint(velvet, 0.81))
            for y in (148, 244):
                a.lamp_strip(x + 11, y - 88, 170, 0.62)
                for i in range(3):
                    bust(x + 44 + i * 52, y - 4, 0.73 if i == 1 else 0.6, linen)
                a.box(x + 7, y, 177, 5, BRASS)
    elif layer == 1:
        counter(a, 24, 721, velvet, BRASS, 269)
        for x in (29, 269, 509):
            a.box(x, 180, 232, 87, (201, 222, 220), a=0.16)
            for i in range(4):
                watch(x + 32 + 55 * i, 255, 1.04)
            a.box(x, 178, 231, 5, BRASS)
            a.lamp_strip(x + 2, 182, 227, 0.41)
            for q in (x, x + 228):
                a.box(q, 181, 3, 91, BRASS, prof=METAL)
            pendant(a, x + 115, 89, 19, gold)
    else:
        for x in (0, 384):
            a.box(x, 310, 384, 51, velvet)
            a.box(x, 312, 384, 4, gold)
            for i in range(3):
                y = 299 - 9 * i
                a.box(x + 30 + i * 104, y, 95, 323 - y, linen, grain=0.033)
                if (i == 0) == bool(v):
                    for dx in (55, 99):
                        watch(x + dx + 104 * i, y - 4, 1.15)
                else:
                    bust(x + 76 + 104 * i, y - 5, 1.1 + i * 0.14, velvet if i != 2 else linen)
                a.box(x + 83 + i * 104, y + 1, 35, 11, CREAM)
                a.box(x + 88 + i * 104, y + 4, 21, 2, panel)


def paint(kind: int, variant: int, layer: int) -> Image.Image:
    kind, variant = kind % 11, variant % 2
    art = Art(1000 * kind + 10 * variant + layer)
    if kind == 10:
        goldsmith(art, variant, layer)
    elif kind >= 8:
        provisions(art, variant, layer, kind == 9)
    else:
        (front, middle, back)[layer](art, kind, variant, *ROOMS[kind][variant])
    return art.finish((0.92, 0.84, 0.58)[layer], layer == 2)


if __name__ == "__main__":
    from pathlib import Path

    output = Path(__file__).resolve().parents[1] / "Model" / "displays.bin"
    with output.open("wb") as f:
        for kind in range(11):
            for variant in range(2):
                for layer in range(3):
                    f.write(paint(kind, variant, layer).convert("RGBa").tobytes())
