# -*- coding: utf-8 -*-
import os, sys
from PIL import Image

output_base = r"C:\Users\jr10p\Downloads\Capturas_FluidSIM"

def inspect_existing():
    for sub in ["Guia1", "Guia2", "Guia3"]:
        p = os.path.join(output_base, sub)
        if not os.path.exists(p):
            print(f"Path does not exist: {p}")
            continue
        files = os.listdir(p)
        print(f"\n--- {sub} ({len(files)} files) ---")
        for f in sorted(files):
            fp = os.path.join(p, f)
            if f.endswith('.png'):
                im = Image.open(fp)
                print(f"  {f:25s}: size={im.size}, mode={im.mode}")

if __name__ == "__main__":
    inspect_existing()
