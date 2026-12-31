import Foundation
import simd

typealias V = SIMD3<Float>
typealias Q = SIMD4<Float>
typealias XY = SIMD2<Float>

struct Viewpoint {
    var eye: V
    var yaw, pitch: Float
    var fov: Float = 59
    init(_ p: V, _ target: V, _ field: Float = 59) {
        eye = p
        let d = normalize(target - p)
        yaw = atan2(d.x, d.y)
        pitch = asin(d.z)
        fov = field
    }
    var forward: V { V(sin(yaw) * cos(pitch), cos(yaw) * cos(pitch), sin(pitch)) }
    var right: V { V(cos(yaw), -sin(yaw), 0) }
    var up: V { cross(right, forward) }
    mutating func look(_ dx: Float, _ dy: Float) {
        yaw = (yaw + dx).remainder(dividingBy: 2 * .pi)
        pitch = min(1.564, max(-1.564, pitch + dy))
    }
}

// Both the GPU and the camera use these exact faces, even on setbacks and sloping glass.
struct Face {
    var a, b, c: Q
    var material: Int { Int(a.w) }
    var A: V { V(a.x, a.y, a.z) }
    var B: V { V(b.x, b.y, b.z) }
    var C: V { V(c.x, c.y, c.z) }
    func closest(_ p: V) -> V {
        // Voronoi region test, Ericson, Real-Time Collision Detection §5.1.5.
        let x = A
        let y = B
        let z = C
        let ab = y - x
        let ac = z - x
        let ap = p - x
        let d1 = dot(ab, ap)
        let d2 = dot(ac, ap)
        if d1 <= 0 && d2 <= 0 { return x }
        let bp = p - y
        let d3 = dot(ab, bp)
        let d4 = dot(ac, bp)
        if d3 >= 0 && d4 <= d3 { return y }
        let vc = d1 * d4 - d3 * d2
        if vc <= 0 && d1 >= 0 && d3 <= 0 && d1 > d3 { return x + ab * (d1 / (d1 - d3)) }
        let cp = p - z
        let d5 = dot(ab, cp)
        let d6 = dot(ac, cp)
        if d6 >= 0 && d5 <= d6 { return z }
        let vb = d5 * d2 - d1 * d6
        if vb <= 0 && d2 >= 0 && d6 <= 0 && d2 > d6 { return x + ac * (d2 / (d2 - d6)) }
        let va = d3 * d6 - d5 * d4
        if va <= 0 && d4 >= d3 && d5 >= d6 && d4 - d3 + d5 - d6 > 0 {
            return y + (z - y) * ((d4 - d3) / (d4 - d3 + d5 - d6))
        }
        return x + (ab * vb + ac * vc) / max(va + vb + vc, 1e-14)
    }
}

// LND2 begins with a 16-byte header. The CPU and Metal read the same
// packed xyz positions, UInt32 vertex triples and per-triangle attributes.
struct CityMesh {
    let bytes: Data
    let indexOffset, count: Int

    // Keep each part below 100 MiB. Validate all lengths against the header
    // before joining the shared positions and triangle records for Metal.
    static func load(_ root: URL, join: (([Data], Int) throws -> Data)? = nil) throws -> CityMesh {
        let dir = root.appendingPathComponent("Model")
        let limit = 100 * 1024 * 1024
        let last = FileManager.default.fileExists(atPath: dir.appendingPathComponent("city.last.bin").path)
        let end = FileManager.default.fileExists(atPath: dir.appendingPathComponent("city.end.bin").path)
        guard last == end else { throw CocoaError(.fileReadCorruptFile) }
        let parts = last ? 3 : 2
        let names = parts == 3
            ? ["city.bin","city.xyz.bin","city.end.bin","city.faces.bin","city.more.bin","city.last.bin","city.tags.bin"]
            : ["city.bin","city.xyz.bin","city.faces.bin","city.more.bin","city.tags.bin"]
        var chunks = [Data]()
        var expected = [Int]()
        for (i,name) in names.enumerated() {
            let data = try Data(contentsOf: dir.appendingPathComponent(name), options: .mappedIfSafe)
            guard data.count >= (i == 0 ? 16 : 0), data.count < limit else { throw CocoaError(.fileReadCorruptFile) }
            if i == 0 {
                data.withUnsafeBytes { raw in
                    let w = raw.bindMemory(to: UInt32.self)
                    let v = Int(w[1]), n = Int(w[2])
                    for k in 0..<parts {
                        expected.append((k == 0 ? 16 : 0) + 12 * (v*(k+1)/parts - v*k/parts))
                    }
                    for k in 0..<parts {
                        expected.append(4 * (3*n*(k+1)/parts - 3*n*k/parts))
                    }
                    expected.append(4*n)
                }
                guard expected.max()! < limit else { throw CocoaError(.fileReadCorruptFile) }
            }
            guard data.count == expected[i] else { throw CocoaError(.fileReadCorruptFile) }
            chunks.append(data)
        }
        let outer = dir.appendingPathComponent("Outer")
        if FileManager.default.fileExists(atPath: outer.path) {
            let invalid = CocoaError(.fileReadCorruptFile)
            let manifest = try Data(contentsOf: outer.appendingPathComponent("index.json"))
            guard manifest.count <= 32768, let rows = try JSONSerialization.jsonObject(with: manifest) as? [[Any]],
                  (1...96).contains(rows.count) else { throw invalid }
            var vertices = (expected.prefix(parts).reduce(0,+)-16)/12
            var triangles = expected.last!/4
            var xyz = [Data(chunks[0].dropFirst(16))] + Array(chunks[1..<parts])
            var faces = Array(chunks[parts..<(2*parts)])
            var flags = [chunks.last!]
            var names = Set<String>()
            guard chunks[0].prefix(4) == Data("LND2".utf8), chunks[0][12..<16] == Data(repeating:0,count:4)
                else { throw invalid }
            // Do this before extending the vertex range. A damaged original
            // triangle must never acquire a valid index into the next section.
            let originalCount = UInt32(vertices)
            for part in faces {
                try part.withUnsafeBytes { raw in
                    for i in raw.bindMemory(to: UInt32.self) where i >= originalCount { throw invalid }
                }
            }
            for row in rows {
                guard row.count == 3, let name = row[0] as? String, names.insert(name).inserted,
                      name.range(of: #"^[a-z]+-[0-9]{2}[.]bin\z"#, options: .regularExpression) != nil,
                      let v = row[1] as? Int, let n = row[2] as? Int, v > 0, n > 0,
                      v < limit/12, n < limit/16, 16 + 12*v + 16*n < limit,
                      16 + 12*(vertices+v) + 16*(triangles+n) < Self.byteLimit else { throw invalid }
                let data = try Data(contentsOf: outer.appendingPathComponent(name), options: .mappedIfSafe)
                guard data.count == 16 + 12*v + 16*n else { throw invalid }
                let section = try CityMesh(data)
                let start = section.indexOffset
                guard section.count == n, start == 16 + 12*v else { throw invalid }
                xyz.append(data[16..<start])
                var indices = Data(count: n*12)
                indices.withUnsafeMutableBytes { dest in
                    let out = dest.bindMemory(to: UInt32.self)
                    data.withUnsafeBytes { raw in
                        let input = raw.bindMemory(to: UInt32.self)
                        for i in 0..<(3*n) { out[i] = input[start/4+i] + UInt32(vertices) }
                    }
                }
                faces.append(indices)
                flags.append(data.suffix(4*n))
                vertices += v
                triangles += n
            }
            let header: [UInt32] = [0x32444E4C, UInt32(vertices), UInt32(triangles), 0]
            chunks = [header.withUnsafeBytes { Data($0) }] + xyz + faces + flags
        }
        let size = chunks.reduce(0) { $0 + $1.count }
        if let join { return try CityMesh(join(chunks, size)) }
        var joined = Data()
        joined.reserveCapacity(size)
        for part in chunks { joined.append(part) }
        return try CityMesh(joined)
    }

    init(positions: Data, faces: Data) throws {
        let limit = 400 * 1024 * 1024
        guard positions.count >= 16, positions.count < limit, faces.count < limit,
              positions.withUnsafeBytes({ raw in
                  let w = raw.bindMemory(to: UInt32.self)
                  return 16 + 12 * Int(w[1]) == positions.count && 16 * Int(w[2]) == faces.count
              }) else { throw CocoaError(.fileReadCorruptFile) }
        try self.init(positions + faces)
    }

    private static let byteLimit = 1720 * 1024 * 1024
    init(_ bytes: Data) throws {
        let invalid = CocoaError(.fileReadCorruptFile)
        guard bytes.count >= 16 && bytes.count < Self.byteLimit else { throw invalid }
        let (offset, triangles) = try bytes.withUnsafeBytes { raw -> (Int, Int) in
            let w = raw.bindMemory(to: UInt32.self)
            let n = Int(w[1]), t = Int(w[2])
            guard w[0] == 0x32444E4C, w[3] == 0, n > 0, t > 0,
                bytes.count == 16 + 12 * n + 16 * t else { throw invalid }
            // Guard the collision grid before converting world coordinates to integer cells.
            for i in 4..<(4 + 3 * n) {
                let x = Float(bitPattern: w[i])
                let axis = (i-4) % 3
                guard x.isFinite, x <= (axis == 2 ? 1000 : 10750),
                      x >= (axis == 2 ? -1000 : axis == 0 ? -12300 : -10300) else { throw invalid }
            }
            let base = 4 + 3 * n
            for i in base..<(base + 3 * t) where w[i] >= w[1] { throw invalid }
            for i in (base + 3 * t)..<w.count where w[i] >> 24 > 1 { throw invalid }
            return (base * 4, t)
        }
        self.bytes = bytes
        indexOffset = offset
        count = triangles
    }

    func eachFace(_ visit: (Face) -> Void) {
        bytes.withUnsafeBytes { raw in
            let reader = FaceReader(words: raw.bindMemory(to: UInt32.self), first: indexOffset / 4, count: count)
            for i in 0..<count { visit(reader.face(i)) }
        }
    }
}

private struct FaceReader {
    let words: UnsafeBufferPointer<UInt32>
    let first, count: Int

    @inline(__always) func point(_ i: Int, _ tag: UInt32) -> Q {
        let j = 4 + Int(words[first + i]) * 3
        return Q(Float(bitPattern: words[j]), Float(bitPattern: words[j+1]), Float(bitPattern: words[j+2]), Float(tag))
    }
    @inline(__always) func face(_ i: Int) -> Face {
        let flags = words[first + count * 3 + i]
        return Face(a: point(i*3, flags & 255), b: point(i*3+1, (flags >> 8) & 65535),
                    c: point(i*3+2, flags >> 24))
    }
}

final class Solids {
    let radius: Float = 1.05
    private let invCell: Float = 1 / 10
    private var grid = [Int: [Int32]]()
    // Sequential faces usually belong to a single window, tree or cornice.
    // Bound small runs once. Keep original order and test exact triangles
    // only inside intersecting runs, without storing a second city in RAM.
    private struct Run {
        var low, high: V
        var first, end: Int32
    }
    private var runs = [Run]()
    private let storage: Data
    private let first, count: Int
    private(set) var size = 0
    private func cell(_ t: Float) -> Int { Int(floor(t * invCell)) }
    private func key(_ x: Int, _ y: Int, _ z: Int) -> Int { (x * 4096 + y) * 1024 + z }

    init(_ mesh: CityMesh) {
        storage = mesh.bytes
        first = mesh.indexOffset / 4
        count = mesh.count
        var i = 0
        mesh.eachFace { f in
            append(f, i)
            i += 1
        }
        index()
    }
    init(_ data: Data) {
        precondition(data.count > 0 && data.count % MemoryLayout<Face>.stride == 0)
        storage = data
        first = 0
        count = data.count / MemoryLayout<Face>.stride
        data.withUnsafeBytes { raw in
            for (i,face) in raw.bindMemory(to: Face.self).enumerated() { append(face, i) }
        }
        index()
    }
    private func append(_ face: Face, _ index: Int) {
        guard face.c.w >= 0.5 else { return }
        size += 1
        let lo = simd_min(face.A, simd_min(face.B, face.C))
        let hi = simd_max(face.A, simd_max(face.B, face.C))
        let i = Int32(index)
        if let run = runs.last, i == run.end, i - run.first < 24 {
            let a = simd_min(lo,run.low), b = simd_max(hi,run.high)
            if (b-a).max() < 7 || (i - run.first < 18 && (b-a).max() < 24 && (hi-lo).max() > 4) {
                runs[runs.count-1] = Run(low:a, high:b, first:run.first, end:i+1)
                return
            }
        }
        runs.append(Run(low:lo, high:hi, first:i, end:i+1))
    }
    private func index() {
        let pad = V(repeating: radius + 0.02)
        for (i,run) in runs.enumerated() {
            let low = run.low - pad, high = run.high + pad
            for x in cell(low.x)...cell(high.x) {
                for y in cell(low.y)...cell(high.y) {
                    for z in cell(low.z)...cell(high.z) { grid[key(x, y, z), default: []].append(Int32(i)) }
                }
            }
        }
    }
    private func nearest(_ p: V) -> (Float, V) {
        guard let ids = grid[key(cell(p.x),cell(p.y),cell(p.z))] else { return (radius,.zero) }
        let r = V(repeating:radius), lo = p-r, hi = p+r
        var best = radius * radius
        var out = V.zero
        storage.withUnsafeBytes { raw in
            let reader = FaceReader(words: raw.bindMemory(to: UInt32.self), first: first, count: count)
            for id in ids {
                let run = runs[Int(id)]
                if (lo - run.high).max() > 0 || (run.low - hi).max() > 0 { continue }
                for i in Int(run.first)..<Int(run.end) {
                    let f = first == 0 ? raw.load(fromByteOffset: i * MemoryLayout<Face>.stride, as: Face.self) : reader.face(i)
                    if (lo - simd_max(f.A,simd_max(f.B,f.C))).max() > 0 ||
                       (simd_min(f.A,simd_min(f.B,f.C)) - hi).max() > 0 { continue }
                    let v = p - f.closest(p)
                    let d = length_squared(v)
                    if d < best {
                        best = d
                        out = v
                    }
                }
            }
        }
        return (sqrt(best), out)
    }
    func clear(_ p: V) -> Bool { nearest(p).0 >= radius - 0.001 }
    // Substeps smaller than half a radius keep even a sprint from crossing a pane.
    // Resolve along its normal. At an acute corner, keep the last valid centre.
    private static let outline = [XY(-11980, -5030), XY(-11980, 1660), XY(-10340, 4380), XY(-7700, 5450), XY(-5130, 5890), XY(-2010, 7800), XY(2680, 9840), XY(5790, 10440), XY(8770, 9530), XY(10340, 6680), XY(10340, -3790), XY(8270, -6020), XY(3850, -8170), XY(-2120, -9870), XY(-8840, -9970), XY(-10220, -8730), XY(-11440, -6370)]
    func moved(_ from: V, by delta: V, manualStep: Float? = nil) -> V {
        var pos = from
        let n = max(1, Int(ceil(length(delta) / (radius * 0.42))))
        // On a long flight near Westminster the x coordinate exceeds 3 km.
        // Adding a rounded step several hundred times drifts off the route.
        // Track progress from the start, preserving any collision response.
        var correction = V.zero
        for i in 1...n {
            let target = from + delta * (Float(i) / Float(n))
            var p = target + correction
            // Five low photographic views start below the normal flight floor.
            // Preserve the photograph, easing up only when a person translates.
            var floor: Float = 1.75
            if from.z < floor, let dt = manualStep {
                floor = min(floor, from.z + max(0,dt) * 1.3)
            }
            if abs(p.x+1000) > 7200 || abs(p.y) > 4000 {
                let here = XY(p.x,p.y)
                var near = Float.infinity, edge = XY.zero, inward = XY.zero
                var a = Self.outline.last!
                for b in Self.outline {
                    let v = b-a
                    let q = a + min(1,max(0,dot(here-a,v)/dot(v,v))) * v
                    let d = distance_squared(q,here)
                    if d < near {
                        near = d
                        edge = q
                        inward = normalize(XY(v.y,-v.x))
                    }
                    a = b
                }
                let margin = dot(here-edge, inward)
                if margin < 85 {
                    let q = edge + 85 * inward
                    p.x = q.x
                    p.y = q.y
                }
                floor = max(floor,min(132,(430-margin)*0.43))
            }
            p.z = max(floor, min(700, p.z))
            for _ in 0..<6 {
                let (d, s) = nearest(p)
                if d >= radius - 0.0005 {
                    pos = p
                    break
                }
                if d < 0.0001 { break }
                p += s * ((radius - d + 0.001) / d)
                p.z = max(floor, p.z)
                if length(p - pos) > radius * 0.95 { break }
            }
            correction = pos - target
        }
        return pos
    }
}
