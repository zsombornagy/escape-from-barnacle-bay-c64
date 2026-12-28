#!/bin/sh
# Rebuild from editable inputs only. The checkout and its generated files
# stay untouched even when a generator fails halfway through.
set -eu
root=$(pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python3 - <<'PY'
from importlib.metadata import version
from pathlib import Path
for requirement in Path('requirements.txt').read_text().splitlines():
    package, expected = requirement.split('==')
    installed = version(package)
    if installed != expected:
        raise SystemExit(f'{package} {installed} installed, expected {expected}')
PY
python3 -m tests.test_import
cp -R Makefile content engine pipeline tests "$work/"
cd "$work"
mkdir data
make assets
make -B
diff -qr "$root/data" data
cmp "$root/barnacle.crt" barnacle.crt
echo "Generated files and cartridge match the checkout."
sha256sum barnacle.crt
make check
