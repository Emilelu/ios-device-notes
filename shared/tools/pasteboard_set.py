#!/usr/bin/env python3
"""Set the device pasteboard text.

Used to paste long filenames into lara's rename dialog (Select All -> Paste).

Usage:
    pip install pymobiledevice3
    DEVICE_UDID=<UDID> python pasteboard_set.py "new-file-name"
"""
import asyncio
import os
import sys

from pymobiledevice3.remote import userspace_tunnel
from pymobiledevice3.remote.core_device.pasteboard_service import PasteboardService

UDID = os.environ.get("DEVICE_UDID", "<UDID>")


async def main(text: str) -> None:
    rsd = await userspace_tunnel.establish_userspace_rsd(serial=UDID)
    pb = PasteboardService(rsd)
    await pb.connect()
    await pb.set_text(text)
    print("set:", await pb.get_text())
    await pb.close()
    await rsd.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit('usage: DEVICE_UDID=<UDID> python pasteboard_set.py "<text>"')
    asyncio.run(main(sys.argv[1]))
