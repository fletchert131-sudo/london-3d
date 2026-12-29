import Foundation
import simd

@main struct Checks {
    static func main() throws {
        let s = Solids(try CityMesh(Data(contentsOf: URL(fileURLWithPath: "Model/city.bin"), options: .mappedIfSafe)))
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
        let down = s.moved(V(795,0,155),by: V(0,0,-142))
        precondition(down.z >= 90)
        print("edge floor",down.z)
    }
}
