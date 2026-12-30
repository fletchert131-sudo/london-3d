import simd
import Foundation
import Metal
import QuartzCore

// Repeat fixed tracks in the current checkout. Collect GPU time separately from pilot CPU time.
// The pauses within a drag are intentional, simulating coalesced mouse events.
@main struct Response {
    static func main() throws {
        let root = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
        let r = try Renderer(root: root)
        let p = Pilot(r.walls)
        let frame = r.texture(2200, 1237)
        func report(_ label: String, _ samples: [Double]) {
            let s = samples.sorted(), n = s.count
            print(label, n, String(format:"p50 %.3f p95 %.3f max %.3f ms  >16.67 %d",
                s[n/2], s[n*95/100], s.last!, s.filter{$0>16.67}.count))
        }
        print(r.device.name, frame.width, frame.height)
        var global = [Double]()
        var transitions = 0
        for id in [28, 27, 22, 18, 17, 11, 4, 0, 26] {
            r.light = (id == 28 || id == 27 || id == 11) ? 2 : 1
            p.stop()
            p.camera = sites[id].view
            r.reset = true
            var widths = [Int]()
            var times = [Double]()
            for i in 0..<105 {
                if i > 3 && i < 92 && (i % 9 < 7) {
                    p.rotate(i % 36 < 18 ? 3.8 : -3.8, i % 24 < 12 ? 0.94 : -0.94)
                }
                p.update(1/60)
                let cb = r.render(p.camera, frame)
                cb.waitUntilCompleted()
                if let error = cb.error { throw error }
                if i >= 5 && i < 92 {
                    widths.append(r.traceWidth)
                    times.append(1000*(cb.gpuEndTime-cb.gpuStartTime))
                }
            }
            precondition(r.traceWidth == frame.width)
            transitions += zip(widths,widths.dropFirst()).filter{$0 != $1}.count
            report(sites[id].name,times)
            global.append(contentsOf:times)
        }
        print("Switches during drags",transitions)
        precondition(transitions == 0)
        report("All drags",global)
        // Start high above the Thames with room to accelerate and brake.
        for hz: Float in [60,120] {
            p.stop()
            p.camera = Viewpoint(V(0,-430,120),V(40,-430,120),45)
            p.keys.insert(13)
            for _ in 0..<Int(hz*0.15) { p.update(1/hz) }
            let speed = length(p.velocity)
            precondition(speed > (15 + 120*0.29)*0.89)
            p.keys.removeAll()
            for _ in 0..<Int(hz*0.10) { p.update(1/hz) }
            precondition(length(p.velocity) < speed*0.08)
            print(Int(hz),"Hz · speed after 150 ms",speed,"m/s · after braking 100 ms",length(p.velocity))
        }
        p.stop()
        p.camera = sites[0].view
        r.showMesh = true
        r.render(p.camera, frame).waitUntilCompleted()
        precondition(r.traceWidth == frame.width)
        r.showMesh = false
        p.rotate(3,2)
        r.render(p.camera, frame, native:true).waitUntilCompleted()
        precondition(r.traceWidth == frame.width)
        print("Full resolution after drags, mesh mode and moving photo passed")
        var trial = [Double]()
        var travel = [Double]()
        for i in [28,27,22,11,19,26,0,2,17,28,11,4,10,28,29,27,11,16,18,22,23,27] {
            let a = CACurrentMediaTime()
            precondition(p.visit(i))
            trial.append((CACurrentMediaTime()-a)*1000)
            while p.route != nil {
                let start = CACurrentMediaTime()
                p.update(1/60)
                travel.append((CACurrentMediaTime()-start)*1000)
            }
        }
        report("Route validation CPU",trial)
        report("Route step CPU",travel)
    }
}
