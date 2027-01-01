import Foundation
import simd

@main struct FlightCheck {
    // Keep the five-file release and the seven-file preview readable.
    // Uneven cuts exercise both the position and index boundaries.
    static func checkParts() throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let dir = root.appendingPathComponent("Model")
        try fm.createDirectory(at: dir, withIntermediateDirectories: true)
        defer { try? fm.removeItem(at: root) }
        let one = Float(1).bitPattern
        let words: [UInt32] = [
            0x32444e4c, 4, 3, 0,
            0, 0, 0, one, 0, 0, 0, one, 0, 0, 0, one,
            0, 1, 2, 0, 2, 3, 0, 3, 1,
            1, 2, 3
        ]
        let reference = words.withUnsafeBytes { Data($0) }
        let formats = [
            [("city", 10), ("city.xyz", 6), ("city.faces", 4), ("city.more", 5), ("city.tags", 3)],
            [("city", 7), ("city.xyz", 3), ("city.end", 6), ("city.faces", 3),
             ("city.more", 3), ("city.last", 3), ("city.tags", 3)]
        ]
        for layout in formats {
            var offset = 0
            for (name, count) in layout {
                let hi = offset + count * 4
                try reference[offset..<hi].write(to: dir.appendingPathComponent(name + ".bin"))
                offset = hi
            }
            let pack = try CityMesh.load(root)
            precondition(pack.bytes == reference && pack.count == 3 && pack.indexOffset == 64)
            for (name, _) in layout {
                let path = dir.appendingPathComponent(name + ".bin")
                let data = try Data(contentsOf: path)
                try data.dropLast(1).write(to: path)
                precondition((try? CityMesh.load(root)) == nil)
                try data.write(to: path)
            }
        }
        let extra = dir.appendingPathComponent("Outer")
        try fm.createDirectory(at: extra, withIntermediateDirectories: false)
        let section = extra.appendingPathComponent("sample-00.bin")
        let manifest = extra.appendingPathComponent("index.json")
        let row: [Any] = ["sample-00.bin",4,3]
        func set(_ records: [[Any]]) throws {
            try JSONSerialization.data(withJSONObject: records).write(to: manifest)
        }
        try set([row])
        precondition((try? CityMesh.load(root)) == nil)
        try reference.write(to: section)
        for file in ["city.faces.bin","city.more.bin","city.last.bin"] {
            let url = dir.appendingPathComponent(file)
            let clean = try Data(contentsOf: url)
            var corrupt = clean
            corrupt[0..<4] = Data([4,0,0,0])
            try corrupt.write(to: url)
            precondition((try? CityMesh.load(root)) == nil)
            try clean.write(to: url)
        }
        let stitched = try CityMesh.load(root)
        precondition(stitched.count == 6 && stitched.indexOffset == 112)
        stitched.bytes.withUnsafeBytes { raw in
            let all = raw.bindMemory(to: UInt32.self)
            for i in 0..<9 { precondition(all[37+i] == all[28+i]+4) }
            for i in 0..<3 { precondition(all[46+i] == all[49+i]) }
        }
        let errors: [[[Any]]] = [[],[row,row],[["../city-00.bin",4,3]],[["sample-00.bin",4,4]]]
        for bad in errors {
            try set(bad)
            precondition((try? CityMesh.load(root)) == nil)
        }
        try set([row])
        var damaged = reference
        damaged[64..<68] = Data([4,0,0,0])
        try damaged.write(to: section)
        precondition((try? CityMesh.load(root)) == nil)
        try reference.dropLast().write(to: section)
        precondition((try? CityMesh.load(root)) == nil)
        try fm.removeItem(at: extra)
        print("Section rebasing checked. Rejected missing, duplicate, truncated, malformed and out-of-bounds data.")
        try fm.removeItem(at: dir.appendingPathComponent("city.last.bin"))
        precondition((try? CityMesh.load(root)) == nil)
        print("Five and seven sections reassembled exactly. Every truncated section rejected.")
    }


    // Measure the shipped triangles, including the old City material IDs.
    // These are projected areas of painted/surfaced faces, not unique road
    // coverage. A regression prompts visual inspection, never extra filler.
    static func checkScenery(_ pack: CityMesh) {
        typealias D = SIMD4<Double>
        let samples: [(name: String, bounds: Q, minimum: D)] = [
            ("City", Q(-740,-400,1100,1100), D(330000,30000,1000,5600)),
            ("South Bank", Q(-2650,-1500,850,-465), D(370000,6500,285,1200)),
            ("St Paul’s", Q(-1630,90,-740,880), D(105000,30000,110,540)),
            ("Fleet Street", Q(-2480,120,-1630,880), D(70000,34500,185,540)),
            ("Strand", Q(-3290,-355,-2480,496), D(88000,39000,170,800)),
            ("Westminster", Q(-3590,-1570,-2720,-465), D(112000,74500,440,1200)),
            ("Fitzrovia", Q(-4180,700,-2920,1585), D(140000,250000,226,2200)),
            ("West End", Q(-5150,-660,-3570,651), D(330000,375000,1400,2250)),
            ("Marylebone", Q(-5500,650,-4060,1650), D(265000,165000,1650,1100)),
            ("Victoria", Q(-4820,-1820,-3571,-1050), D(160000,130000,730,290)),
            ("Knightsbridge", Q(-6000,-1630,-4850,-700), D(165000,175000,810,1380)),
            ("Kensington", Q(-7470,-1800,-6000,-680), D(200000,210000,810,1580)),
            ("Paddington", Q(-7360,440,-5500,1620), D(370000,190000,1420,540))
        ]
        var areas = Array(repeating: D.zero, count: samples.count)
        let towers = [101,202,303,60500,60501,60502]
        let centres = [V(-139,-610,310),V(289,503,180),V(66,144,160),
                       V(-3954,-1391,101),V(-6085,1197,100),V(-6471,1008,58.32)]
        var heights = Array(repeating: Set<Int>(), count: towers.count)
        var peaks = Array(repeating: Float(0), count: towers.count)
        var palette = Array(repeating: Set<Int>(), count: towers.count)
        var paint = [0,0]
        pack.eachFace { face in
            let tag = Int(face.b.w)
            let m = face.material
            if face.c.w == 1 {
                if let i = towers.firstIndex(of: tag) {
                    let p = face.A - centres[i]
                    if abs(p.x) < 55 && abs(p.y) < 55 {
                        peaks[i] = max(peaks[i], face.A.z, face.B.z, face.C.z)
                        heights[i].insert(Int(face.A.z/5))
                        palette[i].insert(m)
                    }
                }
                return
            }
            let category: Int
            switch m {
            case 3,104: category = 0
            case 105,106,111,113: category = 1
            case 4,107: category = 2
            case 8,108: category = 3
            default: return
            }
            if m == 107 && (tag == 60550 || tag == 60551) { paint[tag-60550] += 1 }
            let u = face.B - face.A, v = face.C - face.A
            let area = Double(abs(u.x*v.y - v.x*u.y)) * 0.5
            let p = (face.A + face.B + face.C) / 3
            for i in samples.indices {
                let b = samples[i].bounds
                if p.x > b.x && p.y > b.y && p.x < b.z && p.y < b.w {
                    areas[i][category] += area
                }
            }
        }
        print("Street samples in square metres (carriageway, paving, white, yellow)")
        for (i, sample) in samples.enumerated() {
            print(sample.name, (0..<4).map { Int(areas[i][$0]) })
            for j in 0..<4 {
                precondition(areas[i][j] >= sample.minimum[j], "Inspect \(sample.name), surface \(j)")
            }
        }
        print("Top elevations", peaks, "5m bands", heights.map { $0.count }, "materials", palette.map { $0.count }, "lane paint", paint)
        for i in towers.indices {
            precondition(peaks[i] >= centres[i].z - 2 && heights[i].count >= [16,34,30,19,19,11][i]
                         && palette[i].count >= 4,
                         "Inspect tower \(towers[i]) including its roof and street entrance")
        }
        precondition(paint[0] > 500 && paint[1] > 40, "Check lane dividers and turn arrows")
    }


    static func main() throws {
        try checkParts()
        setbuf(stdout, nil)
        var fixture = [Face]()
        func panel(_ p: V, _ u: V, _ v: V) {
            fixture.append(Face(a: Q(p, 10), b: Q(p + u, 0), c: Q(p + u + v, 1)))
            fixture.append(Face(a: Q(p, 10), b: Q(p + u + v, 0), c: Q(p + v, 1)))
        }
        panel(V(-50, -50, 80), V(100, 0, 0), V(0, 100, 0))
        for sign: Float in [-1, 1] {
            panel(V(1.075 * sign, -55, 0), V(0, 110, 0), V(0, 0, 40))
            panel(V(120, -30, 0), V(10 * sign, 80, 0), V(0, 0, 40))
        }
        let test = Solids(fixture.withUnsafeBytes { Data($0) })
        for x: Float in [-30, 0, 15, 30] {
            precondition(test.moved(V(x, 0, 180), by: V(0, 0, -189)).z > 81)
            precondition(test.moved(V(x, 0, 60), by: V(0, 0, 189)).z < 79)
        }
        let lane = test.moved(V(0, -48, 18), by: V(10, 96, 0))
        precondition(lane.y > 47.8 && abs(lane.x) < 0.026 && test.clear(lane))
        let corner = test.moved(V(120, 40, 11), by: V(0, -110, 0))
        precondition(corner.y > -23 && corner.y < -18 && test.clear(corner))
        print("Thin roof in both directions, grid seams, 2.15 m alley and acute corner passed.")
        let pack = try CityMesh.load(URL(fileURLWithPath: FileManager.default.currentDirectoryPath))
        let data = pack.bytes
        precondition((try? CityMesh(positions: data.prefix(16), faces: Data())) == nil)
        precondition((try? CityMesh(positions: data.prefix(pack.indexOffset), faces: data.suffix(32))) == nil)
        var fixtureData = Data(data.prefix(32))
        precondition((try? CityMesh(fixtureData)) == nil)
        fixtureData = data
        fixtureData[pack.indexOffset..<pack.indexOffset+4] = Data(repeating: 255, count: 4)
        precondition((try? CityMesh(fixtureData)) == nil)
        fixtureData = data
        fixtureData[16..<20] = Data(repeating: 255, count: 4)
        precondition((try? CityMesh(fixtureData)) == nil)
        print("Indexed pack", data.count, "bytes. Truncation, invalid index and nonfinite position rejected.")
        var radius: Float = 0
        var lens: Float = 0
        var glazing = 0
        var courtGlass = 0, screen = 0
        var top: Float = 0
        var returns = Set<Int>()
        var localSurfaces = Set<Int>(), towerLights = 0
        var strandSurfaces = Set<Int>(), marquees = Set<Int>()
        var leaves = 0
        var branches = 0
        var kerbsideCabs = [Int:Int]()
        var bedding = Set<Int>()
        var storeTraffic = [Int:Int]()
        var royalBusGlass = 0, taxiGlass = 0, westBusGlass = 0, westCabGlass = 0
        var northGlass: [Int: Int] = [:]
        let approaches = [
            V(-4095.78,-1326.99,1.33), V(-6559.29,774.33,1.33), V(-6628.14,1200.27,1.33),
            // Bayswater Road, Eastbourne Terrace, Praed Street and Sussex Gardens.
            V(-7219.62,28.36,1.52), V(-6859.92,67.97,1.52), V(-6597.45,126.55,1.52),
            V(-6772.28,83.09,1.52), V(-6408.96,607.43,1.52), V(-6249.56,698.14,1.52),
            V(-6177.71,762.11,1.52), V(-6093.86,602.23,1.52)
        ]
        var approachingCabs = Array(repeating: 0, count: approaches.count)
        var buses = Set<Int>(), street = Set<Int>(), exchange = Set<Int>()
        let extra = URL(fileURLWithPath:"Model/Outer/rooms.bin")
        let unitCount = (try Data(contentsOf: extra)).count / 32
        var districtShops = Set<Int>()
        pack.eachFace { f in
            switch f.material {
            case 16, 72:
                precondition(f.c.w == 1)
                for point in [f.A, f.B, f.C] {
                    let r = length(XY(point.x - 289.5, point.y - 503.5))
                    if f.material == 16 { radius = max(radius, r) } else { lens = max(lens, r) }
                }
                if f.material == 16 { glazing += 1 }
            case 96, 97:
                precondition(f.c.w == 1)
                if f.material == 96 {
                    courtGlass += 1
                    if Int(f.b.w) >= 1024 { returns.insert((Int(f.b.w) >> 4) & 63) }
                } else {
                    screen += 1
                    top = max(top, f.A.z, f.B.z, f.C.z)
                }
                for point in [f.A, f.B, f.C] {
                    precondition((-217 ... -176).contains(point.x) && (579...615).contains(point.y))
                }
            case 27, 28, 40, 42...49:
                precondition(f.c.w == 0)
                bedding.insert(f.material)
            case 104...113:
                precondition(f.c.w == 0)
                street.insert(Int(f.material))
            case 114...170:
                precondition(f.c.w == 1)
                if f.material == 131 {
                    if f.b.w == 1907 { taxiGlass += 1 }
                    else if (30100...30130).contains(Int(f.b.w)) { westCabGlass += 1 }
                    else if (32004...32010).contains(Int(f.b.w)) { northGlass[Int(f.b.w), default: 0] += 1 }
                    else if (53123...53450).contains(Int(f.b.w)) { kerbsideCabs[Int(f.b.w),default:0] += 1 }
                    else if [60802,60823,60906,60930].contains(Int(f.b.w)) { storeTraffic[Int(f.b.w), default:0] += 1 }
                    else if f.b.w == 60618 {
                        guard let i = approaches.firstIndex(where: { length(f.A - $0) < 3 }) else {
                            preconditionFailure("Unexpected approach cab")
                        }
                        approachingCabs[i] += 1
                    }
                    else if f.A.x < -3570 { royalBusGlass += 1 }
                    else if f.A.x < -1912 { westBusGlass += 1 }
                    else { buses.insert(Int(f.b.w)) }
                }
                if f.b.w == 1610 { exchange.insert(Int(f.material)) }
            case 88:
                let index = Int(f.b.w) - 26000
                precondition(index >= 0 && index < unitCount && f.c.w == 1 && f.A.z <= 3.2)
                districtShops.insert(index)
            case 248...255:
                if (-2830 ... -2500).contains(f.A.x) && (-168...123).contains(f.A.y) {
                    strandSurfaces.insert(Int(f.material))
                    if f.material == 253 && (58101...58102).contains(Int(f.b.w)) {
                        marquees.insert(Int(f.b.w))
                    }
                    break
                }
                localSurfaces.insert(Int(f.material))
                precondition((-3920 ... -3540).contains(f.A.x) && (1170...1400).contains(f.A.y))
                if f.material == 253 && f.b.w == 3117 {
                    precondition(length(XY(f.A.x + 3769.82, f.A.y - 1278.65)) < 5)
                    towerLights += 1
                }
            case 41:
                precondition(f.c.w == 0)
                leaves += 1
            case 69:
                precondition(f.c.w == 1)
                branches += 1
            default: break
            }
        }
        precondition(unitCount > 14000 && districtShops.count == unitCount)
        print(unitCount,"mapped shop interiors found, every index valid")
        precondition(abs(2 * radius - 56.15) < 0.02 && abs(2 * lens - 2.4) < 0.01 && glazing == 86 * 144)
        precondition(marquees == [58101, 58102] && strandSurfaces == Set(253...255))
        print("Two Strand marquees and local finishes passed")
        precondition(localSurfaces == Set(248...255) && towerLights >= 12)
        print(towerLights, "BT Tower luminaire faces and eight local materials passed")
        precondition(leaves > 170000 && branches > 150000)
        print("Gherkin glass triangles", glazing, "widest diameter", radius * 2, "lens", lens * 2, "m")
        print("Tree sprays", leaves, "solid trunk and branch triangles", branches)
        checkScenery(pack)
        let walls = Solids(pack)
        for stop in streets { precondition(walls.clear(stop.view.eye), stop.name) }
        print(streets.count,"street cameras clear")
        // Keep the Blue Bridge walkable in either direction, including the ramps,
        // and make sure its deck is a real collision surface over open water.
        let span = normalize(V(-14.586,43.158,0))
        let middle = V(-3520.464,-848.66,0)
        let onDeck = walls.moved(middle+V(0,0,8),by:V(0,0,-10))
        precondition(abs(onDeck.z - (2.25 + 0.136 + walls.radius)) < 0.08)
        for direction: Float in [-1,1] {
            var previous: V?
            for i in -96...96 {
                let x=Float(i)*0.25
                let crown:Float = max(0.24, 2.25 - 2.01*(x/21.35)*(x/21.35))
                let p=middle + span*x*direction + V(0,0,crown+1.88)
                precondition(walls.clear(p))
                if let a=previous { precondition(length(walls.moved(a, by:p-a)-p)<0.004) }
                previous=p
            }
        }
        print("Both directions across the Blue Bridge and the deck collision passed")
        // Check the whole pedestrian route and the former sealed building portal.
        // Sample every five centimetres and sweep with the actual flight controller.
        func corridor(_ name:String,_ a:V,_ b:V,_ offsets:[Float]) {
            let tangent=normalize(b-a), side=V(-tangent.y,tangent.x,0)
            let steps=Int(ceil(length(b-a)/0.05))
            for shift in offsets {
                for (u,v) in [(a,b),(b,a)] {
                    var eye=u+side*shift
                    for k in 0...steps {
                        let target=u+side*shift+(v-u)*(Float(k)/Float(steps))
                        let reached=walls.moved(eye,by:target-eye)
                        guard walls.clear(target) && length(reached-target)<0.004 else {
                            print(name,"blocked at",target,"reached",reached)
                            exit(1)
                        }
                        eye=reached
                    }
                }
            }
            print(name,"clear in both directions at 5 cm spacing",offsets)
        }
        corridor("Praed Street pavement",V(-6260.928,675.585,1.891),V(-6243.474,691.321,1.891),[0])
        corridor("Angela Hooper Place",V(-3712.6,-1414.43,2),V(-3721.47,-1373.95,2),[0])
        corridor("Thirleby Road",V(-3800.51,-1449.79,2),V(-3796.15,-1467.49,2),[-3.74,-1.56,0,1.56,3.74])
        corridor("City Hall covered service drive",V(-3685.3,-1357.01,2),V(-3659.98,-1352.02,2),[-0.85,0,0.85])
        corridor("Bayswater service drive",V(-6692.71,120.04,2),V(-6687.72,100.36,2),[0])
        // Check the mapped pavement and both openings at two eye heights.
        // A plane stands on the line between the courtyard survey points.
        for z in [Float(1.80), 2] {
            let offsets:[Float] = [-0.38, 0, 0.38]
            // The two bollards flank a narrower approach at the lower height.
            corridor("Bulls Head Passage",V(-3.409,294.109,z),V(14.49,286.887,z),z < 2 ? [-0.30,0,0.30] : offsets)
            corridor("Fenchurch arch",V(375.96,273.99,z),V(379.77,267.46,z),offsets)
            corridor("Gracechurch shops",V(2.51,304.61,z),V(11.73,328.14,z),offsets)
            corridor("Fenchurch approach",V(374.86,275.66,z),V(375.96,273.99,z),offsets)
            corridor("Around the plane",V(379.77,267.46,z),V(383.82,263.41,z),offsets)
            corridor("Into the courtyard",V(383.82,263.41,z),V(385.44,257.01,z),offsets)
        }
        let lines:[(String,[V])] = [
            ("Leadenhall Market", [V(3.1,334.38,2.21),V(15.49,331.19,2),V(70.05,317.18,2),V(78.95,314.61,2),V(89.16,308.11,2),V(99.71,302.37,2)]),
            ("Market crossing", [V(63.17,290.26,2),V(70.05,317.18,2),V(72.15,326.16,2),V(73.65,331.63,2)]),
            ("Charing Cross Road to Howland Street", [
                V(-3046.38,85.05,2), V(-3047.00,104.30,2), V(-3044.08,198.46,2), V(-3045.51,222.34,2),
                V(-3049.12,240.97,2), V(-3052.93,253.08,2), V(-3064.73,283.06,2), V(-3107.80,400.53,2),
                V(-3115.28,419.60,2), V(-3119.52,424.00,2), V(-3125.99,444.43,2), V(-3124.10,449.99,2),
                V(-3125.04,455.23,2), V(-3149.41,550.68,2), V(-3162.01,595.01,2), V(-3173.25,642.54,2),
                V(-3180.16,689.93,2), V(-3182.86,719.53,2), V(-3186.90,739.83,2), V(-3201.62,775.53,2),
                V(-3217.40,805.14,2), V(-3337.11,999.11,2), V(-3416.13,1123.89,2), V(-3481.42,1222.74,2),
                V(-3506.66,1263.83,2), V(-3525.33,1297.49,2), V(-3557.94,1351.70,2), V(-3569.85,1367.32,2),
                V(-3666.18,1300.33,2), V(-3698.32,1276.63,2), V(-3775.97,1223.21,2), V(-3790.52,1210.50,2)
            ]),
            ("Gracechurch Street", [V(-32.52,243.04,2),V(-23.87,262.31,2),V(-11.54,287.05,2),V(-7.82,295.27,2),V(3.2,320.63,2),V(7.86,333.47,2),V(16.14,356.84,2)]),
            ("Fenchurch Street", [V(343.71,260.39,2),V(404.17,303.26,2)]),
            ("Cornhill", [V(-109.07,380.16,2),V(-32.14,384.53,2),V(-1.79,385.56,2)]),
            ("Tooley Street", [V(62.39,-572.8,2),V(67.51,-576.2,2),V(71.72,-579.21,2),V(91.31,-592.93,2),V(111.89,-604.2,2),V(124.98,-610.55,2),V(142.88,-619.35,2),V(155.88,-625.78,2),V(168.8,-632.2,2)]),
            ("St Mary Axe", [V(213.94,412.31,2),V(214.95,417.51,2),V(218.83,431.25,2),V(226.86,455.55,2),V(237.89,483.46,2)]),
            ("Bishopsgate", [V(34.22,423.68,2),V(36.76,434.31,2),V(44.97,463.35,2),V(51.17,476.43,2),V(53.04,481.94,2),V(58.32,494.11,2)]),
            ("No. 22 by the doors",[V(75.26,498.69,2),V(84.3,513.21,2)]),
            ("Leadenhall Street",[V(138.65,391.46,2),V(172.68,393.7,2),V(194.73,395.76,2),V(212.79,396.82,2)])
        ]
        for (name,pts) in lines {
            for (a,b) in zip(pts,pts.dropFirst()) {
                for (x,y) in [(a,b),(b,a)] {
                    let moved=walls.moved(x,by:y-x)
                    guard walls.clear(x) && walls.clear(y) && length(moved-y)<0.03 else {
                        print(name,x,y,"stopped",moved)
                        exit(1)
                    }
                }
            }
            print(name,"clear in both directions",pts.count-1,"segments")
        }
        precondition(courtGlass == 6400 && screen == 256 && top == 101 && returns.count == 8)
        // Charge the tower at the height of floor 11 from all eight bearings.
        let centre = V(-197, 597, 45)
        for i in 0..<8 {
            let angle = Float(i) * .pi / 4
            let eye = centre + V(cos(angle), sin(angle), 0) * 29
            let impact = walls.moved(eye, by: centre - eye)
            precondition(walls.clear(eye) && walls.clear(impact))
            precondition((15...24).contains(length(impact - centre)))
        }
        let plant = walls.moved(V(-197, 598, 150), by: V(0, 0, -110))
        precondition((100...101).contains(plant.z) && walls.clear(plant))
        print("One Angel Court", courtGlass, "glass triangles,", returns.count,
              "returns, screen", top, "m. Eight approach tests and plant collision passed.")
        precondition(taxiGlass > 50, "Black cab glazing")
        precondition(street == Set(104...113) && buses == [210, 211, 212, 213])
        precondition(westBusGlass == 13 * 184 && westCabGlass == 23 * 108)
        precondition(northGlass == [32004:184, 32005:108, 32006:108, 32007:108, 32008:184, 32009:108, 32010:108])
        precondition(storeTraffic == [60802:184,60823:108,60906:108,60930:108], "Brompton Road bus and three cabs")
        precondition(approachingCabs == Array(repeating: 108, count: 11), "Check each western approach cab")
        print("Eleven approach cab glazing sets passed")
        precondition(royalBusGlass == 4 * 184)
        precondition(bedding == Set([27,28,40]+Array(42...49)), "Water, gravel and plant materials")
        precondition(kerbsideCabs.count == 24 && kerbsideCabs.values.allSatisfy { $0 == 108 })
        print("All 24 kerbside cab glazing sets, four buses, separate Harrods bus and three cabs and eleven park materials passed")
        print("Four new double-deckers. Thirteen double-deckers west of Temple Bar. Two route 24 buses and five cabs in the north.")
        precondition(exchange.isSuperset(of: [114, 115, 116, 118, 119, 120, 121, 140]))
        let exchangeAxis = normalize(V(36.03, 6.56, 0))
        func forecourt(_ x: Float, _ y: Float, _ z: Float) -> V {
            V(-227.81, 401.035, z) + x * exchangeAxis + y * V(-exchangeAxis.y, exchangeAxis.x, 0)
        }
        for i in 0..<8 {
            let y = (Float(i) - 3.5) * 3.84
            let eye = forecourt(-15, y, 7)
            let stop = walls.moved(eye, by: exchangeAxis * 14)
            precondition(walls.clear(eye) && walls.clear(stop) && (4.1...4.8).contains(length(stop-eye)))
        }
        for bus in [forecourt(-86.49, 27.01, 10), forecourt(-73.03, -34, 10),
                    V(-210.639, -136.485, 10), V(-228.82, -297.34, 10)] {
            let roof = walls.moved(bus, by: V(0, 0, -9))
            precondition(walls.clear(roof) && (5.3...8.1).contains(roof.z), "Double-decker roof")
        }
        print("Bank road layers, eight portico columns and four double-decker roofs passed.")
        // Six shafts face Bank, with a single return at either end.
        let back = normalize(V(-6.68, -18.82, 0))
        let alongFront = V(-back.y, back.x, 0)
        func house(_ x: Float, _ y: Float, _ z: Float) -> V {
            V(-335.35, 368.06, z) + x * back + y * alongFront
        }
        for i in 0..<6 {
            let eye = house(-6, (Float(i) - 2.5) * 3.16, 8)
            let stop = walls.moved(eye, by: back * 9)
            precondition(walls.clear(eye) && walls.clear(stop) && (4.5...5.2).contains(length(stop-eye)))
        }
        for sign: Float in [-1, 1] {
            // Approach obliquely so the camera sphere clears the wall pilasters.
            let eye = house(2.1, 12 * sign, 8)
            let stop = walls.moved(eye, by: house(3.293, 7.9 * sign, 8) - eye)
            precondition(walls.clear(eye) && walls.clear(stop) && (2.35...2.7).contains(length(stop-eye)))
        }
        let porch = walls.moved(house(29.14, -16.69, 8), by: V(0, 0, -7))
        precondition(walls.clear(porch) && (5.9...6.2).contains(porch.z))
        print("Mansion House front six, two return shafts and Walbrook porch passed.")
        let west = normalize(V(-10, -0.598, 0))
        func poultry(_ x: Float, _ y: Float, _ z: Float = 2) -> V {
            V(-387.36, 380.78, z) + x * west + y * V(-west.y, west.x, 0)
        }
        let approach = poultry(-10, 0, 22.41)
        let dial = walls.moved(approach, by: west * 12)
        let mast = walls.moved(poultry(3.092, 0, 48), by: V(0, 0, -23))
        precondition(walls.clear(approach) && walls.clear(dial) && (8.05...8.31).contains(length(dial-approach)))
        precondition(walls.clear(mast) && (40.4...40.7).contains(mast.z))
        let passage = [poultry(35.9, -17.4), poultry(36.52, -15.455), poultry(38.21, -10.71),
                       poultry(43.65, 0.11), poultry(43.51, 12.81), poultry(43.96, 17.18), poultry(43.96, 19.3)]
        for (a, b) in zip(passage, passage.dropFirst()) {
            precondition(walls.clear(a) && walls.clear(b) && length(walls.moved(a, by: b - a) - b) < 0.03)
        }
        print("No 1 Poultry clock, mast and two-metre flight through the courtyard passed.")
        let inward = normalize(V(0.255777487, 0.966735681, 0))
        func ned(_ x: Float, _ y: Float, _ z: Float) -> V {
            V(-393.135965, 399.553691, z) + x * inward + y * V(-inward.y, inward.x, 0)
        }
        for y: Float in [-1.808, 0, 1.808] {
            let eye = ned(-4.81, y, 2.6)
            let end = walls.moved(eye, by: inward * 8)
            let distance = length(end - eye)
            let reach: ClosedRange<Float> = y == 0 ? 5.87...6.1 : 3.21...3.44
            precondition(walls.clear(eye) && walls.clear(end) && reach.contains(distance))
        }
        // Fly into the two projecting name boards and both leaves of the service gate.
        for side: Float in [-1, 1] {
            let eye = ned(-1.44, side * 8.7, 3.29)
            let stop = walls.moved(eye, by: ned(-1.44, side * 3, 3.29) - eye)
            let court = ned(0.05, -29.377 + side * 1.032, 1.577)
            let gate = walls.moved(court, by: inward * 5)
            precondition(walls.clear(eye) && walls.clear(stop) && (1.87...1.96).contains(length(stop - eye)))
            precondition(walls.clear(court) && walls.clear(gate) && (2.72...2.84).contains(length(gate - court)))
        }
        print("The Ned hanging signs and both gate panels passed.")
        // Keep the pole approach short. A longer move can slide around the finial.
        let pole = walls.moved(ned(9.017, 0, 49), by: V(0, 0, -6.1))
        let pool = walls.moved(ned(23.318, 1.926, 49), by: V(0, 0, -25))
        let cab = walls.moved(ned(-4.943, -9.882, 8), by: V(0, 0, -8))
        print("The Ned entrance, finial", pole.z, "pool", pool.z, "taxi", cab.z)
        precondition(walls.clear(pole) && (43.28...43.61).contains(pole.z))
        precondition(walls.clear(pool) && (34.56...34.72).contains(pool.z))
        precondition(walls.clear(cab) && (2.90...3.12).contains(cab.z))
        let bowTop = walls.moved(V(-629.677, 438.348, 75), by: V(0, 0, -10))
        let cross = walls.moved(V(-959, 426, 118), by: V(0, 0, -10))
        let dome = walls.moved(V(-947, 426, 97), by: V(0, 0, -25))
        let books = V(-590.612, 436.09, 1.466)
        let window = walls.moved(books, by: V(-0.512, -3.967, 0))
        print("Bow dragon", bowTop.z, "St Paul’s cross", cross.z, "dome", dome.z,
              "Daunt Books approach", length(window - books))
        precondition(bowTop.z > 68 && bowTop.z < 71)
        precondition(cross.z > 111 && cross.z < 114 && dome.z > 74.5 && dome.z < 87)
        precondition(length(window - books) > 1 && length(window - books) < 3.2)
        // Cross the original map boundary at pedestrian height in both directions.
        let seamEast = V(-725, 478.4, 2), seamWest = V(-763, 488.7, 2)
        precondition(length(walls.moved(seamEast, by: seamWest - seamEast) - seamWest) < 0.04)
        precondition(length(walls.moved(seamWest, by: seamEast - seamWest) - seamEast) < 0.04)
        print("Cheapside across the map boundary passed.")
        let brideTop = walls.moved(V(-1474.073, 426.615, 74), by: V(0, 0, -10))
        print("St Bride’s vane", brideTop.z)
        precondition((69.8...70.4).contains(brideTop.z) && walls.clear(brideTop))
        let hill = V(-1367, 469, 2), fleet = V(-1401, 469, 2)
        precondition(length(walls.moved(hill, by: fleet - hill) - fleet) < 0.04)
        precondition(length(walls.moved(fleet, by: hill - fleet) - hill) < 0.04)
        print("Ludgate Circus across the map boundary passed.")
        // The curve past the west steps crosses the previous rectangular
        // forecourt. Its old lamps and bollards must stay out of both lanes.
        for (a,b) in [(V(-1057, 386.7, 2), V(-1074, 397.4, 2)),
                      (V(-1059, 382.5, 2), V(-1076, 394.0, 2)),
                      (V(-1004, 372.6, 2), V(-1032, 376.7, 2))] {
            precondition(length(walls.moved(a, by: b-a) - b) < 0.04)
            precondition(length(walls.moved(b, by: a-b) - a) < 0.04)
        }
        print("St Paul’s Churchyard road clearance passed.")
        let pilot = Pilot(walls)
        let low = streets.filter { $0.view.eye.z < 1.75 }
        for stop in low {
            for hz: Float in [30,60,120] {
                for key: UInt16 in [0,1,2,13] {
                    pilot.stop()
                    pilot.takeControl()
                    pilot.camera = stop.view
                    pilot.update(1 / hz)
                    precondition(pilot.camera.eye == stop.view.eye)
                    pilot.keys = [key]
                    pilot.slow = true
                    pilot.update(1 / hz)
                    let change = pilot.camera.eye - stop.view.eye
                    precondition(change.z >= 0 && change.z <= 4.21 / hz, stop.name)
                    precondition(walls.clear(pilot.camera.eye))
                }
            }
        }
        pilot.stop()
        pilot.slow = false
        pilot.camera = sites[0].view
        print("Manual start from", low.count, "low views checked at three refresh rates")
        var roofs = 0
        var halfSpan = Float.infinity
        let across = normalize(XY(120, 290))
        pack.eachFace { face in
            if face.b.w == 902 && face.material == 14 {
                for q in [face.A, face.B, face.C] where q.z < -5 {
                    let along = dot(XY(q.x - 575, q.y + 635), across)
                    halfSpan = min(halfSpan, abs(along - 153))
                }
            }
            if [19, 23, 24].contains(face.material) {
                precondition(face.c.w == 1, "A roof material lacks collision")
                roofs += 1
            }
        }
        precondition(abs(2 * halfSpan - 61) < 0.01)
        print("Tower Bridge waterline gap", 2 * halfSpan, "m")
        precondition(roofs > 10000)
        let tower = walls.moved(V(-166, -661, 125), by: V(28, 41, -4))
        let gherkin = walls.moved(V(289.5, 464, 68), by: V(0, 68, 0))
        let roof = walls.moved(V(87, 485, 410), by: V(0, 0, -399))
        print(roofs, "roof faces, impact positions", tower, gherkin, roof)
        precondition(tower.y < -624 && walls.clear(tower))
        precondition(gherkin.y < 476 && walls.clear(gherkin))
        precondition(roof.z > 200 && walls.clear(roof))
        let fenchurch = walls.moved(V(66, 47, 110), by: V(0, 111, 0))
        let ship = walls.moved(V(220, -288, 6), by: V(0, -130, 0))
        let bridge = walls.moved(V(557, -506, 28), by: V(61, -25, 0))
        precondition((105...120).contains(fenchurch.y) && walls.clear(fenchurch))
        precondition((-380 ... -359).contains(ship.y) && walls.clear(ship))
        precondition((594...610).contains(bridge.x) && walls.clear(bridge))
        print("Walkie Talkie, Belfast and Tower Bridge impact checks passed.")
        for s in sites {
            let eye = s.view.eye
            print("Approach", s.name)
            let high = V(eye.x, eye.y, 550)
            precondition(walls.clear(eye) && length(walls.moved(high, by: eye - high) - eye) < 0.02, s.name)
        }
        var flights = 0
        var samples = 0
        var instant = 0
        for hz: Float in [30, 60, 120, 0] {
            for i in sites.indices {
                for j in sites.indices where i != j {
                    pilot.camera = sites[i].view
                    if !pilot.visit(j) {
                        instant += 1
                        print("No clear path", i + 1, j + 1)
                    }
                    var frame = 0
                    while let route = pilot.route {
                        let dt: Float = hz > 0 ? 1 / hz : [0.001, 0.250, 0.008, 0.016, 0.033, 0.010][frame % 6]
                        let next = route.at(min(1, (route.time + min(dt, 1 / 24)) / route.seconds))
                        let p = pilot.camera.eye
                        pilot.update(dt)
                        precondition(length(pilot.camera.eye - next.eye) < 0.01, "Unexpected change of position")
                        let steps = max(1, Int(ceil(length(next.eye - p) / 0.205)))
                        for k in 1...steps {
                            let q = p + (next.eye - p) * (Float(k) / Float(steps))
                            precondition(walls.clear(q), "Blocked route")
                        }
                        samples += steps
                        frame += 1
                        precondition(frame <= 900)
                    }
                    precondition(length(pilot.camera.eye - sites[j].view.eye) < 0.01)
                    flights += 1
                }
            }
        }
        precondition(sites.count == 41 && flights == 4 * sites.count * (sites.count - 1) && instant == 0)
        print(flights, "routes checked,", samples, "clearance samples,", instant, "instant changes")
        precondition(instant == 0)
        pilot.camera = sites[0].view
        precondition(Tour.check(walls))
        pilot.toggleTour()
        for _ in 0..<Int((Tour.seconds - 0.12) * 60) { pilot.update(1 / 60) }
        precondition(pilot.touring != nil)
        pilot.rotate(4, 1)
        precondition(pilot.touring == nil)
        print("Nine tour shots checked at 240 Hz and manual interrupt passed.")
        pilot.camera = sites[0].view
        let initial = pilot.camera.yaw
        pilot.keys = [124]
        let duration = Float.pi * 2 * 46 / (1.52 * pilot.camera.fov)
        for _ in 0..<400 { pilot.update(duration / 400) }
        precondition(abs(pilot.camera.yaw - initial) < 0.001)
        pilot.rotate(40, -1200)
        precondition(pilot.camera.pitch > 1.56 && pilot.camera.yaw > initial)
        pilot.rotate(-40, 2400)
        precondition(pilot.camera.pitch < -1.56)
        pilot.camera = Viewpoint(V(10220,0,300),V(10210,0,300),56)
        pilot.keys = [12]
        for _ in 0..<600 { pilot.update(1 / 60) }
        precondition(pilot.camera.eye.z >= 132)
        print("Full turn, pitch, drag and outer altitude limit passed.")
    }
}
