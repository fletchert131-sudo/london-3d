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
let streets = [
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
    let relief, lamps: MTLTexture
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
            let width = name == "lighting" ? 5900 : 1600
            let height = name == "lighting" ? 2400 : 1600
            guard bytes.count == width * height * channels else { throw CocoaError(.fileReadCorruptFile) }
            let desc = MTLTextureDescriptor.texture2DDescriptor(
                pixelFormat: channels == 4 ? .rgba8Unorm : .r8Unorm, width: width, height: height, mipmapped: false)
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
        windows = try immutable(panes, capacity: 3016 * 32)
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
