# core/dpi.py
import ctypes

def set_dpi_awareness():
    """
    Sets the application to be DPI aware on Windows.
    This ensures the UI scales correctly on high-DPI displays.
    """
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        # This will fail on non-Windows systems, which is fine.
        # It might also fail on older versions of Windows.
        pass

def get_scaling_factor(window):
    """
    Gets the DPI scaling factor for a given tkinter window.
    """
    try:
        # Get the DPI for the window's monitor
        dpi = ctypes.windll.user32.GetDpiForWindow(window.winfo_id())
        # The default DPI is 96.
        return dpi / 96.0
    except (AttributeError, OSError):
        return 1.0
