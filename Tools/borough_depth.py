"""Ordinary streets between Borough Road and the Trinity terraces.
Local reference register and limitations in Tests/BoroughDepth.md.
"""

import json
from itertools import pairwise
from math import dist, pi

import mesh
import shapely as sh
from elephant import bays, cap, edges, upright
from fulham import Frame
from merchants import arch, basket, door, front, light, pane
from mesh import poly, prism, shaft, tri

# Local finishes are gated by position and the study keys in Bank.metal.
STOCK, BROWN, RED, BUFF = 167, 168, 169, 170
STONE, TRIM, SHADOW, BRICK, LEAD = 171, 172, 173, 174, 175
WHITE, IRON, BLACK, SLATE, STEEL = 222, 204, 205, 228, 229
SASH, GLASS, SHOP = 235, 207, 231
COLLINSON, SHIP, BOMBERG, POLICE = 76839083, 95125312, 95125313, 100275529
WORKS, CHAPEL, SHED = 76389750, 76394795, 76389756
GALLERY = {
    COLLINSON,
    89719944,
    89719951,
    89720006,
    89719989,
    37725627,
    37725628,
    44593192,
    89720013,
}
BATH = {453382642, 453382643, 453382644, 453382645}
TRINITY = {
    45494164,
    45494165,
    45494166,
    45494161,
    762556690,
    24396755,
    24396758,
    100275533,
    100275559,
    89719937,
    100275655,
}
MILLS = {WORKS, SHED, 76389751, 76389760, 95125310, 100275531, 89726894, 76389763}
DOVER = {76911165, 76911166, 76911167, 76911168, 76911169, 76911170}
ROWS = {
    76839006,
    76839012,
    76839021,
    76839031,
    76839040,
    76839045,
    76839048,
    76839051,
    76839053,
    76839059,
    76839061,
    76839067,
    76839069,
    76839073,
    76839085,
    95125303,
}
ESTATE = {
    89719941,
    89719959,
    89719975,
    89719976,
    89719998,
    89720000,
    89720004,
    89720009,
    89720022,
    37717424,
    89719936,
}
SPECIAL = (
    ESTATE
    | {SHIP, BOMBERG, POLICE, CHAPEL, 99928890, 99928973, 99928889, 99928887, 99928903}
    | MILLS
    | GALLERY
    | BATH
    | TRINITY
    | ROWS
    | DOVER
)


def opening(f, x, z, w, h, trim, glass=SASH, bars=1, detail=True):
    # The glazing sits behind the cill, liner and head. The solid survey
    # wall is the rear stop. Returns carry real shadows round both jambs.
    f.wall(x, -0.046, z, w, h, SLATE)
    # An entire aperture shares one switching key at dusk. Never split a
    # pane when moving the camera or crossing a world-coordinate grid.
    g = f
    if glass == SASH:
        code = round((f.x + x * f.c) * 7) + round((f.y + x * f.s) * 11) + round(z * 31)
        g = f.at(0, 0, index=62700 + code % 257 - f.k)
    g.wall(x, -0.053, z + 0.066, w - 0.132, h - 0.132, glass)
    if detail:
        a, b = x - w * 0.5, x + w * 0.5
        for edge in (a, b):
            f.plate(
                (edge, -0.043, z),
                (edge, -0.156, z),
                (edge, -0.156, z + h),
                (edge, -0.043, z + h),
                trim,
            )
            f.wall(edge, -0.156, z, 0.067, h, trim)
        f.flat(x, -0.1, z + h, w, 0.119, SHADOW)
        f.wall(x, -0.16, z + h - 0.047, w + 0.091, 0.105, trim)
        f.flat(x, -0.124, z, w + 0.16, 0.205, trim)
        f.wall(x, -0.226, z - 0.089, w + 0.16, 0.091, trim)
        f.wall(x, -0.094, z + h * 0.49, w - 0.097, 0.056, trim)
    else:
        f.flat(x, -0.101, z, w + 0.071, 0.166, trim)
        f.wall(x, -0.184, z - 0.071, w + 0.071, 0.077, trim)
    for xx in range(1, bars):
        f.wall(x + w * (xx / bars - 0.5), -0.082, z + 0.035, 0.061, h - 0.081, trim)


def stair(f, x, w, h):
    f.b(x, -0.22, 0.2, w, 0.49, h - 0.12, STEEL)
    for k in range(3):
        f.b(x + (k - 1) * w * 0.314, -0.48, 0.42, 0.285 * w, 0.056, h - 0.65, GLASS)
    for k in range(4):
        f.b(x + (k - 1.5) * w * 0.314, -0.54, 0.21, 0.092, 0.12, h - 0.13, TRIM)
    for k in range(1, round(h / 1.56)):
        f.b(x, -0.533, k * 1.56, w, 0.101, 0.058, WHITE)


def gallery(f, w, z, m):
    # Continuous access decks. Open cuts between the handrails, solid fascia below.
    depth = 1.16
    f.b(0, -depth / 2, z - 0.165, w, depth, 0.19, SHADOW)
    f.b(0, -depth + 0.059, z - 0.119, w + 0.018, 0.148, 0.735, m)
    f.b(0, -depth + 0.053, z + 0.629, w + 0.031, 0.153, 0.052, TRIM)
    for h in (0.77, 1.032):
        f.b(0, -depth + 0.053, z + h, w, 0.053, 0.045, IRON)
    for x in bays(w, max(2, round(w / 1.55))):
        f.wall(x, -depth + 0.018, z + 0.661, 0.055, 0.39, IRON)
    for side in (-1, 1):
        f.b(side * (w * 0.5 - 0.031), -0.565, z, 0.071, 1.122, 1.04, m)


def pub(f, w):
    ink = 205
    cap(f, 0, 0.063, w, 0.202, 0.7, ink)
    for j, x in enumerate(bays(w - 0.44, 3)):
        if j == 1:
            door(f, x, 1.23, ink, -0.193, 2.93)
        else:
            pane(f, x, 0.782, w * 0.277, 2.222, ink, SHOP, 4, 3, -0.132)
            cap(f, x, 0.671, w * 0.302, 0.293, 0.118, 208)
            basket(f, x, 0.871, w * 0.241)
        for k in range(3):
            z = 4.37 + k * 3.542
            opening(f, x, z, 1.48, 2.364 if k < 2 else 1.77, TRIM, SASH, 2)
            if k < 2:
                arch(f, x, z + 2.27, 0.717, 0.157, -0.197, TRIM, SASH, 0.353, 10)
                f.b(x, -0.101, z + 2.523, 0.223, 0.287, 0.279, TRIM)
    for x in (-0.477 * w, -0.164 * w, 0.164 * w, 0.477 * w):
        f.b(x, -0.154, 0.095, 0.371, 0.394, 3.142, ink)
        f.b(x, -0.21, 3.01, 0.48, 0.434, 0.237, 208)
    for z, d, h, m in [
        (3.2, 0.376, 0.76, ink),
        (3.972, 0.45, 0.134, 181),
        (10.771, 0.224, 0.134, STONE),
        (14.365, 0.327, 0.28, TRIM),
    ]:
        cap(f, 0, z, w, d, h, m)
    f.sign("THE SHIP", 0, -0.397, 3.378, w * 0.584, 0.397, 187)
    for x in (-0.267 * w, 0.267 * w):
        light(f, x, 3.239)
    for side in (-1, 1):
        for n in range(20):
            f.b(
                side * (w / 2 - 0.116),
                -0.091,
                4.13 + n * 0.51,
                0.27 + 0.21 * (n % 2),
                0.232,
                0.488,
                TRIM,
            )


def gable(f, w, z, h, m):
    a, b, c = (-w / 2, -0.101, z), (w / 2, -0.101, z), (0, -0.101, z + h)
    tri(f.p(*a), f.p(*b), f.p(*c), m, f.k)
    for x in (a, b):
        f.bar(x, c, 0.188, TRIM)
    cap(f, 0, z - 0.221, w + 0.33, 0.35, 0.235, TRIM)


def chapel(f, w, h):
    # Red-brick former chapel on Borough Road, with paired end pilasters,
    # five round heads, a broken cornice and central pediment.
    for x in bays(w * 0.88, 5):
        opening(f, x, 5.04, 2.04, 3.52, TRIM, SASH, 4)
        arch(f, x, 8.56, 1.026, 0.201, -0.186, TRIM, SASH, 1.0, 18)
        for s in (-1, 1):
            f.b(x + s * 1.123, -0.109, 5, 0.186, 0.241, 3.57, RED)
    for x in bays(w * 0.798, 3):
        if abs(x) < 0.1:
            door(f, x, 2.23, IRON, -0.213, 3.46)
            cap(f, x, 3.64, 3.79, 0.689, 0.367, TRIM)
            for s in (-1, 1):
                shaft(*f.p(x + s * 1.459, -0.444, 0.132), 3.51, 0.189, STONE, f.k)
        else:
            opening(f, x, 0.989, 2.531, 2.62, TRIM, GLASS, 4)
    for z in (0.767, 4.738, 10.46):
        cap(f, 0, z, w, 0.245, 0.198, TRIM)
    for side in (-1, 1):
        for dx in (0.38, 1.03):
            f.b(side * (w / 2 - dx), -0.183, 0.046, 0.443, 0.38, h - 0.207, RED)
    gable(f, w * 0.63, 10.93, 3.06, RED)
    for r, m, d in [
        (1.015, TRIM, -0.124),
        (0.78, SLATE, -0.132),
        (0.636, GLASS, -0.141),
    ]:
        for k in range(20):

            def at(j, r=r, d=d):
                return f.p(
                    r * mesh.cos(j * pi / 10), d, 12.054 + r * mesh.sin(j * pi / 10)
                )

            tri(at(k), at(k + 1), f.p(0, d, 12.054), m, f.k)


def gallery_front(f, w, h, i, levels, mat):
    wide = w > 13
    step = h / levels
    rail = wide and (
        i in ESTATE or i == COLLINSON or (f.s > 0 if i == 44593192 else f.c < 0)
    )
    n = max(1, round((w - 0.6) / (3.17 if wide else 3.76)))
    for k in range(levels):
        z = k * step
        if rail and k:
            gallery(f, w - 0.482, z + 0.104, mat if i == COLLINSON else TRIM)
        for j, x in enumerate(bays(w - 0.66, n)):
            if k == 0 and j == n // 2 and wide:
                door(f, x, 1.295, IRON, -0.166, 2.18)
                f.b(x, -0.445, 2.42, 2.033, 0.9, 0.144, TRIM)
            elif rail and j % 3 == 1:
                opening(f, x, z + 0.193, 1.11, step * 0.779, IRON, GLASS)
            else:
                opening(
                    f,
                    x,
                    z + 0.792,
                    min(1.892, w / n * 0.59),
                    step * 0.545,
                    TRIM,
                    SASH,
                    2,
                    wide and not rail,
                )
    if i == COLLINSON and 3.5 < w < 9 and f.c < -0.77:
        stair(f, 0, min(2.421, w * 0.7), h)
    if wide:
        for x in bays(w, max(1, round(w / 18))):
            f.b(x - 0.4 * w / n, -0.139, 0.147, 0.092, 0.199, h - 0.14, IRON)


def frontage(f, w, h, i, mat, close):
    if w < 1.8:
        return
    if i in ESTATE and f.c > 0 and w > 16:
        gallery_front(f, w, h, i, 5, mat)
        return
    if i == SHIP and 15 < w < 17:
        for k in range(3):
            for x in bays(w - 0.8, 5):
                opening(
                    f,
                    x,
                    4.33 + k * 3.512,
                    1.57,
                    2.292 if k < 2 else 1.706,
                    TRIM,
                    SASH,
                    2,
                )
        cap(f, 0, 0.122, w, 0.216, 0.672, BLACK)
        for j, x in enumerate(bays(w - 0.712, 5)):
            if j == 3:
                door(f, x, 1.47, BLACK, -0.189, 3.05)
            else:
                pane(f, x, 0.829, w * 0.162, 2.31, BLACK, SHOP, 4, 3, -0.141)
            f.b(x - w * 0.091, -0.159, 0.138, 0.257, 0.317, 3.22, BLACK)
        for z, d, h1, m in [
            (3.2, 0.376, 0.76, BLACK),
            (3.972, 0.45, 0.134, 181),
            (10.771, 0.224, 0.134, STONE),
            (14.365, 0.327, 0.28, TRIM),
        ]:
            cap(f, 0, z, w, d, h1, m)
        f.sign("THE SHIP", 0, -0.396, 3.379, 5.934, 0.389, 187)
        for x in bays(w - 0.841, 4):
            light(f, x, 3.224)
        return
    if i == WORKS and w > 26:
        works(f, w, h)
        return
    if i == SHIP and f.y < -1172:
        pub(f, w)
        return
    if i == CHAPEL and f.y > -1220:
        chapel(f, w, h)
        return
    if i in GALLERY:
        gallery_front(
            f, w, h, i, 9 if i == COLLINSON else max(4, round(h / 3.065)), mat
        )
        return
    row = i in ROWS or i in TRINITY
    mill = i in MILLS
    classic = i in (SHIP, POLICE, CHAPEL) or row or i in BATH
    flat = i in BATH
    police = i == POLICE and w > 23 and f.x < -795
    levels = {
        SHIP: 4,
        POLICE: 3,
        BOMBERG: 7,
        WORKS: 5,
        99928890: 13,
        SHED: 1,
        CHAPEL: 3,
    }.get(i) or (
        2
        if i in ROWS and h > 5
        else 1
        if i in ROWS
        else 5
        if flat
        else max(1, round(h / (3.97 if mill else 3.25)))
    )
    pitch = (h - 0.369) / levels
    n = max(
        1,
        round(
            (w - 0.47)
            / (
                3.83
                if mill
                else 2.613
                if flat
                else 3.019
                if row
                else 3.215
                if i == BOMBERG
                else 2.913
            )
        ),
    )
    if police:
        n = 9
    ww = (w - 0.47) / n
    trim = TRIM if classic else IRON if mill else 227 if i == BOMBERG else STONE
    if w > 4:
        cap(
            f,
            0,
            0.08,
            w,
            0.15,
            1.024 if police else 0.383,
            STONE if classic else SHADOW,
        )
        if levels > 1:
            cap(f, 0, pitch - 0.12, w, 0.223, 0.167, TRIM if classic else STEEL)
        if flat or i in DOVER:
            cap(f, 0, h - pitch, w, 0.26, 0.19, STONE)
    if police:
        cap(f, 0, 0.16, w, 0.159, 1.53, STONE)
        cap(f, 0, 9.617, w, 0.37, 0.272, TRIM)
        for s in (-1, 1):
            f.b(w * 0.451 * s, -0.226, 0.07, 0.374, 0.563, 9.556, STONE)
    if i == BOMBERG and w > 15:
        cap(f, 0, pitch - 0.164, w, 0.433, 0.214, IRON)
        for j, x in enumerate(bays(w - 0.47, n)):
            if j == n // 2 or j % 4 == 1:
                continue
            f.plate(
                (x - ww * 0.447, -0.176, pitch - 0.136),
                (x + ww * 0.447, -0.176, pitch - 0.136),
                (x + ww * 0.447, -0.967, pitch - 0.466),
                (x - ww * 0.447, -0.967, pitch - 0.466),
                185 if w > 29 else 223,
            )
            f.wall(x, -0.967, pitch - 0.627, ww * 0.894, 0.163, 185 if w > 29 else 223)
    for j, x in enumerate(bays(w - 0.47, n)):
        entry = w > 5.82 and ((row and not j % 2) or (not row and j == n // 2))
        if mill or i == BOMBERG:
            upright(
                f,
                x - 0.5 * ww,
                0.15,
                0.266 if mill else 0.195,
                0.207,
                h - 0.305,
                STOCK if i == WORKS else mat,
            )
        if row and j % 2 == 0 and j > 0:
            f.b(x - 0.5 * ww, -0.142, 0.135, 0.083, 0.209, h - 0.176, BLACK)
        for k in range(levels):
            z = k * pitch
            if entry and not k:
                door(
                    f,
                    x,
                    min(1.389, ww * 0.625),
                    BLACK if classic else IRON,
                    -0.157,
                    min(2.611, pitch * 0.784),
                )
                if not row and pitch > 2.7:
                    cap(
                        f,
                        x,
                        min(2.76, pitch * 0.808),
                        min(2.421, ww),
                        0.63,
                        0.151,
                        STONE,
                    )
                if police:
                    for s in (-1, 1):
                        f.b(x + s * 0.994, -0.164, 0.174, 0.34, 0.398, 2.804, STONE)
                    cap(f, x, 2.964, 2.689, 0.493, 0.233, TRIM)
                    for s in (-1, 1):
                        light(f, x + s * 1.483, 2.652)
                if row and pitch > 2.82:
                    arch(f, x, 2.356, 0.614, 0.108, -0.188, TRIM, SASH, 0.642, 9)
                continue
            low = 0.244 if classic else 0.177
            z += pitch * low
            height = pitch * (0.536 if classic else 0.628)
            width = ww * (
                0.52 if classic else 0.724 if i == BOMBERG else 0.79 if mill else 0.604
            )
            if police:
                width = ww * 0.66
            shop = not k and i in (BOMBERG, 95125310, 89726894, 99928887)
            shop_trim = trim
            unit = f
            retail = SHOP
            if shop:
                # The shop keys select the existing grouped displays. Separate
                # tenancies with transoms, varied stall risers and darker lobbies.
                shop_id = (j // 2 + round(f.x) + 2 * i) % 7
                unit = f.at(0, 0, index=62960 + shop_id - f.k)
                retail = (SHOP, SHOP, GLASS, 191, SHOP, 207, SHOP)[shop_id]
                z = (0.34, 0.53, 0.23, 0.174, 0.44, 0.215, 0.39)[shop_id]
                width, height = ww * 0.839, pitch - 0.34 - z
                shop_trim = (IRON, 181, 229, IRON, 228, STEEL, IRON)[shop_id]
                cap(f, x, 0.132, width + 0.171, 0.193, z - 0.091, shop_trim)
                cap(f, x, z + height * 0.739, width + 0.089, 0.189, 0.072, shop_trim)
                if j % 2 == 0:
                    upright(
                        f, x - ww * 0.458, 0.139, 0.131, 0.245, pitch - 0.262, shop_trim
                    )
            opening(
                unit,
                x,
                z,
                width,
                height,
                shop_trim,
                retail if shop else GLASS if mill else SASH,
                4 if mill or police else 2 if close else 1,
                close,
            )
            if (flat or i in TRINITY and not k) and k < levels - 1:
                arch(
                    f,
                    x,
                    z + height,
                    width * 0.5,
                    0.101,
                    -0.167,
                    STONE,
                    SASH,
                    0.602,
                    7,
                )
            if close and classic and not flat:
                cap(
                    f,
                    x,
                    z + height + 0.056,
                    width + 0.253,
                    0.187,
                    0.158,
                    STONE if police else mat,
                )
        if i == BOMBERG and n >= 5 and j % 4 == 1:
            f.b(x, -0.267, pitch, ww * 0.858, 0.592, h - pitch - 0.15, STEEL)
            for k in range(1, levels):
                opening(
                    f.at(0, -0.581),
                    x,
                    k * pitch + 0.278,
                    ww * 0.791,
                    pitch * 0.696,
                    227,
                    SASH,
                    3,
                )


def pitch(f, w, d, z, h, m, glass=False):
    # Hipped roofs, damped seams and recessed ridge glazing.
    inset = min(0.37 * d, 0.22 * w)
    ridge = w / 2 - inset
    a = f.p(-ridge, 0, z + h)
    b = f.p(ridge, 0, z + h)
    for s in (-1, 1):
        x = f.p(-w / 2, s * d / 2, z)
        y = f.p(w / 2, s * d / 2, z)
        mesh.quad(x, y, b, a, m, f.k)
        tri(
            f.p(s * w / 2, -d / 2, z),
            f.p(s * w / 2, d / 2, z),
            a if s < 0 else b,
            m,
            f.k,
        )
        if glass:
            for u in bays(ridge * 2, max(1, round(ridge / 2.7))):
                f.plate(
                    (u - 0.82, s * d * 0.12, z + 0.76 * h + 0.018),
                    (u + 0.82, s * d * 0.12, z + 0.76 * h + 0.018),
                    (u + 0.82, s * d * 0.391, z + 0.218 * h + 0.018),
                    (u - 0.82, s * d * 0.391, z + 0.218 * h + 0.018),
                    207,
                )
        else:
            for u in bays(ridge * 2, max(1, round(ridge / 4.988))):
                f.bar((u, 0, z + h), (u, s * d / 2, z), 0.063, STEEL)
    f.b(0, 0, z + h - 0.023, ridge * 2 + 0.099, 0.14, 0.114, LEAD)


def flue(f, x, z, m, quality):
    f.b(x, 0, z, 1.236, 0.672, 1.581, m)
    f.b(x, 0, z + 1.482, 1.377, 0.819, 0.187, SHADOW)
    for s in (-1, 1):
        if quality:
            shaft(*f.p(x + 0.333 * s, 0, z + 1.66), 0.537, 0.143, 236, f.k, 7)
            shaft(*f.p(x + 0.333 * s, 0, z + 2.136), 0.102, 0.176, RED, f.k, 7)
        else:
            f.b(x + 0.317 * s, 0, z + 1.65, 0.292, 0.314, 0.514, RED)


def deck(f, z, w, d, height):
    f.b(0, 0, z, w, d, height, STEEL)
    f.b(0, 0, z + height - 0.096, w + 0.153, d + 0.153, 0.161, 227)
    for s in (-1, 1):
        g = f.at(0, s * d / 2, 0 if s < 0 else pi)
        g.wall(0, -0.012, z + 0.114, w - 0.297, height - 0.32, BLACK)
        for j in range(max(1, round(height / 0.193) - 1)):
            g.flat(0, -0.079, z + 0.141 + j * 0.193, w - 0.271, 0.169, 227)
        for x in bays(w, max(1, round(w / 1.86))):
            g.wall(x, -0.15, z + 0.062, 0.083, height - 0.162, 227)
    for s in (-1, 1):
        f.b(s * (w / 2 - 0.091), 0, z + height + 0.07, 0.088, d + 0.057, 0.117, 227)
        f.b(0, s * (d / 2 - 0.091), z + height + 0.068, w, 0.083, 0.117, 227)
    for x in bays(w, max(1, round(w / 3.08))):
        f.b(x, 0, z + height + 0.053, 1.035, 1.071, 0.184, IRON)
        f.flat(x, 0, z + height + 0.241, 0.934, 0.97, BLACK)
        for j in range(5):
            f.flat(x + 0.171 * (j - 2), 0, z + height + 0.251, 0.049, 0.96, STEEL)


def rect(f, w, d):
    return f.outline(
        [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    )


def roof(i, p, h, key, mat, outer, full):
    # Follow the actual rings, retaining courtyards. Low kerbs and darker
    # copings separate adjoining houses even where the map has a long terrace.
    tile = i in ROWS or i in TRINITY
    depth = 0.21 if tile else 0.317 + (i % 4) * 0.084
    inner = p.buffer(-0.262, join_style=2)
    if inner.is_empty:
        return
    for part in mesh.pieces(p.difference(inner)):
        prism(part, h - 0.016, h + depth, mat, key, STONE if tile or i % 3 else STEEL)
    if full:
        for part in mesh.pieces(inner):
            mesh.cap(mesh.plan(part, h + 0.011), 19 if i % 4 else 113, key)
    blocked = []
    if not outer and p.area > 340:
        x, y = p.representative_point().coords[0]
        w = min(11, p.boundary.distance(sh.Point(x, y)) * 1.18)
        if w > 2:
            # Existing horizon service boxes are axis aligned. Wrap rather
            # than repeat them. Keep all additions inside the measured slab.
            g = Frame(x, y, 0, key)
            blocked.append(rect(g, w + 0.38, w * 0.81 + 0.38))
            if inner.covers(blocked[-1]):
                deck(g, h + 0.002, w + 0.099, w * 0.81 + 0.099, 0.899 + 0.45 * (i % 6))
    if full and (i in GALLERY or i in BATH or i in ESTATE or i in DOVER):
        for j, (f, w) in enumerate(edges(p, key)):
            if w < 11 or abs(f.y + 1435) < 0.03:
                continue
            for z in (0.448, 0.912):
                f.b(0, 0.144, h + depth + z, w - 0.15, 0.05, 0.033, IRON)
            for x in bays(w - 0.23, round(w / 2.64)):
                f.b(x, 0.144, h + depth - 0.012, 0.055, 0.044, 0.944, IRON)
    if not full and p.area < 258:
        return
    remaining = 4 if full else 1
    for f, w in sorted(edges(p, key), key=lambda a: -a[1]):
        if w < 5.21 or remaining <= 0:
            break
        sections = max(1, round(w / (12 if tile else 21)))
        for x in bays(w, sections):
            if remaining <= 0:
                break
            b = w / sections - 0.91
            typ = (
                "ridge"
                if tile
                else "light"
                if i in MILLS or i % 5 == 1
                else "plant"
                if i % 3 == 1
                else "attic"
            )
            if typ == "plant":
                b = min(6.15, b * 0.72)
            elif typ == "light":
                b *= 0.89
            elif typ == "attic":
                b *= 0.87
            if b < 3.01:
                continue
            for d in [8.34, 6.4, 4.31, 3.117] if tile else [5.12, 3.81, 2.435]:
                g = f.at(x, d / 2 + (0.665 if tile else 1.154))
                q = rect(g, b + 0.122, d + 0.12)
                if not inner.covers(q) or any(r.intersects(q) for r in blocked):
                    continue
                blocked.append(q)
                remaining -= 1
                if typ == "ridge":
                    rise = d * 0.274
                    pitch(g, b, d, h + 0.02, rise, SLATE if i % 4 else 221)
                    flue(g, -0.28 * b, h + 0.007, mat, full)
                elif typ == "plant":
                    deck(g, h + 0.006, b, d, 1.02 + (i % 6) * 0.248)
                elif typ == "light":
                    g.b(0, 0, h + 0.013, b, d, 0.393, STEEL)
                    pitch(g, b, d, h + 0.379, 0.632, 221, True)
                else:
                    h1 = 1.93 if full else 1.42
                    g.b(0, 0, h + 0.008, b, d, h1, STEEL)
                    for s in [-1, 1]:
                        g.b(
                            s * (b / 2 - 0.147),
                            0,
                            h + 0.091,
                            0.316,
                            d + 0.079,
                            h1 - 0.079,
                            mat,
                        )
                    for j in range(4):
                        g.b(
                            0,
                            d * 0.479,
                            h + 0.41 + j * 0.219,
                            b - 0.635,
                            0.269,
                            0.073,
                            SLATE,
                        )
                    g.b(0, 0, h + h1, b + 0.118, d + 0.108, 0.128, LEAD)
                    n = max(1, round(b / 1.585))
                    for u in bays(b - 0.125, n):
                        g.wall(
                            u,
                            -d / 2 - 0.015,
                            h + 0.213,
                            (b - 0.125) / n - 0.147,
                            h1 - 0.377,
                            GLASS,
                        )
                break


def tiles(area, z, material, key):
    for part in mesh.pieces(area):
        mesh.cap(mesh.plan(part, z), material, key)


def street(data, solids, extra, court):
    from riverside import crown

    # Work from the same carriageway outlines as the baked road surface.
    # Union first to keep the footway out of side roads and intersections.
    key = 61801
    extent = sh.box(-1030, -1429, -682, -1011)
    lanes = sh.union_all([poly(r) for r in data["roads"] if extent.intersects(poly(r))])
    green = sh.union_all([poly(r) for r in data["parks"] if extent.intersects(poly(r))])
    blocked = sh.union_all([p for p in solids if extent.intersects(p)] + [court])
    gardens(extra, blocked, lanes)
    apron = extent.difference(blocked).difference(green)
    asphalt = lanes.buffer(0.218, quad_segs=3).buffer(-0.202, quad_segs=3)

    def line(d):
        return asphalt.buffer(d, quad_segs=3)

    tiles(line(-0.035).difference(line(-0.319)).intersection(apron), 0.055, 113, key)
    paving = line(3.331).difference(asphalt).intersection(apron)
    for part in mesh.pieces(paving):
        prism(part, 0.016, 0.123, 106, key, 105)
    tiles(line(0.193).difference(asphalt).intersection(apron), 0.129, 106, key)
    tiles(line(3.338).difference(line(3.02)).intersection(apron), 0.128, 111, key)
    # Separate the double lines at the signal-controlled crossings and keep
    # paint clear of the iron grilles, even where two approaches converge.
    barriers = []
    restrictions = {108: [], 129: []}
    for k, pts in enumerate(ROUTES):
        path = sh.LineString(pts)

        def pose(t, path=path):
            return front(
                path.interpolate(t - 0.087).coords[0],
                path.interpolate(t + 0.087).coords[0],
                key,
            )

        width = 2.5 if k == 4 else 5.0
        for t in range(3, int(path.length) - 2, 6):
            g = pose(t)
            if (
                k != 4
                and (k > 3 or min(t, path.length - t) > 18)
                and asphalt.contains(rect(g, 2.1, 0.21))
            ):
                g.flat(0, 0, 0.066, 1.962, 0.099, 107)
            for s in (-1, 1):
                p = g.at(0, s * (width - 0.435))
                if not asphalt.contains(rect(p, 5.96, 0.389)) or asphalt.covers(
                    sh.Point(g.p(0, s * (width + 0.61), 0)[:2])
                ):
                    continue
                for l in (0, 0.183):
                    restrictions[129 if k in (0, 1) else 108].append(
                        rect(p.at(0, -s * l), 5.89, 0.091)
                    )
                if t % 24 == 3:
                    barriers.append(rect(p, 0.723, 0.457))
                    p.flat(0, 0, 0.081, 0.637, 0.388, 110)
                    for x in range(-4, 5):
                        p.flat(0.063 * x, 0, 0.087, 0.041, 0.315, 113)
        for t in range(17, int(path.length) - 1, 33):
            u = pose(t)
            for s in (-1, 1):
                g = u.at(0, s * (width + 1.211))
                if not paving.covers(rect(g, 0.917, 1.32)):
                    continue
                shaft(g.x, g.y, 0.119, 6.49, 0.083, 204, key, 7)
                shaft(g.x, g.y, 0.12, 0.953, 0.141, 228, key, 8)
                g.bar((0, 0, 6.542), (0, -s * 0.99, 6.959), 0.094, 204)
                g.b(0, -s * 1.166, 6.873, 0.382, 0.884, 0.142, 228)
                g.flat(0, -s * 1.17, 6.867, 0.312, 0.685, 233)
        if k >= 4:
            continue
        # Causeway and Borough Road approach the crossroads. The others depart.
        t = path.length - 13.158 if k in (0, 2) else 13.158
        f = pose(t)
        barriers.append(rect(f, 6.54, 11.22))
        for s in (-1, 1):
            for x in (-1.917, 1.917):
                for a in range(11):
                    f.flat(x, (a + 0.5) * s * 0.422, 0.078, 0.132, 0.127, 107)
            f.flat(-s * 2.973, s * 2.481, 0.075, 0.214, 4.742, 107)
            g = f.at(-s * 2.17, s * 5.823, 0 if s == 1 else pi)
            if not paving.contains(rect(g, 0.395, 0.6)):
                continue
            shaft(g.x, g.y, 0.115, 3.814, 0.058, 228, key, 8)
            g.b(0, 0, 2.416, 0.227, 0.467, 1.134, BLACK)
            for j, m in enumerate((126, 127, 125)):
                g.b(-0.13, 0, 2.504 + j * 0.356, 0.079, 0.2, 0.203, m)
                g.b(-0.204, 0, 2.729 + j * 0.356, 0.236, 0.228, 0.032, IRON)
            pad = f.at(0, s * 5.873)
            if paving.covers(rect(pad, 3.698, 1.237)):
                pad.flat(0, 0, 0.132, 3.698, 1.237, 109)
    limits = lanes.buffer(-0.012).difference(sh.union_all(barriers))
    for m in (129, 108):
        permitted = sh.union_all(restrictions[m]).intersection(limits)
        tiles(permitted, 0.069, m, key)
        limits = limits.difference(permitted.buffer(0.011))
    courts = sh.union_all([sh.Polygon(r) for r in extra["courts"]])
    walks = sh.union_all([sh.LineString(r) for r in extra["walks"]])
    # Narrow back gardens on Scovell Estate. Use the same attached rows as
    # the gabled roofs, with gaps for doors, service paths and other plots.
    gardens_strip = []
    for i, r, h, b in data["buildings"]:
        if i not in ROWS or h < 5.1:
            continue
        p = poly(r)
        for f, w in edges(p, key):
            if w < 9 or f.s > -0.25:
                continue
            bed = rect(f.at(0, -2.421), w - 0.87, 3.477)
            gardens_strip.append(bed)
    gaps = (
        sh.union_all(gardens_strip)
        .difference(blocked.buffer(0.64))
        .difference(line(2.235))
    )
    tiles(gaps, 0.072, 2, key)
    for patch in mesh.pieces(gaps):
        for g, w in edges(patch, key):
            if w > 3.19:
                g.b(0, 0, 0.076, w, 0.09, 0.8, 208)
                g.b(0, 0, 0.88, w, 0.125, 0.091, 181)
    # Keep the existing plane trees. Only fill mapped gaps and keep trunks
    # and planted pits clear of the physical buildings and carriageways.
    old = [sh.Point(q) for q in data["trees"] if extent.buffer(10).covers(sh.Point(q))]
    for j, (x, y) in enumerate(extra["trees"]):
        q = sh.Point(x, y)
        if (
            not extent.contains(q)
            or lanes.distance(q) < 1.35
            or blocked.distance(q) < 3.478
        ):
            continue
        if (
            min(q.distance(o) for o in old) < 5.15
            or walks.distance(q) < 1.45
            or courts.distance(q) < 1.92
        ):
            continue
        old.append(q)
        h = 6.39 + j % 7 * 0.615
        crown(x, y, 0.044, h, h * 0.303, 62400 + j, small=True)
        if paving.covers(q.buffer(0.85)):
            Frame(x, y, 0, key).flat(0, 0, 0.139, 1.14, 1.14, 113)
    # Add small crowns on the estate and perimeter planting beds. Keep both
    # trees and guards off the street and separate from the mapped stems.
    for j, q in enumerate(sh.get_parts(gaps)):
        if q.area < 19:
            continue
        a = q.representative_point()
        if min(a.distance(o) for o in old) < 4.38 or blocked.distance(a) < 2.13:
            continue
        crown(a.x, a.y, 0.052, 4.512 + (j % 5) * 0.33, 1.87, 62036 + j, small=True)
        old.append(a)
    print("Trees in street study including existing trees", len(old))


# OSM centrelines simplified to the same scale as Model/horizon.json.
ROUTES = [
    [
        (-1021.83, -1423.66),
        (-1003.99, -1396.97),
        (-978.36, -1357.52),
        (-940.09, -1301.95),
        (-897.73, -1243.96),
        (-876.89, -1218.65),
        (-864.17, -1205.95),
    ],
    [
        (-864.17, -1205.95),
        (-828.72, -1173.39),
        (-769.29, -1118.25),
        (-734.55, -1088.0),
        (-675.61, -1040.41),
    ],
    [
        (-1021.47, -1207.72),
        (-986, -1202.57),
        (-962.77, -1199.04),
        (-914.9, -1193.82),
        (-892.49, -1192.15),
        (-880.16, -1193.63),
        (-873.94, -1197.52),
        (-864.17, -1205.95),
    ],
    [
        (-864.17, -1205.95),
        (-846.64, -1221.6),
        (-798.46, -1264.7),
        (-733.93, -1338.61),
        (-725.99, -1350.01),
        (-720.05, -1361.23),
        (-709.78, -1390.12),
        (-703.0, -1398.55),
    ],
    [
        (-978.66, -1007.98),
        (-943.41, -1030.21),
        (-900.34, -1051.75),
        (-822.27, -1087.83),
        (-799.96, -1099.44),
        (-769.29, -1118.25),
    ],
]


def plots(data):
    from district import data as outer
    from district import envelope

    for i, r, h, brick in data["buildings"]:
        if i in SPECIAL or (
            -1049 < r[0][0][0] < -253 and -1436 < r[0][0][1] < -877 and 4.4 < h < 39
        ):
            p = poly(r)
            if i in SPECIAL or p.area > 136:
                yield i, p, h, brick, False
    for rec in outer()["buildings"]:
        i, r = rec[:2]
        if i in GALLERY | BATH | TRINITY | ESTATE:
            h, m, _, ridge, terrace, _ = envelope(rec)
            assert ridge is None and terrace is None
            yield i, poly(r), h, m == 30, True


def finish(i, brick):
    if i in ESTATE:
        return (BUFF, BROWN, BRICK, STOCK, SHADOW)[i % 5]
    if i in BATH:
        return BUFF
    if i in GALLERY or i in (SHIP, POLICE):
        return STOCK if i != 89719944 else BROWN
    if i in (CHAPEL, BOMBERG) or i in DOVER:
        return RED
    if i in MILLS:
        return (
            STOCK if i in (WORKS, 76389760, 76389763) else (BROWN, BRICK, SHADOW)[i % 3]
        )
    if i in TRINITY:
        return BROWN if i % 3 else STOCK
    if i in ROWS:
        return (RED, BRICK, BROWN)[i % 3]
    return (
        (BRICK, STOCK, BROWN)[i % 3]
        if brick
        else (STONE, SHADOW, BUFF, STOCK, STEEL)[i % 5]
    )


def run():
    data = json.loads((mesh.root / "Model/horizon.json").read_text())
    extra = json.loads((mesh.root / "Model/borough-depth.json").read_text())
    # Sessions House has a dedicated section, including paving and drives.
    # Protect both the multipolygon and its existing front apron.
    import sessions

    court = sh.Polygon(extra["court"][0]).union(
        sessions.F.outline(sessions.EDGE + sessions.APRON).buffer(0)
    )
    rows = list(plots(data))
    solids = [
        poly(r).buffer(0)
        for _, r, _, _ in data["buildings"]
        if -1150 < r[0][0][0] < -210 and -1450 < r[0][0][1] < -800
    ]
    solids.extend(p for i, p, h, b, outer in rows if outer)
    street(data, solids, extra, court)
    print("With street", len(mesh.buf) // 48)
    tree = sh.STRtree(solids)
    streets = sh.STRtree([poly(path) for path in data["roads"]])
    import trinity
    road, neighbours = trinity.context(data)
    full_count = 0
    for index, (i, p, h, brick, outer) in enumerate(rows):
        key = 62100 + index
        assert key < 63000 and p.is_valid
        x, y = p.centroid.coords[0]
        full = i in SPECIAL or (-1008 < x < -716 and -1398 < y < -1017 and h >= 6)
        full_count += full
        if i in trinity.PLOTS:
            assert not full
            trinity.building(i, p, h, key, road, neighbours)
            continue
        mat = finish(i, brick)
        roof(i, p, h, key, mat, outer, full)
        for f, w in edges(p, key):
            if w < 0.079 or (abs(f.y + 1435) < 0.006 and abs(f.s) < 0.002):
                continue
            # The coarse survey overlaps some side roads at corners. Keep the
            # original wall wherever a new projecting bay could reach a lane.
            projection = 1.34 if i in GALLERY | ESTATE else 0.986 if full else 0.241
            if len(
                streets.query(
                    rect(f.at(0, -projection / 2), w + 0.216, projection + 0.031),
                    predicate="intersects",
                )
            ):
                continue
            if full:
                f.wall(0, -0.032, 0.006, w, h, mat)
                for s in (-1, 1):
                    f.plate(
                        (w * s / 2, 0, 0),
                        (w * s / 2 - s * 0.009, -0.033, 0),
                        (w * s / 2 - s * 0.009, -0.033, h),
                        (w * s / 2, 0, h),
                        mat,
                    )
            if w < 1.76:
                continue
            # Do not build balconies inside the next house.
            if not full and len(
                tree.query(sh.Point(f.p(0, -0.354, 0)[:2]), predicate="within")
            ):
                continue
            cap(
                f,
                0,
                h - 0.224,
                w,
                0.258 if full else 0.171,
                0.217,
                STONE if i % 4 else LEAD,
            )
            if full:
                frontage(f, w, h, i, mat, i in SPECIAL)
            elif w > 7.1:
                cap(f, 0, 4.369, w, 0.183, 0.189, SHADOW if brick else STEEL)
                if h > 11 and not brick:
                    for u in bays(w, max(1, round(w / 7.3))):
                        upright(f, u, 4.57, 0.367, 0.229, h - 4.81, mat)
                elif h > 8:
                    for u in (-1, 1):
                        upright(
                            f, u * (w / 2 - 0.261), 0.15, 0.233, 0.218, h - 0.239, mat
                        )
    trinity.finish(data, rows, road, neighbours)
    print(
        len(rows),
        "survey parts,",
        full_count,
        "full elevations, total",
        len(mesh.buf) // 48,
    )


def gardens(extra, blocked, roads):
    walks = sh.union_all([sh.LineString(r) for r in extra["walks"]])
    keep = blocked.buffer(0.104).union(roads).union(sh.box(-900, -1500, -780, -1435))
    tiles(walks.buffer(1.16, quad_segs=3).difference(keep), 0.054, 105, 62024)
    tiles(
        walks.buffer(1.29, quad_segs=3)
        .difference(walks.buffer(1.16, quad_segs=3))
        .difference(keep),
        0.058,
        111,
        62024,
    )
    for j, r in enumerate(extra["courts"]):
        p = sh.Polygon(r)
        key = 62025 + j
        f, w = max(edges(p, key), key=lambda u: u[1])
        d = p.area / w
        g = f.at(0, d / 2)
        tiles(p, 0.068, 112, key)
        for t in (-1, 1):
            g.flat(0, t * (d / 2 - 0.962), 0.081, w - 2, 0.099, 107)
            g.flat(t * (w / 2 - 1), 0, 0.081, 0.093, d - 1.928, 107)
            for s in (-1, 1):
                g.flat((w / 2 - 3.54) * t, s * 3.843, 0.082, 5.04, 0.092, 107)
                g.b(t * (w / 2 - 0.97), s * 1.512, 0.064, 0.118, 0.109, 2.037, WHITE)
            g.b(t * (w / 2 - 0.97), 0, 2.098, 0.118, 3.125, 0.118, WHITE)
            g.flat(t * (w / 2 - 6.04), 0, 0.082, 0.093, 7.713, 107)
        g.flat(0, 0, 0.084, 0.094, d - 1.89, 107)
        mesh.shell(
            mesh.ring(*g.p(0, 0, 0.085), 2.973, 28),
            mesh.ring(*g.p(0, 0, 0.085), 3.077, 28),
            107,
            key,
        )
        for a, b in pairwise(r):
            if (
                j
                and sh.Polygon(extra["courts"][0]).boundary.distance(
                    sh.LineString([a, b]).centroid
                )
                < 0.35
            ):
                continue
            u = front(a, b, key)
            width = dist(a, b)
            for x in bays(width, round(width / 2.46)):
                u.b(x, 0, 0.07, 0.074, 0.082, 3.164, 204)
            for z in (0.157, 1.07, 2.184, 3.172):
                u.b(0, 0, z, width, 0.055, 0.051, 204)
    # Construction recorded at King's Place. Keep the brick station outside.
    site = sh.Polygon(extra["site"])
    base = site.difference(blocked).difference(roads)
    tiles(base, 0.147, 113, 62027)
    for index, (a, b) in enumerate(pairwise(extra["site"])):
        if index > 4:
            break
        f = front(a, b, 62027)
        w = dist(a, b)
        f.b(0, 0, 0.104, w, 0.152, 2.342, 228)
        for x in bays(w, max(1, round(w / 2.324))):
            f.b(x, 0, 0.119, 0.072, 0.193, 2.342, 229)
        f.b(0, 0, 2.421, w, 0.211, 0.092, 208)
        f.b(0, 0, 0.123, w, 0.206, 0.122, 208)
    f = front(extra["site"][1], extra["site"][2], 62027)
    for n in range(8):
        g = f.at((n % 4 - 1.5) * 12.863, -6.128 - 12.614 * (n // 4))
        if not base.covers(rect(g, 12, 9)):
            continue
        g.b(0, 0, 0.13, 11.46, 8.31, 0.28, SHADOW)
        for s in (-1, 1):
            g.b(s * 4.831, 0, 0.39, 0.294, 7.411, 0.649, 173)
            for m in (-1, 1):
                g.b(s * 4.831, m * 3.126, 0.432, 0.578, 0.578, 1.044, 173)
                for k in (-1, 1):
                    g.b(
                        s * 4.831 + k * 0.142, m * 3.126, 1.44, 0.036, 0.036, 0.795, 181
                    )


def works(f, w, h):
    # Brick piers run through the four upper storeys, below a recessed
    # parapet. Deep steel lintels, separate opening lights and yard doors.
    n = round(w / 4.7)
    bay = (w - 0.524) / n
    level = (h - 4.688) / 4
    cap(f, 0, 0.057, w, 0.146, 0.57, BRICK)
    for k in range(5):
        z = 4.14 + k * level
        cap(f, 0, z, w, 0.181, 0.223, SHADOW)
        cap(f, 0, z + 0.215, w, 0.243, 0.113, STONE)
    for j, x in enumerate(bays(w - 0.524, n)):
        for k in range(4):
            opening(f, x, 4.711 + k * level, bay * 0.821, level * 0.748, IRON, GLASS, 5)
            f.wall(
                x, -0.115, 4.711 + k * level + level * 0.578, bay * 0.821, 0.062, STEEL
            )
        if j == n // 2:
            for s in (-1, 1):
                door(f, x + s * 0.784, 1.43, IRON, -0.191, 3.15)
            f.b(x, -0.63, 3.369, bay - 0.169, 1.377, 0.214, SLATE)
        elif j % 4 == 0:
            f.b(x, -0.083, 0.18, bay - 0.573, 0.135, 3.649, 204)
            for l in range(19):
                f.wall(x, -0.169, 0.27 + l * 0.182, bay - 0.633, 0.034, 229)
        else:
            opening(f, x, 0.803, bay * 0.818, 2.896, 204, 191, 5)
        u = x - 0.5 * bay
        if j % 3 == 0:
            shaft(*f.p(u + 0.22, -0.384, 0.104), h - 0.285, 0.069, IRON, f.k, 7)
            for k in range(5):
                f.b(u + 0.22, -0.298, 0.75 + k * 3.336, 0.175, 0.232, 0.089, 204)
        upright(f, u, 0.103, 0.314, 0.309, h - 0.154, BROWN)
        cap(f, u, 0.076, 0.443, 0.341, 0.889, 173)
