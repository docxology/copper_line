"""Exercise an installed distribution, isolated from the checkout and dev extras."""

from datetime import date
from importlib.metadata import distribution
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import copper_line


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    fixture = Path(sys.argv[1]).resolve(strict=True)
    package = Path(copper_line.__file__).resolve(strict=True)
    check(
        package.is_relative_to(Path(sys.prefix).resolve()), "package is not installed in this env"
    )
    metadata = distribution("copper-line")
    check(metadata.version == copper_line.__version__, "installed and native versions disagree")
    check((package.parent / "py.typed").is_file(), "installed package lacks py.typed marker")
    requirements = metadata.requires or []
    check(all('; extra == "dev"' in row for row in requirements), "runtime has non-stdlib deps")
    native = copper_line.read_allocation(
        copper_line.load_declaration(fixture.read_text(encoding="utf-8")), as_of=date(2026, 11, 8)
    )
    expected = (copper_line.canonical_json(copper_line.report_to_data(native)) + "\n").encode()
    report = json.loads(expected)
    pool = report["pools"][0]
    check(report["complete"], "synthetic allocation should be complete")
    check((pool["known_exposure_lower"], pool["known_exposure_upper"]) == (7, 7), "exposure drift")
    check((pool["headroom_lower"], pool["headroom_upper"]) == (1, 1), "headroom drift")
    cli = Path(sys.executable).parent / (
        "copper-line.exe" if sys.platform == "win32" else "copper-line"
    )
    environment = {key: value for key, value in os.environ.items() if not key.startswith("PYTHON")}
    environment["PYTHONNOUSERSITE"] = "1"
    with tempfile.TemporaryDirectory(prefix="copper-consumer-") as directory:

        def run(*args):
            return subprocess.run(
                [str(cli), *map(str, args)],
                cwd=directory,
                env=environment,
                check=True,
                capture_output=True,
            ).stdout

        common = (fixture, "--as-of", "2026-11-08")
        check(run("report", *common) == expected, "console report differs from native API")
        module = subprocess.run(
            [sys.executable, "-I", "-m", "copper_line", "report", *map(str, common)],
            cwd=directory,
            env=environment,
            check=True,
            capture_output=True,
        )
        check(module.stdout == expected, "module report differs from console report")
        archive = Path(directory) / "archive.json"
        run("archive", *common, "--output", archive)
        check(run("replay", archive) == expected, "archive replay changed complete report")
        envelope = json.loads(run("envelope", *common))
        check(len(envelope) == 10, "envelope contract is not ten fields")
        check(
            envelope["report_ref"] == copper_line.report_digest(native),
            "envelope lost report identity",
        )

    print(
        json.dumps(
            {
                "python": sys.version.split()[0],
                "package": str(package),
                "version": metadata.version,
                "exposure": [7, 7],
                "headroom": [1, 1],
                "archive_replay": "exact",
                "envelope_report_ref": copper_line.report_digest(native),
            }
        )
    )


if __name__ == "__main__":
    main()
