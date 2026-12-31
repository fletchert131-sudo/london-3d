# London street atlas

Open **M** and drag to pan. Scroll or pinch to zoom around the pointer. Gold dots go to landmarks and neighbourhoods. At closer scales, smaller blue-green dots mark individual views. Hover for a name, choose a dot or click elsewhere for an aerial view. The four buttons zoom in, zoom out, fit the city and centre on the camera. The blue arrow faces the same way as the camera. North is up.

City, Landmarks and Boroughs have keyboard and list access to the same locations. **Option M** goes straight to Boroughs. The lists remain usable where several destinations project to nearly the same pixel.

## Reproduction

The map uses the OpenStreetMap contributors’ data under the [Open Database Licence](https://www.openstreetmap.org/copyright). Use the same Greater London extract and Python environment as the geometry. With the matching Model/districts.json.gz in place, run these commands from the repository root.

```sh
python Tools/street_atlas.py /path/to/london.osm.pbf
mkdir -p .build
swiftc -swift-version 5 -O -wmo -parse-as-library Sources/StreetAtlas.swift Tools/BakeAtlas.swift -o .build/bake
.build/bake Model
```

The extractor clips the central district separately and merges it with the existing outer districts. It writes half-metre coordinates, 12 layers and a name index to Model/atlas.bin. The three PNGs are rendered offline from these paths. At street scale, the app selects the paths near the viewport and draws the detail on a background queue. The map works offline. It shares the model’s projection and boundary. Simplified outlines, missing labels and unfinished developments can differ from the reconstructed facades. This map is for navigating the model.

## Check

Use the existing hidden controls replay with `--live-check OUTPUT --controls-only`. The checks cover world and screen projection, pointer anchoring during zoom, drag without arrival, fit, a free aerial arrival, a named street, the district lists and the previous keyboard shortcuts. Inspect the resulting atlas, full map, districts and boroughs frames at actual size. Recheck arrow direction and the scale bar after a change to the flight system.

### Finding a place

From the map, click Search London, press / or use ⌘F. Search uses the local name index for streets, parks and districts as well as the available views. Choose a result with the pointer or arrow keys and Return. The first selection centres the map. Select the ring, click Fly or press Return again to visit. A saved view goes to its camera. A street or green space without a saved view opens above the map location, checking overhead clearance first. Escape cancels the selection before closing the map.

The replay also checks the Lido pool position, the US Embassy alias, apostrophes in Lord’s, the street index at Cable Street and input isolation while typing. Compare the Lido first frame with the settled street drawing and check that the ring sits on the water. Compare the six named borough pins to their landmarks independently of the street photographs.
