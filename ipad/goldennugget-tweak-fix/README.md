# GoldenNugget iPad fixes: blank widgets, Stage Manager, hidden apps, TIM black screen, Screen Time

**Device / OS:** iPad Pro 11-inch (`iPad8,3`), iPadOS 26.7.5 (23H250). Model and OS only; identifiers omitted.
**GoldenNugget:** 10.1.1 → 10.2（2026-12-29）
**Final preset (2026-12-27 18:00):** [files/goldennugget-corrected-preset.yaml](files/goldennugget-corrected-preset.yaml) - 168 of 181 daemons disabled. Must stay enabled: `com.apple.UsageTrackingAgent`, `com.apple.coreduetd`, `com.apple.biomed`, `com.apple.duetexpertd` (hidden-app fix), `com.apple.geod` (Weather widget). `com.apple.biomesyncd` stays disabled.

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

- Upstream gap: GoldenNugget 10.1.1 does not document this side effect. Its UI calls `DuetExpert` "Disable Activity Prediction Helper"; the description only says "Interrupts activity-based suggestions and background task scheduling." The in-repo daemon audit only checks boot stability. Filed upstream as GoldensHQ/GoldenNugget issue #108 (2026-12-26, by Emilelu): https://github.com/GoldensHQ/GoldenNugget/issues/108 — Screen Time addendum appended as a comment: https://github.com/GoldensHQ/GoldenNugget/issues/108#issuecomment-8101994020 (title updated to include the Screen Time addendum, 2026-12-27)
- `WatchOSCompatibility` in the preset carries GoldenNugget's fixed placeholder UUIDs (the tweak factory's own values), not device identifiers.
- The preset header keeps only the model (`iPad8,3`) and OS version (`iPadOS 26.7.5`); no UDID, Apple Account or backup path is included.

## 2026-12-27 follow-up: Screen Time stopped counting

`com.apple.UsageTrackingAgent` was included in the original Daemons selection (`true` = disabled) and left disabled in the corrected preset. Verified on-device 02:23: `dvt proclist` has 512 processes — `ScreenTimeAgent` (pid 201), `chronod` and `duetexpertd` are running, but `UsageTrackingAgent` is absent (0 matches). `ClearScreenTimeAgentPlist` is disabled (`enabled: false`), so it is not the cause. Re-enabled in the preset (`false`); applied 2026-12-27 02:29 via `ipad-screentime-fix-2026-12-27`. After reboot and unlock, `dvt proclist` shows `UsageTrackingAgent` pid 273 — verified running — alongside ScreenTimeAgent pid 219 and chronod pid 106. With this change the corrected preset has 171 of 181 daemons disabled.

Still not counting after that. Next candidate: `com.apple.coreduetd` (GoldenNugget group description: "Disable CoreDuet (Battery/Usage Statistics)"). Set `false` in preset; applied 2026-12-27 02:51 via `ipad-screentime-fix-v2-2026-12-27`; post-reboot `dvt proclist` shows coreduetd pid 152, UsageTrackingAgent pid 312, ScreenTimeAgent pid 217. Result: no change — other devices' usage is visible but iPad local usage still not counted (iCloud sync OK, local path broken). Next candidate `com.apple.biomesyncd` -> false, applied 02:57 via `ipad-screentime-fix-v3-2026-12-27`; post-reboot biomesyncd pid 199, coreduetd 152, UsageTrackingAgent 322, ScreenTimeAgent 214. Result: no change, also toggling App & Website Activity off/on did not help. Finally applied v4 (`goldennugget-screentime-fix-v4-all-daemons.yaml`, 03:08) which re-enables all 181 daemons to stock: user confirms Screen Time starts counting. So the cause is another daemon still in the disabled set — not UsageTrackingAgent/CoreDuet/Biomesyncd alone. Keep all daemons at stock for now; exact culprit still needs bisection.

## 2026-12-27 follow-up: upstream docs/issues

Upstream docs/issues do not name the exact remaining culprit, but they narrow the path. Nugget issue [#828](https://github.com/leminlimez/Nugget/issues/828) reports the fix for Screen Time damage: leave `UsageTrackingAgent` and `ScreenTimeAgent` on default, then enable the option to clear `ScreenTimeAgent.plist`. GoldenNugget issues [#20](https://github.com/GoldensHQ/GoldenNugget/issues/20) and [Nugget #584](https://github.com/leminlimez/Nugget/issues/584) report Screen Time / usage toggles causing freezes and failed re-enable. Current GoldenNugget source (`daemons_tweak.py`, `additional_daemon_controls.py`) lists `screentimeagent` / `screentimed` as directly "Disrupts Screen Time tracking and limits", but neither is present in this iPad's 181-entry preset. Source also classifies `UsageTrackingAgent`, `CoreDuet`, `biomesyncd`, `biomed`, `proactiveeventtrackerd`, `DuetHeuristic`, and `DuetExpert` as analytics/activity/suggestion data paths. Since UsageTrackingAgent/CoreDuet/biomesyncd were already re-enabled without effect, the next documented-narrow candidates are `com.apple.biomed`, `com.apple.proactiveeventtrackerd`, and `com.apple.DuetHeuristic-BM` / `.Baseband`.

## Files

- [`files/goldennugget-corrected-preset.yaml`](files/goldennugget-corrected-preset.yaml) — FINAL corrected selection after 2026-12-27 Screen Time follow-up (35 enabled entries: 34 tweaks + `Daemons`; 169 of 181 daemons disabled; see v11).
- [`files/changes.md`](files/changes.md) — human-readable diff against the original selection.

## 2026-12-27 bisection result: culprit = com.apple.biomed

Bisection after v4 all-stock success (user reports each step): v5 disabled biomed + proactiveeventtrackerd + DuetHeuristic-BM + DuetHeuristic-BM.Baseband -> Screen Time stopped. v6 re-enabled DuetHeuristic pair, left biomed + proactiveeventtrackerd disabled -> still stopped. v7 re-enabled proactiveeventtrackerd, left only com.apple.biomed disabled -> still stopped. Therefore com.apple.biomed is the culprit: disabling it alone stops Screen Time local recording. Re-applied v4 (181/181 daemons enabled) to restore counting; do not disable com.apple.biomed in future presets.

## 2026-12-27 v8: restore previous daemon disables except biomed

After biomed was identified, restored the previous daemon-disable set (goldennugget-corrected-preset.yaml baseline: 169 disabled) with only com.apple.biomed set to false (not disabled) and biomesyncd left enabled -> v8 has 168 of 181 disabled. Applied 03:41 via ipad-screentime-fix-v8-2026-12-27; user confirms Screen Time is still counting. This confirms com.apple.biomed is the only blocker among the restored set. biomesyncd does not need to be enabled for seeing other devices' usage: at 02:55 (v2) other devices' time was visible while biomesyncd was still disabled.

## 2026-12-27 v9/v10: coreduetd is required; duetexpertd and biomesyncd are safe to disable

v9 = v8 with coreduetd + duetexpertd + biomesyncd set to true (disabled) -> user: iPad stopped counting. v10 = v9 but coreduetd false (re-enabled), duetexpertd and biomesyncd still disabled -> user: counting restored. Therefore coreduetd is a second required daemon for Screen Time local recording; duetexpertd and biomesyncd are not required by Screen Time.

v10 was an intermediate test, not the final state: leaving duetexpertd disabled re-breaks the hidden-app bug above. v11 = v10 with duetexpertd false (re-enabled), biomesyncd stays disabled -> FINAL: 169 of 181 daemons disabled. Must stay enabled: UsageTrackingAgent, coreduetd, biomed, duetexpertd; biomesyncd stays disabled. Applied 2026-12-27 03:52 via ipad-screentime-fix-v11-2026-12-27; goldennugget-corrected-preset.yaml was overwritten to v11.


## 2026-12-27 Weather widget: com.apple.geod

After v11 (169/181 disabled), the Home Screen Weather widget showed ““天气” は使用不可”. weatherd / WeatherWidget / locationd were running; `com.apple.geod` (`Disable Maps Background Service`) was still disabled (true). v12 = v11 with `com.apple.geod: true -> false`; applied and user confirms the Weather widget recovered. So `com.apple.geod` must stay enabled too. v12 final: 168/181 daemons disabled; must stay enabled: UsageTrackingAgent, coreduetd, biomed, duetexpertd, geod.


## 2026-12-27 IKEv2 VPN: com.apple.racoon

GoldenNugget had `com.apple.racoon` (VPN group) set to true (disabled) — this is the IKEv2/IPsec VPN daemon. Found when checking which daemons could block IKEv2. v13 = v12 with `com.apple.racoon: true -> false`; applied 18:37 via `ipad-vpn-ikev2-fix-v13-2026-12-27` (dry-run first: 1 change, then 0 after apply). v13 final: 167/181 daemons disabled; must stay enabled: UsageTrackingAgent, coreduetd, biomed, duetexpertd, geod, racoon.

## 2026-12-29 GoldenNugget 10.2 — what is new

10.2 adds 97 daemons (205 → 302) and 3 tweak entries (incl. new Section.SUPERVISION): [goldennugget-10.2-whats-new.md](goldennugget-10.2-whats-new.md)；安全可调清单 [goldennugget-10.2-safe-daemons.txt](goldennugget-10.2-safe-daemons.txt).

2026-12-29 15:01 已应用 v14（[files/goldennugget-10.2-safe65-v14-2026-12-29.yaml](files/goldennugget-10.2-safe65-v14-2026-12-29.yaml)）：v13 + 65 个新安全 daemon 全部设为 disabled（Daemons 246 项：232 true / 14 false）。apply 成功并重启；post-apply dry-run：ready=true、changes=0、entries=280。10.2 的 apply 初次报 `restore failed (device error code 1)`（10.1.1 也复现），关闭「查找我的 iPad」后成功。

## 2026-12-29 10.2 apply 的副作用：iOS 26 整份覆盖 preference plist

用户反馈：每次 GoldenNugget apply 后系统时间被改回 24 小时制、键盘设置被改掉、每周第一天被重置为周日。根因：10.2 的 iOS 26.x apply 走 plain sparse restore；tweak_compiler 用 `plistlib.dumps(values)` 拼出只含该 tweak 写入 key 的整份文件，直接覆盖设备上的同名 plist。只有 iOS 27 的 `_prepare_preference_merges` 会读 baseline 合并，iOS 26 分支没有 baseline merge（10.1.1 相同）。v14 的 `plist_writers` 中写公共 plist 的 tweak：`.GlobalPreferences.plist` ← `IgnoreSolariumLinkedOnCheck`、`DisableSearchingWebsites`；`com.apple.Preferences.plist` ← `AppAndAccessoryAnalyticsAllowedRemoval`；`com.apple.keyboard.ContinuousPath.plist` ← `KeyboardContinuousPathEnabled`。backup_cache/master 里 `com.apple.Preferences.plist` 只剩 250 B / 1 key，`.GlobalPreferences.plist` 只剩 287 B / 7 key（其它 key 被抹掉，24 小时制/键盘/周起始日随之丢失）。规避：把上述 tweak 设为 not used 再 apply；否则每次 apply 会再次重置这三项设置。

## 2026-12-29 修复验证：iOS 26 apply 合并 baseline（不设 Not Used）

成功保留三项设置的方案（用户确认 24 小时制、键盘、周起始日都保留）：

- 用 `pymobiledevice3 backup2 backup ... --only-regex ...` 抓当前偏好设置 baseline；按 `sha1(location.value).plist` 映射到 `D:/Files/Projects/gn102_pref_baseline/mapped`（16 个文件，含 HomeDomain `.GlobalPreferences.plist` 14 keys：`AppleICUForce12HourTime`、`AppleFirstWeekday`、`AppleKeyboards`；ManagedPreferences `.GlobalPreferences.plist` 11 keys；`com.apple.Preferences.plist` 139 keys）。
- 给 `gn102_repo/src/controllers/tweak_compiler.py` 加 `_merge_preference_baseline`：iOS < 27 且未发生 keyed removal 时，写回前把 tweak values 深度合并进 baseline；普通 plist、managed/native `.GlobalPreferences` 三处都应用。补丁：[files/goldennugget-10.2-ios26-preference-merge.patch](files/goldennugget-10.2-ios26-preference-merge.patch)。
- 用 10.2 源码入口（system Python 3.14 + simpleidevice 1.4.3）带 `GN102_PREF_BASELINE` 环境变量 apply：成功并重启；LastApply 仍为 280 entries、Daemons 232/246 true；用户确认 24 小时制、键盘、周起始日未重置。
- 注意：baseline 是快照；下次 apply 前若改过设置，先重新抓一份 baseline。只适用于本地源码入口（打包的 exe 无此补丁）。

