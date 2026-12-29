"""Two street fronts framing the fork, following Historic England 1064599
and 1064598. Preserve the mapped envelopes and the ordinary rear elevations.
"""

from math import atan2, pi, hypot
from bank_forms import STONE, PALE, PANEL, BRONZE, BLACK, GLASS
from exchange import corinthian
from mansion import arched, window


def edge(site, a, b, key):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return site.child(a[0] + dx / 2, a[1] + dy / 2, atan2(dy, dx) - pi / 2, key=key), hypot(dx, dy)


def band(f, w, z, d, h, m=STONE):
    f.block(0.029 - d * 0.5, 0, z, d, w + 0.034, h, m)


def cooper(f, w, n, columns):
    # Recessed five-bay centre and channelled end piers above a Doric frieze.
    band(f, w, 0.11, 0.161, 33.057)
    band(f, w, 0.119, 0.549, 0.483, PANEL)
    for j in range(12):
        band(f, w, 0.61 + j * 0.578, 0.277, 0.55)
    spacing = w / n
    base = f.child(-0.289, 0)
    for i in range(n):
        y = (i - (n - 1) / 2) * spacing
        arched(base, y, 1.246, 4.714, i == n // 2)
        f.block(-0.624, y, 5.763, 0.568, 0.513, 0.751, PALE)
        f.disk(-0.928, y, 6.238, 0.171, STONE, 12)
        for j in (0, 1):
            f.block(-0.607, y, 2.57 + 1.161 * j, 0.067, 2.468, 0.063, BRONZE)
        window(f.child(-0.271, 0), y, 8.879, 1.51, 1.715, bars=2)
        if i in (0, n - 1):
            for j in range(19):
                f.block(-0.407, y, 11.15 + j * 0.731, 1.111, spacing - 0.014, 0.709, STONE)
        g = f.child(-0.973 if i in (0, n - 1) else -0.144, 0)
        for j in range(3):
            window(g, y, 12.02 + 4.392 * j, 1.706, 3.203, 0, 3)
        window(f.child(-0.157, 0), y, 27.622, 1.433, 1.831, bars=2)
        window(f.child(-0.154, 0), y, 30.721, 1.314, 1.466, bars=2)
    if columns:
        for j in range(6):
            corinthian(f, -1.008, (j - 2.5) * spacing, 11.42, 1.08, False)
    for z, d, h in [
        (7.42, 0.623, 0.227),
        (7.637, 0.47, 0.633),
        (8.267, 0.736, 0.186),
        (8.44, 0.844, 0.149),
        (10.818, 1.837, 0.32),
        (11.117, 1.967, 0.312),
        (24.89, 2.151, 0.321),
        (25.202, 1.84, 1.032),
        (26.231, 2.23, 0.351),
        (26.576, 2.38, 0.224),
        (29.96, 0.585, 0.312),
        (32.729, 0.538, 0.526),
    ]:
        band(f, w, z, d, h, PALE if h < 0.38 else STONE)
    for i in range(2 * n):
        y = (i - n + 0.5) * spacing * 0.5
        f.block(-0.47, y, 7.674, 0.191, 0.443, 0.551, PALE)
        for j in [-1, 0, 1]:
            f.block(-0.574, y + 0.121 * j, 7.739, 0.022, 0.038, 0.424, PANEL)
    for i in range(4 * n):
        f.block(-1.989, (i - 2 * n + 0.5) * spacing * 0.25, 25.753, 0.462, 0.436, 0.519, PALE)


def lutyens(f, w, n):
    # A deep gridded banking hall below a quieter upper wall.
    band(f, w, 0.105, 0.184, 35.742)
    band(f, w, 0.125, 0.412, 0.773, PANEL)
    for z, d, h in [
        (1.01, 0.437, 0.354),
        (9.033, 0.667, 0.369),
        (9.402, 0.489, 0.758),
        (10.127, 0.89, 0.217),
        (24.991, 0.518, 0.533),
        (25.511, 0.854, 0.217),
        (29.73, 0.534, 0.323),
        (32.133, 0.357, 0.289),
        (35.442, 0.495, 0.486),
    ]:
        band(f, w, z, d, h)
    pitch = w / n
    for j in range(n):
        y = (j - (n - 1) * 0.5) * pitch
        b = pitch * 0.335
        f.block(-0.206, y, 1.329, 0.169, 2 * b + 0.152, 7.556, BLACK)
        f.block(-0.295, y, 1.453, 0.057, 2 * b, 7.319, GLASS)
        for t in range(-3, 4):
            f.block(-0.366, y + b * t / 3, 1.42, 0.099, 0.063, 7.385, BRONZE)
        for t in range(9):
            f.block(-0.381, y, 1.419 + t * 0.917, 0.124, 2 * b + 0.133, 0.072, BRONZE)
        for s in (-1, 1):
            f.block(-0.289, y + s * (b + 0.193), 1.354, 0.453, 0.289, 7.73, PALE)
        for k in range(3):
            window(f.child(-0.156, 0), y, 11.51 + 4.668 * k, 1.793, 3.117, 0, 3)
        for z in (26.62, 30.596, 33.054):
            window(f.child(-0.16, 0), y, z, 1.421, 1.923 if z < 28 else 1.245, bars=2)
    for j in range(n + 1):
        y = (j - n * 0.5) * pitch
        for i in range(12):
            f.block(-0.225, y, 1.344 + i * 0.642, 0.591, 0.923, 0.613, STONE)


def draw(site):
    # Each run ends at the mapped street corner. Return only as far as the alley.
    cooper(*edge(site, (-57.55, -4.45), (-26.45, -9.67), 1887), 7, True)
    cooper(*edge(site, (-26.45, -9.67), (-31.04, -30.35), 1887), 5, False)
    lutyens(*edge(site, (-24.84, -24.05), (-20.31, -10.86), 1888), 3)
    lutyens(*edge(site, (-20.31, -10.86), (29.60, -27.31), 1888), 13)
