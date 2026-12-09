# Mobile and native apps (iOS, Android, React Native/Expo, Flutter, Electron/Tauri): failure cards

Load when writing SwiftUI/UIKit, Kotlin/Compose, React Native/Expo, Flutter/Dart, or desktop shells.

**Agents write last year's platform and can't see the screen.**
- Google: training cutoffs leave agents "a year or more behind" [O].
- Expo: LLMs "frequently provide outdated information" [O].
- Android Bench: models solved 16–72% of real tasks at launch (Mar 2026) [M].
- Safe areas, keyboard overlap, 200% text and dark mode only break on a rendered screen.

## Before writing

1. Read the platform versions: deployment target / minSdk / compileSdk, Swift and Xcode, AGP / Kotlin / KSP, Expo SDK / React Native version and architecture, Flutter / Dart.
2. Read the docs for those versions: Xcode's docs over MCP, `android docs`, Expo's `llms.txt` for that SDK, Flutter AI rules, or version-pinned Context7.
3. Follow the platform's design rules (HIG / Material 3): native navigation, safe areas, Dynamic Type or font scale, dark mode, Android back behaviour.

## Scan the diff for

| Pattern | Means | Do instead |
|---|---|---|
| `foregroundColor(`, `NavigationView`, `ObservableObject`/`@Published` (iOS 17+ target), `.tabItem`, `DispatchQueue.main.async` in async code | Deprecated SwiftUI / old concurrency | `foregroundStyle`, `NavigationStack`, `@Observable`, `Tab`, `@MainActor`/`async` |
| `.font(.system(size:` and fixed sizes; `Color(0xFF…)` literals | Breaks Dynamic Type and theming | Text styles; theme tokens |
| `@unchecked Sendable`, `nonisolated(unsafe)`, strict concurrency lowered | Silencing a concurrency error | Fix the isolation; make the type actually Sendable |
| `android.builtInKotlin=false`, `android.newDsl=false`, other opt-out lines in `gradle.properties` | Build "fixed" by opting out | Align the AGP/Kotlin/KSP/Compose versions |
| `newArchEnabled=false`, `expo eject`, `react-native link` | RN/Expo silencing or a removed command | New Architecture-compatible libs; `npx expo prebuild`; autolinking |
| `RaisedButton`, `FlatButton`, `WillPopScope`, `MaterialStateProperty` | Old Flutter APIs | `ElevatedButton`/`TextButton`, `PopScope`, `WidgetStateProperty` |
| `BuildContext` used after `await` without a `mounted` check; controllers never disposed | Flutter lifecycle bugs | `if (!context.mounted) return;`; `dispose()` |
| Compose `items(` without `key =`; `collectAsState` where lifecycle awareness matters | Unstable lists; collection leaks | Stable keys; `collectAsStateWithLifecycle` |
| `FlatList` inside a `ScrollView`; inline `renderItem` closures with heavy items | RN list performance | Virtualized list as the scroll container; memoized rows; `keyExtractor` |
| Text edits to `project.pbxproj` | Xcode project corruption risk | Synchronized folders, the `xcodeproj` gem, XcodeGen or Tuist; never hand-edit |
| A new camera/photo/location/mic/contacts API with no `NS…UsageDescription`; required-reason APIs with no `PrivacyInfo.xcprivacy`; Android permission without a rationale | Crash or store rejection (ITMS-91053) | Add the purpose string, manifest entry and permission in the same change; ask for permission at the moment it's needed, not at launch |
| Stripe or web checkout for digital goods in an iOS app | App Store Guideline 3.1.1 rejection | StoreKit / Play Billing for digital goods |
| Electron `nodeIntegration: true`, `contextIsolation: false`, `webSecurity: false` | Remote code execution exposure | `contextIsolation: true`, `nodeIntegration: false`, a narrow preload bridge |

## Verify (before claiming it works)

- Build **and launch**. Screenshot on a simulator or emulator at default text size, the largest text size, and dark mode, on a small device. Tools: XcodeBuildMCP, Xcode `mcpbridge`, Expo MCP, Android CLI / emulator.
- Lints on: SwiftLint, detekt/ktlint, `flutter analyze` (including `use_build_context_synchronously`), ESLint for RN.
- Built `Info.plist` and `PrivacyInfo.xcprivacy` match the APIs used.
- If you couldn't launch the app, the report says **NOT RUN: app not launched**. "It builds" is not "it works".

Evidence:
- Google Android blog posts, Expo docs, Apple Xcode 26.3 MCP [O].
- Android Bench [M].
- Paul Hudson's Swift list, the AGP 9.1 KSP case, dimillian's concurrency skill, the pbxproj consensus [P].
- Apple forums on ITMS-91053 [O/P].
- Electron security docs [O].

Full citations are in `research-report.md`.
