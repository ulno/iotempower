import subprocess
from pathlib import Path

from script_paths import bin_script


def deploy_script(path: Path, name):
    script = bin_script("create_node_template")
    result = subprocess.run(
        ["bash", str(script),name],
        capture_output=True,
        text=True,
        cwd=path
    )
    return [result.stdout, result.stderr, result.returncode]