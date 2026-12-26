# Shared setup and tools

Cross-device setup and helper scripts used by any iPhone/iPad task. Layout and sanitization rules are in the [root README](../README.md).

| Workflow | What it is |
|---|---|
| [ddi-mount](ddi-mount/) | Mount the personalized Developer Disk Image with `pymobiledevice3`; required for `developer dvt` commands, lost on reboot |
| [sideload-lara](sideload-lara/) | Sideload lara with Sideloadly (free Apple ID) and use its File Manager for full-disk read/write; 7-day signing TTL; SideStore install and LiveContainer guest caveats (RemoteCall/PAC) |
| [sideload-lc-sidestore](sideload-lc-sidestore/) | iLoader + LiveContainer+SideStore nightly (free Apple Account): LocalDevVPN On Demand, trust the developer, pairing/login troubleshooting, daily Refresh All Apps shortcut (what it covers; direct install vs guest), certificate renewal note |
| [sideload-filza](sideload-filza/) | FilzaJailed27 direct through SideStore: why the stock IPA fails with 3014 (helper entitlements + app group), zsign re-sign with minimal entitlements, install via `sidestore://` URL; refreshed by Refresh All Apps |
| [mirract](mirract/) | Mirract (iPhoneMirror) Windows mirroring + control: driver setup, device binding, USB/AirPlay settings in use, gotchas |
| [tools](tools/) | Reusable `pymobiledevice3` helpers: `device_ui.py`, `pasteboard_set.py`, `ocr_locate.py` |

## Notes

- All coordinates in the helper scripts are normalized (`0..1`) for the device screen.
- When more than one device is connected, always pin the target: `PYMOBILEDEVICE3_UDID=<UDID>` for CLI commands and `DEVICE_UDID=<UDID>` for the helper scripts.
- Device-specific binaries and secrets (DDI image, Sideloadly session/token, signed IPAs) stay local and are not committed.
