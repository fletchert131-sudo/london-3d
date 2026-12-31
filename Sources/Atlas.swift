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
  (title as NSString).draw(
    at: NSPoint(x: x, y: y), withAttributes: [.font: font, .foregroundColor: color])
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
    let icon = NSImage(systemSymbolName: name, accessibilityDescription: nil)?
      .withSymbolConfiguration(
        NSImage.SymbolConfiguration(pointSize: size, weight: .semibold).applying(
          .init(paletteColors: [.white])))
  else { return }
  icon.draw(
    in: NSRect(x: x, y: y, width: size, height: size), from: .zero, operation: .sourceOver,
    fraction: 1,
    respectFlipped: true, hints: nil)
}

typealias Atlas = StreetAtlas
final class Overlay: NSView {
  weak var app: CityApp!
  var atlas: Atlas!
  var mapping = false, help = true, metrics = false, hiddenAll = false
  var message = ""
  var fps = 0
  var hover: Int? = nil
  var exploring = false
  var wide = false
  var atlasPage = 3
  var viewport = MapViewport()
  var mapDown: CGPoint?
  var mapStarted: CGPoint?
  var panned = false
  var mapCorner: NSPoint { mapRect.origin }
  var mapRect: NSRect {
    let pad: CGFloat = bounds.width > 960 ? 26 : 12
    return NSRect(x: pad, y: pad, width: bounds.width - pad * 2, height: bounds.height - 86 - pad)
  }
  var pageRegion: NSRect {
    let rect = mapRect
    let extra: CGFloat = atlasPage == 3 ? 0 : (atlasPage == 1 ? 203 : 334)
    return CGRect(
      x: rect.minX + 10 + extra, y: rect.minY + 54, width: max(8, rect.width - 20 - extra),
      height: max(12, rect.height - 86))
  }
  var pinRange: Range<Int> { wide ? originalPinCount..<sites.count : 0..<originalPinCount }
  func groupBox(_ i: Int) -> NSRect { rowLabel(i, count: boroughs.count) }
  func rowLabel(_ i: Int, count: Int) -> NSRect {
    let cols = count > 16 ? 2 : 1
    let half = (count + cols - 1) / cols
    let pitch = min(38.0, (pageRegion.height - 3) / CGFloat(half))
    let width = (pageRegion.minX - mapCorner.x - 18) / CGFloat(cols)
    return NSRect(
      x: 12 + width * CGFloat(i / half), y: 55 + pitch * CGFloat(i % half), width: width - 4,
      height: pitch - 2)
  }
  func pinLabel(_ n: Int) -> NSRect { rowLabel(n - pinRange.lowerBound, count: pinRange.count) }
  func pageButton(_ index: Int) -> NSRect {
    let w = min(123.0, (mapRect.width - 232) / 4)
    let col = index == 3 ? 0 : index + 1
    return NSRect(
      x: mapRect.midX - 2 * w + w * CGFloat(col), y: mapCorner.y + 10, width: w - 4, height: 32)
  }
  func navigationButton(_ i: Int) -> CGRect {
    CGRect(
      x: pageRegion.maxX - 46, y: pageRegion.minY + 14 + CGFloat(i) * 39, width: 32, height: 33)
  }
  func setPage(_ i: Int) {
    atlasPage = i
    wide = i == 1
    exploring = i == 2
    hover = nil
    viewport.frame = pageRegion
    if i == 3 {
      let e = app.pilot.camera.eye
      viewport.focus = CGPoint(x: CGFloat(e.x), y: CGFloat(e.y))
      viewport.scale = e.z < 30 ? 0.39 : max(0.058, min(0.115, pageRegion.width / 11800))
    } else if i == 2 {
      viewport.focus = CGPoint(x: -820, y: 240)
      viewport.scale = viewport.fit
    } else {
      let coords = pinRange.map { pointLocations[$0] }
      let left = CGFloat(coords.map { $0.x }.min()!)
      let right = CGFloat(coords.map { $0.x }.max()!)
      let bottom = CGFloat(coords.map { $0.y }.min()!)
      let top = CGFloat(coords.map { $0.y }.max()!)
      viewport.scale = max(
        0.01,
        min((pageRegion.width - 104) / (right - left), (pageRegion.height - 65) / (top - bottom)))
      viewport.focus = CGPoint(
        x: (left + right) * 0.5 + 14 / viewport.scale, y: (bottom + top) * 0.5)
    }
    needsDisplay = true
  }
  func choosePage(at point: NSPoint) -> Bool {
    for i in 0...3 where pageButton(i).contains(point) {
      setPage(i)
      return true
    }
    return false
  }
  func marker(_ id: Int) -> NSPoint {
    let xy: XY
    if id < sites.count {
      xy = pointLocations[id]
    } else if id < sites.count + boroughs.count {
      xy = boroughs[id - sites.count].views[0].subject
    } else {
      let pos = streets[id - sites.count - boroughs.count].view.eye
      xy = XY(pos.x, pos.y)
    }
    return viewport.screen(CGPoint(x: CGFloat(xy.x), y: CGFloat(xy.y)))
  }
  func markerTitle(_ i: Int) -> String {
    if i < sites.count { return sites[i].name }
    if i < sites.count + boroughs.count { return boroughs[i - sites.count].name }
    return streets[i - sites.count - boroughs.count].name
  }
  func pinIDs() -> Range<Int> {
    if atlasPage == 2 { return sites.count..<sites.count + boroughs.count }
    if atlasPage != 3 { return pinRange }
    return 0..<(sites.count + boroughs.count + (viewport.scale >= 0.35 ? streets.count : 0))
  }
  func pinAt(_ loc: NSPoint) -> Int? {
    if atlasPage != 3 {
      let p = NSPoint(x: loc.x - mapCorner.x, y: loc.y - mapCorner.y)
      if exploring {
        if let group = boroughs.indices.first(where: { groupBox($0).contains(p) }) {
          return sites.count + group
        }
      } else if let n = pinRange.first(where: { pinLabel($0).contains(p) }) {
        return n
      }
    }
    guard pageRegion.contains(loc), !(0..<4).contains(where: { navigationButton($0).contains(loc) })
    else { return nil }
    var best: Int?
    var distance: CGFloat = 11
    for i in pinIDs() {
      let p = marker(i)
      guard pageRegion.contains(p) else { continue }
      let gap = hypot(p.x - loc.x, p.y - loc.y)
      if gap < distance {
        best = i
        distance = gap
      }
    }
    return best
  }
  func startMap(_ p: CGPoint) -> Bool {
    guard mapping && !hiddenAll && pageRegion.contains(p) else { return false }
    if let key = (0..<4).first(where: { navigationButton($0).contains(p) }) {
      switch key {
      case 0, 1:
        viewport.zoom(key == 0 ? 1.7 : 1 / 1.7, at: CGPoint(x: pageRegion.midX, y: pageRegion.midY))
      case 2:
        viewport.focus = CGPoint(x: -820, y: 240)
        viewport.scale = viewport.fit
      default:
        let pos = app.pilot.camera.eye
        viewport.focus = CGPoint(x: CGFloat(pos.x), y: CGFloat(pos.y))
        viewport.scale = max(0.20, viewport.scale)
      }
      hover = nil
      needsDisplay = true
      return true
    }
    mapDown = p
    mapStarted = p
    panned = false
    return true
  }
  func dragMap(_ p: CGPoint) {
    guard let prev = mapDown, let from = mapStarted else { return }
    if !panned && hypot(p.x - from.x, p.y - from.y) < 3 { return }
    panned = true
    hover = nil
    viewport.pan(CGPoint(x: p.x - prev.x, y: p.y - prev.y))
    mapDown = p
    needsDisplay = true
  }
  func endMap(_ p: CGPoint) {
    defer {
      mapDown = nil
      mapStarted = nil
      panned = false
    }
    guard mapping, mapDown != nil, !panned, pageRegion.contains(p) else { return }
    _ = app.click(p)
  }
  func zoomMap(_ factor: CGFloat, at p: CGPoint) {
    guard pageRegion.contains(p) else { return }
    viewport.zoom(factor, at: p)
    hover = nil
    needsDisplay = true
  }
  let pointLocations = [
    XY(-139, -610), XY(87, 485), XY(-255, -729), XY(153, 430), XY(290, 503), XY(-231, -208),
    XY(634, -493),
    XY(386, -344), XY(220, -377), XY(66, 144), XY(-197, 597), XY(-269, 394), XY(-340, 353),
    XY(-427, 381),
    XY(-388, 420), XY(-589, 433), XY(-629, 438), XY(-959, 426), XY(-1212, 451), XY(-1575, 483),
    XY(-1983, 407), XY(-2301, 191), XY(-2522, 68), XY(-3015, -244), XY(-2956, -574),
    XY(-2887, -809), XY(-3005, -1166), XY(-2782, -1029), XY(-2786, -1170), XY(-2442, -735),
    XY(-3770, 1279),
    XY(-3975, -956), XY(-3474, 17), XY(-2947, 1057), XY(-5165, 360), XY(-4604, -825),
    XY(-5491, -1155), XY(-6449, -994), XY(-6380, -1558), XY(-1029, -226), XY(585, -208),
  ]
  let shortcut = [
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "C", "B", "N", "O", "T", "J", "K", "U", "I",
    "V", "Y", "X", "Z", "-", "=", "[", "]", ";", ",", ".", "'",
  ]
  var buttons: [NSRect] {
    [102, 104, 44, 44, 88].enumerated().map { index, width in
      NSRect(
        x: bounds.width - [338, 229, 118, 67, 433][index], y: bounds.height - 66,
        width: CGFloat(width),
        height: 42)
    }
  }
  override var isFlipped: Bool { true }
  override var isOpaque: Bool { false }
  override func hitTest(_ point: NSPoint) -> NSView? { nil }
  static func locationWidth(_ name: String) -> CGFloat {
    let font = NSFont.systemFont(ofSize: 13, weight: .semibold)
    let title = (name as NSString).size(withAttributes: [.font: font])
    // Left margin, measured title, space, a three-digit altitude and right margin.
    return max(232, 16 + ceil(title.width) + 20 + 44 + 16)
  }
  func drawMap() {
    let page = mapRect
    viewport.frame = pageRegion
    card(page, radius: 18, color: StreetAtlas.deep.withAlphaComponent(0.985))
    let title =
      NSFont(name: "NewYork-Medium", size: 24) ?? NSFont.systemFont(ofSize: 22, weight: .semibold)
    ("London" as NSString).draw(
      at: CGPoint(x: page.minX + 18, y: page.minY + 10),
      withAttributes: [.font: title, .foregroundColor: StreetAtlas.light])
    for (i, name) in ["City", "Landmarks", "Boroughs", "Map"].enumerated() {
      let r = pageButton(i)
      let active = i == atlasPage
      card(r, radius: 10, color: active ? amber : NSColor.white.withAlphaComponent(0.055))
      let w = (name as NSString).size(withAttributes: [
        .font: NSFont.systemFont(ofSize: 13, weight: .semibold)
      ]).width
      label(name, r.midX - w / 2, r.midY - 8, 13, active ? ink : .white, .semibold)
    }
    symbol("xmark", page.maxX - 34, page.minY + 18, 15)
    if atlasPage != 3 {
      for i in pinIDs() {
        let r = (exploring ? groupBox(i - sites.count) : pinLabel(i)).offsetBy(
          dx: page.minX, dy: page.minY)
        let selected =
          hover == i || app.pilot.anchor == i
          || (exploring && app.streetName != nil
            && app.streetIndex.map {
              let start = firstStreet(i - sites.count)
              return $0 >= start && $0 < start + boroughs[i - sites.count].views.count
            } == true)
        let key =
          exploring
          ? String(boroughs[i - sites.count].views.count)
          : (wide ? "⌥" + String((i - originalPinCount + 1) % 10) : shortcut[i])
        let keySpace: CGFloat = wide ? 32 : 24
        let text = markerTitle(i) as NSString
        let font = NSFont.systemFont(ofSize: 11.4, weight: .medium)
        let width = text.size(withAttributes: [.font: font]).width
        let size = min(11.4, 11.4 * (r.width - keySpace - 5) / max(1, width))
        card(r, radius: 5, color: selected ? amber : .white.withAlphaComponent(0.04))
        label(key, r.minX + 6, r.midY - 6.5, 10, selected ? ink : amber, .medium, mono: true)
        label(
          text as String, r.minX + keySpace, r.midY - size * 0.58, size, selected ? ink : .white,
          .medium)
      }
    }
    let clip = NSBezierPath(roundedRect: pageRegion, xRadius: 12, yRadius: 12)
    NSGraphicsContext.saveGraphicsState()
    clip.addClip()
    let eye = app.pilot.camera.eye
    let me = viewport.screen(CGPoint(x: CGFloat(eye.x), y: CGFloat(eye.y)))
    atlas.draw(viewport, in: self, avoiding: pinIDs().map(marker) + [me])
    let angle = CGFloat(app.pilot.camera.yaw)
    let cone = NSBezierPath()
    cone.move(to: me)
    for i in -8...8 {
      let a = angle + CGFloat(i) * 0.071
      cone.line(to: CGPoint(x: me.x + sin(a) * 49, y: me.y - cos(a) * 49))
    }
    cone.close()
    NSColor.cyan.withAlphaComponent(0.20).setFill()
    cone.fill()
    // Draw the gold destinations above street cameras. At identical locations
    // the first destination also wins the pointer hit in pinAt.
    for i in pinIDs().reversed() {
      let pt = marker(i)
      if !pageRegion.contains(pt) { continue }
      let street = i >= sites.count + boroughs.count
      let lit = hover == i || app.pilot.anchor == i
      let r: CGFloat = lit ? 6.8 : street ? 2.9 : 4.4
      let dot = NSBezierPath(ovalIn: CGRect(x: pt.x - r, y: pt.y - r, width: 2 * r, height: 2 * r))
      (lit ? NSColor.white : street ? paint(0xbce5de) : amber).setFill()
      dot.fill()
      ink.setStroke()
      dot.lineWidth = street ? 1 : 1.6
      dot.stroke()
    }
    let arrow = NSBezierPath()
    for (i, d) in [0.0, 2.46, Double.pi, -2.46].enumerated() {
      let r: CGFloat = i == 2 ? 4.5 : 11
      let p = CGPoint(x: me.x + sin(angle + CGFloat(d)) * r, y: me.y - cos(angle + CGFloat(d)) * r)
      if i == 0 { arrow.move(to: p) } else { arrow.line(to: p) }
    }
    arrow.close()
    paint(0x60e5ff).setFill()
    arrow.fill()
    NSColor.white.setStroke()
    arrow.lineWidth = 1.6
    arrow.stroke()
    if let id = hover, pinIDs().contains(id), pageRegion.contains(marker(id)) {
      let dot = marker(id)
      let name = markerTitle(id)
      let w =
        ceil(
          (name as NSString).size(withAttributes: [
            .font: NSFont.systemFont(ofSize: 13, weight: .semibold)
          ]).width) + 20
      let r = CGRect(
        x: min(pageRegion.maxX - w - 55, max(pageRegion.minX + 8, dot.x - w * 0.5)),
        y: min(pageRegion.maxY - 36, max(pageRegion.minY + 6, dot.y - 39)), width: w, height: 29)
      card(r, radius: 9, color: amber)
      label(name, r.minX + 10, r.minY + 6, 13, ink, .semibold)
    }
    for (i, name) in ["plus", "minus", "arrow.up.left.and.arrow.down.right", "location.fill"]
      .enumerated()
    {
      let b = navigationButton(i)
      card(b, radius: 9)
      symbol(name, b.midX - 7, b.midY - 7, 14)
    }
    let metres: CGFloat =
      [5000, 2000, 1000, 500, 200, 100, 50, 20, 10].first { CGFloat($0) * viewport.scale < 118 }.map
    { CGFloat($0) } ?? 10
    let bar = CGRect(
      x: pageRegion.minX + 12, y: pageRegion.maxY - 36, width: metres * viewport.scale + 20,
      height: 26)
    card(bar, radius: 6)
    label(
      metres >= 1000 ? "\(Int(metres/1000)) km" : "\(Int(metres)) m", bar.minX + 9, bar.minY + 3,
      10, .white, .semibold)
    NSColor.white.setFill()
    CGRect(x: bar.minX + 10, y: bar.maxY - 8, width: bar.width - 20, height: 1.8).fill()
    NSGraphicsContext.restoreGraphicsState()
    let foot = page.maxY - 24
    label(
      "Drag to pan    ·    Scroll to zoom    ·    Select a pin or choose a viewpoint",
      page.minX + 16, foot, 11, amber)
    label(
      "© OpenStreetMap contributors   ·   ODbL", page.maxX - 227, foot, 10,
      NSColor(white: 0.78, alpha: 1))
  }
  override func draw(_ dirtyRect: NSRect) {
    guard !hiddenAll, app != nil, app.pilot.touring == nil else { return }
    let H = bounds.height
    if mapping { drawMap() }
    let labels = [
      "Map   M", ["Sunset", "Daylight", "Dusk", "Night"][Int(app.r.light)], "", "", "Tour",
    ]
    let icons = [
      "map", ["sun.horizon", "sun.max", "sunset", "moon.stars"][Int(app.r.light)], "camera",
      "questionmark",
      "play.fill",
    ]
    for (i, r) in buttons.enumerated() {
      card(
        r, radius: 14,
        color: ink.withAlphaComponent((i == 0 && mapping) || (i == 3 && help) ? 0.96 : 0.8)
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
        NSRect(x: 23, y: H - 66, width: width, height: 42), radius: 14,
        color: ink.withAlphaComponent(0.79))
      label(name, 39, H - 53, 13, .white, .semibold)
      label(
        String(format: "%3d m", Int(app.pilot.camera.eye.z)), 23 + width - 60, H - 53, 12, amber,
        .medium, mono: true)
    }
    if !mapping && (metrics || !message.isEmpty) {
      let info =
        message.isEmpty
        ? "\(fps) fps   ·   \(Int(app.stage.layer3D.drawableSize.width)) px" : message
      let w = CGFloat(info.count) * 7.8 + 32
      card(NSRect(x: (bounds.width - w) / 2, y: 34, width: w, height: 33))
      label(info, (bounds.width - w) / 2 + 16, 43, 12, amber, .medium, mono: true)
    }
  }
}
