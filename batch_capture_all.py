# -*- coding: utf-8 -*-
import os, time, subprocess, ctypes
from ctypes import wintypes
from PIL import Image, ImageGrab, ImageOps

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

FLUIDSIM_EXE = r"C:\Users\jr10p\Downloads\fluid sim-20260527T161922Z-3-001-20261103\fluid sim\Pneumatic\bin\fl_sim_p.exe"
FLUIDSIM_DIR = r"C:\Users\jr10p\Downloads\fluid sim-20260527T161922Z-3-001-20261103\fluid sim\Pneumatic\bin"

OUTPUT_BASE = r"C:\Users\jr10p\Downloads\Capturas_FluidSIM"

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

def capture_single_circuit(ct_path, out_png):
    filename = os.path.basename(ct_path)
    print(f"\nProcessing {filename} -> {os.path.basename(out_png)}")

    # Clear clipboard before starting
    try:
        if user32.OpenClipboard(0):
            user32.EmptyClipboard()
            user32.CloseClipboard()
    except Exception as e:
        print(f"  Note: error clearing clipboard: {e}")

    proc = subprocess.Popen([FLUIDSIM_EXE, ct_path], cwd=FLUIDSIM_DIR)
    time.sleep(2.2)

    main_hwnd = None
    circuit_hwnd = None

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

    # Maximize main window
    user32.ShowWindow(main_hwnd, 3) # SW_MAXIMIZE
    time.sleep(0.3)

    # Find child window
    def enum_child(hwnd, extra):
        nonlocal circuit_hwnd
        buff = ctypes.create_unicode_buffer(512)
        user32.GetWindowTextW(hwnd, buff, 512)
        val = buff.value.lower()
        if '.ct' in val or filename.lower() in val:
            circuit_hwnd = hwnd
        return True

    user32.EnumChildWindows(main_hwnd, WNDENUMPROC(enum_child), 0)

    if circuit_hwnd:
        user32.ShowWindow(circuit_hwnd, 3) # SW_MAXIMIZE
        time.sleep(0.3)

    # Trigger Fit to Window (35262)
    user32.SendMessageW(main_hwnd, 0x0111, 35262, 0)
    time.sleep(0.2)

    # Method 1: Vector copy via Select All (35222) + Copy (32895)
    user32.SendMessageW(main_hwnd, 0x0111, 35222, 0) # Select All
    time.sleep(0.3)
    user32.SendMessageW(main_hwnd, 0x0111, 32895, 0) # Copy
    time.sleep(0.4)

    cb_img = ImageGrab.grabclipboard()
    if cb_img and isinstance(cb_img, Image.Image) and cb_img.size[0] > 50 and cb_img.size[1] > 50:
        # Check that it actually has content
        padded = ImageOps.expand(cb_img, border=35, fill='white')
        padded.save(out_png)
        print(f"  SUCCESS (Clipboard Vector): size={padded.size}")
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except:
            pass
        return True

    print("  Clipboard grab failed or empty, falling back to PrintWindow...")

    # Method 2: Fallback via PrintWindow
    target_hwnd = circuit_hwnd if circuit_hwnd else main_hwnd
    rect = wintypes.RECT()
    user32.GetWindowRect(target_hwnd, ctypes.byref(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top

    hwndDC = user32.GetWindowDC(target_hwnd)
    mfcDC = gdi32.CreateCompatibleDC(hwndDC)
    saveBitMap = gdi32.CreateCompatibleBitmap(hwndDC, w, h)
    gdi32.SelectObject(mfcDC, saveBitMap)

    user32.PrintWindow(target_hwnd, mfcDC, 2)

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
    user32.ReleaseDC(target_hwnd, hwndDC)
    proc.terminate()
    try:
        proc.wait(timeout=2)
    except:
        pass

    # Crop out child window title and scrollbars
    canvas = img.crop((15, 38, w - 24, h - 24))
    cw, ch = canvas.size

    dark_x = []
    dark_y = []
    for y in range(ch):
        for x in range(cw):
            r, g, b = canvas.getpixel((x, y))
            if r < 240 or g < 240 or b < 240:
                dark_x.append(x)
                dark_y.append(y)

    if dark_x:
        pad = 40
        crop_box = (
            max(0, min(dark_x) - pad),
            max(0, min(dark_y) - pad),
            min(cw, max(dark_x) + pad),
            min(ch, max(dark_y) + pad)
        )
        final_img = canvas.crop(crop_box)
    else:
        final_img = canvas

    final_img.save(out_png)
    print(f"  SUCCESS (PrintWindow): size={final_img.size}")
    return True

def run_all_batches():
    folders = {
        "Guia1": r"C:\Users\jr10p\Downloads\guia1_logica_de_fluido\guia1_logica_de_fluido",
        "Guia2": r"C:\Users\jr10p\Downloads\guia2_automatizacion\guia2_automatizacion",
        "Guia3": r"C:\Users\jr10p\Downloads\guia3_desarrollo_practico\guia3_desarrollo_practico"
    }

    total_count = 0
    success_count = 0

    for subfolder, src_dir in folders.items():
        dst_dir = os.path.join(OUTPUT_BASE, subfolder)
        os.makedirs(dst_dir, exist_ok=True)
        files = sorted([f for f in os.listdir(src_dir) if f.endswith('.ct')])
        print(f"\n==========================================")
        print(f"Processing {subfolder}: {len(files)} files")
        print(f"==========================================")

        for f in files:
            src_path = os.path.join(src_dir, f)
            out_png = os.path.join(dst_dir, f.replace('.ct', '.png'))
            total_count += 1
            try:
                ok = capture_single_circuit(src_path, out_png)
                if ok:
                    success_count += 1
            except Exception as e:
                print(f"  EXCEPTION on {f}: {e}")
            time.sleep(0.4)

    print(f"\n==========================================")
    print(f"COMPLETED: {success_count}/{total_count} circuits captured perfectly!")
    print(f"==========================================")

if __name__ == "__main__":
    run_all_batches()
