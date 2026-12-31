# High streets

The model keeps the existing boundary. **Shift Tab** from the Shard steps back through the twelve new views. Visit the Fitzroy Tavern, the market and Foyles at pavement height. Toggle **L** and turn slowly to check reflections, then try a fast reversal over the rooftops.

## What follows the street

- On Charing Cross Road, [the block](https://commons.wikimedia.org/wiki/File:Foyles,_Charing_Cross_Road_(April_2015).jpg) and [the entrance](https://commons.wikimedia.org/wiki/File:Foyles_new_shop_entrance.JPG) inform the red brick, pale surround, casements and black projecting sign. The mapped frontage and overall envelope stay in place. The book piles are individual solids. Bay spacing, stock, framing and room lighting are interpretations.
- At [the Fitzroy Tavern](https://pubgallery.co.uk/pubs/fitzroy-tavern-fitzrovia/) the display sits behind the existing arched timber and patterned glass. The [Harrods facade](https://historicengland.org.uk/listing/the-list/list-entry/1294346/) keeps its bronze frames, awnings and foreground pieces. The green and ivory cases on Victoria Street take their contents from [Suttons and Robertsons’ trade](https://www.suttonsandrobertsons.com/find-us/pawnbrokers-victoria-street-london).
- [Leadenhall Market](https://leadenhallmarket.co.uk/), [Mount Street](https://www.grosvenor.com/property/property-uk/mount-street) and [Fleet Street](https://commons.wikimedia.org/wiki/File:Fleet_Street,_London-geograph-5585327.jpg) informed comparisons of painted frames, canopy shade, paving and carriageway wear. No reference imagery is packaged in the model.

## Limits

The pack contains 2,243 display sections, including groups of panes, multiple bays of one department store and separate frontages of corner shops. It uses the signs and uses already in the scene, nearby trade points and plausible alternatives for gaps. Of the 6,274 OpenStreetMap trade points, 207 are matched to a total of 222 sections. A nearby point can be a neighbour. This is an illustration of the streets, with no claim to current tenancy, inventory or photographic accuracy.

The 22 room designs use separate near, counter and back layers. The layers shift with the viewer. At oblique angles the rear wall fades toward a wooden side panel. The counter and cabinet layers can still repeat across a doorway. Real joinery, glazing, cases and cast shadows remain in the mesh. The layers cannot be entered. Adjacent Foyles windows share shelving layouts. Some neighbouring frontages in Paddington retain plain glass. The four [Praed Street shops](Praed.md) keep their individually modelled interiors.

The road table stores 17,305 segment records across five data layers. The surface grid references 17,260 of them for directions and width. They include short sections of the same street. Slab joints, service covers, wear and repairs are procedural. Their positions are approximate, especially where courses meet at junctions. The road markings, kerb lines and circulation data come from the existing city.

## Rebuild and checks

Run `python Tools/retail_art.py` for the display layers and `python Tools/surfaces_detail.py` for road courses and aggregate. Run `python Tools/centre.py` for the indexed mesh and matching window records. Keep the front records with the mesh that generated them. To refresh trade points from the same London extract use `python Tools/shop_map.py /path/to/london.osm.pbf` before rebuilding the mesh. The distributed project already includes the derived data.

Run `python Tests/HighStreets.py`, `python Tests/Elevations.py`, `python Tests/Paint.py`, `python Tests/Praed.py` and `./check.sh`. Inspect the cameras in both directions and check at night as well. During interactive motion the renderer shares four ambient directions across neighbouring pixels and successive frames, estimates secondary sunlight and omits weak reflections. Full sampling returns after a short pause when the camera stops. The reflection change can be visible on wet stone. Offscreen GPU timings exclude display presentation.
