# Corrected GoldenNugget selection

Original selection (2026-12-26): 30 registry tweaks + `Daemons` with 173 of 181 daemons disabled.

## Removed

| Tweak | Original | Why |
|---|---|---|
| `SBChamoisWindowingEnabled` | on | Turns on the hidden iPad window-manager mode; removes the normal Full Screen / Windowed / Stage Manager picker. |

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

All other 29 enabled tweaks: `SBForceAllPhoneAppsToBeResizableOnPad`, `SBForceAllPhoneAppsToBeResizableOnResizableDisplays`, `SBDisableAutomaticMallocStackLogging`, `SBHomeSidebarIsPinned`, `SBHomeShouldShowLibraryEducationView`, `SBShouldShowWidgetIntroductionPage`, `SBCoverSheetPrewarmCameraOnSwipe`, `SBCoverSheetPrelaunchCameraOnSwipe`, `SBCoverSheetPrewarmCameraOnButtonTouch`, `SBCoverSheetPrelaunchCameraOnButtonTouch`, `SBIgnoreMinimumRequiredSDKVersionForWidgets`, `SBPIPInitiallyUsesMinimumPreferredContentSize`, `SBCoverSheetUseDefaultsValuesForCameraPrewarm`, `SBIgnoreSBUsesNetwork`, `IgnoreSolariumLinkedOnCheck`, `WatchOSCompatibility`, `AirDropDisableTimeLimit`, `AirplaySupport`, `UseFloatingTabBar`, `DisableSearchingWebsites`, `SpotlightMetricsWriting`, `DisableMailSearchReceiver`, `AllowScreenShot`, `BlockAllAppSiriSuggestions`, `AppAndAccessoryAnalyticsAllowedRemoval`, `PersonalizedAdsDefaulted`, `SwiftUIGlassAppearanceAdjustments`, `SwiftUIGlassTransitionAdjustments`, `KeyboardContinuousPathEnabled`.

## Daemons

Unchanged from the original selection: 173 of 181 values remain `true` (disabled), the same 8 remain enabled. Re-tested with the chronod fix in place: widgets stayed normal, so the daemon block is not the cause and none of it was changed.
