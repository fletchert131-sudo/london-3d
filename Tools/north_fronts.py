"""Retail, residential and exchange elevations on the Fitzrovia walk."""

from math import pi
from wren import block, panel, TRIM, BRONZE
from lettering import letters
import retail
from mesh import beam
from bank_forms import Frame

HEALS = {40770457, 40770458}
FOYLES, EXCHANGE = 96237045, 192156426


def heal(f, w, i, h):
    # A seam between the two mapped plots changes the bearing of the
    # Portland-stone frontage. Each gets a separate run of stone piers.
    n = 7 if i == 40770457 else 9
    step = w / n
    panel(f, -0.02, 0, 0.16, w, h - 0.15, 243)
    for z, d, t in (
        (0.21, 0.25, 0.23),
        (4.18, 0.46, 0.27),
        (8.11, 0.27, 0.17),
        (h - 0.24, 0.38, 0.24),
        (h + 0.47, 0.31, 0.134),
    ):
        block(f, 0, 0, z, w, d, t, 172)
    f.block(0.08, 0, h - 0.03, 0.34, w, 0.56, 243)
    for j in range(n):
        g = f.child(0, (j + 0.5) * step - w / 2, key=i % 65521 + j)
        for s in (-1, 1):
            block(g, 0.01, s * (step / 2 - 0.137), 0.19, 0.27, 0.39, h - 0.26, 243)
            block(g, -0.33, s * (step / 2 - 0.19), 0.25, 0.17, 0.158, 0.64, 172)
        for z, ht, mat in ((0.48, 3.58, 237), (4.53, 2.6, 201), (8.39, 2.45, 201), (11.23, 2.28, 201)):
            panel(g, -0.069, 0, z, step - 0.54, ht, mat)
            for k in range(-2, 3):
                panel(g, -0.094, k * (step - 0.54) / 5, z, 0.052, ht, 242)
            block(g, -0.05, 0, z + ht * 0.78, step - 0.52, 0.08, 0.064, 240)
        # Shallow blue-and-ivory ceramic reliefs of the furniture trades.
        block(g, -0.04, 0, 7.16, step - 0.55, 0.14, 0.92, 172)
        panel(g, -0.19, 0, 7.22, step - 0.77, 0.78, 185)
        for s in (-1, 1):
            panel(g, -0.196, s * 0.157, 7.31, 0.043, 0.274, 172)
            panel(g, -0.196, s * 0.91, 7.455, 0.521, 0.066, 172)
        panel(g, -0.196, 0, 7.538, 0.48, 0.072, 172)
        if j % 2:
            for s in (-1, 1):
                panel(g, -0.196, s * 0.171, 7.55, 0.038, 0.323, 172)
            panel(g, -0.196, 0, 7.84, 0.422, 0.046, 172)
        else:
            for s in (-1, 1):
                g.rail((-0.206, 0, 7.92), (-0.206, s * 0.219, 7.64), 0.037, 172)
        if j == n // 2:
            block(g, -0.29, 0, 3.162, step + 0.19, 1.1, 0.111, 242)
            block(g, -1.386, 0, 3.153, step + 0.19, 0.047, 0.572, 242)
            letters(g, "HEALS", -1.442, 0, 3.27, 2.13, 0.318, 247, weight=0.086)
            block(g, -1.442, 0.328, 3.53, 0.037, 0.014, 0.093, 247)
            for s in (-1, 1):
                block(g, -0.127, s * 0.191, 1.04, 0.053, 0.145, 1.12, BRONZE)
    return n * 3


def bookshop(f, w, h):
    # Charing Cross Road. Red brick above a recessed limestone portal,
    # three ranks of large steel windows and a continuous top-light.
    n = 11
    dx = w / n
    panel(f, -.041, 0, .17, w, h, 236)
    for j in range(n):
        g = f.child(0, (j + .5) * dx - w * .5, key=3911 + j * 5)
        shop = retail.room(g, dx, "Foyles", "FOYLES", height=3.77)
        panel(shop, -.062, 0, .278, dx-.16, 4.18, 120)
        for k in range(4):
            z = 5.86 + k * 4.46
            width = dx * (.928 if k == 3 else .811)
            height = 4.15 if k == 3 else 3.27
            panel(g, -.077, 0, z, width, height, 239)
            block(g, -.061, 0, z-.127, width+.22, .258, .14, 171)
            for post in range(4):
                block(g, -.089, (post/3-.5)*width, z, .067, .092, height, 240)
            for bar in range(5):
                block(g, -.084, 0, z+bar*height*.25, width+.064, .082, .052, 240)
        for sig in (-1, 1):
            block(g, .022, sig*(dx*.5-.085), .183, .17, .34, 4.92, 171 if j in (0,1,9,10) else 181)
        for z in (.34, 3.51, 4.39):
            block(g, -.126, 0, z, dx, .26, .093, 181)
        if j == 5:
            for t in (-.145, .145):
                block(g, -.24, t, .523, .074, .148, 2.25, 181)
                block(g, -.39, t, .98, .043, .069, .81, 177)
        else:
            # Low display tables and three uneven piles facing the street.
            block(g, -.096, 0, .263, dx-.25, .24, .374, 180)
            block(g, -.138, 0, .635, dx-.23, .255, .048, 181)
            for stack in range(3):
                y = (stack-1)*dx*.217
                for row in range(3 + (stack*7+j*3)%5):
                    length = .32 + .031*((j+row*3)%6)
                    m = [226, 228, 180, 171, 178, 181][(3*row+stack+j)%6]
                    offset = y+.017*((row+j)%4)
                    block(g, -.124, offset, .686+row*.065, length, .221, .061, m)
                    block(g, -.35, offset, .698+row*.065, length*.75, .007, .027, 172)
    for z, ht, d in ((4.42, 1.04, .453), (5.49, .151, .56), (18.618, .21, .236), (23.6, .25, .277)):
        block(f, -.05, 0, z, w, d, ht, 171 if z < 6 else 236)
    for t in (-1,1):
        block(f, -.05, t*dx*3.5, .166, .48, .49, 4.32, 171)
    mark = f.child(-1.06, -dx*3.5, pi*.5)
    mark.block(0, 0, 9.25, .22, 1.422, 7.26, 228)
    for side in (mark, mark.child(0,0,pi)):
        for k,ch in enumerate("FOYLES"):
            letters(side, ch, -.124, 0, 15.332-k*1.04, .717, .774, 226, weight=.12)
    block(f, -.334, 0, 3.506, dx*3, .68, .104, 181)
    block(f, -.338, 0, 3.61, dx*3, .116, .797, 228)
    letters(f, "FOYLES", -.485, 0, 3.685, 4.88, .632, 226, weight=.11)
    return n * 4


def equipment(f, w, h):
    # Long runs of vent blades with a frame set forward of the plant glass.
    panel(f, -0.036, 0, 0.23, w, h, 243)
    n = max(2, round(w / 3.6))
    for j in range(n):
        g = f.child(0, (j + 0.5) * w / n - w * 0.5, key=3286 + j)
        block(g, -0.033, w / n * 0.5 - 0.102, 0.23, 0.204, 0.351, h, 241)
        for k in range(4):
            panel(g, -0.053, 0, 0.39 + k * 3.31, w / n - 0.21, 2.72, 239 if k else 242)
            block(g, -0.043, 0, 3.13 + k * 3.31, w / n, 0.287, 0.334, 240)
            for l in range(4 if k == 0 else 1):
                block(g, -0.094, 0, 0.91 + 0.49 * l + 3.31 * k, w / n - 0.16, 0.084, 0.071, 241)
    if w > 24:
        block(f, -0.312, 0, 3.54, 8.97, 1.41, 0.56, 242)
        letters(f, "BT", -1.744, 0, 3.61, 0.86, 0.33, 247)
    return 3 * n


def roof():
    # BT podium parapets, cooling fans, risers and guard rails. Keep a clear
    # annulus around the concrete stem. Tops read at aerial scale.
    f = Frame(-3769.82, 1278.65, 0.613, key=3920)
    for x, y in ((-9, 9), (-15, 10), (-15, 4), (-21, 4), (-21, 10)):
        g = f.child(x, y)
        g.block(0, 0, 13.93, 4.65, 4.89, 1.64, 241)
        g.block(0, 0, 15.56, 4.81, 5.02, 0.17, 240)
        g.lathe(0, 0, [(15.72, 1.92), (16.05, 1.81)], 242, 18)
        for k in range(7):
            a = g.child(0, 0, k * 2 * pi / 7)
            a.block(0.91, 0, 16.02, 1.53, 0.32, 0.068, 241, 0.29)
        g.lathe(0, 0, [(16.05, 0.399), (16.22, 0.413)], 240, 12)
        for k in range(7):
            g.block(0, 0.43 * (k - 3), 16.24, 3.49, 0.038, 0.039, 242)
    for r in (0, 1):
        f.rail((-7, -5.7 + r * 0.49, 14.6), (-22, -5.7 + r * 0.49, 14.6), 0.29, 240)
        f.rail((-22, -5.7 + r * 0.49, 14.6), (-22, 1, 14.6), 0.29, 240)
    for k in range(32):
        g = f.child(0, 0, k * pi / 16)
        a = f.child(0, 0, (k + 1) * pi / 16)
        for z in (14.27, 15.42):
            beam(g.p(7.32, 0, z), a.p(7.32, 0, z), 0.076, 241, 3923)
        g.block(7.32, 0, 13.9, 0.079, 0.079, 1.58, 240)


def house(f, w, i):
    # Georgian lower storey with a panelled door, steps and area railings.
    panel(f, -0.023, 0, 0.18, w, 4.3, 171)
    p = w / 2 - 1.18
    panel(f, -0.069, p, 0.293, 1.628, 3.29, 172)
    panel(f, -0.09, p, 0.351, 1.264, 2.74, 224 if i % 2 else 228)
    for k in range(3):
        for s in (-0.282, 0.282):
            panel(f, -0.123, p + s, 0.505 + 0.816 * k, 0.439, 0.702, 178)
    block(f, -0.09, p, 3.34, 1.82, 0.349, 0.192, 172)
    for j in range(2):
        block(f, -0.04, p, 0.155 + j * 0.113, 1.68, 0.717 - j * 0.24, 0.123, 172)
    n = max(1, round((w - 2.26) / 2.36))
    span = (w - 2.35) / n
    for j in range(n):
        y = -w * 0.5 + span * (j + 0.5)
        panel(f, -0.06, y, 1.029, span * 0.63, 2.497, 173)
        panel(f, -0.071, y, 1.096, span * 0.58, 2.362, 201)
        for k in range(5):
            panel(f, -0.085, y, 1.096 + k * 0.587, span * 0.58, 0.043, 172)
        panel(f, -0.089, y, 1.096, 0.057, 2.35, 172)
        block(f, -0.033, y, 0.891, span * 0.72, 0.22, 0.141, TRIM)
    for k in range(int((w - 2.18) / 0.18)):
        f.block(-0.603, -w * 0.5 + 0.116 + k * 0.18, 0.227, 0.024, 0.026, 1.04, 178)
    for z in (1.12, 1.216):
        f.block(-0.603, -1.07, z, 0.031, w - 2.18, 0.029, 178)
    block(f, -0.039, 0, 4.02, w, 0.249, 0.233, 172)


def hangs(f, w, i):
    # Plaques and joinery vary without attributing a new tenant.
    known = {422540681: "THE RISING SUN", 659258969: "THE KING AND QUEEN"}
    if i in known:
        block(f, -0.276, 0, 3.342, w - 0.055, 0.061, 0.703, 228)
        letters(f, known[i], -0.358, 0, 3.471, min(8.7, w * 0.87), 0.37, 177, weight=0.093, serif=True)
    if 5 < w < 17 and i % 3 == 0:
        g = f.child(-0.759, -w * 0.5 + 0.441, pi * 0.5)
        g.block(0, 0, 3.658, 0.074, 1.49, 0.057, 178)
        g.block(0, 0, 2.684, 0.126, 0.945, 0.859, 224 if i % 2 else 228)
        for s in (g, g.child(0, 0, pi)):
            s.disk(-0.071, 0, 3.098, 0.309, 177, 16)
            s.disk(-0.082, 0, 3.098, 0.256, 228, 16)
            for k in range(3):
                panel(s, -0.095, 0, 3.02 + 0.061 * k, 0.28 - k * 0.049, 0.027, 177)
