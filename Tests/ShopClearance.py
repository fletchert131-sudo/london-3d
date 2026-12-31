"""Check street clearance using the final packed shop triangles in plan, down to the awning edge."""

import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh

root = Path(__file__).resolve().parents[1] / "Model"
sys.path.insert(0, str(root.parent / "Tools"))
from retailers import design, labels, palette, room_code

folder = root / "Outer"
chunks = json.loads((folder / "index.json").read_text())


def meshes(prefix):
    for name, nv, nt in chunks:
        if not name.startswith(prefix + "-"):
            continue
        path = folder / name
        p = np.memmap(path, "<f4", "r", offset=16, shape=(nv, 3))
        idx = np.memmap(path, "<u4", "r", offset=16 + nv * 12, shape=(nt, 3))
        tag = np.memmap(path, "<u4", "r", offset=16 + nv * 12 + nt * 12, shape=(nt,))
        yield p, idx, tag


def verify():
    roads = []
    for p, idx, tag in meshes("streets"):
        # Compare with all motor and utility road surfaces. The cycleway pass is lower.
        ids = idx[(tag % 256) == 104]
        triangles = p[ids]
        roads.append(triangles[np.min(triangles[:, :, 2], axis=1) >= 0.138, :, :2])
    network = sh.STRtree(sh.polygons(np.concatenate(roads)))
    stores = json.loads((root / "outer-fronts.json").read_text())
    anchors = palette()
    assert len(anchors) == 15240
    for sample in (0, 1, 26000, 41239, 0x3FFFFF, 0xDEADBEEF, 0xFFFFFFFF):
        for flag in (0, 2):
            value = int(np.float32(room_code(sample, flag)))
            assert (value >> 2, value & 3) == (max(1, sample % 4194304), flag)
    room = np.fromfile(folder / "rooms.bin", dtype="<f4").reshape(-1, 8)
    assert len(room) == len(stores)
    for slot, (_, x, y, _, _, _, kind, name, accent) in enumerate(stores):
        seed = design(anchors, x, y)
        assert seed % 2 == accent % 2
        word = room[slot, 7]
        assert word == int(word) and 4 <= word < 2**24
        assert int(word) >> 2 == max(1, seed % 4194304)
        assert int(word) & 3 == (
            2 if kind == "tattoo" or "TATTOO" in labels(name) else 0
        )
    print(len(room), "stable shader seeds and display flags agree with their anchors")
    print(
        sum((round(x * 1000), round(y * 1000)) in anchors for _, x, y, *rest in stores),
        "shopfronts at original design anchors",
    )
    # Group all triangle vertices of each store, including units split over chunk boundaries.
    pieces = {}
    for p, idx, tag in meshes("retailers"):
        ids = (tag >> 8) & 65535
        for part in np.split(
            np.arange(len(ids)), np.flatnonzero(ids[1:] != ids[:-1]) + 1
        ):
            key = int(ids[part[0]])
            points = p[idx[part], :2].reshape(-1, 2)
            pieces.setdefault(key, []).append(points)
    assert set(pieces) == {unit[0] for unit in stores}
    blocks = []
    for key in sorted(pieces):
        points = np.concatenate(pieces[key])
        blocks.append(sh.convex_hull(sh.LineString(points)))
    matches = network.query(blocks, predicate="dwithin", distance=0.04)
    bad = np.unique(matches[0])
    assert not len(bad), [stores[j][:6] for j in bad[:10]]
    print(
        len(stores),
        "store envelopes clear of all",
        len(network),
        "motor and service road triangles by at least 4 cm",
    )

    # Include projecting posts and flat, raised paving in the test. The
    # cylinder of a tree crown above 3.8 m is outside this check.
    for name in (
        "marsh",
        "wardian",
        "vauxhall",
        "quayside",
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
        "electric",
        "stevenage",
        "fulham",
        "localities",
    ):
        checked = 0
        for xyz, idx, tag in meshes(name):
            triangles = xyz[idx]
            low = (triangles[:, :, 2].min(axis=1) < 3.8) & (
                triangles[:, :, 2].max(axis=1) > 0.141
            )
            outlines = sh.convex_hull(sh.linestrings(triangles[low, :, :2]))
            checked += len(outlines)
            overlap = np.unique(network.query(outlines, predicate="intersects")[0])
            assert not len(overlap), (name, len(overlap), triangles[low][overlap[0]])
        assert checked > 10000
        print(name, checked, "lower triangles clear in plan")


if __name__ == "__main__":
    verify()
