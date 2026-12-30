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
]

final class Renderer {
    let device: MTLDevice
    let queue: MTLCommandQueue
    let trace, present, reduceLights, blurLights: MTLComputePipelineState
    let relief, lamps: MTLTexture
    let foliage: MTLTexture
    let sky: MTLTexture
    let faces: MTLBuffer
    let geometry: MTLAccelerationStructure
    let walls: Solids
    private var radiance = [MTLTexture]()
    private var history = [MTLTexture]()
    private var spareHistory = [MTLTexture]()
    private var spareGlow = [MTLTexture]()
    // During movement, spend fewer rays on high-resolution screens and
    // reconstruct at the drawable size. Static views and exports stay native.
    var motionScale: Float = 0.76
    private var graceFrames = 0
    private var pressure = 0
    private var constrained = false

    // Timing feedback arrives on the main thread only for interactive drawables.
    // Use separate entry and exit thresholds so a single expensive view or resize
    // cannot make adjacent frames alternate between different texture sizes.
    func observeMotion(milliseconds: Double) {
        if constrained {
            pressure = milliseconds < 8.5 ? pressure + 1 : 0
            if pressure >= 42 { constrained = false; pressure = 0 }
        } else {
            pressure = milliseconds > 13.7 ? pressure + 1 : max(0, pressure - 1)
            if pressure >= 4 { constrained = true; pressure = 0 }
        }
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
            let width = name == "lighting" ? 3200 : 1600
            let height = name == "lighting" ? 2000 : 1600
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
        for source in ["Weather", "Windows", "Bank"] {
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
        let mips = q.makeCommandBuffer()!
        let blit = mips.makeBlitCommandEncoder()!
        blit.generateMipmaps(for: leaves)
        blit.endEncoding()
        mips.commit()
        trace = try d.makeComputePipelineState(function: lib.makeFunction(name: "traceCity")!)
        present = try d.makeComputePipelineState(function: lib.makeFunction(name: "develop")!)
        reduceLights = try d.makeComputePipelineState(function: lib.makeFunction(name: "gatherLights")!)
        blurLights = try d.makeComputePipelineState(function: lib.makeFunction(name: "softenLights")!)
        let pack = try CityMesh.load(root)
        let data = pack.bytes
        let buf = data.withUnsafeBytes {
            d.makeBuffer(bytes: $0.baseAddress!, length: data.count, options: .storageModeShared)!
        }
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
        else if changed { graceFrames = 5 }
        else if graceFrames > 0 { graceFrames -= 1 }
        let moving = graceFrames > 0
        if !moving && settledFrames >= 12 {
            constrained = false
            pressure = 0
        }
        let scale = constrained && drawable != nil && motionScale < 1 ? min(motionScale, 0.66) : motionScale
        let factor = moving ? min(1, max(scale, 1280 / Float(dst.width))) : 1
        let w = Int((Float(dst.width) * factor).rounded())
        let h = Int((Float(dst.height) * factor).rounded())
        traceWidth = w
        if history.first?.width != w || history.first?.height != h {
            swap(&history, &spareHistory)
            swap(&radiance, &spareGlow)
            if history.first?.width != w || history.first?.height != h {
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
                      moving && motionScale < 1 ? Float(1 + (n & 1)) : 0))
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
                cb.addCompletedHandler { [weak self] c in
                    let ms = (c.gpuEndTime - c.gpuStartTime) * 1000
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
