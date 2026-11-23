# -*- coding: utf-8 -*-
from PIL import Image

img = Image.open(r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_raw.png")
w, h = img.size

# Check what is between y=700 and h in raw image
for y in range(700, h, 10):
    non_whites = [x for x in range(20, w - 30) if img.getpixel((x, y)) != (255, 255, 255)]
    if non_whites:
        colors = set(img.getpixel((x, y)) for x in non_whites)
        print(f"y={y}: {len(non_whites)} non-white pixels. Sample colors: {list(colors)[:3]}")
