#!/usr/bin/env python3
"""Sample the iOS Hearing panel while audio plays.

Sanitized copy of the measurement helper used for the HAE headphone-level fix.

It:
  - opens Control Center;
  - selects the headphone output route;
  - starts playback;
  - opens the Hearing panel and captures screenshots for ~60 s;
  - steps volume down and up, capturing screenshots after each change.

Coordinates are normalized (0..1) for the layout used during the task and may
need adjusting on other devices or iOS versions.

Requires:
    pip install pymobiledevice3 opencv-python
    DEVICE_UDID=<UDID> python measure_headphone_level.py
"""
import asyncio
import os
import time

import cv2
from pymobiledevice3.remote import userspace_tunnel
from pymobiledevice3.remote.core_device.hid_service import IndigoHIDService
from pymobiledevice3.remote.core_device.screen_capture_service import ScreenCaptureService

UDID = os.environ.get("DEVICE_UDID", "<UDID>")
SHOTS = os.environ.get("SHOTS_DIR", "shots")
os.makedirs(SHOTS, exist_ok=True)


async def press(hid, usage):
    await hid.send_button(0x0C, usage, 1)
    await asyncio.sleep(0.03)
    await hid.send_button(0x0C, usage, 2)
    await asyncio.sleep(0.03)


async def main():
    rsd = await userspace_tunnel.establish_userspace_rsd(serial=UDID)
    hid = IndigoHIDService(rsd)
    await hid.__aenter__()
    sc = ScreenCaptureService(rsd)
    await sc.__aenter__()
    idx = 0
    t0 = time.time()

    async def shot(tag):
        nonlocal idx
        r = await sc.capture_screenshot()
        p = os.path.join(SHOTS, f"measure_{idx:04d}_{tag}.png")
        open(p, "wb").write(r["image"])
        g = cv2.imread(p, 0)
        print(f"{idx:04d} {tag} t={time.time() - t0:.1f} mean={g.mean():.1f}", flush=True)
        idx += 1

    # Control Center
    await hid.drag(0.93, 0.015, 0.93, 0.55, steps=20, duration=0.3)
    await asyncio.sleep(0.7)
    await shot("cc")

    # Media widget -> output route -> pick headphones
    await hid.tap(0.395, 0.196)
    await asyncio.sleep(0.7)
    await shot("route")
    await hid.tap(0.45, 0.53)
    await asyncio.sleep(0.7)
    await shot("route_picked")
    await hid.tap(0.05, 0.5)
    await asyncio.sleep(0.5)

    # Play, then open Hearing
    await hid.tap(0.295, 0.304)
    await asyncio.sleep(0.5)
    await hid.tap(0.78, 0.42)
    await asyncio.sleep(0.5)
    await shot("hearing")

    # Sample for 60 s
    tplay = time.time()
    while time.time() - tplay < 60:
        await shot("loop")
        await asyncio.sleep(0.05)

    # Volume down 4 steps, then up 8
    for _ in range(4):
        await press(hid, 0xEA)
    for _ in range(30):
        await shot("voldown")
        await asyncio.sleep(0.05)
    for _ in range(8):
        await press(hid, 0xE9)
    for _ in range(30):
        await shot("volup")
        await asyncio.sleep(0.05)

    await hid.__aexit__(None, None, None)
    await sc.__aexit__(None, None, None)
    await rsd.close()


if __name__ == "__main__":
    asyncio.run(main())
