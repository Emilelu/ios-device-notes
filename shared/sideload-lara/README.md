# Sideload lara (Sideloadly)

lara is a customization toolbox built on the DarkSword exploit (supports iOS 16.0-18.7.1 and iOS 26.0.x, excluding M5/A19 devices; iOS 18.7.2+ and 26.1+ — including 26.7.x — are not supported). These tasks use it mainly for its **File Manager in SBX mode** (full-disk read/write), for example renaming or deleting files under `/private/var/mobile/...` that are not reachable over USB.

Source: https://github.com/rooootdev/lara (releases `lara_v0.2.ipa`, nightly `lara.ipa`; AltSource `source.json` / `source_nightly.json`).

Tested here: lara nightly, app version 0.2 (`lara_nightly.ipa`, 6,928,809 bytes; the stable `lara_v0.2.ipa` is 5,474,210 bytes) installed by Sideloadly (`SideloadlySetup64.exe`, 51,752,556 bytes, installs to `%LOCALAPPDATA%\Sideloadly`).

## Prerequisites

- Windows PC with Sideloadly installed (`SideloadlySetup64.exe` from https://sideloadly.io).
- iPhone connected over USB, unlocked, "Trust this computer" accepted.
- A free Apple ID (10 app IDs per week; 7-day signing TTL).
- The lara IPA downloaded locally.

## Install

1. Run Sideloadly.
2. Drag the IPA into Sideloadly (or pick it with the IPA field).
3. Select the iPhone as the target device.
4. Enter the Apple ID and click **Start**; complete Apple ID verification (2FA) if asked. Sideloadly signs in with LocalAnisette by default.
5. On the iPhone, if prompted, trust the developer certificate under Settings -> General -> VPN & Device Management.
6. Confirm the install and note the bundle id:

   ```powershell
   python -m pymobiledevice3 apps list
   ```

   Look for `com.roooot.lara.<TEAM_ID>` — free provisioning appends the team suffix.
7. Launch lara from the home screen.

Sideloadly signs with a free development certificate, so the installed bundle id gets a team suffix: `com.roooot.lara.<TEAM_ID>` (`isDeveloperApp = true`). Use that full id with `pymobiledevice3 developer dvt launch <bundle-id>`.

## Use lara for file operations

1. Unlock the iPhone and keep the screen on. Mount the DDI first (see [../ddi-mount/README.md](../ddi-mount/README.md)), then launch:
   `PYMOBILEDEVICE3_UDID=<UDID> python -m pymobiledevice3 developer dvt launch com.roooot.lara.<TEAM_ID>`
   or run `shared/sideload-lara/files/launch_lara.ps1 -Udid <UDID> -BundleId com.roooot.lara.<TEAM_ID>` from the repo root.
2. Dismiss the AirPods popup if it appears (tap the close button on the card).
3. Home screen: **Run Exploit** (~15 s), then **Initialize System** (~20 s); wait for both check marks.
4. Bottom tabs: Exploit / Tweaks / **Files**. Files is the file manager.
5. Tap folders to enter; go back with the `<` button at top-left (swipe-back is unreliable and can open the wrong screen).
6. The browser has two modes: **SBX** (full-disk read/write — rename, delete, new file/folder, Replace With Clipboard, Chmod, Chown) and **VFS** (read-only namecache; Delete is unavailable). The eye button in the toolbar toggles hidden files.

### iPhone 12 mini UI reference (normalized)

| Control | Tap position |
|---|---|
| AirPods popup close | 0.898, 0.542 |
| Run Exploit | 0.19, 0.25 |
| Initialize System | 0.19, 0.305 |
| Exploit tab | 0.16, 0.94 |
| Tweaks tab | 0.50, 0.94 |
| Files tab | 0.82, 0.94 |
| Back `<` | 0.04, 0.089 |

Long-press menu rows move with the list; locate the label with [../tools/ocr_locate.py](../tools/ocr_locate.py) instead of hard-coding a y coordinate.

### Rename a file (including long names)

1. Put the new name on the device pasteboard (from the repo root, with `DEVICE_UDID` set):
   `python shared/tools/pasteboard_set.py "<new name>"`
2. Long-press the row -> **Rename** -> tap the text field.
3. Long-press the field -> **Select All** -> **Paste**.
4. Tap **Rename** in the navigation bar to confirm.

### Delete a file

Long-press the row -> **Delete** -> confirm **Delete** in the alert.

## Install via SideStore / LiveContainer

- lara is a normal IPA: sideload it **directly** through the built-in SideStore of the LiveContainer+SideStore build (SideStore button → My Apps → **+**). A direct app uses one free slot and is covered by Refresh All Apps — see [../sideload-lc-sidestore/README.md](../sideload-lc-sidestore/README.md).
- Running lara as a **LiveContainer guest** is possible but not equivalent:
  - the main DarkSword exploit may still work — lara detects the LC runtime and prints "The main exploit may still work when RemoteCall is unavailable." (`lara/views/app/ContentView.swift`);
  - **RemoteCall** (used for SpringBoard-level tweaks) needs a PAC-enabled LC launch context (LiveProcess). Without it: "LiveContainer can run the exploit, but this launch context cannot generate arm64e PAC for RemoteCall." (`lara/kexploit/TaskRop/RemoteCall.m`); RemoteCall-dependent tweaks then do not work;
  - lara detects LC via `LCAppInfo.plist` (`lara/funcs/islcinstalled.swift`);
  - VFS inside LC had its own bug, fixed in April 2026 (lara issue #85);
  - the only advantage of the guest route is that it needs no 7-day renewal (it runs under LC's signature).
- **3-App Bypass is an xattr edit**: a refresh/reinstall restores the xattr, so after each renewal cycle the bypass must be re-run (refresh 3 → bypass → refresh the next batch). SideStore's "Disable App Limit" toggle only stops SideStore from blocking the install; it does not replace the lara bypass.

## Persistence

- The exploit state is not persistent: after every reboot, re-launch lara and run **Run Exploit** -> **Initialize System** again.
- A free Apple ID signature expires after 7 days (Sideloadly refresh interval 96 h). After expiry lara will not launch until it is re-signed; leaving Sideloadly running with the device connected lets it auto-refresh.
- A free Apple ID allows 10 app IDs per week; Sideloadly showed 10/10 remaining at install time.
- lara logs to `Documents/lara.log` inside its own app container (kernel base, offsets, exploit steps); that file is local-only.

## Local-only state (never commit)

- `%APPDATA%\Sideloadly\sessions.json` - Apple ID session, GSA token, anisette data.
- `%LOCALAPPDATA%\Sideloadly\installations.db` - install records (account, device UDID, team id, bundle id).
- `%LOCALAPPDATA%\Sideloadly\account-appids.json` - account quota.
- The IPA binaries themselves.

## Files

- `files/sideload-notes.txt` - sanitized record of the install (no account, UDID, team id or tokens).
- `files/launch_lara.ps1` - launch lara for a given UDID and bundle id.
