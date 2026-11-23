# -*- coding: utf-8 -*-
from PIL import Image

img = Image.open(r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_raw.png")
w, h = img.size

# Let's crop away 10 pixels around the window perimeter (to ignore window borders)
# and let's check what color the drawing background is
# In FluidSIM, drawing background is typically (255, 255, 255) pure white.
# Let's find pixels that are actual circuit lines (e.g. black, blue, red, dark gray)
# Circuit lines: r < 200 or g < 200 or b < 200, but ignore single isolated dots (grid dots) if any
# Let's inspect where r < 200 occurs:

circuit_x = []
circuit_y = []

# Exclude outer 15 pixels on left, top, right, bottom to avoid window frame / scrollbars
margin = 15
for y in range(margin, h - margin):
    for x in range(margin, w - margin):
        r, g, b = img.getpixel((x, y))
        # Check if non-white (circuit element)
        if r < 210 or g < 210 or b < 210:
            circuit_x.append(x)
            circuit_y.append(y)

print(f"Inside margin {margin}: {len(circuit_x)} circuit pixels found.")
if circuit_x:
    min_x, max_x = min(circuit_x), max(circuit_x)
    min_y, max_y = min(circuit_y), max(circuit_y)
    print(f"Circuit bounds: X=[{min_x}, {max_x}], Y=[{min_y}, {max_y}]")
    print(f"Bounding box width={max_x - min_x}, height={max_y - min_y}")
    
    # Let's crop with 40px padding
    pad = 40
    crop_box = (
        max(margin, min_x - pad),
        max(margin, min_y - pad),
        min(w - margin, max_x + pad),
        min(h - margin, max_y + pad)
    )
    cropped = img.crop(crop_box)
    cropped.save(r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_cropped.png")
    print(f"Cropped saved: size={cropped.size}, crop_box={crop_box}")
