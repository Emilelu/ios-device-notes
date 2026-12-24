# Shared tools

Reusable helper scripts for driving an iPhone over `pymobiledevice3`. All take the target device from the `DEVICE_UDID` environment variable.

| Script | What it does |
|---|---|
| `device_ui.py` | HID + screenshot CLI: `tap`, `long`, `drag`, `btn`, `unlock`, `shot`, `shrink`, `sleep` |
| `pasteboard_set.py` | Set the device pasteboard text (used to paste long filenames) |
| `ocr_locate.py` | OCR a screenshot and print words with normalized center coordinates (optional language pack, e.g. `jpn+eng`) |

## Requirements

- Python 3.10+, `pymobiledevice3` (tested with 11.83.0), `opencv-python` (for `device_ui.py`), `Pillow` + `pytesseract` + Tesseract (for `ocr_locate.py`).
- A USB connection. These scripts open a no-root userspace tunnel (`userspace_tunnel.establish_userspace_rsd`); HID and screenshots do not need the DDI, but `developer dvt` commands do (see [../ddi-mount/README.md](../ddi-mount/README.md)).
- When more than one device is attached, pin the target with `DEVICE_UDID=<UDID>`.

## Examples

```powershell
cd shared/tools
$env:DEVICE_UDID = '<UDID>'
python device_ui.py "unlock" "shot cur.png" "shrink cur.png"
python device_ui.py "drag 0.93 0.015 0.93 0.55" "sleep 1" "shot cc.png"
python pasteboard_set.py "com.apple.personalaudio.sqlite.bak"
python ocr_locate.py shots/cc.png jpn+eng
```

Screenshots and shrunk previews go to `shots/` in the current directory (gitignored).
