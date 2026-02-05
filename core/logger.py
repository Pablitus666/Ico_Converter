import logging
from pathlib import Path

# La ruta del archivo de log ahora es relativa al directorio home del usuario
LOG_FILE = Path.home() / "ico_converter.log"

# Configuración básica del logging
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(module)s:%(funcName)s | %(message)s",
    encoding='utf-8' # Asegura que los caracteres especiales se guarden correctamente
)

def get_logger(name: str) -> logging.Logger:
    """Obtiene un logger configurado con el nombre especificado."""
    return logging.getLogger(name)
