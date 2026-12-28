import AppKit
import simd

@main struct Probe {
    static func main() throws {
        let r = try Renderer(root: URL(fileURLWithPath: FileManager.default.currentDirectoryPath))
        let pilot = Pilot(r.walls)
        for (i, s) in sites.enumerated() {
            let p = s.view.eye
            let start = V(p.x, p.y, 410)
            let down = r.walls.moved(start, by: p - start)
            let t = Date.timeIntervalSinceReferenceDate
            let flew = pilot.visit(i)
            print(
                s.name, "clear", r.walls.clear(p), "approach", length(down - p), "flight", flew, "ms",
                Int((Date.timeIntervalSinceReferenceDate - t) * 1000))
            for _ in 0..<420 { pilot.update(1 / 60) }
        }
        for w in [1280, 1600, 1920] {
            let t = r.texture(w, w * 9 / 16)
            for i in [0, 1, 2, 4, 5] {
                var ms = [Double]()
                var v = sites[i].view
                for j in 0..<26 {
                    v.look(0.002, 0)
                    let command = r.render(v, t)
                    command.waitUntilCompleted()
                    if j > 3 { ms.append(1000 * (command.gpuEndTime - command.gpuStartTime)) }
                }
                ms.sort()
                print(w, sites[i].name, String(format: "GPU %.2f / %.2f ms", ms[11], ms[20]))
            }
        }
    }
}
