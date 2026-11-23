# -*- coding: utf-8 -*-
from PIL import Image

img = Image.open(r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_final.png")
w, h = img.size
print(f"Final image size: {w}x{h}")

# Check outer 5 pixels of the final image
for edge, pixels in [
    ("Top", [img.getpixel((x, 0)) for x in range(0, w, 50)]),
    ("Bottom", [img.getpixel((x, h - 1)) for x in range(0, w, 50)]),
    ("Left", [img.getpixel((0, y)) for y in range(0, h, 50)]),
    ("Right", [img.getpixel((w - 1, y)) for y in range(0, h, 50)]),
]:
    # Check if mostly white
    whites = [p == (255, 255, 255) for p in pixels]
    print(f"{edge} is all white: {all(whites)} ({whites.count(True)}/{len(whites)})")
    if not all(whites):
        non_whites = [p for p in pixels if p != (255, 255, 255)]
        print(f"  Non-white samples on {edge}: {non_whites[:5]}")
