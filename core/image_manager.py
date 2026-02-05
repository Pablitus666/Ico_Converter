from PIL import Image, ImageTk, ImageOps
import os
from typing import Optional, Tuple
from core.utils import resource_path
from core.image_enhancer import add_shadow # Importar el enhancer

class ImageManager:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(ImageManager, cls).__new__(cls)
        return cls._instance

    def __init__(self, dpi_scale_factor: float):
        if not hasattr(self, '_initialized'):
            self.dpi_scale_factor = dpi_scale_factor
            self._cache = {}
            self._initialized = True

    def load(self,
             image_path: Optional[str] = None,
             input_pil_image: Optional[Image.Image] = None,
             size: Optional[Tuple[int, int]] = None,
             apply_emboss: bool = False,
             add_shadow_effect: bool = False,
             shadow_offset: Tuple[int, int] = (4, 4),
             shadow_color: Tuple[int, int, int, int] = (0, 0, 0, 200),
             add_bottom_padding: int = 0,
             add_top_padding: int = 0) -> ImageTk.PhotoImage:
        # Generate cache key based on all parameters
        cache_key = (image_path, input_pil_image.tobytes() if input_pil_image else None,
                     size, apply_emboss, add_shadow_effect, shadow_offset, shadow_color, add_bottom_padding, add_top_padding)

        if cache_key in self._cache:
            return self._cache[cache_key]

        if input_pil_image:
            original_pil_image = input_pil_image.convert("RGBA")
        elif image_path:
            full_path = resource_path(image_path)
            if not os.path.exists(full_path):
                print(f"Advertencia: Imagen no encontrada en {full_path}")
                return ImageTk.PhotoImage(Image.new('RGBA', size or (1, 1), (0, 0, 0, 0)))
            original_pil_image = Image.open(full_path).convert("RGBA")
        else:
            raise ValueError("Debe proporcionar image_path o input_pil_image.")

        if size:
            # Calculate physical size based on DPI scaling
            physical_size = (int(size[0] * self.dpi_scale_factor), int(size[1] * self.dpi_scale_factor))
            original_pil_image.thumbnail(physical_size, Image.Resampling.LANCZOS)

        # Apply top padding if requested, *after* scaling
        if add_top_padding > 0:
            current_width, current_height = original_pil_image.size
            new_height = current_height + int(add_top_padding * self.dpi_scale_factor)
            padded_image = Image.new("RGBA", (current_width, new_height), (0, 0, 0, 0))
            padded_image.paste(original_pil_image, (0, int(add_top_padding * self.dpi_scale_factor)), original_pil_image)
            original_pil_image = padded_image

        # Apply bottom padding if requested, *after* scaling and top padding
        if add_bottom_padding > 0:
            current_width, current_height = original_pil_image.size
            new_height = current_height + int(add_bottom_padding * self.dpi_scale_factor) # Scale padding by DPI
            padded_image = Image.new("RGBA", (current_width, new_height), (0, 0, 0, 0))
            padded_image.paste(original_pil_image, (0, 0), original_pil_image)
            original_pil_image = padded_image
            
        processed_pil_image = original_pil_image

        if apply_emboss:
            processed_pil_image = self._apply_emboss_effect(processed_pil_image, display_width=size[0] if size else processed_pil_image.width)

        if add_shadow_effect:
            processed_pil_image = add_shadow(processed_pil_image, offset=shadow_offset, shadow_color=shadow_color)

        tk_image = ImageTk.PhotoImage(processed_pil_image)
        self._cache[cache_key] = tk_image
        return tk_image

    def clear_cache(self):
        self._cache = {}

    # Método para crear la imagen deshabilitada, si es necesario
    def create_disabled_image(self, original_image: ImageTk.PhotoImage) -> ImageTk.PhotoImage:
        # Esto es un placeholder.
        # En una implementación real, necesitaríamos almacenar la PIL Image original
        # en el caché o pasarla directamente para poder aplicar efectos.
        print("Advertencia: create_disabled_image no implementado completamente sin acceso a PIL Image original.")
        return original_image # Placeholder

    def _apply_emboss_effect(self, input_pil_image: Image.Image, display_width: int, render_scale: float = 2.5) -> Image.Image:
        base_image = input_pil_image.convert("RGBA")
        tk_scaling = self.dpi_scale_factor
        final_width = int(display_width * tk_scaling)
        hd_render_width = int(display_width * tk_scaling * render_scale)
        if hd_render_width > base_image.width:
             hd_render_width = base_image.width
        ratio = hd_render_width / base_image.width if base_image.width > 0 else 1
        hd_render_height = int(base_image.height * ratio)

        if hd_render_width == 0 or hd_render_height == 0:
            return Image.new('RGBA', (1, 1), (0, 0, 0, 0))

        hd_image = base_image.resize((hd_render_width, hd_render_height), Image.Resampling.LANCZOS)

        offset = int(2 * tk_scaling)
        if offset < 1: offset = 1

        composite_image = Image.new('RGBA', (hd_image.width + offset * 2, hd_image.height + offset * 2), (0, 0, 0,
      0))
        alpha_mask = hd_image.split()[-1]
        shadow_layer = ImageOps.colorize(alpha_mask, black=(0,0,0,0), white=(0,0,0,30))
        composite_image.paste(shadow_layer, (offset * 2, offset * 2), alpha_mask)

        highlight_layer = ImageOps.colorize(alpha_mask, black=(0,0,0,0), white=(255,255,255,30))
        composite_image.paste(highlight_layer, (0, 0), alpha_mask)

        composite_image.paste(hd_image, (offset, offset), hd_image)

        final_image = composite_image.resize((final_width, int(composite_image.height * final_width /
      composite_image.width)), Image.Resampling.LANCZOS)
        return final_image
