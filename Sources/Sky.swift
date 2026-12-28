import Foundation
import Metal

func cloudField(_ d: MTLDevice, _ library: MTLLibrary, _ queue: MTLCommandQueue) throws -> MTLTexture {
    let w = 2048
    let h = 512
    let desc = MTLTextureDescriptor.texture2DDescriptor(
        pixelFormat: .rgba16Float, width: w, height: h, mipmapped: true)
    desc.storageMode = .private
    desc.usage = [.shaderRead, .shaderWrite]
    let tex = d.makeTexture(descriptor: desc)!
    let pipeline = try d.makeComputePipelineState(function: library.makeFunction(name: "clouds")!)
    let cmd = queue.makeCommandBuffer()!
    let enc = cmd.makeComputeCommandEncoder()!
    enc.setComputePipelineState(pipeline)
    enc.setTexture(tex, index: 0)
    enc.dispatchThreads(
        MTLSize(width: w, height: h, depth: 1), threadsPerThreadgroup: MTLSize(width: 16, height: 8, depth: 1))
    enc.endEncoding()
    let mip = cmd.makeBlitCommandEncoder()!
    mip.generateMipmaps(for: tex)
    mip.endEncoding()
    cmd.commit()
    cmd.waitUntilCompleted()
    if let err = cmd.error { throw err }
    return tex
}
