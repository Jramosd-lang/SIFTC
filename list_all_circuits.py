# -*- coding: utf-8 -*-
import os

folders = {
    "Guia1": r"C:\Users\jr10p\Downloads\guia1_logica_de_fluido\guia1_logica_de_fluido",
    "Guia2": r"C:\Users\jr10p\Downloads\guia2_automatizacion\guia2_automatizacion",
    "Guia3": r"C:\Users\jr10p\Downloads\guia3_desarrollo_practico\guia3_desarrollo_practico"
}

for name, path in folders.items():
    print(f"\n=== {name}: {path} ===")
    if not os.path.exists(path):
        print(f"Directory not found: {path}")
        continue
    files = sorted([f for f in os.listdir(path) if f.endswith('.ct')])
    print(f"Total .ct files: {len(files)}")
    for f in files:
        print(f"  {f}")
