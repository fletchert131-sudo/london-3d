# London · The Shard and the City

Hover beside the Shard, circle its open crown and drop down to the pavement on London Bridge. Every view is rendered locally on the Mac, including the skyline reflected in the glass. The map covers 1.48 × 1.77 km across the Thames.

[![The Shard in evening light, looking north across the river](Gallery/Shard.png)](Gallery/Flight.mp4)

**[Download London 1.0 for Mac](../../releases/latest/download/London.zip)** · [Build it yourself](#run-it) · [Watch the 34-second flight](Gallery/Flight.mp4) · [See the performance and collision checks](Tests/Results.md)

| | |
|---|---|
| ![Tower Bridge in evening sun](Gallery/Bridge.jpg) | ![Tower Bridge at night](Gallery/Night.jpg) |
| ![20 Fenchurch Street](Gallery/Fenchurch.jpg) | ![HMS Belfast at her mooring](Gallery/Belfast.jpg) |
| ![Near the Gherkin](Gallery/Gherkin.jpg) | ![Occupied floors across the City](Gallery/AfterHours.jpg) |
| ![Looking up from London Bridge](Gallery/Pavement.jpg) | ![The City at dusk](Gallery/Dusk.jpg) |
| ![The Gherkin from the square](Gallery/Plaza.jpg) | ![The square lit from below](Gallery/StMaryAxe.jpg) |
| ![Fittings and rigging on HMS Belfast](Gallery/OnDeck.jpg) | ![Shielded lamps on the cruiser](Gallery/DeckLights.jpg) |
| ![Stone and glass on the north bank](Gallery/CustomHouse.jpg) | ![The Gherkin spiral after dark](Gallery/Spiral.jpg) |

## One Angel Court · local preview

The work in this branch adds One Angel Court near Bank. **C** flies to the tower. Press **L** to see the office grid after dark. The ten number keys and the tour keep their existing routes. The map boundary is unchanged. The v1.0 downloads below predate this addition.

The [new model](Tools/angel_court.py) uses the mapped 101 m part above the original lower footprint. Its curved glass returns, entrance taper, perforated roof screen and two terraced wings follow [Focchi’s photographs and details](https://www.focchi.it/downloads/4948/66/Angel_Court_brochure.pdf). The 2.75 m corner radius, door hardware, roof equipment, plants, garden layout, floor heights and office interiors are interpretations. In the triangle pack, glass and screen faces 96 and 97 encode the bay, subdivision and turn in the seed lane for smooth reflections.

## Run it

**Free to fly.** You don’t need a GitHub account or AI tokens. The app runs offline on an Apple silicon Mac with macOS 26 or later and Metal ray tracing. M3 or newer recommended.

1. [Download London.zip](https://github.com/fletchert131-sudo/london-3d/releases/download/v1.0/London.zip), unzip it and open **London**.
2. Press **R** for a tour or **7** to fly to Tower Bridge. Drag to look around and hold **W** to move forward.

**Want to reuse it?** [Download the project](https://github.com/fletchert131-sudo/london-3d/archive/refs/tags/v1.0.zip) with the [model](Model/) and [source code](Sources/). The code uses the [MIT licence](LICENSE). The [map data has separate terms and credits](#map).

The app is signed locally and has no Apple notarisation. If macOS blocks it, review the source or [Apple’s guidance on opening an app from an unidentified developer](https://support.apple.com/guide/mac-help/open-a-mac-app-from-an-unidentified-developer-mh40616/mac). Only open software you trust.

**Or build from source** with Xcode 26 or the corresponding command line tools.

```sh
git clone https://github.com/fletchert131-sudo/london-3d.git
cd london-3d
./run.sh
```

## Fly

Try **5**, then **G**. The gold lines are the edges of the 12,384 triangles that form the glass on the model of the Gherkin. Press **G** again to return to the reflections.

![The triangular glazing of the Gherkin picked out in gold](Gallery/Geometry.jpg)

Try **Tour** for nine camera moves in the selected light. The film above follows those same cameras and changes light between shots. Drag to take control mid-shot, then press **M** to pick the next view. Press **1** to return to the opening.

| Control | Result |
|---|---|
| Drag or arrows | Turn all the way round and look up or down |
| W / S | Fly forward / backward along the line of sight |
| A / D | Move sideways |
| Q / E | Descend / rise |
| Shift / Option | Fly faster / move precisely |
| Scroll or pinch | Change the lens angle |
| Space | Stop and hover |
| C | One Angel Court in this preview |
| M or 1–9 and 0 | Choose a view on the map or fly to it directly. 7 is Tower Bridge, 9 is HMS Belfast and 0 is the Walkie Talkie |
| R | Start or stop the tour |
| G | Switch between the shaded scene and the triangle mesh |
| L | Cycle sunset, daylight, dusk and night |
| P | Save a clean PNG in Pictures/London Flight |
| H / ? / F | Hide the interface / show help / show frame rate |
| Escape | Stop flying and close the map and help |

[See the City across the river](Gallery/City.jpg) · [Inspect the open crown](Gallery/Crown.jpg)

## Inside the model

The scene packs 2,142,068 triangles into a single buffer. Python builds the geometry. Swift loads the packed data and Metal traces rays through the scene. At Tower Bridge you can follow the road through both arches. The height limit near the edge of the map eases over the bridge, while the stonework still blocks the camera.

* [The landmarks](Tools/landmarks.py) include the Shard’s overlapping blades, the Gherkin’s staggered triangular glazing and six dark spirals, the braces on the Leadenhall Building, the sky garden at 20 Fenchurch Street and the Scalpel's angled roof. [Stepped towers](Tools/centre.py) combine several surveyed outlines. The [station and river](Tools/detail.py) use custom geometry.
* [Tower Bridge](Tools/bridge.py) has octagonal turrets, separate suspension chords, two high walkways and open road arches. [HMS Belfast](Tools/belfast.py) has a hull built from cross sections, lattice masts, four main gun turrets, deck lighting, two funnels and a gangway to the south bank. She stays moored. Reference photographs from [Tower Bridge](https://www.towerbridge.org.uk/stories/top-facts-of-tower-bridge), [Rafael Viñoly Architects](https://www.rvapc.com/works/20-fenchurch-street/) and [Imperial War Museums](https://www.iwm.org.uk/visits/hms-belfast) informed the forms.
* [Metal](Sources/City.metal) traces the camera ray, glazing and river reflections, sunlight and short contact shadows. The [sky](Sources/Weather.metal) integrates sunlit cloud density and transmittance once at startup. The renderer shades the result for each lighting setting. No photographs are applied to the model or sky. Window frames and floor bands are filtered at distance. The previous frame is reprojected during movement. A still view accumulates more samples and then rests.
* [Buildings](Tools/frontage.py) have projecting piers, balconies, lintels and rooftop equipment. [Kerbs and furniture](Tools/public_realm.py) follow the carriageways and quays. [Trees](Tools/trees.py) combine solid tapered branches with clusters of leaves drawn from a generated coverage mask. Sun and reflection rays can pass through gaps.
* At dusk and night the [window shader](Sources/Windows.metal) groups lit rooms into floors and suites. A ray within each bay finds walls, ceilings, blinds and furnishings. The view changes as you pass the window. A [precomputed light map](Tools/backdrop.py) supplies light pools near lamps, and a quarter-resolution blur spreads highlights before tone mapping. A ray reflected in the river samples the city. Additional streaks approximate the effect of small light sources in waves.
* [Collision](Sources/Flight.swift) uses a 1.05 m sphere and a spatial grid of actual triangle faces. [Navigation](Sources/Navigation.swift) tests each flight in advance and can go up and over the roofs. A map selection from under an overhang may cut directly to the destination if both paths are obstructed.
* This is a skyline model. Streets, interiors, façade patterns, static vehicles and rooftop equipment are interpretations. The ground is level. There is no live traffic, streaming imagery or construction feed. Outside the detailed area, [simplified mapped buildings](Tools/horizon.py) and riverbanks give way to a 3 m surface grid. Beyond that, haze and an invented texture suggest the rest of London. Camera movement is limited near the edges.

## Rebuild

The prepared model, light field, leaf masks and sky program are included. Build from the project root with Swift from Xcode 26 or the matching command line tools.

```sh
./build.sh
open London.app
```

For the camera and collision checks, run `./check.sh`. To exercise the installed window, run `London.app/Contents/MacOS/London --live-check .build/window-check`. It drives its own window, writes the test image and timing report there, then closes. For a still use `London.app/Contents/MacOS/London --photo 1 1920 0 .build/view.png`. The arguments are view, width, lighting index and output file. View 10 corresponds to key 0 and 11 to C. Lights run from 0 for sunset to 3 for night. The optional `./capture.sh` streams the in-app tour to FFmpeg for a 1080p60 MP4.

Regenerate the triangle pack with `python Tools/centre.py` after installing [the dependencies](Tools/requirements.txt) in an isolated environment. This reads Model/map.json and Model/horizon.json and writes Model/city.bin, Model/lighting.bin and Model/leaves.bin. The light field contains direct light, indirect light, entrance lighting and ground occlusion. The leaf atlas contains four variations with mipmaps generated on load. Rebuild the app afterwards. Each triangle is three little-endian float4 records, with material, variation seed and collision flag in the fourth lanes. The GPU and camera read the same pack.

## Licence

The original code is available under the [MIT licence](LICENSE). Map data and derivatives in Model retain the source terms below. The licence on the code does not replace those terms.

## Map

Model/map.json contains the cutout. Coordinates are local east, north in metres relative to 51.50995° N, 0.0845° W. It is a simplified interpretation for visualisation, with mixed data dates. No survey-grade accuracy is implied.

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Map database offered under ODbL 1.0. [Greater London extract](https://download.geofabrik.de/europe/united-kingdom/england/greater-london.html) from Geofabrik, retrieved 27 December 2026. Contains Environment Agency information © Environment Agency and/or database right. [DSM](https://www.data.gov.uk/dataset/cf3f1137-c12b-44a1-a835-e80fe4a60b92/lidar-composite-dsm-2022-1m) and [DTM](https://www.data.gov.uk/dataset/01b3ee39-da3f-47b6-83da-dc98e73a461f/lidar-composite-dtm-1m), 2022 composites under [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Credit sources in any viewer.

To regenerate, use an isolated Python 3.9 environment with Tools/requirements.txt. In a scratch directory with the extract as london.osm.pbf run Tools/ways.py, Tools/areas.py, Tools/surfaces.py and Tools/prepare.py in that order via absolute paths. To also regenerate the surrounding scenery, copy the resulting survey.json and areas.json into a second empty scratch directory. In that directory run Tools/surfaces.py with `--backdrop`, then Tools/backdrop.py and Tools/horizon.py, all by absolute path. The two elevation grids in this directory cover a larger region. Run Tools/centre.py before building. Refreshing the extract can change results.
