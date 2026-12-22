import SwiftUI

struct FrontDoor: View {
    @State private var answers = Answers()
    @State private var landing = Landing()
    @Environment(\.accessibilityReduceMotion) private var still
    @AccessibilityFocusState private var onTitle: Bool

    var body: some View {
        GeometryReader { g in
            let wide = g.size.width >= 760, pad = wide ? Self.side(g.size.width) : 24
            ZStack(alignment: .topLeading) {
                LinearGradient(colors: [.white, .white, Brand.sky], startPoint: .top, endPoint: .bottom).ignoresSafeArea()
                Brand.sky.opacity(0.22 * Double(answers.path.count)).ignoresSafeArea()
                VStack(alignment: .leading, spacing: 0) {
                    header.padding(.horizontal, pad).padding(.top, topRoom).frame(height: 64 + topRoom)
                    GeometryReader { room in
                        // One wire runs off the edge of the page and never moves. Beside the bird, the words sit above it and the choices hang below.
                        // With less room, the wire goes above the words.
                        let beside = g.size.width > 1080, w = room.size.width, full = g.size.height
                        let size = beside ? 700 : wide ? min(600, max(330, full * 0.6)) : min(470, max(330, full * 0.56))
                        let perch = beside ? min(max(w * 0.23, 220), 400) : w * 0.38
                        let wire = Perch(landing: landing, size: size, x: w - perch, width: w, from: pad)
                        ScrollView {
                            VStack(alignment: .leading, spacing: 0) {
                                if !beside { wire.padding(.top, full * (wide ? 0.26 : 0.18)); Spacer(minLength: 0) }
                                SayView(step: answers.step, wide: wide, onTitle: $onTitle).id(answers.path).transition(swap)
                                    .frame(maxWidth: .infinity, minHeight: beside ? max(full * 0.5 - 64 - topRoom, 0) : 0, alignment: .bottomLeading)
                                    .padding(.horizontal, pad).padding(.top, beside ? 0 : wide ? 84 : 64)
                                if beside { wire }
                                PickView(step: answers.step, lined: !beside, choose: { id in move { answers.choose(id) } }, again: { move { answers.again() } })
                                    .id(answers.path).transition(swap).padding(.horizontal, pad)
                                if beside { Spacer(minLength: 0) }
                            }
                            .padding(.bottom, wide ? 56 : max(20, (full - 560) * 0.45))   // thumb level: the taller the phone, the further off the bottom
                            .frame(maxWidth: .infinity, minHeight: room.size.height, alignment: .topLeading)
                        }.scrollClipDisabled().scrollBounceBehavior(.basedOnSize)
                    }
                }
            }
        }
        .foregroundStyle(Brand.ink).tint(Brand.ink)
        .onAppear { landing.play(still: still) }
        .preferredColorScheme(.light)
    }
    static func side(_ width: CGFloat) -> CGFloat { min(max(width * 0.065, 44), 96) }
    private var topRoom: CGFloat {
        #if os(macOS)
        28   // the window's own buttons sit up here
        #else
        0
        #endif
    }
    private var swap: AnyTransition { still ? .opacity : .asymmetric(insertion: .opacity.combined(with: .offset(y: 16)), removal: .opacity) }
    private func move(_ change: @escaping () -> Void) {
        withAnimation(still ? .none : .spring(duration: 0.75, bounce: 0.08), change)
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) { onTitle = true }
    }
    private var header: some View {
        HStack(spacing: 10) {
            if !answers.path.isEmpty {
                Button { move { answers.back() } } label: { Image(systemName: "chevron.left").font(.system(size: 18, weight: .medium)).frame(width: 44, height: 44).contentShape(Rectangle()) }
                    .buttonStyle(.plain).keyboardShortcut("[", modifiers: .command).accessibilityLabel(Flow.shared.back).padding(.leading, -14).transition(.opacity)
            }
            HStack(spacing: 10) {
                Flock().frame(width: 30, height: 30)
                Text("Otherworld").font(Brand.sans(19, "Semibold")).tracking(-0.7)
            }.accessibilityElement(children: .ignore).accessibilityLabel("Otherworld")
            Spacer()
        }
    }
}

private struct SayView: View {
    let step: Flow.Step, wide: Bool
    var onTitle: AccessibilityFocusState<Bool>.Binding
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            Text(step.title).font(Brand.serif(wide ? 58 : 40)).tracking(wide ? -1.1 : -0.7).lineSpacing(wide ? -4 : -2)
                .frame(maxWidth: wide ? 620 : .infinity, alignment: .leading).fixedSize(horizontal: false, vertical: true)
                .accessibilityAddTraits(.isHeader).accessibilityFocused(onTitle)
            if let body = step.body { Text(body).font(Brand.sans(18)).foregroundStyle(Brand.muted).lineSpacing(4).frame(maxWidth: 440, alignment: .leading).padding(.top, 16).fixedSize(horizontal: false, vertical: true) }
        }.padding(.bottom, wide ? 34 : 28)
    }
}
private struct PickView: View {
    let step: Flow.Step, lined: Bool
    let choose: (String) -> Void, again: () -> Void
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            if let choices = step.choices {
                VStack(spacing: 0) { if lined { Line() }; ForEach(choices) { c in ChoiceRow(choice: c) { choose(c.id) }; Line() } }.frame(maxWidth: 560)
            } else {
                Button(Flow.shared.again, action: again).buttonStyle(Pill()).padding(.top, lined ? 4 : 32)
            }
            if let foot = step.foot { Text(foot).font(Brand.sans(15)).foregroundStyle(Brand.muted).padding(.top, 18).fixedSize(horizontal: false, vertical: true) }
        }
    }
}
private struct Line: View { var body: some View { Rectangle().fill(Brand.hair).frame(height: 1) } }

private struct ChoiceRow: View {
    let choice: Flow.Choice, act: () -> Void
    @State private var over = false
    var body: some View {
        Button(action: act) {
            HStack(spacing: 16) {
                VStack(alignment: .leading, spacing: 3) {
                    Text(choice.title).font(Brand.sans(21, "Medium")).tracking(-0.4)
                    if let n = choice.note { Text(n).font(Brand.sans(16)).foregroundStyle(Brand.muted) }
                }.multilineTextAlignment(.leading)
                Spacer(minLength: 0)
                Image(systemName: "arrow.right").font(.system(size: 17)).offset(x: over ? 4 : 0).accessibilityHidden(true)
            }.padding(.vertical, 19).padding(.leading, over ? 10 : 0).contentShape(Rectangle())
        }
        .buttonStyle(Press()).onHover { h in withAnimation(.easeOut(duration: 0.25)) { over = h } }
        .accessibilityElement(children: .combine).accessibilityIdentifier(choice.id)
    }
}
private struct Press: ButtonStyle { func makeBody(configuration: Configuration) -> some View { configuration.label.opacity(configuration.isPressed ? 0.5 : 1) } }
private struct Pill: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label.font(Brand.sans(17, "Medium")).padding(.horizontal, 26).frame(minHeight: 52).background(Capsule().fill(.white)).overlay(Capsule().stroke(Brand.ink.opacity(0.3))).contentShape(Capsule()).opacity(configuration.isPressed ? 0.6 : 1)
    }
}
