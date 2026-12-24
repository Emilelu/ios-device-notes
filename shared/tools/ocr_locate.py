#!/usr/bin/env python3
"""OCR a screenshot and print each word with its normalized center coordinates.

Coordinates are 0..1 so they can be fed directly to device_ui.py taps.
Requires Pillow, pytesseract and Tesseract (with `jpn` traineddata for Japanese UI).

Usage:
    python ocr_locate.py shot.png
"""
import sys

import pytesseract
from PIL import Image

path = sys.argv[1] if len(sys.argv) > 1 else "shot.png"
im = Image.open(path)
W, H = im.size
data = pytesseract.image_to_data(im, output_type=pytesseract.Output.DICT)
print("size", W, H)
for i, text in enumerate(data["text"]):
    if text.strip():
        x = round((data["left"][i] + data["width"][i] / 2) / W, 3)
        y = round((data["top"][i] + data["height"][i] / 2) / H, 3)
        print(repr(text), x, y)