#!/bin/zsh
set -euo pipefail
cd "${0:A:h}"
mkdir -p .build Gallery
swiftc -O -wmo -swift-version 5 Sources/{Flight,Render,Sky,Tour}.swift Tests/Capture.swift -o .build/capture
if [[ $# -gt 0 ]]; then
    .build/capture "$1"
    exit
fi
.build/capture | ffmpeg -loglevel error -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 60 -i - \
    -an -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -c:v libx264 -preset medium -crf 21 -movflags +faststart -metadata comment='Map © OpenStreetMap contributors, ODbL. Contains Environment Agency information. Procedural sky and materials.' -y Gallery/Flight.mp4
