from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys, subprocess, tifffile
import numpy as np


def get(p):
    stem, cid, name = p
    url = f"https://environment.data.gov.uk/spatialdata/lidar-composite-digital-{stem}-1m/wcs?request=GetCoverage&service=WCS&version=2.0.1&coverageId={cid}&subset=E(532100,533900)&subset=N(179700,181800)&format=image/tiff"

    subprocess.run(["curl", "--max-time", "60", "-fsSL", url, "-o", name + ".tif"], check=True)
    d = Path(name + ".tif").read_bytes()
    print(name, len(d))


jobs = [
    (
        "surface-model-last-return-dsm",
        "9ba4d5ac-d596-445a-9056-dae3ddec0178__Lidar_Composite_Elevation_LZ_DSM_1m",
        "dsm",
    ),
    ("terrain-model-dtm", "13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m", "dtm"),
]


def tile(t):
    k, i, j = t
    stem, cid, name = jobs[k]
    out = Path(f"{name}-{i}-{j}.tif")
    if not out.exists():
        x = 530600 + 1600 * i
        y = 183100 - j * 1600
        url = f"https://environment.data.gov.uk/spatialdata/lidar-composite-digital-{stem}-1m/wcs?request=GetCoverage&service=WCS&version=2.0.1&coverageId={cid}&subset=E({x},{x+1600})&subset=N({y-1600},{y})&format=image/tiff"
        subprocess.run(["curl", "--max-time", "55", "-fsSL", "--retry", "1", url, "-o", str(out)], check=True)
    d = tifffile.imread(out)
    assert d.shape == (1600, 1600)
    print(t, d.shape, flush=True)
    return d


if "--backdrop" in sys.argv:
    for k in [0, 1]:
        with ThreadPoolExecutor(3) as pool:
            images = list(pool.map(tile, [(k, i, j) for j in range(3) for i in range(3)]))
        tifffile.imwrite(["dsm.tif", "dtm.tif"][k], np.block([images[i : i + 3] for i in (0, 3, 6)]))
else:
    list(ThreadPoolExecutor(2).map(get, jobs))
