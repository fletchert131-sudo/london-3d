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
cp LICENSE "$app"/Resources/
cp .build/London.icns "$app"/Resources/
cp Model/{places.json,atlas.bin,london-0.png,london-1.png,london-2.png,royal.json,map.json,horizon.json,city.bin,city.xyz.bin,city.end.bin,city.faces.bin,city.more.bin,city.last.bin,city.tags.bin,west.json,north.json,howland.json,fleet.json,backdrop.bin,lighting.bin,leaves.bin,plane.bin,city-light.bin,crowns.bin,canopy.bin,fronts.bin,displays.bin,courses.bin,aggregate.bin} "$app"/Resources/Model/
mkdir -p "$app"/Resources/Model/Outer
cp Model/Outer/{index.json,*.bin} "$app"/Resources/Model/Outer/
cp Sources/*.metal "$app"/Resources/Sources/
if [[ -f "$app"/Resources/Model/sky.hdr ]]; then rm "$app"/Resources/Model/sky.hdr; fi
codesign --force --sign - --timestamp=none London.app
codesign --verify --strict --deep London.app
