import simd

// A sequence of short camera moves. Cuts are explicit, so there is no hidden
// interpolation through a tower when switching from the City to the bridge.
enum Tour {
    static let seconds: Float = 21
    static func shot(_ time: Float) -> (index: Int, camera: Viewpoint) {
        func run(_ start: Float, _ span: Float) -> Float {
            let x = max(0, min((time - start) / span, 1))
            return x * 0.62 + 0.38 * x * x * (3 - 2 * x)
        }
        if time < 4.5 {
            let t = run(0, 4.5)
            return (
                0,
                Viewpoint(
                    V(66 - 78 * t, -1035 + 95 * t, 236 + 28 * t), V(-39 - 33 * t, -366, 159 + 28 * t),
                    33.6 - 1 * t)
            )
        }
        if time < 8.5 {
            let a = -0.95 + run(4.5, 4) * 0.71
            let t = run(4.5, 4)
            let eye = V(-140 + sin(a) * 146, -609 - cos(a) * 146, 284 - 32 * t)
            return (1, Viewpoint(eye, V(-131, -609, 260 - 1 * t), 47))
        }
        if time < 12.5 {
            let t = run(8.5, 4)
            return (
                2,
                Viewpoint(
                    V(476 - 107 * t, 378 + 12 * t, 142 - 25 * t), V(258 + 14 * t, 501, 112 + 10 * t), 49 + 9 * t)
            )
        }
        if time < 16 {
            let t = run(12.5, 3.5)
            return (
                3,
                Viewpoint(
                    V(-231 - 2.6 * t, -208 - 10 * t, 4.65 + 14 * t * t), V(-144, -609, 120 + 29 * t), 51 - 6 * t)
            )
        }
        let t = run(16, 5)
        return (
            4,
            Viewpoint(V(724 + 60 * t, -791 + 24 * t, 78 + 29 * t), V(637 - 7 * t, -493, 50 + 14 * t), 32 + 3 * t)
        )
    }
    static func check(_ walls: Solids) -> Bool {
        var last = shot(0)
        for i in 0...Int(seconds * 240) {
            let a = shot(Float(i) / 240)
            let p = last.camera.eye
            let q = a.camera.eye
            if !walls.clear(q) || (last.index == a.index && length(walls.moved(p, by: q - p) - q) > 0.005) {
                print("Blocked camera at", Float(i) / 240, q)
                return false
            }
            last = a
        }
        return true
    }
}
