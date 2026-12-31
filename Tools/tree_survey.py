"""Map street tree proportions from OSM and Environment Agency FZ_DSM.

Generate in an empty directory with the OSTN15 file used by survey_tiles.
The first return includes tree crowns. It also sees buildings. Reject
samples near roof edges and avoid assuming a height from a single pixel.
All lengths in the compact register are decimetres. The tree number is
the position in district.data()["points"] after filtering for trees.
"""

from collections import Counter
from pathlib import Path
import json, gzip, sys
import numpy as np
import shapely as sh

from mesh import root
from district_map import xy
import survey_tiles as tile

FIRST_RETURN = (
    "surface-model-first-return-dsm",
    "df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb__Lidar_Composite_Elevation_FZ_DSM_1m",
)

# This is a drawing vocabulary, not a botanical identification from LiDAR.
# Genus and species tags take precedence over the broad leaf-type tags.
FORMS = {
    1: "Platanus Aesculus Quercus Fagus Castanea Juglans",
    2: "Acer Tilia Ulmus Carpinus Celtis Corylus Fraxinus Robinia",
    3: "Prunus Malus Pyrus Sorbus Crataegus Amelanchier Cornus Magnolia",
    4: "Betula Populus Alnus Eucalyptus Ginkgo",
    5: "Salix",
    6: "Pinus Picea Abies Taxus Cupressus Thuja Cedrus Larix Sequoia",
}


def form(tags):
    for k in ("genus", "species", "taxon"):
        val = tags.get(k, "").strip().split()
        if not val:
            continue
        for i, choices in FORMS.items():
            if val[0].capitalize() in choices.split():
                return i
    return 6 if tags.get("leaf_type") == "needleleaved" else 0


def read_map(path):
    import osmium as osm

    db = {}
    for n in osm.FileProcessor(str(path), osm.osm.NODE).with_filter(
        osm.filter.TagFilter(("natural", "tree"))
    ):
        family = form(n.tags)
        try:
            h = round(float(n.tags.get("height", "0").lower().rstrip(" m")) * 10)
        except (TypeError, ValueError, OverflowError):
            h = 0
        if not 25 <= h <= 310:
            h = 0
        if family or h:
            db[tuple(xy(n.location))] = (family, h)
    return db


def evaluate(cells):
    # First returns on a disk of radius 2.9 m about the mapped stem.
    # Roads, other ground objects, flat roofs and vertical edges can
    # otherwise dominate this statistic in a dense street.
    v = cells[(cells >= 245) & (cells <= 3350)]
    if len(v) < 7:
        return 0
    v = np.sort(v)
    lo, mid, hi, tip = v[
        np.rint(np.array([0.16, 0.50, 0.83, 0.94]) * (len(v) - 1)).astype(int)
    ]
    if hi - lo < 57 or mid < 306 or tip > 1.68 * mid + 70 or hi > 1.97 * lo + 185:
        return 0
    return round(int(hi) / 10)


def sample(stems, edges, db, partial=False):
    tr = tile.registered()
    east, north = tile.project(tr, *stems.T)
    groups = {}
    for i, (u, v) in enumerate(zip(east, north)):
        groups.setdefault((int(u) // 2000 * 2000, int(v) // 2000 * 2000), []).append(i)
    arr = np.arange(-3, 4)
    rows = []
    for (e, n), indexes in sorted(groups.items()):
        path = tile.tilepath(e, n)
        if not path.exists() and partial:
            continue
        grid = np.load(path, mmap_mode="r")
        assert grid.shape == (2000, 2000) and grid.dtype == np.int16
        for i in indexes:
            p = tuple(stems[i])
            kind, h = db.get(p, (0, 0))
            source = int(h > 0)
            if not h and edges[i] > 3.55:
                u = east[i] - e
                v = n + 2000 - north[i]
                if 3 <= u < 1997 and 3 <= v < 1997:
                    x = int(u) + arr
                    y = int(v) + arr
                    mask = (x + 0.5 - u) ** 2 + (y[:, None] + 0.5 - v) ** 2 < 2.9**2
                    h = evaluate(grid[np.ix_(y, x)][mask])
                    if h:
                        source = 2
            if kind or h:
                rows.append([i, *p, kind, h, source])
    return sorted(rows)


def build(db, stems, distance, corrected, filename, partial=False):
    rows = sample(stems, distance, db, partial)
    # Leave space for wall returns. Widest section diameter stays below
    # the clearance limit. The original heights are retained in this table.
    for row in rows:
        row.append(min(120, max(6, round(8.7 * corrected[row[0]]))))
    print(len(rows), "profile records", Counter(r[3] for r in rows))
    print("No reading, tagged height, sampled height", Counter(r[5] for r in rows))
    for k in range(7):
        h = [r[4] for r in rows if r[3] == k and r[4]]
        if h:
            print(k, len(h), np.round(np.percentile(h, [5, 50, 95]), 1))
    with gzip.GzipFile(filename, "wb", mtime=0) as f:
        f.write(json.dumps(rows, separators=(",", ":")).encode())


def run(path):
    import district, verges

    stems = np.array(
        [[x, y] for k, x, y, *_ in district.data()["points"] if k == "tree"]
    )
    tr = tile.registered()
    tile.PAIRS[0] = FIRST_RETURN
    for cell in sorted(
        set(zip(*(np.array(tile.project(tr, *stems.T)) // 2000 * 2000).astype(int)))
    ):
        tile.acquire(cell)
    plots = sh.STRtree([district.clean(r[1]) for r in district.data()["buildings"]])

    def clearance(xy):
        d = np.full(len(xy), 20.0)
        (i, _), v = plots.query_nearest(
            sh.points(xy), return_distance=True, max_distance=18, all_matches=False
        )
        d[i] = v
        return d

    placed = stems.copy()
    for i, (x, y, a, b) in verges.previous().items():
        assert (x, y) == tuple(stems[i])
        placed[i] = a, b
    build(
        read_map(path),
        stems,
        clearance(stems),
        clearance(placed),
        root / "Model/canopy.json.gz",
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
