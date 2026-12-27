# London · The Shard and the City

Hover beside the Shard, circle its open crown and drop down to the pavement on London Bridge. Every view is rendered locally on the Mac, including the skyline reflected in the glass. The map covers 1.48 × 1.77 km across the Thames.

[![The Shard in evening light, looking north across the river](Gallery/Shard.png)](Gallery/Flight.mp4)

[Watch the 21-second flight](Gallery/Flight.mp4) · [See the performance and collision checks](Tests/Results.md)

| | |
|---|---|
| ![The City from Tower Bridge](Gallery/Bridge.jpg) | ![Near the Gherkin](Gallery/Gherkin.jpg) |
| ![Looking up from London Bridge](Gallery/Pavement.jpg) | ![The City at dusk](Gallery/Dusk.jpg) |

## Fly

Open London.app on an Apple silicon Mac with macOS 26. The renderer needs Metal ray tracing. An M3 or newer is recommended. So far the measured results are from an M5 Pro. No map key, network connection or background service is needed.

Try **Tour** to see five short camera moves. Drag to take control mid-shot, then press **M** to pick the next view. Press **1** to return to the opening.

| Control | Result |
|---|---|
| Drag or arrows | Turn all the way round and look up or down |
| W / S | Fly forward / backward along the line of sight |
| A / D | Move sideways |
| Q / E | Descend / rise |
| Shift / Option | Fly faster / move precisely |
| Scroll or pinch | Change the lens angle |
| Space | Stop and hover |
| M or 1–8 | Choose a view on the map or fly to it directly |
| R | Start or stop the tour |
| L | Cycle sunset, daylight and dusk |
| P | Save a clean PNG in Pictures/London Flight |
| H / ? / F | Hide the interface / show help / show frame rate |
| Escape | Stop flying and close the map and help |

[See the City across the river](Gallery/City.jpg) · [Inspect the open crown](Gallery/Crown.jpg)

## Inside the model

* [The landmarks](Tools/landmarks.py) include the Shard’s overlapping blades, the Gherkin's curved profile, the braces on the Leadenhall Building, the sky garden at 20 Fenchurch Street and the Scalpel's angled roof. [Stepped towers](Tools/centre.py) combine several surveyed outlines. The [station and river](Tools/detail.py) use custom geometry.
* [Metal](Sources/City.metal) traces the camera ray, glazing and river reflections, sunlight and short contact shadows. A photographic sky lights the reflections. Window frames and floor bands are filtered at distance. The previous frame is reprojected during movement. A still view accumulates more samples and then rests.
* [Collision](Sources/Flight.swift) uses a 1.05 m sphere and a spatial grid of actual triangle faces. [Navigation](Sources/Navigation.swift) tests each flight in advance and can go up and over the roofs. A map selection from under an overhang may cut directly to the destination if both paths are obstructed.
* This is a skyline model. Streets, interiors, façade patterns, static vehicles and rooftop equipment are interpretations. The ground is level. There is no live traffic, streaming imagery or construction feed. Surrounding low roofs beyond the mapped cut provide distant scenery. The camera stays above them.

## Rebuild

The prepared model and sky are included. Build from the project root with Swift from Xcode 26 or the matching command line tools.

```sh
./build.sh
open London.app
```

For the camera and collision checks, run `./check.sh`. To exercise the installed window, run `London.app/Contents/MacOS/London --live-check .build/window-check`. It drives its own window, writes the test image and timing report there, then closes. For a still use `London.app/Contents/MacOS/London --photo 1 1920 0 .build/view.png`. The arguments are view, width, lighting index and output file. The optional `./capture.sh` streams the in-app tour to FFmpeg for a 1080p60 MP4.

Regenerate the triangle pack with `python Tools/centre.py` after installing [the dependencies](Tools/requirements.txt) in an isolated environment. This reads the included map and writes Model/city.bin. Rebuild the app afterwards. Each triangle is three little-endian float4 records, with material, variation seed and collision flag in the fourth lanes. The GPU and camera read the same pack.

## Map

Model/map.json contains the cutout. Coordinates are local east, north in metres relative to 51.50995° N, 0.0845° W. It is a simplified interpretation for visualisation, with mixed data dates. No survey-grade accuracy is implied.

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Map database offered under ODbL 1.0. [Greater London extract](https://download.geofabrik.de/europe/united-kingdom/england/greater-london.html) from Geofabrik, retrieved 27 December 2026. Contains Environment Agency information © Environment Agency and/or database right. [DSM](https://www.data.gov.uk/dataset/cf3f1137-c12b-44a1-a835-e80fe4a60b92/lidar-composite-dsm-2022-1m) and [DTM](https://www.data.gov.uk/dataset/01b3ee39-da3f-47b6-83da-dc98e73a461f/lidar-composite-dtm-1m), 2022 composites under [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Credit sources in any viewer.

To regenerate, use an isolated Python 3.9 environment with Tools/requirements.txt. In a scratch directory with the extract as london.osm.pbf run Tools/ways.py, Tools/areas.py, Tools/surfaces.py and Tools/prepare.py in that order via absolute paths, then run Tools/centre.py before building. Refreshing the extract can change results.

[Evening Road 01, Pure Sky](https://polyhaven.com/a/evening_road_01_puresky) by Sergej Majboroda and Jarod Guest, from [Poly Haven](https://polyhaven.com/license) under CC0. The original 2K Radiance file is included as Model/sky.hdr.
