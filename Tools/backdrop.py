"""Resample the Environment Agency grids into a static non-navigable background."""

import numpy as np
import tifffile
from pathlib import Path
import logging

logging.getLogger("tifffile").setLevel(logging.ERROR)
root = Path(__file__).resolve().parents[1]


def survey():
    dsm = tifffile.imread("dsm.tif")
    dtm = tifffile.imread("dtm.tif")
    assert dsm.shape == dtm.shape == (4800, 4800)
    y, x = np.mgrid[0:1600, 0:1600].astype(np.float32)
    x = x * 3 - 2398.5
    y = 2398.5 - y * 3
    i = np.clip((2358.585 - y * 0.999 - x * 0.0259).astype(int), 1, 4798)
    j = np.clip((2426.13 + x * 0.999 - y * 0.0259).astype(int), 1, 4798)
    samples = np.stack(
        [(dsm[i + a, j + b] - dtm[i + a, j + b]) for a, b in [(0, 0), (-1, -1), (1, 1), (1, -1), (-1, 1)]]
    )
    h = np.clip(np.median(samples, axis=0), 0, 54)
    mid = np.interp(
        x,
        [-2400, -2100, -1830, -1590, -1200, -740, 740, 880, 1200, 1500, 1800, 2100, 2400],
        [-240, -119, -59, -51, -56, -88, -546, -601, -700, -740, -820, -916, -1017],
    )
    width = np.interp(x, [-2400, -1500, -740, 740, 980, 1550, 2200], [132, 101, 108, 131, 122, 145, 162])
    wet = (abs(y - mid) < width + 50) & (dtm[i, j] < 3.15) & (h < 2.5)
    wet |= abs(y - mid) < width * 0.76
    h = np.where(wet, 0, h)
    rough = samples.std(axis=0)
    rng = np.random.default_rng(108)
    diffuse = np.clip(0.81 + rng.random(h.shape) * 0.22 + (np.roll(h, 1, 0) - h) * 0.03, 0.66, 1.26)
    sun = np.zeros_like(h)
    for s in [1, 2, 3, 5, 8, 12, 18, 28, 40, 55]:
        sun = np.maximum(sun, np.roll(h, (-round(s * 0.31), s), (0, 1)) - s * 0.72)
    diffuse *= np.where(h > 3, 0.44 + 0.49 * np.clip((h - sun + 1) / 3, 0, 1), 0.4)
    trees = (rough > 2) & (h < 17)
    diffuse *= np.where(trees, 0.64, 1.0)
    light = (h < 2.5) * (0.03 + 0.7 * rng.random(h.shape) ** 9) + 0.06 * rng.random(h.shape)
    colour = np.where(trees, 0.18, 0.47 + 0.42 * rng.random(h.shape))
    fields = np.stack([np.where(wet, 0, 0.01 + h / 56.0), diffuse, light, colour], axis=2)
    fields[(abs(x) < 740) & (y < 905) & (y > -865)] = 0
    out = (np.clip(fields, 0, 1) * 255).astype("uint8")
    out.tofile(root / "Model" / "backdrop.bin")


def lamps(mesh):
    f = np.zeros((1600, 1600), dtype=np.float32)
    yy, xx = np.mgrid[-10:11, -10:11]
    patch = (
        np.exp(-0.5 * ((xx / 1.65) ** 2 + (yy / 1.65) ** 2)) * 0.74
        + np.exp(-0.5 * ((xx / 4.45) ** 2 + (yy / 4.45) ** 2)) * 0.24
    )
    lights = mesh[np.isin(mesh[:, 0, 3], [26, 61])].reshape(-1, 3, 4)
    centres = np.unique(np.rint(lights[:, :, :2].mean(axis=1) / 3).astype(int), axis=0)
    for x, y in centres:
        f[790 - y : 811 - y, 790 + x : 811 + x] += patch
    (np.clip(f, 0, 1) * 255).astype("uint8").tofile(root / "Model" / "lighting.bin")
    print("Light samples", len(centres))


if __name__ == "__main__":
    survey()
