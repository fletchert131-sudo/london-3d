"""Replace the outer core's original pointed lofts at their recorded locations."""

import json

import district
import mesh
from riverside import crown


# Keep the original species, height, crown and key. These 34 bases met the
# Great Dover Street and Tabard road surface or kerb. Move only those bases
# onto the nearest clear paving, allowing space for doors, lamps and trees.
TRINITY_VERGES = {
    (-374.25, -1414.97): (-373.462, -1415.773),
    (-189.8, -1288.37): (-189.336, -1287.834),
    (-224.14, -1260.2): (-222.907, -1258.775),
    (-548.27, -1208.6): (-546.762, -1208.906),
    (-563.0, -1192.15): (-561.934, -1191.235),
    (-579.73, -1172.44): (-578.775, -1171.62),
    (-324.78, -1156.36): (-323.386, -1155.675),
    (-184.53, -1122.17): (-182.487, -1119.359),
    (-196.51, -1121.85): (-197.466, -1123.165),
    (-189.44, -1119.03): (-187.768, -1115.52),
    (-382.48, -1101.32): (-382.178, -1102.32),
    (-231.87, -1096.92): (-228.704, -1100.595),
    (-227.74, -1092.03): (-225.211, -1088.485),
    (-222.72, -1091.16): (-222.295, -1090.565),
    (-229.61, -1086.98): (-228.838, -1085.898),
    (-246.61, -1086.53): (-246.96, -1087.021),
    (-245.58, -1075.34): (-244.926, -1074.423),
    (-196.02, -1064.84): (-199.628, -1064.71),
    (-267.27, -1063.41): (-265.29, -1060.427),
    (-274.88, -1058.18): (-272.984, -1055.322),
    (-284.39, -1051.73): (-282.558, -1048.969),
    (-290.54, -1045.35): (-289.767, -1044.185),
    (-194.5, -1044.86): (-192.012, -1044.95),
    (-302.55, -1041.52): (-298.065, -1038.87),
    (-310.24, -1033.84): (-309.064, -1031.967),
    (-323.15, -1026.47): (-322.08, -1024.545),
    (-343.59, -1024.27): (-343.01, -1026.796),
    (-193.39, -1011.75): (-190.819, -1011.843),
    (-315.44, -995.89): (-314.679, -996.1),
    (-193.09, -990.88): (-190.067, -990.989),
    (-580.78, -1270.77): (-581.854, -1270.127),
    (-456.1, -1242.84): (-453.713, -1241.462),
    (-526.71, -1149.54): (-527.461, -1149.962),
    (-541.3, -1094.82): (-540.647, -1094.557),
}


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
        x, y = TRINITY_VERGES.get((x, y), (x, y))
        h = 5.3 + (i * 31 % 14) * 0.46
        # The river walk and churchyards have individual forked leaders.
        if (-550 < y < 85 and x < -975) or (340 < y < 720 and x < -965):
            crown(x, y, 0.026, h, h * 0.313, i, small=True)
            fine += 1
        else:
            district.sapling(x, y, i, height=h)
            ordinary += 1
    print(ordinary, "sectioned crowns and", fine, "branching trees")
