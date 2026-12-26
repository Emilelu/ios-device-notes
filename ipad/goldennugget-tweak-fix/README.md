# GoldenNugget iPad fixes: blank widgets, Stage Manager, hidden apps, TIM black screen

**Device / OS:** iPad Pro 11-inch (`iPad8,3`), iPadOS 26.7.5 (23H250). Model and OS only; identifiers omitted.
**GoldenNugget:** 10.1.1

## Symptom

After applying a large GoldenNugget selection (30 registry tweaks plus the `Daemons` block), the iPad showed several regressions:

- Every home-screen widget rendered as an empty frame. Weather, Calendar, Batteries and Screen Time had no values.
- Settings → マルチタスクとジェスチャ (Multitasking & Gestures) no longer offered a usable Full Screen mode, and Stage Manager could not be turned off. The window-mode picker did not behave.
- After the original daemon selection was restored, hiding an app (bilibili) still left its icon in App Library → その他, and 取消隐藏 stayed stuck in the 非表示 folder.
- Opening TIM (com.tencent.tim) produced a black screen. The process was running (PID present) and there was no crash report.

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

The `Daemons` block was not the cause of the widget issue: after clearing the five chronod flags, the original 173-of-181 daemon-disabled selection was re-applied and the widgets stayed normal (re-verified 16:54 and 16:56 on 2026-12-26). One daemon, however, does break hidden apps:

### Hidden apps still visible in App Library

With the original 173-daemon list restored, hiding bilibili (Hide and Require Face ID) left it listed in App Library → その他, and 取消隐藏 stayed stuck in the 非表示 folder. Bisection on the `Daemons` block isolated one culprit: **`com.apple.duetexpertd`** (GoldenNugget's "DuetExpert" group). With only `com.apple.duetexpertd` left enabled and the other 172 original disables kept, hiding and unhiding behave normally; disabling it again reproduces the leak. No other daemon in the list is involved.

### TIM opens to a black screen

`IgnoreSolariumLinkedOnCheck` ("Glass in Older Apps") was enabled. Its description is "Skips the check for whether an app was built for the new glass design." With it on, TIM (an app not built for the new design) opened to a black screen while its process stayed alive (PID present, no crash report). Setting `com.apple.SwiftUI.IgnoreSolariumLinkedOnCheck` to false and rebooting restores TIM immediately. The other two enabled glass tweaks (`SwiftUIGlassAppearanceAdjustments`, `SwiftUIGlassTransitionAdjustments`) do not need to be touched.

## Fix

Corrections on top of the original selection:

| Change | Tweak(s) | Why |
|---|---|---|
| Turned off | `SBChamoisWindowingEnabled` | Restores the Full Screen / Windowed / Stage Manager picker. |
| Set to `false` | `IgnoreSolariumLinkedOnCheck` | TIM (older app) opens to a black screen while this skips the glass-design check; setting its value false restores TIM. |
| Re-enabled | `com.apple.duetexpertd` (DuetExpert group) | The only daemon that breaks app hiding: with it disabled, hidden apps stay in App Library → その他 and 取消隐藏 stays stuck. Keep the other 172 original daemon disables. |
| Forced to `false` | `DisablePlaceholders`, `DisableSnapshots`, `DisableTimelines`, `disableAnimations`, `DisableLiveActivities` | A tri-state tweak must be active with value `false` for GoldenNugget to write `false` over the stale `true` keys. |

Everything else is unchanged from the original selection: the other 29 enabled tweaks (including `SBIgnoreMinimumRequiredSDKVersionForWidgets`), and 172 of the original 173 daemon disables (all except `com.apple.duetexpertd`). The corrected export is [`files/goldennugget-corrected-preset.yaml`](files/goldennugget-corrected-preset.yaml).

## Verification

After applying the corrected preset and rebooting (DDI remounted afterwards):

- Widgets render with live data: Weather 11 °C, Calendar December, Batteries 100 % / 45 % / 81 %, Screen Time 6 h 46 min. The value updates after unlocking again.
- Settings → マルチタスクとジェスチャ (Multitasking & Gestures): フルスクリーンアプリ (Full Screen Apps) is checked; ウィンドウ表示アプリ (Windowed Apps) and ステージマネージャ (Stage Manager) are selectable.
- Hidden app: with `com.apple.duetexpertd` enabled, bilibili → 隐藏并需要面容 ID goes to 非表示 and no longer appears in App Library → その他; 取消隐藏 returns it normally. With it disabled again the app reappears in その他.
- TIM: after `IgnoreSolariumLinkedOnCheck` is set to false and the device reboots, TIM launches normally (no black screen).
- `SBChamoisWindowingEnabled = false` in Managed Preferences; all five chronod keys are `false`; `Daemons` has 172 of 181 entries disabled (com.apple.duetexpertd is enabled).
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
- Re-disabling `com.apple.duetexpertd` re-breaks hiding (hidden apps stay in その他; 取消隐藏 stays in 非表示) — do not. The other 172 original daemon disables are unchanged.

## What did not work

- Re-enabling every daemon (an early, over-broad attempt) did not restore widgets — the stale chronod flags still suppressed every timeline. That attempt was reverted; the original 173-daemon selection was restored except for the one hidden-app culprit.
- Re-applying the current `AutoSave` selection did not clear the chronod flags, because the five tri-state entries were inactive and therefore not written.
- `GoldenNugget.exe reset --springboard` failed with `BackupError: restore failed, device error code 1`; it is not a usable shortcut for this state.

## Notes

- Upstream gap: GoldenNugget 10.1.1 does not document this side effect. Its UI calls `DuetExpert` "Disable Activity Prediction Helper"; the description only says "Interrupts activity-based suggestions and background task scheduling." The in-repo daemon audit only checks boot stability. No existing issue found in GoldensHQ/GoldenNugget for duetexpertd / hidden apps — worth reporting upstream.
- `WatchOSCompatibility` in the preset carries GoldenNugget's fixed placeholder UUIDs (the tweak factory's own values), not device identifiers.
- The preset header keeps only the model (`iPad8,3`) and OS version (`iPadOS 26.7.5`); no UDID, Apple Account or backup path is included.

## Files

- [`files/goldennugget-corrected-preset.yaml`](files/goldennugget-corrected-preset.yaml) — GoldenNugget v3 preset export of the corrected selection (35 enabled entries: 34 tweaks + `Daemons`; 172 of 181 daemons disabled).
- [`files/changes.md`](files/changes.md) — human-readable diff against the original selection.
