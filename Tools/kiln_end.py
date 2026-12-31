"""No. 256 Kilburn High Road at Espalier Gardens, above the existing salon.

The 2022 Strettons photographs show the last canted bay and raised gable.
The shop, rear returns and upper dimensions are interpretations. Only the
generic building shell is replaced. Retain the fitted retailer in this way.
"""

import district
import even
import mesh
import numpy as np
from stockedge import elevation, pane

PLOT = 321135344
EXCLUDE = {PLOT}
# Appearance seeds 65460–65466 belong to the upper wall in this section.
# The ground floor keeps the same wall seed as its mapped shell.
F, WIDTH = elevation((-7980.81, 3703.87), (-7976.90, 3697.93), 65460)
CAMERAS = [
    F.view("The end bay", (-3, -15.32, 2.22), (2.13, 0, 5.682), 51),
    F.view("Along the roof", (11.37, -15.486, 13.84), (-4.24, 0.78, 8.74), 46),
    F.view("Above the salon", (4.26, -11.322, 6.165), (4.456, 0, 8.04), 54),
]


def axes(f):
    return np.array([[f.c, -f.s], [f.s, f.c]])


def opposite_bay():
    # The elevations bookending the brick terrace mirror one another.
    # Take just the upper storeys of the mansard generated for no. 262.
    start = len(mesh.buf)
    even.mansard(even.M, even.V, 1)
    faces = np.frombuffer(mesh.buf[start:], "<f4").reshape(-1, 3, 4)
    plan = (faces[:, :, :2].astype(float) - [even.M.x, even.M.y]) @ axes(even.M)
    plan[:, :, 0] = WIDTH - plan[:, :, 0] * WIDTH / even.V
    plan[:, :, 1] *= 1.108
    faces[:, :, :2] = plan @ axes(F).T + [F.x, F.y]
    faces[:, 1, 3] += F.k - even.M.k
    # Raise the sill line for the higher shop fascia. Keep the upper
    # wall spanning the three floors, discarding the old shop and trim.
    z = faces[:, :, 2]
    z[:] = np.interp(
        z, [0, 3.119, 4.083, 9.756, 13.5], [0.01, 4.332, 4.431, 9.756, 13.5]
    )
    keep = (z.max(axis=1) > 4.432) & (z.min(axis=1) > 4.25)
    mesh.stats.subtract(map(int, faces[~keep, 0, 3]))
    upper = faces[keep]
    # Reverse the winding after reflection, leaving the material, seed
    # and collision flag in their original slots.
    upper[:, [1, 2], :3] = upper[:, [2, 1], :3]
    mesh.buf[start:] = upper.tobytes()


def gable(f, w):
    f.b(w * 0.5, 17.287, 4.368, w - 0.177, 10.599, 0.135, 221)
    f.b(w * 0.5, 0.181, 4.354, w - 0.135, 0.673, 0.119, 212)
    f.b(w * 0.5, 6.143, 4.357, w - 0.263, 11.443, 0.087, 200)
    g = f.at(w * 0.70, 0.222)
    for side in (-1, 1):
        g.plate(
            (side * 0.99, 0.034, 9.901),
            (side * 1.941, 0.034, 9.901),
            (side * 1.184, 0.034, 11.978),
            (side * 0.99, 0.034, 11.978),
            200,
        )
        g.bar((side * 1.961, 0.023, 9.916), (side * 1.187, 0.023, 12.058), 0.093, 196)
    g.b(0, 0.284, 11.922, 2.432, 0.634, 0.563, 200)
    g.b(0, 0.253, 12.463, 2.634, 0.769, 0.148, 198)
    g.b(0, 0.218, 12.598, 2.686, 0.818, 0.071, 221)
    pane(g, 0, 10.034, 1.958, 1.82, 203, 0.51, True)


def run():
    record = next(row for row in district.data()["buildings"] if row[0] == PLOT)
    (ring,) = record[1]
    if ring != [
        [-7980.81, 3703.87],
        [-7976.9, 3697.93],
        [-7957.91, 3710.34],
        [-7961.81, 3716.28],
    ]:
        raise ValueError("Recheck the salon footprint and Espalier Gardens clearance")
    start = len(mesh.buf)
    _, material, key, *_ = district.envelope(record)
    mesh.shell(
        [(x, y, -0.05) for x, y in ring],
        [(x, y, 4.389) for x, y in ring],
        material,
        key,
    )
    top = len(mesh.buf)
    opposite_bay()
    gable(F, WIDTH)
    # Seal the first floor below the recessed gable before the rear taper.
    mesh.quad(*[(x, y, 4.389) for x, y in ring], 221, F.k)

    # Pull the rear corner in along the oblique service lane, keeping
    # the whole frontage at street level. No other plot is transformed.
    faces = np.frombuffer(mesh.buf[start:], "<f4").reshape(-1, 3, 4)
    plan = (faces[:, :, :2].astype(float) - [F.x, F.y]) @ axes(F)
    plan[:, :, 0] *= 1 - 0.0054 * np.maximum(0, plan[:, :, 1])
    faces[:, :, :2] = plan @ axes(F).T + [F.x, F.y]
    mesh.buf[start:] = faces.tobytes()
    # The fitted back panel for record 30825 finishes at 4.31 m.
    if np.min(np.frombuffer(mesh.buf[top:], "<f4").reshape(-1, 4)[:, 2]) <= 4.31:
        raise ValueError("Kilburn bay intersects the retained salon")
