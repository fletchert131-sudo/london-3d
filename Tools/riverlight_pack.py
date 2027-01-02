"""Replace County Hall and append the other central elevations in the Trinity core.

Run python3 -B Tools/riverlight_pack.py --apply and python3 -B Tools/boroughs.py eastbank
Read only the seven immutable base objects. The caller must have the Trinity commit.
The same routines also run from centre.py for a complete procedural rebuild.
"""

import argparse
import hashlib
import os
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import mesh
import numpy as np
import precinct
import riverlight

ROOT = mesh.root
REF = "51707ab19c4528b6ebd39f41cec5b9258b994111"
FILES = ["city" + suffix + ".bin" for suffix in ("", ".xyz", ".end", ".faces", ".more", ".last", ".tags")]
START = 12666151
OLD = 50094


def source(name):
    return subprocess.check_output(["git", "show", REF + ":Model/" + name], cwd=ROOT)


def new_faces():
    if mesh.buf:
        raise ValueError("Use an empty capture buffer")
    precinct.county()
    print("County Hall", len(mesh.buf) // 48)
    riverlight.details()
    raw = np.frombuffer(mesh.buf, "<f4").reshape(-1, 3, 4)
    p = raw[:, :, :3]
    assert np.isfinite(raw).all()
    good = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-5
    raw = raw[good]
    points = np.ascontiguousarray(raw[:, :, :3]).reshape(-1, 3)
    _, first, indices = np.unique(points.view("V12").ravel(), return_index=True, return_inverse=True)
    m, k, solid = raw[:, :, 3].astype("<u4").T
    assert max(m) <= 255 and max(k) <= 65520 and max(solid) <= 1
    return points[first], indices.astype("<u4").reshape(-1, 3), m | (k << 8) | (solid << 24)


def pack(dest):
    add, ix, flags = new_faces()
    base = source(FILES[0])
    magic, v, n, pad = struct.unpack_from("<4sIII", base)
    assert (magic, v, n, pad) == (b"LND2", 22055905, 25811714, 0)
    nv = v + len(add)
    count = n - OLD + len(flags)
    assert count * 4 < 100 * 1024**2 and count - n < 280000
    print("Position and triangle delta", nv - v, count - n)
    xyz = np.concatenate(
        [
            np.frombuffer(base, "<f4", offset=16).reshape(-1, 3),
            *(np.frombuffer(source(f), "<f4").reshape(-1, 3) for f in FILES[1:3]),
            add,
        ]
    )
    for i in range(3):
        with (dest / FILES[i]).open("wb") as f:
            if not i:
                f.write(struct.pack("<4sIII", magic, nv, count, 0))
            xyz[nv * i // 3 : nv * (i + 1) // 3].tofile(f)
    tags = np.frombuffer(source(FILES[-1]), "<u4")
    ids = np.concatenate([np.frombuffer(source(f), "<u4") for f in FILES[3:6]]).reshape(-1, 3)
    # Guard the cut against a change of order or extent in the Portland stone range.
    old = ids[START : START + OLD]
    assert len(ids) == len(tags) == n and ids.max() < v and (tags[START] >> 8 & 65535) == 2942
    pts = xyz[old]
    assert np.all(pts.min(axis=(0, 1)) > [-2480, -1015, -10]) and np.all(
        pts.max(axis=(0, 1)) < [-2315, -743, 45]
    )
    tags = np.concatenate([tags[:START], tags[START + OLD :], flags])
    faces = np.concatenate([ids[:START], ids[START + OLD :], ix + v]).ravel()
    assert len(faces) == 3 * len(tags) == 3 * count and faces.max() < nv
    tags.tofile(dest / FILES[-1])
    for j in range(3):
        faces[j * count : (j + 1) * count].tofile(dest / FILES[3 + j])
    for f in FILES:
        file = dest / f
        assert file.stat().st_size < 100 * 1024**2
        print(f, hashlib.sha256(file.read_bytes()).hexdigest())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    with TemporaryDirectory(dir=ROOT) as temp:
        d = Path(temp)
        pack(d)
        if args.apply:
            # Reject mixed packs and protect later model edits on a replay.
            def object_id(path):
                return subprocess.check_output(["git", "hash-object", path], cwd=ROOT).strip()

            live = [object_id(ROOT / "Model" / f) for f in FILES]
            old = [
                subprocess.check_output(["git", "rev-parse", REF + ":Model/" + f], cwd=ROOT).strip()
                for f in FILES
            ]
            if live == [object_id(d / f) for f in FILES]:
                raise SystemExit(0)
            if live != old:
                raise SystemExit("Replay only onto an intact Trinity core")
            for file in FILES:
                os.replace(d / file, ROOT / "Model" / file)
