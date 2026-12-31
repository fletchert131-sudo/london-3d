"""Pedestrian crossing inserts in real locations on the two road meshes.

The longitudinal direction is local x. On two-way approaches the vehicle
travelling in +x approaches on the +y half of the carriageway.
"""

import gzip
import json
from math import pi

from approaches import extent, pitch
from bank_forms import AMBER, BLACK, ROAD, TACTILE, WHITE, Frame
from mesh import root


def lines(f, a, b, c, d, z, m=WHITE):
    f.face((a, c, z), (b, c, z), (b, d, z), (a, d, z), m)


def controlled(f, w, z, counts):
    # Three chains on a two-way street. Leave 150 mm at the tips of
    # the separate marks. All lengths are measured along the carriageway.
    pen = f.child(0, 0, key=60627)
    for direction, count in zip((-1, 1), counts):
        if not count:
            continue
        for offset in (0.0, w - 0.537, -w + 0.537):
            half = 0.25 if offset >= 0 else -0.25
            for j in range(count):
                a = direction * (3.14 + pitch(count) * j)
                b = direction * (3.14 + pitch(count) * (j + 1) - 0.15)
                pen.face(
                    (a, offset + half - 0.052, z),
                    (b, offset - half - 0.052, z),
                    (b, offset - half + 0.052, z),
                    (a, offset + half + 0.052, z),
                    WHITE,
                )
                half = -half
            end = extent(count)
            lines(
                pen,
                direction * (end - 0.2),
                direction * end,
                offset - 0.3,
                offset + 0.3,
                z,
            )


def run():
    zones = {
        uid: ((a, b), shift)
        for uid, a, b, shift in json.loads((root / "Model/approaches.json").read_text())
    }
    with gzip.open(root / "Model/crossings.json.gz") as inp:
        rows = json.load(inp)
    for uid, x, y, _, core, k, w, angle, pads, bars, posts in rows:
        f = Frame(x, y, angle, key=60624 if k in (1, 2) else 60625)
        curb = f
        counts, shift = zones.get(uid, (None, 0.0))
        if shift:
            f = f.child(0, shift)
        z = 0.279 if core else 0.165
        if k:
            # The separate layer breaks lane markings only within the
            # crossing. Keep the original road bearing for repairs.
            base = f.child(0, 0, key=61000 + round(angle % pi * 360 / pi))
            if counts:
                left, right = [extent(n) for n in counts]
                margin = 0.102
                controlled(f, w, z, counts)
            else:
                left = right = 1.953
                margin = 0.242
            lines(
                base,
                -left,
                right,
                -w + margin,
                w - margin,
                0.267 if core else 0.157,
                ROAD,
            )
        if k in (2, 4):
            # White stripes run parallel to traffic, evenly inset at both kerbs.
            n = max(3, round((2 * w - 0.399) / 1.01))
            step = (w * 2 - 0.38) / n
            for j in range(n):
                b = (j - (n - 1) * 0.5) * step
                lines(f, -1.57, 1.57, b - 0.25 * step, b + 0.25 * step, z)
        elif k:
            n = max(3, round((2 * w - 0.63) / 0.73))
            for j in range(n + 1):
                b = (j / n - 0.5) * (2 * w - 0.63)
                for side in (-1, 1):
                    lines(f, 1.56 * side, 1.685 * side, b - 0.0625, b + 0.0625, z)
        for bit, side in enumerate((-1, 1)):
            if pads & (1 << bit):
                lines(
                    curb,
                    -1.29,
                    1.29,
                    side * (w + 0.16),
                    side * (w + 0.77),
                    0.304 if core else 0.166,
                    TACTILE,
                )
            if k == 2 and uid in zones:
                # A zebra Give Way line spans both halves of the carriageway.
                n = max(4, round(2 * w - 0.39))
                pitch = (2 * w - 0.39) / n
                for j in range(n):
                    v = (j - (n - 1) * 0.5) * pitch
                    lines(
                        f,
                        -2.99 * side,
                        -2.79 * side,
                        v - 0.25 * pitch,
                        v + 0.25 * pitch,
                        z,
                    )
            elif bars & (1 << bit):
                if k == 1:
                    lines(
                        f,
                        -2.99 * side,
                        -2.79 * side,
                        side * 0.11,
                        side * (w - 0.277),
                        z,
                    )
                elif k == 2:
                    n = max(2, round((w - 0.369) / 0.74))
                    for j in range(n):
                        u = 0.113 + (w - 0.388) * j / n
                        lines(
                            f,
                            -2.989 * side,
                            -2.791 * side,
                            side * u,
                            side * (u + 0.61 * (w - 0.388) / n),
                            z,
                        )
            if posts & (1 << bit):
                post = curb.child(-1.839 * side, side * (w + 0.577), key=60626)
                # Dedicated seed for alternating enamel bands. Neck, skirt and
                # globe retain a readable profile in oblique evening views.
                post.lathe(
                    0,
                    0,
                    [
                        (0.103, 0.092),
                        (0.398, 0.092),
                        (0.43, 0.058),
                        (2.51, 0.053),
                        (2.56, 0.097),
                    ],
                    BLACK,
                    6,
                )
                post.ball(0, 0, 2.691, 0.153, 0.153, 0.15, AMBER, 7, 4)
    print(len(rows), "crossing treatments")
