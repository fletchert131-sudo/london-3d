import AppKit
import simd

// Only active with --live-check. Drive the window through its own responder chain,
// and measure the times the compositing system actually presented the drawables.
final class LiveCheck {
    let folder: URL
    let lock = NSLock()
    let captures = DispatchQueue(label: "London.window-captures", qos: .utility)
    private var timings = [(Double, Double, Bool, Int)]()
    var stage = 0
    var firstLegOffset = 0.0
    var begin = 0.0
    private var oldPhotos = Set<URL>()
    private var firstMap: MapViewport?
    private var requestedMapAt = 0.0
    var eye = V.zero
    init(_ path: String) { folder = URL(fileURLWithPath: path) }
    func present(_ t: Double, _ draw: Double, _ visible: Bool, _ step: Int) {
        lock.lock()
        defer { lock.unlock() }
        timings.append((draw, t, visible, step))
    }
    func step(_ a: CityApp, _ now: Double) {
        let elapsed = now - a.start - (stage >= 3 ? firstLegOffset : 0)
        func require(_ passed: Bool, _ text: String = "Unexpected camera or control state", line: Int = #line) {
            if !passed {
                fputs("Window check failed at stage \(stage), line \(line) — \(text)\n", stderr)
                exit(1)
            }
        }
        func key(_ k: UInt16, _ text: String, down: Bool = true, option: Bool = false, shift: Bool = false) {
            let e = NSEvent.keyEvent(
                with: down ? .keyDown : .keyUp, location: .zero, modifierFlags: option ? [.option] : (shift ? [.shift] : []), timestamp: now,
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
                // AppKit discards mouse events for a hidden window. Drive
                // the same responder without moving the system pointer.
                if a.controlsOnly {
                    if type == .leftMouseDown { a.stage.mouseDown(with: e) }
                    else { a.stage.mouseUp(with: e) }
                } else {
                    a.window.sendEvent(e)
                }
            }
        }
        func showPage(_ n:Int) {
            let b=a.hud.pageButton(n)
            click(NSPoint(x:b.midX,y:b.midY))
            require(a.hud.atlasPage==n)
        }
        func capture(_ name: String) {
            let v = a.hud
            let image = v.bitmapImageRepForCachingDisplay(in: v.bounds)!
            v.cacheDisplay(in: v.bounds, to: image)
            let url = folder.appendingPathComponent(name + ".png")
            let pixels = image.cgImage!
            captures.async {
                let bitmap = NSBitmapImageRep(cgImage: pixels)
                try! bitmap.representation(using: .png, properties: [:])!.write(to: url)
            }
        }
        switch stage {
        case 0 where elapsed > 0.5:
            if let opening = Bundle.main.object(forInfoDictionaryKey: "LondonOpeningView") as? String {
                if let i = streets.firstIndex(where: { $0.name == opening }) {
                    require(a.streetName == opening && a.r.light == (i >= innerStreets.count ? 1 : 2), "Wrong opening street")
                    for j in 1...streets.count {
                        key(48, "\t")
                        let street = streets[(i+j) % streets.count]
                        require(a.streetName == street.name && a.r.walls.clear(a.pilot.camera.eye),
                                "Street shortcut or clearance failed")
                    }
                    for j in 1...streets.count {
                        key(48, "\t", shift: true)
                        let target = streets[(i + streets.count - j) % streets.count]
                        require(a.streetName == target.name, "Reverse street shortcut failed")
                    }
                    a.hud.message = ""
                    print("All", streets.count, "street shortcuts in both directions returned to", opening)
                } else {
                    require(a.pilot.anchor.map { sites[$0].name } == opening, "Wrong opening pin")
                }
                if let anchor = a.pilot.anchor, anchor >= originalPinCount {
                    let camera = a.pilot.camera
                    let first = streets.firstIndex(where: { $0.name == "The forecourt" })!
                    if anchor == originalPinCount {
                        for j in 0..<streets.count {
                            key(48,"\t")
                            require(a.streetName == streets[(first+j)%streets.count].name &&
                                    a.r.walls.clear(a.pilot.camera.eye), "Palace walk")
                        }
                        print("All", streets.count, "street views passed from Buckingham Palace")
                        a.pilot.camera = camera
                        a.pilot.anchor = anchor
                        a.hud.message = ""
                    }
                }
                if a.pilot.anchor == 30 {
                    let openingCamera = a.pilot.camera
                    for j in 0..<streets.count {
                        key(48,"\t")
                        let expected=streets[(11+j) % streets.count]
                        require(a.streetName == expected.name && a.r.walls.clear(a.pilot.camera.eye),
                                "BT walk or street clearance failed")
                    }
                    a.pilot.camera = openingCamera
                    a.pilot.anchor = 30
                    a.hud.message = ""
                    print("All",streets.count,"street views passed from BT Tower")
                }
                if (a.pilot.anchor ?? 0) >= 12 { require(a.r.light == 2, "Wrong opening light") }
            }
            for stop in streets + sites {
                let title = (stop.name as NSString).size(withAttributes: [
                    .font: NSFont.systemFont(ofSize: 13, weight: .semibold)])
                let width = Overlay.locationWidth(stop.name)
                require(width - 60 >= 16 + title.width + 18 && width <= 340, "Location label")
            }
            print("All street and map title widths clear the altitude at minimum window size")
            capture("controls")
            key(5, "g")
            require(a.r.showMesh)
            key(5, "g")
            require(!a.r.showMesh)
            oldPhotos = Set(try! FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil))
            key(35, "p")
            require(a.pendingPhoto, "Photo shortcut did not request a picture")
            // Exercise the standard four-light sequence even for a dusk preview.
            for _ in 0..<3 where a.r.light != 0 { key(37, "l") }
            let b = a.hud.buttons[0]
            click(NSPoint(x: b.midX, y: b.midY))
            require(a.hud.mapping, "Map did not open")
            if a.controlsOnly {
                firstMap = a.hud.viewport
                key(44, "/")
                key(0, "Brockwell Lido")
                key(36, "\r")
                require(abs(a.hud.viewport.focus.y + 6333) < 1, "Search landed on the road above the Lido")
                capture("lido-first-frame")
                requestedMapAt = now
            }
        case 1 where elapsed > 0.85:
            if a.controlsOnly, let view = firstMap {
                if !a.atlas.finishedDrawing(a.hud.viewport) {
                    require(now - requestedMapAt < 4, "High detail map failed to settle")
                    return
                }
                capture("lido-settled")
                print("Vector map settled by", now - requestedMapAt, "seconds")
                a.hud.resetSearch()
                a.hud.viewport = view
                firstMap = nil
            }
            capture("atlas")
            if a.controlsOnly {
                let hud=a.hud
                let v=hud.viewport
                require(hud.atlasPage==3 && v.scale>0)
                let original=a.pilot.camera
                let anchor=a.pilot.anchor
                let sample=CGPoint(x:v.frame.midX+87,y:v.frame.midY-17)
                let focus=v.ground(sample)
                hud.zoomMap(2.7,at:sample)
                let located=hud.viewport.screen(focus)
                require(hypot(located.x-sample.x,located.y-sample.y)<0.001,"Zoom lost pointer")
                require(hud.startMap(sample))
                let end=CGPoint(x:sample.x+67,y:sample.y+23)
                hud.dragMap(end)
                hud.endMap(end)
                let next=hud.viewport.screen(focus)
                require(hypot(next.x-end.x,next.y-end.y)<0.001 && a.pilot.camera.eye==original.eye,"Pan moved pilot")
                let fit=hud.navigationButton(2)
                click(NSPoint(x:fit.midX,y:fit.midY))
                require(hud.viewport.scale==hud.viewport.fit,"Fit")
                capture("full-map")
                // Destination pins belong to the landmark, even when the best
                // viewing point is hundreds of metres away on another bank.
                let bounds = hud.viewport
                let checks: [(String,CGFloat,CGFloat)] = [
                    ("Blackfriars",-1418,-240), ("Lord’s Cricket Ground",-6125,2174),
                    ("Stamford Bridge",-7395,-3145), ("The Oval",-2111,-2914),
                    ("Battersea Power Station",-4162,-3090), ("The O2",6077,-781)
                ]
                for (name,x,y) in checks {
                    let index=boroughs.firstIndex { $0.name == name }!
                    let id=sites.count+index
                    hud.viewport.focus=CGPoint(x:x,y:y)
                    hud.viewport.scale=0.52
                    let location=hud.viewport.ground(hud.marker(id))
                    require(hypot(x-location.x,y-location.y)<1,"Pin misplaced at "+name)
                    require(hud.pinAt(hud.marker(id)) == id,"Unselectable landmark "+name)
                    let eye=boroughs[index].views[0].view.eye
                    let camera=hud.viewport.ground(hud.marker(sites.count+boroughs.count+firstStreet(index)))
                    require(hypot(camera.x-CGFloat(eye.x),camera.y-CGFloat(eye.y))<0.01,"Lost camera "+name)
                    if name=="Blackfriars" { capture("south-bank-pin") }
                }
                hud.viewport = bounds
                print("Six named landmark pins checked independently of street camera locations")
                let savedView = a.pilot.camera
                let box = hud.field
                click(CGPoint(x: box.midX, y: box.midY))
                require(hud.typing)
                for letter in "Brockwell Lido" { key(0, String(letter)) }
                require(hud.matches.first?.name == "Brockwell Lido" && a.pilot.keys.isEmpty)
                capture("lido-search")
                key(36, "\r")
                require(hud.selectedPlace?.name=="Brockwell Lido")
                capture("lido-found")
                key(36, "\r")
                require(!hud.mapping && a.streetName == "Brockwell Lido")
                key(46, "m")
                key(44, "/")
                key(0, "U.S. Embassy")
                require(hud.matches.first?.name=="Embassy pond")
                key(53, "")
                require(!hud.typing && hud.mapping)
                key(44, "/")
                key(0,"Lord's")
                require(hud.matches.first?.name.contains("Lord") == true)
                key(53, "")
                key(44, "/")
                key(0, "Cable Street")
                guard let found = hud.matches.firstIndex(where: { $0.name == "Cable Street" }) else {
                    fatalError("Missing map street")
                }
                let at = hud.resultBox(found)
                click(CGPoint(x: at.midX, y: at.midY))
                require(hud.selectedPlace?.name=="Cable Street")
                key(53, "")
                require(hud.mapping && hud.selectedPlace == nil)
                a.pilot.camera = savedView
                hud.viewport = bounds
                print("Offline keyboard and pointer search, alias, apostrophe, map focus and arrival passed")
                let arbitrary=CGPoint(x:-5510,y:-4130)
                let arrival=hud.viewport.screen(arbitrary)
                require(hud.pinAt(arrival)==nil)
                click(arrival)
                require(!hud.mapping && abs(a.pilot.camera.eye.x+5510)<1 && abs(a.pilot.camera.eye.y+4130)<1,"Aerial arrival")
                key(46,"m")
                let p=CGPoint(x:-8010,y:3710)
                hud.viewport.focus=p
                hud.viewport.scale=0.64
                let guide=hud.viewport.screen(p)
                let before=hud.viewport.ground(guide)
                let view=hud.viewport.screen(before)
                require(hypot(view.x-guide.x,view.y-guide.y)<0.001,"Calibrated scale")
                let near=streets.firstIndex(where:{$0.name=="Kilburn signals"})!
                let marker=hud.marker(sites.count+boroughs.count+near)
                require(hud.pinAt(marker)==sites.count+boroughs.count+near)
                click(marker)
                require(a.streetIndex==near && a.streetName=="Kilburn signals","Street arrival")
                a.pilot.stop()
                a.pilot.camera=original
                a.pilot.anchor=anchor
                key(46,"m")
                print("Street atlas pan, pointer zoom, fit, projection, free choice and street arrival passed")
            }
            let origin = a.hud.mapCorner
            for page in [1,0] {
              let button = a.hud.pageButton(page)
              click(NSPoint(x: button.midX,y: button.midY))
              require(a.hud.wide == (page == 1))
              if page == 1 { capture("districts") }
              for n in a.hud.pinRange {
                let rect = a.hud.pinLabel(n)
                let marker = a.hud.marker(n)
                let pin = NSPoint(x:marker.x-a.hud.mapCorner.x,y:marker.y-a.hud.mapCorner.y)
                for pos in [NSPoint(x: rect.midX, y: rect.midY), pin] {
                    let global = NSPoint(x: origin.x + pos.x, y: origin.y + pos.y)
                    require(a.hud.pinAt(global) == n, "Ambiguous map point")
                }
                for j in a.hud.pinRange where j != n { require(!rect.intersects(a.hud.pinLabel(j))) }
              }
            }
            // Exercise the actual click and key paths on the wide page.
            if a.controlsOnly {
                let original = a.pilot.camera
                let anchor = a.pilot.anchor
                let third = a.hud.pageButton(2)
                click(NSPoint(x: third.midX, y: third.midY))
                require(a.hud.exploring && boroughs.count == 47)
                capture("boroughs")
                for i in boroughs.indices {
                    let b = a.hud.groupBox(i)
                    let p = NSPoint(x: origin.x+b.midX, y: origin.y+b.midY)
                    require(a.hud.pinAt(p) == sites.count+i)
                    click(p)
                    let at = firstStreet(i)
                    require(a.streetName == streets[at].name && !a.hud.mapping, "Borough arrival")
                    key(48,"\t")
                    require(a.streetName == streets[(at+1)%streets.count].name, "Borough next view")
                    key(46,"m",option:true)
                    require(a.hud.mapping && a.hud.exploring)
                }
                print("Boroughs page and all \(boroughs.count) entries passed")
                let keys: [UInt16] = [18,19,20,21,23,22,26,28,25,29]
                for j in keys.indices {
                    let i = originalPinCount + j
                    let page = a.hud.pageButton(1)
                    click(NSPoint(x: page.midX, y: page.midY))
                    let box = a.hud.pinLabel(i)
                    click(NSPoint(x: origin.x + box.midX, y: origin.y + box.midY))
                    require(a.pilot.anchor == i && !a.hud.mapping, "District pin")
                    key(48,"\t")
                    require(a.streetName != nil, "Street walk from district")
                    if j == 5 {
                        key(48,"\t")
                        key(48,"\t")
                        require(a.streetName == "Victoria and Albert Museum")
                        capture("long-title")
                    }
                    key(keys[j],String((j+1)%10),option: true)
                    require(a.pilot.anchor == i, "Option-number shortcut")
                    key(46,"m")
                    require(a.hud.mapping && a.hud.atlasPage==3, "Interactive map from district")
                    showPage(1)
                    require(a.hud.mapping && a.hud.wide, "District map selection")
                }
                a.pilot.stop()
                a.pilot.camera = original
                a.pilot.anchor = anchor
                let page = a.hud.pageButton(0)
                click(NSPoint(x: page.midX, y: page.midY))
                a.hud.message = ""
                print("Both pages, ten district pins, street entries and Option-number shortcuts passed")
            }
            let b = a.hud.pinLabel(2)
            let o = a.hud.mapCorner
            click(NSPoint(x: o.x + b.midX, y: o.y + b.midY))
            require(a.pilot.anchor == 2 && !a.hud.mapping, "Pin did not fly")
            // A preview may start beyond the Thames. Budget for that longer initial
            // flight only, with the original deadline for the Shard opening.
            if let trip = a.pilot.route {
                require(trip.seconds <= 5.8)
                firstLegOffset = max(0, Double(trip.seconds) - 4.2)
                print("Crown approach", trip.distance, "m,", trip.seconds, "s")
            }
        case 2 where elapsed > 1.2:
            let photos =
                (try! FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil)).filter
            { !oldPhotos.contains($0) && $0.lastPathComponent.hasPrefix("London-") && $0.pathExtension == "png" }
            // The keyboard shortcut schedules a render and PNG encoding on
            // separate queues. Allow completion without delaying any flights.
            if photos.isEmpty && elapsed < 3.0 { return }
            require(photos.count == 1, "Expected one new photo")
            let size = a.stage.layer3D.drawableSize
            let data = try? Data(contentsOf: photos[0])
            let bitmap = data.flatMap { NSBitmapImageRep(data: $0) }
            require(bitmap?.pixelsWide == Int(size.width) && bitmap?.pixelsHigh == Int(size.height),
                    "Missing or incorrectly sized photo")
            print("New photo decoded at", Int(size.width), "x", Int(size.height))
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
            key(8, "c")
            require(a.pilot.anchor == 10)
        case 10 where elapsed > 36.85 + Double(Tour.seconds):
            require(length(a.pilot.camera.eye - sites[10].view.eye) < 0.01)
            key(46, "m")
            require(a.hud.mapping)
            showPage(0)
            capture("angel-map")
            let rect = a.hud.pinLabel(10)
            let o = a.hud.mapCorner
            click(NSPoint(x: o.x + rect.midX, y: o.y + rect.midY))
            require(a.pilot.anchor == 10 && !a.hud.mapping)
            key(11, "b")
            require(a.pilot.anchor == 11)
        case 11 where elapsed > 42.85 + Double(Tour.seconds):
            require(length(a.pilot.camera.eye - sites[11].view.eye) < 0.01)
            key(46, "m")
            require(a.hud.mapping)
            showPage(0)
            capture("bank-map")
            let rect = a.hud.pinLabel(11)
            let o = a.hud.mapCorner
            click(NSPoint(x: o.x + rect.midX, y: o.y + rect.midY))
            require(a.pilot.anchor == 11 && !a.hud.mapping)
            key(45, "n")
            require(a.pilot.anchor == 12)
        case 12 where elapsed > 48.85 + Double(Tour.seconds):
            require(length(a.pilot.camera.eye - sites[12].view.eye) < 0.01)
            key(46, "m")
            require(a.hud.mapping)
            showPage(0)
            capture("mansion-map")
            let rect = a.hud.pinLabel(12)
            let o = a.hud.mapCorner
            click(NSPoint(x: o.x + rect.midX, y: o.y + rect.midY))
            require(a.pilot.anchor == 12 && !a.hud.mapping)
            key(31, "o")
            require(a.pilot.anchor == 13)
        case 13 where elapsed > 54.85 + Double(Tour.seconds):
            require(length(a.pilot.camera.eye - sites[13].view.eye) < 0.01)
            key(46, "m")
            require(a.hud.mapping)
            showPage(0)
            capture("poultry-map")
            let rect = a.hud.pinLabel(13)
            let o = a.hud.mapCorner
            click(NSPoint(x: o.x + rect.midX, y: o.y + rect.midY))
            require(a.pilot.anchor == 13 && !a.hud.mapping)
            key(17, "t")
            require(a.pilot.anchor == 14)
        case 14 where elapsed > 60.85 + Double(Tour.seconds):
            require(length(a.pilot.camera.eye - sites[14].view.eye) < 0.01)
            key(46, "m")
            require(a.hud.mapping)
            showPage(0)
            capture("ned-map")
            let rect = a.hud.pinLabel(14)
            let o = a.hud.mapCorner
            click(NSPoint(x: o.x + rect.midX, y: o.y + rect.midY))
            require(a.pilot.anchor == 14 && !a.hud.mapping)
            key(38, "j")
            require(a.pilot.anchor == 15)
        case 15...30 where elapsed > 60.85 + Double(stage - 14) * 6 + Double(Tour.seconds):
            let i = stage
            require(length(a.pilot.camera.eye - sites[i].view.eye) < 0.01)
            key(46, "m")
            require(a.hud.mapping)
            showPage(0)
            capture(["cheapside-map", "bow-map", "paul-map", "ludgate-map", "fleet-map", "court-map", "somerset-map", "strand-map", "trafalgar-map", "guards-map", "hall-map", "abbey-map", "ben-map", "parliament-map", "eye-map", "tower-map"][i-15])
            let r = a.hud.pinLabel(i)
            click(NSPoint(x: a.hud.mapCorner.x + r.midX, y: a.hud.mapCorner.y + r.midY))
            require(a.pilot.anchor == i && !a.hud.mapping)
            if i < 30 {
                switch i {
                case 15: key(40, "k")
                case 16: key(32, "u")
                case 17: key(34, "i")
                case 18: key(9, "v")
                case 19: key(16, "y")
                case 20: key(7, "x")
                case 21: key(6, "z")
                case 22: key(27, "-")
                case 23: key(24, "=")
                case 24: key(33, "[")
                case 25: key(30, "]")
                case 26: key(41, ";")
                case 27: key(43, ",")
                case 28: key(47, ".")
                case 29: key(39, "'")
                default: preconditionFailure()
                }
                require(a.pilot.anchor == i + 1)
                stage += 1
                return
            }
            if a.controlsOnly {
                captures.sync {}
                print("Hidden control replay passed. No visible or key window, no frame timing.")
                a.link.invalidate()
                NSApp.terminate(nil)
                return
            }
            lock.lock()
            let snapshot = timings
            lock.unlock()
            let list = Set(snapshot.map { $0.1 }.filter { $0 >= begin && $0 < now }).sorted()
            let rows = snapshot.filter { $0.0 >= begin && $0.0 < now }
                .map { "\($0.0),\($0.1),\($0.2 ? 1 : 0),\($0.3)" }
            try! rows.joined(separator: "\n").write(
                to: folder.appendingPathComponent("timestamps.csv"), atomically: true, encoding: .utf8)
            guard list.count > 2 else {
                print("No display timestamps")
                exit(2)
            }
            let gaps = zip(list.dropFirst(), list).map { ($0 - $1) * 1000 }.sorted()
            let fps = Double(gaps.count) / (list.last! - list.first!)
            let d = a.stage.layer3D.drawableSize
            let report = String(
                format:
                    "%@ · %d × %d · %d presented frames in %.2f s\n%.1f fps · median %.2f ms · p95 %.2f ms · max %.2f ms · %d over 33.4 ms\nMap, pin, photo, crown, light changes, bridge descent, keyboard ascent, tour, Belfast, Walkie Talkie, One Angel Court (C and pin), Bank junction (B and pin), Mansion House (N and pin), No 1 Poultry (O and pin), The Ned (T and pin), Cheapside (J and pin), St Mary-le-Bow (K and pin), St Paul’s (U and pin), Ludgate Hill (I and pin), Fleet Street (V and pin) all ten western stops and BT Tower keyboard and map destinations passed.",
                a.r.device.name, Int(d.width), Int(d.height), list.count, list.last! - list.first!, fps,
                gaps[gaps.count / 2], gaps[gaps.count * 95 / 100], gaps.last!, gaps.filter { $0 > 33.4 }.count)
            print("Presentation timestamps cover", list.last! - list.first!, "s of", now - begin, "s of controls")
            print(report)
            try! report.write(
                to: folder.appendingPathComponent("presentation.txt"), atomically: true, encoding: .utf8)
            a.link.invalidate()
            captures.sync {}
            NSApp.terminate(nil)
        default: return
        }
        stage += 1
    }
}
