import json
import sys
from pathlib import Path
from typing import Dict
from core.logger import get_logger

logger = get_logger(__name__)


class I18n:
    def __init__(self, default_language: str = "es") -> None:
        self.language = default_language
        self.translations: Dict[str, str] = {}
        self.load(default_language)

    def _base_path(self) -> Path:
        if getattr(sys, "frozen", False):
            # Running in a PyInstaller bundle
            return Path(sys._MEIPASS)
        # Running as a normal script
        return Path(__file__).resolve().parent.parent

    def _locale_dir(self) -> Path:
        return self._base_path() / "locales"

    def load(self, language: str) -> None:
        self.language = language
        path = self._locale_dir() / f"{language}.json"

        try:
            with path.open(encoding="utf-8") as f:
                self.translations = json.load(f)
                logger.info("Idioma cargado: %s", language)
        except FileNotFoundError:
            logger.warning("Archivo de idioma no encontrado: %s", path)
            self.translations = {}
        except json.JSONDecodeError:
            logger.error("Error de formato en archivo de idioma: %s", path)
            self.translations = {}

    def translate(self, message: str) -> str:
        return self.translations.get(message, message)


# --- API pública ---
_i18n = I18n()

def load_translations(language: str) -> None:
    _i18n.load(language)

def _(message: str) -> str:
    return _i18n.translate(message)