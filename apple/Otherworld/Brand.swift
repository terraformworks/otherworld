import SwiftUI
import CoreText

enum Brand {
    static let ink = Color(red: 12/255, green: 23/255, blue: 33/255), muted = Color(red: 83/255, green: 100/255, blue: 117/255)
    static let hair = Color(red: 18/255, green: 35/255, blue: 55/255).opacity(0.19), sky = Color(red: 229/255, green: 242/255, blue: 252/255)
    static func file(_ name: String) -> URL { Bundle.main.url(forResource: name, withExtension: nil, subdirectory: "shared")! }
    static func loadFonts() {
        for f in ["OtherworldSerif-Regular", "OtherworldSans-Regular", "OtherworldSans-Medium", "OtherworldSans-Semibold"] { CTFontManagerRegisterFontsForURL(file(f + ".ttf") as CFURL, .process, nil) }
    }
    // These grow with the reader's text size.
    static func serif(_ s: CGFloat) -> Font { .custom("OtherworldSerif-Regular", size: s, relativeTo: .largeTitle) }
    static func sans(_ s: CGFloat, _ w: String = "Regular") -> Font { .custom("OtherworldSans-" + w, size: s, relativeTo: .body) }
}

/// The Flock, drawn from design/identity/flock-small.svg on its 100 by 100 grid.
struct Flock: Shape {
    func path(in r: CGRect) -> Path {
        let k = min(r.width, r.height) / 100; func p(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: r.minX + x * k, y: r.minY + y * k) }
        var s = Path()
        for bird: [(CGFloat, CGFloat)] in [
            [(0,30), (16,30),(23,41), (30,35),(46,37), (30,46),(20,59), (12,41),(0,30)],
            [(49,16), (63,13),(75,21), (82,11),(100,8), (86,21),(78,38), (65,23),(49,16)],
            [(29,65), (47,61),(61,69), (72,54),(94,53), (78,66),(66,93), (49,75),(29,65)]] {
            s.move(to: p(bird[0].0, bird[0].1))
            for i in stride(from: 1, to: bird.count, by: 2) { s.addQuadCurve(to: p(bird[i+1].0, bird[i+1].1), control: p(bird[i].0, bird[i].1)) }
            s.closeSubpath()
        }
        return s
    }
}
