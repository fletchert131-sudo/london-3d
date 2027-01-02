# London 1.25 · North Quay and the Thames

See [North Quay](NorthQuay.md), [the river approaches](Riverlight.md) and [the Trinity streets](Trinity.md). The complete model passed clearance checks at 41 landmark positions, 801 street positions and on 6,560 flight routes. These checks do not measure resemblance to the real buildings or predict performance on another Mac.

# London 1.24 · Elephant and Castle to Waterloo

The [tower study](Elephant.md) and [Southwark streets](BoroughDepth.md) describe the extent of the reconstruction. The complete model passed checks at 41 landmark positions, 801 street positions and on 6,560 flight routes. Geometry and clearance checks cannot establish photographic accuracy or predict interactive performance on another Mac.

# London 1.23 · Camden

The [street register](Camden.md) describes the new study. The complete model passed all 41 landmark and 787 street positions and 6,560 flight routes. Coverage tests cannot establish the accuracy of a reconstruction or predict manual performance on another Mac.

# London 1.22 · City and Fulham

The [street register](Broadway.md) describes the new study. The complete model passed all 41 landmark and 781 street positions and 6,560 flight routes. Coverage tests cannot establish the accuracy of a reconstruction or predict manual performance on another Mac.

# London 1.21 · Market Streets

The [street register](Merchants.md) records the study around Fenchurch Street. All 41 landmark and 777 street positions cleared in the complete model. The flight checks covered 6,560 routes. These tests check access and continuity. They cannot establish the accuracy of a reconstruction or predict how turning will feel on another Mac.

# London 1.20 · City Atlas

The [reconstruction register](CityAtlas.md) covers the street and river studies. The model has 57,278,174 triangles. All 41 landmark and 777 street cameras cleared at daylight and dusk. Rebuilding the outer city from the included data reproduced all 100 tested files byte for byte.

At a 2,200 × 1,422 drawable size in a small background window, 103 automated routes reached a median 120 fps on an M5 Pro. On a 28-route repeat the slowest was 109.56 fps, with one 37.5 ms pause. First turns and some gardens remain expensive. On a separate 127-route offscreen comparison at a fixed trace width of 1,606, 95th-percentile GPU time rose from 6.47 ms in 1.19 to 6.97 ms in 1.20 over 14,986 frames each. These figures cannot predict manual flight on another Mac.

# London 1.19 · Kilburn

The [High Road](Kilburn.md) adds 37 views to the Neighbourhoods build. There are now 41 map pins and 425 other views. The 13 plots replace 186 generic faces. The crossing replaces 66 faces. The new section has 55,414 triangles for a net increase of 55,162, bringing the city to 52,013,767. All 466 cameras cleared at day and dusk. The navigation checks covered 6,560 routes and 96,966,358 clearance samples.

Offscreen movement testing compared 262 matched turns and flights on the Neighbourhoods build and this version on the same Mac. At a trace width of 1,606 pixels, the 95th percentile of GPU time across 30,916 frames per version was 8.839 ms before and 7.929 ms after. Individual routes varied in both directions. Neither run exceeded 16.67 ms of GPU time. These figures exclude input latency and presentation. Other work on the Mac may affect them.

## Neighbourhoods before Kilburn

The [new street studies](Boroughs.md) sit within the existing London boundary. The packed model has 51,958,605 triangles, 41 map pins and 388 street views. A second build matched all 57 outer sections, supporting files and the view directory. All 6,560 route checks passed with 96,966,358 clearance samples. Daylight and dusk comparisons cover all 429 positions, with 91 further night views. The packed shop checks cover 14,821 original rooms and separate checks on the rebuilt Double Standard frontage. The new tests also cover the [forecourts](Forecourts.py), [residential walls](Residential.py), [short links and Stockwell taper](Footways.py), [paths at Liberty Square](Liberty.py) and [Holland Park café landing](Cafe.py).

On the M5 Pro, 148 matched tracks used the same camera inputs at 2,200 × 1,237 output and a moving grid of 1,606 × 903. Each run measured 17,464 moving GPU frames after the first six frames of each track. The 95th percentile rose from 4.824 ms on 1.18 to 6.211 ms in the preview. The maxima were 6.252 and 7.889 ms. The earlier model blocked the Double Standard camera, so it was excluded from this comparison.

A separate suite of drags and flights recorded 22,446 offscreen frames, with a maximum GPU time of 8.477 ms. Twelve six-second display samples at 1,104 × 622 pixels averaged 118.5–120 fps per sample. The maximum interval between valid timestamps was 16.67 ms. Eleven invalid timestamps were excluded. These short, small-window tests do not establish sustained full-screen performance or end-to-end input latency.

## London 1.18 · Boroughs

See the [borough references](Boroughs.md) for the full city, including the Wimbledon grounds, Barnes Green, three offices and two winter gardens at Heron Quays, and the match-day approach to Craven Cottage. The combined scene has 50,321,849 triangles, 41 map pins, 333 additional views and 30 starting points in the new directory.

The route suite covered 6,560 flights and 96,966,358 clearance samples. The 374 views were checked in daylight and dusk, with 36 further night views. All 14,822 generated storefronts passed the test against the motor and service roads.

On the M5 Pro, seven six-second runs at 1,104 × 622 pixels delivered 119.8–120 fps. One invalid timestamp was excluded. The largest measured interval was 16.67 ms. The 12,876 separate offscreen samples at a motion grid of 1,606 × 903 for 2,200 × 1,237 output reached 7.744 ms of GPU time. These tests do not establish sustained full-screen performance or input latency.

## London 1.17 · Praed Street

The 25,756,411 triangles include a detailed [block on Praed Street](Praed.md). There are 41 map destinations and 136 street cameras. The 6,560 flight tests and nine tour shots passed. The camera clears the 23.5 m pavement every 5 cm both ways.

Two M5 Pro runs turning through the 12 new views each measured 2,088 offscreen GPU frames at 2200 × 1237. The medians were 8.30 and 8.38 ms. The first run had two samples above 16.67 ms with a maximum of 24.55 ms. The repeat had none. These measurements exclude input latency and frame presentation.

## London 1.16 · Hyde Park, Paddington and Victoria

The complete model has 25,663,436 triangles, 41 map destinations and 124 street cameras. The 6,560 flight tests and nine tour shots passed. The [street tests](Elevations.md) cover six individually modelled buildings and 29 marked stops. The camera passed through Angela Hooper Place, Thirleby Road and the two service drives tested at eye height.

On an M5 Pro, 2,958 offscreen turning samples in the last 17 views at 2200 × 1237 took a median 6.335 ms on the GPU. The 95th percentile was 7.973 ms and the longest sample took 10.910 ms. Display timing and input latency can differ.

## London 1.15 · Western towers and streets

The model contains 24,885,561 triangles. All 6,560 flight tests passed across 41 destinations, along with 107 street cameras and nine tour shots. The [scenery checks](Scenery.md) sample 13 areas. The packed paint tests found no overlap between the new lane dividers or arrows and the tested crossing and yellow markings. All 456 tested bollards, 234 planters and 147 lamps meet the paving.

On an M5 Pro the approved preview rendered 2,610 offscreen GPU samples during turns in the 15 new views, in daylight and dusk. Median GPU time was 5.876 ms, p95 was 11.470 ms and the longest sample took 39.721 ms. 83 samples exceeded 16.67 ms. This measures GPU work only. Display intervals and input latency may vary.

## London 1.14 · Knightsbridge

The city contains 24,352,980 triangles within the same bounds. Tests cover 41 map destinations, 92 street views and nine tour shots. All 6,560 directed flight tests passed at 30, 60 and 120 Hz and variable timing. None required an instant change of position. The previous 407 crossings remain in place.

On an M5 Pro, two scripted runs per version on Brompton Road used a small inactive window rendering at 2,200 × 1,500. Across about 26 seconds per version, 1.14 averaged 85.52 displayed frames per second against 79.96 in 1.13. At display, the median age of the most recent drag event fell from 22.88 to 18.50 ms. Results varied between runs. Intervals above 25.1 ms increased from 15 to 21. The worst interval rose from 38.04 to 48.54 ms. These figures exclude hardware input latency. Stutters remain possible.

## London 1.13 · Streets and gardens

The same 41 map destinations now share a model of 21,546,619 triangles. All 75 street cameras, nine tour shots and 6,560 flights passed. Each directed flight was tested at 30, 60 and 120 Hz and with variable timing. None used an instant replacement.

On an M5 Pro with a 2,200 × 1,500 render target, scripted turns and forward flight across street and landmark routes averaged 89.10 frames per second in the detail preview, up from 86.77 in 1.12. Gaps over 25.1 ms fell from 13 to seven. Four intervals exceeded 33.4 ms, up from zero. The seven long gaps occurred during pauses. The median age of the most recent drag event at presentation rose from 29.97 ms to 33.25 ms. Its 95th percentile fell from 36.81 ms to 35 ms.

The final change pauses new still refinements for up to 180 ms between a press and the first movement or release. In a separate test of 60 starts per version against the preceding preview (6b3308c), the median delay to the first displayed turn fell from 28.64 to 26.78 ms and the 95th percentile from 45.47 to 34.47 ms. The worst start still took 50.74 ms. These are synthetic inputs in an instrumented window, excluding hardware input delay. Timing depends on view, display and load.

## London 1.12 · Royal London

The model contains 17,146,988 triangles. The 41 destinations give 1,640 directed flights, each tested at 30, 60 and 120 Hz and with variable timing. All 6,560 flights passed with no instant replacements. All 61 street cameras and the nine tour shots passed.

The approved build was tested on an M5 Pro at 1,104 × 622. A 36-second sequence of turns and forward taps across six locations averaged 94.11 frames per second. The 95th percentile gap was 20.83 ms. Ten gaps exceeded 33.4 ms and the largest was 45.83 ms. The smaller window limits the conclusion. Stutters can still occur, particularly in larger views.

## Strand study · 30 December 2026

An earlier intermediate model added six camera positions inside the existing boundary. Its 14,211,311 triangles include the two theatres, 80 Strand frontage and 26 other mapped plots. All 34 street positions and 3,720 route checks passed. The six source map files are unchanged.

## Manual movement

The same scripted input was passed to the public and preview pilots. At a height of 120 m, both reached 49.8 m/s. After 33 ms of forward input the preview reached 91.5% of that speed against 79.8% in 1.11. At 33 ms after release it retained 2.4% against 8.2%. The total stopping distance decreased from 0.66 m to 0.44 m at this speed. Both 60 and 120 Hz gave the same results. Precision mode retains its old response.

For 240 pointer deltas alternating with short and long draws at 120 Hz, 478 of 480 simulated heading samples changed, up from 240. The start and reversal remain immediate. This checks camera logic. Display and device latency are separate.

## Limits

A held input can now resume once a busy render and its replacement surface are ready. Continuous turns follow display ticks. GPU budgeting includes time waiting for execution. Trials with two display buffers and retries on every missed draw gave inconsistent results, so neither is enabled.

Desktop performance remains open. During successive runs with changing Mac load, the two public 36-second turn trials produced 119.83 and 81.54 distinct frames per second. A later test of this movement code, before switching the replay window to one desktop, recorded 44.60 frames per second and 42.28 ms median response to 30 synthetic drags. There is no evidence of a general frame rate gain. Physical trackpad latency was not measured.

Use the hidden controls replay for routine verification. It consumes no desktop space and reports no frame timing. When a presentation measurement is needed, keep the timing window on one desktop behind normal work. Record visibility and load. Never force it onto other Spaces.

---

# London 1.11 · Tower lights · 30 December 2026

Measurements use the approved tower preview. The public build opens at the Shard. The 31 pins and city bounds match 1.10. The model has 14,216,211 triangles. All seven outputs of the geometry generator matched a clean rebuild. The separate backdrop matches 1.10. All 28 street cameras and 3,720 journeys passed, with 42,480,845 clearance samples. The new checks cover the eight local materials, the gallery luminaires, the first movement after rest, a sustained overload and its recovery.

## Resuming a turn

The M5 Pro ran both builds in a 2200 × 1237 window. A temporary harness delivered 30 isolated synthetic drags to the app’s mouse handler across six viewpoints. Each event arrived 42–70 ms after the eighteenth settled frame. It timed the first positive presentation callback for a frame submitted after the event. The test measures software and display timing from that handler. Physical trackpad delay is outside this test. Since the preview spreads out refinement samples, the eighteenth frame arrives later in wall time. This compares equivalent sample counts.

| Build | Median | 95th percentile | Maximum |
|---|---:|---:|---:|
| 1.10 | 29.12 ms | 39.59 ms | 47.91 ms |
| Tower preview | 22.65 ms | 40.21 ms | 40.28 ms |

In a separate 36-second run, a 60 Hz synthetic drag stream, reversals and short forward taps produced 92.62 distinct displayed frames and 72.51 changes in heading per second. The longest interval was 31.88 ms. Two earlier 1.10 runs ranged from 111.12 to 119.33 frames per second. A subsequent back-to-back repeat delivered 119.86 and 119.89 frames per second for 1.10 and this version respectively, with 116.13 and 116.35 changes in heading per second. There is no demonstrated continuous-flight speedup. Screen cadence and system load varied. Tail latency and sustained turns remain open issues.

The app prepares one drawable ahead, samples the camera at draw time and can restart quickly after 12 settled frames. The remaining full-size refinement samples run at most once per 32 ms during normal use. Moving resolution can fall briefly to 1,100 pixels across on this display under severe load. Stills, mesh mode and photos continue to use their full requested resolution.

## Previous release measurements

# London 1.10 · Fitzrovia · 30 December 2026

These measurements use the approved Fitzrovia preview. The public build opens at the Shard. The model has 14,025,866 triangles. Five mesh parts total 352,413,624 bytes. A fresh extract reproduced north.json. Regeneration reproduced the five parts, leaf atlas and lighting byte for byte. All four prior input files and all tagged Shard and Gherkin triangle positions and flags matched 1.9.

The full check passed 3,720 flight checks across 930 directed routes and four timing schedules with 42,480,845 clearance samples. All 22 street cameras passed, including 31 road segments in both directions between Charing Cross Road and Howland Street. The installed window exercised the BT Tower map pin, apostrophe shortcut, all 22 Tab views, prior controls and tour. Its 191.23 seconds covered 19,157 displayed frames at 2200 × 1237 on an M5 Pro. The median interval was 8.33 ms, p95 was 16.67 ms, ten exceeded 33.4 ms and the maximum was 41.67 ms.

## Turning and flight

Each 36-second replay used the same six starting views, 60 synthetic drags per second through the mouse handler, short forward taps and frequent reversals. All three ran in visible windows on the same machine. Distinct directions count displayed heading changes within each view, excluding camera jumps. The frame rate counts distinct positive presentation times. These measure different things.

| Run in order | Displayed frames/s | Heading changes/s | Repeated headings | Longest gap |
|---|---:|---:|---:|---:|
| Preview A | 119.68 | 116.09 | 124 | 25.00 ms |
| Public 1.9 | 113.04 | 59.83 | 1,907 | 25.00 ms |
| Preview B | 116.30 | 112.18 | 143 | 16.67 ms |

The preview splits a consistent turn across two frames only when the time between input samples is longer than a frame. It never advances past the input. The first sample and reversals are applied directly. A repeated step can finish one refresh later. This test does not establish a doubling in frame rate or an improvement to physical input latency.

From idle, 30 synthetic single drags per build gave a median handler-to-display time of 16.14 ms in 1.9 and 16.57 ms in the preview. The 95th percentiles were 19.84 and 23.36 ms. These figures exclude hardware latency. Flight reaches 90% speed in about 48 ms and sheds 90% in about 31 ms in normal mode. Slow mode retains more gentle acceleration. The motion test passed recovery to native resolution for still views, mesh and saved photos. Occasional hitches remain.


A separate replay at Charing Cross Road, Foyles, Centre Point, the Fitzroy Tavern, Goodge Street and BT Tower displayed 118.33 fps with 114.79 changes in heading per second. The longest interval was 16.67 ms. These particular views are new to the preview.

# London 1.9 · London streets · 30 December 2026

London 1.9 adds eleven street shortcuts but keeps the thirty landmark flights and existing limits. All 3,480 directed flight tests passed 37,971,010 clearance samples. Nine tour shots and 38 street segments passed, including both directions through the market. The mesh has 12,995,291 triangles. The four indexed mesh files total 324,772,560 bytes. A fresh regeneration matched those files, the lighting field and the leaf atlas byte for byte.

On this M5 Pro at 2200 × 1237, a 72-second replay used twelve views, timed turns, taps of the forward and reverse keys, alternating daylight and dusk and no screenshot capture. London 1.8 displayed 7,983 distinct frames in 71.98 seconds (110.9 fps). London 1.9 displayed 8,421 in 71.96 seconds (117.0 fps). Neither run had a display interval above 33.4 ms. The longest interval increased from 16.67 to 30.14 ms. These two replays start each view from the same coordinates. Different acceleration and collisions affect the path after that.

The renderer responds to sustained GPU pressure using the refresh rate of the display. On demanding moving views this can soften detail and increase lighting noise briefly. Still views, mesh inspection and saved photos return to full resolution. Frame pacing varies with other work on the machine.

Reversing the order of the two 72-second runs gave 107.32 fps in 1.9 and 104.73 fps in 1.8, with maximum gaps of 31.89 and 37.06 ms. In separate tests the median time from a single synthetic drag after rest to its first displayed frame fell from 21.32 to 20.56 ms. Each test returned 29 valid timestamps for 30 drags. This excludes hardware latency. Occasional pauses remain.

## London 1.8 · London in detail · 30 December 2026

The model contains 12,582,396 triangles. The four mesh files total 314,310,376 bytes. Two builds of the approved geometry produced identical mesh, lighting and foliage files. All 3,480 directed flights passed 37,971,010 clearance samples, and all nine tour shots passed at 240 Hz.

On an M5 Pro at 2200 × 1237, an interrupted-drag test covered 783 moving frames across nine sites. GPU time at the 95th percentile fell from 15.717 ms in 1.7 to 10.372 ms in 1.8. The renderer switched resolution 180 times during those drags in 1.7 and zero times in 1.8. [Response.swift](Response.swift) also checks braking and full-resolution recovery.

A separate 24-second comparison replayed the same timed controls through six views. The windows averaged 59.2 and 100.3 displayed frames per second respectively. That is one run per build, and does not measure input latency. Hitches remain possible. A longer preview run returned an incomplete set of display timestamps, including a 5.835-second gap. A diagnostic repeat covering 185 seconds recorded a maximum gap of 167 ms with a longest GPU execution of 21.1 ms. The preview opened at St Paul’s. The public app opens at the Shard.

The checks below describe previous releases.

## London 1.7 · The Strand to Westminster · 29 December 2026

The public app opens at the Shard. The preview used for these tests opened at Parliament at dusk. Both use the same model and renderer. All 5,552,912 approved London 1.6 faces were compared in order, including positions, materials, seeds and collision data. They are unchanged. The extension adds 6,282,308 faces. The mesh now holds 11,835,220 triangles in four files totalling 295,840,064 bytes. Two runs produced identical geometry, lighting, leaves and map data. The executable and both locally signed app configurations reproduced from a clean source archive.

- All 3,480 directed flights passed at 30, 60 and 120 Hz and irregular frame intervals, covering 37,889,869 clearance samples and every approach. The original nine tour shots passed at 240 Hz. All keyboard destinations, pin and map selections and the photo control passed in the app window.
- A street check first found a bus and a church corner in the way. After correcting the road alignment and parking, a 2.49 km route from Temple Bar along Whitehall to Westminster Bridge passed in both directions at 2.09 m. Both 1.09 km Fleet Street tracks still passed both ways.
- At 2200 × 1237, the moving camera now uses 76% of each ray-grid dimension. Very small windows use native resolution. Still views and photographs always use native resolution. A settled view can stop submitting frames until the user interacts again. The window test keeps drawing continuously.
- The timing change preceded expansion. With the Fleet Street geometry the daylight GPU median at Ludgate Hill dropped from 14.62 to 8.38 ms on the M5 Pro. The table compares both settings on the final Westminster geometry at the same size.

Each cell shows median / 95th percentile GPU milliseconds for 24 measured frames after four warm-up frames. Run [Bench.swift](Bench.swift) with `--native` for full sampling and again without that argument for the normal setting. Across 28 views in four lights, all 112 moving medians fell. At native resolution 13 cases exceeded 16.67 ms at the 95th percentile. With motion scaling the largest 95th percentile was 12.33 ms at Ludgate Hill at sunset. These short tests exclude display and input latency.

| Daylight view | Native | Moving |
|---|---:|---:|
| Ludgate Hill | 16.82 / 18.40 | 10.64 / 10.99 |
| Fleet Street | 13.72 / 14.11 | 8.20 / 9.34 |
| Royal Courts | 10.51 / 10.71 | 6.10 / 6.35 |
| Somerset House | 12.15 / 12.56 | 7.02 / 7.27 |
| The Strand | 19.79 / 21.18 | 11.41 / 12.21 |
| Trafalgar Square | 10.98 / 11.19 | 6.38 / 7.30 |
| Horse Guards | 7.94 / 9.39 | 5.15 / 5.87 |
| Whitehall | 10.13 / 11.27 | 6.72 / 7.96 |
| Westminster Abbey | 8.23 / 8.55 | 5.79 / 6.09 |
| Big Ben | 8.11 / 8.55 | 5.64 / 5.97 |
| Parliament | 7.45 / 7.82 | 5.06 / 6.35 |
| London Eye | 6.61 / 6.76 | 4.63 / 4.89 |

The first app run returned 3,388 displayed frames over 63.42 seconds, averaging 53.4 fps with a 6.75 second gap. A diagnostic build logged 10,867 render completions over 185.23 seconds, averaging 58.7 per second. The 19 intervals longer than 33.4 ms all coincided with synchronous test-only map screenshots. Its 60 fps of actual display covered only 20.12 visible seconds. The first gap did not recur in that trace and its cause is unconfirmed. A separate run missed the 34 second tour deadline during high system load.
On the repeat, the same signed preview completed the whole 185.24 second presentation test and all controls. It displayed 10,889 frames at 58.8 fps, with a median and 95th percentile of 16.67 ms, a maximum interval of 216.67 ms and 26 intervals above 33.4 ms. Durations include saving the map images. This is one machine and workload.

# London 1.6 · Ludgate Hill and Fleet Street · 29 December 2026

The approved preview opened at Ludgate Hill at dusk. The public release starts at the Shard. The two parts of the indexed mesh total 138,747,396 bytes for 5,552,912 triangles. Their sizes are 49,900,804 and 88,846,592 bytes. Two complete runs produced identical meshes, lighting and leaf masks. A clean archive reproduced the app and the locally signed preview.

- All 1,520 routes between the 20 destinations passed at 30, 60 and 120 Hz and irregular timing. The tests sampled 10,586,248 positions with no instant changes. St Bride’s vane reaches 69.0 m and the camera sphere stops at 70.05 m.
- The original Churchyard furniture crossed the new carriageway. After aligning it to the kerb boundary the app passed both directions on the bend and at Ludgate Circus. Two continuous street-level tracks of about 1.09 km each passed in both directions at 2 m with 2,183 points per track.
- Checked the 149 new shop units, 5,563 upper windows and the overlaps at Old Bailey. The model now excludes nested shop footprints. Compared packed faces for the Royal Exchange, Mansion House, No 1 Poultry, The Ned, One Angel Court, Gherkin glass and four buses against 1.5. Those groups matched.
- A label initially intercepted a map point. After moving it all 20 labels and dots, both new keyboard shortcuts and the original tour passed.
- Apple M5 Pro · 2200 × 1237 · 7456 presented frames in 125.23 s. 59.5 fps · median 16.67 ms · p95 25.00 ms · max 108.33 ms · 16 over 33.4 ms. These figures cover the recorded presentation interval only.

GPU times below are median / 95th percentile in milliseconds for 24 measured frames per short offscreen pan at 2200 × 1237. Tests/Bench.swift measures sunset (0), dusk (2) and night (3). A separate pass used the same test with light 1 for daylight. A frame at 60 fps has 16.67 ms. Ludgate Hill exceeds that at the median at sunset and in daylight.

| View | Sunset | Daylight | Dusk | Night |
|---|---|---|---|---|
| Shard | 9.27 / 12.15 | 7.31 / 8.05 | 9.75 / 11.87 | 7.47 / 8.17 |
| The Ned | 16.27 / 17.46 | 16.73 / 17.88 | 12.59 / 13.43 | 13.28 / 13.68 |
| Cheapside | 16.29 / 17.56 | 16.95 / 18.35 | 12.31 / 13.24 | 13.05 / 14.14 |
| St Paul’s | 7.79 / 10.45 | 8.60 / 9.24 | 6.31 / 7.01 | 7.02 / 7.14 |
| Ludgate Hill | 16.82 / 18.64 | 17.98 / 19.29 | 13.12 / 13.79 | 13.25 / 14.02 |
| Fleet Street | 15.27 / 17.81 | 14.45 / 15.16 | 10.98 / 11.60 | 11.23 / 11.97 |

# London 1.5 · Cheapside to St Paul’s · 29 December 2026

The approved preview opened at number 61 Cheapside in dusk light. The public release starts at the Shard. The same scene contains 4,130,013 triangles and all 18 destinations. The checks below ran on one Apple M5 Pro.

- 1,224 journeys between all ordered pairs at 30, 60 and 120 Hz and irregular timing passed. They covered 7,674,957 clearance samples with no jumps. The 9 tour shots and a manual interrupt also passed.
- Checked the approach to the bookshop, both directions across the old map boundary at street height, Bow’s dragon, the cathedral dome and the cross. The packed geometry puts the dragon at 68.02 m and the cross at 111.6 m. The flight log reports the camera centre when its 1.05 m collision sphere stops against each surface, at 68.88 m and 112.65 m respectively.
- The first map test found a label over the Tower Bridge pin. After moving the labels, centre and dot selection passed for every pin. The window test also exercised J, K, U and their map labels.
- The approved preview ran on an Apple M5 Pro · 2200 × 1237 · 3317 presented frames in 55.27 s. 60.0 fps · median 16.67 ms · p95 16.67 ms · max 25.00 ms · 0 over 33.4 ms.
- Verified the eight upper corners of the square tower masonry and the ends of the two gilt stays supporting Bow’s clock in the packed file.
- Two full generations matched for the city, foliage and lighting. A clean source archive reproduced the standard and locally signed preview bundles. The test across the previous release also found unchanged geometry for The Ned, No 1 Poultry, Mansion House, the Royal Exchange, the four buses, One Angel Court and the glass of the Gherkin.

### Packaged London 1.5

The 1,224 routes passed again. The first window run returned no display timestamps. On the same M5 Pro at 2200 × 1237 the next run averaged 51.7 fps over 111.62 s, including one unexplained 15.06-second gap. A repeat averaged 59.7 fps over 111.63 s, with a 91.67 ms maximum and seven intervals over 33.4 ms. The longer gap did not recur in that run. These are individual samples on one Mac.

Dusk render times in the approved preview during a short offscreen pan at 2200 × 1237 were as follows.

| View | Median | 95th percentile |
| --- | --- | --- |
| Cheapside | 12.38 ms | 13.17 ms |
| St Mary-le-Bow | 6.50 ms | 6.55 ms |
| St Paul’s | 6.00 ms | 6.31 ms |

# London 1.4 · The Ned · 29 December 2026

The 15 pins give 210 ordered pairs. All 840 flights passed at 30, 60 and 120 Hz and with irregular frame timing. They covered 4,821,837 clearance samples with no instant jumps. Separate checks covered both columns, the recessed entrance, both hanging signs, both gate panels, mast finial, pool surface and cab roof. The mesh contains 3,387,493 triangles, including 2,925,694 solid faces, and 2,591,167 positions in 85,293,908 bytes.

The approved preview opened on The Ned at dusk. The public build opens at the Shard. Both **T** and the map label returned to the new pin. The following window timings include the navigation sequence, tour and earlier views.

- Apple M5 Pro · 2200 × 1237 · 5387 presented frames in 94.27 s
- 57.1 fps · median 16.67 ms · p95 16.67 ms · max 83.33 ms · 5 over 33.4 ms

Offscreen render times during a short camera pan at The Ned use the same resolution. **T** preserves the selected light.

| Light | Median | 95th percentile |
| --- | --- | --- |
| Sunset | 22.43 ms | 23.16 ms |
| Dusk | 18.54 ms | 18.90 ms |
| Night | 25.62 ms | 28.02 ms |

These timings are from one Mac. Other machines and scenes will vary. Earlier results below describe their own builds.

# London 1.3 · No 1 Poultry · 29 December 2026

All 182 ordered pairs of the 14 pins passed at 30, 60 and 120 Hz and with irregular timing. The 728 flights covered 4,083,301 clearance samples with no instant changes. The clock face and mast stop the camera. The separate two-metre route through both portals and the circular court passed. The indexed mesh holds 3,209,581 triangles, 2,750,308 solid faces and 2,474,789 positions in 81,050,780 bytes.

The approved preview opened at the fork at dusk. The public build starts at the Shard. Both **O** and the map label returned to the new view. One local run measured the navigation sequence, including the tour and earlier pins.

- Apple M5 Pro · 2200 × 1237 · 3573 presented frames in 65.29 s
- 54.7 fps · median 16.67 ms · p95 33.33 ms · max 66.67 ms · 38 over 33.4 ms

Two separate offscreen pans per light at the Poultry pin used the same resolution. **O** keeps the current light. The private preview opens at dusk and the standard build starts at sunset. Each cell gives the median and 95th percentile in milliseconds.

| Light | First run | Repeat |
| --- | --- | --- |
| Sunset | 42.36 / 48.18 | 27.09 / 28.34 |
| Dusk | 27.68 / 29.76 | 26.05 / 34.31 |
| Night | 33.92 / 49.68 | 27.24 / 28.15 |

These times measure rendering, separate from window presentation. Other Macs, lighting and scenes will vary. The earlier results below refer to their own builds.

# London 1.2 · Mansion House · 29 December 2026

The new pin brings the total to 13. All 156 ordered pairs were tested at 30, 60 and 120 Hz and with irregular timing. The 624 flights passed 3,395,815 clearance checks with no instant changes. The six front shafts, two return shafts and side porch stopped the camera. The new model has 2,936,026 triangles, 2,511,691 solid faces and 2,296,223 unique positions in 74,531,108 bytes.

The local preview opened facing the steps at dusk. Its window test included **N** and the map pin. On one Apple M5 Pro at 2200 × 1237 it presented 4,932 frames in 82.32 seconds, averaging 59.9 fps. The median frame interval was 16.67 ms and the 95th percentile was 16.67 ms. The maximum was 83.33 ms. Intervals above 33.4 ms totalled 2. Other Macs and scenes will vary. The public build starts at the Shard.

The measurements below apply to the earlier public build.

# London 1.1 · local checks on 29 December 2026

## Flight and geometry

The [flight checks](FlightCheck.swift) exercised all 132 ordered pairs of the twelve viewpoints at 30, 60 and 120 Hz and with irregular frame times. All 528 routes passed with 2,750,755 clearance samples and zero instant changes. All nine existing tour shots were checked at 240 Hz. The checks include manual interruption, the edge altitude limit, a thin roof, a narrow alley and a sharp corner.

The mesh has 2,513,652 triangles, including 2,099,381 with collision. The 64,800,076-byte indexed file has 2,048,469 distinct XYZ positions. Truncation, a bad index and a nonfinite position were rejected. Rebuilding the mesh, lighting and leaf atlas from the supplied inputs reproduced all three files byte for byte.

* The eight portico columns and all four bus roofs stopped the camera. The four bus envelopes cleared nearby solids and both Bank vehicles stayed inside the kerbs including mirrors.
* The 6,400 Angel Court glass faces and 256 screen faces match the earlier Angel Court model. All eight approaches and the plant enclosure passed. The screen reaches 101 m.
* The Gherkin has 12,384 glass triangles, a 56.15 m maximum glass diameter and a 2.4 m lens. Tower Bridge has a 61 m gap at the waterline. Direct collision checks covered the Shard, Gherkin, 22 Bishopsgate, Walkie Talkie, HMS Belfast and Tower Bridge.

## Window and controls

On an Apple M5 Pro at 2,200 × 1,237 with the 60 fps cap, the [window test](../Sources/Check.swift) exercised the unpacked app, saved a photo, toggled the mesh, checked the twelve map points and labels and ran the tour. It visited both new viewpoints by key and map. The table records the full timed interval after the initial save and map capture.

| Measurement | Recorded run |
|---|---:|
| Presented frames | 4,535 in 75.64 seconds |
| Mean rate | 59.9 fps |
| Median interval | 16.67 ms |
| 95th percentile interval | 16.67 ms |
| Intervals over 33.4 ms | 1 |
| Longest interval | 100.00 ms |

A separate [GPU test](Bench.swift) timed 24 frames per view after four warm-up frames on the same Mac. It measures the render commands, excluding window presentation. The Bank medians were 9.30 ms at sunset and 8.87 ms at night. The corresponding 95th percentiles were 9.34 and 8.97 ms. These short local runs do not predict performance on another Mac.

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
