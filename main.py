# main.py
import sys
import os
from pathlib import Path

from app.controller import AppController
from app.main_window import MainWindow
from core.fonts import load_font, unload_font
from core.dpi import set_dpi_awareness
from core.i18n import load_translations


def resource_path(relative_path):
    try:
        base_path = Path(sys._MEIPASS)
    except AttributeError:
        base_path = Path(__file__).resolve().parent
    return str(base_path / relative_path)


load_translations("es")

FONT_PATHS = [
    resource_path("assets/fonts/InterVariable.ttf"),
]


def main():
    set_dpi_awareness()

    for font_path in FONT_PATHS:
        load_font(font_path)

    root = MainWindow()
    AppController(root)

    try:
        root.mainloop()
    finally:
        for font_path in FONT_PATHS:
            unload_font(font_path)


if __name__ == "__main__":
    main()
