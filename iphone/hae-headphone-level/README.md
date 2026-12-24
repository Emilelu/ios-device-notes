# HAE: headphone level (dB) card missing after an iOS 26 backup restore

**Device / OS:** iPhone 12 mini (`iPhone13,1`), iOS 18.7 (22H20). Model and OS only; device identifiers are omitted.

## Symptom

After restoring an iOS 26 backup onto iOS 18.7, Control Center → Hearing no longer showed the `ヘッドフォン音量` (Headphone Level) card, so there was no live dB reading. AirPods Pro 2 connected and audio played normally; only the level card was missing.

## Root cause

`heard` (the daemon in `HearingCore.framework`) was crashing at launch, so nothing was publishing the headphone level. `dvt proclist` showed no `heard` process at all.

Seven crash reports from 2025-11-18 (`bug_type` 309, `EXC_CRASH` / `SIGABRT`, `consecutiveCrashCount` 14 → 20) all abort inside CoreData/CloudKit metadata migration while opening:

```
/private/var/mobile/Library/Accessibility/com.apple.personalaudio.sqlite
```

The top of the exception backtrace:

```
-[PFCloudKitMetadataModelMigrator checkForRecordMetadataZoneCorruptionInStore:error:]
-[PFCloudKitMetadataModelMigrator checkAndPerformMigrationIfNecessary:]
+[PFCloudKitMetadataModel checkAndRepairSchemaOfStore:withManagedObjectContext:error:]
-[PFCloudKitSetupAssistant _checkAndInitializeMetadata:]
-[NSCloudKitMirroringDelegate _performSetupRequest:]
__exceptionPreprocess
objc_exception_throw
abort() called
```

The store came from the iOS 26 backup. Its CloudKit metadata schema is incompatible with 18.7's CoreData, so `heard` aborts on every boot while initializing that store. That is why the Hearing panel stayed empty while the rest of the device worked.

Supporting observations:

- `PRAGMA integrity_check` returned `ok` — the file is not physically corrupt; it is a logical/schema incompatibility.
- `Z_PRIMARYKEY` contains duplicate entity names for `NSCKRecordZoneMetadata`, `NSCKRecordZoneMoveReceipt` and `NSCKRecordZoneQuery` — a leftover from a model migration. This is not conclusive on its own (other 18.7 stores show the same pattern), but this is the store `heard` opens at launch.
- A stackshot captured `heard` with a thread on `SQLQueue ... for com.apple.personalaudio.sqlite`.
- Static analysis of the dyld shared cache (`PADatabaseManager`, `HCDatabaseManager`) shows the store is opened with model `PersonalAudioSettings` and CloudKit container `com.apple.personalaudio`, and the path is built as `/var/mobile/Library/Accessibility/<container>.sqlite` — exactly the file in the crash stack. Notes: `files/dyld-notes.txt`.
- The backup metadata for that file changed on almost every boot — consistent with `heard` opening it, aborting, and being relaunched.

## Fix

Using lara's File Manager in SBX mode (full-disk read/write) on the device:

1. Navigate to `/private/var/mobile/Library/Accessibility/`.
2. Rename the three files out of the way:
   - `com.apple.personalaudio.sqlite` → `com.apple.personalaudio.sqlite.bak`
   - `com.apple.personalaudio.sqlite-shm` → `com.apple.personalaudio.sqlite-shm.bak`
   - `com.apple.personalaudio.sqlite-wal` → `com.apple.personalaudio.sqlite-wal.bak`
3. Reboot the device (`pymobiledevice3 diagnostics restart`, or reboot from the device). After it boots, re-mount the DDI ([DDI mount](../../shared/ddi-mount/README.md)) before any `dvt` command.
4. `heard` starts and creates a fresh store. Confirm with `dvt proclist` if needed.

No SQL repair or data surgery was involved; the rebuilt store uses the current model and repopulates through CloudKit.

## Result / final state

- `heard` is running (`dvt proclist` lists it).
- Control Center → Hearing shows the `ヘッドフォン音量` card with an `OK` badge, a live dB value and the 20/80/110 scale.
- Measured while playing: 49 dB → 50 dB within ~1 s; volume down one step → 44 dB, up one step → 48 dB.
- A second reboot kept `heard` running.
- The `.bak` copies were deleted after verification, so the device now contains only the live store.

## Other diagnostics checked

- A Preferences watchdog report (`bug_type` 509, 2025-11-18 22:23) records `Failed to terminate gracefully after 5.0s` and a launchd thread named `accessibility.heard throttled after SIGABRT` — heard had just aborted and launchd was throttling its relaunch.
- A stackshot (`bug_type` 288, reason `Potential CM database inconsistency, time jump`) captured `heard` on `SQLQueue ... for com.apple.personalaudio.sqlite`.
- Every local backup was iOS 18.7; their `DiagnosticReports` contained only the seven heard reports above — no panic, jetsam or spindump. Other crash directories on the device belong to third-party app containers and are unrelated.
- Timeline artifacts seen while checking (not the cause): `com.apple.healthd.plist.bak` carried `databaseObliterated` on 2025-11-18; `com.apple.health.shared.plist.bak` carried an OS update record from 2026-06-01, a trace of the 26 → 18.7 downgrade.

Live log channels were not usable on this host: `syslog live`, `os_trace_relay`, `crash ls` / `crash pull` and `crashreportcopymobile` were all rejected by usbmuxd (`Connect request ... Number 3`), including over the RSD userspace tunnel. Crash reports were read from a local backup's `Manifest.db` (`SysSharedContainerDomain-systemgroup.com.apple.osanalytics` → `DiagnosticReports`); process liveness was checked with `dvt proclist`.

## Lessons

- Establish the failure mode from evidence (crash reports, process liveness) before tuning any setting. The first hypothesis here (missing HAE keys) was wrong — the daemon was not running at all.
- A single good reading after a change is not proof: one measurement looked correct and was not reproducible. Repeat before declaring a fix.
- After two rounds with no progress, switch evidence sources instead of retrying the same knob.
- Reboot to test launch-time daemons; a process that survives a `kill` proves nothing about boot.

## What did not work (do not adopt)

- Tuning the coreaudio HAE accumulation keys (`fast2`–`fast10` variants): the card either stayed at 0 dB or froze. These files are not included here.
- Flipping `LiveHeadphoneLevelEnabled` in `com.apple.accessibility.heard.plist`: the key can be `true`, but the card cannot appear while `heard` crashes at launch. This was a wrong lead for this case.
- Restoring the old `.bak` store: it will re-introduce the crash.

## Reproduction

Prerequisites: a full-disk read/write file browser ([lara via Sideloadly](../../shared/sideload-lara/README.md), SBX mode), `pymobiledevice3` with a mounted DDI for `dvt` / `proclist` ([DDI mount](../../shared/ddi-mount/README.md)), and headphones (AirPods Pro 2 here).

1. Play audio and route the output to the headphones: Control Center → media widget → output button → AirPods.
2. Open Control Center → Hearing (ear icon).
   If the audio route is the iPhone speaker, the panel legitimately has no headphone-level card — route to headphones first.
3. The card should show `OK`, a dB number and the 20/80/110 scale.
4. Change volume by one step; the number should move within a moment.

## Rollback

- The pre-fix store is a CloudKit-metadata-incompatible artifact. Restoring it (or restoring it again from the iOS 26 backup) puts `heard` back into the crash loop. Not recommended.
- If you only need a clean state, delete the three live store files again and reboot — `heard` rebuilds them, which is the same operation as the fix.

## Files

- `files/heard-crash-stack.txt` — sanitized excerpt of a `heard` crash report (key fields and frames; identifiers removed).
- `files/personaudio-sqlite-notes.txt` — sanitized observations from the pre-fix store.
- `files/other-diagnostics-notes.txt` — sanitized notes on the Preferences watchdog report, the stackshot and the backup scan.
- `files/dyld-notes.txt` — sanitized findings from the dyld shared cache (store model, CloudKit container, path construction).
- `files/measure_headphone_level.py` — automation used to play audio, open the Hearing panel and sample screenshots while changing volume (sanitized; set `DEVICE_UDID`).
- [`shared/tools/device_ui.py`](../../shared/tools/device_ui.py) — small `pymobiledevice3` HID/screenshot helper used for taps, long-press, drags and screenshots (sanitized; set `DEVICE_UDID`).
- `files/hae-level-49db.jpg` — cropped Hearing panel showing the card at 49 dB.
- `files/hae-level-44db.jpg` — same card at 44 dB after one volume-down step.
