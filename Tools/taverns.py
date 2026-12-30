"""Three small street faces on the original mapped plot boundaries."""

from math import pi
from lettering import letters
from wren import GILT, BRONZE, ASH, bezel
from mesh import pieces
import mott
from bishopsgate import elevations
from wren import block, panel, BRICK, TRIM, IRON, LEAD
from mesh import prism
from bank_forms import Frame


def draw(i, p, h):
    if i == 101717595:
        g = Frame(156.03, -616.37, 1.195, key=i)
        from arcade import rect

        shell = p.difference(rect(g, -3, 0.68, -15, 15))
        prism(shell, 0, 13.61, BRICK, i, LEAD)
        mott.draw(g)
        for f, w in elevations(shell, i):
            if w < 6 or f.y < -614:
                continue
            n = max(1, int(w / 3.36))
            for j in range(n):
                y = (j + 0.5 - n / 2) * w / n
                for z in (1.14, 5.6, 9.81):
                    block(f, 0, y, z, 1.39, 0.127, 2.32, IRON)
                    panel(f, -0.139, y, z + 0.081, 1.248, 2.136, 235)
                    block(f, -0.139, y, z, 0.071, 0.023, 2.32, TRIM)
                    for dz in [0, 1.34, 2.31]:
                        block(f, -0.154, y, z + dz, 1.66, 0.126, 0.095, TRIM)
        return
    house(i, p, h)


def sash(g, w, z, h, ship):
    # Reveal and moulded sash sit at different depths inside the surround.
    block(g, 0.035, 0, z - 0.041, w + 0.224, 0.119, h + 0.17, IRON)
    panel(g, -0.096, 0, z, w, h, 235)
    for j in range(-2, 3):
        block(g, -0.104, j * w / 4, z, 0.035 if j % 2 else 0.06, 0.044, h, TRIM)
    for j in range(5):
        block(g, -0.121, 0, z + h * j / 4, w, 0.044, 0.068 if j % 2 == 0 else 0.029, TRIM)
    for s in (-1, 1):
        block(g, -0.04, s * (w / 2 + 0.114), z - 0.021, 0.162, 0.179, h + 0.104, ASH if ship else BRICK)
    block(g, -0.023, 0, z - 0.145, w + 0.58, 0.323, 0.145, TRIM)
    if ship:
        block(g, -0.02, 0, z + h + 0.069, w + 0.559, 0.22, 0.304, TRIM)
        block(g, -0.1, 0, z + h + 0.126, w + 0.411, 0.182, 0.17, 215)
        block(g, -0.092, 0, z + h + 0.359, w + 0.682, 0.253, 0.082, TRIM)
        for s in (-1, 1):
            g.rail((-0.299, 0, z + h + 0.136), (-0.299, s * w * 0.52, z + h + 0.24), 0.038, TRIM)
        g.disk(-0.309, 0, z + h + 0.205, 0.126, TRIM, 12)
        for s in (-1, 1):
            block(g, -0.09, s * w * 0.476, z - 0.372, 0.154, 0.139, 0.236, ASH)
    else:
        for j in range(-5, 6):
            block(
                g,
                -0.029,
                j * (w + 0.31) / 11,
                z + h + 0.037,
                (w + 0.31) / 11 - 0.012,
                0.127,
                0.271,
                174 if j else ASH,
            )


def casement(f, w, door, paint, ship):
    t = 0.098
    panel(f, -0.094, 0, 0.29, w, 3.36, paint)
    if door:
        for s in (-1, 1):
            y = s * w * 0.215
            block(f, -0.072, y, 0.163, w * 0.424, 0.154, 2.754, paint)
            panel(f, -0.231, y, 0.963, 0.343 * w, 1.776, 231)
            panel(f, -0.23, y, 0.36, 0.336 * w, 0.417, IRON)
            for a in (-1, 1):
                block(f, -0.229, y + a * 0.171 * w, 0.311, 0.029, 0.043, 2.446, BRONZE)
            for z in (0.34, 0.798, 0.939, 2.404, 2.74):
                block(f, -0.244, y, z, 0.353 * w, 0.039, 0.036, GILT)
            block(f, -0.267, s * 0.168, 1.093, 0.034, 0.097, 0.486, GILT)
        block(f, -0.12, 0, 0.1, w, 0.436, 0.14, ASH)
        t = 0.253
    else:
        panel(f, -0.119, 0, 0.873, w - 0.22, 1.899, 231)
        block(f, -0.112, 0, 0.257, w - 0.124, 0.099, 0.576, paint)
        count = max(2, round(w / 0.72))
        for j in range(count):
            y = (j + 0.5 - count / 2) * (w - 0.284) / count
            width = (w - 0.284) / count
            panel(f, -0.222, y, 0.331, width - 0.062, 0.413, IRON)
            panel(f, -0.235, y, 0.394, width - 0.184, 0.289, paint)
            for s in (-1, 1):
                block(f, -0.125, y + width * 0.5 * s, 0.84, 0.039, 0.046, 1.944, paint)
        block(f, -0.081, 0, 0.8, w - 0.024, 0.202, 0.097, BRONZE)
        block(f, -0.109, 0, 2.539, w - 0.153, 0.086, 0.043, BRONZE)
        block(f, -0.134, 0, 0.946, w - 0.211, 0.042, 0.417, 235)
        if w > 1.462:
            letters(f, "ALES" if ship else "PORTER", -0.209, 0, 1.034, 0.87, 0.231, TRIM, serif=True)
        t = 0.172
    for s in (-1, 1):
        y = s * (w / 2 - 0.114)
        block(f, -0.137, y, 0.184, 0.221, 0.158, 3.442, paint)
        for z, h, proj in [
            (0.166, 0.31, 0.242),
            (0.53, 0.09, 0.211),
            (2.691, 0.137, 0.196),
            (3.244, 0.26, 0.272),
        ]:
            block(f, -0.112, y, z, 0.269, proj, h, paint)
            block(f, -0.129, y, z + h, 0.273, proj, 0.031, GILT)
    block(f, -0.094, 0, 2.806, w - 0.193, 0.159, 0.502, 235)
    for z in (2.748, 3.217):
        block(f, -t, 0, z, w, 0.131, 0.084, paint)
    for j in range(6):
        f.rail(
            (-0.27, (j / 6 - 0.5) * (w - 0.241), 2.814),
            (-0.27, ((j + 1) / 6 - 0.5) * (w - 0.241), 3.252),
            0.034,
            BRONZE,
        )
        f.rail(
            (-0.27, (j / 6 - 0.5) * (w - 0.241), 3.252),
            (-0.27, ((j + 1) / 6 - 0.5) * (w - 0.241), 2.814),
            0.034,
            BRONZE,
        )


def hanging(f, ship):
    f.rail((0, 0, 5.8), (-1.82, 0, 5.8), 0.091, IRON)
    f.rail((0, 0, 6.53), (-1.34, 0, 5.8), 0.074, IRON)
    for x in (-1.45, -0.93):
        f.rail((x, 0, 5.81), (x, 0, 5.45), 0.034, BRONZE)
    f.ball(-1.841, 0, 5.801, 0.101, 0.1, 0.1, GILT)
    if ship:
        import carving

        carving.board(f.child(-1.19, 0, pi / 2, 4.91))
    else:
        f.block(-1.194, 0, 4.211, 1.076, 0.13, 1.331, IRON)
        for s in (-1, 1):
            g = f.child(-1.194, 0, s * pi / 2)
            panel(g, -0.08, 0, 4.279, 0.956, 1.205, 223)
            g.disk(-0.101, 0, 4.946, 0.348, 215)
            bezel(g, -0.123, 0, 4.946, 0.361, 0.05, GILT, 24)
            letters(g, "EIA", -0.149, 0, 4.829, 0.477, 0.214, GILT, serif=True)
            letters(g, "1829", -0.109, 0, 4.373, 0.462, 0.121, TRIM)


def house(i, p, h):
    ship = i == 140087010
    paint = 215 if ship else 178
    prism(p, 0, h - 0.24, BRICK, i, LEAD)
    for q in pieces(p.buffer(-0.641)):
        prism(q, h - 0.26, h + 0.18, 221, i, LEAD)
    for k, (g, w) in enumerate(elevations(p, i)):
        visible = k in ((1, 2, 3, 4, 5) if ship else (1, 2, 3))
        front = k == (2 if ship else 3)
        corner = ship and k == 3
        for z, ww, d, m in [
            (h - 0.966, 0.154, 0.239, ASH),
            (h - 0.327, 0.267, 0.237, BRICK),
            (h - 0.041, 0.121, 0.31, TRIM),
            (4.483, 0.159, 0.257, ASH),
        ]:
            block(g, 0.035, 0, z, w + 0.077, d, ww, m)
        if not visible:
            continue
        if w < 1.18:
            block(g, 0.013, 0, 0.14, w, 0.209, 4.151, paint)
            continue
        count = max(1, round(w / 2.61))
        for j in range(count):
            f = g.child(0, (j + 0.5 - count / 2) * w / count)
            casement(f, w / count, corner or (j == count - 1 and count > 1) or (front and j == 0), paint, ship)
        block(g, 0, 0, 3.316, w + 0.071, 0.38, 0.858, paint)
        for z, d, ht, m in [
            (3.259, 0.477, 0.12, paint),
            (3.387, 0.409, 0.041, GILT),
            (4.013, 0.41, 0.043, GILT),
            (4.129, 0.492, 0.172, paint),
            (4.308, 0.381, 0.119, ASH),
        ]:
            block(g, 0.002, 0, z, w + 0.083, d, ht, m)
        if front:
            name = "THE SHIPWRIGHTS ARMS" if ship else "EAST INDIA ARMS"
            letters(g, name, -0.413, 0, 3.501, w - 0.93, 0.44, 217, serif=True)
            hanging(g.child(0, -w * 0.41 if ship else w * 0.42), ship)
        elif w > 3:
            letters(
                g,
                "ALES" if ship else "SHEPHERD NEAME",
                -0.407,
                0,
                3.539,
                min(w * 0.766, 2.441 if ship else 4.606),
                0.351,
                TRIM,
                serif=True,
            )
        if corner:
            import carving

            block(g, -0.052, 0, 3.402, w - 0.134, 0.487, 1.139, 215)
            carving.caryatid(g.child(-0.55, 0, z=3.463))
            block(g, -0.311, 0, 4.491, w + 0.224, 0.51, 0.137, TRIM)
        n = max(1, round(w / (3.296 if ship else 3.24)))
        for j in range(n):
            f = g.child(0, (j + 0.5 - n / 2) * w / n)
            for z, height in [(5.093, 2.355), (8.827, 1.981)]:
                sash(f, min(w / n * 0.51, 1.627), z, height, ship)
        if ship:
            for z in (7.998, 11.39):
                block(g, -0.012, 0, z, w + 0.157, 0.215, 0.138, TRIM)
            for j in range(1, int(w / 0.36)):
                block(g, -0.13, j * 0.36 - w / 2, h - 0.557, 0.162, 0.129, 0.229, TRIM)
        if front:
            for s in (-1, 1):
                y = s * (w * 0.5 - 0.231)
                g.limb((-0.282, y, 4.413), (-0.282, y, h - 0.033), 0.076, 0.076, IRON, 8)
                for z in (5.14, 7.71, 9.84, 11.472):
                    block(g, -0.092, y, z, 0.216, 0.29, 0.06, IRON)
                for z in (2.949, 3.098):
                    g.rail((-0.173, y, z), (-0.71, y, z - 0.09), 0.043, IRON)
                g.lathe(-0.694, y, [(2.512, 0.057), (2.598, 0.184), (2.961, 0.212)], 233, 8)
                g.lathe(-0.694, y, [(2.942, 0.262), (3.123, 0.071)], IRON, 8)
            for s in (-1, 1):
                v = s * (w * 0.326)
                g.block(3.602, v, h - 0.196, 1.334, 0.827, 1.98, BRICK)
                g.block(3.602, v, h + 1.612, 1.552, 0.984, 0.218, ASH)
                for x in [3.209, 3.6, 3.997]:
                    g.lathe(x, v, [(h + 1.81, 0.171), (h + 2.361, 0.137), (h + 2.438, 0.193)], BRICK, 9)
