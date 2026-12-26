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

Five stale `true` values in `com.apple.chronod.plist`:

```
DisablePlaceholders = true
DisableSnapshots    = true
DisableTimelines    = true
disableAnimations   = true
DisableLiveActivities = true
```

These are the tri-state "Stop Widget Placeholders / Snapshots / Timelines / Animations / Live Activities" switches. They had been written by an earlier apply and were not part of the current `AutoSave` selection (there they were `enabled = false`, `value = null`). GoldenNugget leaves existing plist keys untouched when a tri-state tweak is not active, so re-applying the visible selection never rewrote them. GoldenNugget's own warning for the related "Stop Saving Widget Images" switch says widgets may appear blank, outdated or drawn incorrectly; with all five flags set, every widget becomes a shell.

The `Daemons` block was checked and ruled out: after clearing the five chronod flags, the original 173-of-181 daemon-disabled selection (and all 30 original tweaks) was re-applied and the widgets stayed normal (re-verified 16:54 and 16:56 on 2026-12-26). The daemon selection is kept exactly as the original config.

## Fix

Corrections on top of the original selection:

| Change | Tweak(s) | Why |
|---|---|---|
| Turned off | `SBChamoisWindowingEnabled` | Restores the Full Screen / Windowed / Stage Manager picker. |
| Forced to `false` | `DisablePlaceholders`, `DisableSnapshots`, `DisableTimelines`, `disableAnimations`, `DisableLiveActivities` | A tri-state tweak must be active with value `false` for GoldenNugget to write `false` over the stale `true` keys. |

Everything else is unchanged from the original selection: the other 29 enabled tweaks (including `SBIgnoreMinimumRequiredSDKVersionForWidgets`), and the `Daemons` block with its original 173 of 181 entries disabled. The corrected export is [`files/goldennugget-corrected-preset.yaml`](files/goldennugget-corrected-preset.yaml).

## Verification

After applying the corrected preset and rebooting (DDI remounted afterwards):

- Widgets render with live data: Weather 11 °C, Calendar December, Batteries 100 % / 45 % / 81 %, Screen Time 6 h 46 min. The value updates after unlocking again.
- Settings → マルチタスクとジェスチャ (Multitasking & Gestures): フルスクリーンアプリ (Full Screen Apps) is checked; ウィンドウ表示アプリ (Windowed Apps) and ステージマネージャ (Stage Manager) are selectable.
- `SBChamoisWindowingEnabled = false` in Managed Preferences; all five chronod keys are `false`; `Daemons` still has 173 of 181 entries disabled, as in the original selection.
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
- The daemon selection is unchanged, so there is nothing to roll back there.

## What did not work

- Re-enabling every daemon (an early, over-broad attempt) did not restore widgets — the stale chronod flags still suppressed every timeline. That attempt was reverted; the original 173-daemon selection is intact and works.
- Re-applying the current `AutoSave` selection did not clear the chronod flags, because the five tri-state entries were inactive and therefore not written.
- `GoldenNugget.exe reset --springboard` failed with `BackupError: restore failed, device error code 1`; it is not a usable shortcut for this state.

## Notes

- `WatchOSCompatibility` in the preset carries GoldenNugget's fixed placeholder UUIDs (the tweak factory's own values), not device identifiers.
- The preset header keeps only the model (`iPad8,3`) and OS version (`iPadOS 26.7.5`); no UDID, Apple Account or backup path is included.

## Files

- [`files/goldennugget-corrected-preset.yaml`](files/goldennugget-corrected-preset.yaml) — GoldenNugget v3 preset export of the corrected selection (35 enabled entries: 34 tweaks + `Daemons`; 173 of 181 daemons disabled).
- [`files/changes.md`](files/changes.md) — human-readable diff against the original selection.
