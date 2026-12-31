"""Replace the outer core's original pointed lofts at their recorded locations."""

import json

import district
import mesh
from riverside import crown


def run():
    source = json.loads((mesh.root / "Model/horizon.json").read_bytes())
    fine = ordinary = 0
    for i, (x, y) in enumerate(source["trees"]):
        if -1391 < x < -803 and 315 < y < 535:
            continue
        if -1150 < x < -907 and -382 < y < -166:
            continue  # Original Southwark planes stay in place.
        # This trunk lies across the tile join on a new carriageway.
        if (x, y) == (-766.79, -1432.12):
            x, y = -767.44, -1431.37
        h = 5.3 + (i * 31 % 14) * 0.46
        # The river walk and churchyards have individual forked leaders.
        if (-550 < y < 85 and x < -975) or (340 < y < 720 and x < -965):
            crown(x, y, 0.026, h, h * 0.313, i, small=True)
            fine += 1
        else:
            district.sapling(x, y, i, height=h)
            ordinary += 1
    print(ordinary, "sectioned crowns and", fine, "branching trees")
