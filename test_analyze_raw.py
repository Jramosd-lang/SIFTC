# -*- coding: utf-8 -*-
from PIL import Image

img = Image.open(r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_raw.png")
w, h = img.size
print(f"Raw image size: {w}x{h}")

# Check edges (top, bottom, left, right)
# Let's inspect rows and columns to find where child window borders / title / scrollbars are
# Find dark / colored pixels
non_white_x = []
non_white_y = []

# sample every pixel
for y in range(h):
    for x in range(w):
        r, g, b = img.getpixel((x, y))
        # FluidSIM canvas background is pure white 255,255,255 or near white
        # Grid dots are typically around 200-220 or 255
        # Circuit elements (wires, labels, valves) have r < 240 or g < 240 or b < 240
        # If it's a grid dot, usually single pixel. But let's check what colors exist
        if r < 240 or g < 240 or b < 240:
            non_white_x.append(x)
            non_white_y.append(y)

print(f"Total non-white pixels: {len(non_white_x)}")
if non_white_x:
    min_x, max_x = min(non_white_x), max(non_white_x)
    min_y, max_y = min(non_white_y), max(non_white_y)
    print(f"Non-white bounds: X=[{min_x}, {max_x}], Y=[{min_y}, {max_y}]")

    # Let's see what pixels are along the edges (0..20, w-20..w, etc.)
    # Check if there is a window border or title bar
    # Let's check a few sampled pixels at top (y < 40)
    top_pixels = [(x, y, img.getpixel((x, y))) for x in range(0, min(100, w), 20) for y in range(0, min(40, h), 10)]
    print(f"Sample top pixels: {top_pixels[:10]}")
