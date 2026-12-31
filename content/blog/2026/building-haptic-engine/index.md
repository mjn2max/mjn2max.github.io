---
title: "Building HapticEngine: 4,000 Haptic Patterns on iOS and Android"
description: "How I built a cross-platform Swift and Kotlin haptics library with one API, single-source pattern generation, and automated parity tests."
date: 2026-12-29T10:00:00Z
tags: [ios, android, development, programming]
---

Haptics are one of the easiest ways to make an app or game feel alive, yet iOS and Android handle them in completely different ways. On iOS you work with Core Haptics (`CHHapticEngine` and event arrays). On Android you deal with `Vibrator`, `VibrationEffect` primitives on Android 12+, amplitude waveforms on older hardware, and on/off fallbacks on devices that cannot vary strength.

I built [HapticEngine](https://github.com/mjn2max/haptic_engine) so I could call the exact same pattern name on both platforms in one line:

```swift
// iOS (Swift)
haptics.play(.success)
```

```kotlin
// Android (Kotlin)
haptics.play(HapticPattern.Success)
```

## One Source of Truth

Maintaining 4,000 patterns by hand in two languages is a recipe for drift. Instead, every pattern is defined once on iOS:

- **100 hand-crafted patterns** for everyday feedback, alerts, rhythms, textures, nature, mechanical clicks, and game events (`tick`, `coin`, `thunder`, `drumroll`).
- **2,900 generated family patterns** organized into motif families across clear intensity levels (`heavyMetalHit`, `waltzAllegro`, `epicLevelUp`).
- **1,000 fixed-seed random patterns** that stay stable across releases.

Whenever a pattern changes on iOS, an export script (`Android/scripts/export-patterns.sh`) generates the Kotlin enum, event data, and demo metadata for Android. An automated parity test (`AndroidParityTests`) fails the iOS test suite if the two platforms ever diverge in name, order, or event timing.

## Making Android Feel Like iOS

Core Haptics gives you fine control over intensity and sharpness. Android hardware varies widely, so the Android engine adapts automatically:

1. On Android 12+ devices with haptic primitive support, taps map to native primitives so clicks feel crisp rather than buzzy.
2. On devices without primitives, patterns render as amplitude-controlled waveforms.
3. On basic vibrators without amplitude control, the engine falls back cleanly to timed on/off pulses.

One surprising constraint along the way: the JVM enforces a 64 KB bytecode limit on a single method, and Kotlin enum initializers count toward that cap. Packing 4,000 patterns cleanly into `HapticPattern` pushed right up against that ceiling, which was a good reminder to keep generated data compact and test real release builds with R8 shrinking enabled.

## Designed to Stay Out of the Way

A few small choices made the library much nicer to use in real apps:

- **Zero dependencies** on both Swift Package Manager and Maven Central (`io.github.mjn2max:hapticengine`).
- **Automatic recovery on iOS** after an app returns from the background or the system resets the haptic engine.
- **Testable by default** via a lightweight `Sendable` protocol on iOS and an interface on Android, so previews and unit tests can swap in a no-op fake.

You can browse the full source and try the SwiftUI and Jetpack Compose demo apps on [GitHub](https://github.com/mjn2max/haptic_engine).
