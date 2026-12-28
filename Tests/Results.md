# Local verification · 28 December 2026

## Presented frames

The London 1.0 window from a freshly unpacked ZIP ran on an Apple M5 Pro, macOS 26.6.2, with a 60 fps cap and a 2,200 × 1,237 Metal drawable. [LiveCheck](../Sources/Check.swift) reads the display timestamp for each presented frame. It ignores startup, the initial photo save and map capture for timing. The self-test uses a non-activating window. It simulates losing focus during the first flight. A normal flight still stops on losing focus. The test toggled the mesh twice, checked all ten map dots and labels, clicked a pin, flew to the Shard crown, changed the lighting, descended to London Bridge, rose manually, returned to the opening and played the full tour at night. It then flew to HMS Belfast and the Walkie Talkie and cycled back to sunset.

| Measurement | Recorded |
|---|---:|
| Presented frames | 3,819 in 63.63 seconds |
| Mean rate | 60.0 fps |
| Median and 95th percentile interval | 16.67 ms |
| Intervals over 33.4 ms | 0 |
| Longest interval | 25.00 ms |

One short run on a single machine cannot predict sustained battery or thermal behaviour. The interactive app lets the image settle and rests when idle. The measurement mode keeps presenting frames. The MP4 is a separate offline export.

[Bench](Bench.swift) separately measured GPU execution times for eight moving views at sunset and night at the same 2,200 × 1,237 resolution. It discards the first four frames and sorts the next 24. The view through the trees at Fenchurch was the heaviest. Its 95th percentile was 9.78 ms at sunset and 8.55 ms at night. A repeat gave 10.82 ms and 8.85 ms respectively. GPU timing excludes presentation, input and scheduling. To repeat after building, run the following in the project directory.

```sh
swiftc -O -wmo Sources/{Flight,Render,Sky}.swift Tests/Bench.swift -o .build/bench
.build/bench
```

## Flight safety

The packaged model has 2,142,068 triangles, of which 1,778,663 participate in collision. The [wall fixture](Wall.swift) checks crossing from both sides at speed, glancing approaches, a top edge and the ground. The [flight tests](FlightCheck.swift) also cover a zero-thickness roof, spatial grid seams, a 2.15 m alley and an acute corner. A test projects both pier faces onto the bridge axis and checks the 61 m opening at the waterline against the [National Transport Trust description](https://www.nationaltransporttrust.org.uk/heritage-sites/heritage-detail/tower-bridge-london). Direct approaches stopped at the Shard, Gherkin, 22 Bishopsgate, Walkie Talkie, HMS Belfast and Tower Bridge. All 45,220 faces in the three general roof materials have the collision flag.

The ten viewpoints passed a vertical approach test. All 90 directed journeys ran at 30, 60 and 120 Hz and with deliberately uneven input intervals ranging from 1 to 250 ms. The 360 flights used 1,476,206 intermediate clearance samples. No route needed an immediate switch. The nine tour shots also passed at 240 Hz. Tests checked taking over by drag, a full turn, pitch limits and the outer height restriction. The inspector shares the app’s closest-point code. These checks do not prove every free-flight path is clear.

## Shape and lighting

The exported Gherkin has 12,384 glass triangles over 86 bands. Its widest glass diameter is 56.15 m, with a 2.4 m lens at the top. The measurements cover the generated envelope, not a survey of the finished building. The model includes 1,150 tree positions, 195,576 leaf sprays and 216,832 solid trunk and branch triangles. The tests distinguish the decorative foliage from solid geometry.

For a lighting check, a disposable copy of the material shader suppressed window emission in both the direct and reflected views. The street lights, bridge, Gherkin entrance structure, floodlights and riverbanks still read at night. The main office silhouettes remain deliberately dark. No disabled lights are shipped.

## Packaging

The fresh build and its unpacked ZIP matched file for file. The 1.0 route check cleared the centre of Tower Bridge at road height and stopped against the masonry on two deliberately obstructed paths. Its edge test preserved the outer altitude limit.

### Earlier 0.3 asset checks

The local signature passed strict verification, and the unpacked app matched the build file for file. Its gallery captures include daylight, sunset, dusk and night at 1,920 × 1,080. The fresh-window launcher produced a 1,088 × 612 Gherkin night image. The saved maps, horizon geometry inputs, terrain grid and navigation sources are unchanged from version 0.2. Regenerating the triangle pack, light field and leaf data in isolation reproduced all three byte for byte. The package includes no photographic sky or façade imagery. The H.264 tour decoded end to end at 1,920 × 1,080, 60 fps, 2,040 frames in 34 seconds. The application is signed locally and has no Apple notarisation.
