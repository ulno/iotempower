from __future__ import annotations

import subprocess
from pathlib import Path

from script_paths import bin_script


def _script_path() -> Path:
    return bin_script("create_system_template")


def find_system_folder(path: Path) -> Path | None:
    """Return the enclosing system folder (one containing system.conf)."""
    current = Path(path).resolve()
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if (candidate / "system.conf").is_file():
            return candidate
    return None


def find_iot_systems_root(path: Path) -> Path | None:
    """Return the nearest iot-systems folder containing path."""
    current = Path(path).resolve()
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if candidate.name == "iot-systems":
            return candidate
    return None


def create_template(path: Path, name: str | None = None) -> list[str]:
    command = ["bash", str(_script_path())]
    if name:
        command.append(name)
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        cwd=path,
    )
    return [result.stdout, result.stderr, result.returncode]
