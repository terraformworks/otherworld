import SwiftUI

@main struct OtherworldApp: App {
    init() { Brand.loadFonts() }
    var body: some Scene {
        #if os(macOS)
        Window("Otherworld", id: "main") { FrontDoor().frame(minWidth: 480, minHeight: 600).ignoresSafeArea() }
            .windowStyle(.hiddenTitleBar).defaultSize(width: 1120, height: 760)
        #else
        WindowGroup { FrontDoor() }
        #endif
    }
}
