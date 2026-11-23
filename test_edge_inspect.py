# -*- coding: utf-8 -*-
from PIL import Image

img = Image.open(r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_raw.png")
w, h = img.size

# Let's inspect rows from y=0 to 100
for y in [0, 5, 10, 15, 20, 25, 30, 40, 50, 60]:
    row_pixels = [img.getpixel((x, y)) for x in range(0, w, 50)]
    print(f"y={y:2d}: {row_pixels[:8]}")

# Let's inspect columns from x=0 to 100
for x in [0, 5, 10, 15, 20, 25, 30, 40, 50]:
    col_pixels = [img.getpixel((x, y)) for y in range(50, h - 50, 50)]
    print(f"x={x:2d}: {col_pixels[:5]}")

# Let's inspect right edge
for x in [w - 30, w - 20, w - 15, w - 10, w - 5, w - 1]:
    col_pixels = [img.getpixel((x, y)) for y in range(50, h - 50, 50)]
    print(f"x={x:2d} (w-{w-x}): {col_pixels[:5]}")

# Let's inspect bottom edge
for y in [h - 30, h - 20, h - 15, h - 10, h - 5, h - 1]:
    row_pixels = [img.getpixel((x, y)) for x in range(50, w - 50, 50)]
    print(f"y={y:2d} (h-{h-y}): {row_pixels[:5]}")
