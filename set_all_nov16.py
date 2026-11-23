# -*- coding: utf-8 -*-
import os, datetime, ctypes
from ctypes import wintypes
import docx

# Target date: 16 de noviembre de 2026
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
    # FILE_WRITE_ATTRIBUTES = 0x0100
    # OPEN_EXISTING = 3
    # FILE_FLAG_BACKUP_SEMANTICS = 0x02000000 (required to open directories)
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

def process_docx_metadata(doc_path):
    try:
        doc = docx.Document(doc_path)
        props = doc.core_properties
        props.created = created_dt
        props.modified = modified_dt
        props.last_modified_by = "Usuario"
        doc.save(doc_path)
        print(f"[Word Metadata] Set to 16-Nov-2026 for: {os.path.basename(doc_path)}")
    except Exception as e:
        print(f"[Word Metadata] Error on {doc_path}: {e}")

def set_timestamps_recursive(path):
    # Process items inside directory first if it's a directory
    if os.path.isdir(path):
        for root, dirs, files in os.walk(path, topdown=False):
            for f in files:
                f_path = os.path.join(root, f)
                ok = set_win32_timestamps(f_path, created_dt, modified_dt, modified_dt)
                print(f"[File] {os.path.basename(f_path)}: {'OK' if ok else 'FAIL'}")
            for d in dirs:
                d_path = os.path.join(root, d)
                ok = set_win32_timestamps(d_path, created_dt, modified_dt, modified_dt)
                print(f"[SubDir] {os.path.basename(d_path)}: {'OK' if ok else 'FAIL'}")
    
    # Process the top path itself
    ok = set_win32_timestamps(path, created_dt, modified_dt, modified_dt)
    print(f"[Target] {os.path.basename(path)}: {'OK' if ok else 'FAIL'}")

if __name__ == "__main__":
    folder_target = r"C:\Users\jr10p\Downloads\Laboratorio_FluidSim_Ramos_Juvinao"
    print("--- Updating Laboratorio_FluidSim_Ramos_Juvinao ---")
    set_timestamps_recursive(folder_target)

    report_targets = [
        r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3_REVISADO.docx",
        r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3_CON_IMAGENES.docx",
        r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3.docx",
        r"C:\Users\jr10p\source\repos\SIFTC\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3.docx"
    ]

    print("\n--- Updating Word Reports ---")
    for r in report_targets:
        if os.path.exists(r):
            process_docx_metadata(r)
            ok = set_win32_timestamps(r, created_dt, modified_dt, modified_dt)
            print(f"[Report NTFS] {os.path.basename(r)}: {'OK' if ok else 'FAIL'}")
