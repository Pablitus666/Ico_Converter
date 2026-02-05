import os
from tkinter import filedialog
from pathlib import Path

from typing import Optional

from app.main_window import MainWindow
from core.ico_converter import process_image_for_ico # Changed import
from core.image_session import ImageSession
from core.logger import get_logger
from core.i18n import _ # Importar la función _ desde el nuevo módulo i18n
from core.image_validator import validate_image, ValidationResult

logger = get_logger(__name__)

class AppController:
    def __init__(self, root: MainWindow) -> None:
        self.root = root
        self.session = ImageSession()
        self.last_output_dir: Optional[Path] = None # To store the directory of the last saved ICO
        logger.info(_("Aplicación iniciada."))

        self._bind_callbacks()

    def _bind_callbacks(self) -> None:
        self.root.set_drop_callbacks(
            drop_callback=self.handle_drop,
            click_callback=lambda e: self.select_image()
        )
        self.root.set_button_commands(
            convert_cmd=self.convert_image,
            exit_cmd=self.root.quit,
            open_folder_cmd=self.open_output_folder
        )
        self.root.bind("<Return>", lambda e: self.convert_image())
        self.root.bind("<Delete>", lambda e: self.clear_image())

    def select_image(self) -> None:
        self.root.set_status("") # Clear previous status message
        filetypes = [(_("Archivos de imagen"), "*.png *.jpg *.jpeg")] # Only show accepted formats
        path = filedialog.askopenfilename(title=_("Seleccionar imagen"), filetypes=filetypes)
        if path:
            validation_result = validate_image(Path(path))
            if not validation_result.is_valid:
                self.root.show_warning_window(_(validation_result.error_key))
                return
            self.set_image(path)

    def handle_drop(self, event) -> None:
        self.root.set_status("") # Clear previous status message
        path = event.data.strip("{}")
        # TkinterDnD2 can sometimes pass a list of files, but we only expect one for now
        if ";" in path: # Handle multiple files if dropped
            paths = path.split(";")
            path = paths[0] # Just take the first one for simplicity for now
        
        # Ensure path is a file and then validate
        if os.path.isfile(path):
            validation_result = validate_image(Path(path))
            if not validation_result.is_valid:
                self.root.show_warning_window(_(validation_result.error_key))
                self.root.reset_drop_area_ui() # Reset UI after invalid drop
                return
            self.set_image(path)

    def set_image(self, path: str) -> None:
        try:
            self.root.set_status(_("Cargando imagen..."))
            self.session.load(path)
            self.root.current_image_path = Path(path)
            self.root.update_preview_image(self.session.image)
            self.root.set_status(_("Imagen cargada correctamente ✅"))
            logger.info(_("Imagen cargada: %s"), path) # gettext style for variable string
        except Exception as e:
            self.root.set_status(_("❌ Error al cargar la imagen."))
            logger.exception(_("Error al cargar la imagen"))

    def convert_image(self) -> None:
        if not self.session.image:
            self.root.show_warning_window(_("Por favor agrega una imagen antes de convertir."))
            logger.warning(_("Intento de conversión sin imagen."))
            return
        
        self.root.set_cursor("watch")
        try:
            # Usar pathlib para un manejo de rutas más moderno y robusto
            image_path = Path(self.session.path)
            output_path = image_path.with_suffix(".ico")
            
            process_image_for_ico(self.session.image, str(output_path)) # Changed function call
            self.last_output_dir = output_path.parent # Store the directory
            
            self.root.set_status(_("✅ Guardado como: %s") % output_path.name) # Using %s for translation
            logger.info(_("Imagen convertida y guardada en: %s"), output_path) # gettext style for variable string
        except Exception as e:
            self.root.set_status(_("❌ Error al convertir la imagen."))
            logger.exception(_("Error al convertir la imagen"))
        finally:
            self.root.set_cursor("arrow")

    def clear_image(self) -> None:
        if self.session.path:
            logger.info(_("Imagen eliminada: %s"), self.session.path) # gettext style for variable string
        self.session.clear()
        self.root.clear_preview_image()
        self.root.set_status(_("Imagen eliminada ❌"))

    def open_output_folder(self) -> None:
        if self.last_output_dir and self.last_output_dir.is_dir():
            try:
                os.startfile(self.last_output_dir) # Windows specific
                logger.info("Carpeta de salida abierta: %s", self.last_output_dir)
            except Exception as e:
                self.root.show_warning_window(_("Error al abrir la carpeta de salida."))
                logger.exception("Error al abrir la carpeta de salida %s", self.last_output_dir)
        else:
            self.root.show_warning_window(_("No hay una carpeta de salida válida para abrir."))
            logger.warning("Intento de abrir carpeta de salida sin una ruta válida.")