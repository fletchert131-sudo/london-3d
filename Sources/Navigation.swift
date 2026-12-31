import Foundation
import simd

private func ease(_ u: Float) -> Float {
    let v = min(1, max(0, u))
    return v * v * (3 - 2 * v)
}
struct Transfer {
    let start, end: Viewpoint
    let distance: Float
    let seconds: Float
    let lift: Float
    var time: Float = 0
    init(_ a: Viewpoint, _ b: Viewpoint, lift h: Float) {
        start = a
        end = b
        lift = h
        distance = length(b.eye - a.eye)
        seconds = min(5.8, max(1.85, 1.65 + distance / 465 + (h > 0 ? 0.75 : 0)))
    }
    func at(_ t: Float) -> Viewpoint {
        let u = ease(t)
        var v = start
        let elevated = lift > 0
        // Reach the Shard roof line before a cross-city flight starts moving sideways.
        let shoulder: Float = distance > 1900 ? 0.275 : 0.255
        let track = elevated ? ease((t - shoulder) / (1 - 2 * shoulder)) : u
        v.eye = start.eye + (end.eye - start.eye) * track
        if elevated {
            // The two flight corridors meet over the West End. Bend high
            // cross-town routes inside that elbow before beginning descent.
            if max(start.eye.y,end.eye.y) > 895 && distance > 820 {
                let bend = V(-2790,566,0)
                v.eye += (bend - (start.eye + end.eye) * 0.5) * (2 * track * (1-track))
            }
            if t < 0.5 {
                v.eye.z = start.eye.z + (lift - start.eye.z) * ease(t / 0.35)
            } else {
                v.eye.z = lift + (end.eye.z - lift) * ease((t - 0.65) / 0.35)
            }
        }
        let diff = (end.yaw - start.yaw).remainder(dividingBy: 2 * Float.pi)
        v.yaw = start.yaw + u * diff
        v.pitch = start.pitch + (end.pitch - start.pitch) * u
        if elevated { v.pitch -= (0.56 + v.pitch) * 0.86 * pow(sin(Float.pi * t), 2) }
        v.fov = start.fov + (end.fov - start.fov) * u
        return v
    }
}

// A 60 Hz trackpad can otherwise show each direction twice on a 120 Hz display.
// The camera always has the full input. For a repeated stroke only, divide
// one sample across two presents, never predicting past the pointer.
struct TurnCadence {
    private var step = XY.zero
    private var previous = XY.zero
    private var lastStroke = -1.0
    private var lastFrame = -1.0

    private var received: Double?
    private var samples = 0

    mutating func add(_ delta: XY, at time: Double? = nil) {
        step += delta
        received = time
        samples += 1
    }
    mutating func view(_ pose: Viewpoint, at time: Double) -> Viewpoint {
        defer { lastFrame = time; received = nil; samples = 0 }
        guard step != .zero else { return pose }
        defer { previous = step; step = .zero; lastStroke = time }
        let gap = time - lastStroke
        let dt = time - lastFrame
        // Short/long refresh pairs still carry a single 60 Hz sample.
        // Accept an uneven pair only when there was an intervening draw.
        guard dt > 0, dt < 0.0146, gap >= 0.012, gap <= 0.0255, gap - dt >= 0.0035,
              dot(step, previous) > 0.8 * length(step) * length(previous) else { return pose }
        var v = pose
        // A queued pair of deltas already spans multiple samples. Don't
        // split it again. For late single events blend only the remaining
        // portion of the interval, reaching the real pose by the next draw.
        guard samples == 1 else { return pose }
        let age = max(0, time - (received ?? time))
        let portion = min(Float(dt / gap), max(0, 0.5 - Float(age / gap)))
        v.look(-portion * step.x, -portion * step.y)
        return v
    }
}

final class Pilot {
    var cadence = TurnCadence()
    var camera = sites[0].view
    var velocity = V.zero
    var keys = Set<UInt16>()
    var shift = false, slow = false
    var route: Transfer?
    var touring: Float?
    func toggleTour() {
        let wasPlaying = touring != nil
        stop()
        anchor = nil
        if !wasPlaying {
            touring = 0
            camera = Tour.shot(0).camera
        }
    }
    let walls: Solids
    var anchor: Int? = 0
    init(_ walls: Solids) { self.walls = walls }
    func stop() {
        cadence = TurnCadence()
        velocity = .zero
        route = nil
        touring = nil
        keys.removeAll()
    }
    func takeControl() {
        route = nil
        touring = nil
        anchor = nil
    }
    func rotate(_ dx: Float, _ dy: Float, at time: Double? = nil) {
        takeControl()
        let rate = 0.0025 * camera.fov / 45
        let pitch = camera.pitch
        camera.look(dx * rate, -dy * rate)
        cadence.add(XY(dx * rate, camera.pitch - pitch), at: time)
    }
    func zoom(_ n: Float) {
        takeControl()
        camera.fov = min(85, max(17, camera.fov * exp(n)))
    }
    func trial(_ t: Transfer) -> Bool {
        var p = t.start.eye
        for i in 1...160 {
            let next = t.at(Float(i) / 160).eye
            let r = walls.moved(p, by: next - p)
            if length(r - next) > 0.016 || !walls.clear(next) { return false }
            p = next
        }
        return true
    }
    // Direct flights have priority. Otherwise climb to a clear corridor above every roof.
    // If caught under an overhang use an explicit change of viewpoint, never a wall-crossing tween.
    @discardableResult func visit(_ i: Int) -> Bool {
        stop()
        anchor = i
        let dest = sites[i].view
        if length(dest.eye - camera.eye) > 1 {
            for z: Float in [0, max(345, camera.eye.z + 5, dest.eye.z + 5)] {
                let trip = Transfer(camera, dest, lift: z)
                if trial(trip) {
                    route = trip
                    return true
                }
            }
        }
        camera = dest
        return false
    }
    // Keep every collision test on an automated path even on slow frames.
    // Cap the catch-up after sleep and never replay stale manual input.
    func advance(_ elapsed: Float) {
        guard elapsed > 0 else { return }
        if route == nil && touring == nil {
            update(min(elapsed, 0.045))
            return
        }
        let dt = min(elapsed, 0.5)
        let steps = max(1, Int(ceil(dt * 60)))
        for _ in 0..<steps {
            update(dt / Float(steps))
            if route == nil && touring == nil { break }
        }
    }
    func update(_ dt: Float) {
        if let play = touring {
            let next = min(Tour.seconds, play + min(dt, 1 / 24))
            let shot = Tour.shot(next)
            let end = shot.camera.eye
            let p = camera.eye
            let continuous = Tour.shot(play).index == shot.index
            guard walls.clear(end) && (!continuous || length(walls.moved(p, by: end - p) - end) < 0.005) else {
                stop()
                return
            }
            camera = shot.camera
            touring = next >= Tour.seconds ? nil : next
            return
        }
        if var path = route {
            path.time += min(dt, 1 / 24)
            let t = min(path.time / path.seconds, 1)
            let next = path.at(t)
            let p = walls.moved(camera.eye, by: next.eye - camera.eye)
            if length(p - next.eye) > 0.035 || !walls.clear(next.eye) {
                camera = path.end
                route = nil
            } else {
                camera = next
                route = t >= 1 ? nil : path
            }
            return
        }
        func held(_ code: UInt16) -> Float { keys.contains(code) ? 1 : 0 }
        let rate = dt * (slow ? 0.36 : 1.52) * min(1.25, camera.fov / 46)
        camera.look((held(124) - held(123)) * rate, (held(126) - held(125)) * rate)
        var desired = camera.forward * (held(13) - held(1)) + camera.right * (held(2) - held(0))
        desired.z += held(14) - held(12)
        let speed = slow ? 4.2 : min(70, 15 + camera.eye.z * 0.29) * (shift ? 3.4 : 1)
        desired *= speed / max(1, length(desired))
        // Integrate exponential acceleration over the whole tick. This keeps
        // stopping distance independent of the refresh rate and avoids a
        // movement spike on the first tick after waking the display.
        if velocity == .zero && desired == .zero { return }
        // Responsive at ordinary speed, retaining the slower precision pass.
        // Equal and opposite inputs brake before the next display interval.
        let response: Float = desired == .zero ? (slow ? 75 : 148) : (slow ? 32 : 112)
        let change = (desired - velocity) * (1 - exp(-dt * response))
        let delta = desired * dt - change / response
        velocity += change
        if length_squared(velocity) < 0.0001 { velocity = .zero }
        let next = walls.moved(camera.eye, by: delta, manualStep: dt)
        if length(next - camera.eye - delta) > 0.003 { velocity = (next - camera.eye) / dt }
        camera.eye = next
    }
}
