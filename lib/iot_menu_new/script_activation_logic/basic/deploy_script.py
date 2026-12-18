import subprocess
from pathlib import Path

from script_paths import bin_script


def deploy_script(path: Path):
    script = bin_script("deploy")
    result = subprocess.run(
        ["bash", str(script)],
        capture_output=True,
        text=True,
        cwd=path
    )
    return [result.stdout, result.stderr, result.returncode]

