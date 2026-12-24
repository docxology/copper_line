from pathlib import Path

import copper_line


def test_installed_package_ships_py_typed_marker():
    assert (Path(copper_line.__file__).parent / "py.typed").is_file()
