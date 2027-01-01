# Fenchurch Street to Leadenhall Market

This study covers the exterior at walking height. Look from the crossroads, reverse along the pavement and look down from just above the parapet. Compare the same views by day and after dark. Hold the approved silhouette, structure and glazing of 30 St Mary Axe and 20 Fenchurch Street fixed. The equivalent of their structural rhythm at shop scale is a particular plot width, an entrance that interrupts it and window bays that support the next storey. Praed Street is the reference for door reveals, glass, signs seen edge on and the joins with the pavement.

## Evidence and interpretation

The street frame is from the London extract in Model/map.json, with heights in metres above local ground. Widths and storey counts below describe model geometry. All relief, materials, night lighting, stock behind glass and ornaments are interpretations. No proposed tower is treated as finished.

| Place | Evidence | Model and limits |
| --- | --- | --- |
| East India Arms, 67 Fenchurch Street | [Shepherd Neame reopening](https://www.shepherdneame.co.uk/news/historic-city-of-london-pub-officially-reopens-with-nods-to-its-past-and-its-future) and [pub exterior](https://www.eastindiaarms.co.uk/) | Plot 231202433, about 6.8 by 9.7 m on the exposed faces. Three upper floors, blanked sashes, arched return, canvas awning, continuous stone courses, number, planted ledge and hanging sign. Parapet about 15 m, pots about 16.2 m. The rounded corner is a short chord. The ship motif and rear are approximate. |
| 68–69 Fenchurch Street | [Historic England description](https://historicengland.org.uk/listing/the-list/list-entry/1497711?section=details) and [City planning report, October 2026](https://democracy.cityoflondon.gov.uk/documents/s239438/2026_10_30%20-%2068%20Fenchurch%20Street%20-%20Committee%20Report%20Planning%20Permission%20and%20Listed%20Building%20Consent.pdf#page=42) | Approximate five-bay composition on the 14.5 m entrance wing of combined plot 56441629, about 20 m at the gables. Central vault, flanking shops, projecting upper bays, pediments. The oval work, canted faces and carving are simplified. The survey paths, rather than an equal split between the buildings, determine the opening. |
| Lloyd’s Register, 71 Fenchurch Street | [Historic England](https://historicengland.org.uk/listing/the-list/list-entry/1192466) and [building history](https://lrf.lrfoundation.org.uk/lloyds-register-building-brochure/index.html) | About 22.4 m of street frontage with a rusticated lower order, pediments, balustrade and two domed drums. Upper envelope about 22 m, with the 41.31 m laser height confined to the rear offices. The return to Lloyd’s Avenue, sculpture, dormers and rear plant are representative. |
| 81–83 Gracechurch Street | [Harris & Dixon photographs](https://claxity.com/harris-dixon/), [shop survey and plan](https://fmx.co.uk/wp-content/uploads/81-Gracechurch-Street-London-Combined-Particulars.pdf) and [Robert Dyas at 82](https://www.robertdyas.co.uk/storefinder/robertdyas-gracechurch-street/) | Plot 143113914. About 19.4 m across and 19.4 m to coping. Seven arches on each middle floor, paired attic lights, piers, keystones, dentils and guilloche relief. Bull’s Head Passage cuts through the building. The shop south of the passage is unnamed. |
| 85 Gracechurch Street | [Archived letting photograph](https://www.reetzdesign.de/webarchive/85gracechurchst/index.php?pagename=description), [application boundary, figure 2](https://docs.planning.org.uk/20220714/115/REYC1BRP2WT00/eeua3l3o8550l3iz.pdf#page=7), [planning statement](https://85gracechurchstreetconsultation.co.uk/wp-content/uploads/2025/04/25_00433_FULL-85_GRACECHURCH_STREET_PLANNING_STATEMENT_FINAL-1630021.pdf#page=13) and [redevelopment team](https://www.gardiner.com/projects/85-gracechurch-street) | The extract left a hole between 143113914 and 143113935. Approximate the earlier eight-storey office, with three broad central lights between narrow end bays, fluted stone piers, dark spandrels and stepped back upper floors. Estimated 24.3 m wide and 31.5 m high. Recess shops below the first-floor fascia. The construction stage, current leases, roof plant and rear courtyard are unverified. |
| Leadenhall Market | [November 2026 directory](https://leadenhallmarket.co.uk/wp-content/uploads/2026/11/Leadenhall-Market-Stores-Map-November-2026.pdf), [market](https://leadenhallmarket.co.uk/) and [letting plan](https://s3-eu-west-1.amazonaws.com/agents-society-assets-files/6c6724d82881cbd8407a04074cdd410f-leadenhall-goad-units-4-5.pdf) | Retain the market roof, column pitch and clear aisle. Adapt 20 bays of Central Avenue plus two entrance fascias. Group the visible fascias and displays around the directory units. Projecting monograms, exact bay limits, lettering, stock and colours are interpretive. Units 4–5 and unconfirmed panels have no named tenant. Other arms retain earlier work. |

## Regeneration and checks

The checked-in pack already includes the core cut. Do it **once** when reconstructing from the parent City Light model. Run `python Tools/merchant_core.py path/to/parent/Model new-empty-stage`. It checks the seven input files and tree table by digest, then stages five files. Copy those five into the new Model directory, keeping the two remaining vertex parts. This removes exactly 79,877 original triangles across three plots and 84 stems. Preserving every vertex ID keeps the canopy adjustments applicable. Never run a bulk rebuild of the historical City to produce this cut.

Run these from the project root using the geometry environment. The first command updates shop records. The second packs the geometry. One without the other is insufficient after changing window positions.

```sh
python Tools/merchants.py
python Tools/boroughs.py merchants
python Tools/city_planes.py
swiftc -O -wmo -swift-version 5 Sources/{Flight,Navigation,Render,Sky,Tour}.swift Tools/CityLight.swift -o .build/city-light
.build/city-light Model/city-light.bin
python Tests/CityLight.py
python Tests/HighStreets.py
python Tests/Elevations.py
python Tests/Boroughs.py
./check.sh
```

The packed model uses the last available section of the 96-section reader. Consolidate adjacent geometry or test a compatible manifest change before adding another section. Moving and stationary lighting compile separately. The moving path estimates short-range occlusion, retaining direct sun, indirect light from the precomputed field and glass reflections. At rest the full local rays resume. Always time fixed-resolution turns and presented frames separately, then watch the transition to rest.

Check the mapped approach, vault and courtyard on 583753536 and 583753538, the pavement on 1511787495, and Bull’s Head Passage through the façade. Bend around mapped tree 890. At 1.8 m eye height the bollards narrow Bull’s Head to a central approach. These tests do not assert a clear route to Lime Street. The map boundary, traffic, people and interior geometry are unchanged.
