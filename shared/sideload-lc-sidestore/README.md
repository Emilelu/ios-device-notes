# Sideload with iLoader (LiveContainer + SideStore)

Untethered sideloading on a free Apple Account with the **LiveContainer + SideStore** integrated build installed from Windows with **iLoader**. The build preloads SideStore, so one of the three free app slots covers both: the built-in SideStore refreshes LiveContainer and the guest apps installed through it.

Tested 2026-12-24/25 on:

- iPhone 12 mini (`iPhone13,1`) — iOS 18.7
- iPad Pro 11-inch (`iPad8,3`) — iPadOS 26.7.5
- Windows 10/11 x64; iLoader **2.2.6**; LiveContainer + SideStore nightly (LiveContainer 3.8.16)

## Prerequisites

- iLoader for Windows: <https://github.com/nab138/iloader/releases> (2.2.6 used here, installed under `%LOCALAPPDATA%\iloader`)
- Apple mobile device drivers so USB works (`iTunes` / Apple Devices)
- Data cable; device unlocked; "Trust This Computer"
- An Apple Account (free is enough)
- On the device: **LocalDevVPN** from the App Store (Coxson Engineering LLC, bundle `com.jkcoxson.LocalDevVPN`)
- `LiveContainer+SideStore.ipa` nightly: <https://github.com/LiveContainer/LiveContainer/releases> (asset of the `nightly` tag)

Free Apple Account limits: 7-day signing TTL, 10 App IDs per week, 3 active apps. The integrated build occupies one slot for LC + SideStore together.

## 1. LocalDevVPN and On Demand

1. Install **LocalDevVPN** from the App Store and allow its VPN configuration prompt.
2. Connect it, then iOS **Settings → General → VPN & Device Management → VPN → LocalDevVPN → Connect On Demand** on.
3. Keep the VPN connected while signing in, installing and refreshing.

## 2. Install the integrated build with iLoader

1. Run iLoader on the PC, accept the USB prompt and select the device.
2. Sign in to the Apple Account inside iLoader and complete 2FA.
3. Install **LiveContainer+SideStore** (drag the IPA into the window or import it under Installers).
4. Keep all offered app extensions — at least **LiveProcess**, needed by the "Refresh All Apps" intent. Follow iLoader's prompts (pairing file placement on the device).
5. Wait for the install to finish.
6. On the device: **Settings → General → VPN & Device Management** → trust the appended developer.
7. If asked: **Settings → Privacy & Security → Developer Mode → On**, restart, confirm.

## 3. First launch and sign-in

1. Open LiveContainer → the **SideStore** button (purple, top-left of the Apps page) switches to the built-in SideStore.
2. Settings → sign in with the Apple Account.
3. If sign-in hangs or fails, do the five steps under Troubleshooting 2 first.
4. After a successful sign-in: LiveContainer settings → **Import Certificate from SideStore** (so LC can sign its guests), then SideStore → My Apps → **Refresh All** with the VPN on.

## Verify

SideStore logs live inside the LiveContainer data container at `Documents/SideStore/Documents/ConsoleLogs/console_*.log`. Good signs:

- `mode: .localVPN`, VPN peer derived (10.7.0.1), `tunnel_create_rppairing succeeded`
- `[SignInOperation] ... signIn succeeded`
- `Main profile prepared successfully ..., expiration: <signing time + 7 days>`

SideStore prefs (`Documents/SideStore/Library/Preferences/com.SideStore.SideStore.plist`) after the fix below:

- `useOnDeviceAnisette = False`
- `menuAnisetteURL = https://new.ani.sidestore.io`
- `hasCompletedOnboarding = True`, `isDeviceRegistered = True`

## Troubleshooting

### 1. SideStore: `socket (os(code54(connection reset by peer)))`

The error surfaces in SideStore — its pairing data has gone stale, so the connection to the device resets. Fix it in the latest iLoader: select the red **Delete Stored Pairing** button, then reselect the device and replace the pairing file.

### 2. Sign-in does not go through (503 / -22441 / -45063, spinner forever)

SideStore's login recipe — the order that worked here:

1. **Disable On-Device Anisette**: Settings → Advanced Settings → User Customizations → **On-Device Anisette** OFF; close SideStore and reopen it.
2. **Reset adi.pb**: Settings → User Customizations → **Reset adi.pb** → uncheck **Keep header customizations** → **Reset & Sign Out**.
3. **Switch to a remote Anisette server**: Settings → Anisette Servers → turn **Enable Auto Rotation** OFF → manually select **SideStore (New)** (`https://new.ani.sidestore.io`).
4. **Sync client configuration**: Settings → User Customizations → **Anisette Client Configuration** → **Remote Server Sync** → **Fetch** → **Save as Overrides**.
5. Close SideStore, make sure the **VPN is on**, reopen SideStore and try signing in again.

If it still fails, repeat with another server from the list (`jkcoxson`, `Lill q`, and the Windows/ADI variants).

## Auto-refresh

Two layers:

1. **SideStore Background Refresh** — on by default (`isBackgroundRefreshEnabled` default `true`); the switch is Settings → Refreshing Apps → Background Refresh. iOS Settings → General → Background App Refresh must also be on for LiveContainer; refreshing wants Wi-Fi and the VPN.
2. **Daily Shortcuts automation** — the reliable path:
   1. Shortcuts app → **Automation** → **+** → Personal Automation → **Time of Day** (daily) → pick a time → **Run Immediately**.
   2. Add Action → search **Refresh All Apps** → choose the **LiveContainer** action.
   3. Done.

   The intent (`RefreshAllIntent`) belongs to LiveContainer; it starts the built-in SideStore through the LiveProcess extension. If it reports `Unable to locate LiveProcess bundle`, reinstall LiveContainer+SideStore keeping all extensions.

## Certificate renewal note + yearly calendar reminder

A free certificate lasts 7 days, so on the device keep:

- an iOS **Notes** entry with the renewal steps (open SideStore → My Apps → Refresh All with the VPN on; if expired, refresh and sign in again; login problems → the five steps above);
- an iOS **Calendar** event repeating **yearly** a few days before the expiry, with an alert, to re-check the certificate state.

Ready-to-paste note: [`files/renewal-note-template.md`](files/renewal-note-template.md).

## Local-only state (never commit)

- Pairing files, provisioning profiles, signing certificate and key.
- Sideloadly/iLoader session data (Apple Account, tokens, anisette data).
- The IPA binaries; `%LOCALAPPDATA%\iloader`, `%APPDATA%\Sideloadly`.
- Anything with a UDID, Apple Account email or team id.

## Files

- [`files/renewal-note-template.md`](files/renewal-note-template.md) — the Notes text for the 7-day certificate renewal reminder
