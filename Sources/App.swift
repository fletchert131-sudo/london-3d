import simd
import AppKit
import Metal
import QuartzCore

final class Stage: NSView {
    weak var app: CityApp!
    let layer3D = CAMetalLayer()
    var dragging = false
    private(set) var pressUntil = 0.0
    override var acceptsFirstResponder: Bool { true }
    override var isFlipped: Bool { true }
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
    override func layout() {
        super.layout()
        app?.resize()
    }
    override func viewDidChangeBackingProperties() {
        super.viewDidChangeBackingProperties()
        app?.resize()
    }
    override func mouseDown(with e: NSEvent) {
        if app.hud.startMap(convert(e.locationInWindow, from:nil)) { dragging=false; return }
        dragging = !app.click(convert(e.locationInWindow, from: nil))
        // Avoid starting another expensive still between a press and
        // the first drag delta. A press alone must not stall convergence.
        pressUntil = dragging ? CACurrentMediaTime() + 0.18 : 0
    }
    override func mouseUp(with e: NSEvent) {
        if app.hud.mapDown != nil {app.hud.endMap(convert(e.locationInWindow, from:nil));return}
        dragging = false
        pressUntil = 0
        app.pilot.cadence = TurnCadence()
    }
    override func mouseDragged(with e: NSEvent) {
        if app.hud.mapDown != nil {app.hud.dragMap(convert(e.locationInWindow, from:nil));return}
        guard dragging else { return }
        pressUntil = 0
        if app.earlyHelp { app.hud.help = false }
        // Compare the AppKit event time with uptime before entering the
        // renderer's monotonic clock domain. Ignore invalid synthetic stamps.
        let age = ProcessInfo.processInfo.systemUptime - e.timestamp
        let time = CACurrentMediaTime() - (e.timestamp > 0 ? min(0.1, max(0, age)) : 0)
        app.pilot.rotate(Float(e.deltaX), Float(e.deltaY), at: time)
        app.wakeForInput()
    }
    override func mouseMoved(with e: NSEvent) {
        let pt = convert(e.locationInWindow, from: nil)
        let hud = app.hud
        if !hud.hiddenAll && app.pilot.touring == nil
            && (hud.buttons.contains(where: { $0.contains(pt) }) || (hud.mapping && (hud.pinAt(pt) != nil || (hud.atlasPage == 3 && hud.searchPanel.contains(pt)))))
        {
            NSCursor.pointingHand.set()
        } else {
            NSCursor.arrow.set()
        }
        let hit = hud.mapping ? hud.pinAt(pt) : nil
        if hud.hover != hit {
            hud.hover = hit
            hud.needsDisplay = true
        }
    }
    override func scrollWheel(with e: NSEvent) {
        if app.hud.mapping && !app.hud.hiddenAll {
            app.hud.zoomMap(exp(e.scrollingDeltaY*(e.hasPreciseScrollingDeltas ? 0.006:0.15)),at:convert(e.locationInWindow,from:nil))
            return
        }
        app.pilot.zoom(-Float(e.scrollingDeltaY) * (e.hasPreciseScrollingDeltas ? 0.0035 : 0.072))
        app.wakeForInput()
    }
    override func magnify(with e: NSEvent) {
        if app.hud.mapping && !app.hud.hiddenAll {
            app.hud.zoomMap(max(0.1,1+e.magnification),at:convert(e.locationInWindow,from:nil))
            return
        }
        app.pilot.zoom(-Float(e.magnification))
        app.wakeForInput()
    }
    override func keyDown(with e: NSEvent) { app.handle(e, true) }
    override func keyUp(with e: NSEvent) { app.handle(e, false) }
    override func flagsChanged(with e: NSEvent) {
        app.pilot.slow = e.modifierFlags.contains(.option)
        app.pilot.shift = e.modifierFlags.contains(.shift)
    }
}

// A control replay must never receive keyboard focus or raise a window,
// including when AppKit delivers an in-process synthetic mouse click.
private final class TestWindow: NSWindow {
    var hiddenReplay = false
    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }
    override func order(_ place: NSWindow.OrderingMode, relativeTo otherWin: Int) {
        if place == .out { super.order(place, relativeTo: otherWin) }
        else if !hiddenReplay { super.order(.below, relativeTo: 0) }
    }
}

final class CityApp: NSObject, NSApplicationDelegate, NSWindowDelegate {
    let stage = Stage(), hud = Overlay()
    let r: Renderer, pilot: Pilot
    let atlas: Atlas
    var window: NSWindow!
    var link: CADisplayLink!
    private var lastDraw = 0.0
    var start = 0.0, last = 0.0, nextHUD = 0.0, lastReport = 0.0, noticeUntil = 0.0
    var frames = 0
    var pendingPhoto = false
    var earlyHelp = true
    // Leave the main thread free to collect input. Never queue another
    // outdated camera move behind a frame that is still rendering.
    private var rendering = false
    private var waitingForInputFrame = false
    private var missedMotionAt = 0.0
    private struct Caption: Equatable {
        let place, note: String
        let height, light: Int
        let help, tour, hidden: Bool
    }
    private var caption: Caption?
    private func updateCaption() {
        let current = Caption(place: pilot.anchor.map { sites[$0].name } ?? streetName ?? "",
                              note: hud.message, height: Int(pilot.camera.eye.z), light: Int(r.light),
                              help: hud.help, tour: pilot.touring != nil, hidden: hud.hiddenAll)
        if hud.metrics || hud.mapping || current != caption {
            hud.needsDisplay = true
            caption = current
        }
    }

    // A new stroke can land during an expensive still. Resume just that
    // request when both resources are ready. Keep sustained motion paced
    // by the display, even if more requests arrived while the GPU was busy.
    private func resumeDraw() {
        guard !rendering, available != nil, let link else { return }
        // A slightly late completion can still catch the next scanout.
        // Never chase an old tick or issue two draws for the same camera.
        let late = missedMotionAt > 0 && CACurrentMediaTime() - missedMotionAt < 0.43 / max(60, r.refreshHz)
        // Sample a new pose when a surface becomes available partway
        // through a held turn. Leave closely spaced deltas for the next tick.
        let ready = CACurrentMediaTime() - lastDraw > 0.86 / max(60, r.refreshHz)
        let fresh = ready && (stage.dragging || !pilot.keys.isEmpty) && !r.matches(pilot.camera)
        guard waitingForInputFrame || fresh || (late && !r.matches(pilot.camera)) else { return }
        tick(link)
    }

    // Acquire one empty surface ahead on a worker. A congested compositor
    // must not hold up the main event queue. Camera state is read only at draw.
    private let surfaces = DispatchQueue(label: "London.drawable", qos: .userInteractive)
    private var fetching = false
    private var available: CAMetalDrawable?
    private func prepareSurface() {
        guard !fetching, available == nil else { return }
        fetching = true
        let layer = stage.layer3D
        surfaces.async { [weak self] in
            let drawable = layer.nextDrawable()
            DispatchQueue.main.async { [weak self] in
                self?.available = drawable
                self?.fetching = false
                self?.resumeDraw()
            }
        }
    }
    var check: LiveCheck?
    private(set) var controlsOnly = false
    private(set) var streetIndex: Int?
    var streetName: String? {
        guard let i = streetIndex, pilot.anchor == nil, pilot.touring == nil,
              pilot.camera.eye == streets[i].view.eye else { return nil }
        return streets[i].name
    }
    private func street(_ i: Int) {
        pilot.stop()
        pilot.takeControl()
        streetIndex = i
        pilot.camera = streets[i].view
        r.reset = true
        hud.mapping = false
        hud.help = false
        hud.needsDisplay = true
    }
    init(_ renderer: Renderer, _ map: Atlas) {
        r = renderer
        pilot = Pilot(r.walls)
        atlas = map
    }
    func applicationDidFinishLaunching(_ notification: Notification) {
        let main = NSMenu()
        let bar = NSMenuItem()
        let menu = NSMenu()
        main.addItem(bar)
        bar.submenu = menu
        menu.addItem(withTitle: "About London", action: #selector(about), keyEquivalent: "").target = self
        menu.addItem(.separator())
        menu.addItem(withTitle: "Hide London", action: #selector(NSApplication.hide(_:)), keyEquivalent: "h")
        menu.addItem(withTitle: "Quit London", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        NSApp.mainMenu = main
        let testing = args.contains("--live-check")
        let display = testing ? (NSScreen.screens.first { $0 != NSScreen.main } ?? NSScreen.main) : NSScreen.main
        let screen = display?.visibleFrame.size ?? NSSize(width: 1440, height: 900)
        let compact = testing && !args.contains("--controls-only")
        let w = compact ? min(552, screen.width * 0.34, screen.height * 0.61)
                        : min(1500, screen.width - 64, (screen.height - 60) * 16 / 9)
        let windowType: NSWindow.Type = testing ? TestWindow.self : NSWindow.self
        window = windowType.init(
            contentRect: NSRect(x: 0, y: 0, width: w, height: w * 9 / 16),
            styleMask: [.titled, .resizable, .closable, .miniaturizable, .fullSizeContentView],
            backing: .buffered, defer: false, screen: display)
        window.title = "London · The Shard and the City"
        window.titleVisibility = .hidden
        window.titlebarAppearsTransparent = true
        window.minSize = compact ? NSSize(width: 270, height: 152) : NSSize(width: 820, height: 566)
        window.backgroundColor = .black
        window.isReleasedWhenClosed = false
        window.collectionBehavior.insert(.fullScreenPrimary)
        window.delegate = self
        window.acceptsMouseMovedEvents = true
        stage.layer3D.device = r.device
        stage.layer3D.pixelFormat = .bgra8Unorm
        stage.layer3D.framebufferOnly = false
        stage.layer3D.maximumDrawableCount = 3
        stage.layer3D.displaySyncEnabled = false
        stage.layer3D.isOpaque = true
        stage.layer = stage.layer3D
        stage.wantsLayer = true
        stage.app = self
        hud.app = self
        hud.atlas = atlas
        hud.wantsLayer = true
        hud.autoresizingMask = [.width, .height]
        window.contentView = stage
        hud.frame = stage.bounds
        stage.addSubview(hud)
        window.center()
        // A local preview can open on a named map pin. Standard builds open at the Shard.
        if let name = Bundle.main.object(forInfoDictionaryKey: "LondonOpeningView") as? String,
           let index = sites.firstIndex(where: { $0.name == name }) {
            pilot.camera = sites[index].view
            pilot.anchor = index
            if index >= originalPinCount || ["BT Tower", "Mansion House", "No 1 Poultry", "The Ned", "Cheapside", "St Mary-le-Bow", "St Paul’s", "Ludgate Hill", "Fleet Street", "Parliament", "Big Ben"].contains(name) { r.light = 2 }
            hud.help = false
        }
        if let name = Bundle.main.object(forInfoDictionaryKey: "LondonOpeningView") as? String,
           let index = streets.firstIndex(where: { $0.name == name }) {
            street(index)
            r.light = index >= innerStreets.count ? 1 : 2
        }
        if let i = args.firstIndex(of: "--live-check") {
            let corner = args.contains("--corner-check")
            if !corner { check = LiveCheck(args[i + 1]) }
            window.ignoresMouseEvents = true
            controlsOnly = args.contains("--controls-only")
            (window as? TestWindow)?.hiddenReplay = controlsOnly
            // One Space on one display. Stay below ordinary apps and out of
            // window cycling. Presentation timings need a visible surface.
            window.collectionBehavior = [.managed, .ignoresCycle]
            window.isExcludedFromWindowsMenu = true
            window.level = NSWindow.Level(rawValue: NSWindow.Level.normal.rawValue - 1)
            if let area = display?.visibleFrame {
                window.setFrameOrigin(NSPoint(x: area.maxX - window.frame.width - 14, y: area.minY + 14))
            }
            if !controlsOnly { window.orderBack(nil) }
            if corner {
                DispatchQueue.main.asyncAfter(deadline: .now()+3.5) { [self] in
                    let frame = window.frame
                    precondition(!window.isKeyWindow && !window.isMainWindow && !NSApp.isActive)
                    precondition(frame.width <= 553 && frame.height <= 342 && window.level.rawValue < 0)
                    precondition(window.ignoresMouseEvents && window.collectionBehavior.contains(.ignoresCycle))
                    print("Background corner check", frame, "inactive, ignores pointer, below normal windows")
                    NSApp.terminate(nil)
                }
            }
        } else {
            window.makeKeyAndOrderFront(nil)
            NSApp.activate(ignoringOtherApps: true)
        }
        window.makeFirstResponder(stage)
        resize()
        start = CACurrentMediaTime()
        lastReport = start
        if testing, let display {
            link = display.displayLink(target: self, selector: #selector(tick))
        } else {
            link = stage.displayLink(target: self, selector: #selector(tick))
        }
        link.preferredFrameRateRange = CAFrameRateRange(minimum: 60, maximum: 120, preferred: 120)
        if controlsOnly { link.preferredFrameRateRange = CAFrameRateRange(minimum: 30, maximum: 60, preferred: 60) }
        link.add(to: .main, forMode: .common)
    }
    func resize() {
        let s = stage.bounds.size
        guard s.width > 0, s.height > 0 else { return }
        let ratio = min(window.backingScaleFactor, 2200 / s.width, 1500 / s.height)
        let size = NSSize(width: floor(s.width * ratio), height: floor(s.height * ratio))
        if size != stage.layer3D.drawableSize {
            stage.layer3D.drawableSize = size
            r.reset = true
        }
        hud.frame = stage.bounds
        hud.needsDisplay = true
    }
    func windowDidResignKey(_ notification: Notification) {
        guard check == nil else { return }
        pilot.stop()
        pilot.shift = false
        pilot.slow = false
        last = 0
    }
    func windowDidBecomeKey(_ notification: Notification) { r.reset = true }
    func windowDidChangeOcclusionState(_ notification: Notification) {
        if window.occlusionState.contains(.visible) { r.reset = true }
    }
    func windowWillClose(_ notification: Notification) {
        link?.invalidate()
        link = nil
        NSApp.terminate(nil)
    }
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
    @objc func about() {
        let alert = NSAlert()
        alert.messageText = "London  ·  Shard & City"
        alert.informativeText =
            "A local study in glass, light and flight.\n\n© OpenStreetMap contributors, ODbL\nopenstreetmap.org/copyright\nContains Environment Agency information © Environment Agency and/or database right.\nSky, foliage and materials generated locally.\n\nP saves a picture to Pictures/London Flight. F shows the frame rate. G shows the triangle mesh."
        alert.runModal()
    }
    func notify(_ msg: String) {
        hud.message = msg
        noticeUntil = CACurrentMediaTime() + 3.1
        hud.needsDisplay = true
    }
    func fly(_ n: Int) {
        hud.mapping = false
        hud.help = false
        if !pilot.visit(n) { r.reset = true }
        hud.needsDisplay = true
    }
    func play() {
        pilot.toggleTour()
        hud.mapping = false
        hud.help = false
        hud.hiddenAll = false
        hud.needsDisplay = true
        r.reset = true
    }
    func toggleMap() {
        if pilot.touring != nil { pilot.stop() }
        hud.hover = nil
        hud.mapping.toggle()
        hud.mapDown=nil
        if hud.mapping {
            hud.setPage(3)
        }
        hud.hiddenAll = false
        hud.help = false
        hud.needsDisplay = true
    }
    func light() {
        r.light = Float((Int(r.light) + 1) % 4)
        r.reset = true
        hud.needsDisplay = true
    }
    func handle(_ e: NSEvent, _ down: Bool) {
        let k = e.keyCode
        if !down {
            pilot.keys.remove(k)
            return
        }
        if hud.mapping && !hud.hiddenAll && hud.searchKey(e) { return }
        guard !e.isARepeat else { return }
        if [123, 124, 125, 126, 13, 0, 1, 2, 12, 14].contains(k) {
            pilot.takeControl()
            pilot.keys.insert(k)
            if earlyHelp { hud.help = false }
            wakeForInput()
            return
        }
        if let t = e.charactersIgnoringModifiers, let n = Int(t), (0...9).contains(n) {
            fly((n + 9) % 10 + (e.modifierFlags.contains(.option) ? originalPinCount : 0))
            return
        }
        switch k {
        case 48:
            let backwards = e.modifierFlags.contains(.shift)
            let entries = ["The forecourt","Shaftesbury Memorial","Great Russell Street","Marble Arch gates",
                           "Hyde Park Corner","Brompton Road","The rotunda","Waterhouse entrance","Bankside","White Tower"]
            let current: Int
            if pilot.anchor == 30, let first = streets.firstIndex(where: { $0.name == "Charing Cross Road" }) {
                current = backwards ? streets.firstIndex(where: { $0.name == "The forecourt" })! : first - 1
            } else if let anchor = pilot.anchor, anchor >= originalPinCount,
                      let first = streets.firstIndex(where: { $0.name == entries[anchor-originalPinCount] }) {
                current = backwards ? first : first - 1
            } else {
                current = streetIndex ?? (backwards ? 0 : -1)
            }
            street((current + (backwards ? -1 : 1) + streets.count) % streets.count)
            if let name = streetName { notify(name + "   ·   Tab for next street") }
        case 8: fly(10)
        case 11: fly(11)
        case 45: fly(12)
        case 31: fly(13)
        case 17: fly(14)
        case 38: fly(15)
        case 40: fly(16)
        case 32: fly(17)
        case 34: fly(18)
        case 9: fly(19)
        case 16: fly(20)
        case 7: fly(21)
        case 6: fly(22)
        case 27: fly(23)
        case 24: fly(24)
        case 33: fly(25)
        case 30: fly(26)
        case 41: fly(27)
        case 43: fly(28)
        case 47: fly(29)
        case 39: fly(30)
        case 15: play()
        case 46:
            if e.modifierFlags.contains(.option) {
                if !hud.mapping { toggleMap() }
                hud.setPage(2)
                hud.hover = nil
                hud.hiddenAll = false
            } else { toggleMap() }
        case 4: hud.hiddenAll.toggle()
        case 37: light()
        case 5: r.showMesh.toggle()
        case 35: pendingPhoto = true
        case 3:
            hud.metrics.toggle()
            hud.hiddenAll = false
        case 44:
            earlyHelp = false
            hud.help.toggle()
            hud.hiddenAll = false
        case 53:
            pilot.stop()
            hud.mapping = false
            hud.help = false
            hud.hiddenAll = false
        case 49: pilot.stop()
        default: break
        }
        hud.needsDisplay = true
    }
    func goToPin(_ i: Int) {
        if i < sites.count { fly(i); return }
        let offset = sites.count + boroughs.count
        street(i >= offset ? i - offset : firstStreet(i - sites.count))
        if let name = streetName { notify(name + "   ·   Tab for next view") }
    }
    func goToPlace(_ target: MapMatch) {
        if let i = target.pin { goToPin(i) }
        else { goAbove(target.point, title: target.name) }
    }
    private func goAbove(_ q: CGPoint, title: String? = nil) {
        let low = max(145, min(410, Float(41 / hud.viewport.scale)))
        for altitude in [low, max(220, low), max(340, low), Float(410)] {
            let destination = V(Float(q.x), Float(q.y), altitude)
            let valid = pilot.walls.moved(destination, by: .zero)
            guard length(valid - destination) < 1, pilot.walls.clear(destination) else { continue }
            pilot.stop()
            pilot.takeControl()
            streetIndex = nil
            pilot.camera = Viewpoint(destination, V(destination.x, destination.y + 0.32 * destination.z, 0), 59)
            hud.mapping = false
            if let title { notify(title) }
            r.reset = true
            hud.needsDisplay = true
            return
        }
        notify("Choose a clear point inside London")
    }
    func click(_ p: NSPoint) -> Bool {
        if pilot.touring != nil {
            pilot.stop()
            hud.needsDisplay = true
            return false
        }
        if hud.hiddenAll { return false }
        for (i, b) in hud.buttons.enumerated() where b.contains(p) {
            switch i {
            case 0: toggleMap()
            case 1: light()
            case 2: pendingPhoto = true
            case 4: play()
            default:
                earlyHelp = false
                hud.help.toggle()
                hud.needsDisplay = true
            }
            return true
        }
        if hud.mapping {
            if hud.choosePage(at: p) { return true }
            if hud.pageRegion.contains(p) {
                let here = hud.viewport.ground(p)
                if let place = hud.selectedPlace,
                   hypot(place.point.x - here.x, place.point.y - here.y) * hud.viewport.scale < 12 {
                    goToPlace(place)
                } else if let i = hud.pinAt(p) { goToPin(i) }
                else { goAbove(here) }
                return true
            }
            if let i = hud.pinAt(p) { goToPin(i); return true }
            if !hud.mapRect.contains(p) || (p.x > hud.mapRect.maxX - 54 && p.y < hud.mapRect.minY + 51) {
                toggleMap()
            }
            return true
        }
        if hud.help && NSRect(x: 24, y: hud.bounds.height - 208, width: 345, height: 184).contains(p) {
            hud.help = false
            hud.needsDisplay = true
            return true
        }
        return false
    }
    func photo() {
        let url =
            check?.folder
            ?? FileManager.default.urls(for: .picturesDirectory, in: .userDomainMask)[0].appendingPathComponent(
                "London Flight")
        do {
            try FileManager.default.createDirectory(at: url, withIntermediateDirectories: true)
            let dst = url.appendingPathComponent("London-\(Int(Date().timeIntervalSince1970*1000)).png")
            let w = Int(stage.layer3D.drawableSize.width)
            let h = Int(stage.layer3D.drawableSize.height)
            let photo = r.texture(w, h)
            r.render(pilot.camera, photo, native: true) { _ in
                DispatchQueue.global(qos: .userInitiated).async {
                    do {
                        try saveImage(photo, dst)
                        DispatchQueue.main.async { self.notify("Saved in Pictures / London Flight") }
                    } catch { DispatchQueue.main.async { self.notify("Couldn’t save the picture") } }
                }
            }
        } catch { notify("Couldn’t create the pictures folder") }
    }
    // The display link can slow down when nothing has moved for a while.
    // Submit the first camera change without waiting an extra display interval.
    func wakeForInput() {
        if stage.dragging, r.settledFrames < 3 { resumeDraw() }
        if check == nil && r.settledFrames >= 3 && link != nil {
            waitingForInputFrame = true
            tick(link)
        }
    }

    @objc func tick(_ link: CADisplayLink) {
        let t = CACurrentMediaTime()
        if check == nil && (!window.isVisible || !window.occlusionState.contains(.visible)) {
            waitingForInputFrame = false
            last = 0
            return
        }
        let dt = Float(last == 0 ? 1 / 60.0 : max(0, t - last))
        r.refreshHz = Double(window.screen?.maximumFramesPerSecond ?? 60)
        last = t
        pilot.advance(dt)
        if earlyHelp && t - start > 7.5 {
            hud.help = false
            earlyHelp = false
        }
        if t > noticeUntil { hud.message = "" }
        if controlsOnly, let check {
            precondition(!window.isVisible && !window.isKeyWindow)
            if pendingPhoto { pendingPhoto = false; photo() }
            check.step(self, t)
            return
        }
        // Once the still view has converged, the compositor can keep it. No repeated
        // full-frame ray tracing while the user reads the map or leaves the window open.
        let mayIdle = check == nil && !hud.metrics && !pendingPhoto && !r.reset && r.settledFrames >= 48
        if mayIdle && r.matches(pilot.camera) {
            if t > nextHUD {
                updateCaption()
                nextHUD = t + 0.25
            }
            frames = 0
            lastReport = t
            return
        }
        if stage.dragging && t < stage.pressUntil && !r.reset && !hud.metrics && !pendingPhoto &&
            r.settledFrames >= 3 && r.matches(pilot.camera) { return }
        // Keep the GPU free between the last full-size refinement samples.
        // A new pose, resize, light change, photo or metrics request bypasses this.
        if check == nil && r.settledFrames >= 12 && !hud.metrics && !pendingPhoto &&
            !r.reset && t - lastDraw < 0.032 && r.matches(pilot.camera) {
            return
        }
        if (available == nil || rendering) && r.settledFrames < 3 && !r.matches(pilot.camera) {
            missedMotionAt = t
        }
        guard let draw = available else {
            prepareSurface()
            return
        }
        let size = stage.layer3D.drawableSize
        guard draw.texture.width == Int(size.width), draw.texture.height == Int(size.height) else {
            available = nil
            prepareSurface()
            return
        }
        guard !rendering else { return }
        waitingForInputFrame = false
        missedMotionAt = 0
        rendering = true
        available = nil
        lastDraw = t
        frames += 1
        if t - lastReport >= 0.55 {
            hud.fps = Int(round(Double(frames) / (t - lastReport)))
            frames = 0
            lastReport = t
        }
        if t > nextHUD {
            updateCaption()
            nextHUD = t + 0.10
        }
        if pendingPhoto {
            pendingPhoto = false
            photo()
        }
        if let test = check {
            let visible = window.occlusionState.contains(.visible), step = test.stage
            draw.addPresentedHandler { d in test.present(d.presentedTime, t, visible, step) }
        }
        r.holdingInput = stage.dragging || !pilot.keys.isEmpty
        let view = pilot.cadence.view(pilot.camera, at: t)
        r.render(view, draw.texture, drawable: draw) { [weak self] _ in
            DispatchQueue.main.async { [weak self] in
                self?.rendering = false
                self?.resumeDraw()
            }
        }
        prepareSurface()
        check?.step(self, t)
    }
}
