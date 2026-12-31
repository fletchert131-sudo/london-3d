# Front gardens on the outer routes

The [garden layer](../Tools/frontyards.py) adds 712 entrances on 46 named streets. The short runs include the approaches to Kilburn, King’s Cross, the Oval, Brockwell Park, Canary Wharf, Greenwich, Loftus Road and Barnes. They also reach out to streets such as Somerset Road, Sherrard Road, Wells House Road and Woolacombe Road. Only the selected runs receive three-dimensional gardens.

## Street evidence

* [19–35 Balfe Street, King’s Cross](https://commons.wikimedia.org/wiki/File:19-35_Balfe_Street,_Kings_Cross,_June_2024.jpg) shows iron spearheads on a low stone base and shrubs behind the bars. [Messina Avenue, Kilburn](https://commons.wikimedia.org/wiki/File:Terraced_period_houses_in_Messina_Avenue,_NW6_-_geograph.org.uk_-_4753258.jpg) also shows red brick gateposts with overhanging pale caps. Its raised entrances have longer flights than the single step used here.
* [Gascony Avenue](https://commons.wikimedia.org/wiki/File:Gascony_Avenue,_London_NW6_-_geograph.org.uk_-_2968708.jpg) shows a low stock brick boundary with planting immediately behind it. [Marmora Road in East Dulwich](https://commons.wikimedia.org/wiki/File:Marmora_Road,_East_Dulwich_-_geograph.org.uk_-_4628688.jpg) supplied the local precedent for taller hedges at Upland Road.
* [Albany Road, Manor Park](https://commons.wikimedia.org/wiki/File:25,_Albany_Road,_Manor_park,_Essex.jpg) shows neighbouring rough stone and rendered walls, dark gates and flowers projecting above the coping. This informed the variation on the eastern routes. The images are references only.

## Placement

The December 2026 Greater London extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL, supplies the building footprints, roads, walking routes and mapped trees. The [house generator](../Tools/homes.py) infers the street wall and door side. Entrances, boundaries, paths, finishes and planting are representative choices. The map does not establish individual garden layouts or ownership.

On a single residential street wall 3.5–7.04 m wide, the path starts at the centre of the door bay, one quarter or three quarters of the way along the wall. Its stone threshold is 0.24 m above the district datum. The gate has 1.07 m clear between its caps. The measured gap available for the modelled gardens ranges from 1.82 to 10.36 m. Some paving has a diamond pattern. Open gates fold inward alongside the plants. Each shrub has a small dark centre and 36 sprays that use the existing leaf texture.

The selector follows the first pavement in front of each house, including separately mapped footways. A thin flat tail under the pavement closes the joint. The raised boundary stays inside the private side. Buildings, other gardens, reserved footprints, parks, rails, service lanes and trees restrict placement. The 3.8 m allowance around bus flags keeps the shelter and bench on Coldharbour Lane clear. The narrow Hurst Street frontage has too little space beside its mapped footway. Rymer Street carries gardens nearby. The separately modelled Stockwell Terrace and Bishop’s Park groups keep their own entrances.

## Geometry checks and views

Two isolated generations produced the same 370,128 finite triangles. All passed the packer’s area threshold and no ordered triangle repeated. The 712 path axes matched door centres calculated independently from the packed residential walls within 0.48 mm. Both street corners of each path landed on the packed pavement. A 1 m corridor along each path was clear of solid objects above the step.

The plan hull of each complete garden cleared 463,491 packed motor and service triangles by at least 9 cm. Hulls of the raised parts cleared 878,536 walking, pavement and cycle triangles by at least 8 cm. The comparison also checked nearby low faces of the packed buildings, shopfronts, street furniture and planting, including the Stockwell, East Bank and Hurst Street additions. These checks cover the geometry used in the preview. Inspect the joins in motion and at dusk after repacking.

| View | Eye in metres | Aim in metres | Field of view |
| --- | --- | --- | --- |
| Sherrard Road hedge and gate | 8750.56, 4031.05, 2.56 | 8754.31, 4025.19, 1.73 | 57° |
| Somerset Road tiles | 4392.49, 7584.53, 2.56 | 4399.96, 7585.36, 1.73 | 57° |
| Balfe Street railings | −2522.80, 2470.61, 1.88 | −2527.83, 2478.17, 2.12 | 57° |
| Upland Road planting | 1101.16, −5870.38, 2.56 | 1102.75, −5877.28, 1.73 | 57° |
| Clarence Road approach | −8361.27, 3505.00, 1.88 | −8359.68, 3516.78, 2.12 | 57° |
