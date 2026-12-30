# London model quality

Work on one complete city. Continue inside the present boundary unless an expansion is requested. Keep the Gherkin and 20 Fenchurch Street as visual references in every pass.

## Every change to the scene

1. Inspect the highest remaining generic buildings, the important sights on popular routes and the least convincing street scenes. Start at ground level as well as above the roofs. Revisit weak areas without waiting for another list of addresses.
2. Check the actual footprint of each landmark and every prominent neighbouring building, including ordinary blocks that dominate a park edge, shopping street or junction. Identify the address and inspect real exterior photographs before modelling. Use listings and project records to check floor counts and dimensions. Distinguish verified frontage from representative infill in the [reference register](Tests/Elevations.md). Record the links, estimated dimensions and the era represented. Compare the massing, roofline, structure, façade depth, materials, entrances, neighbours and interior light with the references. A taller extrusion or a denser window pattern alone leaves the work open.
3. Follow each approach through its next junction. Inspect both directions, bends, lane counts, kerb returns, islands, road markings, crossings, paving, drains, street furniture, bus stops and the lower floors alongside. Keep local exceptions such as the red Mall. Only assign mapped or verified directions. Keep geometry out of live lanes and the camera path.
4. Run `./check.sh` and `python Tests/Elevations.py` on the packed model. The thirteen street samples and six tower checks flag regressions. They do not judge visual quality. Investigate failing locations before changing the reference. When editing the lane layer, regenerate it against the same extract as royal.json and run `python Tests/Paint.py` in the geometry environment.
5. Compare identical cameras against the last release. Review every map and street camera in daylight and dusk, including the Gherkin, 20 Fenchurch Street, both sides of the river, the parks and the western edge. Add street, skyline and detail cameras for the current work, including a full night view. Check movement, shimmer, joins, repeated façades, roof equipment, blocked sightlines, lighting and the handoff to neighbouring districts. Inspect any suspect thumbnail at full resolution.
6. Obtain a fresh independent critique of the actual images, packed model and tests. Record shortcomings, the weakest remaining locations and the next priority. Never equate a test count or a successful build with visual approval.

Keep navigation and rendering budgets stable. Preserve the most recent working version. Present new work separately for approval before publishing it.
