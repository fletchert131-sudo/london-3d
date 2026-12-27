import Foundation
import simd

@main struct Wall {
    static func main() {
        let a = Q(0, -20, 0, 10)
        let b = Q(0, 20, 0, 4)
        let c = Q(0, -20, 120, 1)
        let d = Q(0, 20, 120, 1)
        let data = [Face(a: a, b: b, c: c), Face(a: b, b: c, c: d)].withUnsafeBytes { Data($0) }
        let walls = Solids(data)
        let fast = walls.moved(V(-50, 0, 30), by: V(100, 0, 0))
        let reverse = walls.moved(V(30, 1, 30), by: V(-85, 0, 0))
        let slide = walls.moved(V(-4, -8, 13), by: V(30, 14, -18))
        precondition(fast.x < -1 && reverse.x > 1 && slide.x < -1 && slide.y > 5.8 && slide.z >= 1.75)
        precondition(walls.moved(V(0, 0, 130), by: V(0, 0, -100)).z > 121)
        print("Barrier, fast approach from either side, sliding, edge and floor passed.")
    }
}
