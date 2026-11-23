# -*- coding: utf-8 -*-
import os, time, subprocess, ctypes
from ctypes import wintypes
from PIL import Image

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

FLUIDSIM_EXE = r"C:\Users\jr10p\Downloads\fluid sim-20260527T161922Z-3-001-20261103\fluid sim\Pneumatic\bin\fl_sim_p.exe"
FLUIDSIM_DIR = r"C:\Users\jr10p\Downloads\fluid sim-20260527T161922Z-3-001-20261103\fluid sim\Pneumatic\bin"

test_ct = r"C:\Users\jr10p\Downloads\guia2_automatizacion\guia2_automatizacion\reto4.ct"

class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ('biSize', wintypes.DWORD),
        ('biWidth', wintypes.LONG),
        ('biHeight', wintypes.LONG),
        ('biPlanes', wintypes.WORD),
        ('biBitCount', wintypes.WORD),
        ('biCompression', wintypes.DWORD),
        ('biSizeImage', wintypes.DWORD),
        ('biXPelsPerMeter', wintypes.LONG),
        ('biYPelsPerMeter', wintypes.LONG),
        ('biClrUsed', wintypes.DWORD),
        ('biClrImportant', wintypes.DWORD)
    ]

def dump_menus(hmenu, indent=""):
    count = user32.GetMenuItemCount(hmenu)
    for i in range(count):
        buf = ctypes.create_unicode_buffer(256)
        # MENUITEMINFO
        sub = user32.GetSubMenu(hmenu, i)
        cmd_id = user32.GetMenuItemID(hmenu, i)
        user32.GetMenuStringW(hmenu, i, buf, 256, 0x0400) # MF_BYPOSITION
        text = buf.value
        if sub:
            print(f"{indent}[Submenu] {text}")
            dump_menus(sub, indent + "  ")
        else:
            print(f"{indent}Item: '{text}' -> ID={cmd_id}")

def test_fit_to_window():
    proc = subprocess.Popen([FLUIDSIM_EXE, test_ct], cwd=FLUIDSIM_DIR)
    time.sleep(2.5)

    main_hwnd = None
    circuit_hwnd = None

    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)

    def enum_main(hwnd, extra):
        nonlocal main_hwnd
        if user32.IsWindowVisible(hwnd):
            pid = ctypes.c_ulong()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value == proc.pid:
                buff = ctypes.create_unicode_buffer(512)
                user32.GetWindowTextW(hwnd, buff, 512)
                # Check if it has a menu
                hmenu = user32.GetMenu(hwnd)
                if hmenu:
                    main_hwnd = hwnd
                    print(f"Found main_hwnd={hwnd}, title='{buff.value}', hmenu={hmenu}")
        return True

    user32.EnumWindows(WNDENUMPROC(enum_main), 0)

    if not main_hwnd:
        print("Main window not found!")
        proc.terminate()
        return

    # Maximize main window
    user32.ShowWindow(main_hwnd, 3) # SW_MAXIMIZE
    time.sleep(0.5)

    def enum_child(hwnd, extra):
        nonlocal circuit_hwnd
        buff = ctypes.create_unicode_buffer(512)
        user32.GetWindowTextW(hwnd, buff, 512)
        if 'reto4' in buff.value.lower() or '.ct' in buff.value.lower():
            circuit_hwnd = hwnd
            print(f"Found child circuit_hwnd={hwnd}, title='{buff.value}'")
        return True

    user32.EnumChildWindows(main_hwnd, WNDENUMPROC(enum_child), 0)

    if not circuit_hwnd:
        print("Child circuit window not found!")
        proc.terminate()
        return

    # Maximize child window
    user32.ShowWindow(circuit_hwnd, 3) # SW_MAXIMIZE
    time.sleep(0.5)

    # Check menu items
    hmenu = user32.GetMenu(main_hwnd)
    print("\n--- Main Menu Structure ---")
    dump_menus(hmenu)

    # Test sending WM_COMMAND 35262 (Fit to Window)
    print("\nSending WM_COMMAND 35262 to main_hwnd...")
    user32.SendMessageW(main_hwnd, 0x0111, 35262, 0)
    time.sleep(0.5)

    # Capture circuit window
    rect = wintypes.RECT()
    user32.GetWindowRect(circuit_hwnd, ctypes.byref(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top
    print(f"circuit_hwnd rect: {w}x{h}")

    hwndDC = user32.GetWindowDC(circuit_hwnd)
    mfcDC = gdi32.CreateCompatibleDC(hwndDC)
    saveBitMap = gdi32.CreateCompatibleBitmap(hwndDC, w, h)
    gdi32.SelectObject(mfcDC, saveBitMap)

    user32.PrintWindow(circuit_hwnd, mfcDC, 2)

    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = -h
    bmi.biPlanes = 1
    bmi.biBitCount = 32

    buffer = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mfcDC, saveBitMap, 0, h, buffer, ctypes.byref(bmi), 0)
    img = Image.frombuffer('RGBA', (w, h), buffer, 'raw', 'BGRA', 0, 1).convert('RGB')

    gdi32.DeleteObject(saveBitMap)
    gdi32.DeleteDC(mfcDC)
    user32.ReleaseDC(circuit_hwnd, hwndDC)

    proc.terminate()

    out_test = r"C:\Users\jr10p\source\repos\SIFTC\test_reto4_raw.png"
    img.save(out_test)
    print(f"Saved raw test image: {out_test}, size={img.size}")

if __name__ == "__main__":
    test_fit_to_window()
