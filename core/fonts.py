# core/fonts.py
import platform
import ctypes
import os
import sys # Añadir para resource_path
from pathlib import Path

def resource_path(relative_path):
    try:
        base_path = Path(sys._MEIPASS)
    except Exception:
        base_path = Path(os.path.abspath("."))
    return str(base_path / relative_path)

def load_font(font_path: str) -> None:
    if platform.system() == "Windows":
        try:
            FR_PRIVATE = 0x10
            FR_NOT_ENUM = 0x20
            ctypes.windll.gdi32.AddFontResourceExW(str(font_path), FR_PRIVATE | FR_NOT_ENUM, 0)
        except Exception as e:
            print(f"Error cargando fuente {font_path}: {e}")

def unload_font(font_path: str) -> None:
    if platform.system() == "Windows":
        try:
            FR_PRIVATE = 0x10
            FR_NOT_ENUM = 0x20
            ctypes.windll.gdi32.RemoveFontResourceExW(str(font_path), FR_PRIVATE | FR_NOT_ENUM, 0)
        except Exception as e:
            print(f"Error descargando fuente {font_path}: {e}")