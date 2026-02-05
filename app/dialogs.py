import os
import tkinter as tk
from tkinter import Toplevel
from PIL import Image, ImageTk

from core.utils import resource_path
from config import settings
from core.i18n import _ # Importar la función _ desde el nuevo módulo i18n
from core.image_manager import ImageManager

class BaseDialog(Toplevel):
    """Clase base para los diálogos personalizados."""
    def __init__(self, parent):
        super().__init__(parent)
        self.withdraw()  # Ocultar hasta que esté completamente configurado

        self.parent = parent
        self.config(bg=settings.settings.COLOR_PRIMARY)
        self.resizable(False, False)
        self.transient(parent)

        icon_path = resource_path("assets/images/icon.ico")
        if os.path.exists(icon_path):
            self.iconbitmap(icon_path)

    def _center_popup(self, width, height):
        self.update_idletasks()
        x = (self.parent.winfo_screenwidth() // 2) - (width // 2)
        y = (self.parent.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.deiconify() # Mostrar ventana centrada

    def _create_image_button(self, parent, text, image, command=None):
        button = tk.Button(parent, text=text, image=image, compound="center",
                           font=settings.settings.FONT_BODY_BOLD, command=command,
                           bg=settings.settings.COLOR_PRIMARY, fg=settings.settings.COLOR_TEXT, bd=0, cursor="hand2",
                           highlightbackground=settings.settings.COLOR_ACCENT, highlightthickness=2,
                           activebackground=settings.settings.COLOR_PRIMARY, activeforeground=settings.settings.COLOR_ACCENT)
        button.bind("<Enter>", lambda e: button.config(fg=settings.settings.COLOR_ACCENT))
        button.bind("<Leave>", lambda e: button.config(fg=settings.settings.COLOR_TEXT))
        return button





class WarningWindow(BaseDialog):
    def __init__(self, parent, message, image_manager: ImageManager):
        super().__init__(parent)
        self.image_manager = image_manager
        self.title(_("Advertencia"))
        
        # Forzar una actualización para asegurar que la ventana esté completamente lista antes de añadir widgets
        self.update_idletasks()
        self.parent.update_idletasks()

        label = tk.Label(self, text=message, font=settings.settings.FONT_BODY_BOLD,
                         fg=settings.settings.COLOR_TEXT, bg=settings.settings.COLOR_PRIMARY, wraplength=360, justify="center")
        label.pack(pady=(25, 10), fill="both", expand=True)

        self.boton_photo = self.image_manager.load("assets/images/boton.png", size=(100, 35),
                                                    add_shadow_effect=True, shadow_offset=(5, 5), shadow_color=(1, 34, 50, 100))
        ok_button = self._create_image_button(self, _("Aceptar"), self.boton_photo, self.destroy)
        ok_button.pack(pady=(0, 20))
        
        self._center_popup(width=400, height=150)
