"""Check each private garden from the packed residential wall to the first public path."""

import math
import sys
from pathlib import Path

import numpy as np
import shapely as sh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools"))
import frontyards
import homes
import mesh
import prima_houses
from ShopClearance import chunks, meshes


def offley_faces(t, keys, m, plots, raised_edges, matched):
    # Five bespoke thresholds reuse their tiled walks and plinths. Test the
    # actual letter plates on the new doors, not a proxy residential wall.
    delta = 0
    for n, uid in prima_houses.OFFLEY.items():
        if uid not in prima_houses.JOINERY:
            continue
        (i,) = (i for i, p in enumerate(plots) if p.uid == uid)
        p = plots[i]
        hit = keys == 59735 + n
        letter = t[
            hit
            & (m == prima_houses.BRASS)
            & (t[:, :, 2].min(1) > 1.57)
            & (t[:, :, 2].max(1) < 1.66)
        ]
        assert len(letter) == 12, uid
        centre = (letter.min((0, 1)) + letter.max((0, 1))) * 0.5
        delta = max(delta, math.dist(centre[:2], p.frame.p(p.door, 0.037)[:2]))
        assert abs(centre[2] - 1.6145) < 0.001 and i not in matched
        matched.add(i)
        # Project every swept face against the raised garden. The step and
        # its nosing sit directly on the existing stone base at 24 cm.
        z = t[:, :, 2]
        a = t[hit & (z.min(1) < 1.93) & (z.max(1) > 0.046)]
        shapes = sh.convex_hull(sh.linestrings(a[:, :, :2]))
        assert not sh.intersects(raised_edges[uid], shapes).any(), uid
    return delta


def verify():
    plots = frontyards.plots()
    assert len(plots) > 700 and len({p.street for p in plots}) >= 46
    p, idx, tags = next(meshes("frontyards"))
    packed = p[idx]
    assert np.isfinite(packed).all()
    assert len(np.unique(packed.reshape(-1, 9), axis=0)) == len(packed)
    hulls, raised, doors, corners = [], [], [], []
    fitted = {}
    start = 0
    for plot in plots:
        # Reconstruct the boundaries of this plot within the packed stream.
        mesh.buf.clear()
        frontyards.garden(plot)
        faces = np.frombuffer(bytes(mesh.buf), dtype="<f4").reshape(-1, 3, 4)
        end = start + len(faces)
        a = packed[start:end]
        assert np.array_equal(a, faces[:, :, :3]), plot.uid
        f = plot.frame
        dx, dy = a[:, :, 0].astype(float) - f.x, a[:, :, 1].astype(float) - f.y
        x, y = dx * f.c + dy * f.s, -dx * f.s + dy * f.c
        assert y.max() <= -0.006 and y.min() >= -plot.apron - 0.001, plot.uid
        assert np.abs(x).max() < plot.half + 0.001, plot.uid
        height = a[:, :, 2].max(axis=1)
        tall = height > 0.106
        assert -y[tall].min() <= plot.depth + 0.001, plot.uid
        solid = (height > 0.25) & ((tags[start:end] >> 24) != 0)
        limits = sh.convex_hull(sh.linestrings(np.stack([x[solid], y[solid]], axis=2)))
        path = sh.box(plot.door - 0.5, -plot.depth, plot.door + 0.5, -0.007)
        assert not sh.intersects(limits, path).any(), plot.uid
        hulls.append(sh.convex_hull(sh.LineString(a[:, :, :2].reshape(-1, 2))))
        raised.append(sh.convex_hull(sh.LineString(a[tall, :, :2].reshape(-1, 2))))
        if plot.uid in prima_houses.JOINERY:
            hard = a[height > 0.245, :, :2]
            fitted[plot.uid] = sh.union_all(sh.convex_hull(sh.linestrings(hard)))
        doors.append(f.p(plot.door, 0)[:2])
        corners.extend(f.p(plot.door + s * 0.54, -plot.apron)[:2] for s in (-1, 1))
        start = end
    assert start == len(packed)
    assert set(fitted) == prima_houses.JOINERY and len(fitted) == 5
    trees = {"paths": sh.STRtree(raised), "roads": sh.STRtree(hulls)}
    supported, matched = set(), set()
    door_index = sh.STRtree(sh.points(doors))
    corner_index = sh.STRtree(sh.points(corners))
    closest = {"paths": float("inf"), "roads": float("inf")}
    delta = 0.0
    for name in dict.fromkeys(s.split("-")[0] for s, _, _ in chunks):
        if name in ("surface", "rooflines", "frontyards", "casements"):
            continue
        for p, idx, tags in meshes(name):
            if name == "prima":
                keys = (tags >> 8) & 65535
                delta = max(
                    delta,
                    offley_faces(p[idx], keys, tags & 255, plots, fitted, matched),
                )
            if name == "fabric":
                keys = (tags >> 8) & 65535
                mask = (
                    ((tags & 255) == homes.WALL)
                    & (keys >= homes.FIRST + 200)
                    & (keys < homes.LAST)
                )
                t = p[idx[mask]].astype(float)
                span = t[:, 1, :2] - t[:, 0, :2]
                left = keys[mask] % 2 == 0
                centre = t[:, 0, :2] + span * np.where(left, 0.25, 0.75)[:, None]
                use = (t[:, 1, 2] < 0.5) & (np.linalg.norm(span, axis=1) < 7.05)
                points = centre[use]
                for j, i in zip(
                    *door_index.query(
                        sh.points(points), predicate="dwithin", distance=0.002
                    )
                ):
                    assert i not in matched, plots[i].uid
                    matched.add(i)
                    delta = max(delta, math.dist(doors[i], points[j]))
            for start in range(0, len(idx), 120000):
                sl = slice(start, start + 120000)
                t = p[idx[sl]]
                m = tags[sl] & 255
                z = t[:, :, 2]
                if name == "streets":
                    masks = {
                        "roads": (m == 104) & (z.min(axis=1) >= 0.138),
                        "paths": (m == 105) | ((m == 104) & (z.min(axis=1) < 0.138)),
                    }
                    for kind, sel in masks.items():
                        tree = trees[kind]
                        g = sh.polygons(t[sel, :, :2])
                        a, b = tree.query(g, predicate="dwithin", distance=3.2)
                        if len(b):
                            closest[kind] = min(
                                closest[kind],
                                sh.distance(g[a], tree.geometries[b]).min(),
                            )
                        if kind == "paths":
                            supported.update(
                                corner_index.query(g, predicate="intersects")[1]
                            )
                    continue
                contact = (z.min(axis=1) < 1.93) & (z.max(axis=1) > 0.046)
                low = t[contact, :, :2]
                if not len(low):
                    continue
                tree = trees["roads"]
                centre = low.mean(axis=1)
                radius = np.linalg.norm(low - centre[:, None, :], axis=2).max(axis=1)
                nearby = np.unique(
                    tree.query(
                        sh.points(centre), predicate="dwithin", distance=radius + 0.001
                    )[0]
                )
                if len(nearby):
                    faces, hits = tree.query(
                        sh.convex_hull(sh.linestrings(low[nearby])),
                        predicate="intersects",
                    )
                    if name == "prima" and len(hits):
                        # Only the wall that belongs to this garden is allowed.
                        ids = keys[sl][contact][nearby[faces]]
                        for key, i in set(zip(ids, hits)):
                            uid = plots[i].uid
                            assert (
                                uid in fitted
                                and prima_houses.OFFLEY.get(int(key) - 59735) == uid
                            )
                    else:
                        assert not len(hits), (name, plots[hits[0]].uid)
    assert len(matched) == len(plots) and delta < 0.001
    assert len(supported) == len(corners)
    assert all(0.04 <= dist < 3.2 for dist in closest.values())
    print(
        len(plots),
        "clear garden paths,",
        len(supported),
        "pavement corners, maximum door offset",
        round(delta * 1000, 3),
        "mm",
    )
    print(
        "Minimum clearances in metres",
        {k: round(float(v), 4) for k, v in closest.items()},
    )


if __name__ == "__main__":
    verify()
