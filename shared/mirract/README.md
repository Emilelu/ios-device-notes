# Mirract (iPhoneMirror) — Windows mirroring + control

[Mirract](https://github.com/RayrenSX/iPhoneMirror) (formerly iPhoneMirror) mirrors an iPhone/iPad to Windows 10/11 x64 over USB or AirPlay, and can send mouse/keyboard input back. GPLv3, local only (D3D11 preview, no cloud relay).

Tested 2026-12-23 to 12-25:

- Mirract **1.8.6-pre3** (uninstall entry `Mirract 1.8.6-pre3`), installed to a custom folder
- iPhone 12 mini (`iPhone13,1`) — iOS 18.7, USB
- iPad Pro 11-inch (`iPad8,3`) — iPadOS 26.7.5, USB
- Windows 11 x64

## Where things are

- Install folder: `D:\Softwares\SystemTools\Phone\iPhoneMirror\` — `iPhoneMirror.exe`, driver manager, virtual camera, `CHANGELOG.md`, `DRIVER_DEPENDENCIES.md`, `LICENSE`
- User data: `%LOCALAPPDATA%\iPhoneMirror\`
  - `settings.json` — app and per-device settings
  - `first-run-setup.json` — wizard state/outcomes
  - `device-binding-profiles.json` — per-device profiles; USB / AirPlay / Bluetooth identity binding
  - `device-appearance.json` — model metadata and frame colours
  - `Logs\application.log`, `capture.log`, `reverse-control.log`
- `%LOCALAPPDATA%\Mirract\NGX` — frame-generation (DLSS) components

Docs: <https://github.com/RayrenSX/iPhoneMirror/blob/main/docs/USER_GUIDE.md> (zh) · <https://github.com/RayrenSX/iPhoneMirror/blob/main/docs/en/USER_GUIDE.md>

## Setup

1. Install and run Mirract. The first-run wizard was completed with both devices bound and wireless, Bluetooth and USB control enabled (`first-run-setup.json`: `WirelessEnabled` / `BluetoothEnabled` / `UsbControlEnabled` all true).
2. **Wired drivers** — left sidebar 「驱动」 → 一键安装全部驱动 (admin prompt), then replug the cable as prompted. Do not swap the Apple parent device to WinUSB/Zadig.
3. **Connect** — USB cable, unlock, Trust this computer; pick the device in 「投屏来源」; 「开始投屏」.
4. **Control** — 「有线控制」 (wired control) must be started separately from mirroring. First connection on iOS 18.7 came up as 「有线控制已启用 · 多指直连」 (Universal HID, multi-touch). Needs iOS/iPadOS 17.4+, Developer Mode, a matching Developer Disk Image and the device service — see [../ddi-mount/README.md](../ddi-mount/README.md).
5. **Wireless (AirPlay)** — 「设置 → 投屏 → 无线 AirPlay」: receiver name `Mirract AirPlay`, profile 1080p, 60 fps, RAOP port 5001; connect from iOS Control Center → Screen Mirroring.

## Settings that were in use (from `settings.json`, sanitized)

| Area | Value |
|---|---|
| Language | `zh-CN` |
| USB auto-mirror | on (`UsbAutoMirroring: true`) |
| USB health monitoring | on (`UsbHealthMonitoring: true`) |
| USB auto preview / virtual camera | off |
| Auto control while mirroring | `MirroringAutoControlMode: 4` (logs show `mirroring_auto_control_start ... mode=Usb`) |
| Pointer | `PointerMode: 0`; two-finger modifiers 4, three-finger 0; wheel zoom off |
| Clipboard | device clipboard auto-sync on, image clipboard on |
| Keyboard | native keyboard shown, frame buttons on, background preview input off |
| Wireless receiver | backend 0 (native), `Mirract AirPlay`, `1080p`, 60 fps, RAOP 5001 |
| Video — iPad Pro 11 | 120 fps, decoder 1, USB projection mode 1, audio sync on |
| Video — iPhone 12 mini | 60 fps, decoder 0, USB projection mode 1, audio sync off |
| Network proxy | mode 0, `http://127.0.0.1:7897` |
| Automation HTTP API | disabled, port 17890 |
| Keyboard mapping | disabled |
| Independent window | `IndependentWindowStartupMode: 3`, per-device layout history kept for the iPad |

`device-binding-profiles.json` held two wired profiles (iPad Pro 11-inch 26.7.5, iPhone 12 mini 18.7); AirPlay and Bluetooth identities were still `null` (not bound).

Log evidence of a working session (sanitized): `capture_state ... state=Streaming size=1125x2436 fps=57.83`, `usb_control_enabled`, `有线控制已启用 · 多指直连`, `wifi_sync_auto_enabled`.

## Notes and gotchas

- Mirract takes the USB interface while mirroring/capturing; `pymobiledevice3` commands against the same device fail or drop while it runs. Stop it (`Get-Process iPhoneMirror,iUsbBridge,WUDFHost | Stop-Process -Force`) before DDI/`developer dvt` work — this is also noted in the [DDI mount doc](../ddi-mount/README.md).
- One session ended with `capture_state ... state=Error failure_kind=Driver`; stopping and restarting mirroring (or replugging) is the first thing to try.
- Don't commit `%LOCALAPPDATA%\iPhoneMirror\Logs\*` — logs contain device names and other identifying values. Settings excerpts must have UDIDs stripped (the JSON is keyed by UDID).

## Files

- [`files/mirract-settings-summary.md`](files/mirract-settings-summary.md) — the sanitized settings summary above as a flat text file
