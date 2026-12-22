import SwiftUI

/// The steps and the words come from shared/flow.json, the same file every Otherworld app reads.
struct Flow: Decodable {
    struct Choice: Decodable, Identifiable { let id, title, next: String; let note: String? }
    struct Step: Decodable { let title: String; let body, foot: String?; let choices: [Choice]? }
    let start, back, again: String
    let steps: [String: Step]

    static let shared: Flow = {
        guard let url = Bundle.main.url(forResource: "flow", withExtension: "json", subdirectory: "shared"),
              let data = try? Data(contentsOf: url), let flow = try? JSONDecoder().decode(Flow.self, from: data) else { fatalError("flow.json is missing or broken") }
        return flow
    }()

    /// Follows the choices made so far. Stops at the first one that no longer exists, so an old answer can't strand anyone.
    func walk(_ path: [String]) -> (step: Step, path: [String]) {
        var id = start, good: [String] = []
        for choice in path { guard let next = steps[id]?.choices?.first(where: { $0.id == choice })?.next, steps[next] != nil else { break }; id = next; good.append(choice) }
        return (steps[id]!, good)
    }
}

/// What this person chose, kept on this device.
@Observable final class Answers {
    private(set) var path: [String]
    var step: Flow.Step { Flow.shared.walk(path).step }
    init() { path = Flow.shared.walk(UserDefaults.standard.stringArray(forKey: "path") ?? []).path }
    func choose(_ id: String) { set(path + [id]) }
    func back() { set(Array(path.dropLast())) }
    func again() { set([]) }
    private func set(_ p: [String]) { path = Flow.shared.walk(p).path; UserDefaults.standard.set(path, forKey: "path") }
}
