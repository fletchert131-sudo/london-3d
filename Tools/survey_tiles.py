"""Prepare paired, registered DSM and DTM tiles for the borough roof sampling run.

Run in a disposable scratch directory. Only the final building table belongs
in the city. https://environment.data.gov.uk/ and https://cdn.proj.org/
"""

import logging
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import tifffile
from pyproj import datadir
from pyproj.transformer import TransformerGroup

SIZE = 2000
GRID = "uk_os_OSTN15_NTv2_OSGBtoETRS.tif"
PAIRS = [
    (
        "surface-model-last-return-dsm",
        "9ba4d5ac-d596-445a-9056-dae3ddec0178__Lidar_Composite_Elevation_LZ_DSM_1m",
    ),
    (
        "terrain-model-dtm",
        "13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m",
    ),
]


def registered():
    assert Path(GRID).is_file()
    datadir.append_data_dir(str(Path.cwd()))
    tr = TransformerGroup(4326, 27700, always_xy=True)
    assert tr.best_available and GRID in tr.transformers[0].definition
    return tr.transformers[0]


def project(transform, x, y):
    return transform.transform(x / 69420 - 0.0845, y / 111260 + 51.50995)


def tilepath(x, y):
    return Path(f"relative-{x}-{y}.npy")


def raster(k, x, y):
    stem, cid = PAIRS[k]
    url = (
        f"https://environment.data.gov.uk/spatialdata/lidar-composite-digital-{stem}-1m/wcs?"
        f"request=GetCoverage&service=WCS&version=2.0.1&coverageId={cid}"
        f"&subset=E({x},{x + SIZE})&subset=N({y},{y + SIZE})&format=image/tiff"
    )
    raw = Path(f"source-{k}-{x}-{y}.tif")
    try:
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "2",
                "--retry-delay",
                "30",
                "--max-time",
                "70",
                url,
                "-o",
                str(raw),
            ],
            check=True,
        )
        with tifffile.TiffFile(raw) as t:
            page = t.pages[0]
            assert page.shape == (SIZE, SIZE)
            assert page.tags["GeoKeyDirectoryTag"].value[-1] == 27700
            assert tuple(page.tags["ModelTransformationTag"].value[:8]) == (
                1,
                0,
                0,
                x,
                0,
                -1,
                0,
                y + SIZE,
            )
            return page.asarray()
    finally:
        raw.unlink(missing_ok=True)


def acquire(xy):
    x, y = xy
    out = tilepath(x, y)
    if out.is_file():
        assert np.load(out, mmap_mode="r").shape == (SIZE, SIZE)
        return
    a = raster(0, x, y)
    b = raster(1, x, y)
    valid = (a > -30) & (a < 450) & (b > -30) & (b < 300)
    levels = np.where(valid, (a - b).clip(-5, 320), -20)
    part = out.with_suffix(".new.npy")
    np.save(part, np.rint(levels * 100).astype("<i2"))
    part.replace(out)
    print(x, y, int(valid.sum()), flush=True)


def run():
    from district import data

    logging.getLogger("tifffile").setLevel(logging.ERROR)
    if not Path(GRID).exists():
        subprocess.run(
            ["curl", "-fsSL", "https://cdn.proj.org/" + GRID, "-o", GRID], check=True
        )
    transform = registered()
    pts = np.array([r[1][0][0] for r in data()["buildings"] if not r[2]])
    east, north = project(transform, *pts.T)
    cells = {}
    for i, j in zip(east // SIZE, north // SIZE):
        p = (int(i) * SIZE, int(j) * SIZE)
        cells[p] = cells.get(p, 0) + 1
    ordered = sorted(cells, key=lambda k: (-cells[k], k))
    print(
        "Tile pairs", len(ordered), "for", sum(cells.values()), "footprints", flush=True
    )
    failed = []
    with ThreadPoolExecutor(max_workers=1) as pool:
        for pair, future in [(p, pool.submit(acquire, p)) for p in ordered]:
            try:
                future.result()
            except (AssertionError, ValueError, subprocess.CalledProcessError):
                failed.append(pair)
    if failed:
        raise RuntimeError(f"Unfetched grid cells {failed}")


if __name__ == "__main__":
    run()
