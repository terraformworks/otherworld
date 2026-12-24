# Otherworld

An intelligence of your own, or one your family shares.

Otherworld is one app on iPhone, iPad, Mac, Android and the web. It is at the very beginning. What is here is the front door, where you say who it's for. There is no server and no account yet, and every answer stays on your device.

| Folder | What | Built with |
|---|---|---|
| `shared/` | every step and every word (`flow.json`), the typefaces, the mark and the bird | read by all of the apps |
| `apple/` | iPhone, iPad and Mac, one app | SwiftUI |
| `android/` | phones and tablets | Kotlin, Compose |
| `web/` | the browser | React, Vite |
| `tools/` | makes the bird's landing and the app icons | Python, Swift |
| `design/` | the mark, typefaces, colours and painted objects, with a [gallery](design/README.md) | Python |

## Run it

**Web**, needs Node:

    cd web && npm install && npm run dev

**Android**, needs JDK 17 and the Android SDK:

    android/phone.sh                          # builds it and opens it on a plugged-in phone
    cd android && ./gradlew assembleDebug     # only builds it

**iPhone, iPad and Mac**, needs Xcode: open `apple/Otherworld.xcodeproj` and press Run. The tests tap through every path on iPhone and iPad.

## Change it

To change a question, a word or the order of the steps, edit `shared/flow.json`. No app has its own copy. Then run `node shared/check.mjs`, which catches any choice that leads nowhere.

The bird's landing is three files that belong together: `shared/landing.webp` plays once, `shared/perched.webp` is its last drawing, and `shared/landing.json` says how far the wire gives in each drawing. `tools/bird.py` makes all three.

## How it works for now

- You are on your own or in one family, never two.
- A family shares one intelligence. You join a family or create one.
- Someone who starts on their own can add their family later.
- Organisations come later.

## Licence

The code is under the [GNU AGPL v3](LICENSE). The name, mark, art and typefaces are not; see [BRAND.md](BRAND.md).
