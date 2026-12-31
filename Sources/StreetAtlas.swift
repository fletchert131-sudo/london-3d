import AppKit

// Distances use the city grid in metres. Screen coordinates are flipped once.
struct MapViewport: Equatable {
  var focus = CGPoint(x: -840, y: -80)
  var scale: CGFloat = 0.064
  var frame = CGRect.zero

  func screen(_ p: CGPoint) -> CGPoint {
    CGPoint(x: frame.midX + (p.x - focus.x) * scale, y: frame.midY - (p.y - focus.y) * scale)
  }
  func ground(_ p: CGPoint) -> CGPoint {
    CGPoint(x: focus.x + (p.x - frame.midX) / scale, y: focus.y - (p.y - frame.midY) / scale)
  }
  var fit: CGFloat { min(frame.width / 23400, frame.height / 21700) }
  mutating func zoom(_ factor: CGFloat, at p: CGPoint) {
    let anchor = ground(p)
    scale = min(1.95, max(fit, scale * factor))
    let shifted = ground(p)
    focus.x += anchor.x - shifted.x
    focus.y += anchor.y - shifted.y
    constrain()
  }
  mutating func pan(_ delta: CGPoint) {
    focus.x -= delta.x / scale
    focus.y += delta.y / scale
    constrain()
  }
  mutating func constrain() {
    focus.x = min(10340, max(-11980, focus.x))
    focus.y = min(10440, max(-9970, focus.y))
  }
}

func paint(_ rgb: Int, _ a: CGFloat = 1) -> NSColor {
  NSColor(
    srgbRed: CGFloat(rgb >> 16 & 255) / 255, green: CGFloat(rgb >> 8 & 255) / 255,
    blue: CGFloat(rgb & 255) / 255, alpha: a)
}
private struct MapWord: Decodable {
  let layer: Int, p: CGPoint, angle: CGFloat, length: CGFloat, name: String
  init(from decoder: Decoder) throws {
    var row = try decoder.unkeyedContainer()
    layer = try row.decode(Int.self)
    p = CGPoint(x: try row.decode(CGFloat.self), y: try row.decode(CGFloat.self))
    angle = try row.decode(CGFloat.self)
    length = try row.decode(CGFloat.self)
    name = try row.decode(String.self)
  }
}

final class StreetAtlas {
  private struct PathRef {
    let bounds: CGRect, pos: Int, count: Int
  }
  private var levels = Array(repeating: [Int: [PathRef]](), count: 12)
  private var data: Data
  private var paper = [NSImage]()
  private var job: DispatchWorkItem?
  private var latest: MapViewport?
  private let queue = DispatchQueue(label: "london.streetmap", qos: .userInitiated)
  private var words = [MapWord]()
  private let tile: CGFloat = 650
  private static let maxSpan: CGFloat = 1300
  private let minScale: [CGFloat] = [
    0, 0, 0.041, 0.086, 0.169, 0.055, 0.032, 0.133, 0.049, 0, 0, 0,
  ]
  private var cached: (MapViewport, [CGPoint], NSImage)?
  private var latestMarks: [CGPoint] = []
  static let deep = paint(0x101e28), light = paint(0xf9f1db), gold = paint(0xffcb78)
  private static let ground = paint(0x25333e)

  init(url: URL, baking: Bool = false) throws {
    let input = try Data(contentsOf: url, options: .mappedIfSafe)
    data = input
    if !baking {
      for i in 0..<3 {
        guard
          let image = NSImage(
            contentsOf: url.deletingLastPathComponent().appendingPathComponent("london-\(i).png"))
        else { throw CocoaError(.fileReadCorruptFile) }
        paper.append(image)
      }
    }
    guard input.prefix(4) == Data("LMA1".utf8) else { throw CocoaError(.fileReadCorruptFile) }
    var cursor = 4
    try data.withUnsafeBytes { (b: UnsafeRawBufferPointer) in
      func short(_ i: Int) -> Int16 { b.loadUnaligned(fromByteOffset: i, as: Int16.self) }
      for k in levels.indices {
        guard cursor + 8 <= b.count else { throw CocoaError(.fileReadCorruptFile) }
        let n = Int(b.loadUnaligned(fromByteOffset: cursor, as: UInt32.self))
        let end = cursor + 8 + Int(b.loadUnaligned(fromByteOffset: cursor + 4, as: UInt32.self))
        cursor += 8
        for _ in 0..<n {
          guard cursor + 10 <= b.count else { throw CocoaError(.fileReadCorruptFile) }
          let x = CGFloat(short(cursor)) / 2
          let y = CGFloat(short(cursor + 2)) / 2
          let w = CGFloat(short(cursor + 4)) / 2 - x
          let h = CGFloat(short(cursor + 6)) / 2 - y
          let count = Int(UInt16(bitPattern: short(cursor + 8)))
          cursor += 10
          guard w >= 0, h >= 0, count > 1, cursor + count * 4 <= b.count else {
            throw CocoaError(.fileReadCorruptFile)
          }
          let key =
            max(w, h) > Self.maxSpan ? Int.max : Int(floor(y / tile)) * 100 + Int(floor(x / tile))
          levels[k][key, default: []].append(
            PathRef(
              bounds: CGRect(x: x, y: y, width: max(0.1, w), height: max(0.1, h)), pos: cursor,
              count: count))
          cursor += count * 4
        }
        guard cursor == end else { throw CocoaError(.fileReadCorruptFile) }
      }
    }
    words = try JSONDecoder().decode([MapWord].self, from: input.suffix(from: cursor))
  }

  func linework(_ v: MapViewport) {
    let a = v.ground(CGPoint(x: v.frame.minX - 20, y: v.frame.maxY + 20))
    let b = v.ground(CGPoint(x: v.frame.maxX + 20, y: v.frame.minY - 20))
    let view = CGRect(x: a.x, y: a.y, width: b.x - a.x, height: b.y - a.y)
    let s = v.scale
    let ctx = NSGraphicsContext.current!.cgContext
    Self.ground.setFill()
    ctx.fill(v.frame)
    ctx.setLineJoin(.round)
    ctx.setLineCap(.round)
    var paths = levels.map { _ in [CGMutablePath]() }
    var keys = [Int.max]
    for y in Int(floor((a.y - Self.maxSpan) / tile))...Int(floor(b.y / tile)) {
      for x in Int(floor((a.x - Self.maxSpan) / tile))...Int(floor(b.x / tile)) {
        keys.append(y * 100 + x)
      }
    }
    let dx = v.frame.midX - v.focus.x * s
    let dy = v.frame.midY + v.focus.y * s
    data.withUnsafeBytes { (bytes: UnsafeRawBufferPointer) in
      var points = [CGPoint]()
      for i in levels.indices where s >= minScale[i] {
        var path = CGMutablePath()
        var pointsInPath = 0
        for key in keys {
          guard let elements = levels[i][key] else { continue }
          for item in elements where item.bounds.intersects(view) {
            if i <= 5 && max(item.bounds.width, item.bounds.height) * s < (i == 0 ? 2.0 : 0.55) {
              continue
            }
            if pointsInPath >= 384 {
              paths[i].append(path)
              path = CGMutablePath()
              pointsInPath = 0
            }
            pointsInPath += item.count
            points.removeAll(keepingCapacity: true)
            for j in stride(from: item.pos, to: item.pos + 4 * item.count, by: 4) {
              let x = CGFloat(bytes.loadUnaligned(fromByteOffset: j, as: Int16.self))
              let y = CGFloat(bytes.loadUnaligned(fromByteOffset: j + 2, as: Int16.self))
              points.append(CGPoint(x: dx + x * s * 0.5, y: dy - y * s * 0.5))
            }
            path.move(to: points[0])
            for p in points.dropFirst() { path.addLine(to: p) }
            if i <= 5 { path.closeSubpath() }
          }
        }
        if pointsInPath > 0 { paths[i].append(path) }
      }
    }
    func fill(_ i: Int, _ c: Int) {
      paint(c).setFill()
      for p in paths[i] {
        ctx.addPath(p)
        ctx.fillPath()
      }
    }
    func stroke(_ i: Int, _ c: Int, _ width: CGFloat) {
      paint(c).setStroke()
      ctx.setLineWidth(width)
      for p in paths[i] {
        ctx.addPath(p)
        ctx.strokePath()
      }
    }
    fill(0, 0x325d4d)
    stroke(0, 0x426b57, 0.55)
    fill(1, 0x266584)
    stroke(1, 0x4890a2, 0.8)
    for i in 2...4 where s >= minScale[i] { fill(i, i == 2 ? 0x465262 : 0x394958) }
    fill(5, 0x69787e)
    if s >= minScale[6] {
      stroke(6, 0x152a38, max(1.4, 4 * s))
      ctx.setLineDash(phase: 0, lengths: [2.7, 2.3])
      stroke(6, 0x728494, max(0.65, 1.15 * s))
      ctx.setLineDash(phase: 0, lengths: [])
    }
    let road = [0x647378, 0x7b8b91, 0xa7afb0, 0xd7cfac, 0xf3cc87]
    let widths = [
      max(0.58, 1.8 * s), max(0.67, 4.1 * s), max(0.91, 5.8 * s), max(1.22, 7 * s),
      max(1.55, 8.3 * s),
    ]
    for i in 8...11 where s >= minScale[i] {
      stroke(i, 0x142633, widths[i - 7] + (i < 9 ? 0.45 : 1.1))
    }
    for i in 7...11 where s >= minScale[i] { stroke(i, road[i - 7], widths[i - 7]) }
  }

  private static let neighbourhoods: [(String, CGFloat, CGFloat)] = [
    ("WESTMINSTER", -2875, -915), ("THE CITY", 65, 605), ("SOUTHWARK", -295, -1185),
    ("SOHO", -3210, 530), ("MARYLEBONE", -4750, 1690), ("KENSINGTON", -7290, -845),
    ("HACKNEY", 2090, 3950), ("CANARY WHARF", 4560, -740), ("BATTERSEA", -5320, -3780),
    ("CHELSEA", -5850, -2090), ("BRIXTON", -2260, -5310), ("GREENWICH", 5240, -3260),
    ("KILBURN", -8070, 3500), ("ISLINGTON", -1320, 3250), ("CAMDEN TOWN", -3980, 3320),
    ("PADDINGTON", -6320, 680), ("HAMMERSMITH", -9800, -1910), ("BERMONDSEY", 1760, -1370),
    ("BETHNAL GREEN", 2020, 1670), ("SHOREDITCH", 355, 1630), ("WIMBLEDON", -8680, -8880),
    ("FULHAM", -7910, -3940), ("CLAPHAM", -3700, -5270), ("PUTNEY", -8830, -5240),
    ("BARNES", -11000, -3880), ("LIMEHOUSE", 3210, 330), ("STRATFORD", 5650, 3650),
    ("WATERLOO", -1940, -770), ("VAUXHALL", -2620, -2620), ("NINE ELMS", -3580, -3110),
    ("PECKHAM", 1070, -4130), ("DULWICH", 365, -6780), ("WANDSWORTH", -7260, -5980),
    ("HERNE HILL", -1340, -6270), ("CAMBERWELL", -300, -4050), ("OVAL", -2005, -3100),
    ("LAMBETH", -2200, -1680), ("ST JOHN’S WOOD", -5960, 2690), ("VICTORIA", -4080, -1500),
    ("MAYFAIR", -4250, 115), ("HOLBORN", -1900, 840), ("BLOOMSBURY", -2750, 1390),
    ("FINSBURY PARK", -1460, 6140), ("HAMPSTEAD", -5620, 5200), ("HOLLOWAY", -2280, 5070),
    ("STOKE NEWINGTON", 700, 5900), ("WHITECHAPEL", 1730, 920), ("POPLAR", 4630, 160),
    ("ROTHERHITHE", 2750, -1240), ("MILLWALL", 4250, -2180), ("MAIDA VALE", -6900, 2260),
    ("WEST NORWOOD", -1270, -8470), ("STREATHAM", -3330, -8960), ("TOOTING", -5620, -8650),
    ("EAST DULWICH", 1170, -5780), ("BALHAM", -4430, -7370), ("EAST HAM", 9860, 2600),
    ("DALSTON", 660, 4000), ("HOMERTON", 3080, 4130), ("LEYTON", 5050, 5760),
  ]

  private func lettering(_ v: MapViewport, avoiding markers: [CGPoint] = []) {
    var occupied = [CGRect]()
    var last = [String: CGPoint]()
    let allowed = v.frame.insetBy(dx: 5, dy: 5)
    func set(
      _ name: String, _ p: CGPoint, _ size: CGFloat, _ rgb: Int, _ weight: NSFont.Weight,
      _ available: CGFloat, _ angle: CGFloat = 0, _ spaced: Bool = false
    ) {
      guard allowed.contains(p) else { return }
      if let prev = last[name], hypot(p.x - prev.x, p.y - prev.y) < 320 { return }
      let font = NSFont.systemFont(ofSize: size, weight: weight)
      var attr: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: paint(rgb)]
      if spaced { attr[.kern] = 1.25 }
      let text = name as NSString
      let sz = text.size(withAttributes: attr)
      if sz.width > available { return }
      let rect = CGRect(x: -sz.width / 2, y: -sz.height / 2, width: sz.width, height: sz.height)
      let box = rect.applying(CGAffineTransform(rotationAngle: angle)).offsetBy(dx: p.x, dy: p.y)
      if !allowed.contains(box) || occupied.contains(where: { $0.intersects(box) }) { return }
      let padding = box.insetBy(dx: -6, dy: -6)
      if markers.contains(where: { padding.contains($0) }) {
        if spaced {
          for sign in [-1.0, 1.0, -2.0, 2.0] {
            let candidate = CGPoint(x: p.x, y: p.y + sign * 18)
            let before = occupied.count
            if allowed.contains(candidate)
              && !markers.contains(where: { padding.offsetBy(dx: 0, dy: 18 * sign).contains($0) })
            {
              set(name, candidate, size, rgb, weight, available, angle, true)
              if occupied.count != before { break }
            }
          }
        }
        return
      }
      occupied.append(box.insetBy(dx: spaced ? -17 : -6, dy: spaced ? -10 : -5))
      last[name] = p
      let ctx = NSGraphicsContext.current!.cgContext
      ctx.saveGState()
      ctx.translateBy(x: p.x, y: p.y)
      ctx.rotate(by: angle)
      attr[.strokeWidth] = 28
      attr[.strokeColor] = paint(0x14242b, 0.86)
      text.draw(at: rect.origin, withAttributes: attr)
      attr.removeValue(forKey: .strokeWidth)
      text.draw(at: rect.origin, withAttributes: attr)
      ctx.restoreGState()
    }
    if v.scale < 0.5 {
      for (label, x, y) in Self.neighbourhoods {
        set(
          label, v.screen(CGPoint(x: x, y: y)), v.scale < 0.04 ? 10 : 11.5, 0xf7f4e7, .semibold,
          215, 0, true)
      }
    }
    for w in words {
      let p = v.screen(w.p)
      guard allowed.contains(p) else { continue }
      if w.layer == 0 {
        if w.length * v.scale > 27 {
          set(w.name, p, 11, 0xc0e6ba, .medium, w.length * v.scale * 1.5)
        }
      } else if v.scale > 0.045 && (v.scale > 0.14 || w.layer >= 10) {
        let top = w.layer >= 10
        set(
          w.name, p, top ? 11 : 10, top ? 0xffdea4 : 0xdde3e7, .medium, w.length * v.scale * 0.93,
          w.angle * .pi / 180)
      }
    }
  }
  func finishedDrawing(_ view: MapViewport) -> Bool {
    cached?.0 == view && cached?.1 == latestMarks
  }
  func draw(_ input: MapViewport, in owner: NSView, avoiding markers: [CGPoint]) {
    let v = input
    let ctx = NSGraphicsContext.current!.cgContext
    ctx.saveGState()
    ctx.clip(to: v.frame)
    defer { ctx.restoreGState() }
    if latest != v || latestMarks != markers {
      job?.cancel()
      job = nil
      latest = v
      latestMarks = markers
    }
    if let (old, marks, image) = cached, old == v && marks == markers {
      image.draw(
        in: v.frame, from: .zero, operation: .copy, fraction: 1, respectFlipped: true, hints: nil)
      return
    }
    let origin = v.screen(CGPoint(x: -12340, y: 11120))
    let size = CGSize(width: 23040 * v.scale, height: 21760 * v.scale)
    let index = v.scale < 0.051 ? 0 : (v.scale < 0.1 ? 1 : 2)
    Self.ground.setFill()
    v.frame.fill()
    paper[index].draw(
      in: CGRect(origin: origin, size: size), from: .zero, operation: .copy, fraction: 1,
      respectFlipped: true, hints: [.interpolation: NSImageInterpolation.high])
    lettering(v, avoiding: markers)
    if v.scale <= 0.17 { return }
    if v.scale > 0.17, let (last, _, pic) = cached, last.scale == v.scale {
      let top = v.screen(last.ground(last.frame.origin))
      pic.draw(
        in: CGRect(origin: top, size: last.frame.size), from: .zero, operation: .copy, fraction: 1,
        respectFlipped: true, hints: nil)
    }
    if job != nil && job?.isCancelled == false { return }
    let localMarkers = markers.map { CGPoint(x: $0.x - v.frame.minX, y: $0.y - v.frame.minY) }
    let item = DispatchWorkItem { [weak self, weak owner] in
      guard let self else { return }
      let image = self.image(v, avoiding: localMarkers)
      DispatchQueue.main.async { [weak self, weak owner] in
        guard let self, self.latest == v, self.latestMarks == markers else { return }
        self.job = nil
        self.cached = (v, markers, image)
        owner?.needsDisplay = true
      }
    }
    job = item
    queue.asyncAfter(deadline: .now() + 0.060, execute: item)
  }

  func image(_ input: MapViewport, avoiding markers: [CGPoint] = []) -> NSImage {
    var v = input
    v.frame.origin = .zero
    let s = v.frame.size
    let bitmap = NSBitmapImageRep(
      bitmapDataPlanes: nil, pixelsWide: Int(s.width * 2), pixelsHigh: Int(s.height * 2),
      bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
      colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 32)!
    bitmap.size = s
    NSGraphicsContext.saveGraphicsState()
    let context = NSGraphicsContext(bitmapImageRep: bitmap)!
    context.cgContext.translateBy(x: 0, y: s.height)
    context.cgContext.scaleBy(x: 1, y: -1)
    NSGraphicsContext.current = NSGraphicsContext(cgContext: context.cgContext, flipped: true)
    linework(v)
    lettering(v, avoiding: markers)
    NSGraphicsContext.restoreGraphicsState()
    let image = NSImage(size: s)
    image.addRepresentation(bitmap)
    return image
  }
}

// Names live on the same metre grid as the drawing. An offline result may be
// a camera, a place, or one of several streets with the same London name.
struct MapMatch {
  let name: String, kind: String, point: CGPoint, pin: Int?
  let plainName: String, term: String
  init(_ name: String, _ kind: String, _ point: CGPoint, _ pin: Int? = nil, aka: String = "") {
    self.name = name
    self.kind = kind
    self.point = point
    self.pin = pin
    plainName = Self.plain(name)
    term = plainName + (aka.isEmpty ? "" : " " + Self.plain(aka))
  }
  static func plain(_ input: String) -> String {
    input.folding(options: [.diacriticInsensitive, .caseInsensitive], locale: Locale(identifier: "en_GB"))
      .filter { !$0.isPunctuation || $0 == "-" }
      .split(whereSeparator: { $0.isWhitespace || $0 == "-" }).joined(separator: " ")
  }
}
extension StreetAtlas {
  func placeIndex() -> [MapMatch] {
    var index = Self.neighbourhoods.map {
      MapMatch($0.0.capitalized, "Area", CGPoint(x: $0.1, y: $0.2))
    }
    for word in words where word.length > 0 {
      index.append(MapMatch(word.name, word.layer == 0 ? "Park" : "Street", word.p))
    }
    return index
  }
}
