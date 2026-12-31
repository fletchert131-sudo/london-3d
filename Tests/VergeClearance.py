"""Compare packed trunk cross sections with the two continuous road layers.

This uses no generator placement decisions or proposed correction points for
clearance. Horizontal slices catch tapered plane trunks as well as saplings.
"""

import gzip
import json

import numpy as np
import shapely as sh

from ShopClearance import meshes, root


def running_surfaces():
    surfaces = []
    for name in ["streets", "rejoin"]:
        for p, ix, tag in meshes(name):
            paved = p[ix[tag % 256 == 104]]
            # Exclude the lower path/track class and retain the service ways.
            surfaces.append(paved[paved[:, :, 2].min(axis=1) > 0.137])
    return np.vstack(surfaces)


def check():
    roads = running_surfaces()
    network = sh.STRtree(sh.polygons(roads[:, :, :2]))
    checked, trees = 0, 0
    faults = []
    for p, ix, t in meshes("planting"):
        trunks = p[ix[t % 256 == 69]].astype(float)
        # Every crossed-face sapling has two bottom edges. Ring-based trunks
        # have more, but no assumptions about ring or key are needed here.
        trees += int((trunks[:, :2, 2] < 0.04).all(axis=1).sum())
        trunks = trunks[trunks[:, :, 2].min(axis=1) < 0.28]
        for h in (0.139, 0.151, 0.261):
            live = trunks[
                (trunks[:, :, 2].min(axis=1) < h) & (trunks[:, :, 2].max(axis=1) > h)
            ]
            # Sort in Z. Start at the vertex on the lone side of the plane.
            order = np.argsort(live[:, :, 2], axis=1)
            tri = np.take_along_axis(live, order[..., None], axis=1)
            hi = tri[:, 1, 2] < h
            tri[hi] = tri[hi, ::-1, :]
            a = tri[:, :1, :]
            edge = tri[:, 1:, :] - a
            ratio = (h - a[:, :, 2]) / edge[:, :, 2]
            section = a[:, :, :2] + edge[:, :, :2] * ratio[:, :, None]
            i, j = network.query(sh.linestrings(section), predicate="intersects")
            levels = roads[j, :, 2].max(axis=1)
            hit = np.unique(i[np.abs(levels - h) < 0.0065])
            if len(hit):
                faults.extend(section[hit].mean(axis=1).tolist())
            checked += len(section)
    print(
        trees,
        "trunk base edges,",
        checked,
        "trunk sections against",
        len(roads),
        "carriageway triangles",
    )
    assert checked > 600000
    assert not faults, (len(faults), faults[:5])
    with gzip.open(root / "verges.json.gz", "rt") as f:
        rows = json.load(f)
    assert len(rows) == len({a[0] for a in rows})
    data = np.array(rows)
    shift = np.linalg.norm(data[:, 1:3] - data[:, 3:5], axis=1)
    assert np.isfinite(shift).all() and shift.max() < 12
    print(
        len(rows),
        "registered points, median and maximum corrections",
        np.round([np.median(shift), shift.max()], 3),
        "m",
    )


if __name__ == "__main__":
    check()
