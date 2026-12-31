import AppKit
import Metal
import simd

struct CameraBlock {
    let eye, right, up, forward: Q
    init(_ view: Viewpoint, _ width: Int, _ height: Int) {
        let scale = tan(view.fov * Float.pi / 360)
        eye = Q(view.eye, 0)
        right = Q(view.right, scale * Float(width) / Float(height))
        up = Q(view.up, scale)
        forward = Q(view.forward, 0)
    }
}
struct Frame {
    let now, last: CameraBlock
    let options, jitter: Q
}
struct Site {
    let name: String
    let view: Viewpoint
    init(_ name: String, _ eye: V, _ target: V, _ field: Float = 44) {
        self.name = name
        view = Viewpoint(eye, target, field)
    }
}
// Short street studies can be reached without crowding the map at Bank.
// A cut lets the pilot start under a roof, where an overhead flight can't land.
let innerStreets = [
    Site("Leadenhall Market", V(3.1, 334.38, 2.21), V(15.49, 331.19, 7.71), 76),
    Site("The arcade", V(21, 329.9, 2), V(50, 322, 6), 77),
    Site("Market crossing", V(63, 320, 1.9), V(71, 316.6, 4.8), 71),
    Site("Gracechurch Street", V(-6, 299, 2), V(10, 346, 4.3), 49),
    Site("St Peter’s", V(25, 363, 3), V(12, 364, 7), 69),
    Site("St Michael’s", V(-78.53, 386.47, 1.99), V(-77.8, 375.7, 5.5), 63),
    Site("Fenchurch Street", V(335, 254, 2), V(387, 290, 4.1), 50),
    Site("East India Arms", V(365, 277, 3.2), V(365, 267, 5.3), 62),
    Site("Shipwrights Arms", V(49, -583, 2.2), V(62, -595, 5.9), 53),
    Site("Old Fire Station", V(162, -629, 2), V(156, -616.2, 5.8), 61),
    Site("Tooley Street", V(149, -622, 2), V(88, -589, 3.5), 49),
    Site("Charing Cross Road", V(-3105, 385, 2.3), V(-3130, 465, 4.8), 69),
    Site("Foyles", V(-3132, 474, 2), V(-3145.7, 486, 6.4), 72),
    Site("Centre Point", V(-3261, 657, 83), V(-3140, 693, 57), 65),
    Site("St Giles", V(-3184, 700, 107), V(-3140, 694, 109), 40),
    Site("Tottenham Court Road", V(-3273, 895, 2), V(-3264, 875, 3), 54),
    Site("The Fitzroy Tavern", V(-3493, 943, 2), V(-3483, 967, 8.39), 69),
    Site("Goodge Street", V(-3455, 1185, 2), V(-3467, 1180, 6), 64),
    Site("Heal’s", V(-3492, 1237, 2), V(-3479, 1236, 6.25), 68),
    Site("Howland Street", V(-3667, 1299, 2.2), V(-3742, 1243, 5.6), 60),
    Site("The aerial galleries", V(-3809, 1294, 133), V(-3769.82, 1278.65, 123), 41),
    Site("Above Fitzrovia", V(-3904, 1356, 166), V(-3769, 1278, 136), 43),
    Site("Adelphi Theatre", V(-2664.438, -14.754, 2), V(-2660.228, 5.327, 7.4), 59),
    Site("Vaudeville Theatre", V(-2613.421, 18.447, 2.1), V(-2622.138, 31.864, 9.1), 65),
    Site("80 Strand", V(-2601.553, 36.89, 2), V(-2601.473, 20.247, 7), 62),
    Site("Southampton Street stop", V(-2574.97, 56.546, 2), V(-2596.228, 41.542, 3.5), 60),
    Site("Strand kiosks", V(-2710.798, -46.019, 2), V(-2662.742, -5.001, 5), 60),
    Site("Strand crossing", V(-2739.223, -66.582, 1.86), V(-2760.989, -87.324, 3), 55),
    Site("Fitzroy Street", V(-3713, 1296, 2.2), V(-3727, 1306, 6), 68),
    Site("The Howland crossing", V(-3706, 1272, 1.58), V(-3696, 1262, 1.58), 67),
    Site("Maple Street", V(-3819, 1318, 2), V(-3840, 1319, 4.3), 69),
    Site("Cleveland Street", V(-3872, 1316, 2.1), V(-3862, 1319, 3.4), 69),
    Site("The Carpenters Arms", V(-3626, 1325, 2), V(-3615, 1320, 4), 73),
    Site("Tower lights", V(-3818, 1317, 163), V(-3769.82, 1278.65, 159.4), 42),
    Site("The forecourt", V(-3933.705, -890.442, 6), V(-3976.473, -954.566, 11.4), 48),
    Site("The balcony", V(-3917.003, -932.132, 3.9), V(-3974.538, -955.685, 12.5), 36),
    Site("Victoria Memorial", V(-3850.018, -904.745, 21), V(-3893.55, -902.3, 13.6), 42),
    Site("The palace approach", V(-3780.854, -831.606, 46), V(-3962.849, -947.98, 10), 34),
    Site("The Mall", V(-3519.522, -659.342, 5), V(-3876.852, -891.293, 9), 39),
    Site("Admiralty Arch", V(-3116.767, -385.471, 5), V(-3070.314, -359.641, 12.5), 42),
    Site("Through the arch", V(-3092.509, -364.127, 2.03), V(-3070.801, -349.818, 6), 59),
    Site("Shaftesbury Memorial", V(-3463.9, -19.08, 5), V(-3473.9, 29.92, 11), 56),
    Site("The Quadrant", V(-3630.139, -7.742, 3.14), V(-3664.763, -10.233, 10), 56),
    Site("Regent Street", V(-3759.643, 98.362, 3.14), V(-3781.583, 125.262, 10), 56),
    Site("Pall Mall", V(-3547.907, -430.213, 3.14), V(-3573.557, -453.603, 10), 56),
    Site("Great Russell Street", V(-2856.901, 937.478, 6), V(-2896.053, 983.337, 13), 44),
    Site("The Great Court", V(-2869.587, 1006.587, 107), V(-2948.531, 1058.903, 20), 46),
    Site("Marble Arch gates", V(-5167.557, 326.668, 4), V(-5165.26, 359.83, 6.7), 35),
    Site("Hyde Park Corner", V(-4657.931, -834.727, 5), V(-4603.82, -824.88, 13), 38),
    Site("Brompton Road", V(-5537.182, -1169.255, 10), V(-5490.916, -1153.588, 18.5), 65),
    Site("Harrods clock", V(-5478.348, -1109.001, 3), V(-5484.186, -1147.613, 8), 51),
    Site("Victoria and Albert Museum", V(-6104, -1586, 2.8), V(-6099.35, -1539.3, 18.44), 58),
    Site("Science Museum", V(-6205.546, -1385.655, 6), V(-6226.24, -1381.1, 9), 70),
    Site("Waterhouse entrance", V(-6379.061, -1615.87, 6), V(-6380.4, -1557.67, 22.7), 57),
    Site("The rotunda", V(-6437.588, -885.034, 16), V(-6449.33, -994.3, 20), 39),
    Site("Albert Memorial", V(-6435.611, -916.116, 11), V(-6472.75, -849.178, 24), 45),
    Site("Kensington Palace", V(-7095, -515, 7), V(-7151.599, -543.328, 9), 38),
    Site("Royal Festival Hall", V(-2184.727, -400.659, 10), V(-2225.958, -440.634, 12), 51),
    Site("National Theatre", V(-2143.008, -166.704, 13), V(-2042.892, -294.707, 14), 32),
    Site("Bankside", V(-931.127, -12.309, 47), V(-1033.515, -242.634, 42), 34),
    Site("White Tower", V(496.239, -264.084, 35), V(584.66, -208.57, 15), 35),
    Site("Mount Street", V(-4616.249, -29.303, 2.35), V(-4604.868, -15.393, 5.15), 61),
    Site("South Audley Street", V(-4652.875, -42.905, 2.58), V(-4674.72, -45.025, 3.02), 56),
    Site("Chiltern Street", V(-4921.97, 1118.003, 2.35), V(-4931.552, 1125.859, 5.15), 61),
    Site("Montagu Square", V(-5176.907, 894.793, 2.35), V(-5173.73, 904.404, 5.15), 61),
    Site("The Brompton shops", V(-5851.882, -1759.462, 2.35), V(-5861.984, -1738.675, 5.15), 61),
    Site("Knightsbridge crossing", V(-5441.226, -1089.071, 2.58), V(-5421.934, -1077.485, 3.02), 56),
    Site("Ennismore Gardens", V(-5907.065, -1233.285, 2.35), V(-5899.267, -1217.119, 5.15), 61),
    Site("Kensington Gore", V(-6418.942, -934.088, 2.58), V(-6440.596, -928.478, 3.02), 56),
    Site("Italian Gardens", V(-6317.119, 46.692, 1.91), V(-6309.645, 89.19, 2), 48),
    Site("The Tazza Fountain", V(-6308.143, 1.51, 2.9), V(-6310.144, 22.438, 2.11), 42),
    Site("The Serpentine", V(-5742, -570, 2.1), V(-5684, -568, 2.37), 47),
    Site("Blue Bridge", V(-3480, -837, 3.43), V(-3520, -850, 2.51), 38),
    Site("Across the lake", V(-3513.9, -866.62, 2.813), V(-3526, -832, 3.04), 57),
    Site("Towards the palace", V(-3520.47, -848.66, 4.065), V(-3959, -973, 5.68), 34),
    Site("Harrods frontage", V(-5519.57, -1158.968, 2.5), V(-5495.137, -1157.871, 5.6), 56),
    Site("The hanging clock", V(-5503.126, -1156.404, 9.1), V(-5505.041, -1164.79, 10.6), 45),
    Site("Under the canopy", V(-5499.966, -1150.925, 2.25), V(-5491.664, -1154.252, 3.6), 57),
    Site("The windows", V(-5476.323, -1136.889, 1.79), V(-5476.55, -1141.905, 1.93), 58),
    Site("The bus stops", V(-5539.189, -1191.094, 2.6), V(-5518.578, -1166.111, 2.81), 58),
    Site("Above the awnings", V(-5463.735, -1113.411, 17), V(-5470.893, -1138.487, 17), 55),
    Site("Above Harrods", V(-5549, -1113, 116), V(-5466, -1186, 14), 65),
    Site("Marylebone High Street", V(-4675.086, 1139.519, 2.27), V(-4681.105, 1124.972, 4.7), 61),
    Site("Harley Street", V(-4350.065, 1044.424, 2.27), V(-4352.466, 1029.163, 4.7), 61),
    Site("Eaton Square", V(-4690.732, -1520.397, 2.27), V(-4706.428, -1524.459, 4.7), 61),
    Site("Queen’s Tower", V(-6436.0, -1349.0, 55), V(-6414.0, -1291.0, 64.032), 48),
    Site("Basil Spence Tower", V(-5637.0, -953.0, 51), V(-5709.0, -881.0, 62.04), 43),
    Site("Newcastle Place", V(-6021.0, 1246.0, 88), V(-6085.0, 1197.0, 70.0), 56),
    Site("Victoria skyline", V(-3890.0, -1342.0, 88), V(-3954.0, -1391.0, 70.7), 56),
    Site("The Sunken Garden", V(-7136, -482, 12), V(-7102, -473, 0), 54),
    Site("Cradle Walk", V(-7118.687, -493.727, 1.93), V(-7103.309, -489.309, 2.17), 58),
    Site("At the pool", V(-7127.225, -478.492, 1.65), V(-7106.848, -473.367, 1.2), 43),
    Site("Brunel Building", V(-6541, 946, 39), V(-6472, 1007, 28), 47),
    Site("Along the canal", V(-6566, 1042, 44), V(-6472, 1006, 28), 44),
    Site("The steelwork", V(-6506, 1027, 24), V(-6481, 1010, 27), 41),
    Site("The upper terraces", V(-6422.603, 986.836, 69.32), V(-6470.603, 1007.956, 51.32), 48),
    Site("North Wharf Road", V(-6453.278, 1015.711, 2.13), V(-6443.188, 992.817, 3), 59),
    Site("Westmark", V(-5990, 1293, 65), V(-6085, 1197, 49), 51),
    Site("The curved bays", V(-6040, 1173, 65), V(-6072, 1194, 65), 50),
    Site("Around the crown", V(-6115, 1249, 117), V(-6085, 1197, 88), 42),
    Site("Edgware Road", V(-6089.221, 1292.086, 3.2), V(-6102.127, 1297.622, 2.4), 53),
    Site("Sussex Gardens", V(-5823.242, 848.874, 11), V(-5832.653, 833.801, 0.2), 53),
    Site("Portland House", V(-4069, -1460, 74), V(-3954, -1391, 51), 53),
    Site("From Bressenden Place", V(-3985.596, -1407.568, 2.55), V(-3953.917, -1391.23, 18), 65),
    Site("Precast window bays", V(-3921, -1380, 65), V(-3943, -1380, 67), 42),
    Site("The turning lanes", V(-3982.289, -1432.169, 11), V(-3981.079, -1449.515, 0.2), 53),
    Site("Kensington Road", V(-7074.974, -865.145, 2.7), V(-7066.88, -865.66, 0.65), 53),
    Site("Park Modern", V(-7124, 5, 22), V(-7074, 56, 15), 44),
    Site("The Park", V(-7089, 38, 2.25), V(-7097, 50, 3.07), 56),
    Site("The Lancasters", V(-6806, 62, 14), V(-6749, 104, 10), 45),
    Site("The garden walk", V(-6814, 84, 7), V(-6769, 109, 6), 49),
    Site("The eastern houses", V(-6711, 112, 7), V(-6730, 122, 10), 55),
    Site("Bayswater Road", V(-6777, 75, 6), V(-6773, 86, 0.5), 52),
    Site("Great Western Hotel", V(-6319, 626, 3), V(-6339, 633, 11), 60),
    Site("The station canopy", V(-6325, 619, 2), V(-6339, 636, 5), 55),
    Site("Praed Street", V(-6265, 684, 2), V(-6253, 679, 3), 55),
    Site("The bus stop", V(-6199, 741, 4), V(-6179, 763, 1), 54),
    Site("Zig Zag Building", V(-3771, -1434, 16), V(-3725, -1413, 17), 50),
    Site("Kings Gate", V(-3677, -1412, 28), V(-3697, -1405, 26), 53),
    Site("The Ivy", V(-3683, -1415, 3), V(-3696, -1406, 5), 58),
    Site("123 Victoria Street", V(-3741, -1419, 3), V(-3756, -1444, 4), 53),
    Site("Angela Hooper Place", V(-3714, -1419, 2), V(-3719, -1387, 7), 57),
    Site("Thirleby Road", V(-3805, -1446, 2.1), V(-3798, -1458, 2.2), 58),
    Site("Victoria Street", V(-3685, -1418, 6), V(-3707, -1427, 1), 51),
    Site("Four shopfronts", V(-6263.368, 687.012, 2.16), V(-6251.352, 681.823, 3.72), 56),
    Site("The terrace", V(-6259.148, 692.203, 5.74), V(-6250.49, 682.6, 6.7), 59),
    Site("The coffee bar", V(-6258.029, 681.808, 1.83), V(-6256.693, 676.846, 2.128), 48),
    Site("Through the glass", V(-6259.76, 676.559, 1.85), V(-6256.705, 677.024, 1.96), 57),
    Site("The takeaway", V(-6256.6, 683.136, 1.829), V(-6252.555, 680.59, 2.18), 51),
    Site("British Collections", V(-6249.187, 689.834, 1.88), V(-6248.589, 684.314, 2.22), 49),
    Site("Mihbaj", V(-6248.346, 690.325, 1.81), V(-6244.041, 688.414, 2.207), 50),
    Site("The upper sashes", V(-6249.222, 691.647, 4.94), V(-6250.616, 682.486, 8.621), 58),
    Site("The Mercure", V(-6248.828, 687.822, 4.91), V(-6271.653, 683.716, 8.227), 54),
    Site("Along the gutter", V(-6245.32, 692.068, 1.677), V(-6260.637, 679.115, 2.56), 55),
    Site("The corner", V(-6278.911, 670.709, 3.214), V(-6264.393, 670.065, 6.64), 54),
    Site("After dark", V(-6266.312, 679.241, 2.12), V(-6251.508, 681.683, 3.61), 56),
    Site("The tavern windows", V(-3480.336, 953.419, 1.87), V(-3476.465, 964.143, 3.18), 59),
    Site("Inside the arcade", V(29.065, 329.461, 1.87), V(31.599, 323.324, 2.62), 59),
    Site("Books after hours", V(-82.529, 384.592, 1.87), V(-81.322, 387.943, 2), 62),
    Site("The flower window", V(92.433, -636.672, 1.87), V(95.07, -634.1, 1.98), 59),
    Site("Across the carriageway", V(-1721.267, 465.705, 1.09), V(-1711, 463, 1.1), 63),
    Site("The bookshop facade", V(-3129, 473, 2.14), V(-3147, 489, 9), 67),
    Site("Along the bookshelves", V(-3141.12, 479.902, 1.91), V(-3146, 487.2, 2.81), 61),
    Site("At road level", V(-4616.249, -29.303, 0.91), V(-4608, -24, 0.526), 52),
    Site("The dress window", V(-5470.616, -1132.758, 1.87), V(-5467.069, -1133.755, 1.98), 59),
    Site("The grocer", V(-6311.824, 634.678, 1.87), V(-6305.331, 633.289, 2.62), 59),
    Site("The jeweller", V(-3742.099, -1436.862, 1.87), V(-3742.597, -1440.389, 2), 62),
    Site("Evening on Mount Street", V(-4603.426, -21.941, 2.012), V(-4612, -18, 2.67), 57),
]
// Begin generated borough views
let boroughs: [(name:String, views:[Site])] = [
    ("Kilburn", [
        Site("Gaumont State", V(-7846.9555, 3520.4792, 2.74), V(-7852.2783, 3502.6113, 11.82), 79),
        Site("State tower", V(-7829.0861, 3491.8772, 32), V(-7855.2644, 3500.1654, 26), 48),
        Site("State entrance", V(-7848.0959, 3515.0855, 1.82), V(-7853.1084, 3501.9314, 3.96), 47),
        Site("Kilburn High Road", V(-7855.1556, 3558.4233, 38), V(-7863.7742, 3493.1951, 14), 48),
        Site("Kiln Theatre", V(-8004.5777, 3724.8019, 1.916), V(-8017.2699, 3717.5883, 4.97), 43),
        Site("Kiln cafe", V(-8013.5974, 3722.2748, 1.811), V(-8017.5199, 3717.5913, 2.036), 47),
        Site("Kiln Cinema", V(-8010.5612, 3663.5937, 1.933), V(-8015.3296, 3671.837, 3.433), 51),
        Site("Kilburn shopfronts", V(-7876.51, 3546.44, 1.94), V(-7875.77, 3535.65, 2.7), 59),
    ]),
    ("Camden Town", [
        Site("Camden High Street", V(-4116.7524, 3386.5859, 1.862), V(-4115.7666, 3394.3715, 4.951), 65),
        Site("Camden shopfronts", V(-4119.4813, 3396.6025, 1.776), V(-4114.8224, 3393.7236, 2.467), 65),
    ]),
    ("Lord’s Cricket Ground", [
        Site("Lord’s Cricket Ground", V(-6119.4714, 1940.1849, 119), V(-6124.7797, 2174.2614, 8), 41),
        Site("Lord’s Pavilion", V(-6149.3514, 2157.0389, 4.49), V(-6198.7936, 2121.3091, 11.161), 40),
        Site("Long Room balcony", V(-6171.6017, 2124.7966, 7.713), V(-6198.5775, 2122.7067, 10.369), 47),
        Site("Media Centre", V(-6118.5271, 2196.1909, 5.771), V(-6053.561, 2227.6459, 15.344), 36),
        Site("Nursery End", V(-6053.012, 2171.0358, 27.116), V(-6053.5035, 2232.6455, 18.729), 42),
        Site("Pavilion End", V(-6142.3463, 2164.3988, 3.039), V(-6123.8873, 2176.4281, 3.214), 52),
        Site("Grand Stand", V(-6080.5023, 2145.9503, 12.3), V(-6174.1002, 2216.2314, 11.42), 35),
    ]),
    ("St Pancras", [
        Site("St Pancras International", V(-2681.9358, 2199.8687, 52), V(-2822.485, 2222.8237, 27), 52),
        Site("The Midland Grand", V(-2788.4806, 2219.874, 8.6), V(-2859.9624, 2206.0772, 22), 55),
        Site("St Pancras clock tower", V(-2738.4552, 2231.7679, 46), V(-2778.7871, 2247.206, 49), 61),
        Site("Barlow train shed", V(-2814.2902, 2279.6642, 8.9), V(-2824.388, 2244.2801, 20), 61),
        Site("Pancras Road", V(-2783.0213, 2286.5389, 2.1), V(-2815.8601, 2322.589, 9), 59),
    ]),
    ("King’s Cross", [
        Site("King’s Cross Square", V(-2682.7529, 2287.9257, 2.2), V(-2695.7109, 2334.5421, 12), 61),
        Site("Western concourse", V(-2777.2933, 2391.1929, 2.3), V(-2742.5771, 2406.6778, 10), 60),
    ]),
    ("Emirates Stadium", [
        Site("Emirates Stadium", V(-1818.5008, 4803.2857, 175), V(-1658.289, 5017.195, 17), 47),
        Site("The North Bank", V(-1655.2478, 5102.1518, 22.4), V(-1662.4837, 5007.2751, 6.7), 57),
        Site("West Stand tunnel", V(-1694.7139, 5019.8575, 2.18), V(-1645.3306, 5014.9413, 8.4), 64),
        Site("Clock End", V(-1641.1329, 4973.8514, 23), V(-1659.54, 4953.2072, 32), 51),
        Site("Arsenal goalmouth", V(-1667.31, 4970.1623, 2.08), V(-1657.8294, 4964.4759, 3.07), 59),
        Site("Arsenal roof trusses", V(-1587.5792, 5052.8197, 60), V(-1622.2959, 5016.4913, 34), 56),
        Site("The Armoury", V(-1774.6338, 4923.9513, 2.8), V(-1738.5835, 4951.752, 13), 53),
        Site("Holloway Road", V(-1530.507, 4247.069, 1.94), V(-1540.337, 4251.929, 2.7), 59),
    ]),
    ("Hackney Empire", [
        Site("Hackney Empire", V(2036.5, 3931, 7.25), V(2018.4, 3956, 11.7), 55),
        Site("Mare Street", V(2033.8, 3956.85, 1.96), V(2017.6, 3957.01, 7.7), 68),
        Site("Town Hall Square", V(2021.24, 3916.5, 22.91), V(1979, 3903, 7.2), 48),
        Site("Hackney Town Hall", V(2008.21, 3899.32, 1.91), V(1980, 3903.78, 7.14), 43),
        Site("Hackney Picturehouse", V(2018.5, 3859.8, 2.61), V(2036.2, 3877.54, 7.02), 59),
        Site("Paragon Road", V(2032.23, 3836.1, 3.6), V(2043.97, 3856.81, 6.88), 61),
    ]),
    ("Brick Lane", [
        Site("Brick Lane", V(897.2053, 1613.0219, 1.781), V(889.3591, 1617.5842, 2.684), 54),
        Site("The Beigel Shop", V(897.089, 1610.1746, 1.82), V(890.7554, 1605.2291, 2.497), 48),
        Site("Crosstown", V(896.3373, 1612.4182, 1.891), V(889.76, 1613.655, 3.074), 64),
    ]),
    ("London Stadium", [
        Site("London Stadium", V(4987, 2870, 236), V(4722, 3197, 22), 41),
        Site("West Ham United", V(4721, 3144, 1.97), V(4719, 3239, 11), 56),
        Site("Olympic Park", V(5091, 3292, 128), V(4825, 3186, 27), 46),
        Site("The stands", V(4787, 3181, 17), V(4706, 3205, 8), 62),
        Site("Stadium approach", V(4875, 3140, 2.12), V(4828, 3197, 17), 55),
    ]),
    ("Aquatics Centre & Orbit", [
        Site("London Aquatics Centre", V(5057, 3256, 26), V(5130, 3358, 11), 44),
        Site("ArcelorMittal Orbit", V(5059, 3210, 63), V(4958, 3154, 54), 61),
    ]),
    ("Canary Wharf", [
        Site("Canary Wharf", V(4218, -514, 252), V(4617, -616, 110), 43),
        Site("One Canada Square", V(4499, -612, 1.95), V(4506, -586, 7.56), 43),
        Site("Canada Square Park", V(4654, -582, 2.51), V(4510, -558, 66.8), 77),
        Site("The pyramid", V(4433, -607, 246), V(4511, -558, 207.2), 39),
        Site("Canada Square towers", V(4760, -791, 248), V(4591, -559, 145), 41),
        Site("West India Docks", V(3761, -680, 117), V(4128, -717, 116), 46),
        Site("Newfoundland", V(4285, -654, 79), V(4124, -635, 98), 74),
        Site("Eden Dock", V(4146.33, -652.06, 2.063), V(4133.11, -645.76, 8.09), 61),
        Site("Landmark Pinnacle", V(4147, -836, 258), V(4095, -804, 220), 48),
        Site("South Dock promenade", V(4190, -771, 2.53), V(4136, -758, 10.3), 58),
    ]),
    ("South Dock", [
        Site("South Dock", V(4694, -925, 5.31), V(4822, -850, 80.63), 74),
        Site("One Park Drive", V(4769, -903, 137.4), V(4822, -847, 123.4), 43),
        Site("Wardian London", V(4229.3113, -750.9433, 127), V(4309.1219, -929.7568, 91), 64),
        Site("Wards Place", V(4304.5693, -978.0078, 2.25), V(4305.536, -955.5277, 6.45), 59),
        Site("Wardian gardens", V(4314.1576, -891.2016, 32), V(4322.8769, -904.9484, 33), 57),
        Site("The Observatory", V(4362.6406, -892.7482, 197), V(4321.0488, -920.875, 176), 56),
        Site("Hampton Tower", V(4517.7662, -852.9138, 161), V(4669.07, -993.0, 117), 63),
        Site("Marsh Wall hotels", V(4178, -822, 91), V(4240, -936, 53), 69),
        Site("Admirals Way", V(4479, -928.37, 2.04), V(4449, -927.22, 4.45), 65),
        Site("South Quay swing bridge", V(4388, -870, 43), V(4453, -892, 10), 58),
        Site("Heron Quays towers", V(4521.7593, -995.1691, 112), V(4500.5662, -825.0314, 77), 72),
        Site("The Pelligon", V(4549.8195, -786.8986, 2.25), V(4566.7443, -812.1682, 7.2), 66),
    ]),
    ("The O2", [
        Site("The O2", V(6481, -515, 179), V(6077, -781, 34), 36),
        Site("Millennium Dome", V(5783, -1043, 256), V(6088, -780, 25), 39),
        Site("Dome cables", V(6193, -856, 92), V(6080, -782, 57), 41),
        Site("Up at The O2", V(6115, -848, 58), V(6088, -780, 55), 45),
        Site("Peninsula Square", V(6196, -931, 1.94), V(6181, -907, 4.83), 44),
        Site("Greenwich Peninsula", V(5943, -418, 47), V(6061, -724, 36), 40),
    ]),
    ("Royal Naval College", [
        Site("Maritime Greenwich", V(5336, -2712, 118), V(5453, -3004, 13), 38),
        Site("Old Royal Naval College", V(5426.4923, -2869.6175, 2.08), V(5489.8138, -2987.7124, 13), 44),
        Site("Painted Hall", V(5479.8064, -2955.2933, 1.96), V(5460.2036, -2991.1076, 16.72), 58),
        Site("Greenwich domes", V(5487.1675, -3067.4243, 64), V(5483.7345, -2978.4906, 26), 41),
        Site("Queen’s House", V(5566.0217, -3134.0727, 8), V(5605.9331, -3200.043, 7), 29),
    ]),
    ("Cutty Sark", [
        Site("Cutty Sark", V(5130.2477, -2971.668, 23), V(5199.3334, -3008.9261, 21), 46),
        Site("Cutty Sark rigging", V(5197.6914, -3050.0029, 27), V(5196.4008, -2995.2002, 21), 54),
        Site("Cutty Sark bow", V(5200.1413, -2964.9676, 2.31), V(5193.4937, -2988.7544, 8.97), 56),
        Site("Greenwich foot tunnel", V(5159.9123, -2991.4097, 3), V(5160.26, -2965.78, 6.4), 46),
    ]),
    ("Battersea Power Station", [
        Site("Battersea Power Station", V(-4004.0437, -2910.3073, 30), V(-4161.7401, -3090.4651, 44), 37),
        Site("Power Station Park", V(-4141.6387, -2981.2272, 1.87), V(-4153.4104, -3057.4861, 39), 66),
        Site("North entrance", V(-4133.2534, -3031.224, 1.86), V(-4154.9305, -3055.1009, 10), 53),
        Site("Electric Boulevard", V(-4196.4619, -3233.3371, 1.9), V(-4184.7644, -3208.2738, 12.2), 65),
        Site("The wash towers", V(-4090.406, -3036.6186, 52), V(-4132.2524, -3068.3185, 44), 42),
        Site("Boiler House Square", V(-4246.1742, -3018.5007, 148), V(-4168.4386, -3129.9509, 47), 53),
        Site("The Coaling Jetty", V(-4202.4122, -2931.9161, 2.16), V(-4162.0923, -3050.4417, 38), 57),
    ]),
    ("The Oval", [
        Site("The Oval", V(-2074.7975, -3157.7952, 173), V(-2111.1319, -2913.8243, 7), 46),
        Site("Oval Pavilion End", V(-2102.0688, -2929.7855, 1.811), V(-2120.5092, -2907.0021, 3.163), 53),
        Site("Micky Stewart Members’ Pavilion", V(-2080.7796, -2933.9176, 7.31), V(-2056.8518, -2981.8806, 12.31), 43),
        Site("Vauxhall End", V(-2156.5103, -2924.499, 10.6), V(-2171.9297, -2856.6087, 15), 39),
        Site("Surrey’s clock", V(-2066.2742, -2966.2532, 21), V(-2056.2016, -2982.6405, 24), 41),
        Site("Galadari Stand", V(-2178.1677, -2918.5368, 9.6), V(-2053.0467, -2850.9665, 12.1), 48),
        Site("The gasworks from the stands", V(-2064.8556, -2980.8322, 21.2), V(-2071.4528, -2814.0718, 18), 39),
        Site("Kennington gasholder", V(-2007.38, -2823.21, 31), V(-2049.38, -2759.21, 18), 58),
    ]),
    ("Brixton", [
        Site("Brixton Academy", V(-2108.0463, -5001.5224, 2.5), V(-2111.2356, -4982.3864, 7.6), 53),
        Site("Stockwell Road", V(-2126.7384, -4993.3847, 4.5), V(-2118.1404, -4980.4958, 6.8), 58),
        Site("Astoria entrance", V(-2104.9884, -4994.3218, 1.75), V(-2110.6766, -4985.7401, 4.85), 63),
        Site("The Ritzy", V(-2139.7565, -5419.7445, 2.35), V(-2123.1633, -5419.8999, 5.95), 54),
        Site("Electric Palace", V(-2133.0032, -5410.093, 6.3), V(-2123.7267, -5417.7733, 8.85), 44),
        Site("Tate Library", V(-2122.0572, -5465.2377, 2.18), V(-2116.1064, -5449.6032, 6.1), 52),
        Site("Brixton Oval", V(-2144.5038, -5472.107, 29), V(-2112.0427, -5434.54, 6), 48),
    ]),
    ("Electric Avenue", [
        Site("Electric Avenue", V(-2125.26, -5305.07, 2.26), V(-2094.62, -5311.37, 5.63), 60),
        Site("Brixton Market", V(-2043.18, -5313.15, 1.86), V(-2075, -5313, 2.34), 53),
        Site("Bonanza Stores", V(-2114.32, -5313.1, 6.98), V(-2107.65, -5300.7, 9.37), 84),
        Site("Market pitches", V(-2117.17, -5308.27, 1.81), V(-2111.25, -5311.3, 1.83), 56),
        Site("Electric Lane", V(-2045.6, -5311.12, 3.35), V(-2031.87, -5317.54, 5.44), 62),
    ]),
    ("Brockwell Park", [
        Site("Brockwell Lido", V(-1536.8159, -6264.6473, 62), V(-1524.7338, -6332.9921, 0), 53),
        Site("Lido clock", V(-1532.0907, -6309.4276, 1.92), V(-1531.3526, -6346.4528, 1.9), 39),
        Site("Poolside café", V(-1504.9022, -6356.1159, 2.32), V(-1511.0548, -6305.1734, 1.94), 37),
        Site("The changing rooms", V(-1491.3259, -6333.0384, 1.8), V(-1492.8545, -6352.0108, 1.91), 47),
        Site("Brockwell Hall", V(-1493.2981, -6738.0787, 3.1), V(-1490.9156, -6767.984, 5.48), 43),
        Site("Glassmakers Café", V(-1484.2106, -6796.7423, 3.66), V(-1488.5336, -6775.2177, 5), 47),
        Site("The stables", V(-1513.4598, -6786.1296, 2.31), V(-1514.965, -6795.1396, 3.37), 59),
        Site("The hall and yard", V(-1495.3693, -6827.927, 32), V(-1500.8397, -6779.4082, 3), 49),
    ]),
    ("Wimbledon Centre Court", [
        Site("Wimbledon Centre Court", V(-9002.7792, -8582.7678, 103), V(-8997.5915, -8467.7804, 7), 54),
        Site("Centre Court baseline", V(-8982.2526, -8491.6089, 2.15), V(-8992.4894, -8477.7508, 4.03), 58),
        Site("The Royal Box", V(-8983.6378, -8462.9989, 5.3), V(-8984.1074, -8494.1307, 4.5), 56),
        Site("Umpire’s chair", V(-8997.4216, -8475.9274, 1.97), V(-8999.4616, -8482.5655, 1.8), 52),
        Site("Centre Court clock", V(-8990.7779, -8469.461, 2.23), V(-8995.7103, -8458.5052, 2.25), 56),
        Site("Centre Court roof", V(-8989.372, -8471.5499, 10.3), V(-9007.5926, -8450.4317, 18), 59),
    ]),
    ("All England Club", [
        Site("The All England Club", V(-8986.613, -8541.9186, 2.14), V(-8980.538, -8521.96, 6.8), 58),
        Site("No. 1 Court", V(-9013.8898, -8314.6579, 13.6), V(-9045.6493, -8302.6025, 4.61), 57),
        Site("The outside courts", V(-8890.3618, -8552.2008, 34), V(-8968.4158, -8526.99, 3), 57),
    ]),
    ("Loftus Road", [
        Site("Loftus Road", V(-10136.3595, -208.6446, 135), V(-10246.6772, -72.065, 9), 44),
        Site("Stanley Bowles Stand", V(-10279.0083, -42.1535, 2.08), V(-10246.8689, -110.1171, 8), 43),
        Site("School End", V(-10216.2276, -99.8646, 2.18), V(-10300.818, -72.9486, 9), 39),
        Site("The Loft", V(-10261.2686, -47.1834, 1.91), V(-10194.9363, -78.0546, 7.3), 41),
        Site("South Africa Road Stand", V(-10221.68, -107.5634, 4), V(-10244.6041, -36.1247, 8), 46),
        Site("Loftus Road entrance", V(-10210.8913, 10.0104, 1.91), V(-10241.1101, -10.283, 7), 44),
        Site("School End turnstiles", V(-10302.2145, 0.083, 1.89), V(-10303.1972, -15.2158, 3.5), 62),
    ]),
    ("Craven Cottage", [
        Site("Craven Cottage", V(-9351.9495, -4011.5287, 131), V(-9518.8664, -3902.4014, 10), 48),
        Site("The Riverside Stand", V(-9684.1803, -4055.7517, 8), V(-9580.1075, -3927.0899, 13), 36),
        Site("The Johnny Haynes Stand", V(-9540.6935, -3944.7403, 5), V(-9479.2662, -3880.6568, 8), 42),
        Site("Hammersmith End", V(-9489.17, -3935.2362, 1.85), V(-9547.4229, -3864.6983, 8), 49),
        Site("The Cottage", V(-9465.9217, -3935.9553, 6), V(-9455.6257, -3944.4873, 5.6), 45),
        Site("Stevenage Road", V(-9429.4705, -3914.5004, 1.8), V(-9456.1766, -3893.4579, 5), 53),
        Site("Fulham Pier", V(-9574.1268, -3950.6745, 1.95), V(-9582.3408, -3926.9778, 3), 65),
        Site("The turnstiles", V(-9418.042, -3945.5228, 1.92), V(-9435.8615, -3934.7773, 3.3), 52),
        Site("Greswell Street", V(-9458.0566, -3844.3767, 1.82), V(-9451.0946, -3827.8898, 4.25), 53),
        Site("Finlay Street", V(-9387.4997, -3898.1585, 1.8), V(-9428.4237, -3929.3296, 4.25), 45),
        Site("Bishop's Park houses", V(-9412.3045, -3956.1096, 1.87), V(-9404.5959, -3936.3466, 4.83), 46),
        Site("Above Greswell Street", V(-9405.3742, -3800.1834, 25), V(-9456.056, -3846.4474, 6), 47),
        Site("The Finlay Street junction", V(-9414.4637, -3918.8358, 2.1), V(-9446.1586, -3943.6638, 6.2), 42),
        Site("Greswell Street crossing", V(-9455.9439, -3844.2141, 3.3), V(-9467.3344, -3848.1202, 1.21), 64),
    ]),
    ("Stamford Bridge", [
        Site("Stamford Bridge", V(-7375.4725, -2947.7784, 173), V(-7395.2598, -3145.1878, 15), 48),
        Site("The West Stand", V(-7350.973, -3141.7701, 2), V(-7432.4324, -3170.5688, 13.8), 48),
        Site("Matthew Harding Stand", V(-7379.4142, -3179.348, 2.1), V(-7417.3974, -3097.0845, 8), 53),
        Site("East Stand trusses", V(-7423.6352, -3134.7553, 2.4), V(-7364.8322, -3117.2564, 16), 61),
        Site("Millennium Reception", V(-7477.9311, -3237.5753, 1.8), V(-7470.4181, -3196.532, 13.91), 63),
        Site("Stamford Bridge roof", V(-7261.5411, -3177.3642, 102), V(-7360.8776, -3119.3447, 30), 49),
        Site("Stamford Gate", V(-7259.5979, -3270.9404, 2.16), V(-7265.2292, -3254.1752, 4.19), 47),
        Site("Britannia Gate", V(-7481.3444, -3304.8061, 2.01), V(-7478.93, -3282.5642, 3.74), 45),
        Site("The Shed End", V(-7425.1323, -3148.1253, 2.1), V(-7357.3218, -3184.4396, 9), 54),
        Site("Fulham Road", V(-8040.05, -3497.13, 1.94), V(-8029.93, -3493.31, 2.7), 59),
    ]),
    ("Barnes & Hammersmith", [
        Site("Barnes Pond", V(-11259.9687, -4115.9931, 5.16), V(-11292.5948, -4055.4638, 4.12), 42),
        Site("The Sun Inn", V(-11286.2864, -4059.3871, 1.87), V(-11302.8872, -4052.0492, 5.27), 49),
        Site("Church Road, Barnes", V(-11310.6007, -4072.8487, 2.03), V(-11313.7085, -4058.5761, 4.924), 52),
        Site("Barnes Green", V(-11263.5903, -4049.2877, 2.06), V(-11279.9742, -4042.7057, 8.1), 63),
        Site("Willows at Barnes Pond", V(-11286.5525, -4118.7409, 1.95), V(-11275.2645, -4085.5622, 3.21), 62),
        Site("Hammersmith Bridge", V(-10005.7482, -2349.1985, 7), V(-10093.2306, -2362.7569, 7.11), 51),
        Site("Putney Bridge", V(-9033.0394, -4829.3956, 3), V(-8927.7654, -4803.2733, 0), 43),
        Site("Fulham Railway Bridge", V(-8732.7248, -4811.4671, 7), V(-8684.9194, -4896.6413, 0.07), 46),
        Site("Wandsworth Bridge", V(-7036.8043, -5002.8976, 7), V(-7175.1982, -4999.4155, 0), 43),
    ]),
    ("Albert Bridge", [
        Site("Albert Bridge", V(-5508.641, -3106.8704, 10), V(-5706.3914, -3080.1912, 7), 41),
        Site("Albert Bridge lanterns", V(-5675.4538, -3174.2487, 1.92), V(-5689.6107, -3134.6652, 9), 54),
        Site("Battersea Bridge", V(-6217.4098, -3167.6694, 1.88), V(-6114.1333, -3200.0882, 1), 43),
        Site("Battersea Railway Bridge", V(-6460.195, -4070.448, 4), V(-6571.5567, -4100.1728, 0), 43),
    ]),
    ("Chelsea Bridge", [
        Site("Chelsea Bridge", V(-4616.2093, -2930.9404, 4), V(-4531.5201, -2846.4434, 5.5), 44),
        Site("Grosvenor Bridge", V(-4257.6019, -2749.4166, 15), V(-4363.166, -2829.68, 0), 43),
    ]),
    ("Vauxhall & Lambeth", [
        Site("Vauxhall Bridge", V(-3079.9994, -2522.6155, 4.7), V(-2944.6433, -2491.2349, 0), 44),
        Site("Lambeth Bridge", V(-2586.3795, -1621.9601, 6.1), V(-2678.5639, -1711.927, 0.1), 43),
        Site("The Vauxhall skyline", V(-2749, -2494, 116), V(-2995, -2823, 83), 35),
        Site("St George Wharf", V(-3115, -2677, 4.38), V(-3019, -2773, 71), 65),
        Site("The turbine crown", V(-2979, -2753, 168), V(-3015, -2773, 167.4), 46),
        Site("River Park Tower", V(-2957.627, -2744.9394, 135), V(-2973.5568, -2851.2702, 149), 64),
        Site("One Nine Elms", V(-2999.1912, -2835.293, 1.83), V(-2991.6997, -2849.0456, 6.28), 61),
    ]),
    ("Portobello Road", [
        Site("Electric Cinema", V(-8345.4692, 627.496, 2.093), V(-8357.5157, 624.7026, 4.923), 53),
        Site("Portobello Market", V(-8345.347, 607.0236, 1.918), V(-8351.1199, 620.7587, 2.007), 52),
        Site("Portobello Road", V(-8353.009, 630.9194, 1.889), V(-8358.0978, 625.8788, 3.672), 65),
    ]),
]
// End generated borough views
let streets = innerStreets + boroughs.flatMap { $0.views }
func firstStreet(_ group: Int) -> Int {
    innerStreets.count + boroughs.prefix(group).reduce(0) { $0+$1.views.count }
}
let originalPinCount = 31
let sites = [
    Site("The Shard", V(66, -1035, 236), V(-39, -366, 159), 33.6),
    Site("City skyline", V(576, -612, 61), V(95, 395, 106), 25),
    Site("The crown", V(-255, -729, 278), V(-139, -610, 252), 46),
    Site("Leadenhall", V(106, 203, 116), V(145, 435, 129), 56),
    Site("The Gherkin", V(463, 402, 127), V(288, 503, 106), 51),
    Site("London Bridge", V(-231, -208, 4.65), V(-143, -609, 131), 48),
    Site("Tower Bridge", V(752, -783, 87), V(634, -493, 49), 31),
    Site("River light", V(624, -476, 65), V(-142, -610, 105), 34),
    Site("HMS Belfast", V(91, -227, 27), V(245, -376, 10), 43),
    Site("Walkie Talkie", V(162, -108, 63), V(66, 144, 82), 40),
    Site("One Angel Court", V(-265, 709, 72), V(-186, 593, 62), 44),
    Site("Bank junction", V(-315.55, 386.077, 2.5), V(-239.437, 397.902, 10), 32),
    Site("Mansion House", V(-300.1438, 389.5198, 3.1), V(-333.525, 366.3511, 10.38), 47),
    Site("No 1 Poultry", V(-340.4438, 383.5856, 5.97), V(-387.36, 380.78, 15.37), 47),
    Site("The Ned", V(-362.1399, 360.3205, 3.27), V(-385.4416, 399.5867, 17.17), 56),
    Site("Cheapside", V(-584, 439, 1.909), V(-599, 435, 2.188), 56),
    Site("St Mary-le-Bow", V(-679, 472, 34), V(-632, 438, 32), 67),
    Site("St Paul’s", V(-1100, 411, 21), V(-1035, 418, 27), 70),
    Site("Ludgate Hill", V(-1261, 451.4, 2.11), V(-1184, 435.9, 11), 43),
    Site("Fleet Street", V(-1588, 477, 1.97), V(-1555, 484, 4.931), 46),
    Site("Royal Courts", V(-1994, 372, 5), V(-1984, 408, 17), 66),
    Site("Somerset House", V(-2294, 169, 3.3), V(-2268, 118, 11), 46),
    Site("The Strand", V(-2623, 18, 3), V(-2560, 57, 6), 43),
    Site("Trafalgar Square", V(-2978, -351, 57), V(-3021, -191, 21), 38),
    Site("Horse Guards", V(-2901, -570, 10), V(-2955, -574, 16), 46),
    Site("Whitehall", V(-2876, -833, 4), V(-2887, -808, 5), 40),
    Site("Westminster Abbey", V(-3113, -1141, 24), V(-3054, -1166, 30), 64),
    Site("Big Ben", V(-2683, -1007, 32), V(-2782, -1032, 44), 57),
    Site("Parliament", V(-2548, -1016, 29), V(-2782, -1139, 29), 42),
    Site("London Eye", V(-2681, -826, 35), V(-2441, -735, 56), 42),
    Site("BT Tower", V(-3913, 1379, 156), V(-3753, 1276, 125), 49),
    Site("Buckingham Palace", V(-3927.385, -901.847, 8), V(-3973.722, -958.74, 10), 48),
    Site("Piccadilly Circus", V(-3463.9, -19.08, 5), V(-3473.9, 29.92, 11), 56),
    Site("British Museum", V(-2856.901, 937.478, 6), V(-2896.053, 983.337, 13), 44),
    Site("Marble Arch", V(-5167.557, 326.668, 4), V(-5165.26, 359.83, 6.7), 35),
    Site("Wellington Arch", V(-4648.907, -846.493, 6), V(-4603.82, -824.88, 13), 38),
    Site("Harrods", V(-5537.182, -1169.255, 10), V(-5490.916, -1153.588, 18.5), 65),
    Site("Royal Albert Hall", V(-6437.588, -885.034, 16), V(-6449.33, -994.3, 20), 39),
    Site("Natural History Museum", V(-6379.061, -1615.87, 6), V(-6380.4, -1557.67, 22.7), 57),
    Site("Tate Modern", V(-931.127, -12.309, 47), V(-1033.515, -242.634, 42), 34),
    Site("Tower of London", V(496.239, -264.084, 35), V(584.66, -208.57, 15), 35),
]

// Estimate pressure against the active display, including headroom for
// completion and compositing. Respond to sustained misses, never a lone hitch.
struct MotionBudget {
    private(set) var level = 0
    private var slow = 0, fast = 0
    private var waking = false

    mutating func startStroke() {
        // The first few frames arrive while the GPU is still at idle clocks.
        // Recover after a short sequence of inexpensive frames.
        if level == 0 {
            level = 2
            waking = true
            fast = 0
            slow = 0
        }
    }
    mutating func add(_ ms: Double, hz: Double) {
        guard ms.isFinite, ms > 0 else { return }
        let slot = 1000 / min(max(60, hz), 120)
        slow = ms > slot * 0.78 ? slow + 1 : max(0, slow - 1)
        let threshold = level == 3 ? 0.64 : (waking ? 0.58 : (level == 2 ? 0.51 : 0.48))
        fast = ms < slot * threshold ? fast + 1 : 0
        if slow >= 3 && level < (ms > slot * 0.99 ? 3 : 2) {
            level += 1
        } else if fast >= (waking ? 10 : 48) && level > 0 {
            level -= 1
            if waking && level > 0 { fast = 0; slow = 0; return }
        } else { return }
        waking = false
        slow = 0
        fast = 0
    }
}

final class Renderer {
    let device: MTLDevice
    let queue: MTLCommandQueue
    let trace, present, reduceLights, blurLights: MTLComputePipelineState
    let relief, lamps, glow: MTLTexture
    let foliage, displays, aggregate: MTLTexture
    let windows, courses: MTLBuffer
    let sky: MTLTexture
    let faces: MTLBuffer
    let geometry: MTLAccelerationStructure
    let walls: Solids
    private var radiance = [MTLTexture]()
    private var history = [MTLTexture]()
    // One native size and up to four in-motion sizes, including overload.
    // Never evict the native history during a burst of resolution changes.
    private var outputSize = SIMD2<Int>.zero
    private var spares: [([MTLTexture], [MTLTexture])] = []
    var motionScale: Float = 0.73
    private var graceFrames = 0
    var holdingInput = false
    private var budget = MotionBudget()
    var refreshHz = 120.0
    var motionLevel: Int { budget.level }
    func observeMotion(milliseconds: Double) {
        budget.add(milliseconds, hz: refreshHz)
    }
    private(set) var traceWidth = 0
    var frame = 0
    private var previous: CameraBlock?
    var reset = true
    var light: Float = 0
    var showMesh = false {
        didSet { if showMesh != oldValue { reset = true } }
    }
    private(set) var settledFrames = 0

    init(root: URL) throws {
        guard let d = MTLCreateSystemDefaultDevice(), d.supportsRaytracing else {
            throw NSError(
                domain: "City", code: 1, userInfo: [NSLocalizedDescriptionKey: "Metal ray tracing is required."])
        }
        device = d
        func field(_ name: String, _ channels: Int) throws -> MTLTexture {
            let bytes = try Data(
                contentsOf: root.appendingPathComponent("Model/" + name + ".bin"), options: .mappedIfSafe)
            let width = name == "Outer/glow" ? 4480 : name == "lighting" ? 5900 : 1600
            let height = name == "Outer/glow" ? 4160 : name == "lighting" ? 2400 : 1600
            guard bytes.count == width * height * channels else { throw CocoaError(.fileReadCorruptFile) }
            let desc = MTLTextureDescriptor.texture2DDescriptor(
                pixelFormat: channels == 4 ? .rgba8Unorm : channels == 2 ? .rg8Unorm : .r8Unorm, width: width, height: height, mipmapped: false)
            desc.storageMode = .shared
            let tex = d.makeTexture(descriptor: desc)!
            bytes.withUnsafeBytes {
                tex.replace(
                    region: MTLRegionMake2D(0, 0, width, height), mipmapLevel: 0, withBytes: $0.baseAddress!,
                    bytesPerRow: width * channels)
            }
            return tex
        }
        relief = try field("backdrop", 4)
        lamps = try field("lighting", 4)
        glow = try field("Outer/glow", 2)
        let q = d.makeCommandQueue()!
        queue = q
        var code = try String(contentsOf: root.appendingPathComponent("Sources/City.metal"), encoding: .utf8)
        for source in ["Weather", "Windows", "Bank", "Praed", "Street"] {
            let sub = try String(
                contentsOf: root.appendingPathComponent("Sources/\(source).metal"), encoding: .utf8)
            code = code.replacingOccurrences(of: "#include \"\(source).metal\"", with: sub)
        }
        let lib = try d.makeLibrary(source: code, options: nil)
        sky = try cloudField(d, lib, q)
        let mask = try Data(contentsOf: root.appendingPathComponent("Model/leaves.bin"))
        guard mask.count == 1024 * 1024 * 4 else { throw CocoaError(.fileReadCorruptFile) }
        let leaf = MTLTextureDescriptor.texture2DDescriptor(
            pixelFormat: .rgba8Unorm, width: 1024, height: 1024, mipmapped: true)
        leaf.storageMode = .shared
        leaf.usage = .shaderRead
        let leaves = d.makeTexture(descriptor: leaf)!
        mask.withUnsafeBytes {
            leaves.replace(
                region: MTLRegionMake2D(0, 0, 1024, 1024), mipmapLevel: 0, withBytes: $0.baseAddress!,
                bytesPerRow: 4096)
        }
        foliage = leaves
        // Immutable street materials. Upload once and build the complete mip chains
        // before the first render. No streaming or CPU work on a camera turn.
        func materialData(_ file: String) throws -> Data {
            try Data(contentsOf: root.appendingPathComponent("Model/"+file+".bin"), options: .mappedIfSafe)
        }
        func layers(_ file: String, _ width: Int, _ height: Int, _ depth: Int) throws -> MTLTexture {
            let data = try materialData(file)
            let stride = 4 * width * height
            guard data.count == stride * depth else { throw CocoaError(.fileReadCorruptFile) }
            let desc = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: .rgba8Unorm,
                width: width, height: height, mipmapped: true)
            desc.usage = .shaderRead
            desc.storageMode = .shared
            if depth > 1 { desc.textureType = .type2DArray; desc.arrayLength = depth }
            guard let result = d.makeTexture(descriptor: desc) else { throw CocoaError(.fileReadTooLarge) }
            data.withUnsafeBytes { bytes in
                for i in 0..<depth {
                    result.replace(region: MTLRegionMake2D(0,0,width,height), mipmapLevel: 0, slice: i,
                        withBytes: bytes.baseAddress!.advanced(by: stride*i), bytesPerRow: 4*width, bytesPerImage: stride)
                }
            }
            return result
        }
        func immutable(_ data: Data, capacity: Int) throws -> MTLBuffer {
            guard data.count > 0, data.count <= capacity,
                  let buffer = d.makeBuffer(length: capacity, options: .storageModeShared)
            else { throw CocoaError(.fileReadCorruptFile) }
            data.copyBytes(to: buffer.contents().assumingMemoryBound(to: UInt8.self), count: data.count)
            return buffer
        }
        let panes = try materialData("fronts")
        guard panes.count % 32 == 0 else { throw CocoaError(.fileReadCorruptFile) }
        let rooms = try materialData("Outer/rooms")
        guard panes.count <= 3016*32, !rooms.isEmpty, rooms.count % 32 == 0,
              rooms.count <= 22000*32 else { throw CocoaError(.fileReadCorruptFile) }
        var stock = Data(count: (3016+22000)*32)
        stock.replaceSubrange(0..<panes.count,with:panes)
        stock.replaceSubrange((3016*32)..<(3016*32+rooms.count),with:rooms)
        windows = try immutable(stock, capacity: stock.count)
        let paving = try materialData("courses")
        let fieldSize = 4480*1800*2
        guard paving.count > fieldSize, (paving.count-fieldSize)%16 == 0 else { throw CocoaError(.fileReadCorruptFile) }
        courses = try immutable(paving, capacity: fieldSize + 65536*16)
        aggregate = try layers("aggregate",1024,1024,1)
        displays = try layers("displays",768,384,66)
        let mips = q.makeCommandBuffer()!
        let blit = mips.makeBlitCommandEncoder()!
        blit.generateMipmaps(for: leaves)
        blit.generateMipmaps(for: aggregate)
        blit.generateMipmaps(for: displays)
        blit.endEncoding()
        mips.commit()
        trace = try d.makeComputePipelineState(function: lib.makeFunction(name: "traceCity")!)
        present = try d.makeComputePipelineState(function: lib.makeFunction(name: "develop")!)
        reduceLights = try d.makeComputePipelineState(function: lib.makeFunction(name: "gatherLights")!)
        blurLights = try d.makeComputePipelineState(function: lib.makeFunction(name: "softenLights")!)
        // Assemble directly in shared storage. The CPU validates every
        // vertex and index before the first ray or collision probe can run.
        var buffer: MTLBuffer?
        let pack = try CityMesh.load(root) { chunks, size in
            guard let b = d.makeBuffer(length: size, options: .storageModeShared) else {
                throw CocoaError(.fileReadTooLarge)
            }
            var offset = 0
            for part in chunks {
                part.copyBytes(to: b.contents().advanced(by: offset).assumingMemoryBound(to: UInt8.self),
                               count: part.count)
                offset += part.count
            }
            buffer = b
            // A pilot can outlive its renderer. Data retains the buffer.
            return Data(bytesNoCopy: b.contents(), count: size,
                        deallocator: .custom { [b] _, _ in withExtendedLifetime(b) {} })
        }
        guard let buf = buffer else { throw CocoaError(.fileReadCorruptFile) }
        faces = buf
        let mesh = MTLAccelerationStructureTriangleGeometryDescriptor()
        mesh.vertexBuffer = buf
        mesh.vertexBufferOffset = 16
        mesh.vertexStride = 12
        mesh.indexBuffer = buf
        mesh.indexType = .uint32
        mesh.indexBufferOffset = pack.indexOffset
        mesh.vertexFormat = .float3
        mesh.triangleCount = pack.count
        mesh.opaque = true
        let desc = MTLPrimitiveAccelerationStructureDescriptor()
        desc.geometryDescriptors = [mesh]
        let sizes = d.accelerationStructureSizes(descriptor: desc)
        geometry = d.makeAccelerationStructure(size: sizes.accelerationStructureSize)!
        let tmp = d.makeBuffer(length: sizes.buildScratchBufferSize, options: .storageModePrivate)!
        let cb = q.makeCommandBuffer()!
        let enc = cb.makeAccelerationStructureCommandEncoder()!
        enc.build(accelerationStructure: geometry, descriptor: desc, scratchBuffer: tmp, scratchBufferOffset: 0)
        enc.endEncoding()
        cb.commit()
        walls = Solids(pack)
        cb.waitUntilCompleted()
        if let err = cb.error { throw err }
    }

    func texture(_ width: Int, _ height: Int, _ format: MTLPixelFormat = .bgra8Unorm) -> MTLTexture {
        let desc = MTLTextureDescriptor.texture2DDescriptor(
            pixelFormat: format, width: width, height: height, mipmapped: false)
        desc.storageMode = format == .rgba16Float ? .private : .shared
        desc.usage = [.shaderRead, .shaderWrite]
        return device.makeTexture(descriptor: desc)!
    }
    func matches(_ v: Viewpoint) -> Bool {
        guard let last = previous else { return false }
        return last.eye == Q(v.eye, 0) && last.forward == Q(v.forward, 0)
            && last.up.w == tan(v.fov * Float.pi / 360)
    }
    @discardableResult func render(
        _ view: Viewpoint, _ dst: MTLTexture, drawable: MTLDrawable? = nil, native: Bool = false,
        done: ((MTLCommandBuffer) -> Void)? = nil
    ) -> MTLCommandBuffer {
        let now = CameraBlock(view, dst.width, dst.height)
        let prev = previous ?? now
        let motion =
            length(now.eye - prev.eye) + length(now.forward - prev.forward) * 90 + abs(now.up.w - prev.up.w) * 140
        let changed = motion >= 0.0005 && previous != nil
        // Mouse events may be coalesced. Do not switch buffers, invalidate
        // history and restart a native accumulation in the middle of a drag.
        if native || showMesh || (reset && !changed) { graceFrames = 0 }
        // A 60 Hz input stream can leave five or more empty display frames
        // between cursor deltas at 120 Hz. Hold the same quality through a short pause.
        else if changed {
            // Short pauses with the mouse still down should not start a
            // costly full-size still immediately before the next drag sample.
            let hz = min(120, max(60, refreshHz))
            graceFrames = Int(ceil(hz / (holdingInput && drawable != nil ? 6 : 12)))
        }
        else if graceFrames > 0 { graceFrames -= 1 }
        let moving = graceFrames > 0
        if !moving && settledFrames == 12 { budget = MotionBudget() }
        if changed && moving && drawable != nil && settledFrames >= 12 && motionScale < 1 && refreshHz > 85 {
            budget.startStroke()
        }
        let level = moving && drawable != nil && motionScale < 1 ? budget.level : 0
        let scale = level == 0 ? motionScale : min(motionScale, level == 1 ? 0.65 : (level == 2 ? 0.58 : 0.50))
        let factor = moving ? min(1, max(scale, (level == 3 ? 1100 : 1280) / Float(dst.width))) : 1
        let w = Int((Float(dst.width) * factor).rounded())
        let h = Int((Float(dst.height) * factor).rounded())
        traceWidth = w
        let output = SIMD2(dst.width, dst.height)
        if outputSize != output {
            outputSize = output
            spares.removeAll()
            history.removeAll()
            radiance.removeAll()
        }
        if history.first?.width != w || history.first?.height != h {
            let hit = spares.firstIndex { $0.0[0].width == w && $0.0[0].height == h }
            if !history.isEmpty { spares.append((history, radiance)) }
            if let index = hit {
                (history, radiance) = spares.remove(at: index)
            } else {
                if spares.count > 4 { spares.removeFirst() }
                history = [texture(w, h, .rgba16Float), texture(w, h, .rgba16Float)]
                radiance = (0..<2).map { _ in texture((w + 3) / 4, (h + 3) / 4, .rgba16Float) }
            }
            reset = true
        }
        settledFrames = motion < 0.0005 && !reset ? settledFrames + 1 : 0
        let n = frame % 16
        var u = Frame(
            now: now, last: prev,
            options: Q(Float(w), Float(h), light, (reset || motion > 50) ? 0 : (motion < 0.0005 ? 0.935 : 0.72)),
            jitter: Q(Float(n) * 0.754877666, Float(n) * 0.56984029, showMesh ? 1 : 0,
                      moving && motionScale < 1 ? Float(1 + (n & 3)) : 0))
        let cb = queue.makeCommandBuffer()!
        let enc = cb.makeComputeCommandEncoder()!
        func dispatch(_ ps: MTLComputePipelineState, _ x: Int, _ y: Int) {
            enc.setComputePipelineState(ps)
            enc.dispatchThreads(
                MTLSize(width: x, height: y, depth: 1),
                threadsPerThreadgroup: MTLSize(width: 16, height: 8, depth: 1))
        }
        enc.setBytes(&u, length: MemoryLayout<Frame>.stride, index: 0)
        enc.setBuffer(faces, offset: 0, index: 1)
        enc.setAccelerationStructure(geometry, bufferIndex: 2)
        enc.setTexture(sky, index: 2)
        enc.setTexture(relief, index: 3)
        enc.setTexture(lamps, index: 4)
        enc.setTexture(foliage, index: 5)
        enc.setTexture(displays, index: 6)
        enc.setTexture(aggregate, index: 7)
        enc.setTexture(glow, index: 8)
        enc.setBuffer(windows, offset: 0, index: 3)
        enc.setBuffer(courses, offset: 0, index: 4)
        enc.setTexture(history[frame & 1], index: 0)
        enc.setTexture(history[(frame + 1) & 1], index: 1)
        dispatch(trace, w, h)
        enc.setTexture(history[(frame + 1) & 1], index: 0)
        if light >= 2 {
            let x = radiance[0].width
            let y = radiance[0].height
            enc.setTexture(radiance[0], index: 1)
            dispatch(reduceLights, x, y)
            for i in 0..<2 {
                var axis = i == 0 ? XY(1, 0) : XY(0, 1)
                enc.setBytes(&axis, length: MemoryLayout<XY>.stride, index: 3)
                enc.setTexture(radiance[i], index: 0)
                enc.setTexture(radiance[1 - i], index: 1)
                dispatch(blurLights, x, y)
            }
            enc.setTexture(history[(frame + 1) & 1], index: 0)
        }
        enc.setTexture(radiance[0], index: 2)
        enc.setTexture(dst, index: 1)
        dispatch(present, dst.width, dst.height)
        enc.endEncoding()
        if let dr = drawable {
            cb.present(dr)
            if moving {
                // Include time spent waiting behind other GPU work. Counting
                // only execution can keep the most costly tier active when
                // the display is already missing frames. Ignore invalid times.
                let queued = CACurrentMediaTime()
                cb.addCompletedHandler { [weak self] c in
                    let ms = (c.gpuEndTime - min(queued, c.gpuStartTime)) * 1000
                    guard c.gpuStartTime > 0, c.gpuEndTime > c.gpuStartTime else { return }
                    DispatchQueue.main.async { self?.observeMotion(milliseconds: ms) }
                }
            }
        }
        if let f = done { cb.addCompletedHandler(f) }
        cb.commit()
        previous = now
        frame += 1
        reset = false
        return cb
    }
    func photograph(_ view: Viewpoint, to url: URL, width: Int = 1672, height: Int = 940, samples: Int = 25)
        throws
    {
        let t = texture(width, height)
        reset = true
        for _ in 0..<samples {
            let c = render(view, t, native: true)
            c.waitUntilCompleted()
            if let err = c.error { throw err }
        }
        try saveImage(t, url)
    }
}
func saveImage(_ t: MTLTexture, _ url: URL) throws {
    let w = t.width
    let h = t.height
    var bytes = Data(count: w * h * 4)
    bytes.withUnsafeMutableBytes {
        t.getBytes($0.baseAddress!, bytesPerRow: w * 4, from: MTLRegionMake2D(0, 0, w, h), mipmapLevel: 0)
    }
    let bm = CGBitmapInfo(
        rawValue: CGBitmapInfo.byteOrder32Little.rawValue | CGImageAlphaInfo.noneSkipFirst.rawValue)
    let cg = CGImage(
        width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: w * 4,
        space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: bm,
        provider: CGDataProvider(data: bytes as CFData)!, decode: nil, shouldInterpolate: false,
        intent: .defaultIntent)!
    try NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])!.write(
        to: url, options: .atomic)
}
