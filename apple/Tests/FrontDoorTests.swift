import XCTest

/// Taps through every way in, the way a person would.
final class FrontDoorTests: XCTestCase {
    @MainActor func testEveryWayThrough() {
        continueAfterFailure = false
        let app = XCUIApplication(); app.launchArguments = ["-path", "()"]; app.launch()
        func at(_ title: String, _ line: UInt = #line) { XCTAssert(app.staticTexts[title].waitForExistence(timeout: 5), "expected “\(title)”", line: line) }
        func tap(_ id: String) { let b = app.buttons[id].firstMatch; XCTAssert(b.waitForExistence(timeout: 5), "no button “\(id)”"); b.tap() }
        at("Who is Otherworld for?"); XCTAssertFalse(app.buttons["Back"].exists)
        tap("organisation"); at("Organisations are coming soon."); tap("Start over"); at("Who is Otherworld for?")
        tap("personal"); at("Just you, or your family too?"); tap("own"); at("An intelligence of your own."); tap("Back"); at("Just you, or your family too?")
        tap("family"); at("Is your family already here?"); tap("join"); at("You’re joining a family."); tap("Back"); tap("create"); at("You’re starting a family.")
        app.terminate(); app.launchArguments = []; app.launch(); at("You’re starting a family.")   // it remembers
        tap("Start over"); at("Who is Otherworld for?")
    }
}
