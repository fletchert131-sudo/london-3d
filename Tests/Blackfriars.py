"""Compile the app collision solver against a fresh set of bridge approaches."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

repo = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(repo / "Tools"))
import cubitt as c
import embankment as e
import numpy as np

rows = []


def path(name, x, y, z):
    rows.append(" ".join([name, *[str(round(v, 5)) for v in c.F.p(x, y, z)]]))


for y in [-3.54, -0.381, 2.541, 6.118]:
    for h in [1.917, 3.202]:
        for x in np.arange(-190, 60, 0.225):
            path("under" + str(y) + "_" + str(h), x, e.interp(x, e.UNDERPASS) + y, h)
for x in np.arange(-35, 48, 0.2):
    path(
        "pauls",
        x,
        e.interp(
            x,
            [(-37.7, 100.543), (-25.8, 101.8), (-21.3, 102), (16.3, 103), (56, 104.17)],
        ),
        1.905,
    )
for road, label in [(e.RAMP, "slip"), (e.BIKE, "slip_cycle")]:
    for x in np.arange(-173, road[-1][0] - 0.5, 0.239):
        path(label, x, e.interp(x, road), 1.936)
for j in range(7):
    for y in np.arange(-175, 164, 0.17):
        l, m, r = c.road(y)
        t = c.track(y)
        lanes = [
            0.5 * (c.west(y) + t - 1.98),
            t,
            l * 0.75 + m * 0.25,
            l * 0.25 + m * 0.75,
            m * 0.75 + r * 0.25,
            m * 0.25 + r * 0.75,
            0.5 * (r + c.EAST) + 1.713 * max(0, min(1, (8 - abs(y - 78.97)) / 5)),
        ]
        path("bridge" + str(j), lanes[j], y, 1.927 + c.grade(y))

assert len(rows) == 24568
with TemporaryDirectory() as tmp:
    target = Path(tmp) / "sweep"
    samples = Path(tmp) / "samples"
    samples.write_text("\n".join(rows))
    subprocess.run(
        [
            "swiftc",
            "-swift-version",
            "5",
            "-O",
            "-warnings-as-errors",
            "Sources/Flight.swift",
            "Tests/Underpass.swift",
            "-o",
            target,
        ],
        cwd=repo,
        check=True,
    )
    subprocess.run([target, samples], cwd=repo, check=True)
