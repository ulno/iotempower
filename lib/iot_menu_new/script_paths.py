from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BIN = REPO_ROOT / "bin"


def bin_script(name: str) -> Path:
    return BIN / name
