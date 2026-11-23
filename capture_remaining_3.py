# -*- coding: utf-8 -*-
import os, time, subprocess, ctypes
from ctypes import wintypes
from PIL import Image, ImageGrab, ImageOps

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

FLUIDSIM_EXE = r"C:\Users\jr10p\Downloads\fluid sim-20260527T161922Z-3-001-20261103\fluid sim\Pneumatic\bin\fl_sim_p.exe"
FLUIDSIM_DIR = r"C:\Users\jr10p\Downloads\fluid sim-20260527T161922Z-3-001-20261103\fluid sim\Pneumatic\bin"
OUTPUT_DIR = r"C:\Users\jr10p\Downloads\Capturas_FluidSIM\Guia3"
SRC_DIR = r"C:\Users\jr10p\Downloads\guia3_desarrollo_practico\guia3_desarrollo_practico"

files_to_capture = [
    "ejercicio3.ct",
    "ejercicio4.ct",
    "ejercicio5_el_segundo_peor_ejercicio.ct"
]

def capture_single(filename):
    src_path = os.path.join(SRC_DIR, filename)
    out_png = os.path.join(OUTPUT_DIR, filename.replace('.ct', '.png'))
    print(f"\nTargeting {filename} -> {os.path.basename(out_png)}")

    # Clear clipboard with retry
    for _ in range(5):
        if user32.OpenClipboard(0):
            user32.EmptyClipboard()
            user32.CloseClipboard()
            break
        time.sleep(0.3)

    proc = subprocess.Popen([FLUIDSIM_EXE, src_path], cwd=FLUIDSIM_DIR)
    time.sleep(3.5) # generous startup wait

    main_hwnd = None
    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)

    def enum_main(hwnd, extra):
        nonlocal main_hwnd
        if user32.IsWindowVisible(hwnd):
            pid = ctypes.c_ulong()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value == proc.pid:
                hmenu = user32.GetMenu(hwnd)
                if hmenu:
                    main_hwnd = hwnd
        return True

    user32.EnumWindows(WNDENUMPROC(enum_main), 0)

    if not main_hwnd:
        print(f"  ERROR: Main window not found for {filename}")
        proc.terminate()
        return False

    user32.ShowWindow(main_hwnd, 3) # SW_MAXIMIZE
    time.sleep(0.5)

    # Trigger Fit to Window (35262)
    user32.SendMessageW(main_hwnd, 0x0111, 35262, 0)
    time.sleep(0.4)

    # Select All (35222)
    user32.SendMessageW(main_hwnd, 0x0111, 35222, 0)
    time.sleep(0.4)

    # Copy (32895)
    user32.SendMessageW(main_hwnd, 0x0111, 32895, 0)
    time.sleep(0.6)

    cb_img = None
    for attempt in range(5):
        try:
            cb_img = ImageGrab.grabclipboard()
            if cb_img and isinstance(cb_img, Image.Image):
                break
        except Exception as e:
            print(f"  Attempt {attempt+1} clipboard read error: {e}")
        time.sleep(0.4)

    proc.terminate()
    try:
        proc.wait(timeout=2)
    except:
        pass

    if cb_img and isinstance(cb_img, Image.Image) and cb_img.size[0] > 50:
        padded = ImageOps.expand(cb_img, border=35, fill='white')
        padded.save(out_png)
        print(f"  SUCCESS: {filename} captured, size={padded.size}")
        return True
    else:
        print(f"  FAILED to grab clipboard for {filename}")
        return False

if __name__ == "__main__":
    for f in files_to_capture:
        capture_single(f)
        time.sleep(1.0)
    print("\nTargeted capture finished.")
