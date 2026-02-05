# config/settings.py
from dataclasses import dataclass, field
from typing import Tuple

@dataclass(frozen=True) # frozen=True makes instances immutable, suitable for settings
class Settings:
    # --- Colors ---
    COLOR_PRIMARY: str = "#023047"
    COLOR_SECONDARY: str = "#219EBC"
    COLOR_ACCENT: str = "#F3AB2A" # Revertido a amarillo para hover de botones
    COLOR_DROP_AREA_BORDER: str = "#3FA9C4" # Nuevo color para el borde del área de drop
    COLOR_TEXT: str = "#EAF6F8"
    COLOR_BACKGROUND_DRAG_DROP: str = "#0B1F2A" 
    COLOR_BACKGROUND_DRAG_DROP_HOVER: str = "#112F3C"

    # --- Typography ---
    FONT_FAMILY: str = "Inter"
    FONT_TITLE: Tuple[str, int, str] = field(default=(FONT_FAMILY, 22, "bold"))
    FONT_BODY_BOLD: Tuple[str, int, str] = field(default=(FONT_FAMILY, 12, "bold"))
    FONT_BODY: Tuple[str, int, str] = field(default=(FONT_FAMILY, 12))
    FONT_INFO: Tuple[str, int, str] = field(default=(FONT_FAMILY, 14, "bold"))

    # --- Window Settings ---
    WINDOW_SIZE: str = "520x760"

    # --- Image Processing Settings ---
    MAX_IMAGE_SIZE: int = 4096 # Maximum width or height for input image
    SMART_ZOOM_MARGIN: float = 0.9 # Margin for smart zoom (e.g., 90% of target size)

# Create a singleton instance of settings
settings = Settings()