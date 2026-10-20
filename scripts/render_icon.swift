// Original Project L Browser vector artwork, 2026.
// Renders files with Core Graphics; does not create or automate app windows.
import AppKit
import Foundation

guard (2...3).contains(CommandLine.arguments.count) else {
    fatalError("Usage: swift scripts/render_icon.swift <output-directory> [product.json]")
}
let destination = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
let space = CGColorSpaceCreateDeviceRGB()
func color(_ r: CGFloat, _ g: CGFloat, _ b: CGFloat, _ a: CGFloat = 1) -> CGColor {
    CGColor(colorSpace: space, components: [r, g, b, a])!
}
for size in [16, 24, 32, 64, 128, 256, 512, 1024] {
    let context = CGContext(data: nil, width: size, height: size,
        bitsPerComponent: 8, bytesPerRow: 0, space: space,
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    context.scaleBy(x: CGFloat(size) / 1024, y: CGFloat(size) / 1024)
    let tile = CGPath(roundedRect: CGRect(x: 88, y: 88, width: 848, height: 848),
                      cornerWidth: 190, cornerHeight: 190, transform: nil)
    context.saveGState()
    context.setShadow(offset: CGSize(width: 0, height: -14), blur: 26,
                      color: color(0.02, 0.03, 0.08, 0.28))
    context.addPath(tile)
    context.setFillColor(color(0.10, 0.12, 0.23))
    context.fillPath()
    context.restoreGState()
    context.saveGState()
    context.addPath(tile)
    context.clip()
    let background = CGGradient(colorsSpace: space,
        colors: [color(0.16, 0.19, 0.36), color(0.055, 0.07, 0.14)] as CFArray,
        locations: [0, 1])!
    context.drawLinearGradient(background, start: CGPoint(x: 220, y: 920),
        end: CGPoint(x: 800, y: 80), options: [])
    context.restoreGState()
    context.addPath(tile)
    context.setStrokeColor(color(0.63, 0.68, 1, 0.20))
    context.setLineWidth(3)
    context.strokePath()
    // A single strong L; open space and a small indigo horizon suggest a window.
    let monogram = CGMutablePath()
    monogram.move(to: CGPoint(x: 354, y: 716))
    monogram.addLine(to: CGPoint(x: 354, y: 344))
    monogram.addQuadCurve(to: CGPoint(x: 386, y: 312), control: CGPoint(x: 354, y: 312))
    monogram.addLine(to: CGPoint(x: 678, y: 312))
    context.addPath(monogram)
    context.setLineWidth(104)
    context.setLineCap(.round)
    context.setLineJoin(.round)
    context.setStrokeColor(color(0.91, 0.93, 1))
    context.strokePath()
    context.setFillColor(color(0.52, 0.57, 1))
    context.addPath(CGPath(roundedRect: CGRect(x: 576, y: 626, width: 134, height: 90),
        cornerWidth: 45, cornerHeight: 45, transform: nil))
    context.fillPath()
    let image = context.makeImage()!
    let bitmap = NSBitmapImageRep(cgImage: image)
    let png = bitmap.representation(using: .png, properties: [:])!
    try png.write(to: destination.appendingPathComponent("icon_\(size).png"))
}
print("Rendered original L monogram at 16–1024 pixels.")

if CommandLine.arguments.count == 3 {
    let product = try JSONSerialization.jsonObject(with: Data(contentsOf:
        URL(fileURLWithPath: CommandLine.arguments[2]))) as! [String: Any]
    let label = product["short_name"] as! String
    for scale in [1, 2] {
        for white in [false, true] {
            let font = NSFont.systemFont(ofSize: 18, weight: .semibold)
            let attributes: [NSAttributedString.Key: Any] = [.font: font,
                .foregroundColor: white ? NSColor.white : NSColor(calibratedRed: 0.18, green: 0.20, blue: 0.28, alpha: 1)]
            let width = Int(ceil((label as NSString).size(withAttributes: attributes).width)) + 27
            let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: width * scale,
                pixelsHigh: 22 * scale, bitsPerSample: 8, samplesPerPixel: 4,
                hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
                bytesPerRow: 0, bitsPerPixel: 0)!
            let graphics = NSGraphicsContext(bitmapImageRep: bitmap)!
            NSGraphicsContext.saveGraphicsState()
            NSGraphicsContext.current = graphics
            graphics.cgContext.scaleBy(x: CGFloat(scale), y: CGFloat(scale))
            let image = NSImage(contentsOf: destination.appendingPathComponent("icon_64.png"))!
            image.draw(in: NSRect(x: 0, y: 0, width: 22, height: 22))
            (label as NSString).draw(at: NSPoint(x: 27, y: 0), withAttributes: attributes)
            NSGraphicsContext.restoreGraphicsState()
            let suffix = white ? "_white" : ""
            try bitmap.representation(using: .png, properties: [:])!.write(to:
                destination.appendingPathComponent("wordmark_\(scale)\(suffix).png"))
        }
    }
    let mono = CGContext(data: nil, width: 22, height: 22, bitsPerComponent: 8,
        bytesPerRow: 0, space: space, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    mono.setStrokeColor(color(0, 0, 0))
    mono.setLineWidth(3)
    mono.setLineCap(.round)
    mono.move(to: CGPoint(x: 6, y: 18))
    mono.addLine(to: CGPoint(x: 6, y: 5))
    mono.addLine(to: CGPoint(x: 17, y: 5))
    mono.strokePath()
    try NSBitmapImageRep(cgImage: mono.makeImage()!).representation(using: .png, properties: [:])!
        .write(to: destination.appendingPathComponent("mono_22.png"))
}
