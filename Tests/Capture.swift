import AppKit
import Metal

@main struct Capture {
    static func main() throws {
        let root = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
        let r = try Renderer(root: root)
        guard Tour.check(r.walls) else { exit(1) }
        let args = CommandLine.arguments
        let lighting: [Float] = [0, 0, 1, 0, 0, 0, 2, 3, 3]
        if args.count > 1 {
            for (i, time)
                in ([
                    0, 4.48, 4.5, 6.45, 8.49, 8.5, 10.5, 12.49, 12.5, 15.49, 15.5, 18.99, 19, 21.99, 22, 25.49,
                    25.5, 27.3, 28.99, 29, 33.99,
                ]
                as [Float])
                .enumerated()
            {
                r.light = lighting[Tour.shot(time).index]
                try r.photograph(
                    Tour.shot(time).camera, to: URL(fileURLWithPath: args[1] + "/frame-\(i).png"), width: 544,
                    height: 306, samples: 10)
            }
            return
        }
        let w = 1920
        let h = 1080
        let dst = r.texture(w, h)
        var frame = Data(count: w * h * 4)
        var last = -1
        for i in 0..<Int(Tour.seconds) * 60 {
            try autoreleasepool {
                let s = Tour.shot(Float(i) / 60)
                if last != s.index {
                    r.light = lighting[s.index]
                    r.reset = true
                    for _ in 0..<15 { r.render(s.camera, dst, native: true).waitUntilCompleted() }
                    last = s.index
                }
                let command = r.render(s.camera, dst, native: true)
                command.waitUntilCompleted()
                if let error = command.error { throw error }
                frame.withUnsafeMutableBytes {
                    dst.getBytes(
                        $0.baseAddress!, bytesPerRow: w * 4, from: MTLRegionMake2D(0, 0, w, h), mipmapLevel: 0)
                }
                try FileHandle.standardOutput.write(contentsOf: frame)
            }
        }
    }
}
