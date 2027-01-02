"""Lower only the former Crossrail Place slab. Keep the fabric vertex numbering intact."""

import os
import struct
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np


def lower(path):
    packed = bytearray(path.read_bytes())
    magic, nv, n, pad = struct.unpack_from("<4sIII", packed)
    if magic != b"LND2" or pad or len(packed) != 16 + 12 * nv + 16 * n:
        raise ValueError("Expected an intact LND2 mesh")
    xyz = np.frombuffer(packed, "<f4", nv * 3, 16).reshape(-1, 3)
    ix = np.frombuffer(packed, "<u4", n * 3, 16 + 12 * nv).reshape(-1, 3)
    ids = np.frombuffer(packed, "<u4", n, 16 + 12 * (nv + n)) >> 8 & 65535
    sel = np.flatnonzero(ids == 47446)
    verts = xyz[ix[sel]]
    sel = sel[
        (verts[:, :, 0].min(1) > 4490)
        & (verts[:, :, 0].max(1) < 4795)
        & (verts[:, :, 1].max(1) < -385)
        & (verts[:, :, 1].min(1) > -472)
    ]
    pt = np.unique(ix[sel])
    pt = pt[xyz[pt, 2] > 0]
    if len(sel) != 37 or len(pt) != 13 or not np.isin(np.where(np.isin(ix, pt).any(axis=1))[0], sel).all():
        raise ValueError("Unexpected station geometry or shared vertices")
    if np.all(xyz[pt, 2] == np.float32(12.15)):
        return
    if not np.all(xyz[pt, 2] == 28):
        raise ValueError("Expected original 28 m envelope")
    xyz[pt, 2] = 12.15
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(packed)
    try:
        os.chmod(tmp.name, path.stat().st_mode & 0o777)
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


if __name__ == "__main__":
    lower(Path(__file__).resolve().parents[1] / "Model/Outer/fabric-00.bin")
