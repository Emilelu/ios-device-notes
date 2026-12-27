# Corrected GoldenNugget selection

**Final state (2026-12-27 03:52):** 169 of 181 daemons disabled; must stay enabled: com.apple.UsageTrackingAgent, com.apple.coreduetd, com.apple.biomed, com.apple.duetexpertd (hidden-app fix); com.apple.biomesyncd stays disabled.

Original selection (2026-12-26): 30 registry tweaks + `Daemons` with 173 of 181 daemons disabled.

## Removed

| Tweak | Original | Why |
|---|---|---|
| `SBChamoisWindowingEnabled` | on | Turns on the hidden iPad window-manager mode; removes the normal Full Screen / Windowed / Stage Manager picker. |
| `IgnoreSolariumLinkedOnCheck` | on → set to `false` | "Glass in Older Apps" skips the glass-design check; TIM opens to a black screen while it is on. |

## Added as forced-off overrides

These five tri-state switches are active with value **false**, so GoldenNugget writes `false` over the stale `true` keys in `com.apple.chronod.plist`:

| Tweak | Value |
|---|---|
| `DisablePlaceholders` | false |
| `DisableSnapshots` | false |
| `DisableTimelines` | false |
| `disableAnimations` | false |
| `DisableLiveActivities` | false |

## Kept from the original selection

All other 28 enabled tweaks: `SBForceAllPhoneAppsToBeResizableOnPad`, `SBForceAllPhoneAppsToBeResizableOnResizableDisplays`, `SBDisableAutomaticMallocStackLogging`, `SBHomeSidebarIsPinned`, `SBHomeShouldShowLibraryEducationView`, `SBShouldShowWidgetIntroductionPage`, `SBCoverSheetPrewarmCameraOnSwipe`, `SBCoverSheetPrelaunchCameraOnSwipe`, `SBCoverSheetPrewarmCameraOnButtonTouch`, `SBCoverSheetPrelaunchCameraOnButtonTouch`, `SBIgnoreMinimumRequiredSDKVersionForWidgets`, `SBPIPInitiallyUsesMinimumPreferredContentSize`, `SBCoverSheetUseDefaultsValuesForCameraPrewarm`, `SBIgnoreSBUsesNetwork`, `WatchOSCompatibility`, `AirDropDisableTimeLimit`, `AirplaySupport`, `UseFloatingTabBar`, `DisableSearchingWebsites`, `SpotlightMetricsWriting`, `DisableMailSearchReceiver`, `AllowScreenShot`, `BlockAllAppSiriSuggestions`, `AppAndAccessoryAnalyticsAllowedRemoval`, `PersonalizedAdsDefaulted`, `SwiftUIGlassAppearanceAdjustments`, `SwiftUIGlassTransitionAdjustments`, `KeyboardContinuousPathEnabled`.

## Daemons

Original: 173 of 181 values `true` (disabled). Corrected: **172 of 181** — only `com.apple.duetexpertd` (DuetExpert group) is re-enabled; the other 172 original disables are kept. With `com.apple.duetexpertd` disabled, a hidden app (bilibili) stays listed in App Library → その他 and 取消隐藏 stays stuck in 非表示; with only that one enabled the hide/unhide flow works. Bisected from the 173 list (all enabled → a 6-group subset → DuetExpert group → one key; DuetHeuristic/CoreDuet counter-tests negative).

The `Daemons` block is not the cause of the widget issue (widgets stayed normal with the block restored once the chronod flags were cleared); this one daemon only affects the hidden-app path.

## 2026-12-27 follow-up — Screen Time

`com.apple.UsageTrackingAgent: true -> false`. Screen Time stopped counting; on-device `dvt proclist` shows ScreenTimeAgent (pid 201) / chronod / duetexpertd running but no UsageTrackingAgent. Re-enabled and applied 2026-12-27 02:29 (`ipad-screentime-fix-2026-12-27`); after reboot+unlock, UsageTrackingAgent pid 273 running. After this change: 171 of 181 daemons disabled.

Still not counting → next candidate `com.apple.coreduetd: true -> false` (GoldenNugget description "Disable CoreDuet (Battery/Usage Statistics)"), applied 2026-12-27 02:51 (`ipad-screentime-fix-v2-2026-12-27`). Post-reboot: coreduetd pid 152, UsageTrackingAgent pid 312, ScreenTimeAgent pid 217 running. No change (other devices visible, iPad local not). Next candidate `com.apple.biomesyncd: true -> false`, applied 02:57 (`ipad-screentime-fix-v3-2026-12-27`); post-reboot biomesyncd pid 199, coreduetd 152, UsageTrackingAgent 322, ScreenTimeAgent 214. No change, also toggling App & Website Activity did not help. Finally v4 (`goldennugget-screentime-fix-v4-all-daemons.yaml`, 03:08) re-enabled all 181 daemons to stock → user confirms Screen Time starts counting. Cause is another previously-disabled daemon; exact culprit needs bisection. Keep all daemons stock for now.

## 2026-12-27 bisection result: culprit = com.apple.biomed

v5 disabled biomed+proactiveeventtrackerd+DuetHeuristic-BM+Baseband -> stopped; v6 reenabled DuetHeuristic -> still stopped; v7 only biomed disabled -> still stopped. Culprit = com.apple.biomed (Activity-Based Suggestions Data). v4 (all 181 enabled) re-applied after test.

## 2026-12-27 v8
Restored 168 previous daemon disables with com.apple.biomed left enabled; applied 03:41 via ipad-screentime-fix-v8-2026-12-27; user confirms Screen Time still counting. biomesyncd is kept enabled but was not needed for other-device visibility (it was disabled at 02:55 when other devices' time was visible).

## 2026-12-27 v9/v10
v9 disabled coreduetd+duetexpertd+biomesyncd -> iPad stopped counting. v10 re-enabled coreduetd only -> counting restored. coreduetd is required; duetexpertd and biomesyncd can stay disabled. Final v10: 170/181 disabled; biomed + coreduetd enabled.

## 2026-12-27 v11 FINAL
v9 disabled coreduetd+duetexpertd+biomesyncd -> stopped. v10 re-enabled coreduetd only -> restored. v10 was intermediate: duetexpertd stays enabled for the hidden-app fix. v11 = v10 with duetexpertd re-enabled, biomesyncd still disabled -> final 169/181 disabled. Applied 03:52 via ipad-screentime-fix-v11-2026-12-27; goldennugget-corrected-preset.yaml is now v11.

## 2026-12-27 weather widget fix: com.apple.geod
After v11, Weather widget showed "“天气” は使用不可"; weatherd/WeatherWidget running. v12 enabled com.apple.geod (true -> false) -> user confirms widget recovered. Final v12: 168/181 daemons disabled; geod must stay enabled.


## 2026-12-27 IKEv2 VPN: com.apple.racoon

GoldenNugget had `com.apple.racoon` (VPN group) set to true (disabled) — this is the IKEv2/IPsec VPN daemon. Found when checking which daemons could block IKEv2. v13 = v12 with `com.apple.racoon: true -> false`; applied 18:37 via `ipad-vpn-ikev2-fix-v13-2026-12-27` (dry-run first: 1 change, then 0 after apply). v13 final: 167/181 daemons disabled; must stay enabled: UsageTrackingAgent, coreduetd, biomed, duetexpertd, geod, racoon.

