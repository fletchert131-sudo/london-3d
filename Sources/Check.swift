import AppKit
import simd

// Only active with --live-check. Drive the window through its own responder chain,
// and measure the times the compositing system actually presented the drawables.
final class LiveCheck {
    let folder: URL
    let lock = NSLock()
    var shown = [Double]()
    var stage = 0
    var begin = 0.0
    var eye = V.zero
    init(_ path: String) { folder = URL(fileURLWithPath: path) }
    func present(_ t: Double) {
        lock.lock()
        defer { lock.unlock() }
        if t > 0 { shown.append(t) }
    }
    func step(_ a: CityApp, _ now: Double) {
        let elapsed = now - a.start
        func require(_ passed: Bool, _ text: String = "Unexpected camera or control state", line: Int = #line) {
            if !passed {
                fputs("Window check failed at stage \(stage), line \(line) — \(text)\n", stderr)
                exit(1)
            }
        }
        func key(_ k: UInt16, _ text: String, down: Bool = true) {
            let e = NSEvent.keyEvent(
                with: down ? .keyDown : .keyUp, location: .zero, modifierFlags: [], timestamp: now,
                windowNumber: a.window.windowNumber, context: nil, characters: text,
                charactersIgnoringModifiers: text, isARepeat: false, keyCode: k)!
            a.window.sendEvent(e)
        }
        func click(_ p: NSPoint) {
            for type: NSEvent.EventType in [.leftMouseDown, .leftMouseUp] {
                let e = NSEvent.mouseEvent(
                    with: type, location: a.stage.convert(p, to: nil), modifierFlags: [], timestamp: now,
                    windowNumber: a.window.windowNumber, context: nil, eventNumber: 0, clickCount: 1,
                    pressure: 0.5)!
                a.window.sendEvent(e)
            }
        }
        func capture(_ name: String) {
            let v = a.hud
            let image = v.bitmapImageRepForCachingDisplay(in: v.bounds)!
            v.cacheDisplay(in: v.bounds, to: image)
            try! image.representation(using: .png, properties: [:])!.write(
                to: folder.appendingPathComponent(name + ".png"))
        }
        switch stage {
        case 0 where elapsed > 0.5:
            capture("controls")
            key(5, "g")
            require(a.r.showMesh)
            key(5, "g")
            require(!a.r.showMesh)
            key(35, "p")
            let b = a.hud.buttons[0]
            click(NSPoint(x: b.midX, y: b.midY))
            require(a.hud.mapping, "Map did not open")
        case 1 where elapsed > 0.85:
            capture("atlas")
            let origin = a.hud.mapCorner
            for n in sites.indices {
                let rect = a.hud.pinLabel(n)
                let pin = mapPoint(a.hud.pointLocations[n])
                for pos in [NSPoint(x: rect.midX, y: rect.midY), pin] {
                    let global = NSPoint(x: origin.x + pos.x, y: origin.y + pos.y)
                    require(a.hud.pinAt(global) == n, "Ambiguous map point")
                }
                for j in sites.indices where j != n { require(!rect.intersects(a.hud.pinLabel(j))) }
            }
            let b = a.hud.pinLabel(2)
            let o = a.hud.mapCorner
            click(NSPoint(x: o.x + b.midX, y: o.y + b.midY))
            require(a.pilot.anchor == 2 && !a.hud.mapping, "Pin did not fly")
        case 2 where elapsed > 1.2:
            let photos =
                (try! FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil)).filter
            { $0.lastPathComponent.hasPrefix("London-") && $0.pathExtension == "png" }
            require(photos.contains { NSImage(contentsOf: $0) != nil }, "No valid photo")
            a.windowDidResignKey(Notification(name: NSWindow.didResignKeyNotification, object: a.window))
            require(a.pilot.route != nil, "Losing focus stopped the automated check")
            begin = now
        case 3 where elapsed > 5.7:
            require(length(a.pilot.camera.eye - sites[2].view.eye) < 0.01)
            key(37, "l")
            require(a.r.light == 1)
            key(22, "6")
        case 4 where elapsed > 11.65:
            require(length(a.pilot.camera.eye - sites[5].view.eye) < 0.01)
            key(37, "l")
            require(a.r.light == 2)
            eye = a.pilot.camera.eye
            key(14, "e")
        case 5 where elapsed > 12.3:
            key(14, "e", down: false)
            require(a.pilot.camera.eye.z > eye.z + 1)
            key(37, "l")
            require(a.r.light == 3)
            key(18, "1")
        case 6 where elapsed > 18.3:
            require(length(a.pilot.camera.eye - sites[0].view.eye) < 0.01)
            let b = a.hud.buttons[4]
            click(NSPoint(x: b.midX, y: b.midY))
            require(a.pilot.touring != nil)
        case 7 where elapsed > 18.85 + Double(Tour.seconds):
            require(
                a.pilot.touring == nil && length(a.pilot.camera.eye - Tour.shot(Tour.seconds).camera.eye) < 0.2)
            key(25, "9")
            require(a.pilot.anchor == 8)
        case 8 where elapsed > 24.85 + Double(Tour.seconds):
            require(length(a.pilot.camera.eye - sites[8].view.eye) < 0.01)
            key(29, "0")
            require(a.pilot.anchor == 9)
        case 9 where elapsed > 30.85 + Double(Tour.seconds):
            require(length(a.pilot.camera.eye - sites[9].view.eye) < 0.01)
            key(37, "l")
            require(a.r.light == 0)
            lock.lock()
            let list = shown.filter { $0 >= begin && $0 < now }.sorted()
            lock.unlock()
            guard list.count > 2 else {
                print("No display timestamps")
                exit(2)
            }
            let gaps = zip(list.dropFirst(), list).map { ($0 - $1) * 1000 }.sorted()
            let fps = Double(gaps.count) / (list.last! - list.first!)
            let d = a.stage.layer3D.drawableSize
            let report = String(
                format:
                    "%@ · %d × %d · %d presented frames in %.2f s\n%.1f fps · median %.2f ms · p95 %.2f ms · max %.2f ms · %d over 33.4 ms\nMap, pin, photo, crown, light changes, bridge descent, keyboard ascent, tour, Belfast and Walkie Talkie passed.",
                a.r.device.name, Int(d.width), Int(d.height), list.count, list.last! - list.first!, fps,
                gaps[gaps.count / 2], gaps[gaps.count * 95 / 100], gaps.last!, gaps.filter { $0 > 33.4 }.count)
            print(report)
            try! report.write(
                to: folder.appendingPathComponent("presentation.txt"), atomically: true, encoding: .utf8)
            a.link.invalidate()
            NSApp.terminate(nil)
        default: return
        }
        stage += 1
    }
}
