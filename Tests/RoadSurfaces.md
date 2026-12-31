# Road surfaces and ironwork

Asphalt repairs and wheel wear follow local street directions. At pavement height, look for a diagonal split between two cast-iron leaves, lifting eyes, the centre rib on a kerbside gully and an occasional utility cover filled with paving stone.

## References and dimensions

* The [2017 photograph and record of 249 Regent Street](https://manhole.co.il/coverDetails.asp?c=99&lng=1) document a square metal cover with rounded corners and two triangular leaves. The [Greenwich example](https://manhole.co.il/coverDetails.asp?c=732) shows a second diagonal design. The model uses a representative 0.69 m frame and a 0.60 m lid with opposed raised chevrons. The cast finish, lifting eyes and rust are estimates.
* [Transport for London’s Streetscape Guidance, part B, page 32](https://content.tfl.gov.uk/streetscape-guidance-2022-revision-2.pdf#page=36) illustrates Yorkstone paving, stone-filled utility trays and granite kerbs. The central treatment uses nominal 0.91 × 0.60 m flags. The outer approaches use courses about 0.59 m deep to fit two or three rows between the modelled edges. The slotted gullies are about 0.56 × 0.38 m, similar to the separate pieces on the [Fulham streets](Stevenage.md).
* Compare the [2017 Fleet Street junction view](https://commons.wikimedia.org/wiki/File:Fleet_Street,_London-geograph-5585327.jpg) and the [2015 Greswell Street junction](https://www.geograph.org.uk/photo/7113028) for the relationship between the dark carriageway, kerb, pavement and painted lines. These references span several years. No photographs are applied to the surfaces.

## Alignment and limits

In the centre, a repair takes the direction of the mapped segment at its midpoint from the [existing two-metre street grid](HighStreets.md). Elsewhere, each pair of road triangles shares a diagonal. This keeps one repair aligned across both halves of a mapped section. The street material reuses the existing aggregate texture. Fine tread, slots and seams soften at oblique angles and with distance.

At Pancras Road [way 207107599](https://www.openstreetmap.org/way/207107599) overlaps [1574161215](https://www.openstreetmap.org/way/1574161215) by 3.76 m. The southern end alone is a junction. A flag now identifies the actual junction end of each marked approach in the outer city. Both triangles use the same diagonal for the paint break. At Clapham Road, check the double red passing [the shop drive](https://www.openstreetmap.org/way/1006244087). At Erica Court follow the longer run into [the bend](https://www.openstreetmap.org/way/12147701). Small offsets encode the draw order. They do not represent measured road heights. Road edges can still turn sharply where different widths meet.

For different finishes crossing at the same nominal level, a fraction of a millimetre separates the two layers. At the wider city ground and park surfaces, sample shadows just above the street layers. This stops a second pavement slab projecting as a dark band at a join. Very low fittings can cast a lighter contact shadow as a result.

The repair positions, utility services, gully intervals, paving materials and wear patterns are illustrative. Where lane counts are unavailable, the width estimate for wheel wear conveys no direction of travel. The surface details are flat. Overlapping road or pavement sections can still show small discontinuities, particularly where courses switch at bends. The red Mall and the worked detail on Praed Street retain their local treatments.

## Places to check

* From Mare Street, look down opposite Hackney Empire and turn towards the junction. Compare the low sun and the night reflections.
* On Brick Lane, follow the double yellow lines past the bakery. Inspect the two kerbs and the inset covers in both directions.
* Face north along Pancras Road by the station. Check the pair of yellow lines and the central dashes as the road straightens.
* Revisit Greswell Street crossing and the Finlay Street junction for the hand-set drains and dropped kerbs. Look along Fleet Street and Mount Street at road level and dusk.

Run `python Tests/HighStreets.py` and `python Tests/Paint.py` against the packed model. These check the course table, aggregate and geometry. The procedural surface and the local paint correction need rendered checks as well.

## A paving change that continues across a junction

Look north from Erica Court on South Lambeth Road. The short link [1554766747](https://www.openstreetmap.org/way/1554766747) joins the paved length of cycle track to the asphalt at the corner. At 2.73 m it fell below the original length cutoff for narrow ways. The adjoining [24688047](https://www.openstreetmap.org/way/24688047) carries the truncated surface value `aving_stones`, interpreted locally as paving stones. Across the junction by Lidl, [1006244086](https://www.openstreetmap.org/way/1006244086) is a paved service court. The colour, block sizes and joint pattern there are estimates. [TfL’s account of the Stockwell scheme](https://content.tfl.gov.uk/tfl-stockwell-gyratory-lane-rental-industry-publication.pdf) gives the context for the cycle and pedestrian routes.

[The surface table](../Model/footways.json.gz) comes from the [same Greater London extract](Boroughs.md#ordinary-streets-and-the-wider-city), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). It records 82,025 existing way IDs with usable material tags. A way can generate several segments. The renderer distinguishes asphalt, stone flags or paving blocks, setts, concrete, gravel, earth, grass and wood. Wider marked roads keep their original lane treatment. Where the source only says paved, or has no material record, the street type still determines the finish. A painted line, footway or margin can obscure a path below it.

To close gaps, the [extractor](../Tools/surface_tags.py) accepts short two-node links between exact existing endpoints of the same type in local coordinates. It recovers 3,607 footway, 909 cycleway and eight path links. This does not establish access rights, exact junction geometry or a complete routing graph. A small vertical offset keeps the join below each end. Separate paved yards sit slightly above service asphalt to avoid flicker. The ground receives light from just above the overlapping street layers to prevent dark seams.

From the repository root, run `python Tests/Footways.py` to check the shipped endpoints, widths, bearings and materials. With the original PBF, `python Tools/surface_tags.py london.osm.pbf --check` compares the decoded table with a fresh extraction. Omit `--check` to rebuild the table before regenerating the streets.

The mapped four-lane [South Lambeth approach](https://www.openstreetmap.org/way/1068160884) meets a [three-lane bend](https://www.openstreetmap.org/way/12147701). The joined edges narrow over an estimated 11 m before the side street. The double red lines follow that change of width. The cycleway apron sits above the footway and below the carriageway. The widths, taper, paint and surface pattern are interpretations. The packed test checks both ends of each restored strip against the actual mapped line and the continuity of the running surface through this change of width.

On the southern fork the three estimated running strips overlap. The kerb restrictions break before that shared area to avoid crossing one another. The notch on the outside of the bend, surfacing seam and exact stop points still need a detailed survey of the junction.
