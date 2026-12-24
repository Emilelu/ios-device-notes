# DDI mount (Developer Disk Image)

iOS 17+ developer commands (`pymobiledevice3 developer dvt ...`, including `proclist` and `launch`) need the personalized Developer Disk Image mounted. This applies to every task on every device; do it first, and redo it after every reboot.

## Prerequisites

```powershell
pip install pymobiledevice3
```

## Mount

```powershell
$env:PYMOBILEDEVICE3_UDID = '<UDID>'
python -m pymobiledevice3 mounter auto-mount
```

or explicitly:

```powershell
python -m pymobiledevice3 --udid <UDID> mounter auto-mount
```

Or run the helper script (mount + list), from the repo root:

```powershell
shared/ddi-mount/files/mount_ddi.ps1 -Udid <UDID>
```

First run downloads the personalized image for the connected device/OS into:

```
~/.pymobiledevice3/Xcode_iOS_DDI_Personalized/      (%USERPROFILE%\.pymobiledevice3\... on Windows)
  BuildManifest.plist
  Image.dmg
  Image.trustcache
```

and sends a TSS request for `PersonalizedDMG` (`DeveloperDiskImage`) + `LoadableTrustCache`. The image is personalized per device and iOS build, and the TSS step needs network access. Success looks like:

```
INFO response successfully received
INFO DeveloperDiskImage mounted successfully
```

Tested with `pymobiledevice3` 11.83.0 on iOS 18.7 (iPhone 12 mini).

## Verify

```powershell
python -m pymobiledevice3 mounter list
```

A mounted image appears with `"IsMounted": true` and `"DiskImageType": "Personalized"` (e.g. variant `Public`, product `Citrine` 2503).

## After reboot

The mount is not persistent. After every reboot run `mounter auto-mount` again before any `developer dvt` command. On iOS 17+ `dvt launch` may log `Trying again over a no-root userspace tunnel ...` and continue over that tunnel; the HID/screenshot helper scripts always use `userspace_tunnel.establish_userspace_rsd()`.

## Notes

- **Multiple devices:** `mounter auto-mount` without a UDID may pick the wrong device when an iPhone and an iPad are both connected. Always pin `PYMOBILEDEVICE3_UDID` / `--udid`.
- **What stays local:** the DDI cache (`Image.dmg` ~19.5 MB, `BuildManifest.plist`, `Image.trustcache`) is Apple binary and personalized per device, so it is not committed to this repo; `auto-mount` re-downloads it as needed.
- **USB / usbmux drop (Windows):** if `python -m pymobiledevice3 usbmux list` returns `[]` or services fail with `usbmuxd rejected the Connect request`, the Windows device node is usually stuck. Use the PID and serial of the device that dropped (`12A8` iPhone, `12AB` iPad). In order of what worked:
  1. `Get-Process iPhoneMirror,iUsbBridge,WUDFHost | Stop-Process -Force` (iPhoneMirror can hold the USB device).
  2. `pnputil /restart-device 'USB\VID_05AC&PID_<PID>\<DEVICE_SERIAL>'` — sometimes helps, but can fail with "pending system reboot".
  3. Remove and rescan the device node:
     ```powershell
     pnputil /remove-device 'USB\VID_05AC&PID_<PID>\<DEVICE_SERIAL>'
     pnputil /scan-devices
     ```
     This brought both devices back.

## Files

- `files/ddi-mount-example.txt` — sanitized example of the mount log and cache contents (no digests/nonces).
- `files/mount_ddi.ps1` — mount the personalized DDI for a given UDID and print `mounter list`.
