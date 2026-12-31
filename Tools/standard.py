"""The Standard and Camden Town Hall, looking south from St Pancras.

Local X runs west along Euston Road, Y towards Bidborough Street.
See Tests/Standard.md for the two source outlines and design references.
"""

from math import cos, pi, sin, tau

import shapely as sh
from fulham import Frame
from lettering import letters
from mesh import cap, quad, shaft, shell, tri

F = Frame(-2766.98, 2192.14, -2.5707909, 57342)
EXCLUDE = {107005576, 107005592}
# The existing pavement threads between the two buildings. Keep both clear
# areas well inside the old shells, including both mapped hotel outlets.
CLEARANCE = sh.union_all(
    [
        F.outline([(1, 2), (44, 2), (44, 27), (1, 27)]),
        F.outline([(57, 1), (129, 1), (129, 36), (58, 36)]),
    ]
)
CAMERAS = [
    F.view("The Standard", (-22, -34.3, 15.68), (20, 4, 21.5), 61),
    F.view("Argyle Street", (-3.684, 20.86, 1.954), (-0.78, 5.91, 3.561), 54),
    F.view("Camden Town Hall", (58, -31.71, 9.47), (86, 1, 8.723), 42),
    F.view("Double Standard", (41.211, -3.393, 1.839), (40.22, 2.79, 2.151), 39),
]
CAST, PALE, STONE, SHADE, INK = 203, 172, 171, 173, 178
RED, NAVY, OAK, BRONZE, GLOW = 226, 185, 186, 208, 193
PANE, ROOM, GLASS, SMOKE, SLATE = 191, 201, 207, 192, 228
STEEL, ALLOY, COPPER, RAIL, LEAD = 204, 227, 181, 205, 175
TURN = pi / 2
SEVENTH = 5.218 + 7 * 3.493
DECK = SEVENTH + 1.073


def panel(f, x, z, w, h, d, mat):
    """The front and returns of a member applied to the y=0 face."""
    a, b = x - w / 2, x + w / 2
    p = [(a, z), (b, z), (b, z + h), (a, z + h)]
    f.wall(x, -d, z, w, h, mat)
    for i, (u, t) in enumerate(p):
        v, r = p[i - 1]
        f.plate((v, 0, r), (u, 0, t), (u, -d, t), (v, -d, r), mat)


def precast(f, width, level, radius, fine, index):
    """A continuous skin from joint to joint. The corner lights bend around
    a quarter cylinder. Smaller black frames sit behind the splayed reveals.
    """
    mid = 5.218 + (level + 0.5) * 3.493
    n = 2 if fine else 1
    cuts = 5 if radius else 0

    def point(u, v, depth):
        if radius:
            a = (u + width / 2) / radius
            return f.p(
                (radius - depth) * sin(a), radius - (radius - depth) * cos(a), mid + v
            )
        return f.p(u + width / 2, depth, mid + v)

    def rect(w, h, r, depth):
        ring = []
        for j in range(4):
            x = (1 if j in (0, 3) else -1) * (w / 2 - r)
            y = (1 if j < 2 else -1) * (h / 2 - r)
            for k in range(n + 1):
                a = TURN * (j + k / n)
                ring.append(point(x + r * cos(a), y + r * sin(a), depth))
            if j in (0, 2):
                for k in range(1, cuts + 1):
                    ring.append(
                        point(
                            x * (1 - 2 * k / (cuts + 1)),
                            y + (r if j == 0 else -r),
                            depth,
                        )
                    )
        return ring

    # Connect the rounded mould to the four square corners without slivers.
    lip = rect(width - 0.105, 3.323, 0.235, 0)
    outer = []
    for j in range(4):
        x = width / 2 if j in (0, 3) else -width / 2
        y = 3.493 / 2 if j < 2 else -3.493 / 2
        corner = point(x, y, 0)
        outer.extend([corner] * (n + 1))
        if j in (0, 2):
            outer.extend(
                point(x * (1 - 2 * k / (cuts + 1)), y, 0) for k in range(1, cuts + 1)
            )
    for j in range(len(lip)):
        if outer[j] == outer[j - 1]:
            tri(outer[j], lip[j], lip[j - 1], CAST, f.k)
        else:
            quad(outer[j - 1], outer[j], lip[j], lip[j - 1], CAST, f.k)
    throat = rect(width - 0.231, 3.135, 0.184, 0.237)
    w = width * (0.811 if radius else 0.588)
    seat = rect(w, 1.973, 0.151, 0.247)
    glass = rect(w - 0.097, 1.867, 0.116, 0.319)
    shell(lip, throat, CAST, f.k)
    shell(throat, seat, CAST, f.k)
    shell(seat, glass, INK, f.k)
    mat = (ROOM, PANE, GLASS, PANE, GLASS, SMOKE, PANE)[(index * 3 + level * 5) % 7]
    if radius:
        centre = point(0, 0, 0.319)
        for j in range(len(glass)):
            tri(centre, glass[j - 1], glass[j], mat, f.k)
    else:
        if fine and (index * 13 + level * 3) % 23 == 4:
            # A few outward-tilted opening lights amongst the fixed panels.
            low = [
                point((u - width / 2), v, 0.089 if v < 0 else 0.315)
                for u, v in (
                    (width / 2 - w * 0.43, -0.891),
                    (width / 2 + w * 0.43, -0.891),
                    (width / 2 + w * 0.43, 0.898),
                    (width / 2 - w * 0.43, 0.898),
                )
            ]
            quad(*low, PANE, f.k)
            f.bar(
                (width / 2 - w * 0.43, 0.089, mid - 0.891),
                (width / 2 + w * 0.43, 0.089, mid - 0.891),
                0.047,
                INK,
            )
        for j in range(2, len(glass)):
            tri(glass[0], glass[j - 1], glass[j], mat, f.k)


def wing(x, y, w, d, lobes, middle, key):
    """Seven rows over a recessed ground floor. The deep grooves between
    the north and south lobes continue to the top of the parapet.
    """
    r = 1.447
    f = F.at(x, y, 0, key)
    outline = []
    index = 0

    def unit(g, width, curve, fine):
        nonlocal index
        h = g.at(0, 0, 0, index)
        for i in range(7):
            precast(h, width, i, curve, fine, index)
        if curve:
            for k in range(6):
                a = k * TURN / 6
                outline.append(h.p(r * sin(a), r - r * cos(a), 0)[:2])
        else:
            outline.append(h.p(0, 0, 0)[:2])
        if not curve:
            # The dry joint between successive precast panels.
            h.wall(0.008, -0.006, 4.209, 0.016, DECK - 4.24, SHADE)
            for i in range(8):
                h.wall(width * 0.5, -0.009, 5.211 + i * 3.493, width, 0.014, SHADE)
        index += 1

    for side in range(2):
        a = f if not side else f.at(w, d, pi)
        span = w / lobes
        for j in range(lobes):
            b = a.at(j * span, 0)
            unit(b.at(0, r, -TURN), r * TURN, r, not side)
            step = (span - 2 * r) / middle
            for k in range(middle):
                unit(b.at(r + k * step, 0), step, 0, not side)
            unit(b.at(span - r, 0), r * TURN, r, not side)
        return_face = a.at(w, r, TURN)
        count = 17 if lobes == 4 else 16
        step = (d - 2 * r) / count
        for j in range(count):
            unit(return_face.at(j * step, 0), step, 0, side and lobes == 1)
    for z, h, m, lid in ((4.10, 1.118, CAST, SLATE), (SEVENTH, 1.073, CAST, 173)):
        lower, upper = [[(x, y, t) for x, y in outline] for t in (z, z + h)]
        shell(lower, upper, m, f.k)
        cap([lower], SLATE, f.k)
        cap([upper], lid, f.k)


def bubble():
    """The shuttle is parked in mid-rise, with a rounded glazed drum,
    enamelled end caps and twin steel guide rails on the dark vertical cut.
    """
    g = F.at(12.50, 0.205, 0, 120)
    g.b(0, 13.78, 0.056, 3.584, 24.12, 39.881, SLATE)
    g.b(0, 0.932, 3.71, 2.993, 1.988, 36.585, INK)
    g.b(0, 0.871, 39.98, 3.02, 2.02, 0.403, STEEL)
    for s in (-1, 1):
        g.b(1.362 * s, -0.118, 3.74, 0.178, 0.268, 36.41, STEEL)
        g.b(0.861 * s, -0.152, 3.74, 0.051, 0.092, 36.37, ALLOY)
        for j in range(11):
            g.b(s * 1.085, -0.123, 4 + j * 3.4, 0.463, 0.071, 0.054, SLATE)
    # Ground-floor landing behind the projecting car.
    g.b(0, 0.845, 0.09, 2.921, 1.968, 3.683, RED)
    g.wall(0, -0.187, 0.302, 2.27, 2.917, INK)
    for s in (-1, 1):
        g.wall(0.504 * s, -0.202, 0.337, 0.966, 2.714, RED)
        g.b(s * 0.145, -0.26, 1.05, 0.031, 0.11, 0.723, BRONZE)
    g.sign("DECIMO", 0, -0.167, 3.331, 1.38, 0.201, 193)
    g.b(0, -0.353, 0.073, 2.7, 0.43, 0.162, 173)
    # The fully curved front of the car projects towards Euston Road.
    centre = 20.12
    rows = []
    for sign in (-1, 1):
        rows = []
        for k in range(7):
            a = k * pi / 14
            r = 1.089 * cos(a)
            z = centre + sign * (1.125 + 1.042 * sin(a))
            rows.append(
                [
                    g.p(
                        r * cos(tau * j / 24), -0.257 + 0.709 * r * sin(tau * j / 24), z
                    )
                    for j in range(24)
                ]
            )
        for a, b in zip(rows, rows[1:]):
            shell(a, b, RED, g.k)
        peak = g.p(0, -0.257, centre + sign * 2.167)
        for i in range(24):
            tri(rows[-1][i - 1], rows[-1][i], peak, RED, g.k)
    for z0, z1, m in ((-1.125, -1.05, INK), (-1.05, 1.05, SMOKE), (1.05, 1.125, INK)):

        def belt(z):
            return [
                g.p(
                    1.089 * cos(tau * j / 24),
                    -0.257 + 0.709 * 1.089 * sin(tau * j / 24),
                    centre + z,
                )
                for j in range(24)
            ]

        shell(belt(z0), belt(z1), m, g.k)
    for j in (13, 16, 20, 23):
        a = tau * j / 24
        g.b(
            1.09 * cos(a),
            -0.257 + 0.778 * sin(a),
            centre - 1.06,
            0.025,
            0.025,
            2.12,
            BRONZE,
        )


def planter(g, width, depth=0.84, tiled=False):
    """A low planted upstand with ridged blue tile at the hotel entrance."""
    g.b(0, 0, 0.045, width, depth, 0.742, NAVY if tiled else SHADE)
    if tiled:
        n = round(width / 0.18)
        for j in range(n):
            g.wall(
                (j + 0.5) * width / n - width / 2,
                -depth / 2 - 0.007,
                0.066,
                0.012,
                0.72,
                190,
            )
        for z in (0.297, 0.544):
            g.wall(0, -depth / 2 - 0.011, z, width, 0.012, 190)
    g.flat(0, 0, 0.792, width - 0.06, depth - 0.06, 47)
    n = round(width / 0.336)
    for j in range(n):
        x = (j + 0.5) * width / n - width / 2
        h = 0.443 + 0.167 * sin(j * 2.2)
        for k in range(9):
            a = j * 2.29 + k * 2.4
            u, v = 0.263 * cos(a), 0.31 * sin(a)
            g.plate(
                (x, 0, 0.776),
                (x + 0.46 * u - 0.28 * v, 0.46 * v + 0.28 * u, 0.794 + h * 0.65),
                (x + u, v, 0.786 + h + 0.18 * cos(a * 2)),
                (x + 0.44 * u + 0.22 * v, 0.5 * v - 0.22 * u, 0.781 + h * 0.43),
                (48, 42, 49)[k % 3],
            )


def doors(g, width, count, lo=0.438, height=3.46, entry=False):
    """Timber-lined glazing under the overhang, with paired pull handles."""
    step = width / count
    for j in range(count):
        x = step * (j + 0.5) - width / 2
        f = g.at(x, 0, 0, j)
        f.wall(0, 0.03, lo, step, height, ROOM if entry else (SMOKE if j % 4 else PANE))
        f.b(-step / 2, -0.029, lo, 0.078, 0.134, height, OAK)
        f.b(0, -0.043, lo + height - 0.631, step, 0.114, 0.089, OAK)
        if entry and j in (count // 2 - 1, count // 2):
            s = 1 if j == count // 2 - 1 else -1
            f.b(s * (step / 2 - 0.14), -0.188, lo + 0.756, 0.033, 0.058, 0.918, BRONZE)
            for z in (0.81, 1.626):
                f.b(s * (step / 2 - 0.14), -0.097, lo + z, 0.035, 0.169, 0.037, BRONZE)
            f.b(0, -0.034, lo, step, 0.13, 0.156, BRONZE)
        elif j % 2:
            f.b(0, -0.01, lo + 0.863, 0.106, 0.118, 0.124, GLOW)
    g.b(width / 2, -0.03, lo, 0.081, 0.134, height, OAK)
    g.b(0, 0.017, lo + height - 0.06, width, 0.194, 0.213, OAK)


def argyle():
    """Bolt the canopy back to the concrete, carried on two pairs of V posts."""
    g = F.at(1.675, 14.825, -TURN, 131)
    doors(g, 5.4, 4, 0.727, 3.25, True)
    for s in (-1, 1):
        doors(g.at(s * 7.789, 0, 0, 7), 10.178, 6, 0.804, 3.197)
        g.b(s * 7.793, -0.044, 0.056, 10.182, 0.166, 0.749, NAVY)
        g.b(s * 3.073, -0.302, 0.061, 0.733, 0.77, 3.998, STEEL)
        for t in (-1, 1):
            g.bar(
                (s * 2.356, -1.798, 0.714),
                (s * 2.356 + t * 0.643, -2.079, 3.797),
                0.067,
                BRONZE,
            )
        planter(g.at(s * 6.912, -1.939), 8.971, 1.261, True)
        g.b(s * 2.011, -1.897, 0.132, 0.381, 1.876, 0.657, NAVY)
        for y in (-0.488, -1.702, -2.483):
            g.b(s * 1.771, y, 0.153, 0.036, 0.036, 1.48 + y * 0.219, STEEL)
        g.bar((s * 1.771, -0.415, 1.547), (s * 1.771, -2.51, 1.101), 0.043, STEEL)
    g.b(0, -0.48, 0.042, 4.1, 1.157, 0.682, STONE)
    for i in range(5):
        g.b(0, -1.222 - 0.31 * i, 0.029, 3.672, 0.321, 0.586 - 0.108 * i, PALE)
    g.b(0, -1.352, 3.743, 5.902, 2.879, 0.269, CAST)
    for k in range(8):
        a, b = pi * k / 8, pi * (k + 1) / 8
        g.plate(
            (-2.951, -2.791 - 0.134 * sin(a), 3.877 + 0.134 * cos(a)),
            (2.951, -2.791 - 0.134 * sin(a), 3.877 + 0.134 * cos(a)),
            (2.951, -2.791 - 0.134 * sin(b), 3.877 + 0.134 * cos(b)),
            (-2.951, -2.791 - 0.134 * sin(b), 3.877 + 0.134 * cos(b)),
            CAST,
        )
    for x in (-1.63, -0.51, 0.51, 1.63):
        g.flat(x, -1.185, 3.728, 0.17, 0.17, GLOW)
    # The building's red planter sign is read upside down on Argyle Street.
    g.b(4.075, -2.636, 1.088, 2.447, 0.169, 0.425, RED)

    class Inverted:
        key = g.k

        def p(self, y, x, z):
            return g.p(4.075 + x, y, 1.417 - z)

    letters(Inverted(), "THE STANDARD", -2.731, 0, 0, 2.164, 0.239, 222)


def globe(g, x, y):
    """Chromed underside and warm glass at the curved lamp bracket."""
    g.b(x, y + 0.408, 1.785, 0.034, 0.036, 1.324, CAST)
    g.bar((x, y + 0.41, 3.096), (x, y + 0.316, 3.211), 0.03, PALE)
    g.bar((x, y + 0.316, 3.211), (x, y + 0.084, 3.211), 0.03, PALE)
    g.bar((x, y + 0.084, 3.211), (x, y, 3.086), 0.03, PALE)
    shaft(*g.p(x, y, 2.999), 0.123, 0.061, BRONZE, g.k, 8)
    prev = []
    for j in range(5):
        a = (j + 1) * pi / 6
        h = 2.877 - 0.169 * cos(a)
        points = [
            g.p(
                x + 0.169 * sin(a) * cos(tau * k / 10),
                y + 0.169 * sin(a) * sin(tau * k / 10),
                h,
            )
            for k in range(10)
        ]
        if prev:
            shell(prev, points, 206 if j == 1 else GLOW, g.k)
        else:
            cap([points], 206, g.k)
        prev = points
    cap([prev], BRONZE, g.k)


def chair(g):
    """Blue cushion above a tubular, cantilevered loop."""
    shaft(*g.p(0, 0, 0.889), 0.124, 0.307, NAVY, g.k, 12)
    shaft(*g.p(0, 0, 0.853), 0.041, 0.302, 206, g.k, 12)
    g.b(0, -0.277, 1.169, 0.453, 0.127, 0.197, NAVY)
    for s in (-1, 1):
        g.bar((s * 0.189, -0.21, 1.244), (s * 0.237, -0.171, 0.866), 0.027, 206)
        g.bar((s * 0.169, 0.196, 0.912), (s * 0.169, 0.297, 0.498), 0.031, 206)
    for k in range(8):
        a, b = k * tau / 8, (k + 1) * tau / 8
        g.bar(
            (0.288 * cos(a), 0.03 + 0.296 * sin(a), 0.491),
            (0.288 * cos(b), 0.03 + 0.296 * sin(b), 0.491),
            0.027,
            206,
        )


def curtain(g, x):
    """Two woven vertical stripes break the tartan bands in each pleat."""
    for j in range(4):
        a, b = x + 0.106 * j, x + 0.106 * (j + 1)
        u, v = 0.422 + 0.079 * (j % 2), 0.501 - 0.079 * (j % 2)
        g.plate(
            (a, u, 0.903),
            (b, v, 0.903),
            (b, v, 3.631),
            (a, u, 3.631),
            222 if j % 2 else CAST,
        )
        for i in range(4):
            z = 1.01 + i * 0.724
            for h, w, m in (
                (0, 0.053, 183),
                (0.085, 0.079, 184),
                (0.204, 0.051, NAVY),
                (0.296, 0.038, BRONZE),
            ):
                g.plate(
                    (a, u - 0.014, z + h),
                    (b, v - 0.014, z + h),
                    (b, v - 0.014, z + h + w),
                    (a, u - 0.014, z + h + w),
                    m,
                )
        if j % 2 == 0:
            g.plate(
                (a, u - 0.025, 0.903),
                (a + 0.027, 0.419, 0.903),
                (a + 0.027, 0.419, 3.631),
                (a, u - 0.025, 3.631),
                NAVY,
            )


def double_standard(g):
    """The 10.2 m mapped bar display wraps the corner to the alley door.
    Open central lights give a view past the timber sill into the booths.
    """
    g.flat(0, 2.729, 0.462, 10.393, 5.514, 171)
    g.flat(0, 2.714, 3.948, 10.507, 5.567, 195)
    g.wall(0, 5.31, 0.46, 10.361, 3.512, 180)
    for s in (-1, 1):
        g.at(s * 5.173, 2.639, TURN * s).wall(0, 0, 0.439, 5.462, 3.519, 195)
    for k in range(29):
        g.wall((k - 14) * 0.35, 5.284, 0.549, 0.025, 3.346, INK)
    for i in range(4):
        z = 2.076 + i * 0.433
        g.b(0, 5.143, z, 9.511, 0.358, 0.063, OAK)
        g.wall(0, 4.948, z - 0.013, 9.479, 0.028, GLOW)
        if i > 2:
            continue
        for j in range(18):
            x = (j - 8.5) * 0.518 + 0.123 * sin(i + j)
            h = 0.164 + 0.056 * sin(j * 1.963 + i)
            mat = (183, BRONZE, 188, 184, 206)[(i + j) % 5]
            g.b(x, 5.126, z + 0.061, 0.104, 0.104, h, mat)
            g.b(x, 5.126, z + 0.059 + h, 0.047, 0.056, 0.091, mat)
            g.wall(x, 5.062, z + 0.104, 0.091, 0.061, 187)
    g.b(0, 4.209, 0.466, 9.91, 0.738, 1.063, 180)
    g.b(0, 4.208, 1.524, 10.091, 0.843, 0.136, BRONZE)
    g.b(0, 4.208, 1.657, 10.138, 0.863, 0.062, ALLOY)
    # Banquettes facing the windows. Three steel-edged tables and blue chairs.
    for j in (-1, 0, 1):
        q = g.at(j * 3.1, 0, 0, j + 1)
        q.b(0, 2.889, 0.472, 2.906, 0.843, 0.491, 184)
        q.b(0, 3.22, 0.947, 2.928, 0.231, 0.633, 184)
        for k in (-1, 1):
            q.b(k * 0.728, 2.824, 0.923, 1.433, 0.722, 0.158, 223)
            q.b(k * 0.728, 3.146, 1.093, 1.427, 0.168, 0.434, 223)
        for k in range(12):
            q.wall((k - 5.5) * 0.239, 3.057, 1.147, 0.015, 0.354, 184)
        for s in (-1, 1):
            h = q.at(0.642 * s, 0)
            h.b(0, 1.964, 0.47, 0.503, 0.413, 0.074, INK)
            shaft(*h.p(0, 1.964, 0.525), 0.695, 0.063, 206, h.k, 8)
            h.b(0, 1.964, 1.211, 1.008, 0.858, 0.093, 206)
            h.flat(0, 1.964, 1.314, 0.938, 0.788, 184)
            shaft(*h.p(0.212, 2.093, 1.316), 0.09, 0.067, GLOW, h.k, 8)
            chair(h.at(0, 1.209, 0.188 * s))
            globe(h, 0.331 * s, 2.48)
    for j in range(4):
        curtain(g, -4.953 + 3.126 * j)
    # Keep lower timber and metal rails solid even at the open lights.
    for j in range(6):
        x = -4.25 + j * 1.7
        g.b(x, -0.025, 0.414, 1.699, 0.215, 0.572, 195)
        g.wall(x, -0.142, 0.509, 1.469, 0.392, 180)
        g.wall(x, -0.036, 2.921, 1.699, 0.672, PANE)
        g.b(x, -0.073, 0.975, 1.694, 0.236, 0.117, OAK)
        g.b(x, -0.08, 2.903, 1.698, 0.241, 0.083, OAK)
        g.wall(x, -0.21, 1.602, 1.66, 0.039, 206)
        g.b(x, -0.039, 1.094, 0.055, 0.073, 1.801, ALLOY)
    for j in range(7):
        x = -5.1 + j * 1.7
        g.b(x, -0.058, 0.422, 0.112, 0.216, 3.221, OAK)
        g.b(x, -0.169, 0.597, 0.048, 0.025, 2.813, BRONZE)
    g.b(0, -0.081, 3.587, 10.291, 0.266, 0.333, 180)
    g.sign("DOUBLE STANDARD", 0, -0.227, 3.651, 3.491, 0.187, 193)


def hotel_base():
    f = F.at(0, 0, 0, 142)
    # The rear terrace faces away from Euston Road. Keep the right of way open.
    f.b(23.222, 15.148, 0.024, 43.051, 26.318, 0.426, SHADE)
    for x, w, n in ((6.321, 9.389, 6), (29.723, 30.146, 16)):
        g = f.at(x, 1.991)
        if x < 10:
            doors(g, w, n)
        else:
            doors(f.at(24.471, 1.991), 19.642, 11)
            double_standard(f.at(39.37, 1.991, 0, 101))
        doors(f.at(x, 28.297, pi, 16), w, n)
        for j in (-1, 1):
            g.b(j * (w / 2 - 0.323), -0.113, 0.061, 0.581, 0.666, 4.03, STEEL)
    for y in (1.51, 28.727):
        for j in range(5):
            x = 14.797 + 7.392 * j
            shaft(*f.p(x, y, 0.067), 4.053, 0.398, STEEL, f.k, 10)
            if y < 2:
                for k in range(10):
                    a = k * tau / 10
                    f.b(
                        x + 0.402 * cos(a),
                        y + 0.402 * sin(a),
                        0.193,
                        0.043,
                        0.043,
                        3.831,
                        ALLOY,
                    )
    doors(f.at(44.789, 15.131, TURN), 26.354, 14)
    entry = f.at(44.789, 20.66, TURN)
    doors(entry.at(0, -0.393), 4.063, 4, 0.455, 3.259, True)
    entry.b(0, -0.438, 3.437, 4.912, 0.745, 0.431, STEEL)
    entry.sign("DOUBLE STANDARD", 0, -0.829, 3.528, 3.477, 0.219, 193)
    for j in range(3):
        entry.b(0, -0.661 - 0.312 * j, 0.025, 4.06, 0.322, 0.414 - j * 0.124, STONE)
    for x in (21.482, 30.11, 39.384):
        planter(f.at(x, 29.757, pi), 5.2, 1.15)
    for x in (19.166, 35.32):
        planter(f.at(x, 0.534), 4.984, 1.016, True)
    for y in (6.45, 13.854, 25.797):
        planter(f.at(45.806, y, TURN), 4.216, 0.932)
    argyle()


def tower_bay(f, width, depth, top, count):
    """The aluminium fins flare out above the terrace.
    Rounded corners and a recessed shadow at each party line break the glass.
    """
    r = 1.114
    pts = [(0, depth)]
    for j in range(5):
        a = j * pi / 8
        pts.append((r - r * cos(a), r - r * sin(a)))
    for j in range(1, count):
        pts.append((r + j * (width - 2 * r) / count, 0))
    for j in range(5):
        a = j * pi / 8
        pts.append((width - r + r * sin(a), r - r * cos(a)))
    pts.append((width, depth))
    lo = 32.374 if count == 13 else 32.389
    if count == 13:
        top += 0.015
    for i, (z, t, mat) in enumerate(
        (
            (lo, lo + 0.577, STEEL),
            (lo + 0.577, 36.229, GLASS),
            (36.229, 36.562, SLATE),
            (36.562, top - 1.272, PANE),
            (top - 1.272, top, STEEL),
        )
    ):

        def ring(h):
            return [f.p(x, y, h) for x, y in pts]

        lower, upper = ring(z), ring(t)
        for k in range(1, len(pts)):
            quad(lower[k - 1], lower[k], upper[k], upper[k - 1], mat, f.k)
        if i == 0:
            cap([lower], BRONZE, f.k)
        if i == 4:
            cap([upper], SLATE, f.k)
    for j in range(count + 1):
        x = r + j * (width - 2 * r) / count
        for s in (-1, 1):
            dx = s * 0.029
            f.plate(
                (x + dx, 0.061, lo),
                (x + dx, -0.193, lo + 0.56),
                (x + dx, -0.544, top),
                (x + dx, 0.061, top),
                SLATE,
            )
        f.plate(
            (x - 0.029, -0.193, lo + 0.56),
            (x + 0.029, -0.193, lo + 0.56),
            (x + 0.029, -0.544, top),
            (x - 0.029, -0.544, top),
            STEEL,
        )
        if j < count:
            f.b(
                x + 0.5 * (width - 2 * r) / count,
                -0.061,
                lo + 0.542,
                0.046,
                0.138,
                3.266,
                STEEL,
            )


def upper():
    f = F.at(0, 0, 0, 169)
    # Set-back oak bedroom front. The lower ledge remains visible as a terrace.
    f.b(22.981, 14.841, DECK - 0.019, 39.927, 24.099, 3.808, OAK)
    for side in (False, True):
        g = f.at(45.38, 29.296, pi, 14) if side else f.at(0.714, 0.56)
        for j in range(15):
            h = g.at(3.87 + 2.639 * j, 2.22, 0, j)
            h.wall(0, -0.034, DECK + 0.141, 2.393, 1.798, ROOM)
            h.b(0, -0.046, DECK + 0.124, 0.064, 0.064, 1.838, BRONZE)
        for j in range(4):
            k = j if not side else 3 - j
            t = (
                f.at(14.836 + k * 7.741, 0.25, 0, j)
                if not side
                else f.at(22.178 + k * 7.741, 29.592, pi, j)
            )
            tower_bay(t, 7.278, 3.4, 42.143, 3)
        e = f.at(0.674, 0.964) if not side else f.at(10.224, 28.621, pi)
        tower_bay(e, 9.551, 3.27, 43.577, 4)
        for j in range(18):
            x = 1.124 + 2.441 * j
            g.b(x, 0.21, DECK, 0.039, 0.041, 1.039, INK)
        for z in (0.336, 0.958):
            g.b(21.856, 0.21, DECK + z, 41.515, 0.044, 0.053, STEEL)
        for j in range(5):
            # Planted privacy screens beside outside baths.
            x = 3.456 + 7.491 * j
            g.b(x, 0.961, DECK - 0.014, 0.371, 1.33, 0.499, STEEL)
            for k in range(9):
                y = 0.399 + k * 0.146
                g.b(
                    x + 0.061 * sin(k),
                    y,
                    DECK + 0.464,
                    0.276,
                    0.138,
                    0.364 + 0.209 * cos(3 * k),
                    48 if k % 2 else 42,
                )
            g.b(x + 1.799, 1.461, DECK - 0.024, 2.274, 0.817, 0.589, 180)
            g.b(x + 1.799, 1.461, DECK + 0.548, 2.311, 0.858, 0.14, PALE)
            g.flat(x + 1.799, 1.461, DECK + 0.696, 1.892, 0.537, 190)
    for side in (False, True):
        g = f.at(44.943, 3.366, TURN, 17) if side else f.at(0.68, 26.578, -TURN, 18)
        tower_bay(g, 22.73, 3.422, 42.143 if side else 43.577, 13)
        for j in range(11):
            g.at(1.056 + j * 2.029, 0.013, 0, j).wall(0, 0, 33.35, 0.087, 2.419, ALLOY)
    f.b(22.992, 14.784, 32.822, 39.846, 23.548, 9.298, SLATE)
    f.b(6.198, 14.798, 34.84, 8.642, 23.23, 8.661, SLATE)
    # Plant screen and the open roof terrace over Decimo.
    f.b(24.612, 18.84, 42.105, 19.419, 8.852, 1.531, STEEL)
    for k in range(11):
        f.wall(24.612, 14.392, 42.246 + 0.117 * k, 19.116, 0.047, INK)
    for x in (18.04, 22.055, 26.07):
        f.b(x, 18.733, 43.632, 3.547, 5.101, 0.493, ALLOY)
        for y in (17.661, 19.873):
            shaft(*f.p(x, y, 44.119), 0.062, 0.896, SLATE, f.k, 16)
            for j in range(5):
                a = j * tau / 5
                f.bar(
                    (x, y, 44.2),
                    (x + 0.738 * cos(a), y + 0.738 * sin(a), 44.2),
                    0.114,
                    190,
                )
    for i in range(22):
        f.b(15.72 + i * 1.317, 1.835, 42.124, 0.033, 0.046, 1.165, INK)
    f.b(29.565, 1.835, 43.171, 27.723, 0.051, 0.063, INK)
    for j in range(5):
        x = 17.602 + 5.293 * j
        shaft(*f.p(x, 6.14, 42.106), 0.752, 0.084, INK, f.k, 7)
        shaft(*f.p(x, 6.14, 42.857), 0.072, 0.688, OAK, f.k, 12)
        f.b(x, 7.938, 42.079, 3.16, 0.626, 0.53, COPPER)
        f.b(x, 8.276, 42.518, 3.166, 0.147, 0.579, COPPER)


def civic_details(f, judd):
    """Carved door heads, paired lanterns and the relief above Judd Street."""
    span = DEPTH / 13 if judd else WIDTH / 23
    for i in (-1, 0, 1) if judd else (-5, 5):
        g = f.at(i * span, -0.664)
        z = 3.903 if judd else 3.267
        for j in range(8):
            a, b = j * pi / 4, (j + 1) * pi / 4

            def p(t, g=g, z=z):
                return g.p(0.148 * sin(t), -0.077, z + 0.201 + 0.189 * cos(t))

            tri(g.p(0, -0.202, z + 0.216), p(a), p(b), STONE, g.k)
        for s in (-1, 1):
            g.b(s * 0.514, 0.227, 0.823 if judd else 0.298, 0.846, 0.068, 0.893, COPPER)
            for j in range(3):
                g.b(
                    s * 0.514,
                    0.189,
                    (0.939 if judd else 0.414) + 0.228 * j,
                    0.618,
                    0.029,
                    0.026,
                    BRONZE,
                )
            g.b(s * 0.225, 0.064, 1.209 if judd else 0.846, 0.044, 0.067, 0.82, BRONZE)
            if not judd:
                g.b(s * 1.192, -0.067, 2.483, 0.133, 0.178, 0.41, COPPER)
                g.b(s * 1.192, -0.17, 2.528, 0.092, 0.083, 0.316, GLOW)
        if not judd:
            # Curve the architrave over the principal first-floor window.
            for j in range(16):
                a, b = pi * j / 16, pi * (j + 1) / 16

                def arch(t, r):
                    return (r * cos(t), 0.409, 9.784 + 0.741 * r * sin(t))

                g.plate(
                    arch(a, 0.802), arch(b, 0.802), arch(b, 0.952), arch(a, 0.952), PALE
                )
    if judd:
        # An abbreviated gilded shield, two raised supports and crown.
        f.b(0, -0.14, 9.696, 0.489, 0.284, 0.548, NAVY)
        tri(
            f.p(-0.239, -0.281, 9.722),
            f.p(0.239, -0.281, 9.722),
            f.p(0, -0.281, 9.493),
            NAVY,
            f.k,
        )
        for s in (-1, 1):
            f.bar((s * 0.214, -0.307, 9.747), (-s * 0.214, -0.307, 10.119), 0.042, 177)
            f.bar(
                (s * 0.371, -0.202, 9.618), (s * 0.451, -0.221, 10.076), 0.126, COPPER
            )
            f.b(s * 0.412, -0.219, 10.042, 0.209, 0.159, 0.176, COPPER)
        f.b(0, -0.206, 10.214, 0.433, 0.133, 0.083, 177)
        for j in (-1, 0, 1):
            f.b(0.151 * j, -0.218, 10.283, 0.061, 0.081, 0.127, 177)
        f.wall(0, -1.196, 15.139, 0.681, 0.469, INK)
        for j in range(6):
            f.wall(0, -1.209, 15.158 + j * 0.071, 0.68, 0.025, STEEL)
    # Dressed stones with a recessed perimeter at every column base.
    for j in range(4 if judd else 14):
        x = span * (j - (1.5 if judd else 6.5))
        for k in range(8):
            z = 0.94 + k * 0.519
            side = -0.701 if judd else (-0.726 if j in (1, 2, 11, 12) else 0)
            f.wall(x, side - 0.033, z, 0.784, 0.038, SHADE)


def soffits():
    # Waffle coffers under the lifted concrete base along Euston Road.
    f = F.at(0, 0, 0, 152)
    for j in range(23):
        x = 15.986 + j * 1.242
        for y in (0.011, 1.113):
            f.flat(x, y, 4.082, 1.021, 0.919, STEEL)
            f.flat(x, y, 4.069, 0.883, 0.766, SLATE)
            if j % 3 == 0 and y > 1:
                f.flat(x, y, 4.054, 0.29, 0.174, GLOW)
    for j in range(12):
        y = 2.361 + 2.24 * j
        if 11.52 < y < 18.14:
            continue
        f.flat(0.731, y, 4.081, 1.116, 1.729, INK)
        f.flat(0.731, y, 4.076, 0.913, 1.571, STEEL)
        f.flat(0.731, y, 4.063, 0.174, 0.17, GLOW)
    # Vertical strips in the concrete nibs either side of the lift gap.
    for x, y in ((10.922, 7.813), (14.037, 8.636)):
        f.b(x, y, 4.114, 0.502, 9.976, 25.739, SLATE)
        for j in range(7):
            f.b(x, y, 5.224 + j * 3.493, 0.571, 10.059, 0.131, STEEL)


def hotel():
    wing(-0.308, 0.109, 11.08, 29.11, 1, 5, 1)
    wing(14.2, -1.054, 32.19, 31.742, 4, 3, 61)
    hotel_base()
    soffits()
    bubble()
    upper()


# Camden Town Hall. A continuous channelled base, then two floors behind
# the giant order. The 23 windows run from Tonbridge Walk to Judd Street.
WIDTH, DEPTH = 75.918, 36.662
HALL = F.at(54.173, -0.137, 0, 254)
BELT, TOP = 5.642, 14.637


def sash(f, z, w, h, detail=True, door=False):
    """Black steel casements and a separate, thicker opening frame."""
    f.wall(0, 0.036, z, w, h, ROOM if detail else GLASS)
    n = 4 if detail else 3
    for i in range(n + 1):
        x = w * (i / n - 0.5)
        f.wall(x, -0.013, z, 0.042 if i % 2 else 0.061, h, INK)
    for j in range(7 if detail else 4):
        y = z + h * j / (6 if detail else 3)
        f.wall(0, -0.029, y, w, 0.041 if j % 3 else 0.073, INK)
    if door:
        for s in (-1, 1):
            f.b(0.226 * s, -0.105, z + h * 0.467, 0.038, 0.151, 0.729, BRONZE)
            f.b(0.233 * w * s, -0.016, z, 0.456 * w, 0.084, 0.591, COPPER)
    elif detail:
        f.b(0, -0.027, z + 0.585 * h, w, 0.088, 0.074, INK)


def opening(f, low, high, pitch, z, w, h, detailed=True, door=False):
    """The ashlar returns into a real recess, leaving the sash visible."""

    def rect(a, t, b, u, y):
        return [f.p(x, y, v) for x, v in ((a, t), (b, t), (b, u), (a, u))]

    outer = rect(-pitch / 2, low, pitch / 2, high, 0)
    rim = rect(-w / 2, z, w / 2, z + h, 0)
    back = rect(-w / 2, z, w / 2, z + h, 0.355)
    shell(outer, rim, STONE, f.k)
    shell(rim, back, PALE, f.k)
    sash(f.at(0, 0.295), z, w, h, detailed, door)
    if not door:
        f.b(0, 0.104, z - 0.056, w + 0.18, 0.349, 0.114, PALE)
    # The middle of the stone head projects just beyond its two neighbours.
    if detailed:
        f.plate(
            (-0.119, -0.021, z + h),
            (0.119, -0.021, z + h),
            (0.183, -0.077, z + h + 0.334),
            (-0.183, -0.077, z + h + 0.334),
            PALE,
        )


def fan(f, z, w):
    for j in range(-2, 3):
        a, b = w * (j - 0.464) / 5, w * (j + 0.464) / 5
        f.plate(
            (a, -0.034, z),
            (b, -0.034, z),
            (b * 1.313, -0.046, z + 0.408),
            (a * 1.313, -0.046, z + 0.408),
            PALE if not j else STONE,
        )
        f.plate(
            (a, -0.034, z),
            (a * 1.313, -0.046, z + 0.408),
            (a * 1.313, 0.003, z + 0.408),
            (a, 0.003, z),
            SHADE,
        )


def basement(f, pitch, details, entry=False, judd=False):
    if entry:
        w = 1.872 if judd else 1.685
        h = 3.168 if judd else 3.042
        z = 0.748 if judd else 0.245
        g = f.at(0, -0.664)
        opening(g, 0.027, BELT, pitch, z, w, h, True, True)
        fan(g, z + h, w)
        for s in (-1, 1):
            panel(g, s * (w / 2 + 0.134), z, 0.229, h, 0.133, PALE)
        panel(g, 0, z + h + 0.33, w + 0.62, 0.152, 0.17, PALE)
        if judd:
            return
        for s in (-1, 1):
            x = s * pitch * 0.5
            f.plate(
                (x, 0, 0.026),
                (x, -0.664, 0.026),
                (x, -0.664, BELT),
                (x, 0, BELT),
                STONE,
            )
        if not judd:
            g.b(0, -0.213, 0.092, w + 0.453, 0.653, 0.125, PALE)
        return
    base = 1.556 if judd else 2.226
    opening(f, 0.043, BELT, pitch, base, 1.556, 4.976 - base, details)
    for j in range(10):
        z = 0.466 + j * 0.489
        if base < z < 4.996:
            for s in (-1, 1):
                f.wall(
                    s * (pitch + 1.556) * 0.25,
                    -0.021,
                    z,
                    (pitch - 1.556) * 0.5,
                    0.029,
                    SHADE,
                )
        else:
            f.wall(0, -0.02, z, pitch, 0.032, SHADE)
    if details and not judd:
        # Low grilled windows set into the continuous plinth along Euston Road.
        f.wall(0, -0.027, 0.792, 1.163, 0.761, INK)
        for j in range(7):
            f.wall((j - 3) * 0.155, -0.061, 0.79, 0.036, 0.76, STEEL)
        for z in (0.866, 1.386):
            f.wall(0, -0.078, z, 1.16, 0.041, STEEL)
        fan(f, 1.558, 1.16)


def aedicule(f):
    for s in (-1, 1):
        x = s * 0.888
        shaft(*f.p(x, -0.111, 6.126), 3.281, 0.111, PALE, f.k, 8)
        for z in (6.073, 9.337, 9.452):
            f.b(x, -0.115, z, 0.347, 0.391, 0.106, PALE)
    for z, w, d, h in (
        (6.01, 2.33, 0.247, 0.106),
        (9.529, 2.29, 0.281, 0.183),
        (9.718, 2.439, 0.34, 0.112),
        (9.833, 2.118, 0.244, 0.146),
    ):
        panel(f, 0, z, w, h, d, PALE)


def ashlar(f, pitch, trim, detail):
    opening(f, BELT, 10.573, pitch, 6.164, 1.442, 3.176, detail)
    opening(f, 10.573, TOP, pitch, 11.242, 1.459, 2.169, detail)
    if trim:
        for s in (-1, 1):
            for j in range(8):
                f.wall(s * 0.869, -0.024, 6.196 + 0.39 * j, 0.331, 0.034, SHADE)
        fan(f, 9.347, 1.47)
        f.wall(0, -0.018, 10.258, 1.584, 0.173, SHADE)


def giant(f, x, square=False):
    """A tapered shaft rises from stacked mouldings to a flared capital
    carrying two staggered rows of carved acanthus on the street side.
    """
    g = f.at(x, -1.018)
    g.b(0, 0, BELT + 0.098, 1.077, 1.07, 0.177, PALE)
    if square:
        g.b(0, 0.128, BELT + 0.254, 0.878, 1.09, 7.573, PALE)
    else:
        sections = (
            (5.903, 0.484),
            (6.025, 0.512),
            (6.112, 0.427),
            (6.214, 0.401),
            (12.831, 0.367),
            (12.887, 0.412),
            (12.967, 0.381),
            (13.501, 0.526),
        )
        rows = [
            [g.p(r * cos(j * tau / 12), r * sin(j * tau / 12), z) for j in range(12)]
            for z, r in sections
        ]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            shell(a, b, PALE if i != 4 else STONE, g.k)
    for k in range(2):
        for j in range(9):
            a = (j + 0.5 * k) * pi / 8
            b = g.at(0, 0, a - TURN)
            z = 12.878 + 0.267 * k
            v = -0.429 - 0.077 * k
            root = b.p(0, v + 0.043, z)
            tip = b.p(0, v - 0.148, z + 0.415)
            keel = b.p(0, v - 0.166, z + 0.246)
            for s in (-1, 1):
                edge = b.p(0.092 * s, v - 0.037, z + 0.235)
                tri(root, edge, keel, STONE, g.k)
                tri(tip, edge, keel, PALE, g.k)
    for z, w, h in ((13.498, 0.97, 0.118), (13.608, 1.149, 0.092)):
        g.b(0, 0, z, w, w, h, PALE)
    for s in (-1, 1):
        b = g.at(0.438 * s, -0.478)
        for k in range(8):
            a, c = tau * k / 8, tau * (k + 1) / 8
            tri(
                b.p(0, -0.039, 13.432),
                b.p(0.153 * sin(a), -0.095, 13.432 + 0.143 * cos(a)),
                b.p(0.153 * sin(c), -0.095, 13.432 + 0.143 * cos(c)),
                PALE,
                b.k,
            )


def balcony(f, w):
    """Wrought iron guard with overlapping ovals."""
    f.b(0, -0.542, 5.876, w, 0.68, 0.093, PALE)
    for z in (5.954, 6.494, 6.588):
        f.b(0, -0.809, z, w, 0.04, 0.034, INK)
    for j in range(7):
        x = (j - 3) * w * 0.117
        for k in range(8):
            a, b = tau * k / 8, tau * (k + 1) / 8

            def p(t, r, x=x):
                return (x + (0.176 + r) * cos(t), -0.818, 6.221 + (0.244 + r) * sin(t))

            f.plate(p(a, -0.014), p(b, -0.014), p(b, 0.014), p(a, 0.014), INK)


def pediment(f, span):
    z = 15.022
    r = span / 2 + 0.574
    rise = 2.352
    a, b, c = (-r, z), (r, z), (0, z + rise)

    def ring(y):
        return [f.p(x, y, t) for x, t in (a, b, c)]

    tri(*ring(-1.189), PALE, f.k)
    shell(ring(-1.189), ring(0.365), STONE, f.k)
    for s in (-1, 1):
        for y, h, d, m in (
            (-1.499, 0, 0.165, STONE),
            (-1.607, 0.154, 0.103, PALE),
            (-1.471, -0.095, 0.082, PALE),
        ):
            f.plate(
                (s * r, y, z + h),
                (0, y, z + h + rise),
                (0, y, z + h + rise + d),
                (r * s, y, z + h + d),
                m,
            )
            f.plate(
                (s * r, y, z + h + d),
                (0, y, z + h + rise + d),
                (0, 0.267, z + h + rise + d),
                (s * r, 0.267, z + h + d),
                LEAD,
            )
        for j in range(1, 13):
            f.b(
                r * s * j / 13,
                -1.327,
                z + rise * (1 - j / 13) - 0.225,
                0.133,
                0.303,
                0.182,
                PALE,
            )
    for j in range(26):
        f.b((j - 12.5) * span / 25, -1.416, 14.739, 0.129, 0.323, 0.148, PALE)


def entablature(g, width):
    for z, d, h, material in (
        (13.693, 1.542, 0.181, PALE),
        (13.868, 1.458, 0.142, STONE),
        (14.009, 1.491, 0.469, PALE),
        (14.468, 1.563, 0.157, STONE),
        (14.617, 1.665, 0.15, PALE),
        (14.853, 1.738, 0.179, PALE),
    ):
        panel(g, 0, z, width, h, d, material)


def order(g, step, judd):
    """Two pavilions around seven intervening bays on Euston Road.
    Judd Street has one central pavilion above the three entrance doors.
    """
    count = 3 if judd else 13
    width = count * step
    g.b(0, -0.728, BELT - 0.145, width + 0.82, 1.596, 0.261, PALE)
    g.b(0, -0.657, BELT - 0.413, width + 0.769, 1.487, 0.269, STONE)
    for j in range(count + 1):
        giant(g, step * (j - count / 2), j in ({0, 3} if judd else {0, 3, 10, 13}))
    for i in (0,) if judd else (-5, 5):
        k = g.at(i * step, 0)
        entablature(k, 3 * step + 0.994)
        pediment(k, 3 * step)
        if not judd:
            # Inset flanking doors with paired pilasters beneath the pavilion.
            aedicule(k)
    for i in (-1, 0, 1):
        balcony(g.at(i * step, 0), 1.861)
    if not judd:
        for i in range(-3, 4):
            adjust = 0.25 if i == -3 else -0.25 if i == 3 else 0
            entablature(g.at(i * step + adjust, 0), step - 0.029 - 2 * abs(adjust))
    g.sign(
        "CAMDEN TOWN HALL", 0, -1.424, 5.275, 4.7 if judd else 5.92, 0.193, 181, 0.071
    )


def elevation(f, width, count, kind):
    step = width / count
    judd = kind == "Judd"
    north = kind == "Euston"
    detail = judd or north
    g = f.at(width * 0.5, 0)
    for j in range(count):
        i = j - count // 2
        h = g.at(i * step, 0, 0, j + 1)
        entry = (judd and abs(i) <= 1) or (north and abs(i) == 5)
        if kind == "south" and i in (0, 7, 8):
            opening(h, 0.043, BELT, step, 0.145, 2.444, 3.687, True, True)
            h.b(0, -0.118, 3.81, 2.873, 0.326, 0.183, BRONZE)
        else:
            basement(h, step, detail, entry, judd)
        end = min(j, count - 1 - j)
        ashlar(h, step, detail and end in (0, 2, 4), detail)
        if detail and end == 2:
            aedicule(h)
    panel(g, 0, BELT - 0.258, width, 0.164, 0.261, PALE)
    for z, d, t in (
        (13.719, 0.14, 0.162),
        (13.876, 0.222, 0.157),
        (14.032, 0.126, 0.364),
        (14.385, 0.226, 0.312),
    ):
        panel(g, 0, z, width, d=d, h=t, mat=PALE)
    if detail:
        order(g, step, judd)
        civic_details(g, judd)


def judd_entry(g):
    # The door threshold, five shallow treads, rails and side ramp.
    span = 1.5 * DEPTH / 13
    for x in (-span, span):
        g.plate(
            (x, 0, 0.026), (x, -0.664, 0.026), (x, -0.664, BELT), (x, 0, BELT), STONE
        )
    for j in range(5):
        g.b(0, -0.78 - 0.309 * j, 0.048, 9.643, 0.316, 0.698 - j * 0.127, PALE)
    for x in (-4.423, -1.414, 1.414, 4.423):
        for y in (-0.69, -1.981):
            g.b(x, y, 0.123, 0.04, 0.04, 1.806 + 0.446 * y, INK)
        g.bar((x, -0.544, 1.698), (x, -2.184, 1.029), 0.047, INK)
    g.plate(
        (4.97, -1.741, 0.764),
        (14.21, -1.741, 0.157),
        (14.21, -0.339, 0.157),
        (4.97, -0.339, 0.764),
        STONE,
    )
    g.plate(
        (4.97, -1.741, 0.069),
        (14.21, -1.741, 0.069),
        (14.21, -1.741, 0.157),
        (4.97, -1.741, 0.764),
        STONE,
    )
    for j in range(7):
        x = 4.97 + j * 1.54
        g.b(x, -1.688, 0.134, 0.041, 0.041, 1.521 - 0.1012 * j, INK)
    g.bar((4.97, -1.688, 1.649), (14.21, -1.688, 1.045), 0.044, INK)


def arched_light(f, step):
    """The three tall round heads on Tonbridge Walk."""
    z, r = 11.563, 1.192
    f.wall(0, 0.413, BELT, step, TOP - BELT, STONE)
    sash(f.at(0, 0.176), 6.14, 2 * r, z - 6.14, True)
    for s in (-1, 1):
        x = s * r
        f.wall(s * (r + step / 2) * 0.5, 0, BELT, step / 2 - r, z - BELT, PALE)
        f.plate((x, 0, 6.14), (x, 0.242, 6.14), (x, 0.242, z), (x, 0, z), STONE)
    f.wall(0, 0, BELT, 2 * r, 6.14 - BELT, STONE)
    f.b(0, 0.084, 5.979, 2 * r + 0.241, 0.429, 0.175, PALE)
    for j in range(16):
        a, b = pi * j / 16, pi * (j + 1) / 16

        def p(t, rad, y):
            return f.p(rad * cos(t), y, z + rad * sin(t))

        tri(p(a, r, 0.214), p(b, r, 0.214), f.p(0, 0.214, z), ROOM, f.k)
        quad(p(a, r, 0), p(b, r, 0), p(b, r, 0.214), p(a, r, 0.214), PALE, f.k)
        quad(p(a, r, 0), p(b, r, 0), p(b, r + 0.265, 0), p(a, r + 0.265, 0), STONE, f.k)
        if j % 2 == 0:
            f.bar((0, 0.189, z), (r * cos(a), 0.189, z + r * sin(a)), 0.057, INK)
    f.b(0, 0, z + r - 0.078, 0.229, 0.115, 0.415, PALE)


def tonbridge():
    # The south-east corner steps in at the Bidborough end.
    f = HALL.at(0, 27.611, -TURN, 94)
    g = HALL.at(3.172, DEPTH, -TURN, 112)
    for i in range(3):
        t = g.at((i + 0.5) * (DEPTH - 27.611) / 3, 0, 0, i)
        basement(t, (DEPTH - 27.611) / 3, False)
        ashlar(t, (DEPTH - 27.611) / 3, False, False)
    g.at(DEPTH - 27.611, 0, -TURN).wall(1.586, 0, 0.028, 3.172, TOP - 0.028, STONE)
    for j in range(3):
        arched_light(f.at(4.748 + j * 4.064, 0, 0, j), 4.064)
    for j in range(6):
        step = 2.716 if j == 0 else (27.611 - 14.908) / 5
        x = 1.358 if j == 0 else 14.908 + (j - 0.5) * step
        ashlar(f.at(x, 0, 0, 3 + j), step, j in (0, 3), True)
    for z, d in ((BELT - 0.117, 0.303), (13.751, 0.138), (14.389, 0.312)):
        panel(f, 13.811, z, 27.622, 0.236, d, PALE)
    # Glazed entrance behind the projecting ground-floor drum.
    for i in range(7):
        g = f.at((i + 0.5) * 27.611 / 7, 0, 0, 11 + i)
        opening(
            g,
            0.035,
            BELT,
            27.611 / 7,
            0.178 if i in (1, 2, 3) else 1.568,
            2.909,
            3.776 if i in (1, 2, 3) else 3.09,
            True,
            i in (1, 2, 3),
        )
    p = [
        (0, 0.06),
        (0.71, -0.4),
        (5.5, -1.44),
        (9.15, -1.91),
        (12.71, -1.411),
        (18.41, -0.109),
        (19, 0.06),
    ]
    upper = [f.p(x, y, 5.51) for x, y in p]
    lower = [f.p(x, y, 5.174) for x, y in p]
    shell(lower, upper, PALE, f.k)
    cap([upper], LEAD, f.k)
    cap([lower], SHADE, f.k)
    for x, y in p[1:-1]:
        shaft(*f.p(x, y + 0.163, 0.109), 5.094, 0.158, BRONZE, f.k, 12)


def attic(g, width, depth, count, ridge):
    """Raised attic under a slate hipped roof."""
    z = 17.688
    step = width / count
    for j in range(count):
        t = g.at((j + 0.5) * step, 0, 0, j)
        opening(t, 14.535, z, step, 15.246, 1.392, 1.829, False)
        t.b(-step / 2, -0.071, 14.644, 0.083, 0.118, 3.12, LEAD)
    for side in (-1, 1):
        x = width if side == 1 else 0
        g.plate((x, 0, 14.523), (x, 0, z), (x, depth, z), (x, depth, 14.523), STONE)
    g.wall(width / 2, depth, 14.521, width, z - 14.521, STONE)
    g.b(width / 2, depth / 2, z - 0.146, width + 0.374, depth + 0.314, 0.168, PALE)
    h = min(depth / 2, width * 0.412)
    a, b = g.p(h, depth / 2, ridge), g.p(width - h, depth / 2, ridge)
    corners = [
        g.p(x, y, z)
        for x, y in (
            (-0.216, -0.216),
            (width + 0.216, -0.216),
            (width + 0.216, depth + 0.216),
            (-0.216, depth + 0.216),
        )
    ]
    quad(corners[0], corners[1], b, a, 122, g.k)
    quad(corners[2], corners[3], a, b, 122, g.k)
    tri(corners[1], corners[2], b, 122, g.k)
    tri(corners[3], corners[0], a, 122, g.k)
    g.bar((h, depth / 2, ridge), (width - h, depth / 2, ridge), 0.112, LEAD)
    for s in (0, 1):
        for t in (0, 1):
            g.bar(
                (
                    -0.216 if s == 0 else width + 0.216,
                    -0.216 if t == 0 else depth + 0.216,
                    z,
                ),
                (h if s == 0 else width - h, depth / 2, ridge),
                0.103,
                LEAD,
            )


def lantern(f, width, length):
    f.b(0, 0, 15.043, width, length, 1.248, STEEL)
    for s in (-1, 1):
        x = s * width * 0.5
        f.plate(
            (x, -length / 2, 16.238),
            (x, length / 2, 16.238),
            (0, length / 2, 17.602),
            (0, -length / 2, 17.602),
            PANE,
        )
        tri(
            f.p(-width / 2, s * length / 2, 16.229),
            f.p(width / 2, s * length / 2, 16.229),
            f.p(0, s * length / 2, 17.602),
            STEEL,
            f.k,
        )
        for j in range(13):
            y = length * (j / 12 - 0.5)
            f.bar((x, y, 16.281), (0, y, 17.659), 0.085, ALLOY)
        f.b(0.5 * x, 0, 16.921, 0.084, length + 0.086, 0.128, STEEL)
    f.b(0, 0, 17.585, 0.131, length + 0.167, 0.128, ALLOY)


def town_roof():
    f = HALL
    loop = [
        (0, 0),
        (WIDTH, 0),
        (WIDTH, DEPTH),
        (3.172, DEPTH),
        (3.172, 27.611),
        (0, 27.611),
    ]
    cap([[f.p(x, y, 14.583) for x, y in loop]], LEAD, f.k)
    pitch = WIDTH / 23
    attic(f.at(5 * pitch, 0.431, 0, 137), 13 * pitch, 9.307, 13, 19.978)
    back = (WIDTH - 3.172) / 23
    attic(f.at(WIDTH - 5 * back, DEPTH - 0.45, pi, 159), back * 13, 9.163, 13, 19.954)
    attic(f.at(WIDTH - 0.448, 11.406, TURN, 176), 13.611, 9.858, 5, 19.586)
    attic(f.at(1.344, 23.698, -TURN, 192), 10.743, 9.816, 3, 19.543)
    # The exposed eastern hall and the inner roof lights visible from above.
    lantern(f.at(14.312, 17.663), 5.376, 19.803)
    lantern(f.at(48.395, 18.068, TURN), 4.67, 12.551)
    f.b(34.142, 17.559, 14.523, 8.154, 22.083, 2.461, STONE)
    f.b(34.142, 17.559, 16.967, 8.316, 22.438, 0.315, LEAD)
    for x, y in (
        (5.059, 5.148),
        (10.079, 5.148),
        (64.139, 4.577),
        (69.544, 4.577),
        (25.072, 17.752),
        (24.961, 23.678),
        (62.221, 31.791),
    ):
        g = f.at(x, y)
        g.b(0, 0, 14.574, 4.104, 4.713, 1.847, STEEL)
        for k in range(9):
            g.wall(0, -2.372, 14.813 + 0.162 * k, 3.932, 0.066, SLATE)
        g.b(0, 0, 16.405, 4.146, 4.81, 0.177, LEAD)
    for x in (1.149, 60.711):
        for j in range(10):
            f.b(x + j * 1.537, 1.527, 14.578, 0.036, 0.036, 1.206, INK)
        f.b(x + 6.91, 1.527, 15.736, 13.873, 0.054, 0.052, INK)


def town_hall():
    f = HALL
    elevation(f, WIDTH, 23, "Euston")
    elevation(f.at(WIDTH, 0, TURN, 44), DEPTH, 13, "Judd")
    elevation(f.at(WIDTH, DEPTH, pi, 71), WIDTH - 3.172, 23, "south")
    judd_entry(f.at(WIDTH, DEPTH / 2, TURN, 234))
    tonbridge()
    town_roof()


def run():
    hotel()
    town_hall()
