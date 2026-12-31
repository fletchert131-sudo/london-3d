"""Estimate crown dimensions in metres and select prominent trees.

Form groups approximate mature habits. These are not determinations of
tree health or age. Coordinates precede the separate verge correction.
"""

import gzip
import json
from math import sin
from mesh import root

# Reference height, radius ratio, clear stem ratio and tilt scale.
HABIT = [
    (10, 0.298, 0.354, 1.0),  # Mixed broadleaf
    (15.8, 0.348, 0.308, 1.13),  # Plane, oak, chestnut
    (11.9, 0.31, 0.326, 1.04),  # Lime, maple
    (6.8, 0.387, 0.348, 1.11),  # Fruit trees and small ornamentals
    (13.8, 0.226, 0.366, 0.86),  # Birch and fastigiate forms
    (11.1, 0.439, 0.255, 1.19),  # Willow
    (11.8, 0.23, 0.204, 0.76),  # Conifers
]


def profiles():
    with gzip.open(root / "Model/canopy.json.gz", "rt") as f:
        return {j: tuple(row) for j, *row in json.load(f)}


def shape(row, seed):
    _, _, family, observed, source, clear = row
    ref, spread, start, tilt = HABIT[family]
    habit = sin(seed * 7.404)
    h = (
        observed * 0.1
        if source
        else ref * (1.0 + 0.271 * habit + 0.079 * sin(seed * 0.412))
    )
    # A winter scan can hit a neighbour or an old crown. Limit outliers.
    h = max(3.71, min(h, 14.7 if family == 3 else 22.8))
    r = h * spread * (1 + 0.143 * sin(seed * 3.377))
    r = max(0.665, min(r, clear * 0.1, 7.224))
    lower = min(h * 0.52, max(2.621, h * (start + 0.047 * habit)))
    return h, r, lower, tilt


def specimen_ids(rows, held):
    # Add individually forked branches and secondary leaf sprays to
    # prominent specimens in each patch of the city.
    best = {}
    for k, (x, y, family, height, source, space) in rows.items():
        if k in held or family in (3, 6) or not source or height < 119 or space < 55:
            continue
        cell = (int(x // 650), int(y // 650))
        score = height + min(30, space * 0.26) + (21 if family == 1 else 0)
        if cell not in best or best[cell][0] < score:
            best[cell] = score, k
    return {k for score, k in best.values()}
