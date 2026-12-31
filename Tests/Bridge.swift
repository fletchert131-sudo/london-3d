import Foundation
import simd

@main struct Checks {
    static func main() throws {
        let s = Solids(try CityMesh.load(URL(fileURLWithPath: FileManager.default.currentDirectoryPath)))
        let axis = normalize(V(120,290,0))
        func q(_ u: Float, _ d: Float, _ z: Float) -> V {
            V(575,-635,z) + d * axis + u * V(axis.y,-axis.x,0)
        }
        for (u,z) in [(Float(0),Float(7.68)), (0,22), (-9,7.68)] {
            let start = q(u,80,z), end = q(u,220,z)
            let actual = s.moved(start, by: end - start)
            let gap = distance(actual,end)
            precondition(u == 0 && z < 8 ? gap < 0.01 : gap > 100)
            print("offset",u,"height",z,"stopped short by",gap)
        }
        let emptyWall = Face(a:Q(0,0,0,0),b:Q(1,0,0,0),c:Q(0,1,0,0))
        let world = Solids([emptyWall].withUnsafeBytes { Data($0) })
        for edge in [V(795,0,130),V(-7450,0,130),V(0,1450,130),V(-750,-1440,130),
                     V(-8992,-8478,130),V(4511,-558,130),V(-8030,3700,130),V(2030,3945,130),V(-1512,-6790,130)] {
            let ground = world.moved(edge,by:V(0,0,-140))
            precondition(abs(ground.z - 1.75) < 0.001 && ground.x == edge.x && ground.y == edge.y)
        }
        print("Street height available across the previous boundary and all five requested districts")
        let down = s.moved(V(10220,0,155),by: V(0,0,-142))
        precondition(down.z >= 90)
        print("edge floor",down.z)
    }
}
