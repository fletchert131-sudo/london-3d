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
]

final class Renderer {
    let device: MTLDevice
    let queue: MTLCommandQueue
    let trace, present: MTLComputePipelineState
    let sky: MTLTexture
    let faces: MTLBuffer
    let geometry: MTLAccelerationStructure
    let walls: Solids
    private var history = [MTLTexture]()
    var frame = 0
    private var previous: CameraBlock?
    var reset = true
    var light: Float = 0
    private(set) var settledFrames = 0

    init(root: URL) throws {
        guard let d = MTLCreateSystemDefaultDevice(), d.supportsRaytracing else {
            throw NSError(
                domain: "City", code: 1, userInfo: [NSLocalizedDescriptionKey: "Metal ray tracing is required."])
        }
        device = d
        sky = try skyMap(root.appendingPathComponent("Model/sky.hdr"), d)
        let q = d.makeCommandQueue()!
        queue = q
        let code = try String(contentsOf: root.appendingPathComponent("Sources/City.metal"), encoding: .utf8)
        let lib = try d.makeLibrary(source: code, options: nil)
        trace = try d.makeComputePipelineState(function: lib.makeFunction(name: "traceCity")!)
        present = try d.makeComputePipelineState(function: lib.makeFunction(name: "develop")!)
        let data = try Data(contentsOf: root.appendingPathComponent("Model/city.bin"), options: .mappedIfSafe)
        let buf = data.withUnsafeBytes {
            d.makeBuffer(bytes: $0.baseAddress!, length: data.count, options: .storageModeShared)!
        }
        faces = buf
        let mesh = MTLAccelerationStructureTriangleGeometryDescriptor()
        mesh.vertexBuffer = buf
        mesh.vertexStride = 16
        mesh.vertexFormat = .float3
        mesh.triangleCount = data.count / 48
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
        walls = Solids(data)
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
        _ view: Viewpoint, _ dst: MTLTexture, drawable: MTLDrawable? = nil,
        done: ((MTLCommandBuffer) -> Void)? = nil
    ) -> MTLCommandBuffer {
        let w = dst.width
        let h = dst.height
        if history.first?.width != w || history.first?.height != h {
            history = [texture(w, h, .rgba16Float), texture(w, h, .rgba16Float)]
            reset = true
        }
        let now = CameraBlock(view, w, h)
        let prev = previous ?? now
        let motion =
            length(now.eye - prev.eye) + length(now.forward - prev.forward) * 90 + abs(now.up.w - prev.up.w) * 140
        settledFrames = motion < 0.0005 && !reset ? settledFrames + 1 : 0
        let n = frame % 16
        var u = Frame(
            now: now, last: prev,
            options: Q(Float(w), Float(h), light, (reset || motion > 50) ? 0 : (motion < 0.0005 ? 0.935 : 0.72)),
            jitter: Q(Float(n) * 0.754877666, Float(n) * 0.56984029, 0, 0))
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
        enc.setTexture(history[frame & 1], index: 0)
        enc.setTexture(history[(frame + 1) & 1], index: 1)
        dispatch(trace, w, h)
        enc.setTexture(history[(frame + 1) & 1], index: 0)
        enc.setTexture(dst, index: 1)
        dispatch(present, dst.width, dst.height)
        enc.endEncoding()
        if let dr = drawable { cb.present(dr) }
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
            let c = render(view, t)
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
