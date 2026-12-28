"""Rebuild both alternate beach cartridges without touching the main build."""
from pathlib import Path
import tempfile
import shutil
import subprocess
import sys

for name in ('twilight','afterglow'):
    with tempfile.TemporaryDirectory() as tmp:
        build=Path(tmp)
        for src in ('Makefile','pack.py','beach.py','ending.py','depth.py','convert.py','world.py','cast.py','faces.py','lighting.py','jungle.py','animate.py','motion.py'):
            shutil.copy(src,build)
        shutil.copytree('engine',build/'engine',ignore=shutil.ignore_patterns('*.o'))
        shutil.copytree('data',build/'data')
        (build/'content').symlink_to(Path('content').resolve(),target_is_directory=True)
        subprocess.run([sys.executable,'convert.py','--beach',name],cwd=build,check=True)
        subprocess.run(['make','barnacle.crt'],cwd=build,check=True)
        shutil.copy(build/'barnacle.crt',name+'.crt')
