# -*- coding: utf-8 -*-
from PIL import Image

img = Image.open(r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_clipboard.png")
w, h = img.size
print(f"Clipboard image size: {w}x{h}")

# Check outer 5 pixels of the clipboard image
for edge, pixels in [
    ("Top", [img.getpixel((x, 0)) for x in range(0, w, 20)]),
    ("Bottom", [img.getpixel((x, h - 1)) for x in range(0, w, 20)]),
    ("Left", [img.getpixel((0, y)) for y in range(0, h, 20)]),
    ("Right", [img.getpixel((w - 1, y)) for y in range(0, h, 20)]),
]:
    whites = [p == (255, 255, 255) for p in pixels]
    print(f"{edge} is all white: {all(whites)} ({whites.count(True)}/{len(whites)})")

# Find non-white bounds
non_whites_x = []
non_whites_y = []
for y in range(h):
    for x in range(w):
        if img.getpixel((x, y)) != (255, 255, 255):
            non_whites_x.append(x)
            non_whites_y.append(y)

print(f"Content bounds in clipboard image: X=[{min(non_whites_x)}, {max(non_whites_x)}], Y=[{min(non_whites_y)}, {max(non_whites_y)}]")
print(f"Margins around content: Left={min(non_whites_x)}, Right={w - 1 - max(non_whites_x)}, Top={min(non_whites_y)}, Bottom={h - 1 - max(non_whites_y)}")
