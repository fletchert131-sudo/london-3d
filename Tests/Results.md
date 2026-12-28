# Local verification · 28 December 2026

## Presented frames

The packaged window ran on an Apple M5 Pro, macOS 26.6.2, with a 60 fps cap and a 2,200 × 1,237 Metal drawable. [LiveCheck](../Sources/Check.swift) reads the display timestamp for each presented frame. It ignores startup, the initial photo save and map capture for timing. The self-test uses a non-activating window. It simulates losing focus during the first flight. A normal flight still stops on losing focus. The test checked all ten map dots and labels, clicked a pin, flew to the Shard crown, changed the lighting, descended to London Bridge, rose manually, returned to the opening and played the full tour at night. It then flew to HMS Belfast and the Walkie Talkie and cycled back to sunset.

| Measurement | Recorded |
|---|---:|
| Presented frames | 3,399 in 56.63 seconds |
| Mean rate | 60.0 fps |
| Median and 95th percentile interval | 16.67 ms |
| Intervals over 33.4 ms | 0 |
| Longest interval | 25.00 ms |

One short run on a single machine cannot predict sustained battery or thermal behaviour. The interactive app lets the image settle and rests when idle. The measurement mode keeps presenting frames. The MP4 is a separate offline export.

## Flight safety

The packaged model has 1,017,116 triangles, of which 658,947 participate in collision. The [wall fixture](Wall.swift) checks crossing from both sides at speed, glancing approaches, a top edge and the ground. The [flight tests](FlightCheck.swift) also cover a zero-thickness roof, spatial grid seams, a 2.15 m alley and an acute corner. A test projects both pier faces onto the bridge axis and checks the 61 m opening at the waterline against the [National Transport Trust description](https://www.nationaltransporttrust.org.uk/heritage-sites/heritage-detail/tower-bridge-london). Direct approaches stopped at the Shard, Gherkin, 22 Bishopsgate, Walkie Talkie, HMS Belfast and Tower Bridge. All 59,644 faces in the three general roof materials have the collision flag.

The ten viewpoints passed a vertical approach test. All 90 directed journeys ran at 30, 60 and 120 Hz and with deliberately uneven input intervals ranging from 1 to 250 ms. The 360 flights used 1,476,206 intermediate clearance samples. No route needed an immediate switch. The seven tour shots also passed at 240 Hz. Tests checked taking over by drag, a full turn, pitch limits and the outer height restriction. The inspector shares the app’s closest-point code. These checks do not prove every free-flight path is clear.

## Packaging

Version 0.2 passed strict local signature verification. The fresh-window launcher rendered a separate 1,088 × 612 night view while the first version remained open. A freshly unpacked ZIP contained identical bundle files and rendered a 1,920 × 1,080 opening from outside the source directory. The export and all gallery stills used the same renderer. The gallery stills came from the unpacked app. Rebuilding from the saved map, outlines and cached Environment Agency tiles reproduced the horizon data, triangle pack, lighting map and terrain texture byte for byte. The H.264 tour decoded end to end at 1,920 × 1,080, 60 fps, 1,620 frames in 27 seconds. The app is signed locally and has not been notarised or released.
