from PIL import Image, ImageSequence, ImageOps
from typing import Optional, Tuple
from core.logger import get_logger
from core.i18n import _

logger = get_logger(__name__)

def _validate_pil_image(image: Image.Image) -> None:
    """
    Valida la imagen de entrada, rechazando formatos no soportados o animaciones.
    """
    if not isinstance(image, Image.Image):
        raise TypeError(_("error.not_a_pil_image"))

    # Reject unsupported formats (e.g., SVG, which PIL cannot directly handle for ICO)
    unsupported_formats = {"SVG"} # WEBP is technically supported, but often has animation. Let's allow it for now.
    if image.format in unsupported_formats:
        logger.error(_("Formato de imagen no soportado para conversión a ICO: %s"), image.format)
        raise ValueError(_("error.unsupported_format_for_ico").format(format=image.format))

    # Detect animations
    if hasattr(image, 'is_animated') and image.is_animated:
        if image.format == "GIF": # GIF will be handled by taking the first frame
            logger.warning("Se detectó un GIF animado. Solo se procesará el primer frame.")
        else:
            logger.warning("Se detectó una imagen animada (%s). Solo se procesará el primer frame.", image.format)
    
    # Check for ICO format and warn if reprocessing
    if image.format == "ICO":
        logger.warning("La imagen de entrada ya es un ICO. Se intentará reprocesar. Esto podría no ser lo esperado.")

def normalize_image(image: Image.Image) -> Image.Image:
    """
    Normaliza la imagen de entrada:
    - Normaliza orientación EXIF.
    - Si es GIF animado, usa solo el primer frame.
    - Convierte a RGBA si no lo es (para asegurar transparencia).
    """
    # Normalizar orientación EXIF
    image = ImageOps.exif_transpose(image)

    # Si es un GIF animado, usar solo el primer frame
    if image.format == "GIF" and hasattr(image, 'is_animated') and image.is_animated:
        first_frame = image.copy()
        first_frame.seek(0)
        image = first_frame.convert("RGBA") # Ensure first frame is RGBA
    elif image.mode != "RGBA":
        image = image.convert("RGBA")
    
    return image

def get_content_bbox(image: Image.Image) -> Optional[Tuple[int, int, int, int]]:
    """
    Calcula el 'bounding box' del contenido no transparente de una imagen RGBA.
    Retorna (left, upper, right, lower) o None si la imagen es completamente transparente.
    """
    if image.mode != "RGBA":
        logger.warning("get_content_bbox llamado con imagen no RGBA. Se convertirá temporalmente.")
        image = image.convert("RGBA")
    
    # getbbox() returns None if image is fully transparent
    bbox = image.getbbox()
    if bbox is None:
        logger.info("La imagen es completamente transparente, no se encontró contenido.")
    return bbox

def is_image_small(image: Image.Image, threshold: int = 128) -> bool:
    """
    Determina si una imagen es considerada "pequeña" basada en su dimensión máxima.
    Útil para decidir si aplicar zoom inteligente o no.
    """
    width, height = image.size
    return max(width, height) <= threshold

def crop_to_content(image: Image.Image, bbox: Optional[Tuple[int, int, int, int]]) -> Image.Image:
    """
    Recorta una imagen a su 'bounding box' de contenido.
    Si el bbox es None (imagen completamente transparente), o si el recorte resulta
    en una imagen vacía, retorna la imagen original o una nueva imagen transparente.
    """
    if bbox is None:
        logger.warning("Intento de recorte a contenido con bbox None. Retornando imagen original.")
        return image # Cannot crop if no content

    cropped_image = image.crop(bbox)

    if cropped_image.size[0] == 0 or cropped_image.size[1] == 0:
        logger.warning("Recorte a contenido resultó en una imagen vacía. Retornando imagen original.")
        return image # Return original if crop results in empty image

    logger.info("Imagen recortada a contenido. Dimensiones de %s x %s a %s x %s", 
                image.size[0], image.size[1], cropped_image.size[0], cropped_image.size[1])
    return cropped_image

def smart_zoom(image: Image.Image, target_size: int, margin: float = 0.9) -> Image.Image:
    """
    Reescala inteligentemente la imagen para ajustarla a un tamaño objetivo,
    respetando proporciones y un margen de seguridad. Nunca escala hacia arriba
    imágenes que ya son pequeñas para evitar pixelación.
    """
    if not 0 < margin <= 1.0:
        raise ValueError(_("error.zoom_margin_invalid"))

    original_width, original_height = image.size
    
    # Calcular el tamaño máximo permitido dentro del target_size con el margen
    max_dim_with_margin = int(target_size * margin)

    # Si la imagen ya es pequeña y no queremos escalar hacia arriba, o si ya cabe
    if max(original_width, original_height) <= max_dim_with_margin and not is_image_small(image, threshold=target_size):
        logger.info("Imagen ya de tamaño óptimo o pequeña, no se aplicará zoom inteligente. Dimensiones: %s x %s", 
                    original_width, original_height)
        return image.copy() # Return a copy to ensure immutability

    # Calcular el factor de escala para ajustar la imagen a max_dim_with_margin
    scale_factor = min(max_dim_with_margin / original_width, max_dim_with_margin / original_height)
    
    new_width = int(original_width * scale_factor)
    new_height = int(original_height * scale_factor)

    # Evitar escalar hacia arriba si la imagen es ya mayor que el target (sin margen)
    # y la nueva_dimension seria mayor que la original
    if new_width > original_width or new_height > original_height:
        logger.info("El zoom inteligente evitaría escalar la imagen original más allá de sus dimensiones. Dimensiones: %s x %s. Nueva: %s x %s", 
                    original_width, original_height, new_width, new_height)
        return image.copy() # Return original or a copy if upscaling would occur

    logger.info("Zoom inteligente aplicado. Dimensiones originales: %s x %s. Nuevas: %s x %s",
                original_width, original_height, new_width, new_height)
    return image.resize((new_width, new_height), Image.Resampling.LANCZOS)

def center_on_canvas(image: Image.Image, size: int, background=(0, 0, 0, 0)) -> Image.Image:
    """
    Centra la imagen en un lienzo cuadrado de un tamaño específico,
    rellenando con un fondo transparente.

    Args:
        image: La imagen PIL a centrar.
        size: El tamaño de un lado del lienzo cuadrado final.
        background: Color de fondo RGBA (por defecto transparente).

    Returns:
        La imagen centrada en un lienzo cuadrado.
    """
    width, height = image.size
    
    if width > size or height > size:
        logger.warning("La imagen (%s x %s) es más grande que el lienzo objetivo (%s x %s). Se reescalará.",
                       width, height, size, size)
        # Re-escalar para que quepa en el lienzo si es necesario (manteniendo proporciones)
        scale = min(size / width, size / height)
        new_width = int(width * scale)
        new_height = int(height * scale)
        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        width, height = image.size # Update dimensions

    square_canvas = Image.new("RGBA", (size, size), background)

    offset_x = (size - width) // 2
    offset_y = (size - height) // 2

    square_canvas.paste(image, (offset_x, offset_y), image) # Use image as mask for transparency
    logger.info("Imagen centrada en lienzo de %s x %s. Offset: (%s, %s)", size, size, offset_x, offset_y)
    return square_canvas
