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
3. If sign-in hangs or fails, do the steps under Troubleshooting 2 first.
4. After a successful sign-in: LiveContainer settings → **Import Certificate from SideStore** (so LC can sign its guests), then SideStore → My Apps → **Refresh All** with the VPN on.
5. Turn on **Background App Refresh** for LiveContainer in iOS Settings: **Settings → General → Background App Refresh → LiveContainer → ON** (needs **WLAN**; keep the VPN connected).

## Verify

SideStore logs live inside the LiveContainer data container at `Documents/SideStore/Documents/ConsoleLogs/console_*.log`. Good signs:

- `mode: .localVPN`, VPN peer derived (10.7.0.1), `tunnel_create_rppairing succeeded`
- `[SignInOperation] ... signIn succeeded`
- `Main profile prepared successfully ..., expiration: <signing time + 7 days>`

SideStore prefs (`Documents/SideStore/Library/Preferences/com.SideStore.SideStore.plist`) after the fix below:

- `useOnDeviceAnisette = False`
- `menuAnisetteURL = https://new.ani.sidestore.io`
- `customAnisetteClientInfo` is the fetched `<…> <Mac OS X;…> <…>` value — not the default `macOS;` one
- `hasCompletedOnboarding = True`, `isDeviceRegistered = True`

## Troubleshooting

### 1. SideStore: `socket (os(code54(connection reset by peer)))`

The error surfaces in SideStore — its pairing data has gone stale, so the connection to the device resets. Fix it in the latest iLoader: select the red **Delete Stored Pairing** button, then reselect the device and replace the pairing file.

### 2. Sign-in does not go through (503 / -29004 / -22410 / -22441 / -45061 / -45063, spinner forever)

SideStore's login recipe — the exact order that worked here:

1. **Disable On-Device Anisette**: Settings → Advanced Settings → User Customizations → **On-Device Anisette** OFF; restart SideStore.
2. **Switch to a remote Anisette server**: Settings → Anisette Servers → select **SideStore (New)** (`https://new.ani.sidestore.io`) → turn **Enable Auto Rotation** OFF.
3. **Sync client configuration — header first**: Settings → User Customizations → **Anisette Client Configuration** → **Remote Server Sync** → **Fetch** → **Save as Overrides** → then also tap the page-top **Save Overrides** button. (`Save as Overrides` only fills the fields with the fetched values; **Save Overrides** persists them.)
4. **Reset adi.pb — machine identity last**: Settings → User Customizations → **Reset adi.pb** → keep **Keep header customizations** checked → **Reset & Sign Out**.
5. Force-close SideStore, make sure the **VPN is on**, reopen SideStore and sign in.

**Order matters: change the header first, then clear the machine identity.** Resetting adi.pb before the override just re-provisions a blob under the old identity and you loop straight back to -22410 / -45063.

**Keep the `Keep header customizations` checkbox ON** when you hit **Reset adi.pb** — it clears adi.pb while preserving the client-info override; otherwise you land back on `<macOS;` and the 503 returns. (`keepAnisetteHeaders` → `AuthManager.shared.signOut(keepCertificate: true)`.)

What the error codes mean: **503** — Apple's GSA edge rejects an `X-MMe-Client-Info` that says `macOS;` (Client Info has to be the `<…> <Mac OS X;…> <…>` value that Fetch installs). **-29004** — Apple refused the anisette identity (environment mismatch): Reset adi.pb for a fresh identity. **-22410 / -45063** — the blob was re-provisioned under the old identity: repeat from step 3 (header first). **-20970** — the credential check was reached and Apple rejected it: check the Apple Account password (use the keyboard's saved apple.com password autofill).

If it still fails, repeat with another server from the list (`jkcoxson`, `Lill q`, and the Windows/ADI variants).

## Auto-refresh

Two layers:

1. **SideStore Background Refresh** — on by default (`isBackgroundRefreshEnabled` default `true`); the switch is Settings → Refreshing Apps → Background Refresh. Also turn on the iOS switch **Settings → General → Background App Refresh → LiveContainer → ON** (needs **WLAN**); refreshing wants Wi-Fi and the VPN.
2. **Daily Shortcuts automation** — the reliable path:
   1. Shortcuts app → **Automation** → **+** → Personal Automation → **Time of Day** (daily) → pick a time when the device is normally unlocked → **Run Immediately**.
   2. Add Action → search **LocalDevVPN** → choose the **LocalDevVPN** action and set **Operation** to **Enable**. (If the action is missing, keep the VPN connected before the trigger.)
   3. Add Action → **Open URLs** → `sidestore://`. The integrated build registers the `sidestore` scheme on the LiveContainer host; this brings the built-in SideStore process up with its keychain available.
   4. Add Action → **Wait** → 15 seconds. This one wait covers both the LocalDevVPN tunnel coming up and SideStore starting; SideStore checks for a utun interface before it makes a request, so VPN On Demand cannot start the tunnel in time for that check.
   5. Add Action → search **Refresh All Apps** → choose the **LiveContainer** action.
   6. Run while the device is unlocked. A locked device fails before the refresh with `RemotePairingError 1016`, and a headless run can fail with `You are not signed in` or a session-expired error.

   The intent (`RefreshAllIntent`) belongs to LiveContainer; it starts the built-in SideStore through the LiveProcess extension. If it reports `Unable to locate LiveProcess bundle`, reinstall LiveContainer+SideStore keeping all extensions. The order tested on both devices on 2026-12-26: **Enable LocalDevVPN → Open URLs `sidestore://` → Wait 15 s → Refresh All Apps**; both devices then report "All apps have been refreshed."

### When the daily shortcut fails

**2026-12-27 iPad field note:** the two screenshots show the daily 06:00 automation failing with 「iPad がロックされているため “LiveContainer” を開けませんでした」 and `Unable to launch com.kdt.livecontainer.CYZ9JS777D because the device was not, or could not be, unlocked`. That is the locked-device row below, not a VPN/session error. For this 06:00 case the fix is to change the trigger to a time the iPad is normally unlocked (or a trigger that only fires while it is unlocked). Caveat: old Chinese guides (early iOS 26.4) claim locked-screen success with a dual-VPN workaround (VPN Super + LocalDevVPN, Connect On Demand off, shortcut toggles both) — see LiveContainer #1152; later reports on 26.4 final and SideStore #1723 (iOS 27.2, open) say locked refresh fails with RemotePairingError 1016 / device not unlocked. Not verified on this iPadOS 26.7.5 (only LocalDevVPN is installed, no VPN Super).

The daily automation can fail while a manual **Refresh Apps** inside SideStore succeeds. The failure is usually visible in the newest `console_*.log` under `Documents/SideStore/Documents/ConsoleLogs/` in the LiveContainer container. Signatures seen here on 2026-12-26:

| Log signature | Cause | Fix |
|---|---|---|
| `VPN Connection Error: No utun interface detected — LocalDevVPN is not connected` | The shortcut ran while LocalDevVPN was off. SideStore checks for a utun interface before sending any traffic, so Connect On Demand never gets a chance to bring the VPN up. | Add the **LocalDevVPN → Enable** action and a short **Wait** before Refresh All Apps (steps above). |
| `Your session has expired. Please log in. (-1)` with `SideSign.ServerError code 3` | The headless refresh used a stale Apple session. The same refresh succeeds after SideStore has been opened. | Add **Open URLs → `sidestore://`** and a short **Wait** before Refresh All Apps (steps above), and run the automation while the device is unlocked. If it persists, open SideStore once, sign in, and verify the anisette settings in Troubleshooting 2. |
| `You are not signed in` or "two-factor authentication required" | The App Intent ran while the SideStore process was not alive, so it could not reach the session/keychain. | Same `sidestore://` step. See [SideStore #1584](https://github.com/SideStore/SideStore/issues/1584), [#1436](https://github.com/SideStore/SideStore/issues/1436), [LiveContainer #929](https://github.com/LiveContainer/LiveContainer/issues/929) and [#1010](https://github.com/LiveContainer/LiveContainer/issues/1010). |
| `RemotePairingError 1016` / `The device has not been unlocked recently` | The automation fired while the device was locked. | Run the trigger while the device is in use (or unlock it first). See [SideStore #1723](https://github.com/SideStore/SideStore/issues/1723). |

A useful check is the log line `minimuxer ... probable-vpn derived peer IP`; when it is `nil` or `No utun interface detected`, the VPN was not up before the refresh.

### What Refresh All Apps actually refreshes

- LiveContainer's `RefreshAllIntent` calls the built-in SideStore's `RefreshAllAppsIntent` (in `SideStoreSupport/SideStore.swift`, via `callRefreshIntent(mangledTypeName: "9SideStore20RefreshAllAppsIntentV")`); without a built-in SideStore it goes through `RefreshHandler` → LiveProcess → `refreshAllApps`.
- SideStore's intent calls `InstalledApp.fetchAppsForRefreshingAll`, which returns every active app SideStore installed and then appends the host last (`// Refresh AltStore last since it causes app to quit`). In the integrated build the host is LiveContainer+SideStore itself, so **LC is refreshed last**, and every app installed directly through the built-in SideStore is refreshed in the same run.
- Guest apps living inside LiveContainer are not SideStore InstalledApp entries and do not need renewal — they run under LiveContainer's signature and stay launchable as long as the host is refreshed.
- Sources: `LiveContainer/SideStoreSupport/SideStore.swift`, `SideStore/AltStore/Intents/App Intents/RefreshAllAppsIntent.swift`, `SideStore/AltStore/Core/Model/InstalledApp.swift`.
- The LiveProcess extension is mandatory for the shortcut (LiveContainer issue #1010: "Refresh all apps shortcut doesn't work until you open SideStore within LiveContainer" — the extension must be present).

## Direct install vs LiveContainer guest

The integrated build offers two ways to add an IPA, and they behave very differently:

| | Direct (built-in SideStore → My Apps → **+**) | Guest (LiveContainer → **+**) |
|---|---|---|
| Install location | system app, own icon on the home screen | stored inside LiveContainer's container |
| Free account slot | uses one of the 3 slots | no slot |
| 7-day expiry | yes — refreshed by Refresh All Apps | no — runs under LC's signature |
| Runtime | its own process and sandbox | LC's guest runtime (rehosted process) |

- **Kernel-exploit / unsandboxed tools must be direct-installed.** FilzaJailedDS as an LC guest crashes — one report says it takes the phone down with it (FilzaJailedDS issue #14: "I just tried LC and it crashes my iphone instead"). LiveContainer's own FAQ ([app crashes](https://livecontainer.github.io/docs/faq/app-crashes)) says to sideload the app directly in SideStore/AltStore when a guest app crashes. lara as an LC guest: the main exploit may still work, but RemoteCall needs a PAC-enabled LC launch context, otherwise it is unavailable (lara source: `lara/views/app/ContentView.swift`, `lara/kexploit/TaskRop/RemoteCall.m`) — see [../sideload-lara/README.md](../sideload-lara/README.md).
- **Direct-installed apps are covered by Refresh All Apps**, same flow as the LC host, because they are SideStore InstalledApp entries (`fetchAppsForRefreshingAll`).
- **FilzaJailedDS caveats** (if used): the injected IPA embeds Filza 4.0.0 or lower (4.0.2 crashes); wait ~60 s after launch, then pull to refresh; on a free account the SideStore install may fail with 3014 (app group `.com` segment) — the maintainer's answer is a developer account or self-signed certificate (FilzaJailedDS issue #32); the kernel exploit can panic like lara's. The 3014 workaround (zsign re-sign with minimal entitlements, then install through SideStore so Refresh All Apps covers it) is in [../sideload-filza/README.md](../sideload-filza/README.md).
- **Slot budget**: LC host + 2 direct apps fill the 3 free slots. A 4th needs lara's 3-App Bypass plus SideStore Settings → Refreshing Apps → Disable App Limit; a refresh reinstalls the app and the xattr comes back, so the bypass has to be re-run (details in the lara notes).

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

## Dual-VPN auto-refresh (hide.me IKEv2 + LocalDevVPN)

2026-12-27: the 14-step dual-VPN variant of Refresh All Apps and the free hide.me IKEv2 setup — see [dual-vpn-autorefresh.md](dual-vpn-autorefresh.md).
