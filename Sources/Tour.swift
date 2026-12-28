import simd

// A sequence of short camera moves. Cuts are explicit, so there is no hidden
// interpolation through a tower when switching from the City to the bridge.
enum Tour {
    static let seconds: Float = 34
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
        if time < 15.5 {
            let t = run(12.5, 3)
            return (3, Viewpoint(V(201 - 70 * t, -141 + 28 * t, 90 - 33 * t), V(66, 144, 83), 37 + 3 * t))
        }
        if time < 19 {
            let t = run(15.5, 3.5)
            return (
                4,
                Viewpoint(
                    V(-231 - 2.6 * t, -208 - 10 * t, 4.65 + 14 * t * t), V(-144, -609, 120 + 29 * t), 51 - 6 * t)
            )
        }
        if time < 22 {
            let t = run(19, 3)
            return (
                5, Viewpoint(V(87 + 117 * t, -225 + 26 * t, 29 - 14 * t), V(245 - 37 * t, -376, 10), 44 - 2 * t)
            )
        }
        if time < 25.5 {
            let t = run(22, 3.5)
            return (
                6, Viewpoint(V(185 + 18 * t, -321 - 8 * t, 22 + 4 * t), V(211 + 14 * t, -377, 11), 52 - 4 * t)
            )
        }
        if time < 29 {
            let t = run(25.5, 3.5)
            return (
                7,
                Viewpoint(
                    V(291 + 7 * t, 459 + 2 * t, 2.1 + 0.6 * t), V(289.5 + 1.3 * t, 503.5, 15 + 13 * t), 68 - 4 * t
                )
            )
        }
        let t = run(29, 5)
        return (
            8,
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
