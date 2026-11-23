# -*- coding: utf-8 -*-
from PIL import Image

img = Image.open(r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_raw.png")
w, h = img.size

# Canvas area excluding child window frame, top tab, and scrollbars:
canvas = img.crop((15, 38, w - 24, h - 24))
cw, ch = canvas.size
print(f"Canvas size: {cw}x{ch}")

# In the canvas, pure white is (255, 255, 255).
# Let's find all pixels that are not white (components, wires, text, symbols).
# Let's see what values exist:
dark_x = []
dark_y = []

for y in range(ch):
    for x in range(cw):
        r, g, b = canvas.getpixel((x, y))
        # Any component pixel will not be pure white
        if r < 240 or g < 240 or b < 240:
            dark_x.append(x)
            dark_y.append(y)

print(f"Components pixels count: {len(dark_x)}")
if dark_x:
    min_x, max_x = min(dark_x), max(dark_x)
    min_y, max_y = min(dark_y), max(dark_y)
    print(f"Component bounding box within canvas: X=[{min_x}, {max_x}], Y=[{min_y}, {max_y}]")
    print(f"Width={max_x - min_x}, Height={max_y - min_y}")
    
    pad = 40
    crop_box = (
        max(0, min_x - pad),
        max(0, min_y - pad),
        min(cw, max_x + pad),
        min(ch, max_y + pad)
    )
    final_img = canvas.crop(crop_box)
    final_img.save(r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_final.png")
    print(f"Final cropped size: {final_img.size}, saved to test_reto4_final.png")
