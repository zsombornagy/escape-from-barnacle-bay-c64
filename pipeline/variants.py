"""Rebuild both alternate beach cartridges without touching the main build."""

from pathlib import Path
import tempfile
import shutil
import subprocess

for name in ("twilight", "afterglow"):
    with tempfile.TemporaryDirectory() as tmp:
        build = Path(tmp)
        shutil.copy("Makefile", build)
        shutil.copytree(
            "pipeline", build / "pipeline", ignore=shutil.ignore_patterns("__pycache__")
        )
        shutil.copytree(
            "engine", build / "engine", ignore=shutil.ignore_patterns("*.o")
        )
        (build / "content").symlink_to(
            Path("content").resolve(), target_is_directory=True
        )
        subprocess.run(["make", "barnacle.crt", "BEACH=" + name], cwd=build, check=True)
        shutil.copy(build / "barnacle.crt", name + ".crt")
