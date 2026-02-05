import os
import tkinter as tk
from tkinter import PhotoImage
from PIL import Image, ImageTk
from tkinterdnd2 import TkinterDnD, DND_FILES
from typing import Callable, Optional # Added for type hinting callbacks and optional types

from core.utils import resource_path
from config import settings
from app.dialogs import WarningWindow # Importar las nuevas clases de diálogo
from app.about_window import AboutWindow
from pathlib import Path # For type hinting file paths
from core.i18n import _ # Importar la función _ desde el nuevo módulo i18n
from core.image_manager import ImageManager

class MainWindow(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()
        self.withdraw()

        self.title(_("ICO Converter"))
        self.geometry(settings.settings.WINDOW_SIZE)
        self.resizable(False, False)
        self.configure(bg=settings.settings.COLOR_PRIMARY)

        self.icon_path = resource_path("assets/images/icon.ico")
        if os.path.exists(self.icon_path):
            self.iconbitmap(self.icon_path)

        self.boton_photo = None
        self.logo_photo = None
        self.robot_photo = None # Initialize robot_photo
        self.preview_img = None
        self.info_window = None
        self.warning_window = None
        self.current_image_path: Optional[Path] = None
        self.dpi_scale_factor = self.tk.call("tk", "scaling")
        self.image_manager = ImageManager(self.dpi_scale_factor)
        
        self._load_assets()
        self._create_widgets()
        self._center_window()

        self.deiconify()

    def set_cursor(self, cursor_name: str) -> None:
        self.config(cursor=cursor_name)
        self.update_idletasks()

    def refresh_texts(self) -> None:
        self.title(_("ICO Converter"))
        self.drop_area.config(text=_("Arrastra tu imagen aquí\n\u200b\no haz clic para seleccionar"))
        if self.boton_photo:
            self.convert_btn.config(text=_("Convertir a .ico"))
            self.exit_btn.config(text=_("Salir"))
        else:
            self.convert_btn.config(text=_("Convertir"))
            self.exit_btn.config(text=_("Salir"))

    def _center_window(self) -> None:
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _load_assets(self) -> None:
        self.boton_photo = self.image_manager.load("assets/images/boton.png", size=(150, 55),
                                                    add_shadow_effect=True, shadow_offset=(5, 5), shadow_color=(1, 34, 50, 100))
        self.open_button_photo = self.image_manager.load("assets/images/boton1.png", size=(150, 55),
                                                          add_shadow_effect=True, shadow_offset=(5, 5), shadow_color=(1, 34, 50, 100))
        self.robot_photo = self.image_manager.load("assets/images/robot.png", size=(180, 180), add_shadow_effect=True)
        
        # Load drag_drop_icon.png with top and bottom padding
        self.drag_drop_icon_photo = self.image_manager.load(image_path="assets/images/drag_drop_icon.png", 
                                                             size=(64, 64), 
                                                             add_shadow_effect=False,
                                                             add_top_padding=10,    # 10 pixels top padding
                                                             add_bottom_padding=20) # 20 pixels bottom padding
        
        # Load scaled version of drag_drop_icon.png for hover state, with same padding
        hover_scale = 1.05
        hover_size = (int(64 * hover_scale), int(64 * hover_scale))
        self.drag_drop_icon_hover_photo = self.image_manager.load(image_path="assets/images/drag_drop_icon.png", 
                                                                   size=hover_size, 
                                                                   add_shadow_effect=False,
                                                                   add_top_padding=10, 
                                                                   add_bottom_padding=20)


    def _create_widgets(self) -> None:
        # Cargar y mostrar el título como imagen
        self.titulo_img = self.image_manager.load("assets/images/titulo.png", size=(280, 70),
                                                    add_shadow_effect=True, apply_emboss=False) # <--- Título con
        # sombra
        self.titulo_label = tk.Label(self, image=self.titulo_img, bg=settings.settings.COLOR_PRIMARY,
                                     cursor="hand2")
        self.titulo_label.pack(pady=(30, 10))
        self.titulo_label.bind("<Button-1>", lambda e: self.show_info_window())


        self.preview_frame = tk.Frame(self, width=280, height=280, bg=settings.settings.COLOR_BACKGROUND_DRAG_DROP)
        self.preview_frame.pack_propagate(False)
        self.preview_frame.pack(pady=15)

        self.drop_area = tk.Label(self.preview_frame,
                                  text=_("Arrastra tu imagen aquí\n\u200b\no haz clic para seleccionar"),
                                  font=settings.settings.FONT_BODY,
                                  bg=settings.settings.COLOR_BACKGROUND_DRAG_DROP, fg=settings.settings.COLOR_TEXT,
                                  width=35,
                                  relief="ridge", bd=4, cursor="hand2", anchor="center",
                                  highlightbackground=settings.settings.COLOR_DROP_AREA_BORDER, highlightthickness=3,
                                  image=self.drag_drop_icon_photo,
                                  compound="top"
                                  )
        self.drop_area.image = self.drag_drop_icon_photo # Keep a reference
        self.drop_area.pack(fill="both", expand=True)

        self.status_label = tk.Label(self, text="", font=settings.settings.FONT_BODY_BOLD,
                                     fg=settings.settings.COLOR_TEXT, bg=settings.settings.COLOR_PRIMARY,
      wraplength=450, justify="center",
                                     anchor="n")
        self.status_label.pack(pady=0)

        button_frame = tk.Frame(self, bg=settings.settings.COLOR_PRIMARY)
        button_frame.pack(pady=0)

        self.convert_btn = self._create_image_button(button_frame, _("Convertir a .ico"))
        self.convert_btn.pack(pady=(60, 10))

        self.open_folder_btn = self._create_image_button(button_frame, _("Abrir"), image=self.open_button_photo)
        self.open_folder_btn.pack(pady=(5, 10))

        self.exit_btn = self._create_image_button(button_frame, _("Salir"))
        self.exit_btn.pack(pady=(5, 5))

    def _create_image_button(self, parent: tk.Frame, text: str, command=None, image: Optional[ImageTk.PhotoImage] = None) -> tk.Button:
        """
        Crea y configura un botón con una imagen de fondo.
        Los comandos se asignan desde el controller o se pueden pasar directamente.
        """
        image_to_use = image if image is not None else self.boton_photo
        button_args = {
            "text": text,
            "font": settings.settings.FONT_BODY_BOLD,
            "command": command,
            "bg": settings.settings.COLOR_PRIMARY,
            "fg": settings.settings.COLOR_TEXT,
            "bd": 0,
            "cursor": "hand2",
            "highlightbackground": settings.settings.COLOR_ACCENT,
            "highlightthickness": 2,
            "activebackground": settings.settings.COLOR_PRIMARY,
            "activeforeground": settings.settings.COLOR_ACCENT,
            "image": image_to_use,
            "compound": "center"
        }
        button = tk.Button(parent, **button_args)
        button.bind("<Enter>", lambda e: button.config(fg=settings.settings.COLOR_ACCENT))
        button.bind("<Leave>", lambda e: button.config(fg=settings.settings.COLOR_TEXT))
        return button

    def set_drop_callbacks(self, drop_callback: Callable[[tk.Event], None], click_callback: Callable[[tk.Event], None]) -> None:
        self.drop_area.drop_target_register(DND_FILES)
        self.drop_area.dnd_bind("<<Drop>>", drop_callback)
        self.drop_area.bind("<Button-1>", click_callback)
        self.drop_area.bind("<Enter>", lambda e: self.drop_area.config(bg=settings.settings.COLOR_BACKGROUND_DRAG_DROP_HOVER))
        self.drop_area.bind("<Leave>", lambda e: self.drop_area.config(bg=settings.settings.COLOR_BACKGROUND_DRAG_DROP))
        # Add handlers for drag enter/leave
        self.drop_area.dnd_bind("<<DropEnter>>", self._on_drag_enter)
        self.drop_area.dnd_bind("<<DropLeave>>", self._on_drag_leave)

    def set_button_commands(self, convert_cmd: Callable, exit_cmd: Callable, open_folder_cmd: Callable) -> None:
        self.convert_btn.config(command=convert_cmd)
        self.exit_btn.config(command=exit_cmd)
        self.open_folder_btn.config(command=open_folder_cmd)

    def _on_drag_enter(self, event: tk.Event) -> None:
        self.drop_area.config(text=_("Suelta la imagen"), image=self.drag_drop_icon_hover_photo, font=settings.settings.FONT_BODY_BOLD)
        self.drop_area.image = self.drag_drop_icon_hover_photo # Keep reference
        self.drop_area.config(bg=settings.settings.COLOR_ACCENT) # Change background on drag enter

    def _on_drag_leave(self, event: tk.Event) -> None:
        self.drop_area.config(text=_("Arrastra tu imagen aquí\n\u200b\no haz clic para seleccionar"), image=self.drag_drop_icon_photo, font=settings.settings.FONT_BODY)
        self.drop_area.image = self.drag_drop_icon_photo # Keep reference
        self.drop_area.config(bg=settings.settings.COLOR_BACKGROUND_DRAG_DROP) # Revert background

    def reset_drop_area_ui(self) -> None:
        self.drop_area.config(text=_("Arrastra tu imagen aquí\n\u200b\no haz clic para seleccionar"), image=self.drag_drop_icon_photo, font=settings.settings.FONT_BODY)
        self.drop_area.image = self.drag_drop_icon_photo
        self.drop_area.config(bg=settings.settings.COLOR_BACKGROUND_DRAG_DROP)

    def show_info_window(self) -> None:
        if self.info_window and self.info_window.winfo_exists():
            self.info_window.lift()
            return
        # Instanciar la nueva clase AboutWindow
        self.info_window = AboutWindow(self, self.image_manager, self.icon_path)

    def show_warning_window(self, message: str) -> None:
        """
        Muestra una ventana de advertencia.
        Espera que el 'message' ya esté traducido.
        """
        if self.warning_window and self.warning_window.winfo_exists():
            return
        # Instanciar la nueva clase WarningWindow
        self.warning_window = WarningWindow(self, message, self.image_manager)

    # El método _center_popup ha sido movido a BaseDialog y ya no es necesario aquí

    def update_preview_image(self, pil_image: Image.Image) -> None:
        preview = pil_image.copy()
        preview.thumbnail((250, 250), Image.LANCZOS)
        self.preview_img = ImageTk.PhotoImage(preview)
        self.drop_area.config(image=self.preview_img, text="")

    def clear_preview_image(self) -> None:
        self.preview_img = None
        self.current_image_path = None # Added this line
        self.drop_area.config(image=self.drag_drop_icon_photo, text=_("Arrastra tu imagen aquí\n\u200b\no haz clic para seleccionar"), bg=settings.settings.COLOR_BACKGROUND_DRAG_DROP, font=settings.settings.FONT_BODY)
        self.drop_area.image = self.drag_drop_icon_photo # Keep a reference to prevent garbage collection

    def set_status(self, text: str) -> None:
        self.status_label.config(text=text)
        self.update_idletasks()
        if hasattr(self, '_status_timer'):
            self.after_cancel(self._status_timer)
        self._status_timer = self.after(5000, lambda: self.status_label.config(text=""))
