"""Synthetic roof, data register and sampling checks for Tools/survey_roofs.py."""

import gzip
import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "Tools"))
from district import FITTED, data, envelope, limits, measured, survey
from retailers import fits_shop
from survey_roofs import credible, one, profile
from survey_tiles import SIZE


def fixtures():
    y, x = np.mgrid[0:18, 0:12]
    a, b = x.ravel(), y.ravel()
    ring = sh.Polygon([(0, 0), (12, 0), (12, 18), (0, 18)]).exterior.coords
    assert profile(a, b, 721 + 0 * a, ring) == (-1, 0, 0)
    assert profile(a, b, 614 + 12 * a, ring) == (0, 0, 0)
    assert profile(a, b, 580 + 40 * np.minimum(a + 0.5, 11.5 - a), ring) == (
        1,
        580 // 10,
        24,
    )
    assert profile(a, b, 650 + 30 * np.minimum(b + 0.5, 17.5 - b), ring) == (2, 65, 27)
    for height, shape, expected in [
        (4.31, "flat", False),
        (4.4, "flat", True),
        (5, "gabled", False),
        (7, "gabled", True),
    ]:
        row = (0, [list(ring)[:-1]], height, 0, "house", "", "", shape, "")
        assert fits_shop(row) == expected
    for width in [10, 40]:
        block = [(0, 0), (width, 0), (width, 10), (0, 10)]
        row = (0, [block], 8, 0, "house", "", "", "gabled" if width == 10 else "", "")
        z, _, _, gable, terrace, _ = envelope(row)
        assert (z + gable[-1] if gable else terrace[-1]) == 8
    roof = np.full((SIZE, SIZE), -2000, dtype=np.int16)
    # Thin perimeter at the adjoining road must not bias a valid interior.
    roof[SIZE - 28 : SIZE - 12, 14:26] = 906
    roof[SIZE - 27 : SIZE - 13, 15:25] = 712
    p = sh.box(14, 12, 26, 28)
    record = one(p, 0, 0, roof, True)
    assert record == [140, 71, 71, 71, 71, -1, 0, 0], record
    assert credible(record, "house")
    roof[SIZE - 28 : SIZE - 12, 14:21] = -2000
    assert one(p, 0, 0, roof, True) is None
    assert one(sh.box(11, 0, 13, 11), 0, 0, roof, False) is None
    assert not credible([30, 2, 80, 120, 309], "residential")
    assert not credible([15, 550, 570, 570, 590], "office")
    assert not credible([100, 20, 270, 300, 335], "house")
    print(
        "North-up registration, flat, double slopes, one-way slope, boundary, narrow plots, missing data and outliers passed"
    )


def packed():
    with gzip.open(root / "Model/roof-survey.json.gz") as f:
        rows = json.load(f)
    assert sorted({r[0] for r in rows}) == [r[0] for r in rows]
    assert all(
        9 <= n <= 10000 and 18 <= a <= b <= c <= d and axis in (-1, 0, 1, 2)
        for uid, n, a, b, c, d, axis, base, rise in rows
    )
    assert all(
        (axis <= 0 and not base and not rise)
        or (axis > 0 and 33 <= base <= 1020 and 8 <= rise <= 46)
        for uid, n, a, b, c, d, axis, base, rise in rows
    )
    from kilnrow import EXCLUDE as kilburn_plots

    excluded, _ = limits()
    excluded = excluded | kilburn_plots
    table = survey()
    assert not set(table).intersection(FITTED)
    records = [r for r in data()["buildings"] if r[0] not in excluded]
    known, candidates, applied = 0, 0, 0
    for row in records:
        m = measured(row)
        if row[2] or row[3]:
            assert m is None
            known += 1
        else:
            candidates += 1
            if m:
                assert credible(m, row[4])
                applied += 1
    assert applied > 180000
    print(
        len(records),
        "background shells",
        known,
        "mapped height or storeys",
        applied,
        "survey estimates",
        candidates - applied,
        "remaining without either",
    )


if __name__ == "__main__":
    fixtures()
    if "--synthetic" not in sys.argv:
        packed()
