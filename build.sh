#!/bin/zsh
set -euo pipefail
cd "${0:A:h}"
app=London.app/Contents
mkdir -p .build "$app"/MacOS "$app"/Resources/{Model,Sources}
swiftc -O -whole-module-optimization -swift-version 5 -target arm64-apple-macos26.0 Sources/*.swift -o .build/London -framework AppKit -framework Metal -framework QuartzCore
if [[ ! -e .build/London.icns || Tools/Icon.swift -nt .build/London.icns ]]; then
    swift Tools/Icon.swift .build/London.iconset
    iconutil -c icns -o .build/London.icns .build/London.iconset
fi
plutil -lint Sources/Info.plist
cp .build/London "$app"/MacOS/
cp Sources/Info.plist "$app"/
cp .build/London.icns "$app"/Resources/
cp Model/{map.json,city.bin,sky.hdr,backdrop.bin,lighting.bin} "$app"/Resources/Model/
cp Sources/City.metal "$app"/Resources/Sources/
codesign --force --sign - --timestamp=none London.app
codesign --verify --strict --deep London.app
