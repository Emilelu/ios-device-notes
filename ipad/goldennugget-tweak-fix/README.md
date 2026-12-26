# GoldenNugget: blank widgets and a locked Stage Manager

**Device / OS:** iPad Pro 11-inch (`iPad8,3`), iPadOS 26.7.5 (23H250). Model and OS only; identifiers omitted.
**GoldenNugget:** 10.1.1

## Symptom

After applying a large GoldenNugget selection (30 registry tweaks plus the `Daemons` block), the iPad showed two independent regressions:

- Every home-screen widget rendered as an empty frame. Weather, Calendar, Batteries and Screen Time had no values.
- Settings → マルチタスクとジェスチャ (Multitasking & Gestures) no longer offered a usable Full Screen mode, and Stage Manager could not be turned off. The window-mode picker did not behave.

## Root cause

### Stage Manager / full screen

`SBChamoisWindowingEnabled` ("iPad Window Mode") was enabled. It turns on an internal window-manager mode and breaks the normal three-way picker: Full Screen Apps / Windowed Apps / Stage Manager. Setting the key to `false` restores the picker.

### Blank widgets

Two leftovers were stacked on top of each other:

1. **The `Daemons` block had disabled 173 of 181 launch daemons.** That list included the data sources the widgets need:
   - `com.apple.UsageTrackingAgent` — Screen Time usage data
   - `com.apple.coreduetd`, `com.apple.duetexpertd`, `com.apple.proactiveeventtrackerd` — widget suggestions and refresh scheduling
   - `com.apple.geod` — location data used by Weather/Maps
   - `com.apple.batteryintelligenced` — battery widget telemetry

   With those stopped, SpringBoard still draws the widget frames but nothing feeds them.

2. **Five stale `true` values in `com.apple.chronod.plist`.** The device had:

   ```
   DisablePlaceholders = true
   DisableSnapshots    = true
   DisableTimelines    = true
   disableAnimations   = true
   DisableLiveActivities = true
   ```

   These are the tri-state "Stop Widget Placeholders / Snapshots / Timelines / Animations / Live Activities" switches. They had been written by an earlier apply and were not part of the current `AutoSave` selection (there they were `enabled = false`, `value = null`). GoldenNugget leaves existing plist keys untouched when a tri-state tweak is not active, so re-applying the visible selection never rewrote them. GoldenNugget's own warning for the related "Stop Saving Widget Images" switch says widgets may appear blank, outdated or drawn incorrectly; with all five flags set, every widget becomes a shell.

## Fix

Corrections on top of the original selection:

| Change | Tweak(s) | Why |
|---|---|---|
| Turned off | `SBChamoisWindowingEnabled` | Restores the Full Screen / Windowed / Stage Manager picker. |
| Turned off | `SBIgnoreMinimumRequiredSDKVersionForWidgets` | Defensive; keeps the widget compatibility check active while the widget stack is being restored. |
| All daemons re-enabled | `Daemons` (181 values set to `false`; 173 previously `true`) | Bulk-disabling system daemons is not safe: it removes widget data providers and other core services. |
| Forced to `false` | `DisablePlaceholders`, `DisableSnapshots`, `DisableTimelines`, `disableAnimations`, `DisableLiveActivities` | A tri-state tweak must be active with value `false` for GoldenNugget to write `false` over the stale `true` keys. |

Kept unchanged from the original selection: the remaining 28 tweaks (Liquid Glass, resizable iPhone apps, sidebar, camera prewarm, AirDrop/AirPlay, tab bar, search/Spotlight options, screenshots, Siri suggestions, keyboard, and the Apple Watch version check). The corrected export is [`files/goldennugget-corrected-preset.yaml`](files/goldennugget-corrected-preset.yaml).

## Verification

After applying the corrected preset and rebooting (DDI remounted afterwards):

- Widgets render with live data: Weather 11 °C, Calendar December, Batteries 98 % / 86 % / 81 %, Screen Time 3 h 17 min. The value updates after unlocking again.
- Settings → マルチタスクとジェスチャ (Multitasking & Gestures): フルスクリーンアプリ (Full Screen Apps) is checked; ウィンドウ表示アプリ (Windowed Apps) and ステージマネージャ (Stage Manager) are selectable.
- `SBChamoisWindowingEnabled = false` in Managed Preferences; all five chronod keys are `false`.
- The device offers the three display modes again after a reboot, not just in the current session.

## Reproduction

1. Copy [`files/goldennugget-corrected-preset.yaml`](files/goldennugget-corrected-preset.yaml) to the Windows host.
2. Import and load it:

   ```
   GoldenNugget.exe preset import files\goldennugget-corrected-preset.yaml --name ipad-corrected
   GoldenNugget.exe preset load ipad-corrected
   GoldenNugget.exe apply --udid <UDID>
   ```

3. Expect the usual GoldenNugget sequence: protective backup, restore, reboot. Find My must be off for the restore (GoldenNugget will ask); turn it back on afterwards at Settings → Apple Account → Find My → Find My iPad.
4. After the reboot, remount the DDI before using `pymobiledevice3` HID/screenshot commands:

   ```
   python -m pymobiledevice3 mounter auto-mount --udid <UDID>
   ```

5. Check a widget page and Settings → Multitasking & Gestures.

## Rollback

- Re-enable `SBChamoisWindowingEnabled` to return to the window-mode behaviour. This re-breaks the Full Screen / Stage Manager picker, so it is not recommended on this iPad.
- If the five chronod flags are set back to `true`, widgets return to empty shells. To clear them again, set each tri-state tweak to an explicit `false` and apply; merely turning the switches off is not enough because disabled tri-state tweaks do not write to the device.
- Re-disabling daemons is possible from the `Daemons` tab, but keep at least `UsageTrackingAgent`, `coreduetd`, `duetexpertd`, `proactiveeventtrackerd`, `geod`, `batteryintelligenced`, and the other widget-related services enabled. The previous 173-daemon selection is not a safe debloat profile.

## What did not work

- Re-enabling the daemons alone did not restore widgets; the stale chronod flags still suppressed every timeline.
- Re-applying the current `AutoSave` selection did not clear the chronod flags, because the five tri-state entries were inactive and therefore not written.
- `GoldenNugget.exe reset --springboard` failed with `BackupError: restore failed, device error code 1`; it is not a usable shortcut for this state.

## Notes

- `WatchOSCompatibility` in the preset carries GoldenNugget's fixed placeholder UUIDs (the tweak factory's own values), not device identifiers.
- The preset header keeps only the model (`iPad8,3`) and OS version (`iPadOS 26.7.5`); no UDID, Apple Account or backup path is included.

## Files

- [`files/goldennugget-corrected-preset.yaml`](files/goldennugget-corrected-preset.yaml) — GoldenNugget v3 preset export of the corrected selection (34 enabled entries: 33 tweaks + `Daemons`).
- [`files/changes.md`](files/changes.md) — human-readable diff against the original selection.
