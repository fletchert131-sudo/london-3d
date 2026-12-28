import AppKit

let folder = URL(fileURLWithPath: CommandLine.arguments[1])
try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
for size in [16, 32, 128, 256, 512] {
    for scale in [1, 2] {
        let side = size * scale
        let bitmap = NSBitmapImageRep(
            bitmapDataPlanes: nil, pixelsWide: side, pixelsHigh: side, bitsPerSample: 8, samplesPerPixel: 4,
            hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
        let context = NSGraphicsContext(bitmapImageRep: bitmap)!
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = context
        context.cgContext.scaleBy(x: CGFloat(side) / 1024, y: CGFloat(side) / 1024)
        func rgb(_ r: CGFloat, _ g: CGFloat, _ b: CGFloat) -> NSColor {
            NSColor(srgbRed: r / 255, green: g / 255, blue: b / 255, alpha: 1)
        }
        let tile = NSBezierPath(
            roundedRect: NSRect(x: 72, y: 72, width: 880, height: 880), xRadius: 204, yRadius: 204)
        tile.addClip()
        NSGradient(colors: [rgb(9, 22, 44), rgb(43, 78, 105), rgb(240, 167, 102)])!.draw(in: tile, angle: 235)
        func facet(_ points: [(Int, Int)], _ a: NSColor, _ b: NSColor) {
            let polygon = NSBezierPath()
            for (i, pt) in points.enumerated() {
                let p = NSPoint(x: pt.0, y: pt.1)
                if i == 0 { polygon.move(to: p) } else { polygon.line(to: p) }
            }
            polygon.close()
            NSGradient(starting: a, ending: b)!.draw(in: polygon, angle: 80)
        }
        let blue = rgb(20, 44, 64)
        let silver = rgb(189, 218, 236)
        let light = rgb(255, 250, 218)
        let gold = rgb(255, 178, 72)
        for (x, h) in [(48, 235), (111, 319), (192, 296), (720, 242), (788, 380), (869, 349), (925, 212)] {
            facet([(x, 35), (x, h), (x + 76, h), (x + 76, 35)], rgb(10, 20, 28), rgb(42, 65, 83))
        }
        facet([(241, 40), (482, 882), (489, 37)], gold, light)
        facet([(270, 30), (477, 802), (408, 30)], rgb(96, 72, 64), light)
        facet([(494, 48), (505, 853), (615, 38)], blue, silver)
        facet([(613, 45), (533, 889), (764, 45)], rgb(30, 69, 105), rgb(243, 246, 255))
        facet([(708, 42), (580, 677), (780, 42)], rgb(10, 29, 49), silver)
        for y in stride(from: 160, to: 850, by: 47) {
            let H = (886 - y) / 4
            facet(
                [(501 - H, y), (518 + H, y), (518 + H, y + 4), (501 - H, y + 4)], blue.withAlphaComponent(0.45),
                blue.withAlphaComponent(0.45))
        }
        NSColor.white.withAlphaComponent(0.34).setStroke()
        tile.lineWidth = 6
        tile.stroke()
        NSGraphicsContext.restoreGraphicsState()
        let filename = "icon_\(size)x\(size)" + (scale == 2 ? "@2x" : "") + ".png"
        try bitmap.representation(using: .png, properties: [:])!.write(
            to: folder.appendingPathComponent(filename))
    }
}
