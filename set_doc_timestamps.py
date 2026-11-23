# -*- coding: utf-8 -*-
import os, datetime, ctypes
from ctypes import wintypes
import docx

# Target files
targets = [
    r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3_REVISADO.docx",
    r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3_CON_IMAGENES.docx",
    r"C:\Users\jr10p\source\repos\SIFTC\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3.docx"
]

# Date: Antes de ayer -> Tuesday, November 17, 2026
# Created: 2026-11-17 14:15:20
# Modified: 2026-11-17 18:36:45
created_dt = datetime.datetime(2026, 11, 17, 14, 15, 20)
modified_dt = datetime.datetime(2026, 11, 17, 18, 36, 45)

# Win32 FILETIME setup
kernel32 = ctypes.windll.kernel32

class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

def datetime_to_filetime(dt):
    # Convert datetime to Windows FILETIME (100-nanosecond intervals since Jan 1, 1601 UTC)
    # Filetime epoch difference
    EPOCH_AS_FILETIME = 116444736000000000
    HUNDREDS_OF_NANOSECONDS = 10000000
    timestamp = dt.timestamp()
    ft_val = int(timestamp * HUNDREDS_OF_NANOSECONDS) + EPOCH_AS_FILETIME
    low = ft_val & 0xFFFFFFFF
    high = (ft_val >> 32) & 0xFFFFFFFF
    return FILETIME(low, high)

def set_win32_file_times(filepath, c_time, w_time, a_time):
    # FILE_WRITE_ATTRIBUTES = 0x0100
    # OPEN_EXISTING = 3
    # FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
    handle = kernel32.CreateFileW(
        filepath,
        0x0100, # FILE_WRITE_ATTRIBUTES
        0,
        None,
        3, # OPEN_EXISTING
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

def process_file(path):
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return

    # 1. Update internal DOCX core properties (metadata seen inside Word -> File -> Info)
    try:
        doc = docx.Document(path)
        props = doc.core_properties
        props.created = created_dt
        props.modified = modified_dt
        props.last_modified_by = "Usuario"
        doc.save(path)
        print(f"[Word Metadata] Updated internal docx properties for: {os.path.basename(path)}")
    except Exception as e:
        print(f"[Word Metadata] Error updating {path}: {e}")

    # 2. Update filesystem timestamps (Creation, LastWrite, LastAccess seen in Windows Explorer)
    try:
        ok = set_win32_file_times(path, created_dt, modified_dt, modified_dt)
        if ok:
            print(f"[Filesystem] Successfully updated NTFS timestamps for: {os.path.basename(path)}")
        else:
            # Fallback to os.utime for at least mtime/atime
            epoch_time = modified_dt.timestamp()
            os.utime(path, (epoch_time, epoch_time))
            print(f"[Filesystem] Fallback os.utime applied for: {os.path.basename(path)}")
    except Exception as e:
        print(f"[Filesystem] Error setting timestamps on {path}: {e}")

if __name__ == "__main__":
    for p in targets:
        process_file(p)
