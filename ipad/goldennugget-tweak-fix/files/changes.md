# Corrected GoldenNugget selection

Original selection (2026-12-26): 30 registry tweaks + `Daemons` with 173 of 181 daemons disabled.

## Removed

| Tweak | Original | Why |
|---|---|---|
| `SBChamoisWindowingEnabled` | on | Turns on the hidden iPad window-manager mode; removes the normal Full Screen / Windowed / Stage Manager picker. |
| `SBIgnoreMinimumRequiredSDKVersionForWidgets` | on | Skips the widget compatibility check. Kept off while restoring the widget stack. |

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

`SBForceAllPhoneAppsToBeResizableOnPad`, `SBForceAllPhoneAppsToBeResizableOnResizableDisplays`, `SBDisableAutomaticMallocStackLogging`, `SBHomeSidebarIsPinned`, `SBHomeShouldShowLibraryEducationView`, `SBShouldShowWidgetIntroductionPage`, `SBCoverSheetPrewarmCameraOnSwipe`, `SBCoverSheetPrelaunchCameraOnSwipe`, `SBCoverSheetPrewarmCameraOnButtonTouch`, `SBCoverSheetPrelaunchCameraOnButtonTouch`, `SBPIPInitiallyUsesMinimumPreferredContentSize`, `SBCoverSheetUseDefaultsValuesForCameraPrewarm`, `SBIgnoreSBUsesNetwork`, `IgnoreSolariumLinkedOnCheck`, `WatchOSCompatibility`, `AirDropDisableTimeLimit`, `AirplaySupport`, `UseFloatingTabBar`, `DisableSearchingWebsites`, `SpotlightMetricsWriting`, `DisableMailSearchReceiver`, `AllowScreenShot`, `BlockAllAppSiriSuggestions`, `AppAndAccessoryAnalyticsAllowedRemoval`, `PersonalizedAdsDefaulted`, `SwiftUIGlassAppearanceAdjustments`, `SwiftUIGlassTransitionAdjustments`, `KeyboardContinuousPathEnabled`.

## Daemons

All 181 values are `false` (enabled). The previous selection disabled 173, including `com.apple.UsageTrackingAgent`, `coreduetd`, `duetexpertd`, `proactiveeventtrackerd`, `geod` and `batteryintelligenced`.

If you want some telemetry reduction later, disable only the harmless analytics daemons and keep those six widget-related entries enabled. Do not restore the 173-daemon profile.
