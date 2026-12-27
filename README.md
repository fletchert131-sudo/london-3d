# London flight study

Technical preparation for a local Shard and City flight study. This snapshot has no runnable 3D viewer. The narrow rectangular study covers both banks of the Thames.

## Map

Model/map.json contains the cutout. Coordinates are local east, north in metres relative to 51.50995° N, 0.0845° W. It is a simplified interpretation for visualisation, with mixed data dates. No survey-grade accuracy is implied.

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Map database offered under ODbL 1.0. [Greater London extract](https://download.geofabrik.de/europe/united-kingdom/england/greater-london.html) from Geofabrik, retrieved 27 December 2026. Contains Environment Agency information © Environment Agency and/or database right. [DSM](https://www.data.gov.uk/dataset/cf3f1137-c12b-44a1-a835-e80fe4a60b92/lidar-composite-dsm-2022-1m) and [DTM](https://www.data.gov.uk/dataset/01b3ee39-da3f-47b6-83da-dc98e73a461f/lidar-composite-dtm-1m), 2022 composites under [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Credit sources in any viewer.

To regenerate, use an isolated Python 3.9 environment with Tools/requirements.txt. In a scratch directory with the extract as london.osm.pbf run Tools/ways.py, Tools/areas.py, Tools/surfaces.py and Tools/prepare.py in that order via absolute paths. Refreshing the extract can change results.

## Barrier test

On macOS with Swift installed, run the following from the project root.

```sh
mkdir -p .build
swiftc -O Sources/Flight.swift Tests/Wall.swift -o .build/wall
.build/wall
```
