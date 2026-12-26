# FilzaJailed27 through SideStore (strip entitlements, zsign)

Installing FilzaJailed27 (DarkSword build) **directly through SideStore** so SideStore manages it and Refresh All Apps renews it. With a free Apple Account, SideStore refuses the stock IPA with `AppleDeveloperError 3014 — The provided app group is invalid`; re-signing it with a minimal entitlement set on the PC fixes that.

Tested 2026-12-26:

- iPhone 12 mini (`iPhone13,1`) — iOS 18.7 (target of the install)
- Windows 10/11 x64; zsign **1.1.3** (Windows build)
- FilzaJailed27 **3.2** (bundle id `com.34306.filza5`, Filza 5.0.1, injected `FilzaApplySandboxExt.dylib`)
- SideStore inside the LiveContainer+SideStore build — [../sideload-lc-sidestore/README.md](../sideload-lc-sidestore/README.md)

## Why the stock IPA fails on SideStore

- The main executable's XML entitlements are only three keys (`application-identifier`, `com.apple.developer.team-identifier`, `get-task-allow`).
- `Payload/Filza.app/helpers/FilzaHelper` and `helpers/FilzaWebDAVServer` each carry 80+ entitlements (`platform-application`, `com.apple.private.security.storage.AppDataContainers`, dozens of `com.apple.rootless.storage.*`, …), and the main executable's DER entitlements blob carries `com.apple.security.application-groups` = `com.tigisoftware.sharedfiles`.
- SideStore reads those entitlements when it signs; the invalid app group makes it fail with 3014 before anything is installed (upstream report: SideStore issue #1245; maintainer answer: use a developer / self-signed certificate — FilzaJailedDS issue #32).

Re-signing the IPA with a minimal entitlement set strips all of that; the sandbox escape itself is the injected dylib, not the entitlements.

## 1. Re-sign the IPA on the PC

Download `FilzaJailed27.ipa` from <https://github.com/34306/FilzaJailed27/releases> (3.2 used here) and zsign from <https://github.com/zhlynn/zsign/releases> (`zsign-windows-x64.zip`).

[`files/minimal-entitlements.plist`](files/minimal-entitlements.plist):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>get-task-allow</key>
	<true/>
</dict>
</plist>
```

```
zsign -a -e minimal-entitlements.plist -o FilzaJailed27-3.2-stripped.ipa FilzaJailed27-3.2.ipa
```

What zsign does here: ad-hoc signature (`-a`), replaces the entitlements of **every** Mach-O in the bundle — main executable, `helpers/FilzaHelper`, `helpers/FilzaWebDAVServer`, the dylibs — with the one-key plist, and regenerates the DER entitlements blob from it. It keeps the injected dylib load command (`FilzaApplySandboxExt.dylib`) intact.

Verify before installing: parse the code signature of `Payload/Filza.app/Filza` and both helpers — each XML entitlements blob should contain only `get-task-allow`, and the main binary should still reference `FilzaApplySandboxExt.dylib`.

## 2. Install through SideStore

Serve the stripped IPA from the PC (iPhone and PC on the same Wi-Fi):

```
python -m http.server 8765 --bind 0.0.0.0 --directory <folder-with-ipa>
```

Allow TCP 8765 in Windows Firewall, then open this in iPhone Safari:

```
sidestore://install?url=http%3A%2F%2F<PC-IP>%3A8765%2FFilzaJailed27-3.2-stripped.ipa
```

SideStore opens its install dialog, downloads the IPA and signs it with the Apple Account, then installs. If the `sidestore://` scheme does not react (the LiveContainer build registers the scheme on the LC host; the built-in SideStore is reached through it), fall back to: open `http://<PC-IP>:8765/FilzaJailed27-3.2-stripped.ipa` in Safari → download → Save to Files → SideStore → My Apps → **+** → pick the IPA.

The install lands as a normal SideStore app: it shows in My Apps and is refreshed by Refresh All Apps (7-day provisioning profile), same as any other direct install.

## Caveats

- Helpers lose their entitlements, so the WebDAV server and the root-helper features are expected to be dead; the file manager itself (injected dylib) works.
- First launch: wait ~60 s, then pull to refresh in Filza (upstream note for the injected build).
- Do not install as a LiveContainer guest — FilzaJailedDS as a guest crashes, and one report says it takes the phone down (FilzaJailedDS issue #14).
- The kernel exploit can panic like lara's; keep backups.
- A SideStore refresh re-signs with the stripped entitlements from the IPA, so the 3014 does not come back.

## Local-only state (never commit)

- The IPA binaries (stock and stripped), zsign, and the PC's HTTP server.
- Pairing files, Apple Account data, signing certificates / profiles.

## Files

- [`files/minimal-entitlements.plist`](files/minimal-entitlements.plist) — the one-key entitlements plist fed to `zsign -e`.
