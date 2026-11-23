# -*- coding: utf-8 -*-
import os, time, subprocess, ctypes
from ctypes import wintypes
from PIL import Image, ImageGrab

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

FLUIDSIM_EXE = r"C:\Users\jr10p\Downloads\fluid sim-20260527T161922Z-3-001-20261103\fluid sim\Pneumatic\bin\fl_sim_p.exe"
FLUIDSIM_DIR = r"C:\Users\jr10p\Downloads\fluid sim-20260527T161922Z-3-001-20261103\fluid sim\Pneumatic\bin"
test_ct = r"C:\Users\jr10p\Downloads\guia2_automatizacion\guia2_automatizacion\reto4.ct"

def test_clipboard_copy():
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

    # Send Select All (35222)
    print("Sending Select All (35222)...")
    user32.SendMessageW(main_hwnd, 0x0111, 35222, 0)
    time.sleep(0.3)

    # Send Copy (32895)
    print("Sending Copy (32895)...")
    user32.SendMessageW(main_hwnd, 0x0111, 32895, 0)
    time.sleep(0.5)

    # Inspect clipboard formats
    user32.OpenClipboard(0)
    fmt = 0
    formats = []
    while True:
        fmt = user32.EnumClipboardFormats(fmt)
        if fmt == 0:
            break
        buf = ctypes.create_unicode_buffer(256)
        user32.GetClipboardFormatNameW(fmt, buf, 256)
        formats.append((fmt, buf.value))
    user32.CloseClipboard()
    print(f"Clipboard formats available: {formats}")

    # Try ImageGrab.grabclipboard()
    cb_img = ImageGrab.grabclipboard()
    if cb_img:
        print(f"grabclipboard returned image! size={cb_img.size}, mode={cb_img.mode}")
        cb_img.save(r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_clipboard.png")
    else:
        print("grabclipboard returned None")

    proc.terminate()

if __name__ == "__main__":
    test_clipboard_copy()
