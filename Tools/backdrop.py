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
    from PIL import Image, ImageDraw, ImageFilter
    import json

    data = json.loads((root / "Model/map.json").read_text())
    size = 2400
    width = 5900
    cx = 5100
    grid = 1.5

    def position(p):
        return (round(cx + p[0] / grid), round(1200 - p[1] / grid))

    planes = np.zeros((size, width, 3), np.float32)
    lights = mesh[np.isin(mesh[:, 0, 3], [26, 61, 76, 123])]
    centres = np.unique(
        np.round(lights[:, :, :3].mean(axis=1) * [1 / grid, 1 / grid, 0.24]).astype(int), axis=0
    )
    yy, xx = np.mgrid[-24:25, -24:25]
    rr = (xx * xx + yy * yy) * grid * grid

    def add(i, j, kind, patch):
        if 25 < i < width - 25 and 25 < j < size - 25:
            planes[j - 24 : j + 25, i - 24 : i + 25, kind] += patch

    for x, y, z in centres:
        if z > 3:
            continue
        spread = 2.03 if z <= 1 else 3.26
        add(cx + x, 1200 - y, 0, np.exp(-rr / (2 * spread**2)) * 0.71 + np.exp(-rr / 126.0) * 0.067)
        add(cx + x, 1200 - y, 1, np.exp(-rr / 281.0) * 0.244)
    portals = np.exp(-rr / 23.0) * 0.44 + np.exp(-rr / 198.0) * 0.064
    height = Image.new("L", (width, size))
    draw = ImageDraw.Draw(height)
    rng = np.random.default_rng(128)
    for i, r, h, k, n, source, m in data["buildings"]:
        ring = [position(p) for p in r[0]]
        draw.polygon(ring, fill=min(255, round(h * 9)))
        for hole in r[1:]:
            draw.polygon([position(p) for p in hole], fill=0)
        if h < 5 or k in ("castle", "roof", "church"):
            continue
        for a, b in zip(ring, ring[1:]):
            d = np.hypot(a[0] - b[0], a[1] - b[1])
            if d < 6:
                continue
            for t in np.arange(3, d, 9):
                if rng.random() < 0.48:
                    x, y = [int(u + (v - u) * t / d) for u, v in zip(a, b)]
                    add(x, y, 2, portals * rng.uniform(0.48, 1.32))
    # Height and contact occlusion in the new survey area. Preserve the City
    # sample sequence and keep window emitters separate from the park lamps.
    import json
    districts = json.loads((root/"Model/royal.json").read_bytes())
    for _,rings,h in districts["plots"]:
        for j,r in enumerate(rings):
            draw.polygon([position(p) for p in r],fill=0 if j else min(255,round(h*9)))
    for rings in districts["forms"].values():
        for j,r in enumerate(rings):
            draw.polygon([position(p) for p in r],fill=0 if j else 180)
    cover = np.array(height.filter(ImageFilter.GaussianBlur(4.3)), dtype=np.float32) / 255
    bounce = (
        np.asarray(
            Image.fromarray(np.clip(planes[:, :, 1] * 130.0, 0, 255).astype("uint8")).filter(
                ImageFilter.GaussianBlur(12)
            ),
            dtype=np.float32,
        )
        / 255
    )
    planes[:, :, 1] = planes[:, :, 1] * 0.54 + bounce * 0.55 + cover * 0.096
    contact = Image.new("L", (width, size))
    contactDraw = ImageDraw.Draw(contact)
    for x, y in data["trees"]:
        i, j = position((x, y))
        contactDraw.ellipse((i - 1, j - 1, i + 1, j + 1), fill=187)
    feet = mesh[(mesh[:, 1, 3] == 995) & (mesh[:, :, 2].min(axis=1) < 0.43)]
    for x, y, z in feet[:, :, :3].mean(axis=1):
        contactDraw.point(position((x, y)), fill=217)
    shadow = np.asarray(contact.filter(ImageFilter.GaussianBlur(0.81)), dtype=np.float32) / 255
    atlas = np.dstack([planes, np.maximum(shadow, cover * 0.74)])
    (np.clip(atlas, 0, 1) * 255).astype("uint8").tofile(root / "Model/lighting.bin")
    print("Ground irradiance samples", len(centres))


if __name__ == "__main__":
    survey()
