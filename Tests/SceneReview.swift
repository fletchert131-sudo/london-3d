import AppKit
import Metal
@main struct ValidateViews {
    static func main() throws {
        let root = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
        guard CommandLine.arguments.count == 2 else {
            print("Supply a new output directory for the scene review")
            exit(2)
        }
        let folder = URL(fileURLWithPath: CommandLine.arguments[1])
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: false)
        let r = try Renderer(root: root)
        var blocked = 0
        var id = 0
        for group in [sites, streets] {
            for stop in group {
                let label = String(format: "%03d", id)
                let view = stop.view
                let ok = r.walls.clear(view.eye)
                if !ok { blocked += 1 }
                print(label,ok ? "clear" : "blocked",stop.name)
                for light in [1,2] {
                    let path = folder.appendingPathComponent("\(label)-\(light).png")
                    r.light=Float(light)
                    try r.photograph(view,to:path,width:640,height:360,samples:12)
                }
                id += 1
            }
        }
        print("Views",id,"blocked",blocked)
        guard id == sites.count + streets.count && blocked == 0 else { exit(1) }
    }
}
