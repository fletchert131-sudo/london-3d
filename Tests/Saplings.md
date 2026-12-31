# Street and park crowns

[The Royal Parks](https://www.royalparks.org.uk/visit/parks/brompton-cemetery/famous-graves-burials/london-plane) and [the Woodland Trust](https://www.woodlandtrust.org.uk/trees-woods-and-wildlife/british-trees/a-z-of-british-trees/london-plane) describe London planes in urban settings. Their spreading branches and lobed leaves inform the silhouette and the existing [leaf atlas](../Tools/trees.py). The street and park trees share an invented summer appearance. These references provide no species, pruning history or measured height for any individual site. See [Boroughs](Boroughs.md) for placement and coverage.

[Compact trees](../Tools/district.py) retain the same four solid trunk triangles. Four tilted lower sections carry forked branches and two oblique sections close the top, using twelve non-solid triangles in all for foliage. Leaf tags 65521 through 65532 identify the section and triangle half. Regular seeds wrap below 65521. [City](../Sources/City.metal) reconstructs continuous coordinates across each pair, filters the atlas with distance and reduces coverage at grazing angles. Very close fly-throughs can still reveal planes, fine leaf edges can shimmer and the smaller silhouette changes shadows. The detailed trees use their existing geometry and atlas mapping.

## Regression views

Use identical daylight and dusk cameras. Check the near left edge at Stockwell for horizontal spikes, then turn towards the foreground tree. Move across the pavement and look for broken forks, isolated leaves and visible rectangular edges. Check the broad canopy from above and the line of street trees from below.

| View | Eye | Aim | Vertical field of view |
| --- | --- | --- | --- |
| Stockwell Terrace | −2574.71, −4074.33, 14.36 | −2593.21, −4056.57, 7.41 | 56° |
| Stockwell near tree | −2574.71, −4074.33, 14.36 | −2583.03, −4076.99, 7.45 | 55° |
| Stockwell pavement | −2584.61, −4074.33, 1.81 | −2605.23, −4070.71, 5.10 | 50° |
| Hackney | 2018.70, 3738.12, 1.90 | 2016.00, 3721.00, 6.37 | 62° |
| Battersea | −4656.91, −2731.48, 1.96 | −4663.90, −2710.60, 5.60 | 55° |
| Greenwich | 6039, −3182, 96 | 6082.60, −3236.60, 1.10 | 59° |

For a controlled comparison, rebuild planting and parkland with the compact crown function from 899377a. Hold the current camera targets, clearance masks and tree sites fixed. Compare the decoded streams in face order. Require all trunk vertices, all collision flags and every face outside the 246,928 compact crowns to match. Require 12 finite, nondegenerate, non-solid foliage triangles per crown in tag order and no larger maximum horizontal vertex radius at any site. The lowest foliage vertex is 3.81 m above the model datum. This measurement describes the geometry and does not establish vehicle clearance.
