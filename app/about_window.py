import os
import tkinter as tk
from tkinter import Toplevel
from PIL import Image, ImageTk, ImageOps

from core.utils import resource_path
from config import settings
from core.i18n import _
from core.image_manager import ImageManager

class AboutWindow(Toplevel):
    def __init__(self, parent, image_manager: ImageManager, icon_path=None):
        super().__init__(parent)
        self.withdraw()  # Evita parpadeo
        self.parent = parent
        self.image_manager = image_manager
        self.icon_path = icon_path
        self.image_cache = {}

        self.title(_("Información"))
        self.configure(bg=settings.settings.COLOR_PRIMARY)
        self.resizable(False, False)
        self.transient(parent)

        if self.icon_path and os.path.exists(self.icon_path):
            self.iconbitmap(self.icon_path)

        self._create_robot_image()
        self._create_widgets()
        self._center_popup(370, 230) # Restaurado al tamaño original

        self.deiconify()

    def _create_robot_image(self):
        """
        Procesa la imagen del robot para HiDPI y efectos, y la guarda en caché.
        """
        try:
            tk_scaling = self.tk.call('tk', 'scaling')
            render_scale = 2.5
            
            base_robot_path = resource_path("assets/images/robot.png")
            base_robot = Image.open(base_robot_path).convert("RGBA")

            display_width = 120 # Robot más pequeño
            final_width = int(display_width * tk_scaling)
            
            hd_render_width = int(final_width * render_scale)
            ratio = hd_render_width / base_robot.width
            hd_render_height = int(base_robot.height * ratio)
            
            hd_robot = base_robot.resize((hd_render_width, hd_render_height), Image.Resampling.LANCZOS)

            offset = int(2 * tk_scaling)
            if offset < 1: offset = 1

            composite_image = Image.new('RGBA', (hd_robot.width + offset, hd_robot.height + offset), (0, 0, 0, 0))
            alpha_mask = hd_robot.split()[-1]
            
            shadow_layer = ImageOps.colorize(alpha_mask, black=(0,0,0,0), white=(0,0,0,70))
            composite_image.paste(shadow_layer, (offset, offset), alpha_mask)
            
            highlight_layer = ImageOps.colorize(alpha_mask, black=(0,0,0,0), white=(255,255,255,70))
            composite_image.paste(highlight_layer, (0, 0), alpha_mask)

            composite_image.paste(hd_robot, (offset // 2, offset // 2), hd_robot)

            final_height = int(composite_image.height * final_width / composite_image.width)
            final_image = composite_image.resize((final_width, final_height), Image.Resampling.LANCZOS)

            self.image_cache['robot'] = ImageTk.PhotoImage(final_image)

        except Exception as e:
            print(f"❌ Error procesando la imagen del robot: {e}")
            try:
                img = Image.open(base_robot_path)
                self.image_cache['robot'] = ImageTk.PhotoImage(img.resize((100, int(100 * img.height / img.width))))
            except Exception as e2:
                print(f"❌ Fallback de carga de imagen también falló: {e2}")


    def _create_widgets(self):
        frame = tk.Frame(self, bg=settings.settings.COLOR_PRIMARY)
        frame.pack(padx=10, pady=10, fill="both", expand=True)

        # Configuración de grid del frame
        frame.grid_rowconfigure(0, weight=1) # Fila del mensaje
        frame.grid_rowconfigure(1, weight=1) # Fila de espacio vacío para distribuir uniformemente
        frame.grid_rowconfigure(2, weight=1) # Fila del botón
        frame.grid_columnconfigure(0, weight=1) # Columna del robot
        frame.grid_columnconfigure(1, weight=1) # Columna del mensaje y botón

        if 'robot' in self.image_cache:
            img_label = tk.Label(frame, image=self.image_cache['robot'], bg=settings.settings.COLOR_PRIMARY, bd=0, highlightthickness=0)
            img_label.grid(row=0, column=0, rowspan=3, padx=(0, 10), pady=5, sticky="nsew") # padx izquierdo reducido a 0

        message = tk.Label(
            frame,
            text=_("""Desarrollado por:\nPablo Téllez A.\n\nTarija - 2026"""), # Texto ajustado (interlineado reducido)
            justify="center",
            bg=settings.settings.COLOR_PRIMARY,
            fg=settings.settings.COLOR_TEXT,
            font=settings.settings.FONT_INFO,
            anchor="center",
            wraplength=170 # Añadido wraplength
        )
        message.grid(row=0, column=1, padx=(0, 25), pady=(10, 10), sticky="nsew") # padx derecho aumentado

        boton_photo = self.image_manager.load("assets/images/boton.png", size=(120, 45),
                                              add_shadow_effect=True, shadow_offset=(5, 5), shadow_color=(1, 34, 50, 100)) # Tamaño del botón aumentado
        close_btn = tk.Button(
            frame,
            text=_("Cerrar"),
            image=boton_photo,
            compound="center",
            font=settings.settings.FONT_BODY_BOLD,
            command=self.destroy,
            bg=settings.settings.COLOR_PRIMARY,
            fg=settings.settings.COLOR_TEXT,
            bd=0,
            cursor="hand2",
            highlightbackground=settings.settings.COLOR_ACCENT,
            highlightthickness=2,
            activebackground=settings.settings.COLOR_PRIMARY,
            activeforeground=settings.settings.COLOR_ACCENT
        )
        close_btn.image = boton_photo
        close_btn.grid(row=2, column=1, padx=(0, 10), pady=(5, 5), sticky="nsew") # padx derecho del botón se mantiene

        close_btn.bind("<Enter>", lambda e: close_btn.config(fg=settings.settings.COLOR_ACCENT))
        close_btn.bind("<Leave>", lambda e: close_btn.config(fg=settings.settings.COLOR_TEXT))

    def _center_popup(self, width, height):
        self.update_idletasks()
        x = (self.parent.winfo_screenwidth() // 2) - (width // 2)
        y = (self.parent.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")