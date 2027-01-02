# Hyde Park, Paddington and Victoria

[Beyond Newington Gardens](Trinity.md) follows the terraces, estates and roads east to Tabard Gardens and north to Borough.

[The background from Two Fifty One](BoroughDepth.md) covers the ordinary buildings either side of the junction and the roofscape towards the Shard.

[Elephant and Castle to Waterloo](Elephant.md) follows the high rises from Walworth Road to the South Bank and the low buildings on St Gabriel Walk.

[Camden Town to the Lock](Camden.md) covers the station, bank, pub, market, shops and railway crossing.

[Two high streets](Broadway.md) records the City and Fulham Broadway pilot, its source photographs, dimensions and remaining approximations.

[Market Streets](Merchants.md) covers the two stone frontages and the pub on Fenchurch Street, Gracechurch Street, Central Avenue and the central London planes.

The [boroughs register](Boroughs.md) covers the wider city, including the sports grounds, Thames crossings and new shopping streets. The [City Atlas register](CityAtlas.md) covers Blackfriars, Battersea, the Oval, Brockwell Lido, residential streets and garden squares.


The model uses the existing OpenStreetMap footprint for each site. The heights below are the tops of the modelled details above local ground, estimated from floor counts and proportions. They are not survey measurements. Each source is a reference for the shape or the street setting. All geometry is built locally. No photographs are distributed as textures.

## The park edge

- **Park Modern**, way 753293010. The [architect’s photographs](https://www.plparchitecture.com/projects/park-modern) show the rounded corners, dark metal edges, vertical panels and changing terrace depths. The [precast supplier](https://fpmccann.co.uk/portfolio-items/fp-mccann-precast-concrete-architectural-facade-panels-and-balconies-feature-on-luxury-hyde-park-development/) describes the nine-storey building. The model replaces the 19.95 m placeholder with a terraced profile reaching 32.29 m. The undulations, railings, tables, awning colour and interior lighting are interpretations.
- **The Lancasters**, way 95307276. [Historic England](https://historicengland.org.uk/listing/the-list/list-entry/1275011) gives the window arrangement and the three advanced eastern houses. [Conisbee](https://www.conisbee.co.uk/project/the-lancasters-london/) describes the conversion. The [developer’s imagery](https://capusland.com/portfolio/the-lancasters/) and [sales drawings](https://pdf.savills.com/documents/The_Lancasters_Hyde_Park_Brochure.pdf) inform the sash windows, mouldings and private garden. There are 45 bays across the park elevation with a mansard and chimneys reaching 23.82 m. The planting, skylights and rear elevation are approximate.

## Paddington

- **Great Western Hotel**, way 732443283. The [listing](https://historicengland.org.uk/listing/the-list/list-entry/1227144?section=official-list-entry) records the wings and corner towers. [Philip Halling’s photograph](https://www.geograph.org.uk/photo/5613052) and [Paddington’s street photographs](https://www.thisispaddington.com/article/praed-street-pavement-widening-paddington) show the Hilton entrance and its neighbours. The model uses seven central bays, two seven-bay wings, a simplified sculptural pediment, entrance canopy and two pavilion roofs reaching 28.22 m.
- [Praed Street in 2008](https://commons.wikimedia.org/wiki/File:Praed_Street,_Paddington_-_geograph.org.uk_-_973236.jpg) informs the change in scale across the street. [Blank Street](https://www.blankstreet.com/en-GB/locations/london/96-paddington) provides a closer example of the green frontage and pale lettering. [Mihbaj](https://mihbaj.co.uk/) is a further address check. The shop list is a map snapshot and can go out of date.

## Victoria

- **Zig Zag Building**, way 385880916, and **Kings Gate**, way 385880915. Compare the [office blades and folded elevation](https://lyncharchitects.com/projects/zig-zag-building-sw1/) with the [stone fins and shaded residential openings](https://www.lyncharchitects.com/projects/kings-gate-sw1/). The two buildings share the shop datum. Their modelled tops reach 46.61 m and 53.33 m. The depth and distribution of the fins and penthouse setbacks are estimates.
- **123 Victoria Street**, way 118705197. The [glazing contractor’s photographs](https://www.corneliusukltd.co.uk/projects/123-victoria-street/) show the pronounced grid and stepped upper storeys. The model reaches 32.40 m with three groups of terraces. The [street directory](https://www.atvictorialondon.com/en/victoria-street) gives context for the ground floor. Retail widths and the backs of these buildings remain simplified.

## Other frontage and road checks

The [Westminster Cathedral conservation area audit, figure 63](https://www.westminster.gov.uk/sites/default/files/media/documents/Westminster%20Cathedral%20conservation%20area%20audit%20SPd.pdf#page=34) records the Thirleby Road opening. The mapped covered section has two lanes and sidewalks. The model cuts this through the base of 123 Victoria Street with estimated headroom, light fittings and signage. The map records Angela Hooper Place as pedestrian paving. The flight checks cover both directions on the pedestrian route and on five paths through the opening.

At **Westminster City Hall**, next to Kings Gate, [the mapped covered service road](https://www.openstreetmap.org/way/736359402) continues through the northern end of way 16409717. The opening follows the road centre line with estimated soffit height, lamps and wall panels. [Consarc’s photograph of 64 Victoria Street](https://www.consarc.co.uk/wp-content/uploads/2017/09/Consarc_Westminster-City-Council-web.pdf#page=1) shows the public elevation. It does not show this rear passage. This is a ground-floor clearance correction only. The existing upper floors and entrance are approximate.

The surrounding rows use the mapped plots and nearest street-facing edges. The model fits 87 shopfronts to nearby shop points and adds 145 residential elevations. Four more shopfronts have [individual treatments on Praed Street](Praed.md). Treat those as representative treatments. They have not all been checked against individual photographs. Signs, displays and the furniture along the roads are illustrative. The bus stops come from the same map layer. Local paint, planting and vehicle positions are estimates.

Run `python Tests/Elevations.py` alongside `python Tests/Paint.py` and `./check.sh`. Check that the turning circle at The Lancasters, the rear drive at Kings Gate and the pavement by The Park are clear at eye height. Check the packed building tops, glazed openings and new clearways. Inspect the same cameras against the last approved model by day, at dusk and after dark. Recheck the site photographs if the silhouette, window rhythm, entrances or neighbouring buildings still look generic.

## Kilburn

The [High Road register](Kilburn.md#the-high-road-at-buckley-road) covers thirteen replacement plots, the two retained venues, the Buckley Road junction and the fitted room at Espalier Gardens. It separates evidence for the street frontage from estimates for internal layouts and the back of the terraces.

## County Hall and the skyline approaches

[Riverlight references, mapped dimensions and estimates](Riverlight.md) cover Westminster, London Bridge, Tower Bridge, Canary Wharf and St Paul’s.

[North Quay, Crossrail Place and the secondary office façades](NorthQuay.md) includes the site sources, completed-design estimates and garden view checks.
