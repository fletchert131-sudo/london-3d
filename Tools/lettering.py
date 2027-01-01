"""Small engraved and painted capitals. Paths on a six by eight grid."""

from math import hypot
from mesh import quad

glyphs = {
    "A": "083068 1555",
    "B": "08004061634404 4465674808",
    "C": "6150100107185867",
    "D": "08004061674808",
    "E": "60000868 0454",
    "F": "080060 0454",
    "G": "61501001071858676434",
    "H": "0008 6068 0464",
    "I": "1050 3038 1858",
    "J": "1060 5057281706",
    "K": "0008 600468",
    "L": "000868",
    "M": "0800346068",
    "N": "08006860",
    "O": "105061675818070110",
    "P": "08005061635404",
    "Q": "105061675818070110 3568",
    "R": "08005061635404 3468",
    "S": "615010010314546567580817",
    "T": "0060 3038",
    "U": "000718586760",
    "V": "003860",
    "W": "0018345860",
    "X": "0068 6008",
    "Y": "003460 3438",
    "Z": "00600868",
    "0": "105061675818070110",
    "1": "043038 1858",
    "2": "01105061630868",
    "3": "01105061635424 546567581807",
    "4": "5058 500565",
    "5": "600004146465675808",
    "6": "61100107185867655404",
    "7": "006028",
    "8": "105061635414030110 1405071858676554",
    "9": "0718586761501001031464",
    "'": "3012",
    ".": "3435",
    " ": "",
}


def letters(f, name, x, y, z, w, h, material, road=False, weight=0.09, serif=False):
    widths = [0.46 if ch in "I1.'" else 0.57 if ch == " " else 1 for ch in name]
    step = w / (sum(widths) + 0.24 * (len(name) - 1))
    origin = -w * 0.5
    for ch, ww in zip(name, widths):
        strokes = glyphs[ch].split()
        if serif and ch in "BDEFHILMNPRT":
            if ch != "T" and ch != "I":
                strokes += ["0020", "0828"]
            if ch in "HMN":
                strokes += ["4060", "4868"]
            if ch == "T":
                strokes += ["1858"]
        for stroke in strokes:
            path = [
                (origin + step * ww * int(u) / 6, h * (1 - int(v) / 8))
                for u, v in zip(stroke[::2], stroke[1::2])
            ]
            for (a, b), (c, d) in zip(path, path[1:]):
                t = h * weight * 0.5 / max(0.0001, hypot(d - b, c - a))
                dx, dy = (b - d) * t, (c - a) * t

                def pt(l, k):
                    if road:
                        return f.p(x + k, y - l, z)
                    return f.p(x, y - l, z + k)

                quad(
                    pt(a + dx, b + dy),
                    pt(c + dx, d + dy),
                    pt(c - dx, d - dy),
                    pt(a - dx, b - dy),
                    material,
                    f.key,
                )
        origin += step * (ww + 0.24)
