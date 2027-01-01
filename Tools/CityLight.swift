// Bake indirect sun, the visible sky and nearby canopy cover into a small,
// fixed field. Only the room outdoors between the City towers is sampled.
// Reuse the actual ray-tracing scene. There is no live baking on camera motion.
import Foundation
import Metal

@main struct CityLight {
    static func main() throws {
        guard CommandLine.arguments.count == 2 else { throw CocoaError(.fileWriteInvalidFileName) }
        let root = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
        let renderer = try Renderer(root: root, bakingStreetLight: true)
        let code = try String(contentsOf: root.appendingPathComponent("Tools/CityLight.metal"), encoding: .utf8)
        let lib = try renderer.device.makeLibrary(source: code, options: nil)
        let pipeline = try renderer.device.makeComputePipelineState(function: lib.makeFunction(name: "survey")!)
        let side = 320
        let layers = 12
        let length = side * side * layers * 4
        guard let buffer = renderer.device.makeBuffer(length: length, options: .storageModeShared) else {
            throw CocoaError(.fileWriteOutOfSpace)
        }
        for z in 0..<layers {
            let cb = renderer.queue.makeCommandBuffer()!
            let enc = cb.makeComputeCommandEncoder()!
            enc.setComputePipelineState(pipeline)
            enc.setBuffer(renderer.faces, offset: 0, index: 0)
            enc.setAccelerationStructure(renderer.geometry, bufferIndex: 1)
            enc.setBuffer(buffer, offset: z * side * side * 4, index: 2)
            var layer = UInt32(z)
            enc.setBytes(&layer, length: 4, index: 3)
            enc.dispatchThreads(MTLSize(width: side, height: side, depth: 1),
                                threadsPerThreadgroup: MTLSize(width: 8, height: 8, depth: 1))
            enc.endEncoding()
            cb.commit()
            cb.waitUntilCompleted()
            if let e = cb.error { throw e }
        }
        let result = Data(bytes: buffer.contents(), count: length)
        try result.write(to: URL(fileURLWithPath: CommandLine.arguments[1]), options: .atomic)
        print(side * side * layers, "positions,", length, "bytes")
    }
}
