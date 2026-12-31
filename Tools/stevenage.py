"""The Bishop's Park terraces opposite Craven Cottage. Local -Y faces the road."""

from math import atan2, cos, dist, pi, sin

from district import data, envelope
from fulham import GROUND, Frame
from mesh import quad, shaft, tri

RED, STOCK, RUSSET, SOOT = 196, 197, 199, 200
WHITE, STONE, IVORY, SHADE = 222, 182, 203, 173
SLATE, TILE, IRON, BLACK, BRASS = 19, 23, 204, 205, 208
LEAF, DEEP = 194, 210

CAMERAS = [
    GROUND.view("Greswell Street", (79, 26.7, 1.82), (92, 39, 4.25), 53),
    GROUND.view("Finlay Street", (122, -50.9, 1.8), (72, -63, 4.25), 45),
    GROUND.view("Bishop's Park houses", (76, -94, 1.87), (91, -79, 4.83), 46),
    GROUND.view("Above Greswell Street", (145, 46, 25), (80, 24, 6), 47),
]


def edge(a, b, key):
    return Frame(*a, atan2(b[1] - a[1], b[0] - a[0]), key), dist(a, b)


def plaque(f, x, y, z, name, dark=False):
    w = 1.69 if len(name) > 13 else 1.52
    paper, ink = (BLACK, WHITE) if dark else (WHITE, BLACK)
    f.b(x, y, z, w, 0.051, 0.224, paper)
    f.sign(name, x, y - 0.037, z + 0.043, w - 0.118, 0.138, ink)


def sash(f, w, z, h, trim, split=False):
    # Pane, sash box, meeting rail and projecting stone hood. The reveal is
    # narrower on the angled cheeks than on the centre and landing lights.
    w -= 0.16
    f.wall(0, -0.018, z, w, h, 202)
    f.wall(0, -0.035, z + 0.062, w - 0.125, h - 0.125, (201, 207, 191, 207)[f.k % 4])
    if f.k % 11 in (1, 4, 6):
        drop = 0.105 * (2 + f.k % 6)
        f.wall(
            0, -0.046, z + h - 0.06 - drop, w - 0.126, drop, STONE if f.k % 2 else SHADE
        )
        f.wall(0, -0.051, z + h - 0.06 - drop, w - 0.126, 0.023, IVORY)
    for s in (-1, 1):
        f.b(s * (w / 2 - 0.037), -0.054, z, 0.077, 0.108, h, trim)
    for t in (0, 0.5, 1):
        f.wall(0, -0.115, z + t * (h - 0.07), w, 0.07, trim)
    if split or f.k % 6 == 1:
        f.wall(
            0,
            -0.119,
            z + 0.055 if split else z + 0.49 * h,
            0.046,
            h - 0.11 if split else 0.48 * h,
            trim,
        )
    f.b(0, -0.091, z - 0.109, w + 0.15, 0.189, 0.111, trim)
    f.b(0, -0.074, z + h, w + 0.12, 0.159, 0.125, trim)
    f.b(0, -0.11, z + h + 0.116, w + 0.193, 0.221, 0.058, trim)


def doorway(f, color, trim, top):
    f.b(0, -0.42, 0.115, 1.51, 0.84, 0.14, SHADE)
    f.b(0, -0.29, 0.246, 1.34, 0.58, 0.13, STONE)
    top = max(3.087, top)
    spring = top - 0.716
    f.wall(0, -0.023, 0.365, 1.366, spring - 0.36, 202)
    f.b(0, -0.065, 0.373, 1.011, 0.09, 1.998, color)
    for s in (-1, 1):
        f.b(s * 0.542, -0.081, 0.376, 0.079, 0.122, 2.04, trim)
        for z, h in ((0.492, 0.55), (1.16, 0.358), (1.637, 0.58)):
            f.wall(s * 0.222, -0.12, z, 0.364, h, 191 if z > 1.6 else 202)
            if z < 1.6:
                f.wall(s * 0.222, -0.134, z + 0.025, 0.318, h - 0.05, color)
    f.b(0.38, -0.152, 1.242, 0.069, 0.069, 0.147, BRASS)
    f.b(0, -0.16, 1.075, 0.32, 0.065, 0.089, BRASS)
    f.wall(0, -0.201, 1.105, 0.255, 0.025, BLACK)
    f.b(0, -0.07, 2.365, 1.164, 0.14, 0.098, trim)
    f.wall(0, -0.048, 2.466, 1.02, 0.31, 201)
    # Pointed hood with a deep, shadowed soffit and impost blocks.
    for s in (-1, 1):
        f.b(s * 0.764, -0.209, 0.247, 0.17, 0.418, spring - 0.24, trim)
        f.b(s * 0.764, -0.237, spring - 0.095, 0.259, 0.493, 0.134, trim)
        for j in range(6):

            def p(i, y, outer, s=s):
                t = i / 6
                return f.p(
                    s * (0.681 + 0.166 * outer) * (1 - t**1.87),
                    y,
                    spring + (0.687 + 0.145 * outer) * t,
                )

            quad(
                p(j, -0.418, 0),
                p(j + 1, -0.418, 0),
                p(j + 1, -0.418, 1),
                p(j, -0.418, 1),
                trim,
                f.k,
            )
            quad(
                p(j, -0.418, 0),
                p(j + 1, -0.418, 0),
                p(j + 1, 0, 0),
                p(j, 0, 0),
                STONE,
                f.k,
            )
            quad(
                p(j, -0.418, 1),
                p(j + 1, -0.418, 1),
                p(j + 1, 0, 1),
                p(j, 0, 1),
                trim,
                f.k,
            )
            tri(f.p(0, -0.022, spring), p(j, -0.022, 0), p(j + 1, -0.022, 0), 202, f.k)
    f.b(0, -0.24, top - 0.08, 0.16, 0.48, 0.24, trim)


def bay(f, e, width, skin, trim, floors):
    mid = width * 0.485
    side = (width - mid) / 2
    half = mid / 2
    y = -1.013
    pts = [(-width / 2, 0), (-half, y), (half, y), (width / 2, 0)]
    for i in range(3):
        a, b = pts[i : i + 2]
        w = dist(a, b)
        facet = f.at(
            (a[0] + b[0]) / 2,
            (a[1] + b[1]) / 2,
            atan2(b[1] - a[1], b[0] - a[0]),
            i * 17,
        )
        facet.wall(0, 0, 0.046, w, e - 0.046, skin)
        for j in range(floors):
            step = (e - 0.22) / floors
            z = 0.214 + j * step
            if j:
                facet.b(0, -0.039, z - 0.196, w + 0.051, 0.112, 0.29, trim)
            sash(
                facet.at(0, 0, index=j * 31),
                w - 0.09,
                z + step * 0.214,
                step * 0.577,
                trim,
                i == 1 and f.k % 4 == 1,
            )
        facet.b(0, -0.062, e - 0.157, w + 0.113, 0.141, 0.15, 180)
    # Close the faceted projection under the cross roof.
    for s in (-1, 1):
        tri(
            f.p(s * half, y, 0.045),
            f.p(s * width / 2, 0, 0.045),
            f.p(s * half, 0, 0.045),
            SHADE,
            f.k,
        )
    f.flat(0, y / 2, 0.045, mid, -y, SHADE)
    rise = width * 0.47
    for s in (-1, 1):
        a = (s * (half + side + 0.082), y - 0.11, e)
        b = (0, y - 0.11, e + rise)
        c = (0, 3.88, e + rise)
        f.plate(a, b, c, (a[0], 3.88, e), SLATE if f.k % 6 else TILE)
        tri(f.p(a[0], 3.88, e), f.p(*c), f.p(0, 3.88, e), skin, f.k)
        tri(f.p(*a), f.p(*b), f.p(0, y - 0.11, e), trim, f.k)
        f.bar(a, b, 0.137, WHITE)
        f.bar((s * 0.41, y - 0.157, e), (0, y - 0.157, e + rise * 0.641), 0.071, IVORY)
        tri(
            f.p(s * half, y, e),
            f.p(a[0], y - 0.11, e),
            f.p(s * width / 2, 0, e),
            180,
            f.k,
        )
    f.bar((0, y - 0.11, e + rise), (0, 3.88, e + rise), 0.125, RUSSET)
    f.b(0, y - 0.067, e - 0.12, width + 0.196, 0.192, 0.152, 180)
    for j in range(-5, 6):
        f.wall(j * width / 11, y - 0.17, e - 0.093, 0.064, 0.072, trim)


def shrub(f, x, y, z, w, d, h):
    # Rounded shoulders and a slightly uneven clipped crown.
    def hoop(r, top):
        return [
            f.p(
                x + r * w * cos(i * pi / 4),
                y + r * d * sin(i * pi / 4),
                z + h * top + 0.044 * sin(i * 17 + f.k),
            )
            for i in range(8)
        ]

    a, b = hoop(0.48, 0.03), hoop(0.53, 0.72)
    for i in range(8):
        quad(a[i - 1], a[i], b[i], b[i - 1], DEEP, f.k)
        tri(b[i - 1], b[i], f.p(x, y, z + h), LEAF, f.k)


def garden(f, w, side, door, depth, hedge):
    # Wall opening aligns with the doorway. Gateposts and paving stop inside the plot.
    y = -depth
    f.flat(0, y * 0.5, 0.143, w, depth, 195 if f.k % 3 else SHADE)
    f.flat(door, y * 0.5, 0.153, 1.08, depth, STONE)
    if depth > 2.2:
        for j in range(1, int((depth - 0.68) / 0.29)):
            for s in (-1, 1):
                x = door + s * 0.425
                t = y + j * 0.29
                f.plate(
                    (x - 0.09, t, 0.161),
                    (x, t - 0.11, 0.161),
                    (x + 0.09, t, 0.161),
                    (x, t + 0.11, 0.161),
                    BLACK,
                )
    masonry = RED if f.k % 5 == 0 else IVORY
    post = door + side * 0.693
    centre = (post + side * w * 0.5) / 2
    span = abs(post - side * w * 0.5)
    h = 0.54 + 0.079 * (f.k % 4)
    f.b(centre, y, 0.031, span, 0.196, h, masonry)
    f.b(centre, y, h + 0.03, span, 0.231, 0.081, WHITE)
    for x in (post, door - side * 0.691):
        f.b(x, y, 0.03, 0.236, 0.251, 1.143, masonry)
        f.b(x, y, 1.17, 0.294, 0.306, 0.099, WHITE)
    if hedge and depth > 2.06:
        for j in range(5):
            shrub(
                f,
                centre + span * (j - 2) / 5,
                y + 0.33,
                0.32,
                span * 0.29,
                0.672,
                0.851 + 0.09 * (f.k % 5),
            )
    elif f.k % 3:
        for j in range(19):
            f.b(centre + span * (j - 9) / 19, y, h + 0.103, 0.026, 0.026, 0.495, BLACK)
        f.b(centre, y, h + 0.523, span, 0.046, 0.043, BLACK)
    if depth > 2.71 and f.k % 5 in (2, 4):
        x = side * (w / 2 - 0.438)
        f.b(x, -1.57, 0.174, 0.519, 0.572, 0.839, 181)
        f.b(x, -1.57, 1.01, 0.571, 0.614, 0.078, 183 if f.k % 2 else BLACK)
        f.b(x, -1.292, 1.069, 0.454, 0.061, 0.072, BLACK)


def roof_detail(f, e, crest, run, rear):
    slope = (crest - e) / run
    if rear and f.k % 5 < 3:
        # The dormer extends back to the intersection with the slate plane.
        y = 1.77
        z = e + y * slope
        top = z + 1.726
        back = (top - e) / slope
        f.b(0, (y + back) / 2, z - 0.09, 3.23, back - y, top - z + 0.09, 204)
        f.b(0, (y + back) / 2 - 0.06, top, 3.411, back - y + 0.18, 0.076, 175)
        for s in (-1, 1):
            sash(f.at(0.741 * s, y), 1.35, z + 0.245, 1.142, IVORY, True)
    elif f.k % 5 != 3:
        for w, d, lift, mat in (
            (1.16, 1.53, 0.068, IRON),
            (0.992, 1.361, 0.084, 191),
            (0.043, 1.36, 0.094, IRON),
        ):

            def p(i, j, w=w, d=d, lift=lift):
                y = 3.61 + d * 0.5 * j
                return (w * i * 0.5, y, e + y * slope + lift)

            f.plate(p(-1, -1), p(1, -1), p(1, 1), p(-1, 1), mat)


def chimney(f, x, y, z):
    # Fit the pots to the stack already emitted by district.terraces.
    for dx in (-0.161, 0.161):
        for dy in (-0.355, 0, 0.355):
            a, b, _ = f.p(x + dx, y + dy, z)
            h = 0.355 + 0.084 * ((x + dy) % 1)
            shaft(a, b, z + 0.743, h, 0.109, RUSSET, f.k, 7)
            shaft(a, b, z + 0.702 + h, 0.087, 0.127, RED, f.k, 7)
            shaft(a, b, z + 0.788 + h, 0.009, 0.084, 202, f.k, 7)


def house(f, w, e, hand, depth, style, floors=2):
    # hand is the side with the bay when looking into the plot.
    lower, upper, trim = {
        "r": (RED, RED, WHITE),
        "s": (RED, IVORY, WHITE),
        "w": (IVORY, IVORY, WHITE),
        "g": (SHADE, SHADE, IVORY),
        "b": (RUSSET, RED, IVORY),
        "c": (198, IVORY, WHITE),
    }[style]
    mid = 0.21 + (e - 0.21) / floors
    f.wall(0, -0.033, 0.013, w, mid - 0.013, lower)
    f.wall(0, -0.033, mid, w, e - mid, upper)
    f.b(0, -0.071, mid - 0.113, w, 0.124, 0.138, trim)
    f.b(0, -0.102, e - 0.184, w, 0.232, 0.19, 180 if style in "sr" else trim)
    f.b(0, -0.221, e - 0.085, w, 0.086, 0.092, BLACK)
    f.b(-hand * (w / 2 - 0.092), -0.105, 0.061, 0.081, 0.083, e - 0.106, IRON)
    x = hand * w * 0.18
    door = -hand * w * 0.29
    f.b(x, -0.142, 0.131, w * 0.583, 0.28, 0.339, lower)
    bay(f.at(x, -0.045), e, w * 0.553, lower, trim, floors)
    doorway(
        f.at(door, -0.05), (183, 185, 184, BLACK, 180, 188)[f.k % 6], trim, mid - 0.341
    )
    for j in range(1, floors):
        h = mid - 0.21
        sash(
            f.at(door, -0.061, index=j * 311),
            1.396,
            0.218 + h * (j + 0.23),
            h * 0.556,
            trim,
        )
    garden(f, w, hand, door, depth, f.k % 5 in (0, 1))


def flank(f, length, e, crest, front, sign):
    # Yellow stock return with red quoins, string courses and a stepped verge.
    f.wall(length / 2, -0.031, 0.028, length, e - 0.028, STOCK)
    top = (length / 2, -0.031, crest)
    tri(f.p(0, -0.031, e), f.p(length, -0.031, e), f.p(*top), STOCK, f.k)
    for x in (0, length):
        s = 1 if x == 0 else -1
        f.bar((x, -0.063, e), top, 0.162, RED)
        for j in range(int(e / 0.345)):
            f.wall(x + s * 0.139, -0.052, 0.35 * j, 0.271, 0.181, RED)
    for h in (e * 0.512, e - 0.287):
        f.wall(length / 2, -0.056, h, length, 0.197, RED)
    for j in range(2):
        sash(
            f.at(length * 0.5 + front * 3.53, -0.056, index=j * 125),
            1.019,
            0.911 + e * j / 2,
            1.526,
            IVORY,
        )
    if sign:
        plaque(
            f,
            length / 2 - front * (length / 2 - 1.637),
            -0.103,
            3.106,
            "STEVENAGE ROAD",
            True,
        )


def row(rec, street, north, yards, palette):
    e, _, _, _, (b, c, d, a, _, crest), _ = envelope(rec)
    uid = rec[0] - 643505000
    front, length = edge(*((b, c) if north else (d, a)), 57100 + uid * 23)
    back, _ = edge(*((d, a) if north else (b, c)), 57100 + uid * 23 + 112)
    side, width = edge(a, b, 57100 + uid * 23)
    count = round(length / 5.9)
    w = length / count
    # On the two low Harbord surveys the main roof starts within the upper
    # storey. Carry a shallower apron down to the paired bays from that ridge.
    height = max(e, 6.19)
    if height > e:
        front.plate(
            (0, -0.198, height),
            (length, -0.198, height),
            (length, width / 2, crest + 0.066),
            (0, width / 2, crest + 0.066),
            SLATE,
        )
        for t in (0, length):
            tri(
                front.p(t, -0.198, height),
                front.p(t, width / 2, crest + 0.066),
                front.p(t, 0, e),
                STOCK,
                front.k,
            )
        front.plate(
            (0, -0.198, height),
            (length, -0.198, height),
            (length, 0, height),
            (0, 0, height),
            180,
        )
    for j in range(count):
        pos = j if north else count - 1 - j
        x = (j + 0.5) * w
        f = front.at(x, 0, index=pos * 149)
        r = back.at(length - x, 0, index=pos * 53)
        depth = yards[0] + (yards[1] - yards[0]) * pos / count
        house(
            f,
            w,
            height,
            (-1 if north else 1) * (-1) ** pos,
            depth,
            palette[pos % len(palette)],
        )
        if pos == 0:
            plaque(
                f,
                -w * 0.18 if north else w * 0.18,
                -1.159,
                0.15 + (height - 0.21) / 2,
                street,
                True,
            )
        for side_frame, is_rear, z in ((f, False, height), (r, True, e)):
            roof_detail(side_frame, z, crest, width / 2, is_rear)
        if pos % 2:
            # Existing stacks are numbered west to east on both street sides.
            actual = front.at(w * (pos + 1 if north else count - pos - 1), 0, index=pos)
            if pos + 1 < count:
                chimney(actual, 0, width / 2, crest)
        if pos % 2 == 0:
            x = w * (pos if north else count - pos)
            front.bar(
                (x, -0.077, height + 0.046), (x, width / 2, crest + 0.083), 0.152, RED
            )
            front.bar(
                (x, width / 2, crest + 0.083), (x, width, e + 0.053), 0.152, STOCK
            )
    front.bar(
        (0, width / 2, crest + 0.079), (length, width / 2, crest + 0.079), 0.151, RUSSET
    )
    flank(side, width, e, crest, -1 if north else 1, uid != 86)
    if uid != 86:
        # Low return continues around the corner to screen the first bay.
        start = front.at(0 if north else length, 0)
        hand = -1 if north else 1
        depth = yards[0]
        start.b(hand * 1.22, -depth, 0.013, 2.51, 0.219, 0.604, STONE)
        start.b(hand * 1.22, -depth, 0.606, 2.53, 0.239, 0.081, IVORY)
        start.b(hand * 2.40, 2.36 - depth / 2, 0.034, 0.187, depth + 4.72, 0.811, STOCK)
        for i in range(8):
            shrub(
                start,
                hand * 2.11,
                -depth + 0.47 + i * 1.035,
                0.371,
                0.876,
                1.65,
                1.324 + 0.219 * sin(i),
            )
        for i in range(3):
            shrub(
                start,
                hand * (0.241 + 0.63 * i),
                -depth + 0.412,
                0.329,
                1.09,
                0.755,
                1.151,
            )
        if uid == 84:
            plaque(start, -1.19, -depth - 0.146, 0.222, street)


def villas(rec):
    # Stevenage Road, the four semi-detached pairs up to Finlay Street.
    a, b, *_ = rec[1][0]
    ident = rec[0] - 643505000
    f, length = edge(a, b, 57190 + ident * 63)
    e, _, _, ridge, _, _ = envelope(rec)
    if ridge:
        # The existing roof runs perpendicular to the road.
        top = (length / 2, -0.036, e + ridge[-1])
        tri(f.p(0, -0.036, e), f.p(length, -0.036, e), f.p(*top), RED, f.k)
        for x in (0, length):
            f.bar((x, -0.102, e), top, 0.158, IVORY)
    else:
        # Hipped slate cap on the flat measured shells.
        w = length / 2
        l, r = (w - 2.2, 4.74, e + 1.446), (w + 2.2, 4.74, e + 1.446)
        f.plate((0, -0.128, e), (length, -0.128, e), r, l, SLATE)
        f.plate((0, 9.61, e), (length, 9.61, e), r, l, SLATE)
        f.bar(l, r, 0.151, RED)
        for x, peak in ((0, l), (length, r)):
            tri(f.p(x, -0.128, e), f.p(x, 9.61, e), f.p(*peak), SLATE, f.k)
            f.bar((x, -0.128, e), peak, 0.112, RED)
        for x in (1.44, length - 1.44):
            f.b(x, 4.63, e, 0.737, 1.178, 2.048, RED)
            f.b(x, 4.63, e + 1.97, 0.816, 1.31, 0.197, STONE)
            chimney(f, x, 4.63, e + 1.41)
    for j in (0, 1):
        g = f.at(length * (0.25 + 0.5 * j), 0, index=139 * j)
        s = 1 if j else -1
        house(
            g,
            length / 2,
            e,
            s,
            5.81,
            ("sr", "rr", "ss", "rb")[ident - 98][j],
            3 if e > 8 else 2,
        )
        g.b(s * (length / 4 - 0.216), -0.075, 0.051, 0.42, 0.193, e - 0.11, RED)
    # Side passages reveal the full party returns from the Stevenage approach.
    ring = rec[1][0]
    for i in (1, -1):
        if i == -1 and ident == 98:
            continue
        wall, span = edge(ring[i], ring[i + 1], f.k + 713 + i)
        wall.wall(span / 2, -0.045, 0.012, span, e - 0.012, STOCK)
        for h in (e - 0.246, e * 0.511):
            wall.wall(span / 2, -0.063, h, span, 0.121, RED)
        for j in range(3 if e > 8 else 2):
            for x in (span * 0.356, span * 0.762):
                sash(
                    wall.at(x, -0.067, index=23 * j + int(x)),
                    1.064,
                    0.931 + 3.01 * j,
                    1.492,
                    IVORY,
                )
    for j in (0, 1):
        x = 0.073 if j == 0 else length - 0.073
        f.b(x, -2.91, 0.021, 0.145, 5.82, 0.737, STOCK)
        f.b(x, -2.91, 0.741, 0.182, 5.82, 0.078, IVORY)
        for i in range(5):
            shrub(
                f,
                x + (0.22 if j == 0 else -0.22),
                -5.19 + i * 0.991,
                0.386,
                0.588,
                1.238,
                0.853 + 0.17 * sin(i),
            )
    if ident == 98:
        wall, span = edge(rec[1][0][3], a, 58618)
        wall.wall(span / 2, -0.032, 0.04, span, e - 0.04, STOCK)
        for j in range(3):
            for x in (2.43, 5.16, 8.74):
                sash(
                    wall.at(x, -0.069, index=31 * j + int(x * 11)),
                    1.38,
                    0.937 + 2.899 * j,
                    1.492,
                    WHITE,
                )
        plaque(wall, span - 1.5, -0.094, 3.067, "FINLAY STREET")


def garden_wall():
    # The image from turnstile 15 looks along this wall and the round light
    # in its gable. Keep the driveway opening between the two terrace ends.
    a, b = GROUND.p(75.08, 3.73, 0)[:2], GROUND.p(79.19, -38.17, 0)[:2]
    f, w = edge(a, b, 59379)
    for x1, x2 in ((0, 29.55), (32.71, w)):
        x = (x1 + x2) / 2
        f.b(x, 0, 0, x2 - x1, 0.337, 2.078, STOCK)
        f.b(x, 0, 2.069, x2 - x1, 0.404, 0.139, SOOT)
        for j in range(round((x2 - x1) / 1.39)):
            shrub(
                f,
                x1 + 0.738 + j * 1.39,
                0.81,
                1.43,
                2.41,
                1.92,
                1.87 + 0.81 * sin(j * 13.64),
            )
    f.b(31.13, 0.099, 0.043, 3.18, 0.15, 1.935, IVORY)
    for j in range(20):
        f.wall(29.631 + j * 0.157, -0.006, 0.066, 0.013, 1.894, SHADE)
    f = f.at(17.25, -0.248)
    f.b(0, 3.088, 0, 9.29, 6.176, 3.592, STOCK)
    f.wall(0, -0.019, 3.01, 9.29, 0.139, RED)
    for s in (-1, 1):
        for y in (0, 6.176):
            tri(
                f.p(0, y, 3.591), f.p(0, y, 5.666), f.p(s * 4.644, y, 3.591), STOCK, f.k
            )
        f.plate(
            (s * 4.69, -0.108, 3.576),
            (0, -0.108, 5.68),
            (0, 6.19, 5.68),
            (s * 4.69, 6.19, 3.576),
            SLATE,
        )
        f.bar((s * 4.69, -0.108, 3.576), (0, -0.108, 5.68), 0.145, RED)
    for j in range(24):

        def p(i, r, y):
            t = pi * i / 12
            return f.p(r * cos(t), y, 3.515 + r * sin(t))

        quad(
            p(j, 0.578, -0.071),
            p(j + 1, 0.578, -0.071),
            p(j + 1, 0.418, -0.071),
            p(j, 0.418, -0.071),
            RED,
            f.k,
        )
        tri(p(j, 0.423, -0.06), p(j + 1, 0.423, -0.06), f.p(0, -0.06, 3.515), 191, f.k)
    f.b(0, -0.097, 3.097, 0.061, 0.079, 0.836, IVORY)
    f.b(0, -0.095, 3.479, 0.834, 0.079, 0.062, IVORY)


def run():
    rows = {
        82: ("GRESWELL STREET", False, (3.56, 4.69), "rwwssrbrwsgsr"),
        83: ("FINLAY STREET", True, (1.56, 1.71), "rswrbrrsswgrr"),
        84: ("GRESWELL STREET", True, (3.68, 1.52), "swrssrbwwrrgswsrrbbg"),
        85: ("HARBORD STREET", False, (4.15, 2.76), "gwwgsrrwswsrr"),
        86: ("FINLAY STREET", False, (3.21, 3.32), "brsrwswrrrg"),
        88: ("HARBORD STREET", True, (3.51, 3.04), "wwggrswwrrb"),
    }
    records = {
        i[0] - 643505000: i
        for i in data()["buildings"]
        if 643505082 <= i[0] <= 643505101
    }
    for uid, settings in rows.items():
        row(records[uid], *settings)
    for uid in (98, 99, 100, 101):
        villas(records[uid])
    garden_wall()
    from matchday import fittings

    fittings()
