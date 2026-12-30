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
        var budget = MotionBudget()
        for _ in 0..<24 { budget.add(9, hz: 60) }
        precondition(budget.level == 0)
        budget.add(22, hz: 120)
        budget.add(3, hz: 120)
        precondition(budget.level == 0)
        for _ in 0..<6 { budget.add(9, hz: 120) }
        precondition(budget.level == 2)
        for _ in 0..<47 { budget.add(3, hz: 120) }
        precondition(budget.level == 2)
        budget.add(3, hz: 120)
        precondition(budget.level == 1)
        for _ in 0..<48 { budget.add(3, hz: 120) }
        precondition(budget.level == 0)
        budget.startStroke()
        precondition(budget.level == 2)
        for _ in 0..<9 { budget.add(4.7, hz: 120) }
        precondition(budget.level == 2)
        budget.add(4.7, hz: 120)
        precondition(budget.level == 1)
        for _ in 0..<10 { budget.add(4, hz: 120) }
        precondition(budget.level == 0)
        for _ in 0..<9 { budget.add(11, hz: 120) }
        precondition(budget.level == 3)
        for _ in 0..<48 { budget.add(5, hz: 120) }
        precondition(budget.level == 2)
        print("60/120 Hz budgeting, first stroke, overload and recovery passed")
        p.toggleTour()
        var clock: Float = 0
        while clock < Tour.seconds + 0.05 && p.touring != nil {
            let delta: Float = Int(clock * 120) % 19 == 0 ? 0.165 : 1 / 120
            p.advance(delta)
            clock += delta
        }
        precondition(p.touring == nil && length(p.camera.eye - Tour.shot(Tour.seconds).camera.eye) < 0.2)
        print("Tour completed through simulated 165 ms stalls")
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
        // Replay the same coalesced 60 Hz inputs on a 120 Hz screen.
        // A missing pair of mouse samples is five interstitial display ticks.
        r.refreshHz = 120
        p.stop()
        p.camera = sites[22].view
        r.reset = true
        var switches = 0
        var busy = [Double]()
        for tick in 0..<240 {
            if tick % 2 == 0 && (tick/2) % 9 < 7 {
                p.rotate(tick % 72 < 36 ? 3.8 : -3.8, 0)
            }
            let cb = r.render(p.camera, frame)
            cb.waitUntilCompleted()
            if let error = cb.error { throw error }
            if tick > 0 && r.traceWidth == frame.width { switches += 1 }
            if tick > 0 { busy.append(1000*(cb.gpuEndTime-cb.gpuStartTime)) }
        }
        print("Native frames during interrupted 120 Hz turn",switches)
        precondition(switches == 0)
        report("Strand 120 Hz turn",busy)
        for _ in 0..<11 { r.render(p.camera, frame).waitUntilCompleted() }
        precondition(r.traceWidth == frame.width)
        // Replay 60 Hz input on a 120 Hz panel. Reversals, one-off drags,
        // stopped motion and native-rate input must reach the true angle.
        var cadence = TurnCadence()
        var pose = sites[0].view
        var turned = 0
        var last = pose.yaw
        for j in 0..<240 {
            if j % 2 == 0 {
                let dx: Float = j < 120 ? 0.002 : -0.002
                pose.look(dx, 0)
                cadence.add(XY(dx,0))
            }
            let shown = cadence.view(pose, at: Double(j)/120)
            if abs(shown.yaw-last) > 0.0001 { turned += 1 }
            if j % 2 == 1 || j == 0 || j == 120 { precondition(shown.yaw == pose.yaw) }
            precondition(abs(shown.yaw-pose.yaw) < 0.0011)
            last = shown.yaw
        }
        precondition(turned == 238)
        print("Distinct orientations in 240 display ticks from 120 input events",turned)
        for hz in [60.0, 120.0] {
            for j in 0..<90 {
                pose.look(0.01, 0)
                cadence.add(XY(0.01,0))
                precondition(cadence.view(pose, at: hz + Double(j) / hz).yaw == pose.yaw)
            }
        }
        // A 5.5 / 11.2 ms pair should remain smooth without predicting.
        var varied = TurnCadence()
        var previous = pose.yaw
        for n in 0..<60 {
            let move: Float = n < 30 ? 0.004 : -0.004
            pose.look(move,0)
            varied.add(XY(move,0))
            let start = Double(n) / 60
            let mid = varied.view(pose, at: start).yaw
            if n == 0 || n == 30 { precondition(mid == pose.yaw) }
            else {
                precondition((mid - previous) * move > 0 && (pose.yaw - mid) * move > 0)
            }
            precondition(varied.view(pose, at: start + 0.0055).yaw == pose.yaw)
            previous = pose.yaw
        }
        print("Variable frame intervals and immediate reversals passed")
        var uneven = TurnCadence()
        for i in 0..<30 {
            let t = Double(i) * 0.018
            pose.look(0.004,0)
            uneven.add(XY(0.004,0))
            let shown = uneven.view(pose, at: t).yaw
            if i > 0 { precondition(abs(pose.yaw - shown - 0.002) < 0.00001) }
            precondition(uneven.view(pose, at: t + 0.004).yaw == pose.yaw)
        }
        print("Uneven 4 ms and 14 ms refresh intervals divide each repeated delta once")
        // Interpolation must never delay an already late or batched turn.
        var pending = TurnCadence()
        for j in 0..<6 {
            let at = Double(j) / 60
            let delay = j == 1 ? 0.004 : (j == 2 ? 0.011 : 0)
            let count = j == 3 ? 2 : 1
            for _ in 0..<count {
                pose.look(0.004 / Float(count), 0)
                pending.add(XY(0.004 / Float(count), 0), at: at - delay)
            }
            let shown = pending.view(pose, at: at)
            let lag = abs(shown.yaw - pose.yaw)
            if j == 1 { precondition(lag > 0.0009 && lag < 0.0012) }
            if j == 2 || j == 3 { precondition(lag == 0) }
            if j == 4 { precondition(abs(lag - 0.002) < 0.00001) }
            precondition(pending.view(pose, at: at + 1.0/120).yaw == pose.yaw)
        }
        print("Late and combined events reached their real heading without an extra half-step")
        // Start high above the Thames with room to accelerate and brake.
        for hz: Float in [60,120] {
            p.stop()
            p.camera = Viewpoint(V(0,-430,120),V(40,-430,120),45)
            p.keys.insert(13)
            let ticks = Int(hz / 30)
            for _ in 0..<ticks { p.update(1/hz) }
            let launch = length(p.velocity)
            precondition(launch > (15 + 120*0.29)*0.975)
            p.keys.removeAll()
            for _ in 0..<ticks { p.update(1/hz) }
            precondition(length(p.velocity) < launch*0.008)
            print(Int(hz),"Hz · 33ms launch",launch,"m/s · 33ms braking",length(p.velocity))
            p.stop()
            p.keys.insert(13)
            for _ in 0..<Int(hz*0.15) { p.update(1/hz) }
            let speed = length(p.velocity)
            precondition(speed > (15 + 120*0.29)*0.96)
            p.keys.removeAll()
            for _ in 0..<Int(hz*0.10) { p.update(1/hz) }
            precondition(length(p.velocity) < speed*0.03)
            print(Int(hz),"Hz · speed after 150 ms",speed,"m/s · after braking 100 ms",length(p.velocity))
            p.stop()
            p.keys.insert(13)
            for _ in 0..<ticks { p.update(1/hz) }
            p.keys = [1]
            for _ in 0..<ticks { p.update(1/hz) }
            precondition(dot(p.camera.forward, p.velocity) < -40)
            p.stop()
            p.slow = true
            p.keys.insert(13)
            for _ in 0..<ticks { p.update(1/hz) }
            precondition(abs(length(p.velocity) - 4.2 * (1 - exp(-Float(32)/30))) < 0.001)
            p.slow = false
            print(Int(hz), "Hz · flight reversal and precision mode passed")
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
