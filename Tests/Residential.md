# Residential streets and Stockwell Terrace

## Ordinary homes

The outer city uses the housing classification in the Greater London extract of 28 December 2026, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The model treats unnamed houses, terraces, bungalows, detached and semi-detached homes and low-rise residential buildings separately from shops. It leaves named buildings, apartments without that classification, non-residential uses, custom replacements and plots within 3.25 metres of mapped shop points to their existing systems. See [the height study](Elevations.md) and [shop checks](HighStreets.md).

Each opening fits the width of its own wall. Where a credible street edge is available the door faces the nearest road or pedestrian street. Conflicting street names, a return around the corner or a wall narrower than 3.5 metres can leave a plot without a door. A collective roof can span multiple addresses. The sides of one roof have blank gable ends above the eaves. A pair of wall triangles shares its entire horizontal span and eave height, so a sash meeting rail crosses their diagonal without a step.

[Historic England on Brixton Road](https://historicengland.org.uk/listing/the-list/list-entry/1358214) and [Camden’s South Hampstead appraisal](https://www.camden.gov.uk/documents/20142/7909250/South%2BHampstead%2BAppraisal%2B-%2Bwebsite%2Bversion%2BFEb11.pdf/0c576be4-69be-1bef-51ac-67f2cd821882) informed the recesses, gauged brickwork, contrasting stucco, front doors and sash proportions. Individual openings, occupants’ blinds, fanlights, paint, brick colour and plumbing are illustrative unless studied separately. Newer houses may look older than they are. A mapped building type does not establish the precise architectural period or condition.

The outer wall data uses material 33 with identifiers 49204 to 49603. The first 200 encode four treatments, five possible floor counts and ten variations. The second 200 encode the same choices for street entrances. Run `python Tests/Residential.py` after rebuilding. It checks the actual wall triangles and fails if either the original city or a different outer section uses this range on the same material. It also checks the two diagonal halves, height, door clearance and collision flag.

## Bays and front paths

Compare the façades in [Messina Avenue](https://commons.wikimedia.org/wiki/File:Terraced_period_houses_in_Messina_Avenue,_NW6_-_geograph.org.uk_-_4753258.jpg), [Gascony Avenue](https://commons.wikimedia.org/wiki/File:Gascony_Avenue,_London_NW6_-_geograph.org.uk_-_2968708.jpg) and [Upland Road](https://media.rightmove.co.uk/property-brochure/319858a6b/89206992/319858a6b24300f26476e67d57d41544.pdf#page=1). These examples informed the angled side panes, projecting sills and hoods on the [garden streets](FrontYards.md). The precise houses with projecting bays and their dimensions are inferred. All three panes of each bay use one room lighting state.

The 254,368 residential plots include 213,061 with a street elevation. Terraces can have several front doors. At low level, nearby sills and mouldings cast contact shadows. The renderer estimates wider ambient light by height and sunlight so that railings across a garden do not leave sharp impressions on the plaster.

## Stockwell Terrace

The eight separate outlines start with [number 8](https://www.openstreetmap.org/way/1007068986) in the west and finish at [number 1](https://www.openstreetmap.org/way/171299017) in the east. The source gives three main storeys and one roof level on all eight. The wider returns preserve the end plots. [Stockwell Terrace](https://www.openstreetmap.org/way/24100701) sets the lane edge below the garden thresholds.

The [statutory listing](https://historicengland.org.uk/listing/the-list/list-entry/1064935), [street photograph](https://commons.wikimedia.org/wiki/File:Stockwell_Terrace_-_geograph.org.uk_-_1557083.jpg) and [Lambeth conservation statement](https://www.lambeth.gov.uk/sites/default/files/CA37SouthLambethRoadCAStatement2012.pdf) guide the stepped doors, stucco, stock brick, individual window heads, continuous first-floor ironwork, dormers and chimney stacks. The view is an interpretation. The steps suggest the basement level without an excavated basement. Window depths, ironwork profiles, rear façades, trees, boundary walls, end returns and room lighting are estimates. The render contains no copied photographs.

Choose **Brixton** in the Boroughs directory with **Option M**. The Stockwell views cover the gardens, steps and roofline. Compare them in daylight, dusk and night, then follow the street to its junction in both directions.
