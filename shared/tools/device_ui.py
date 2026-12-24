#!/usr/bin/env python3
"""Minimal HID + screenshot helper for an iPhone over pymobiledevice3.

Shared helper for device tasks: taps, long presses, drags, hardware buttons
and screenshots while the device is connected over USB.

Usage:
    pip install pymobiledevice3 opencv-python
    DEVICE_UDID=<UDID> python device_ui.py "tap 0.5 0.9" "sleep 1" "shot s.png"

Commands:
    tap X Y                    normalized tap
    long X Y [SEC]             long press (default 0.8 s)
    drag X1 Y1 X2 Y2 [EDGE]    normalized drag; EDGE=none|top|left|bottom|right
    btn NAME                   home | lock | volume-up | volume-down | playpause
    sleep SEC
    shot NAME.png              save a screenshot
    shrink NAME.png            save a 450x974 JPEG preview as NAME_s.jpg
    unlock                     home + swipe up
"""
import asyncio
import os
import sys
import time

import cv2
from pymobiledevice3.remote import userspace_tunnel
from pymobiledevice3.remote.core_device.hid_service import IndigoHIDService
from pymobiledevice3.remote.core_device.screen_capture_service import ScreenCaptureService

UDID = os.environ.get("DEVICE_UDID", "<UDID>")
SHOTS = os.environ.get("SHOTS_DIR", "shots")
BTN = {
    "home": (0x0C, 0x40, 0.05),
    "lock": (0x0C, 0x30, 0.05),
    "volume-up": (0x0C, 0xE9, 0.05),
    "volume-down": (0x0C, 0xEA, 0.05),
    "playpause": (0x0C, 0xCD, 0.05),
}


def stats(path: str) -> str:
    g = cv2.imread(path, 0)
    return f"{os.path.basename(path)} mean={g.mean():.1f} bright%={100 * (g > 60).mean():.1f}"


async def main(commands):
    os.makedirs(SHOTS, exist_ok=True)
    started = time.time()
    rsd = await userspace_tunnel.establish_userspace_rsd(serial=UDID)
    hid = IndigoHIDService(rsd)
    await hid.__aenter__()
    sc = ScreenCaptureService(rsd)
    await sc.__aenter__()
    try:
        for cmd in commands:
            a = cmd.split()
            op = a[0].lower()
            if op == "tap":
                await hid.tap(float(a[1]), float(a[2]))
                print("tap", a[1], a[2])
            elif op == "long":
                await hid.tap(float(a[1]), float(a[2]), hold=float(a[3]) if len(a) > 3 else 0.8)
                print("long", a[1], a[2])
            elif op == "drag":
                edge = {"none": 0, "top": 1, "left": 2, "bottom": 3, "right": 4}[a[5] if len(a) > 5 else "none"]
                await hid.drag(float(a[1]), float(a[2]), float(a[3]), float(a[4]), steps=20, duration=0.3, edge=edge)
                print("drag", cmd)
            elif op == "btn":
                up, uc, hold = BTN[a[1]]
                await hid.send_button(up, uc, 1)
                await asyncio.sleep(hold)
                await hid.send_button(up, uc, 2)
                print("btn", a[1])
            elif op == "sleep":
                await asyncio.sleep(float(a[1]))
            elif op == "shot":
                r = await sc.capture_screenshot()
                p = os.path.join(SHOTS, a[1])
                open(p, "wb").write(r["image"])
                print(stats(p), "t=%.1f" % (time.time() - started))
            elif op == "unlock":
                await hid.send_button(0x0C, 0x40, 1)
                await asyncio.sleep(0.05)
                await hid.send_button(0x0C, 0x40, 2)
                await asyncio.sleep(0.18)
                await hid.drag(0.5, 0.98, 0.5, 0.25, steps=20, duration=0.3, edge=3)
                await asyncio.sleep(0.5)
                print("unlock seq")
            elif op == "shrink":
                im = cv2.imread(os.path.join(SHOTS, a[1]))
                out = os.path.splitext(a[1])[0] + "_s.jpg"
                cv2.imwrite(
                    os.path.join(SHOTS, out),
                    cv2.resize(im, (450, 974)),
                    [int(cv2.IMWRITE_JPEG_QUALITY), 85],
                )
                print("shrunk", out)
            else:
                raise SystemExit(f"unknown command: {cmd}")
    finally:
        await hid.__aexit__(None, None, None)
        await sc.__aexit__(None, None, None)
        await rsd.close()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
