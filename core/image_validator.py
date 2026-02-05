import os
from pathlib import Path
from typing import NamedTuple, List, Optional
from PIL import Image
from core.i18n import _

class ValidationResult(NamedTuple):
    is_valid: bool
    error_key: Optional[str] = None # Key for i18n message
    message_args: Optional[dict] = None # Arguments for i18n message if needed

# Define accepted extensions
ACCEPTED_EXTENSIONS = [".png", ".jpg", ".jpeg"]

def validate_image(image_path: Path) -> ValidationResult:
    # 1. ¿Existe el archivo?
    if not image_path.exists():
        return ValidationResult(is_valid=False, error_key="error.file_not_found")

    # 2. ¿Es un archivo (no carpeta)?
    if not image_path.is_file():
        return ValidationResult(is_valid=False, error_key="error.not_a_file")

    # Get lowercased extension
    ext = image_path.suffix.lower()

    # 3. ¿Es .ico? (Rechazo explícito)
    if ext == ".ico":
        return ValidationResult(is_valid=False, error_key="error.ico_input")

    # 4. ¿Extensión permitida? (covers .svg, .psd, .tiff indirectly as not accepted)
    if ext not in ACCEPTED_EXTENSIONS:
        return ValidationResult(is_valid=False, error_key="error.unsupported_format")

    # 5. ¿Pillow puede abrirlo? (Corrupto o no-imagen)
    try:
        Image.open(image_path).verify() # Verify image integrity without loading full content
        return ValidationResult(is_valid=True)
    except Exception:
        return ValidationResult(is_valid=False, error_key="error.corrupt_image")
