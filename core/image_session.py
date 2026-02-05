from PIL import Image
import os

class ImageSession:
    def __init__(self):
        self.path: str | None = None
        self.image: Image.Image | None = None

    def load(self, path: str):
        """Carga una imagen desde la ruta especificada."""
        self.path = path
        self.image = Image.open(path)

    def clear(self):
        """Limpia la sesión de imagen actual."""
        self.path = None
        self.image = None

    @property
    def filename(self) -> str | None:
        """Retorna el nombre del archivo sin la extensión."""
        if not self.path:
            return None
        return os.path.splitext(os.path.basename(self.path))[0]

    @property
    def folder(self) -> str | None:
        """Retorna la carpeta contenedora del archivo."""
        if not self.path:
            return None
        return os.path.dirname(self.path)
