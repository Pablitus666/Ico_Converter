from PIL import Image, ImageOps

def preprocess_for_icon(
    image: Image.Image,
    background=(0, 0, 0, 0)
) -> Image.Image:
    """
    Preprocesa una imagen para uso como icono:
    - Normaliza orientación EXIF
    - Convierte a RGBA
    - La centra en un lienzo cuadrado
    - Mantiene proporciones (sin estirar)

    Args:
        image: Imagen PIL original.
        background: Color de fondo RGBA (por defecto transparente).

    Returns:
        Imagen lista para generación de iconos.
    """

    # Normalizar orientación (muy importante para fotos)
    image = ImageOps.exif_transpose(image)

    # Asegurar RGBA
    if image.mode != "RGBA":
        image = image.convert("RGBA")

    width, height = image.size
    side = max(width, height)

    # Crear lienzo cuadrado transparente
    square = Image.new("RGBA", (side, side), background)

    # Calcular centrado
    offset_x = (side - width) // 2
    offset_y = (side - height) // 2

    square.paste(image, (offset_x, offset_y), image)

    return square
