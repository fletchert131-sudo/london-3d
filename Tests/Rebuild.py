"""Rebuild every borough in an empty directory and compare all supplied bytes.

Run with the project Python environment. Requires about 1 GiB of temporary
storage. This never writes to the source model.
"""

from pathlib import Path
import filecmp
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


def verify(project):
    with TemporaryDirectory(prefix="London-") as name:
        base = Path(name)
        shutil.copytree(
            project / "Tools",
            base / "Tools",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        (base / "Model").mkdir()
        for file in (project / "Model").glob("*.json*"):
            if file.name != "outer-fronts.json":
                shutil.copyfile(file, base / "Model" / file.name)
        subprocess.run(
            [sys.executable, "-B", "Tools/boroughs.py"], cwd=base, check=True
        )
        source = project / "Model/Outer"
        build = base / "Model/Outer"
        inventory = {
            p.name
            for p in source.iterdir()
            if p.is_file() and not p.name.startswith(".")
        }
        assert inventory == {p.name for p in build.iterdir()}
        failures = [
            p
            for p in sorted(inventory | {"../outer-fronts.json"})
            if not filecmp.cmp(source / p, build / p, shallow=False)
        ]
        assert not failures, failures
        print(
            len(inventory) + 1,
            "identical files including rooms, frontage records, glow and index",
        )


if __name__ == "__main__":
    verify(Path(__file__).resolve().parents[1])
