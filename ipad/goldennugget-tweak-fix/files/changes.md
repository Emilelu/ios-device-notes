# Corrected GoldenNugget selection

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
