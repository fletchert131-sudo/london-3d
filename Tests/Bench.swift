import Foundation
import Metal

@main struct Run {
    static func main() throws {
        let r = try Renderer(root: URL(fileURLWithPath: FileManager.default.currentDirectoryPath))
        if CommandLine.arguments.contains("--native") { r.motionScale = 1 }
        let out = r.texture(2200, 1237)
        for light: Float in [0, 1, 2, 3] {
            r.light = light
            for (name, view) in zip(
                ["Shard", "City", "Gherkin", "Bridge", "Tower", "Ship", "Tree", "North bank", "Angel Court", "Bank junction", "Mansion House", "No 1 Poultry", "The Ned", "Cheapside", "St Mary-le-Bow", "St Paul’s", "Ludgate Hill", "Fleet Street", "Royal Courts", "Somerset House", "The Strand", "Trafalgar Square", "Horse Guards", "Whitehall", "Westminster Abbey", "Big Ben", "Parliament", "London Eye"],
                [
                    sites[0].view, sites[1].view, sites[4].view, sites[5].view, sites[6].view, sites[8].view,
                    Viewpoint(V(91, 109, 2), V(61, 135, 14), 69),
                    Viewpoint(V(215, -262, 10), V(140, 222, 31), 43), sites[10].view, sites[11].view, sites[12].view, sites[13].view, sites[14].view, sites[15].view, sites[16].view, sites[17].view, sites[18].view, sites[19].view,
                    sites[20].view, sites[21].view, sites[22].view, sites[23].view, sites[24].view, sites[25].view, sites[26].view, sites[27].view, sites[28].view, sites[29].view,
                ])
            {
                var times: [Double] = []
                r.reset = true
                for i in 0...27 {
                    var camera = view
                    camera.yaw += 0.002 * Float(i)
                    let c = r.render(camera, out)
                    if i > 3 { precondition(r.traceWidth == Int((2200 * r.motionScale).rounded())) }
                    c.waitUntilCompleted()
                    if let e = c.error { throw e }
                    if i > 3 { times.append((c.gpuEndTime - c.gpuStartTime) * 1000) }
                }
                times.sort()
                print(
                    name, Int(light),
                    String(format: "median %.2f p95 %.2f ms", times[times.count / 2], times[times.count - 2]))
            }
        }
    }
}
