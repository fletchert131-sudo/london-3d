import AppKit

@main struct Bake {
  static func main() throws {
    let folder = URL(fileURLWithPath: CommandLine.arguments[1])
    let atlas = try StreetAtlas(url: folder.appendingPathComponent("atlas.bin"), baking: true)
    for (k, s) in [0.035, 0.0775, 0.133].enumerated() {
      let size = CGSize(width: 23040 * s, height: 21760 * s)
      let v = MapViewport(
        focus: CGPoint(x: -820, y: 240), scale: s, frame: CGRect(origin: .zero, size: size))
      let rep = NSBitmapImageRep(
        bitmapDataPlanes: nil, pixelsWide: Int(size.width * 1.5),
        pixelsHigh: Int(size.height * 1.5), bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
        isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 32)!
      rep.size = size
      let ctx = NSGraphicsContext(bitmapImageRep: rep)!
      ctx.cgContext.translateBy(x: 0, y: size.height)
      ctx.cgContext.scaleBy(x: 1, y: -1)
      NSGraphicsContext.saveGraphicsState()
      NSGraphicsContext.current = NSGraphicsContext(cgContext: ctx.cgContext, flipped: true)
      atlas.linework(v)
      NSGraphicsContext.restoreGraphicsState()
      try rep.representation(using: .png, properties: [:])!.write(
        to: folder.appendingPathComponent("london-\(k).png"))
    }
  }
}
