# Local verification · 27 December 2026

## Presented frames

The packaged window ran on an Apple M5 Pro, macOS 26.6.2, with a 60 fps cap and a 2,200 × 1,237 Metal drawable. [LiveCheck](../Sources/Check.swift) reads the display timestamp for each presented frame. It ignores startup, the initial photo save and map capture for timing. The test clicked a pin, flew to the Shard crown, changed the lighting, descended to London Bridge, rose manually, returned to the opening and played the tour.

| Measurement | Recorded |
|---|---:|
| Presented frames | 2,312 in 38.53 seconds |
| Mean rate | 60.0 fps |
| Median and 95th percentile interval | 16.67 ms |
| Intervals over 33.4 ms | 1 |
| Longest interval | 41.67 ms |

One short run on a single machine cannot predict sustained battery or thermal behaviour. The interactive app lets the image settle and rests when idle. The measurement mode keeps presenting frames. The MP4 is a separate offline export.

## Flight safety

The packaged model has 909,894 triangles, of which 457,551 participate in collision. The [wall fixture](Wall.swift) checks crossing from both sides at speed, glancing approaches, a top edge and the ground. The [flight tests](FlightCheck.swift) also cover a zero-thickness roof, spatial grid seams, a 2.15 m alley and an acute corner. Direct approaches stopped at the Shard, Gherkin and 22 Bishopsgate. All 39,669 faces in the three general roof materials have the collision flag.

The eight viewpoints passed a vertical approach test. All 56 directed journeys ran at 30, 60 and 120 Hz and with deliberately uneven input intervals ranging from 1 to 250 ms. The 224 flights used 1,056,545 intermediate clearance samples. No route needed an immediate switch. The five tour shots also passed at 240 Hz. Tests checked taking over by drag, a full turn, pitch limits and the outer height restriction. The inspector shares the app’s closest-point code. These checks do not prove every free-flight path is clear.

## Packaging

The app passed strict local signature verification. A freshly unpacked ZIP contained identical bundle files and rendered a 1,920 × 1,080 opening from outside the source directory. Two renders differed by one code value in one pixel. Rebuilding the scene from the saved map reproduced the bundled triangle pack byte for byte. The H.264 tour decoded end to end at 1,920 × 1,080, 60 fps, 1,260 frames. The app is signed locally and has not been notarised or released.
