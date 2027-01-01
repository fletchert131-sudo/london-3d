"""Convert the legacy core in a separate output folder, keeping vertex IDs stable.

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
    "city.bin": "2e03fb5e08ac3d551e5fca03e17c74319aa23ed6d865d941be469dc1010b35e8",
    "city.xyz.bin": "3674ff303ca3819186aeb024e209a617d4936bd339a038e94e3b8c7c7d274c63",
    "city.end.bin": "6facb00f6f13eeeca6bd69557a2210d30ea82ae30f449d54d83ec8264bf9c91a",
    "city.faces.bin": "47532a39d2ec23e4ec7e76aa1fbf63c3faf4d4b63d33561a5b832ca16e2643a7",
    "city.more.bin": "35840f73d0425057a901ca3047a79658d18fbc287e40b159b2aa2df6e7c335a0",
    "city.last.bin": "4951d8c33184c1b322c06deaaf988bf7065abba206b09bef67511c2e09289a22",
    "city.tags.bin": "121ed23c6165376972039af450fc4c6c69b4a6686f3015faf59544ea66544fb1",
    "crowns.bin": "2e28b51b137f1305bc5e44c4244feca62869120cbc5bdd55870b367ab9742c8a",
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
    assert len(t) == 25892435
    b = np.where((t & 255) == 69)[0]
    v = get(b)[:, 0, :]
    b = b[(np.abs(v[:, :2] - [128, 320]) < 310).all(1) & (v[:, 2] < 23)]
    ids = np.flatnonzero(np.fromfile(d / "crowns.bin", "<f4").reshape(-1, 4)[:, 3])
    assert np.array_equal(ids, np.unique((t[b] >> 8) & 65535)) and len(b) == 68112
    pub = np.arange(1073177, 1083000)
    assert (
        np.all((t[pub] >> 8 & 65535) == 44345)
        and (np.abs(get(pub) - [367, 265, 8]) < [7, 7, 8.2]).all()
    )
    keep = np.ones(len(t), bool)
    keep[pub] = False
    keep[b] = False
    for a, e, lo, hi in [
        (466056, 467136, [-6, 272, -0.1], [22, 300, 22]),
        (187922, 188784, [369, 197, -0.1], [448, 290, 49]),
    ]:
        pts = get(np.arange(a, e))
        assert (pts >= lo).all() and (pts <= hi).all()
        keep[a:e] = False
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
