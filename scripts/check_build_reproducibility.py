"""Build twice from one clean commit and verify deterministic distribution contents."""

import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import zipfile


def source_date_epoch() -> str:
    configured = os.environ.get("SOURCE_DATE_EPOCH")
    if configured:
        return configured
    value = subprocess.run(
        ["git", "show", "-s", "--format=%ct", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    return value


def build(outdir: Path, epoch: str) -> tuple[Path, Path]:
    environment = {**os.environ, "SOURCE_DATE_EPOCH": epoch}
    subprocess.run(
        [sys.executable, "-m", "build", "--no-isolation", "--outdir", str(outdir)],
        check=True,
        env=environment,
    )
    wheels = sorted(outdir.glob("*.whl"))
    sdists = sorted(outdir.glob("*.tar.gz"))
    if len(wheels) != 1 or len(sdists) != 1:
        raise RuntimeError(f"expected one wheel and one sdist in {outdir}")
    return wheels[0], sdists[0]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def archive_contents(path: Path) -> dict[str, bytes]:
    if path.name.endswith(".whl"):
        with zipfile.ZipFile(path) as archive:
            return {name: archive.read(name) for name in archive.namelist()}
    with tarfile.open(path, "r:gz") as archive:
        return {
            member.name: archive.extractfile(member).read()
            for member in archive.getmembers()
            if member.isfile()
        }


def main() -> int:
    if sys.prefix == sys.base_prefix:
        print("ERROR: run inside a synced development environment", file=sys.stderr)
        return 2
    epoch = source_date_epoch()
    with tempfile.TemporaryDirectory(prefix="copper-repro-") as directory:
        first = Path(directory) / "first"
        second = Path(directory) / "second"
        first.mkdir()
        second.mkdir()
        first_wheel, first_sdist = build(first, epoch)
        second_wheel, second_sdist = build(second, epoch)
        if sha256(first_wheel) != sha256(second_wheel):
            print("ERROR: wheel bytes differ between clean builds", file=sys.stderr)
            return 1
        if archive_contents(first_sdist) != archive_contents(second_sdist):
            print("ERROR: sdist file contents differ between clean builds", file=sys.stderr)
            return 1
        print(
            f"Wheel bytes are identical ({sha256(first_wheel)}). "
            "Sdist member contents are identical; tar metadata timestamps remain build-time."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
