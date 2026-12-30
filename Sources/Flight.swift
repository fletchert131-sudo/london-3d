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
    static func load(_ root: URL) throws -> CityMesh {
        let dir = root.appendingPathComponent("Model")
        let xyz = try Data(contentsOf: dir.appendingPathComponent("city.bin"), options: .mappedIfSafe)
        let faces = try Data(contentsOf: dir.appendingPathComponent("city.faces.bin"), options: .mappedIfSafe)
        let rest = try Data(contentsOf: dir.appendingPathComponent("city.xyz.bin"), options: .mappedIfSafe)
        let tail = try Data(contentsOf: dir.appendingPathComponent("city.more.bin"), options: .mappedIfSafe)
        let tags = try Data(contentsOf: dir.appendingPathComponent("city.tags.bin"), options: .mappedIfSafe)
        guard xyz.count >= 16, xyz.withUnsafeBytes({ raw in
            let w = raw.bindMemory(to: UInt32.self)
            let v = Int(w[1]), n = Int(w[2])
            return xyz.count == 16 + 12 * (v / 2) && rest.count == 12 * (v - v / 2)
                && faces.count == 4 * (3 * n / 2) && tail.count == 4 * (3 * n - 3 * n / 2)
                && tags.count == 4 * n
                && max(xyz.count, rest.count, faces.count, tail.count, tags.count) < 100 * 1024 * 1024
        }) else { throw CocoaError(.fileReadCorruptFile) }
        return try CityMesh(positions: xyz + rest, faces: faces + tail + tags)
    }

    init(positions: Data, faces: Data) throws {
        let limit = 300 * 1024 * 1024
        guard positions.count >= 16, positions.count < limit, faces.count < limit,
              positions.withUnsafeBytes({ raw in
                  let w = raw.bindMemory(to: UInt32.self)
                  return 16 + 12 * Int(w[1]) == positions.count && 16 * Int(w[2]) == faces.count
              }) else { throw CocoaError(.fileReadCorruptFile) }
        try self.init(positions + faces)
    }

    init(_ bytes: Data) throws {
        let invalid = CocoaError(.fileReadCorruptFile)
        guard bytes.count >= 16 && bytes.count < 500 * 1024 * 1024 else { throw invalid }
        let (offset, triangles) = try bytes.withUnsafeBytes { raw -> (Int, Int) in
            let w = raw.bindMemory(to: UInt32.self)
            let n = Int(w[1]), t = Int(w[2])
            guard w[0] == 0x32444E4C, w[3] == 0, n > 0, t > 0,
                bytes.count == 16 + 12 * n + 16 * t else { throw invalid }
            // Guard the collision grid before converting world coordinates to integer cells.
            for i in 4..<(4 + 3 * n) {
                let x = Float(bitPattern: w[i])
                guard x.isFinite, x <= 4096, x >= ((i - 4) % 3 == 0 ? -7600 : -4096) else { throw invalid }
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
            let w = raw.bindMemory(to: UInt32.self)
            let first = indexOffset / 4
            func point(_ i: Int, _ tag: UInt32) -> Q {
                let j = 4 + Int(w[first + i]) * 3
                return Q(Float(bitPattern: w[j]), Float(bitPattern: w[j+1]), Float(bitPattern: w[j+2]), Float(tag))
            }
            for i in 0..<count {
                let flags = w[first + count * 3 + i]
                visit(Face(a: point(i*3, flags & 255), b: point(i*3+1, (flags >> 8) & 65535),
                           c: point(i*3+2, flags >> 24)))
            }
        }
    }
}

final class Solids {
    let radius: Float = 1.05
    private let invCell: Float = 1 / 10
    private var grid = [Int: [Int32]]()
    private var faces: [Face] = []
    var size: Int { faces.count }
    private func cell(_ t: Float) -> Int { Int(floor(t * invCell)) }
    private func key(_ x: Int, _ y: Int, _ z: Int) -> Int { (x * 1024 + y) * 1024 + z }

    init(_ mesh: CityMesh) {
        faces.reserveCapacity(mesh.count)
        mesh.eachFace(append)
    }
    // The synthetic wall and camera test fixtures are arrays of native Face values.
    init(_ data: Data) {
        precondition(data.count > 0 && data.count % MemoryLayout<Face>.stride == 0)
        data.withUnsafeBytes { raw in
            for face in raw.bindMemory(to: Face.self) { append(face) }
        }
    }
    private func append(_ face: Face) {
        // Skip flat markings, foliage, the display base and the water surface.
        if face.c.w < 0.5 { return }
        let low = simd_min(face.A, simd_min(face.B, face.C)) - V(repeating: radius + 0.02)
        let high = simd_max(face.A, simd_max(face.B, face.C)) + V(repeating: radius + 0.02)
        let i = Int32(faces.count)
        faces.append(face)
        for x in cell(low.x)...cell(high.x) {
            for y in cell(low.y)...cell(high.y) {
                for z in cell(low.z)...cell(high.z) { grid[key(x, y, z), default: []].append(i) }
            }
        }
    }
    private func nearest(_ p: V) -> (Float, V) {
        var best = radius * radius
        var out = V.zero
        for i in grid[key(cell(p.x), cell(p.y), cell(p.z))] ?? [] {
            let f = faces[Int(i)]
            if max(f.a.z, f.b.z, f.c.z) < p.z - radius || min(f.a.z, f.b.z, f.c.z) > p.z + radius { continue }
            // Reject a distant bay before testing its individual sash or
            // moulding. Keep all faces inside the camera's swept radius.
            if max(f.a.x, f.b.x, f.c.x) < p.x - radius || min(f.a.x, f.b.x, f.c.x) > p.x + radius
                || max(f.a.y, f.b.y, f.c.y) < p.y - radius || min(f.a.y, f.b.y, f.c.y) > p.y + radius { continue }
            let v = p - f.closest(p)
            let d = length_squared(v)
            if d < best {
                best = d
                out = v
            }
        }
        return (sqrt(best), out)
    }
    func clear(_ p: V) -> Bool { nearest(p).0 >= radius - 0.001 }
    // Substeps smaller than half a radius keep even a sprint from crossing a pane.
    // Resolve along its normal. At an acute corner, keep the last valid centre.
    func moved(_ from: V, by delta: V) -> V {
        var pos = from
        let n = max(1, Int(ceil(length(delta) / (radius * 0.42))))
        // On a long flight near Westminster the x coordinate exceeds 3 km.
        // Adding a rounded step several hundred times drifts off the route.
        // Track progress from the start, preserving any collision response.
        var correction = V.zero
        for i in 1...n {
            let target = from + delta * (Float(i) / Float(n))
            var p = target + correction
            // Keep the new street-height envelope over surveyed Fitzrovia.
            let north = min(1, max(0, (-p.x - 2200) / 320))
            p.x = max(-7360, min(806, p.x))
            let southPark = min(1, max(0, (-p.x - 3600) / 400))
            p.y = max(-1520 - 210*southPark, min(892 + 740*north, p.y))
            let axis = normalize(XY(120,290))
            let loc = XY(p.x-575,p.y+635)
            let offset = abs(dot(loc,XY(axis.y,-axis.x)))
            let station = dot(loc,axis)
            let shoulder = max(0, min(1, (32-offset)/22))
            let span = max(0, min(1, (104-abs(station-182))/66))
            // Walk the Cheapside and Fleet Street corridor at street height. Keep the existing
            // altitude ramp on the river and the other sides of the map.
            let fleet = min(max(0, 242 - abs(p.y - 435)) * 8.5, 1300)
            let extensionWest = min(max(0, (-p.x - 1390) * 6), 2720)
            // Join the Bankside frontage to the older Fleet Street flight area.
            let bankside = min(max(0, 590 - abs(p.y + 90)) * 5, 1180)
            let west = max(fleet, bankside, min(extensionWest*2.7, 6610))
            let south = min(extensionWest, 721) + 217*southPark
            let ramp = max(max(p.x, -p.x - west)-620, max(p.y-780-757*north,-p.y-743-south))
            let outside = ramp * (1 - shoulder*span)
            let floor = max(1.75, min(132, outside * 0.52))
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
