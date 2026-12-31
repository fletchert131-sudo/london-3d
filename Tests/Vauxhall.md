# Vauxhall and One Nine Elms

The views take in the three towers from the Thames, the five curved wings at St George Wharf, its turbine and penthouse terraces, the stepped blocks of River Park Tower, and the hotel and residential entrances beneath the glazed link.

## St George Wharf

[OpenStreetMap way 184057015](https://www.openstreetmap.org/way/184057015) fixes the roughly 34 m footprint centred at −3018.79, −2771.49. [CCL's engineering sheet](https://www.cclint.com/wp-content/uploads/2024/02/The-Tower-St-George_Project-Sheet.pdf) gives the 181 m height. [Broadway Malyan's project](https://www.broadwaymalyan.com/projects/st-george-wharf/) shows the glazed base, entrance canopy, landscape, stepped terraces, and turbine cage. The [floor plan](https://www.broadwaymalyan.com/cms/images/Broadway-Images/Projects/The-Tower-Residential-Weybridge-30.jpg) and [Doig+Smith's description](https://www.doigandsmith.co.uk/our-projects/st-george-wharf-tower-vauxhall-2/) show the five projecting sky gardens. Compare [the built river elevation](https://commons.wikimedia.org/wiki/File:St_Georges_Wharf_Tower_2013-09-26.jpg) for glazing proportions.

The drum follows five repeated curves with radial steps, two lobby levels, 43 intermediate floors and five setback levels. The helical rotor is static. The riverside walk traces the mapped path segments of ways 8583934 and 45834218. The exact planting, lamp spacing and parapet section are estimated.

## One Nine Elms

- The taller eastern building is [River Park Tower](https://www.openstreetmap.org/way/1052491831). The developer's [architecture page](https://www.riverparktower.com/collaborators) identifies this as the 57-storey residential tower. The Skyscraper Center records the same eastern building as [City Tower, 199.4 m](https://www.skyscrapercenter.com/building/id/17750).
- The [western hotel tower](https://www.openstreetmap.org/way/1052491830) contains Park Hyatt London River Thames. Its [155.6 m height record](https://www.skyscrapercenter.com/building/id/17815) also uses the River Park name. Building function and location distinguish the records. The hotel includes the [five-storey corner wing](https://www.openstreetmap.org/way/1485918439).
- [KPF's project photographs](https://www.kpf.com/project/one-nine-elms) show the paired towers, [contrasting vertical and horizontal frames](https://e1.nmcdn.io/assets/kpf2024/wp-content/uploads/2015/10/2228_1_000_N857_medium.webp), [glazed link](https://e1.nmcdn.io/assets/kpf2024/wp-content/uploads/2015/10/2228_1_000_N855_medium.webp) and [podium stone and fins](https://e1.nmcdn.io/assets/kpf2024/wp-content/uploads/2015/10/2228_1_000_N854_medium.webp). [Multiplex](https://www.multiplex.global/projects/one-nine-elms/) confirms the five-storey podium and first-floor link. [The western view](https://www.datocms-assets.com/196643/1778575379-dd-ph-multiplex_optimised_2400px.jpg) informs the intermediate roof heights and differently spaced frame bands.

The local tower axes turn 38° from model east. The main silhouette and outer plan follow the mapped edges and recorded heights. Intermediate setbacks, turbine details, suite spacing, door positions, canopy dimensions and planting are photographic estimates. The façade models represent exterior assemblies only.

## Checks

Confirm the separate roof lines from the river and look for the visible spiral rotor inside the open cage. At ground level, check that both sides of the link have narrow glazing bars and the plaza remains passable. Standalone generation produced 128,261 finite, nondegenerate triangles with identical bytes across two runs. Keys span 57000–57265.

The St George Wharf entrance paving, threshold strips, bollards and beds sit north of local y = −24.75 m. The east seating and planting occupy the island and the two verges of the service loop. The approach to One Nine Elms follows the diagonal kerb.

The road check uses `retailers.carriageways()` on the packed street faces. Project each generated triangle to its convex hull in plan and query with the `intersects` predicate. The revised service loop and approach gave zero contacts across all 128,261 triangles, including all 29,509 that extend into the 0.141–3.8 m ground band. The nearest projected separation was 0.286 m.

The mapped approach loop (way 925615272) uses an estimated 2.98 m carriageway. The western arc moves up to 1.53 m east of the mapped centreline so the path can pass beside the drum. The driveway junctions remain fixed.
