# -*- coding: utf-8 -*-
import os, time, subprocess, ctypes
from ctypes import wintypes
from PIL import Image, ImageGrab, ImageOps

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

FLUIDSIM_EXE = r"C:\Users\jr10p\Downloads\fluid sim-20260527T161922Z-3-001-20261103\fluid sim\Pneumatic\bin\fl_sim_p.exe"
FLUIDSIM_DIR = r"C:\Users\jr10p\Downloads\fluid sim-20260527T161922Z-3-001-20261103\fluid sim\Pneumatic\bin"
test_ct = r"C:\Users\jr10p\Downloads\guia1_logica_de_fluido\guia1_logica_de_fluido\reto9.ct"

def test_reto9():
    proc = subprocess.Popen([FLUIDSIM_EXE, test_ct], cwd=FLUIDSIM_DIR)
    time.sleep(2.5)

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
        print("Main window not found")
        proc.terminate()
        return

    # Clear clipboard before copying
    user32.OpenClipboard(0)
    user32.EmptyClipboard()
    user32.CloseClipboard()

    # Send Select All (35222)
    user32.SendMessageW(main_hwnd, 0x0111, 35222, 0)
    time.sleep(0.3)

    # Send Copy (32895)
    user32.SendMessageW(main_hwnd, 0x0111, 32895, 0)
    time.sleep(0.5)

    cb_img = ImageGrab.grabclipboard()
    if cb_img:
        # Add 30px white padding
        padded = ImageOps.expand(cb_img, border=30, fill='white')
        out_p = r"C:\Users\jr10p\source\repos\SIFTC\test_reto9_padded.png"
        padded.save(out_p)
        print(f"Reto 9 grabbed successfully! size={padded.size}, saved to {out_p}")
    else:
        print("Failed to grab clipboard for reto9")

    proc.terminate()

if __name__ == "__main__":
    test_reto9()
