from PIL import Image
from pathlib import Path
from typing import Iterable, Union 

from core.logger import get_logger
from core.i18n import _
# Import the image processing pipeline functions
from core.image_processor import (
    _validate_pil_image,
    normalize_image,
    get_content_bbox,
    is_image_small,
    crop_to_content,
    smart_zoom,
    center_on_canvas,
)

from config import settings # Importar la configuración global


logger = get_logger(__name__)

ICON_SIZES: Iterable[tuple[int, int]] = (
    (16, 16),
    (32, 32),
    (48, 48),
    (64, 64),
    (128, 128),
    (256, 256),
)


def generate_ico(image: Image.Image, output_path: Union[str, Path]) -> None:
    """
    Guarda una imagen PIL pre-procesada como un archivo .ico multi-resolución.
    Esta función asume que la imagen ya ha sido validada, normalizada
    y preparada (RGBA, cuadrada, etc.).
    """
    output_path = Path(output_path)
    if output_path.suffix.lower() != ".ico":
        logger.info("La extensión de salida se ajustó a .ico para %s", output_path)
        output_path = output_path.with_suffix(".ico")

    output_path.parent.mkdir(parents=True, exist_ok=True) # Asegurar directorio de salida

    try:
        image.save(
            output_path,
            format="ICO",
            sizes=ICON_SIZES,
        )
        logger.info("Icono generado correctamente: %s", output_path)
    except Exception as e:
        raise OSError(_("error.ico_generation").format(error=e)) from e


def process_image_for_ico(original_image: Image.Image, output_path: Union[str, Path]) -> None:
    """
    Procesa una imagen original a través de un pipeline inteligente
    para generar un archivo .ico de alta calidad.

    Args:
        original_image: La imagen PIL original a procesar.
        output_path: La ruta donde se guardará el archivo .ico resultante.
    """
    # FASE 1: Validación y normalización de entrada
    _validate_pil_image(original_image)
    
    # Limitar tamaño máximo (antes de procesamiento intensivo)
    if max(original_image.size) > settings.settings.MAX_IMAGE_SIZE:
        logger.error("La imagen es demasiado grande (%s x %s) para procesar (Max: %s).", 
                     original_image.size[0], original_image.size[1], settings.settings.MAX_IMAGE_SIZE)
        raise ValueError(_("error.image_too_large").format(width=original_image.size[0], height=original_image.size[1], max_size=settings.settings.MAX_IMAGE_SIZE))

    processed_image = normalize_image(original_image)

    # FASE 2: Análisis inteligente de la imagen
    content_bbox = get_content_bbox(processed_image)
    if content_bbox is None: # Image is fully transparent
        logger.info("La imagen es completamente transparente; el bbox es el lienzo completo.")
        content_bbox = (0, 0, processed_image.width, processed_image.height)
    
    # is_image_small will be used in smart_zoom or smart_crop logic later.

    # FASE 3: Recorte automático por contenido
    cropped_image = crop_to_content(processed_image, content_bbox)
    
    # FASE 4: Zoom inteligente
    # target_size for smart_zoom will be the side of the final square canvas.
    # We will determine the final 'side' after zoom. For now, let's assume
    # we want to zoom into the largest possible icon size (256) for the content,
    # then center that on a 256x256 canvas.
    # The actual 'side' calculation for the canvas will be in Phase 5 (center_on_canvas).
    # For now, let's just make sure the content fits a reasonable size.
    # We'll use the largest icon size as a reference for zooming.
    
    # Calculate the largest target dimension for the actual icon content
    target_content_dim = max(s[0] for s in ICON_SIZES) 
    
    zoomed_image = smart_zoom(cropped_image, target_content_dim, settings.settings.SMART_ZOOM_MARGIN)

    # FASE 5: Lienzo final y centrado
    final_image = center_on_canvas(zoomed_image, target_content_dim)

    # FASE 6: Generación ICO multi-resolución
    generate_ico(final_image, output_path)
