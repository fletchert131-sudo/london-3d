# London · Boroughs

**Option M** opens a directory of 30 walks and flights. Start at Wimbledon Centre Court and press Tab to descend to the baseline. From Craven Cottage look upstream at Barnes, or turn inland towards Stamford Bridge. The westbound flight from Canary Wharf gives a useful check on the old City skyline. All three menu pages share a single collision scene.

## What is based on evidence

| Area | Architectural references and main approaches |
| --- | --- |
| Wimbledon | [Centre Court and Nos. 1, 2 and 3](Wimbledon.md), the western terrace, press buildings and ivy front |
| The Thames above Chelsea | [Barnes Green, Church Road and the Sun Inn](Barnes.md), [Craven Cottage and Stevenage Road](Fulham.md), [Stamford Bridge and Fulham Road](Chelsea.md), [eleven crossings](Bridges.md) |
| West and north | [Loftus Road and the School End gates](Loftus.md), [Kilburn High Road](Kilburn.md), [Lord’s](Lords.md), [St Pancras and King’s Cross](Pancras.md), [Emirates Stadium](Arsenal.md) |
| East | [Brick Lane, 155–161 and neighbours](BrickLane.md), [London Stadium, the Aquatics Centre and Orbit](Stratford.md), [Canary Wharf and South Dock](Canary.md) |
| Greenwich | [The O2](Dome.md), [the Old Royal Naval College, Queen’s House, Cutty Sark and foot tunnel](Greenwich.md) |
| South | [Battersea Power Station](Battersea.md), [The Oval](Oval.md), [Brixton Academy, the Ritzy and Tate Library](Brixton.md), [Brockwell Lido and Hall](Brockwell.md) |

In Hackney the masonry frontage of the Empire follows [Frank Matcham's theatre](https://www.victorianweb.org/victorian/art/architecture/matcham/5.html). The later terracotta wing follows the [refurbishment photographs](https://www.timronalds.co.uk/hackney-empire-theatre). The frontage, lettering, glazing, canopy and arcade use the mapped footprint of 45748937. The Town Hall next door follows the central arches, steps and window arrangement in [Historic England’s listing](https://historicengland.org.uk/listing/the-list/list-entry/1235869), on 3641032. The rear volumes are simplified. The main wall heights of 14.66 m and 14.24 m, respectively, are estimates.

In Brixton, [the market project](https://gortscott.com/projects/brixton-market) informed the street sign and market character. Electric Avenue has hand-built stall structures, awnings and produce. The traders, exact stall layout and openings are illustrative. The sites across London represent different dates, including a historic gas holder at the Oval and a summer tournament layout at Wimbledon.

[Camden High Street](Camden.md) and [Portobello Road](Portobello.md) have individual shopfronts and market fittings. Opposite the civic buildings in Hackney, the [former library at 270 Mare Street](https://commons.wikimedia.org/wiki/File:Hackney_Picturehouse,_Hackney,_E8.jpg) follows the mapped west and south edges of 142371471. The [Paragon Road view](https://commons.wikimedia.org/wiki/File:Hackney_Picturehouse,_Hackney,_E8_(8026044949).jpg) shows the portico, cinema lettering and copper domes. The four-level footprint is retained. The pictured cornice and ridge heights of 14.7 and 18.9 m, stepped entrances, glazing, bike stands and lamp treatments are estimates. The two streets depict different years.

## Ordinary streets and the wider city

The [district extract](../Tools/district_map.py) uses © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). It comes from the same Greater London file of 28 December 2026 used for the royal parks. The outline is approximate and includes a buffer for the horizon. The extract omits the previously modelled centre.

* The extract supplies 437,387 building records. The [district generator](../Tools/district.py) draws 437,284 ordinary shells, including 157,212 ridged roofs. It leaves room for the bespoke sites. Mapped heights or levels take priority except where the reference study supplies an override. Most shells still have estimated elevations. Roof plant is representative and [constrained to larger commercial roofs](../Tools/rooflines.py).
* The 177,895 road and path records include short segments and pedestrian paths. They are not a count of individual streets. There are also 5,274 surface railway records. The road finish uses the actual transverse edges of triangles to orient lines, repair patches, drains and kerb details. Where dimensions or lanes are absent the generator estimates them from road class. It assumes a level ground plane. Junction paint, red and yellow restrictions, rail cuttings and vertical clearances are illustrative. Do not use the model for navigation.
* The [shop generator](../Tools/retailers.py) pairs a mapped trade point to a nearby street-facing wall and builds a doorway and display. There are 15,240 fitted interiors, 14,335 with lettering. The system can assign a tenant to the wrong bay. Displays, individual products, glazing, upper floors, light levels and stock are reconstructed. The bespoke section of Brick Lane is independent of these counts.
* The street layer combines mapped features and inferred lamps. The park layer combines 118,158 rendered tree points, two individually modelled Camden trees with 132,639 procedural trees on mapped land. Tennis nets, painted courts, fences and hedges have simplified outlines. The terrain, tree species and canopy sizes are approximations.

## Checks

Run [Boroughs.py](Boroughs.py) and the [native checks](../check.sh) from the root. Rebuild instructions and data attribution are in the [README](../README.md#inside-the-model). The pack test checks each chunk and the display catalogue, while the loader also tests the original and additional index ranges separately. Keep the former centre and original map pins in every camera review. Inspect all 342 views under both daylight and dusk, then the glass roofs, stadium lighting, shop entrances and bridges after dark. Check turns and free flight separately from stills.
