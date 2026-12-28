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
cp -R site/* barnacle.crt LICENSE _site/
clips=$(sha256sum site/loops/clips.js | cut -c1-16)
sed -i "s|loops/clips.js|loops/clips.js?v=$clips|" _site/animations.html
portraits=$(sha256sum site/portraits.png | cut -c1-16)
sed -i "s/portraits.png/portraits.png?v=$portraits/" _site/faces.html
studies=$(sha256sum site/scene-faces.js site/*-scene.png site/*-web.png site/pruitt-dock.png | sha256sum | cut -c1-16)
sed -i "s/scene-faces.js/scene-faces.js?v=$studies/" _site/faces.html
# The loader's production path expects a bundle. Use unmodified sources in loader order.
(cd _site/data && cat src/emulator.js src/nipplejs.js src/shaders.js src/storage.js src/gamepad.js src/GameManager.js src/socket.io.min.js src/compression.js > emulator.min.js && cp emulator.css emulator.min.css)
# EmulatorJS otherwise reuses any same-size cartridge with the same filename.
revision=$(sha256sum barnacle.crt | cut -c1-16)
cp barnacle.crt "_site/barnacle-$revision.crt"
sed -i "s/barnacle\.crt/barnacle-$revision.crt/g" _site/player.js
curl -fsSL --retry 3 https://registry.npmjs.org/marked/-/marked-15.0.12.tgz -o "$out/marked.tgz"
echo "39a847a896af15b2846f927da55d444619ea55a55c236e10333056474b793aaa  $out/marked.tgz" | sha256sum -c -
tar -xOf "$out/marked.tgz" package/lib/marked.esm.js > "$out/marked.mjs"
node publish.mjs "$out/marked.mjs"
sed -i "s/href=\"barnacle.crt\" download/href=\"barnacle-$revision.crt\" download=\"barnacle.crt\"/" _site/index.html
