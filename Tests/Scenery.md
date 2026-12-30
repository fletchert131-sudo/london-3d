# Scenery checks

Run `./check.sh` with the same model that will be packaged. FlightCheck reads the actual collision and render faces. In addition to all directed flights and fixed camera positions, it checks the following.

- Thirteen geographic samples measure asphalt, paving, white paint and yellow paint by the projected area of matching triangles. The reference is the model through Knightsbridge, with margins for small edits. Samples overlap. Face areas can overlap too, so their sums do not measure the length or extent of the street network.
- Six landmark envelopes must retain their roof heights, vertical distribution and material variety. Compare the Shard, Gherkin and 20 Fenchurch Street against the previous release before judging the new towers.
- Divider and arrow marks have dedicated surface identifiers. Run `python Tests/Paint.py` after installing the geometry dependencies. This reads the seven packed sections, checks extents and tests the new paint against the existing western crossing and kerb paint. It also checks arrowheads against lane separators and measures the ground contact of new lamp bases, planters and bollards against the paving below them.

These checks catch missing layers and overlaps. They cannot tell which direction a real lane runs, whether an entrance matches the street or whether a façade resembles its reference. Inspect the daylight, dusk and night views before accepting changes. When correcting a street, check the next junction at both ends.

## Park edge and station streets

[Check these six buildings against their references](Elevations.md). Run `python Tests/Elevations.py` for independent measurements of their packed geometry and the bus stop markings. Keep individual addresses separate from representative stretches of street.

## Western tower references

- [Brunel Building, structural steel award](https://steelconstruction.info/structural-steel-design-awards/brunel-building-london) and [façade contractor](https://www.permasteelisagroup.com/project/brunel-building/). Follow the exposed diagrid past the top of the glass, leaving both terraces open. The node plates, webs, ties and splice positions interpret the frame.
- [Westmark, New London Architecture](https://www.nla.london/projects/westmark) and [curved spandrels](https://www.grc-gbgroup.co.uk/case-study/westmark-tower-at-west-end-gate-london/). Use a continuous pale perimeter with bronze window framing. Retain the model’s 100 m map datum. [The window system supplier](https://www.aluk.com/en/projects/westmark-tower) gives a different overall height. The model approximates the curves and bay count.
- [Thirty High, formerly Portland House](https://www.watkinspayne.co.uk/case-studies/thirty-high/) and [Westminster planning record](https://westminster.moderngov.co.uk/documents/s34089/ITEM%252001%2520-%2520PORTLAND%2520HOUSE%2520BRESSENDEN%2520PLACE%2520LONDON%2520SW1.pdf). Interpret the precast façade and glazed crown as a completed building. No scaffolding or construction staging.

Street details use the same OpenStreetMap extract and licence as the base model. The source supplies road geometry, mapped lane counts, direction and some permitted movements. Lane spacing, markings, wear, covers, lighting, interiors and furniture are illustrations. Exclude a tag where the original segment no longer matches or turn counts conflict with the road width.

## Review cameras

Run this from the repository root in zsh. It uses the app renderer offscreen. The output directory must be new. The labels on stdout associate each image number with a map or street location. The suffixes 1 and 2 indicate daylight and dusk.

```zsh
mkdir -p .build
swiftc -O -wmo -swift-version 5 Sources/{Flight,Navigation,Render,Sky,Tour}.swift Tests/SceneReview.swift -o .build/review
.build/review .build/scene-review
```

Review the rendered images at full size for weak spots. For the current batch also compare fixed lenses at the same time of day on the previous release. Keep only the evidence that identifies the build and supports the decision.
