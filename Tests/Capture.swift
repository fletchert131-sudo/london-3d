import AppKit
import Metal

@main struct Capture {
    static func main() throws {
        let root = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
        let r = try Renderer(root: root)
        guard Tour.check(r.walls) else { exit(1) }
        let args = CommandLine.arguments
        if args.count > 1 {
            for (i, time) in ([0, 4.48, 4.5, 6.45, 8.49, 8.5, 10.5, 12.49, 12.5, 15.99, 16, 20.99] as [Float])
                .enumerated()
            {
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
                    r.reset = true
                    for _ in 0..<15 { r.render(s.camera, dst).waitUntilCompleted() }
                    last = s.index
                }
                let command = r.render(s.camera, dst)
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
