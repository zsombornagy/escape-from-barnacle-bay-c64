#!/bin/sh
set -eu
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
curl -fsSL --retry 3 https://registry.npmjs.org/@emulatorjs/emulatorjs/-/emulatorjs-4.2.3.tgz -o "$out/runtime.tgz"
echo "8033a18a3398cae5efd7a4c12a633b10672435977290959633d671365b589639  $out/runtime.tgz" | sha256sum -c -
tar -xzf "$out/runtime.tgz" -C "$out" package/data package/LICENSE
mkdir -p _site
cp -R "$out/package/data" _site/
cp "$out/package/LICENSE" _site/data/
cp site/* barnacle.crt LICENSE _site/
# The loader's production path expects a bundle. Use unmodified sources in loader order.
(cd _site/data && cat src/emulator.js src/nipplejs.js src/shaders.js src/storage.js src/gamepad.js src/GameManager.js src/socket.io.min.js src/compression.js > emulator.min.js && cp emulator.css emulator.min.css)
