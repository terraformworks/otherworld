import SwiftUI
import ImageIO

/// The bird's landing. It plays once when the app opens, then the bird stays on its wire while the words change.
@MainActor @Observable final class Landing {
    /// Where the feet grip, and how far the wire gives in each frame. Shares of the picture's width, written by tools/bird.py.
    struct About: Decodable { let ratio: CGFloat; let grip, dip: [CGFloat] }
    static let about = try! JSONDecoder().decode(About.self, from: Data(contentsOf: Brand.file("landing.json")))
    private(set) var frame: CGImage?
    private(set) var dip: CGFloat = 0
    @ObservationIgnored private var played = false

    func play(still: Bool) {
        if played { return }; played = true
        if still { return sit() }
        let status = CGAnimateImageAtURLWithBlock(Brand.file("landing.webp") as CFURL, [kCGImageAnimationLoopCount: 1] as CFDictionary) { [weak self] i, image, stop in
            MainActor.assumeIsolated {
                guard let self else { stop.pointee = true; return }
                // The system lets go of its frames when the flight ends, so the bird then sits as a picture of its own.
                if i >= Self.about.dip.count - 1 { stop.pointee = true; self.dip = 0; self.sit(); return }
                self.frame = image; self.dip = Self.about.dip[i]
            }
        }
        if status != noErr { sit() }
    }
    private func sit() { frame = CGImageSourceCreateWithURL(Brand.file("perched.webp") as CFURL, nil).flatMap { CGImageSourceCreateImageAtIndex($0, 0, nil) } }
}

/// The wire, and the bird on it. It always faces the side with more room, and comes in from behind itself.
struct Perch: View {
    let landing: Landing, size: CGFloat, x: CGFloat, width: CGFloat, from: CGFloat
    var body: some View {
        let grip = Landing.about.grip, high = size * Landing.about.ratio, left = x > width / 2
        Color.clear.frame(height: 1).overlay(alignment: .topLeading) {
            ZStack(alignment: .topLeading) {
                Wire(from: from, x: x, dip: landing.dip * size).stroke(Brand.hair, lineWidth: 1).frame(width: width, height: 1)
                if let f = landing.frame {
                    Image(decorative: f, scale: 1).resizable().interpolation(.high).frame(width: size, height: high)
                        .scaleEffect(x: left ? -1 : 1, anchor: UnitPoint(x: grip[0], y: grip[1])).offset(x: x - size * grip[0], y: -high * grip[1])
                }
            }
        }.allowsHitTesting(false).accessibilityHidden(true)
    }
}
private struct Wire: Shape {
    let from: CGFloat, x: CGFloat, dip: CGFloat
    func path(in r: CGRect) -> Path {
        var p = Path(); p.move(to: CGPoint(x: from, y: 0.5)); let low = CGPoint(x: x, y: 0.5 + dip), end = CGPoint(x: r.maxX, y: 0.5)
        p.addCurve(to: low, control1: CGPoint(x: from + (x - from) * 0.55, y: 0.5), control2: CGPoint(x: x - (x - from) * 0.25, y: low.y))
        p.addCurve(to: end, control1: CGPoint(x: x + (end.x - x) * 0.3, y: low.y), control2: CGPoint(x: x + (end.x - x) * 0.65, y: 0.5))
        return p
    }
}
