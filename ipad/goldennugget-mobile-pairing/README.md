# GoldenNugget Mobile pairing on iPadOS 26 (Remote Pairing record via idevice_pair)

Getting **GoldenNugget Mobile** (the on-device GoldenNugget, iOS 26+) through its setup on an iPad running iPadOS 26.x: the app pairs **with the device it runs on** over a loopback tunnel, using a pairing record in its `Documents`. On iPadOS 26 the only way to obtain that record is a computer; this note covers producing the right kind of record (Remote Pairing, not lockdown) and delivering it.

Tested 2026-12-26:

- iPad Pro 11-inch (`iPad8,3`) — iPadOS 26.7.5 (23H250)
- GoldenNugget Mobile **10.1.1**, installed directly with SideStore (bundle id on device: `com.goldenshq.goldennuggetmobile.<TEAM>`)
- Desktop GoldenNugget **10.1.2** (Windows x64) — only for reference, its helper is not usable for pairing right now
- **idevice_pair 1.2.0** (jkcoxson) — the tool that creates the record
- `pymobiledevice3` for the USB push

## Symptom

- GoldenNugget Mobile's setup wants a pairing record. **Pair Wirelessly** (device pairs with itself) is **iOS 27+ only** — on iPadOS 26 the app says "on iOS 26, use a file from a computer".
- Desktop GoldenNugget → iOS → **GoldenNugget Mobile Helper** → **Send Pairing File** produces a **classic lockdown record** (`DeviceCertificate` / `EscrowBag` / `HostCertificate` / `HostID` / `HostPrivateKey` / `RootCertificate` / `RootPrivateKey` / `SystemBUID` / `UDID` / `WiFiMACAddress`). Importing it fails: `PairingRecord.repairReason()` refuses lockdown records — "This is a classic lockdown pairing record. GoldenNugget on iOS 17+ needs a Remote Pairing record instead…".
- A pairing file exported for another device (e.g. the iPhone) is no use: the record is bound to the device it was made for.
- Note the app's minimum OS is 26.0 (`MinimumOSVersion`), so it cannot run on an iOS 18 device at all.

## Root cause (upstream)

- `b3f4894` (2026-11-03) made the desktop helper pair over the lockdown link with `RemotePairingLockdownService` and export a **Remote Pairing** record (`export_remote_pairing_file`), with the lockdown record only as a fallback.
- `8e860e4` (2026-12-11) switched the desktop to the **simpleidevice** backend: `export_remote_pairing_file()` now logs "RemotePairing export is not available on the simpleidevice backend", and the helper's `remote_pair` action falls back to `export_pairing_file()` → **lockdown record only**.
- The mobile app requires the Remote Pairing shape (`identifier`, `private_key`, `public_key`), so the helper's file is rejected.
- Reported upstream: [GoldensHQ/GoldenNugget #109](https://github.com/GoldensHQ/GoldenNugget/issues/109). (Mobile issue #8: a user with a jitterbugpair lockdown record was told "jitterbug not supported. use idevice_pair".)

## Fix: make the Remote Pairing record with idevice_pair

1. Download **idevice_pair** for Windows: <https://github.com/jkcoxson/idevice_pair/releases> (`idevice_pair--windows-x86_64.exe`).
2. Connect the iPad by USB, unlock it, tap **Trust**.
3. In idevice_pair: pick the iPad in the device dropdown → **Remote pairing** → **Create**.
   - It pairs over the lockdown link — no PIN, no Wi-Fi pairing.
4. Click **Validate** — expect **Works** (it opens a tunnel to the device).
5. **Save to file…** → save as `ipad-rppairing.mobiledevicepairing` (XML plist, ~500 bytes).

The record's keys: `identifier`, `private_key`, `public_key`, `alt_irk` — the shape `RPPairingFile` requires.

## Deliver the record to GoldenNugget Mobile

The app reads `<Documents>/pairingfile.mobiledevicepairing` **at launch** — close the app before writing, reopen it afterwards.

### A. Push over USB (no file transfer on the device)

Find the installed bundle id (SideStore appends the team suffix):

```
pymobiledevice3 apps list --udid <UDID>
```

Then push the file into the app's container:

```
pymobiledevice3 apps push --udid <UDID> com.goldenshq.goldennuggetmobile.<TEAM> \
  ipad-rppairing.mobiledevicepairing Documents/pairingfile.mobiledevicepairing
```

Verify by pulling it back and comparing the SHA-256:

```
pymobiledevice3 apps pull --udid <UDID> com.goldenshq.goldennuggetmobile.<TEAM> \
  Documents/pairingfile.mobiledevicepairing .\check.mobiledevicepairing
```

### B. Import in the app

Copy the file to the iPad (AirDrop / Files), open GoldenNugget Mobile → **Select Pairing File** → pick `ipad-rppairing.mobiledevicepairing`. (The app also accepts the file via Share → GoldenNugget.)

## Tunnel (required)

GoldenNugget Mobile's setup guide also requires a **loopback VPN** — **Clash Mi** with the app's loopback profile (same pattern as StikDebug). Turn the VPN on before opening the app; the pairing record alone is not enough.

## Verification

- GoldenNugget Mobile's setup: Pairing step shows **Pairing record in place**; the tunnel step is ready.
- The record is device-bound: if the iPad is wiped/re-paired, regenerate it with idevice_pair (the old file stops working).

## What did not work

- Desktop GoldenNugget 10.1.2 **Send Pairing File** (delivers a lockdown record; mobile app rejects it) — see upstream issue #109.
- **Pair Wirelessly** on iPadOS 26.7.5 — iOS 27+ only.
- Importing a pairing record exported for the iPhone — wrong device.

## Local-only state (never commit)

- The pairing record (`*.mobiledevicepairing`), the device UDID and the team suffix in the bundle id.
- idevice_pair.exe, GoldenNugget / GoldenNugget Mobile IPAs, Apple Account data.

## Files

- No committed files — the pairing record is a secret and stays local.
