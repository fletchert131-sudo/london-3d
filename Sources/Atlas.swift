import AppKit
import simd

private let amber = NSColor(srgbRed: 1, green: 0.8, blue: 0.48, alpha: 1)
private let ink = NSColor(srgbRed: 0.05, green: 0.075, blue: 0.1, alpha: 0.92)
private func label(
    _ title: String, _ x: CGFloat, _ y: CGFloat, _ size: CGFloat = 13, _ color: NSColor = .white,
    _ weight: NSFont.Weight = .medium, mono: Bool = false
) {
    let font =
        mono
        ? NSFont.monospacedSystemFont(ofSize: size, weight: weight)
        : NSFont.systemFont(ofSize: size, weight: weight)
    (title as NSString).draw(at: NSPoint(x: x, y: y), withAttributes: [.font: font, .foregroundColor: color])
}
private func card(_ rect: NSRect, radius: CGFloat = 12, color: NSColor = ink) {
    let shape = NSBezierPath(roundedRect: rect, xRadius: radius, yRadius: radius)
    color.setFill()
    shape.fill()
    NSColor.white.withAlphaComponent(0.14).setStroke()
    shape.lineWidth = 0.8
    shape.stroke()
}
private func symbol(_ name: String, _ x: CGFloat, _ y: CGFloat, _ size: CGFloat = 16) {
    guard
        let icon = NSImage(systemSymbolName: name, accessibilityDescription: nil)?.withSymbolConfiguration(
            NSImage.SymbolConfiguration(pointSize: size, weight: .semibold).applying(
                .init(paletteColors: [.white])))
    else { return }
    icon.draw(
        in: NSRect(x: x, y: y, width: size, height: size), from: .zero, operation: .sourceOver, fraction: 1,
        respectFlipped: true, hints: nil)
}
func mapPoint(_ xy: XY, wide: Bool = false) -> NSPoint {
    if wide { return NSPoint(x: 618 + CGFloat(xy.x)*0.08, y: 215 - CGFloat(xy.y)*0.092) }
    return NSPoint(x: 577 + CGFloat(xy.x) * 0.134, y: 223 - CGFloat(xy.y) * 0.134 + CGFloat(max(0,xy.y - 780)) * 0.055)
}
class Atlas {
    private let river = NSBezierPath(), buildings = NSBezierPath(), roads = NSBezierPath()
    // Store the base once at Retina scale. Only the heading, position and
    // hover/selection overlay change as the pilot travels across the map.
    lazy var base: NSImage = {
        let size = NSSize(width: 727, height: 426)
        let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 1454, pixelsHigh: 852,
            bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
            colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 32)!
        bitmap.size = size
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: bitmap)!
        NSColor(srgbRed: 0.24, green: 0.30, blue: 0.35, alpha: 0.95).setFill()
        buildings.fill()
        NSColor(srgbRed: 0.10, green: 0.33, blue: 0.43, alpha: 1).setFill()
        river.fill()
        NSColor.white.withAlphaComponent(0.3).setStroke()
        roads.lineWidth = 1
        roads.stroke()
        NSGraphicsContext.restoreGraphicsState()
        let image = NSImage(size: size)
        image.addRepresentation(bitmap)
        return image
    }()
    private(set) var districts: Atlas?
    init(_ url: URL, wide: Bool = false) throws {
        let data = try JSONSerialization.jsonObject(with: Data(contentsOf: url)) as! [String: Any]
        func path(_ pts: [[Double]], _ shape: NSBezierPath, closed: Bool = true) {
            for (i, p) in pts.enumerated() {
                let a = mapPoint(XY(Float(p[0]), Float(p[1])),wide: wide)
                if i == 0 { shape.move(to: a) } else { shape.line(to: a) }
            }
            if closed { shape.close() }
        }
        if wide {
            let folder = url.deletingLastPathComponent()
            let streets = try Data(contentsOf: folder.appendingPathComponent("royal.json"))
            let survey = try JSONSerialization.jsonObject(with: streets) as! [String:Any]
            for item in survey["water"] as! [[[[Double]]]] { path(item[0],river) }
            for item in survey["plots"] as! [[Any]] { path((item[1] as! [[[Double]]])[0], buildings) }
            for ring in (survey["forms"] as! [String:[[[Double]]]]).values { path(ring[0], buildings) }
            for item in survey["roads"] as! [[Any]] where (item[1] as! Double) > 3.4 {
                path(item[2] as! [[Double]], roads, closed: false)
            }
        } else {
            districts = try Atlas(url,wide: true)
        }
        for item in data["river"] as! [[[[Double]]]] { path(item[0], river) }
        for item in data["buildings"] as! [[Any]] { path((item[1] as! [[[Double]]])[0], buildings) }
        let valley = url.deletingLastPathComponent().appendingPathComponent("west.json")
        let tile = try JSONSerialization.jsonObject(with: Data(contentsOf: valley)) as! [String: Any]
        for item in tile["water"] as! [[[[Double]]]] { path(item[0], river) }
        for item in tile["plots"] as! [[Any]] { path((item[1] as! [[[Double]]])[0], buildings) }
        for item in tile["roads"] as! [[Any]] where (item[0] as! Double) > 2.5 {
            path(item[1] as! [[Double]], roads, closed: false)
        }
        let north = url.deletingLastPathComponent().appendingPathComponent("north.json")
        let district = try JSONSerialization.jsonObject(with: Data(contentsOf: north)) as! [String: Any]
        for item in district["plots"] as! [[Any]] { path((item[1] as! [[[Double]]])[0], buildings) }
        for item in district["roads"] as! [[Any]] where (item[2] as! Double) > 2.5 {
            path(item[4] as! [[Double]], roads, closed: false)
        }
        let streetURL = url.deletingLastPathComponent().appendingPathComponent("fleet.json")
        let street = try JSONSerialization.jsonObject(with: Data(contentsOf: streetURL)) as! [String: Any]
        for item in street["buildings"] as! [[Any]] {
            let ring = (item[1] as! [[[Double]]])[0]
            if ring.contains(where: { $0[0] < -1390 }) { path(ring, buildings) }
        }
        for item in street["roads"] as! [[Any]] {
            let line = item[1] as! [[Double]]
            if line.contains(where: { $0[0] < -1390 }) { path(line, roads, closed: false) }
        }
        // The west end of Cheapside and St Paul's use the adjoining survey tile.
        let outer = url.deletingLastPathComponent().appendingPathComponent("horizon.json")
        let west = try JSONSerialization.jsonObject(with: Data(contentsOf: outer)) as! [String: Any]
        for item in west["buildings"] as! [[Any]] {
            let ring = (item[1] as! [[[Double]]])[0]
            if let v = ring.first, v[0] <= -739.9 { path(ring, buildings) }
        }
        for item in west["roads"] as! [[[[Double]]]] {
            if let v = item[0].first, v[0] <= -739.9 { path(item[0], roads) }
        }
        for item in west["water"] as! [[[[Double]]]] { path(item[0], river) }
        for item in data["roads"] as! [[Any]] {
            if ["primary", "secondary", "tertiary", "trunk"].contains(item[2] as? String ?? "") {
                path(item[1] as! [[Double]], roads, closed: false)
            }
        }
    }
}
final class Overlay: NSView {
    weak var app: CityApp!
    var atlas: Atlas!
    var mapping = false, help = true, metrics = false, hiddenAll = false
    var message = ""
    var fps = 0
    var hover: Int? = nil
    var exploring = false
    var wide = false
    func groupBox(_ i:Int) -> NSRect {
        NSRect(x: 18+232*CGFloat(i/10), y: 79+31*CGFloat(i%10), width: 224, height: 28)
    }
    var pinRange: Range<Int> { wide ? originalPinCount..<sites.count : 0..<originalPinCount }
    func pageButton(_ index: Int) -> NSRect {
        NSRect(x: mapCorner.x + 179 + 160*CGFloat(index), y: mapCorner.y + 11, width: 156, height: 30)
    }
    func choosePage(at point: NSPoint) -> Bool {
        for i in 0...2 where pageButton(i).contains(point) {
            exploring = i == 2
            wide = i == 1
            hover = nil
            needsDisplay = true
            return true
        }
        return false
    }
    let pointLocations = [
        XY(-139, -610), XY(87, 485), XY(-255, -729), XY(153, 430), XY(290, 503), XY(-231, -208), XY(634, -493),
        XY(386, -344), XY(220, -377), XY(66, 144), XY(-197, 597), XY(-269, 394), XY(-340, 353), XY(-427, 381),
        XY(-388, 420), XY(-589, 433), XY(-629, 438), XY(-959, 426), XY(-1212, 451), XY(-1575, 483),
        XY(-1983, 407), XY(-2301, 191), XY(-2522, 68), XY(-3015, -244), XY(-2956, -574), XY(-2887, -809), XY(-3005, -1166), XY(-2782, -1029), XY(-2786, -1170), XY(-2442, -735), XY(-3770,1279),
        XY(-3975,-956), XY(-3474,17), XY(-2947,1057), XY(-5165,360), XY(-4604,-825),
        XY(-5491,-1155), XY(-6449,-994), XY(-6380,-1558), XY(-1029,-226), XY(585,-208),
    ]
    let labelOrigins = [
        XY(145, 302), XY(291, 69), XY(145, 364), XY(324, 166), XY(323, 122), XY(91, 249),
        XY(302, 366), XY(325, 238), XY(303, 323), XY(309, 199), XY(149, 64), XY(194, 107),
        XY(179, 218), XY(178, 190), XY(173, 136), XY(68, 189), XY(18, 70), XY(79, 127),
        XY(13, 100), XY(14, 218),
        XY(170, 125), XY(119, 161), XY(121, 200), XY(20, 235), XY(26, 274), XY(23, 310), XY(17, 364), XY(247, 342), XY(222, 372), XY(281, 300), XY(104,68),
        XY(336,307), XY(359,184), XY(290,72), XY(83,137), XY(210,235),
        XY(188,311), XY(19,248), XY(19,369), XY(434,269), XY(540,175),
    ]
    let shortcut = ["1","2","3","4","5","6","7","8","9","0","C","B","N","O","T","J","K","U","I","V","Y", "X", "Z", "-", "=", "[", "]", ";", ",", ".", "'"]
    var mapCorner: NSPoint { NSPoint(x: bounds.width - 751, y: 44) }
    var buttons: [NSRect] {
        [102, 104, 44, 44, 88].enumerated().map { index, width in
            NSRect(
                x: bounds.width - [338, 229, 118, 67, 433][index], y: bounds.height - 66, width: CGFloat(width),
                height: 42)
        }
    }
    var mapRect: NSRect { NSRect(origin: mapCorner, size: NSSize(width: 727, height: 426)) }
    override var isFlipped: Bool { true }
    override var isOpaque: Bool { false }
    override func hitTest(_ point: NSPoint) -> NSView? { nil }
    static func locationWidth(_ name: String) -> CGFloat {
        let font = NSFont.systemFont(ofSize: 13, weight: .semibold)
        let title = (name as NSString).size(withAttributes: [.font: font])
        // Left margin, measured title, space, a three-digit altitude and right margin.
        return max(232, 16 + ceil(title.width) + 20 + 44 + 16)
    }
    func pinLabel(_ n: Int) -> NSRect {
        let p = labelOrigins[n]
        if n >= originalPinCount {
            let widths: [CGFloat] = [155,143,138,117,145,92,146,184,115,146]
            return NSRect(x: CGFloat(p.x), y: CGFloat(p.y), width: widths[n-originalPinCount], height: 24)
        }
        return NSRect(
            x: CGFloat(p.x) + (n < 20 ? 294 : 0), y: CGFloat(p.y) - (n < 20 ? 7 : 0),
            width: [93, 106, 98, 98, 96, 114, 110, 94, 108, 113, 125, 111, 121, 106, 80, 101, 123, 84, 108, 110, 110, 130, 105, 134, 115, 104, 146, 88, 99, 102, 104][n], height: 24)
    }
    func pinAt(_ loc: NSPoint) -> Int? {
        let p = NSPoint(x: loc.x - mapCorner.x, y: loc.y - mapCorner.y)
        if exploring {
            return boroughs.indices.first { groupBox($0).contains(p) }.map { sites.count+$0 }
        }
        if let i = pinRange.first(where: { pinLabel($0).contains(p) }) { return i }
        // The two Cheapside destinations are less than eight pixels apart.
        var best: Int?
        var distance: CGFloat = 8
        for i in pinRange {
            let dot = mapPoint(pointLocations[i],wide: wide)
            let gap = hypot(dot.x - p.x, dot.y - p.y)
            if gap < distance { best = i; distance = gap }
        }
        return best
    }
    func drawMap() {
        NSGraphicsContext.saveGraphicsState()
        defer { NSGraphicsContext.restoreGraphicsState() }
        let tr = NSAffineTransform()
        tr.translateX(by: mapCorner.x, yBy: mapCorner.y)
        tr.concat()
        card(NSRect(x: 0, y: 0, width: 727, height: 426), radius: 19, color: ink.withAlphaComponent(0.97))
        label("Choose a view", 20, 16, 17, .white, .semibold)
        for (i,title) in ["City & Westminster","Wider London","Boroughs"].enumerated() {
            let box = pageButton(i).offsetBy(dx: -mapCorner.x, dy: -mapCorner.y)
            let selected = i == (exploring ? 2 : wide ? 1 : 0)
            card(box, radius: 9, color: selected ? amber : ink)
            label(title, box.minX + (i == 0 ? 18 : i == 1 ? 34 : 45), box.minY + 7, 12, selected ? ink : .white, .semibold)
        }
        symbol("xmark", 690, 20, 14)
        if exploring {
            for (j,name) in ["NORTH & EAST","DOCKLANDS & SOUTH","WEST & THE RIVER"].enumerated() {
                label(name, 23+232*CGFloat(j),59,11,amber,.semibold)
            }
            for (i,group) in boroughs.enumerated() {
                let rect = groupBox(i)
                let start = firstStreet(i)
                let active = app.streetIndex.map { $0>=start && $0<start+group.views.count && app.streetName != nil } ?? false
                let over = hover == sites.count+i
                card(rect, radius: 7, color: active ? amber : .white.withAlphaComponent(over ? 0.19 : 0.055))
                label(group.name,rect.minX+10,rect.minY+6.8,12,active ? ink : .white,.semibold)
                label(String(group.views.count),rect.maxX-24,rect.minY+7.6,11,active ? ink : amber,.regular,mono:true)
            }
            label("Choose a place, then use Tab or Shift Tab to step through the views.",22,399,11,.white,.medium)
            label("⌥ M    Boroughs",601,399,11,amber,.medium)
            return
        }
        let clip = NSBezierPath(
            roundedRect: NSRect(x: 14, y: 53, width: 699, height: 346), xRadius: 12, yRadius: 12)
        NSColor(white: 1, alpha: 0.035).setFill()
        clip.fill()
        NSGraphicsContext.saveGraphicsState()
        clip.addClip()
        (wide ? atlas.districts! : atlas!).base.draw(in: NSRect(x: 0, y: 0, width: 727, height: 426), from: .zero,
                        operation: .sourceOver, fraction: 1, respectFlipped: false, hints: nil)
        let eye = app.pilot.camera.eye
        let here = mapPoint(XY(eye.x, eye.y),wide: wide)
        let heading = CGFloat(app.pilot.camera.yaw)
        let cone = NSBezierPath()
        cone.move(to: here)
        for i in -6...6 {
            let a = heading + CGFloat(i) * 0.085
            cone.line(to: NSPoint(x: here.x + sin(a) * 70, y: here.y - cos(a) * 70))
        }
        cone.close()
        amber.withAlphaComponent(0.2).setFill()
        cone.fill()
        NSGraphicsContext.restoreGraphicsState()
        for i in pinRange {
            let r = pinLabel(i)
            let p = mapPoint(pointLocations[i],wide: wide)
            let current = app.pilot.anchor == i || hover == i
            let color: NSColor = current ? amber : .white
            let line = NSBezierPath()
            line.move(to: p)
            line.line(to: NSPoint(x: r.midX, y: r.midY))
            color.setStroke()
            color.setFill()
            line.lineWidth = 1
            line.stroke()
            NSBezierPath(ovalIn: NSRect(x: p.x - 3, y: p.y - 3, width: 6, height: 6)).fill()
        }
        // Keep all leaders behind the labels, including on the tightly spaced Bank pins.
        for i in pinRange {
            let r = pinLabel(i)
            let current = app.pilot.anchor == i || hover == i
            card(r, radius: 7, color: current ? amber : ink.withAlphaComponent(0.96))
            let key = wide ? "⌥"+String((i-originalPinCount+1)%10) : shortcut[i]
            label(key, r.minX + 8, r.minY + 5, 11, current ? ink : amber, .semibold, mono: true)
            label(sites[i].name, r.minX + (wide ? 31 : 23), r.minY + 4.5, 11.5, current ? ink : .white, .medium)
        }
        let pin = NSPoint(x: min(704, max(23, here.x)), y: min(394, max(59, here.y)))
        let marker = NSBezierPath()
        for (i, a) in [0.0, 2.44, -2.44].enumerated() {
            let pt = NSPoint(x: pin.x + sin(heading + a) * 8, y: pin.y - cos(heading + a) * 8)
            if i == 0 { marker.move(to: pt) } else { marker.line(to: pt) }
        }
        marker.close()
        amber.setFill()
        marker.fill()
        ink.setStroke()
        marker.stroke()
        if wide { label("⌥ 1–0 to fly     ·     Tab for street views", 455,405,10,amber,.medium) }
        label("© OpenStreetMap contributors   ·   ODbL", 19, 405, 10, NSColor(white: 0.75, alpha: 1), .regular)
    }
    override func draw(_ dirtyRect: NSRect) {
        guard !hiddenAll, app != nil, app.pilot.touring == nil else { return }
        let H = bounds.height
        if mapping { drawMap() }
        let labels = ["Map   M", ["Sunset", "Daylight", "Dusk", "Night"][Int(app.r.light)], "", "", "Tour"]
        let icons = [
            "map", ["sun.horizon", "sun.max", "sunset", "moon.stars"][Int(app.r.light)], "camera", "questionmark",
            "play.fill",
        ]
        for (i, r) in buttons.enumerated() {
            card(
                r, radius: 14, color: ink.withAlphaComponent((i == 0 && mapping) || (i == 3 && help) ? 0.96 : 0.8)
            )
            symbol(icons[i], r.minX + 14, r.minY + 13)
            label(labels[i], r.minX + 39, r.minY + 13, 12.5, .white, .semibold)
        }
        if help {
            card(NSRect(x: 24, y: H - 208, width: 345, height: 184), radius: 16)
            label("Flight controls", 40, H - 194, 16, .white, .semibold)
            symbol("xmark", 337, H - 192, 13)
            let rows = [
                ("Drag    ↑ ↓ ← →", "Look around"), ("W S     A D", "Fly forward, back or sideways"),
                ("Q E     Scroll", "Lower, rise or zoom"), ("Shift   Option", "Fast or precise flight"),
                ("Tab   Shift Tab", "Next or previous street"),
                ("1–0  CBNO TJKU IV", "Fly to a view"), ("R Space G H L", "Tour, stop, mesh, hide, light"),
            ]
            for (i, row) in rows.enumerated() {
                let y = H - 167 + CGFloat(i) * 19
                label(row.0, 40, y, 12, amber, .medium, mono: true)
                label(row.1, 182, y, 12.5, .white, .regular)
            }
        } else {
            let name = app.pilot.anchor.map { sites[$0].name } ?? app.streetName ?? "Free flight"
            let width = Self.locationWidth(name)
            card(
                NSRect(x: 23, y: H - 66, width: width, height: 42), radius: 14, color: ink.withAlphaComponent(0.79))
            label(name, 39, H - 53, 13, .white, .semibold)
            label(
                String(format: "%3d m", Int(app.pilot.camera.eye.z)), 23 + width - 60, H - 53, 12, amber, .medium, mono: true)
        }
        if !mapping && (metrics || !message.isEmpty) {
            let info =
                message.isEmpty ? "\(fps) fps   ·   \(Int(app.stage.layer3D.drawableSize.width)) px" : message
            let w = CGFloat(info.count) * 7.8 + 32
            card(NSRect(x: (bounds.width - w) / 2, y: 34, width: w, height: 33))
            label(info, (bounds.width - w) / 2 + 16, 43, 12, amber, .medium, mono: true)
        }
    }
}
