from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def get(p):
    stem, cid, name = p
    url = f"https://environment.data.gov.uk/spatialdata/lidar-composite-digital-{stem}-1m/wcs?request=GetCoverage&service=WCS&version=2.0.1&coverageId={cid}&subset=E(532100,533900)&subset=N(179700,181800)&format=image/tiff"
    import subprocess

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
list(ThreadPoolExecutor(2).map(get, jobs))
