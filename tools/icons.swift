// Draws every app icon from the approved Flock. Run from otherworld/: swift tools/icons.swift
import AppKit
let svg = NSImage(contentsOfFile: "shared/flock.svg")!
func draw(_ px: Int, to path: String, mark: CGFloat, tile: Bool) {
    let r = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: px, pixelsHigh: px, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState(); NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: r); NSGraphicsContext.current!.imageInterpolation = .high
    let s = CGFloat(px), box = tile ? NSRect(x: s * 0.098, y: s * 0.098, width: s * 0.804, height: s * 0.804) : NSRect(x: 0, y: 0, width: s, height: s)
    NSColor.white.setFill(); tile ? NSBezierPath(roundedRect: box, xRadius: box.width * 0.2237, yRadius: box.width * 0.2237).fill() : box.fill()
    let m = box.width * mark; svg.draw(in: NSRect(x: box.midX - m / 2, y: box.midY - m / 2, width: m, height: m))
    NSGraphicsContext.restoreGraphicsState()
    var data = r.representation(using: .png, properties: [:])!
    if !tile { // stores want no transparency at all
        let c = CGContext(data: nil, width: px, height: px, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
        c.draw(r.cgImage!, in: CGRect(x: 0, y: 0, width: px, height: px)); data = NSBitmapImageRep(cgImage: c.makeImage()!).representation(using: .png, properties: [:])!
    }
    try! FileManager.default.createDirectory(atPath: (path as NSString).deletingLastPathComponent, withIntermediateDirectories: true); try! data.write(to: URL(filePath: path))
}
let set = "apple/Otherworld/Assets.xcassets/AppIcon.appiconset/"
draw(1024, to: set + "ios.png", mark: 0.6, tile: false)
var images = [#"{"idiom":"universal","platform":"ios","size":"1024x1024","filename":"ios.png"}"#]
for pt in [16, 32, 128, 256, 512] { for k in [1, 2] { draw(pt * k, to: set + "mac-\(pt)@\(k)x.png", mark: 0.64, tile: true); images.append(#"{"idiom":"mac","scale":"\#(k)x","size":"\#(pt)x\#(pt)","filename":"mac-\#(pt)@\#(k)x.png"}"#) } }
try! #"{"images":[\#(images.joined(separator: ","))],"info":{"author":"xcode","version":1}}"#.write(toFile: set + "Contents.json", atomically: true, encoding: .utf8)
try! #"{"info":{"author":"xcode","version":1}}"#.write(toFile: "apple/Otherworld/Assets.xcassets/Contents.json", atomically: true, encoding: .utf8)
for px in [192, 512] { draw(px, to: "web/public/icon-\(px).png", mark: 0.6, tile: false) }
draw(180, to: "web/public/apple-touch-icon.png", mark: 0.62, tile: false)
