"""Independently sample the packed street repairs and their neighbours.

Use the actual surface level, not a count of projected triangles. Reject a
kerb or pavement above the running surface even when a road exists below it.
"""

import numpy as np
import shapely as sh
from ShopClearance import meshes
import rejoin


def readings():
    _, walls = rejoin.approaches()
    routes = rejoin.register()["roads"]
    assert len(routes) == 268
    readings = []
    for row in routes:
        line = sh.LineString(row[1])
        w = rejoin.width(row, line, walls)
        s = np.linspace(0.02, line.length - 0.02, max(6, int(line.length / 0.16)))
        centre = sh.get_coordinates(sh.line_interpolate_point(line, s))
        ahead = sh.get_coordinates(sh.line_interpolate_point(line, s + 0.01))
        normal = (ahead - centre)[:, ::-1] * [-100, 100]
        for lateral in (-0.76, 0, 0.76):
            readings.append(centre + normal * lateral * w)
    return sh.points(np.concatenate(readings))


def heights(triangles, points):
    tree = sh.STRtree(sh.polygons(triangles[:, :, :2]))
    i, j = tree.query(points, predicate="intersects")
    z = np.full(len(points), -np.inf)
    np.maximum.at(z, i, triangles[j, :, 2].max(axis=1))
    return z


def check():
    points = readings()
    p, idx, tag = next(meshes("rejoin"))
    vertices, material = p[idx], tag & 255
    assert len(np.unique(vertices.reshape(-1, 9), axis=0)) == len(vertices)
    surface = vertices[material == 104]
    road = heights(surface, points)
    edge = heights(vertices[np.isin(material, [105, 106])], points)
    missed = (road < 0.138) | (edge >= road)
    assert not np.any(missed), (missed.sum(), points[missed][:4])
    print(len(points), "lane samples above ground and clear of raised edges")
    tree = sh.STRtree(sh.polygons(surface[:, :, :2]))
    for pack in ("streetblocks", "warwick", "kensington", "goodmans"):
        blocks = list(meshes(pack))
        assert blocks, pack
        for p, idx, tag in blocks:
            xyz = p[idx[tag >> 24 > 0]]
            live = (xyz[:, :, 2].min(axis=1) < 2.1) & (xyz[:, :, 2].max(axis=1) > 0.38)
            projected = sh.convex_hull(sh.linestrings(xyz[live, :, :2]))
            i, _ = tree.query(projected, predicate="intersects")
            assert len(i) == 0, (pack, len(i), projected[i][:3])
            print(pack, len(projected), "low solid faces checked against the carriageways")


if __name__ == "__main__":
    check()
