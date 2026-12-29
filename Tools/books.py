"""The painted bookshop fascia. Small Roman caps with curved bowls and flared stems."""

from math import cos, sin, pi, tau
from bank_forms import ENAMEL
from mesh import tri


def nameboard(g):
    for j, ch in enumerate("DAUNT BOOKS"):
        if ch == " ":
            continue
        mid = (j - 5) * 0.309

        def p(x, z):
            return (-0.286, -mid - (x - 0.5) * 0.256, 3.812 + z * 0.32)

        def stroke(a, b, c, d):
            g.face(p(*a), p(*b), p(*c), p(*d), ENAMEL)

        def stem(u, r=0.07):
            stroke((u - r, 0.045), (u + r, 0.045), (u + r, 0.955), (u - r, 0.955))
            for z, d in ((0, 0.066), (1, -0.066)):
                stroke((u - 0.192, z), (u + 0.192, z), (u + r, z + d), (u - r, z + d))

        def curve(x, y, r, t, a, b, s=0.13):
            def pt(i, inside):
                u = a + (b - a) * i / 22
                return x + (r - inside * s) * cos(u), y + (t - inside * 0.068) * sin(u)

            for i in range(22):
                stroke(pt(i, 0), pt(i + 1, 0), pt(i + 1, 1), pt(i, 1))

        if ch == "O":
            curve(0.5, 0.5, 0.486, 0.512, 0, tau, 0.152)
        if ch == "D" or ch == "B":
            stem(0.169)
            for z in ([0, 0.475, 0.937] if ch == "B" else [0, 0.937]):
                stroke((0.15, z), (0.474, z), (0.474, z + 0.063), (0.15, z + 0.063))
            for z, h, r in (
                [(0.5, 0.5, 0.509)] if ch == "D" else [(0.742, 0.258, 0.383), (0.272, 0.272, 0.454)]
            ):
                curve(0.45, z, r, h, -pi / 2, pi / 2, 0.156)
        if ch == "A":
            stroke((0.01, 0), (0.094, 0), (0.516, 1), (0.461, 1))
            stroke((0.82, 0), (0.998, 0), (0.531, 1.019), (0.431, 0.925))
            stroke((0.206, 0.371), (0.712, 0.371), (0.756, 0.304), (0.191, 0.304))
            for x in (0.063, 0.879):
                stroke((x - 0.141, 0), (x + 0.164, 0), (x + 0.082, 0.058), (x - 0.061, 0.058))
        if ch == "N":
            stem(0.1, 0.043)
            stem(0.904, 0.043)
            stroke((0.036, 1), (0.212, 1), (0.942, 0.112), (0.899, -0.012))
        if ch == "U":
            for x, w in ((0.131, 0.077), (0.872, 0.046)):
                stroke((x - w, 0.358), (x + w, 0.358), (x + w, 0.957), (x - w, 0.957))
                stroke((x - 0.177, 1), (x + 0.177, 1), (x + w, 0.94), (x - w, 0.94))
            curve(0.52, 0.362, 0.453, 0.362, pi, tau, 0.138)
        if ch == "T":
            stem(0.5)
            stroke((0.012, 0.919), (0.988, 0.919), (0.988, 1), (0.012, 1))
            for x, s in ((0.01, 1), (0.99, -1)):
                stroke((x, 0.772), (x + 0.056 * s, 0.772), (x + 0.147 * s, 0.955), (x, 0.955))
        if ch == "K":
            stem(0.143)
            stroke((0.151, 0.456), (0.217, 0.412), (0.965, 1), (0.843, 1))
            stroke((0.37, 0.555), (0.484, 0.643), (1.0, 0), (0.795, 0))
        if ch == "S":
            curve(0.5, 0.737, 0.381, 0.27, 0.229, pi * 1.329, 0.123)
            curve(0.489, 0.271, 0.407, 0.281, pi + 0.21, pi * 2.35, 0.13)
            stroke((0.209, 0.561), (0.328, 0.626), (0.789, 0.452), (0.697, 0.348))
    # The street number belongs to the transom over the left-hand entrance.
    for j in range(20):
        a = j * tau / 20
        b = a + tau / 20
        g.rail(
            (-0.031, 0.54 + 0.056 * cos(a), 3.218 + 0.056 * sin(a)),
            (-0.031, 0.54 + 0.056 * cos(b), 3.218 + 0.056 * sin(b)),
            0.014,
            ENAMEL,
        )
    for s, e in [
        ((0.596, 3.22), (0.566, 3.302)),
        ((0.566, 3.302), (0.49, 3.356)),
        ((0.384, 3.167), (0.384, 3.35)),
        ((0.384, 3.35), (0.429, 3.31)),
        ((0.329, 3.166), (0.439, 3.166)),
    ]:
        g.rail((-0.031, *s), (-0.031, *e), 0.019, ENAMEL)


def lanterns(g):
    for i, y in enumerate((-1.52, -0.79, 1.584)):
        z = 2.558 + 0.263 * (i % 2)
        g.limb((0.42, y, 3.463), (0.42, y, z + 0.18), 0.009, 0.009, 178, 5)
        for j in range(24):
            a = j * tau / 24
            b = a + 0.262
            tri(
                g.p(0.32, y, z),
                g.p(0.31 + 0.093 * (j % 2), y + 0.183 * cos(a), z + 0.183 * sin(a)),
                g.p(0.31 + 0.093 * ((j + 1) % 2), y + 0.183 * cos(b), z + 0.183 * sin(b)),
                193 if j % 2 else 187,
                g.key,
            )
