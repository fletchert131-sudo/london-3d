import AppKit
import Foundation

let args = CommandLine.arguments
let root =
    Bundle.main.bundleURL.pathExtension == "app"
    ? Bundle.main.resourceURL! : URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
do {
    let r = try Renderer(root: root)
    if let i = args.firstIndex(of: "--photo") {
        guard i + 4 < args.count, let n = Int(args[i + 1]), (1...sites.count).contains(n),
            let w = Int(args[i + 2]), (256...4096).contains(w),
            let light = Int(args[i + 3]), (0...3).contains(light)
        else {
            fputs("Usage: --photo VIEW(1…\(sites.count)) WIDTH(256…4096) LIGHT(0…3) PATH.png\n", stderr)
            exit(2)
        }
        r.light = Float(light)
        r.showMesh = args.contains("--mesh")
        try r.photograph(
            sites[n - 1].view, to: URL(fileURLWithPath: args[i + 4]), width: w, height: Int(Double(w) * 0.5625))
    } else {
        if let i = args.firstIndex(of: "--live-check") {
            guard i + 1 < args.count else {
                fputs("Missing output folder\n", stderr)
                exit(2)
            }
            try FileManager.default.createDirectory(atPath: args[i + 1], withIntermediateDirectories: true)
        }
        let application = NSApplication.shared
        application.setActivationPolicy(args.contains("--live-check") ? .accessory : .regular)
        let atlas = try Atlas(url:root.appendingPathComponent("Model/atlas.bin"))
        let delegate = CityApp(r, atlas)
        application.delegate = delegate
        withExtendedLifetime(delegate) { application.run() }
    }
} catch {
    fputs("London: \(error.localizedDescription)\n", stderr)
    if !args.contains("--photo") && !args.contains("--live-check") {
        let alert = NSAlert()
        alert.messageText = "London couldn’t start"
        alert.informativeText = error.localizedDescription
        alert.runModal()
    }
    exit(1)
}
