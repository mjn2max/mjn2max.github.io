---
title: "IP Widget Privacy Policy"
description: "What the IP Widget app does with your information."
date: 2026-12-30
url: /ip-widget/privacy/
aliases: [/ip-widgets/privacy/]
---

Effective date: December 30, 2026

IP Widget is a network utility app for iPhone, iPad, and Android that shows your current public IP address, local network interfaces, geolocation, ISP/ASN, latency, DNS resolver, and VPN status in the app and on your Home Screen and Lock Screen widgets. The app has no user accounts, no analytics, and no advertising SDKs.

## What stays on your device

- **Local network interfaces & connection state**: Read on-device to show your LAN IP addresses, active connection type (Wi-Fi, Cellular, Ethernet, Offline), system DNS servers, and VPN/proxy status. IP Widget does not request Location permission or read your Wi-Fi network name (SSID).
- **Cached snapshot, IP change history, pinned lookups, and settings**: Saved locally on your device (in the App Group container on iOS and private SharedPreferences on Android) so the app and its widgets stay in sync. The app does not upload this data; see Backups below.

## What is sent, and to whom

To display your public IP address, geolocation, ISP, and ASN (or when you use the Lookup tool), the app makes direct HTTPS requests from your device to public IP lookup services:

- `api.ipify.org` / `api6.ipify.org` (fallback: `ipv4.icanhazip.com` / `ipv6.icanhazip.com`) to determine your public IPv4 and IPv6 addresses.
- `free.freeipapi.com` to retrieve approximate city-level geolocation, ISP, and ASN metadata for your public IP or a queried IP/hostname.

The app also connects to:

- `1.1.1.1` (Cloudflare; fallback: `8.8.8.8`, Google) to measure latency. It opens a connection, times it, and closes it without sending any content.
- Apple Maps, on iPhone and iPad only, to draw the map of the approximate location of your public IP. Apple handles those requests under its own privacy policy.

When you look up a domain name, your device's DNS resolver receives that name.

These services receive your IP address because every internet connection includes it. The geolocation service uses it to estimate your approximate location. Each service handles what it receives under its own privacy policy. Widgets make the same IP and geolocation requests in the background to stay up to date. IP Widget does not send any device identifiers, account information, or analytics.

## Backups

Your preferences and local IP history may be included in standard iCloud or Google device backups according to your system backup settings.

## Keeping and deleting your data

- You can clear your saved IP change history at any time from the History tab (**Clear**).
- Uninstalling the app removes all cached snapshots, pinned lookups, preferences, and history from your device.
- Because IP Widget does not run its own server or store user data remotely, there is no remote account data to delete.

## Other apps and websites

Links in the About screen open our support and privacy pages in your browser.

## Children

IP Widget is not directed at children. We do not receive or store personal information from anyone, including children.

## Changes

If this policy changes, the new version will be posted at this address with a new effective date.

## Contact

Questions about privacy: [appstore@codepassion.dev](mailto:appstore@codepassion.dev)
