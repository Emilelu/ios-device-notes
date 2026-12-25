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

Free Apple Account limits: 7-day app expiry (provisioning profile — the signing certificate itself lasts about a year), 10 App IDs per week, 3 active apps. The integrated build occupies one slot for LC + SideStore together.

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

## Certificates and expiry

Two different expiries are easy to confuse:

- **App expiry (provisioning profile)** — 7 days on a free account. SideStore shows it as the "7 DAYS" counter on each app in My Apps; tap the counter (or Refresh All) to re-sign. Background Refresh and the daily shortcut do this automatically. The log lines `[FetchProvisioningProfiles] ... expiration: <date>` carry this date.
- **Signing certificate (Apple Development / iPhone Developer)** — about a year. The active certificate is kept in SideStore's keychain and shown in Settings → Advanced Settings → **Certificate Management**.

SideStore renews the signing certificate by itself. At sign-in / account verification `CertificateProvisioningFlow` fetches the portal certificates; when the active one is no longer on the portal (expired / revoked) it shows **Revoke Certificates** (free teams preselect all) → Revoke → creates a new certificate. `CodeSignValidationFlow` then shows the "Signing certificate mismatch detected" screen with **Resign Now / Revoke and Resign Now**. A refresh against an expired certificate reports `The signing certificate used to install "…" has expired. Please re-sign or reinstall the app.` So the install guide's "tap Yes or Refresh Now" is the whole procedure — no manual portal work.

**Switching to another certificate** (e.g. one created by AltStore or Xcode): Certificate Management lists the portal certificates and the local ones, shows whether a private key is present, and can import a `.p12/.pfx/.der/.cer/.crt/.pem`, add a private key, create, revoke, and set the active certificate. A certificate can only be made active when its private key is available (`Cannot activate certificate: private key missing.`); a certificate that exists on the portal but whose key was created by another tool cannot be adopted. After switching, Refresh All re-signs the apps with the new certificate. Note the app's own warning: free developer accounts are limited to 1 active signing certificate — creating a new one revokes the previous one.

A yearly calendar reminder is optional; certificate renewal is in-app. If kept, treat it as a "check state" reminder, not a manual renewal step.

Ready-to-paste note: [`files/renewal-note-template.md`](files/renewal-note-template.md).

## Local-only state (never commit)

- Pairing files, provisioning profiles, signing certificate and key.
- Sideloadly/iLoader session data (Apple Account, tokens, anisette data).
- The IPA binaries; `%LOCALAPPDATA%\iloader`, `%APPDATA%\Sideloadly`.
- Anything with a UDID, Apple Account email or team id.

## Files

- [`files/renewal-note-template.md`](files/renewal-note-template.md) — the Notes text (7-day refresh routine + how the certificate renews itself)
