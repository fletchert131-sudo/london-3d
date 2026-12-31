"""Verify the residential renderer's compact wall convention on the shipped bytes."""

import gzip
import json
import sys
from pathlib import Path

import numpy as np

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base / "Tools"))
from homes import FIRST, LAST, MIN_ROW, ROW, ROW_END, WALL

model = base / "Model"
outer = model / "Outer"


def domestic(tags):
    keys = (tags >> 8) & 65535
    single = (keys >= FIRST) & (keys < LAST)
    terrace = (keys >= ROW) & (keys < ROW_END)
    return ((tags & 255) == WALL) & (single | terrace)


def verify_rows(long_fronts):
    # Match the actual directed outside edges to the source map. Stream the
    # building list so a residential check need not hold the whole city in RAM.
    def buildings():
        with gzip.open(model / "districts.json.gz", "rt", encoding="utf8") as stream:
            buf = stream.read(65536).split('"buildings":[', 1)[1]
            decoder = json.JSONDecoder()
            start = 0
            while True:
                if start > len(buf) - 65536:
                    buf = buf[start:] + stream.read(262144)
                    start = 0
                try:
                    row, end = decoder.raw_decode(buf, start)
                except json.JSONDecodeError:
                    extra = stream.read(262144)
                    if not extra:
                        raise
                    buf, start = buf[start:] + extra, 0
                    continue
                yield row
                if end == len(buf):
                    buf += stream.read(1)
                if buf[end] == "]":
                    return
                assert buf[end] == ","
                start = end + 1

    ids = set()
    for row in buildings():
        ring = row[1][0]
        for j, b in enumerate(ring):
            edge = (tuple(ring[j - 1]), tuple(b))
            if edge not in long_fronts:
                continue
            tagged = long_fronts.pop(edge)
            assert tagged == (row[4] == "terrace"), row[0]
            if tagged:
                assert row[0] not in ids
                ids.add(row[0])
    assert not long_fronts
    assert len(ids) == 1935
    print(len(ids), "long frontages on mapped terraces")


def check():
    tags = np.memmap(model / "city.tags.bin", dtype="<u4", mode="r")
    for i in range(0, len(tags), 1000000):
        assert not domestic(tags[i : i + 1000000]).any()
    walls = doors = bays = 0
    long_fronts = {}
    pending = None
    for name, vertices, count in json.loads((outer / "index.json").read_text()):
        p = np.memmap(outer / name, "<f4", "r", 16, shape=(vertices, 3))
        ii = np.memmap(outer / name, "<u4", "r", 16 + 12 * vertices, shape=(count, 3))
        t = np.memmap(
            outer / name, "<u4", "r", 16 + 12 * (vertices + count), shape=(count,)
        )
        if name.startswith("casements-"):
            # One backing box (202) and one glass box (201) per pane.
            # The two cheeks and centre must all use the same room key.
            material = t & 255
            glass = t[material == 201]
            assert len(glass) == np.count_nonzero(material == 202)
            groups = glass.reshape(-1, 3 * 12)
            assert np.all(groups == groups[:, :1])
            bays += len(groups)
        selected = domestic(t)
        if name == "prima-00.bin":
            # These houses keep their original recessed side and rear walls.
            # Test their winding, materials and collision as for the main fabric.
            assert pending is None and np.count_nonzero(selected) == 162
            assert ((t[selected] >> 8) & 65535 < FIRST + 200).all()
        elif not name.startswith("fabric-"):
            assert not np.any(selected), name
            continue
        # The first triangle is lower left, lower right, upper right.
        # The second is lower left, upper right, upper left. Crucially,
        # either triangle provides the full horizontal span and eave.
        for start in range(0, count, 250000):
            sl = slice(start, start + 250000)
            mask = selected[sl]
            q = p[ii[sl][mask]]
            tags = t[sl][mask]
            if pending is not None:
                q = np.concatenate([pending[0], q])
                tags = np.concatenate([pending[1], tags])
                pending = None
            if len(q) % 2:
                pending = q[-1:].copy(), tags[-1:].copy()
                q, tags = q[:-1], tags[:-1]
            one, two = q[::2], q[1::2]
            assert np.array_equal(tags[::2], tags[1::2])
            assert (tags >> 24 == 1).all()
            assert np.array_equal(one[:, 0], two[:, 0])
            assert np.array_equal(one[:, 2], two[:, 1])
            assert np.array_equal(one[:, 0, :2], two[:, 2, :2])
            assert np.array_equal(one[:, 1, :2], one[:, 2, :2])
            assert np.array_equal(one[:, 0, 2], one[:, 1, 2])
            assert np.array_equal(one[:, 2, 2], two[:, 2, 2])
            assert (one[:, 0, 2] <= 0).all() and (one[:, 2, 2] >= 2.6799).all()
            width = np.linalg.norm(one[:, 1, :2] - one[:, 0, :2], axis=1)
            front = (((tags[::2] >> 8) & 65535) - FIRST) >= 200
            assert (width > 0.001).all() and (width[front] >= 3.498).all()
            keys = (tags[::2] >> 8) & 65535
            grouped = (keys >= ROW) & (keys < ROW_END)
            long = front & (width >= MIN_ROW)
            assert not (grouped & ~long).any()
            points = np.round(one[long, :2, :2].astype(float), 2)
            for (a, b), is_row in zip(points, grouped[long]):
                edge = (tuple(a), tuple(b))
                assert edge not in long_fronts
                long_fronts[edge] = is_row
            walls += len(one)
            doors += int(front.sum())
    assert pending is None and walls > 900000 and doors > 200000
    verify_rows(long_fronts)
    assert bays > 0
    print(bays, "canted bays with a shared room light")
    print(
        walls, "residential walls,", doors, "street-facing bays with aligned entrances"
    )


if __name__ == "__main__":
    check()
