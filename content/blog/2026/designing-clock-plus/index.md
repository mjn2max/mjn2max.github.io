---
title: "Designing Clock Plus: Natural-Language Alarms and Timers"
aliases: [/designing-clock/]
description: "Why I built an alarm, timer, and world time app around typing plain words instead of tapping through pickers."
date: 2026-12-26T10:00:00Z
tags: [ios, android, development]
apps: [clockplus]
---

Most clock apps make simple tasks take too many taps. Setting a 9-minute timer or checking what 3 PM in Tokyo is next Tuesday usually means switching tabs, scrolling through spinning wheels, and doing mental math.

When I started designing [Clock Plus](/clockplus/), I wanted one fast input bar that understands plain words:

```text
pasta 9 min
focus 50/10 x3
wake 6:45 weekdays
3pm tokyo tue
meet
```

Type what you mean, hit return, and it is done.

## Designing for Speed Across Devices

Clock Plus runs on iPhone, iPad, Mac, and Android, and each platform has its own rhythm:

- **On iPhone and iPad**, alarms ring even in silent mode, and you can skip a single morning without turning off a repeating weekday alarm.
- **On Mac**, Clock Plus lives quietly in the menu bar so you can start a focus block or check a teammate's local time without leaving your editor.
- **While traveling**, alarms follow your current local time zone while keeping your home time in view so you never lose track of back home. On iPhone and iPad, one-time alarms, and an alarm you skipped once, are updated when you open the app after a trip.

## Working With People Across Time Zones

Instead of a plain list of city clocks, Clock Plus lets you add people along with their cities and working hours. Typing `meet` finds the overlap where everyone is actually awake and working, which saves a lot of back-and-forth when coordinating remote calls.

## Private by Default

A clock app has no reason to know who you are. Clock Plus has no accounts, no ads, and no tracking. On Apple devices, sync uses your own iCloud account (and you can turn it off anytime). On Android, the app stays completely offline and does not even request internet permission.

You can see more screenshots and details on the [Clock Plus page](/clockplus/) or read the full command list on [Clock Plus Support](/clockplus/support/).
