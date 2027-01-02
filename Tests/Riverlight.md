# County Hall and the five skyline approaches

Early January 2027 study of mid-2020s London. Reuse the city footprints, terrain and survey heights. The catalogue below separates architectural references from estimates made for the model. Lighting follows the existing day, dusk and night system. No map expansion or change to the Gherkin.

## Westminster

- County Hall on Belvedere Road. The [listed building description](https://historicengland.org.uk/listing/the-list/list-entry/1358192?section=official-list-entry), [view from the wheel](https://commons.wikimedia.org/wiki/File%3ACounty_Hall_from_The_London_Eye_-_geograph.org.uk_-_602399.jpg), [north end](https://commons.wikimedia.org/wiki/File%3AView_of_the_London_Eye_and_County_Hall_from_the_South_Bank_-_geograph.org.uk_-_4865059.jpg) and [river face](https://commons.wikimedia.org/wiki/File%3ALondon_Eye_and_County_Hall_%28West_Face_-_01%29.jpg) inform the pale window surrounds over a darker base, deep riverside curve, dormers, steep tiled roof and lantern. Removed the old solid mass. Two courts with low glazed roofs are open to the sky above roughly 7 m. The outer ranges have eaves around 22.5 m and ridges around 29 m. The court widths, glazing, dormer spacing, chimneys and individual lit rooms are estimates. The neighbouring hotel block is separate.
- [Jubilee Gardens](https://en.wikipedia.org/wiki/Jubilee_Gardens,_Lambeth) uses five mapped lawns inside the park boundary. Paths follow the space between the lawns. Keep wells under existing trees. Lamp positions and new planting are illustrative.
- Across the water the [Norman Shaw ranges](https://en.wikipedia.org/wiki/Norman_Shaw_Buildings), New Scotland Yard and the [Ministry of Defence](https://en.wikipedia.org/wiki/Ministry_of_Defence_Main_Building_(United_Kingdom)) use map outlines 78294, 78284, 31117060 and 30656117. Roof furniture, bay counts and recesses interpret the different periods and wall construction.

## Tower Bridge

- [The Tower Hotel](https://en.wikipedia.org/wiki/Tower_Hotel,_London) seen from [St Katharine Docks](https://commons.wikimedia.org/wiki/File%3AWest_Basin%2C_St_Katharine_Docks_-_geograph.org.uk_-_1382655.jpg) steps up behind the northern approach. The footprint alone left a low platform. The 96 mapped building parts reach 49.2 m. Use the envelope of the parts at each change of height, preserving the built western end. Cladding, parapet depths and window groups are estimated.
- [Butler’s Wharf](https://commons.wikimedia.org/wiki/File%3AButlers_Wharf_from_Tower_Bridge.jpg) and [Anchor Brewhouse](https://en.wikipedia.org/wiki/Anchor_Brewhouse) inform the river wall and loading bays. Piers, metal framing, roof edges and brick reveals break up the continuous frontage. Check the [tower caps at dusk](https://commons.wikimedia.org/wiki/File%3ATower_Bridge_at_dusk_-_geograph.org.uk_-_1502533.jpg) against the existing bridge.

## London Bridge

- [Network Rail aerial](https://www.networkrailmediacentre.co.uk/resources/aerial-london-bridge-7) and the [station canopy project](https://www.severfield.com/projects/london-bridge-station-canopies) inform the fan of seven modelled roof groups, skylights, seams and illuminated edges, roughly 15–22 m above model datum. Each group follows an existing station section. The cross sections and spacing of individual members are approximations.
- [Guy’s Tower](https://commons.wikimedia.org/wiki/File%3AGuy%27s_Hospital_Tower.jpg) and the [Cancer Centre](https://www.building.co.uk/news/in-pics-laing-orourkes-cancer-centre-opens/5084180.article) have distinct clinical and service elevations. Use changes in bay width and plant at the roof to separate the blocks. The Shard gains internal landings visible through its crown. The main tower outline is retained.

## St Paul’s and Canary Wharf

- Compare the [west front](https://commons.wikimedia.org/wiki/File%3AWest_Face_of_St_Paul%27s_Cathedral%2C_London.jpg) and [cathedral setting study](https://www.stpauls.co.uk/sites/default/files/2026-10/St%20Pauls%20Setting%20Study%20FINAL%20Oct%202026.pdf#page=187). Added 32 raised lead rolls following the dome, stronger separation between columns and openings, planting by the churchyard and parapets, setbacks and roof services on the neighbouring plots. Secondary blocks around Ludgate Hill and Godliman Street are representative elevations on mapped plans.
- Continue the [East Bank references](EastBank.md) at [One Churchill Place](https://en.wikipedia.org/wiki/One_Churchill_Place), 25 Churchill Place and [One Canada Square](https://en.wikipedia.org/wiki/One_Canada_Square). The existing tower heights and plans govern the bays, louvers, small rooftop units and pyramid lights. Lit offices are grouped in suites. The lighting pattern is illustrative.

## Data and reproduction

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The additional [Tower Hotel](https://www.openstreetmap.org/way/288320597) building parts in [tower_hotel.json](../Tools/tower_hotel.json) contain the source way ID, closed ring projected to the same local metres as the city, top height and base height in metres. External photographs are visual references only.

From this source revision with Trinity commit 51707ab available, run `python -B Tools/riverlight_pack.py --apply` for the core and `python -B Tools/boroughs.py eastbank` for the Churchill Place work. The replay keeps existing vertex IDs, removes the original County Hall triangles and checks the input before replacement. The regular generators also call the new routines. Check the distributed files with `python Tests/Riverlight.py`, `python Tests/Paint.py`, `python Tests/Elevations.py`, `python Tests/Boroughs.py` and `./check.sh`. Compare from both banks and below the roof lines in daylight and after dark.
