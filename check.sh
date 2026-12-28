#!/bin/zsh
set -euo pipefail
cd "${0:A:h}"
mkdir -p .build
swiftc -swift-version 5 -O Sources/Flight.swift Tests/Wall.swift -o .build/wall
.build/wall
swiftc -swift-version 5 -O -wmo Sources/{Flight,Navigation,Render,Sky,Tour}.swift Tests/FlightCheck.swift -o .build/flight
.build/flight
swiftc -swift-version 5 -O Sources/Flight.swift Tests/Bridge.swift -o .build/bridge
.build/bridge
