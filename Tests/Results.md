# London 1.1 · local checks on 29 December 2026

## Flight and geometry

The [flight checks](FlightCheck.swift) exercised all 132 ordered pairs of the twelve viewpoints at 30, 60 and 120 Hz and with irregular frame times. All 528 routes passed with 2,750,755 clearance samples and zero instant changes. All nine existing tour shots were checked at 240 Hz. The checks include manual interruption, the edge altitude limit, a thin roof, a narrow alley and a sharp corner.

The mesh has 2,512,654 triangles, including 2,098,401 with collision. The 64,776,140-byte indexed file has 2,047,805 distinct XYZ positions. Truncation, a bad index and a nonfinite position were rejected. Rebuilding the mesh, lighting and leaf atlas from the supplied inputs reproduced all three files byte for byte.

* The eight portico columns and all four bus roofs stopped the camera. The four bus envelopes cleared nearby solids and both Bank vehicles stayed inside the kerbs including mirrors.
* The 6,400 Angel Court glass faces and 256 screen faces match the earlier Angel Court model. All eight approaches and the plant enclosure passed. The screen reaches 101 m.
* The Gherkin has 12,384 glass triangles, a 56.15 m maximum glass diameter and a 2.4 m lens. Tower Bridge has a 61 m gap at the waterline. Direct collision checks covered the Shard, Gherkin, 22 Bishopsgate, Walkie Talkie, HMS Belfast and Tower Bridge.

## Window and controls

On an Apple M5 Pro at 2,200 × 1,237 with the 60 fps cap, the [window test](../Sources/Check.swift) exercised the unpacked app, saved a photo, toggled the mesh, checked the twelve map points and labels and ran the tour. It visited both new viewpoints by key and map. The initial timing capture covered only 28.45 seconds. The repeat recorded the full timed interval below.

| Measurement | Repeat run |
|---|---:|
| Presented frames | 4,525 in 75.64 seconds |
| Mean rate | 59.8 fps |
| Median and 95th percentile interval | 16.67 ms |
| Intervals over 33.4 ms | 4 |
| Longest interval | 133.33 ms |

A separate [GPU test](Bench.swift) timed 24 frames per view after four warm-up frames on the same Mac. It measures the render commands, excluding window presentation. The Bank medians were 9.16 ms at sunset and 8.74 ms at night. The corresponding 95th percentiles were 9.33 and 8.86 ms. These short local runs do not predict performance on another Mac.

## Reproduction

Run from the repository root in zsh with the matching Xcode tools.

```sh
./check.sh
./build.sh
London.app/Contents/MacOS/London --live-check .build/window-check
swiftc -O -wmo -swift-version 5 Sources/{Flight,Render,Sky}.swift Tests/Bench.swift -o .build/bench
.build/bench
```

The unpacked app matched the build file for file and passed strict local signature verification. The app produced the Bank photograph in the README at 2,240 × 1,260. Photo views 11 and 12 worked, including the Bank mesh view. View 13 was rejected. The Mac download includes the code licence and separate map notices. It is signed locally without Apple notarisation.
