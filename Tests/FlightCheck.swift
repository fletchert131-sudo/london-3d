import Foundation
import simd

@main struct FlightCheck {
    static func main() throws {
        setbuf(stdout, nil)
        var fixture = [Face]()
        func panel(_ p: V, _ u: V, _ v: V) {
            fixture.append(Face(a: Q(p, 10), b: Q(p + u, 0), c: Q(p + u + v, 1)))
            fixture.append(Face(a: Q(p, 10), b: Q(p + u + v, 0), c: Q(p + v, 1)))
        }
        panel(V(-50, -50, 80), V(100, 0, 0), V(0, 100, 0))
        for sign: Float in [-1, 1] {
            panel(V(1.075 * sign, -55, 0), V(0, 110, 0), V(0, 0, 40))
            panel(V(120, -30, 0), V(10 * sign, 80, 0), V(0, 0, 40))
        }
        let test = Solids(fixture.withUnsafeBytes { Data($0) })
        for x: Float in [-30, 0, 15, 30] {
            precondition(test.moved(V(x, 0, 180), by: V(0, 0, -189)).z > 81)
            precondition(test.moved(V(x, 0, 60), by: V(0, 0, 189)).z < 79)
        }
        let lane = test.moved(V(0, -48, 18), by: V(10, 96, 0))
        precondition(lane.y > 47.8 && abs(lane.x) < 0.026 && test.clear(lane))
        let corner = test.moved(V(120, 40, 11), by: V(0, -110, 0))
        precondition(corner.y > -23 && corner.y < -18 && test.clear(corner))
        print("Thin roof in both directions, grid seams, 2.15 m alley and acute corner passed.")
        let data = try Data(contentsOf: URL(fileURLWithPath: "Model/city.bin"), options: .mappedIfSafe)
        precondition(data.count < 100 * 1024 * 1024)
        var radius: Float = 0
        var lens: Float = 0
        var glazing = 0
        var leaves = 0
        var branches = 0
        data.withUnsafeBytes { raw in
            for f in raw.bindMemory(to: Face.self) {
                switch f.material {
                case 16, 72:
                    precondition(f.c.w == 1)
                    for point in [f.A, f.B, f.C] {
                        let r = length(XY(point.x - 289.5, point.y - 503.5))
                        if f.material == 16 { radius = max(radius, r) } else { lens = max(lens, r) }
                    }
                    if f.material == 16 { glazing += 1 }
                case 41:
                    precondition(f.c.w == 0)
                    leaves += 1
                case 69:
                    precondition(f.c.w == 1)
                    branches += 1
                default: break
                }
            }
        }
        precondition(abs(2 * radius - 56.15) < 0.02 && abs(2 * lens - 2.4) < 0.01 && glazing == 86 * 144)
        precondition(leaves > 170000 && branches > 150000)
        print("Gherkin glass triangles", glazing, "widest diameter", radius * 2, "lens", lens * 2, "m")
        print("Tree sprays", leaves, "solid trunk and branch triangles", branches)
        let walls = Solids(data)
        let pilot = Pilot(walls)
        var roofs = 0
        var halfSpan = Float.infinity
        let across = normalize(XY(120, 290))
        data.withUnsafeBytes { raw in
            for face in raw.bindMemory(to: Face.self) where face.b.w == 902 && face.material == 14 {
                for q in [face.A, face.B, face.C] where q.z < -5 {
                    let along = dot(XY(q.x - 575, q.y + 635), across)
                    halfSpan = min(halfSpan, abs(along - 153))
                }
            }
            for face in raw.bindMemory(to: Face.self) where [19, 23, 24].contains(face.material) {
                precondition(face.c.w == 1, "A roof material lacks collision")
                roofs += 1
            }
        }
        precondition(abs(2 * halfSpan - 61) < 0.01)
        print("Tower Bridge waterline gap", 2 * halfSpan, "m")
        precondition(roofs > 10000)
        let tower = walls.moved(V(-166, -661, 125), by: V(28, 41, -4))
        let gherkin = walls.moved(V(289.5, 464, 68), by: V(0, 68, 0))
        let roof = walls.moved(V(87, 485, 410), by: V(0, 0, -399))
        print(roofs, "roof faces, impact positions", tower, gherkin, roof)
        precondition(tower.y < -624 && walls.clear(tower))
        precondition(gherkin.y < 476 && walls.clear(gherkin))
        precondition(roof.z > 200 && walls.clear(roof))
        let fenchurch = walls.moved(V(66, 47, 110), by: V(0, 111, 0))
        let ship = walls.moved(V(220, -288, 6), by: V(0, -130, 0))
        let bridge = walls.moved(V(557, -506, 28), by: V(61, -25, 0))
        precondition((105...120).contains(fenchurch.y) && walls.clear(fenchurch))
        precondition((-380 ... -359).contains(ship.y) && walls.clear(ship))
        precondition((594...610).contains(bridge.x) && walls.clear(bridge))
        print("Walkie Talkie, Belfast and Tower Bridge impact checks passed.")
        for s in sites {
            let eye = s.view.eye
            let high = V(eye.x, eye.y, 550)
            precondition(walls.clear(eye) && length(walls.moved(high, by: eye - high) - eye) < 0.02, s.name)
        }
        var flights = 0
        var samples = 0
        var instant = 0
        for hz: Float in [30, 60, 120, 0] {
            for i in sites.indices {
                for j in sites.indices where i != j {
                    pilot.camera = sites[i].view
                    if !pilot.visit(j) {
                        instant += 1
                        print("No clear path", i + 1, j + 1)
                    }
                    var frame = 0
                    while let route = pilot.route {
                        let dt: Float = hz > 0 ? 1 / hz : [0.001, 0.250, 0.008, 0.016, 0.033, 0.010][frame % 6]
                        let next = route.at(min(1, (route.time + min(dt, 1 / 24)) / route.seconds))
                        let p = pilot.camera.eye
                        pilot.update(dt)
                        precondition(length(pilot.camera.eye - next.eye) < 0.01, "Unexpected change of position")
                        let steps = max(1, Int(ceil(length(next.eye - p) / 0.205)))
                        for k in 1...steps {
                            let q = p + (next.eye - p) * (Float(k) / Float(steps))
                            precondition(walls.clear(q), "Blocked route")
                        }
                        samples += steps
                        frame += 1
                        precondition(frame <= 900)
                    }
                    precondition(length(pilot.camera.eye - sites[j].view.eye) < 0.01)
                    flights += 1
                }
            }
        }
        print(flights, "routes checked,", samples, "clearance samples,", instant, "instant changes")
        precondition(instant == 0)
        pilot.camera = sites[0].view
        precondition(Tour.check(walls))
        pilot.toggleTour()
        for _ in 0..<Int((Tour.seconds - 0.12) * 60) { pilot.update(1 / 60) }
        precondition(pilot.touring != nil)
        pilot.rotate(4, 1)
        precondition(pilot.touring == nil)
        print("Nine tour shots checked at 240 Hz and manual interrupt passed.")
        pilot.camera = sites[0].view
        let initial = pilot.camera.yaw
        pilot.keys = [124]
        let duration = Float.pi * 2 * 46 / (1.52 * pilot.camera.fov)
        for _ in 0..<400 { pilot.update(duration / 400) }
        precondition(abs(pilot.camera.yaw - initial) < 0.001)
        pilot.rotate(40, -1200)
        precondition(pilot.camera.pitch > 1.56 && pilot.camera.yaw > initial)
        pilot.rotate(-40, 2400)
        precondition(pilot.camera.pitch < -1.56)
        pilot.camera = sites[0].view
        pilot.keys = [12]
        for _ in 0..<600 { pilot.update(1 / 60) }
        precondition(pilot.camera.eye.z >= 132)
        print("Full turn, pitch, drag and outer altitude limit passed.")
    }
}
