# GoldenNugget 10.2 — what's new (2026-12-29)

GitHub GoldensHQ/GoldenNugget tag **10.2**, published 2026-12-28 23:24 UTC (北京时间 12-29 07:24).
Release notes: UI rewritten to QML; "Add more, more, more daemons! (by @MiniVoidyy)"; App Customizations options removed;
presets v1/v2 dropped (writes autosave as preset v3); Send Remote Pairing file instead of Lockdown (fixes #109);
expanded descriptions for com.apple.duetexpertd, com.apple.coreduetd, com.apple.geod; app renamed to gnugget.

Source diff 10.1.2 → 10.2 (src/tweaks): TweakID 399 → 402 (只有 3 个新 tweak entry；_t 212 vs 209). New entries:
- `UIKitAnimationDurationScale` — 「UIKit Animation Duration Scale」, FileLocation.uikit key `UIAnimationDragCoefficient`,
  Kind.NUMBER 0.1–3.0 (default 1.0, step 0.05), min 26.0 / max 27.99, experimental. 1 = normal, 0.5 = half duration.
  Warning: also enables the UIKit/UIPreferences feature flag (may activate other stored internal UIKit prefs);
  tested only in the iOS 26.4 simulator; needs restarting affected processes.
- New Section.SUPERVISION (5th section) with two host-side Settings-store controls: `supervised`
  「Enable Supervision * (requires Skip Setup)」 (SettingsBooleanTweak) and `organization_name` 「Enter Organization Name」 (SettingsTextTweak).

Daemon enum 195 → 292: +97 new daemons (none removed or changed), all with title/description. By category:

- Reports & Diagnostics — 46: ak_diagnostic_extension, analyticsagent, analyticsd_report, analyticsd_upload, asp_carry_log, awdd, biomeagent, bosreporter, boswatcher, classkit_diagnostic_extension, cplogd, cr4shedd, crash_housekeeping, crashd, dumppanic_accessory, dumppanic_recoveryos, ios_diagnostics_d, nand_aspcarry, newsyslog, osanalytics_agent, osanalytics_osanalyticshelper, osanalytics_osanalyticshelper_agent, osanalyticshelper, perfdiags_selfenabled, pfd, powerlog, powerlog_helper_d, powerlogd, problem_reporter, problem_reporter_d, reportcrash_root, reportcrash_self, reportd, sharktrace, spotlight_diagnostic, submit_diag_info, symptomsd_diag_agent, symptomsd_distributed_agent, sysdiagnose_agent, tailspin, taptoradar, trace_harvest, usbc_telemetry_d, userreportd, webprivacyd, wifi_report_d

- System Services — 34: adtrackingd, aggregated, aggregated_addaily, agxgpu_raw_counter, and_daemon, ap_adprivacyd, ap_adservicesd, ap_promotedcontentd, applessdstatistics, contactsdonationagent_direct, contentlinkingd_direct, daily, devicecheckd, dprivacyd, dt_fetchsymbolsd, duet_expert_center, familynotification, gpu_raw_counter, hangdetectiond, helpd, locationmenu, maps_destinationd_legacy, maps_map_push_agent, marco_agent, milod, navd, photosfaced_direct, siri_actions_d, spindump_agent, symptomsd_distributed, symptomsd_helper, terminusd, triald_system, tv_provider_signin_helper

- Risky tweaks — 17: appstored, backupd, core_location_agent, homed, homehubd, mobile_obliteration, mobile_storage_mounter, mobile_storage_mounter_proxy, nearby_d, rapportd, routine_d, screentimeagent, screentimed, sharingd, uwbd, vibrationmanagerd, wifi_p2p_d

For our iPad (v13 preset, 167/181 daemons disabled): the 97 new daemons are not in the v13 preset at all.
推荐先吃 Reports & Diagnostics 的 46 个（遥测/日志）和 System Services 里的广告相关 4 个（adtrackingd, ap_adprivacyd,
ap_adservicesd, ap_promotedcontentd）+ applessdstatistics；Risky 17 个别碰（screentimeagent/screentimed 会破坏 Screen Time）。
devicecheckd 说明提到可能影响 DeviceCheck / app attestation，谨慎。

## 10.2 可安全启用（不影响正常功能）

46 Reports & Diagnostics 全量 + System Services 中以下 17 个 = 63 个: adtrackingd, ap_adprivacyd, ap_adservicesd, ap_promotedcontentd, applessdstatistics, aggregated, aggregated_addaily, daily, agxgpu_raw_counter, gpu_raw_counter, dprivacyd, dt_fetchsymbolsd, hangdetectiond, spindump_agent, symptomsd_distributed, symptomsd_helper, triald_system

（这些只停统计/遥测/计数类；其余 17 个 System Services 会碰小功能或说明含糊，17 个 Risky 不动；3 个新 tweak 不属于“不影响正常功能”。）
