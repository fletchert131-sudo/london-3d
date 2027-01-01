"""Convert the v1.23 core in a separate output folder, keeping vertex IDs stable.

The numbered slices below are specific to this pack. Refuse any other input.
The model already contains the result. This tool is only for a clean replay.
"""

import argparse
import hashlib
import shutil
import struct
from pathlib import Path

import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path, help="Original Model directory")
parser.add_argument("dest", type=Path, help="New, empty staging directory")
args = parser.parse_args()
d = args.source
dest = args.dest
if not __debug__:
    raise RuntimeError("Checks must be enabled")
for file, digest in {
    "city.bin": "f6ad756334e27018ae229e9d6b499d1fb6f4dbed56a9905b1f41221c5b5a5b94",
    "city.end.bin": "6facb00f6f13eeeca6bd69557a2210d30ea82ae30f449d54d83ec8264bf9c91a",
    "city.faces.bin": "8f9a5f48fedde2c81216bfd089c0e82f83058a0097c8c08f680875c11ad062a2",
    "city.last.bin": "49d51a663b60d1b38163df164f6015a5d9079215d1805975ac3a95525c78b6da",
    "city.more.bin": "1a183988a3fd11e02b26a25425c3eef85c6788f8f4763db051abbb88e3a6b520",
    "city.tags.bin": "d51ab3ac4159be150c24a7fdc055440133f798a48f75ae468c2392e6750d293d",
    "city.xyz.bin": "3674ff303ca3819186aeb024e209a617d4936bd339a038e94e3b8c7c7d274c63",
}.items():
    with (d / file).open("rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != digest:
            raise ValueError("Wrong input pack for " + file)
dest.mkdir(exist_ok=False)
t = np.memmap(d / "city.tags.bin", "<u4", "r")
ii = [np.memmap(d / f"city.{k}.bin", "<u4", "r") for k in ("faces", "more", "last")]
xx = [
    np.memmap(d / f"city{k}.bin", "<f4", "r", offset=16 if not k else 0).reshape(-1, 3)
    for k in ("", ".xyz", ".end")
]


def grouped(arrays, q):
    r = np.empty(q.shape + arrays[0].shape[1:], arrays[0].dtype)
    a = 0
    for b in arrays:
        u = (a <= q) & (q < a + len(b))
        r[u] = b[q[u] - a]
        a += len(b)
    return r


def get(faces):
    return grouped(xx, grouped(ii, 3 * faces[:, None] + np.arange(3)))


def remove():
    assert len(t) == 25812558 and sum(map(len, xx)) == 22055905
    keep = np.ones(len(t), bool)
    # OSM id, start, end of original envelope, extra roof plant, centre, top.
    # Northern piece of Two Fifty One only. Its other half is in district.
    for i, a, b, extra, x, y, z in [
        (511760789, 2955546, 2955571, 0, -1055, -1423, 129),
        (390068292, 2948019, 2948047, 0, -1374, -1171, 89),
        (46250966, 8122918, 8122968, 80, -2243, -687, 112),
        (535308530, 9571267, 9571289, 80, -2168, -607, 110),
        (535308531, 9571369, 9571379, 80, -2131, -629, 110),
        (535308535, 9571561, 9571583, 80, -2153, -661, 110),
        (535308533, 9571459, 9571481, 80, -2182, -693, 80),
        (535308528, 9571165, 9571187, 80, -2202, -606, 55),
        (23485807, 7743358, 7743392, 0, -1824, -1245, 72),
        (477481620, 9531091, 9531140, 80, -2187, -1077, 73),
    ]:
        assert keep[a : b + extra].all()
        assert (t[a:b] >> 8 & 65535 == i % 65521).all()
        assert (t[b : b + extra] >> 8 & 65535 == 2811 + i % 777).all()
        q = get(np.arange(a, b + extra))
        assert (abs(q[:, :, :2] - [x, y]) < 40).all() and z - 1 < q[:, :, 2].max() < z
        keep[a : b + extra] = False
    n = int(keep.sum())
    print("Kept", n, "removed", len(t) - n)
    a = np.concatenate(ii).reshape(-1, 3)[keep].ravel()
    tmp = dest / "new.bin"

    def write(buf, k):
        buf.tofile(tmp)
        assert np.array_equal(np.fromfile(tmp, "<u4"), buf)
        tmp.replace(dest / ("city." + k + ".bin"))

    write(t[keep], "tags")
    for i, k in enumerate(["faces", "more", "last"]):
        write(a[i * n : i * n + n], k)
    shutil.copyfile(d / "city.bin", tmp)
    with tmp.open("r+b") as f:
        f.seek(8)
        assert struct.unpack("<I", f.read(4))[0] == len(t)
        f.seek(8)
        f.write(struct.pack("<I", n))
    tmp.replace(dest / "city.bin")


if __name__ == "__main__":
    remove()
