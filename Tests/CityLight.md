# City light · exterior study

This local study starts at 30 St Mary Axe and 20 Fenchurch Street. It tests a 640 m square centred at (128, 320) in the existing London grid. Its focus is what a person on the pavement sees under a tree, under an overhang and looking back towards the sun. Compare the street, the next junction and the reflections in the glass, then check the three tower silhouettes from a distance.

## Reference and interpretation

- The [Manhattan tree renderer](https://the-manhattan-project-grok.com/js/trees.js) suggests preserving leaf coverage across distances and lighting a crown as a volume. The [lighting study](https://the-manhattan-project-grok.com/js/lighting.js) informed the separation of warm sunlight from ambient colour. Lauren Tan's [conservatory](https://github.com/poteto/grok-5-aaa-experiments/tree/main/scenes/glass-conservatory) and [island](https://github.com/poteto/grok-5-aaa-experiments/tree/main/scenes/vaderskar) are references for transmitted light and the relationship between foliage and stone. London has its own artwork, sky, code and ray tracing. No external scene, asset or runtime service is required.
- The [20 Fenchurch planting project](https://uk.greenblue.com/project/20-fenchurch-street-london/) shows upright trees, branches above the walking route, metal grilles and pale stone. Compare the [Swiss Re plaza](https://www.gardenvisit.com/landscape_architecture/london_landscape_architecture/visitors_guide/swiss_re_plaza) and [street photograph](https://commons.wikimedia.org/wiki/File:30_St._Mary_Axe_(The_Gherkin)_-_geograph.org.uk_-_3814181.jpg). Keep the open approach to the tower. Tree locations and initial sizes come from the packed London scene. Species, growth, exact pruning, ironwork and stone colours are interpretations. The plane leaf is a local visual study, not a species inventory.
- No new building, vehicle, person, room, route or landmark. Lighting can change the appearance of existing windows, including reflections seen from outside the square. The old kerbs and road markings stay in place.

## Rebuild

Use the distributed full pack. From the project root on a ray-tracing Mac with Swift, Python 3.12, NumPy and Pillow, run each line separately.

```sh
python3 Tools/city_planes.py
mkdir -p .build
swiftc -swift-version 5 -warnings-as-errors -O -wmo Sources/{Flight,Navigation,Render,Sky,Tour}.swift Tools/CityLight.swift -o .build/city-light
.build/city-light Model/city-light.bin
python3 Tests/CityLight.py
./check.sh
```

The light bake can start with no previous city-light.bin. A change in geometry, including tips, needs a new bake. Test on the same GPU when comparing checksums. Changes in acceleration structures or floating point implementations may change samples on other devices.

## What the renderer does

1. Measure crown centres and the 92nd percentile radius for 84 mapped trees. Shorten distant sprays with a smooth shoulder, especially along the sides of the Fenchurch row. Store each adjusted index with its original and final positions. Only vertices used once as leaf tips are eligible. The engine verifies positions before it builds the acceleration structure. The total triangle count stays fixed. The 3,194 overlapping roof sprays above the street layer retain their old appearance.
2. Generate four original, branching plane sprays with lobed leaves. Carry coverage, pigment, wood separation and leaf folds through mipmaps. A view grazing the surface loses coverage. The shape of the whole crown drives highlights, with light passing through outer leaves. Look for blades that turn edge-on or sit away from the main crown. Forks and silhouettes still need work at close range.
3. Before packaging, sample 96 upward directions at 1,228,800 points in the actual model. Store two diffuse sunlight responses, visible sky and canopy cover at 2 m spacing. Interpolate these values for the low street layer, fading at the boundaries. The estimate can miss fine shadowing. Existing direct shadows and contact rays retain small details.
4. When settled, sample the solar disc with the existing direct ray and average the first exposures. While moving, keep the centre ray and estimate leaf transmission at the first blocker. The model never computes a new light field during flight. Glass retains the ray-traced scene. Stone, joint wear, bark and ironwork use surface shading rather than added paving geometry.

## Before widening the test

Keep identical ground cameras for sun, shade, dusk and night. Check the first moving frame, a steady turn and the transition to rest. Compare the same routes in both orders at fixed resolution and check actual frame delivery separately. Keep the preview local while the measured cost increase remains. Audit ordinary façades by address and photograph before changing them. Revisit the next junction on each approach and leave approved landmark geometry alone.
