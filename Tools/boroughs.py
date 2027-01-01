"""Add independent city meshes. Everything feeds the same ray and collision scene.
Rebuild with python Tools/boroughs.py followed by ./check.sh.
"""

import argparse
import importlib
import json
import struct

import mesh
import numpy as np

model = mesh.root / "Model"
output = model / "Outer"
GROUPS = [
    "fabric",
    "surface",
    "streets",
    "planting",
    "pancras",
    "battersea",
    "canary",
    "fulham",
    "wimbledon",
    "stratford",
    "chelsea",
    "arsenal",
    "dome",
    "greenwich",
    "localities",
    "retailers",
    "bridges",
    "avenues",
    "parkland",
    "brockwell",
    "brixton",
    "kilburn",
    "loftus",
    "oval",
    "lords",
    "marsh",
    "vauxhall",
    "wardian",
    "rooflines",
    "barnes",
    "bricklane",
    "picturehouse",
    "camden",
    "portobello",
    "quayside",
    "electric",
    "stevenage",
    "fulhamstreets",
    "bankquay",
    "eastbank",
    "parkside",
    "stockwell",
    "parkborders",
    "frontyards",
    "casements",
    "stockedge",
    "standard",
    "ranger",
    "corner",
    "dutch",
    "kilnrow",
    "parkrow",
    "prima",
    "pimlico",
    "embassy",
    "ovalvillage",
    "villagegardens",
    "dulwich",
    "bankside",
    "blackfriars",
    "grove",
    "wharf",
    "narrowway",
    "holland",
    "rejoin",
    "streetblocks",
    "kensington",
    "warwick",
    "goodmans",
    "squares",
    "boulevard",
    "lidoside",
    "lordsview",
    "railstation",
    "ecoworld",
    "cubitt",
    "lexham",
    "adam",
    "heightstudy",
    "bailey",
    "sessions",
    "abbots",
    "crossings",
    "arcade",
    "bourse",
    "quaypark",
    "carmelite",
    "school",
    "merchants",
]
BATCH = 1900000


def write(group):
    raw = np.frombuffer(mesh.buf, dtype="<f4").reshape(-1, 3, 4)
    files = []
    if group == "fabric":
        import district
        levels=np.frombuffer(district.storeys,dtype=np.uint8)
        assert len(levels)==len(raw)
        profiles=bytearray()
    # Preserve downstream cuts after replacement of the Derry fragment (7)
    # and two Elephant plots (50) in the first section. Another 52 triangles
    # from the second section were replaced by the Elephant study.
    cuts = [0]
    for v in range(BATCH, len(raw), BATCH):
        removed = 57 if v == BATCH else 109
        cuts.append(v - removed if group == "fabric" else v)
    cuts.append(len(raw))
    for start, end in zip(cuts, cuts[1:]):
        q = raw[start:end]
        assert np.isfinite(q).all()
        a, b, c = q[:, :, :3].transpose(1, 0, 2)
        valid = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 0.00001
        if group=="fabric":
            profiles.extend(levels[start:end][valid].tobytes())
        q = q[valid]
        if not len(q):
            continue
        xyz = np.ascontiguousarray(q[:, :, :3], dtype="<f4").reshape(-1, 3)
        keys = xyz.view("V12").ravel()
        _, first, ids = np.unique(keys, return_index=True, return_inverse=True)
        pos = xyz[first]
        indices = ids.astype("<u4").reshape(-1, 3)
        assert np.array_equal(pos[indices.ravel()].view("V12").ravel(), keys)
        tags = q[:, :, 3].astype("<u4")
        assert np.array_equal(tags, q[:, :, 3])
        m, seed, solid = tags.T
        assert m.max() <= 255 and seed.max() < 65536 and solid.max() <= 1
        meta = m | (seed << 8) | (solid << 24)
        name = f"{group}-{len(files):02}.bin"
        path = output / name
        tmp = path.with_suffix(".tmp")
        with tmp.open("wb") as f:
            f.write(struct.pack("<4sIII", b"LND2", len(pos), len(q), 0))
            pos.tofile(f)
            indices.tofile(f)
            meta.astype("<u4").tofile(f)
        assert tmp.stat().st_size < 100 * 1024**2
        tmp.replace(path)
        files.append(name)
        print(
            name,
            len(pos),
            "positions",
            len(q),
            "triangles",
            path.stat().st_size,
            "bytes",
            flush=True,
        )
    del raw, a, b, c
    if group=="fabric":
        tmp=output/"storeys.tmp"
        tmp.write_bytes(profiles)
        tmp.replace(output/"storeys.bin")
        del levels
        district.storeys.clear()
    mesh.buf.clear()
    return files


def manifest(partial=False):
    rows = []
    for group in GROUPS:
        paths = sorted(output.glob(group + "-*.bin"))
        if not paths and not partial:
            raise ValueError(group)
        for p in paths:
            with p.open("rb") as f:
                _, v, n, _ = struct.unpack("<4sIII", f.read(16))
            rows.append([p.name, v, n])
    (output / "index.json").write_text(json.dumps(rows, indent=1) + "\n")
    print(
        "Additional city",
        len(rows),
        "sections",
        sum(q[1] for q in rows),
        "positions",
        sum(q[2] for q in rows),
        "faces",
        flush=True,
    )


def run(names, partial=False):
    output.mkdir(exist_ok=True)
    for name in names:
        if not (name.isascii() and name.isalpha() and name.islower()):
            raise ValueError(f"Section name outside the native file format: {name}")
        print("Building", name, flush=True)
        if name in ("fabric", "surface", "streets", "planting"):
            import district

            getattr(district, name)()
        else:
            module = "brick_lane" if name == "bricklane" else name
            importlib.import_module(module).run()
        assert len(mesh.buf) > 0, name
        files = write(name)
        for old in output.glob(name + "-*.bin"):
            if old.name not in files:
                old.unlink()
    manifest(partial)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--partial", action="store_true", help="For local design previews only"
    )
    parser.add_argument("groups", nargs="*")
    opts = parser.parse_args()
    run(opts.groups or GROUPS, opts.partial)
