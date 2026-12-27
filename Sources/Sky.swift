import Foundation
import Metal

// Radiance scanlines. Keep the original distribution file and decode once at startup.
func skyMap(_ url: URL, _ device: MTLDevice) throws -> MTLTexture {
    let raw = [UInt8](try Data(contentsOf: url))
    let header = Array("-Y 1024 +X 2048\n".utf8)
    let bad = NSError(domain: "City", code: 3, userInfo: [NSLocalizedDescriptionKey: "Invalid sky texture"])
    guard let start = Data(raw.prefix(1024)).range(of: Data(header))?.upperBound else { throw bad }
    let w = 2048
    let h = 1024
    var rgba = [SIMD4<Float16>](repeating: .zero, count: w * h)
    var line = [UInt8](repeating: 0, count: w * 4)
    var j = start
    for y in 0..<h {
        guard j + 4 < raw.count, raw[j] == 2, raw[j + 1] == 2, raw[j + 2] == 8, raw[j + 3] == 0 else { throw bad }
        j += 4
        var i = 0
        while i < line.count {
            guard j + 1 < raw.count else { throw bad }
            let c = Int(raw[j])
            j += 1
            let n = c > 128 ? c - 128 : c
            guard n > 0 && i + n <= line.count else { throw bad }
            if c > 128 {
                for k in 0..<n { line[i + k] = raw[j] }
                j += 1
            } else {
                guard j + n <= raw.count else { throw bad }
                for k in 0..<n { line[i + k] = raw[j + k] }
                j += n
            }
            i += n
        }
        for x in 0..<w {
            let scale = exp2(Float(line[x + 3 * w]) - 136)
            func channel(_ i: Int) -> Float16 { Float16(min(64000, Float(line[i]) * scale)) }
            rgba[y * w + x] = SIMD4(channel(x), channel(w + x), channel(2 * w + x), 1)
        }
    }
    let desc = MTLTextureDescriptor.texture2DDescriptor(
        pixelFormat: .rgba16Float, width: w, height: h, mipmapped: false)
    desc.storageMode = .shared
    let sky = device.makeTexture(descriptor: desc)!
    rgba.withUnsafeBytes {
        sky.replace(
            region: MTLRegionMake2D(0, 0, w, h), mipmapLevel: 0, withBytes: $0.baseAddress!, bytesPerRow: w * 8)
    }
    return sky
}
