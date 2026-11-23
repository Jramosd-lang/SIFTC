# -*- coding: utf-8 -*-
import os, datetime, ctypes
from ctypes import wintypes

zip_path = r"C:\Users\jr10p\Downloads\Laboratorio_FluidSim_Ramos_Juvinao.zip"

created_dt = datetime.datetime(2026, 11, 16, 10, 15, 30)
modified_dt = datetime.datetime(2026, 11, 16, 19, 45, 20)

kernel32 = ctypes.windll.kernel32

class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

def datetime_to_filetime(dt):
    EPOCH_AS_FILETIME = 116444736000000000
    HUNDREDS_OF_NANOSECONDS = 10000000
    timestamp = dt.timestamp()
    ft_val = int(timestamp * HUNDREDS_OF_NANOSECONDS) + EPOCH_AS_FILETIME
    low = ft_val & 0xFFFFFFFF
    high = (ft_val >> 32) & 0xFFFFFFFF
    return FILETIME(low, high)

def set_win32_timestamps(filepath, c_time, w_time, a_time):
    handle = kernel32.CreateFileW(
        filepath,
        0x0100,
        0,
        None,
        3,
        0x02000000,
        None
    )
    if handle == -1 or handle == 0:
        return False
    
    ft_create = datetime_to_filetime(c_time)
    ft_access = datetime_to_filetime(a_time)
    ft_write = datetime_to_filetime(w_time)
    
    ok = kernel32.SetFileTime(handle, ctypes.byref(ft_create), ctypes.byref(ft_access), ctypes.byref(ft_write))
    kernel32.CloseHandle(handle)
    return bool(ok)

if __name__ == "__main__":
    ok = set_win32_timestamps(zip_path, created_dt, modified_dt, modified_dt)
    print(f"Set timestamps on {zip_path}: {'OK' if ok else 'FAIL'}")
