"""
Pillow-based vector rasterization engine.
Renders fundamental tiles, assembles final pattern images, and performs pattern verification checks.
"""

import hashlib
import io
from typing import Dict, Tuple, Union
import numpy as np
from PIL import Image, ImageDraw

from .config import PatternConfig
from .geometry import scale_polygon, translate_polygon
from .tiling import TilingEngine, PositionedPrimitive


class PatternRenderer:
    """
    Renders seamless pattern tiles and full pattern canvases using Pillow.
    """

    def __init__(self, config: PatternConfig):
        self.config = config
        self.tiling_engine = TilingEngine(config)
        self.tile_w = config.repeat_width
        self.tile_h = config.repeat_height

        self.role_colors: Dict[str, Tuple[int, int, int, int]] = {
            "ground": config.palette.ground_rgba,
            "primary": config.palette.primary_rgba,
            "secondary": config.palette.secondary_rgba,
            "accent": config.palette.accent_rgba,
        }
        self.outline_color = config.palette.outline_rgba

    def render_tile(self) -> Image.Image:
        """
        Renders the fundamental repeat tile (repeat_width x repeat_height)
        with supersampled vector antialiasing.
        """
        scale = self.config.supersample
        render_w = self.tile_w * scale
        render_h = self.tile_h * scale

        img = Image.new("RGBA", (render_w, render_h), self.role_colors["ground"])
        draw = ImageDraw.Draw(img)

        primitives = self.tiling_engine.generate_tile_primitives()

        for prim in primitives:
            fill_rgba = self.role_colors.get(prim.role, self.role_colors["primary"])
            swidth = max(1, int(round(prim.stroke_width * scale)))

            for dx, dy in prim.offsets:
                cx = prim.center_x + dx
                cy = prim.center_y + dy

                translated = translate_polygon(prim.polygon, cx, cy)
                scaled = scale_polygon(translated, scale, scale)

                if self.outline_color and swidth > 0:
                    draw.polygon(scaled, fill=fill_rgba, outline=self.outline_color, width=swidth)
                else:
                    draw.polygon(scaled, fill=fill_rgba)

        if scale > 1:
            return img.resize((self.tile_w, self.tile_h), resample=Image.Resampling.LANCZOS)
        return img

    def render_pattern(self) -> Image.Image:
        """
        Assembles the full pattern canvas of size (target_width x target_height)
        by repeating the fundamental tile motif_density times across width and height.
        """
        tile = self.render_tile()
        k = self.config.motif_density

        pattern_img = Image.new(
            "RGBA", (self.config.target_width, self.config.target_height)
        )

        for row in range(k):
            for col in range(k):
                pattern_img.paste(tile, (col * self.tile_w, row * self.tile_h))

        return pattern_img

    def render_debug_grid(self, grid_cols: int = 3, grid_rows: int = 3, draw_grid_lines: bool = True) -> Image.Image:
        """
        Renders a grid (default 3x3) of the fundamental tile with optional seam inspection lines.
        Useful for visual verification of horizontal, vertical, and corner seam continuity.
        """
        tile = self.render_tile()
        w, h = tile.size
        grid_img = Image.new("RGBA", (w * grid_cols, h * grid_rows))

        for row in range(grid_rows):
            for col in range(grid_cols):
                grid_img.paste(tile, (col * w, row * h))

        if draw_grid_lines:
            draw = ImageDraw.Draw(grid_img)
            line_color = (255, 255, 0, 160)
            for col in range(1, grid_cols):
                draw.line([(col * w, 0), (col * w, h * grid_rows)], fill=line_color, width=2)
            for row in range(1, grid_rows):
                draw.line([(0, row * h), (w * grid_cols, row * h)], fill=line_color, width=2)

        return grid_img

    def to_png_bytes(self) -> bytes:
        """Renders the pattern and returns deterministic PNG encoded bytes."""
        pattern_img = self.render_pattern()
        buf = io.BytesIO()
        pattern_img.save(buf, format="PNG", optimize=False)
        return buf.getvalue()

    def save_png(self, filepath: str):
        """Renders the pattern and writes it to a PNG file."""
        png_bytes = self.to_png_bytes()
        with open(filepath, "wb") as f:
            f.write(png_bytes)

    def verify_pattern_integrity(self) -> Dict[str, Union[bool, str, int]]:
        """
        Performs non-destructive integrity checks on the rendered pattern.
        """
        rw = self.config.repeat_width
        k = self.config.repeats_across
        target = self.config.target_width
        width_ok = (rw * k == target) and (target % rw == 0)

        grid_img = self.render_debug_grid(grid_cols=3, grid_rows=3, draw_grid_lines=False)
        arr = np.array(grid_img)
        W, H = self.tile_w, self.tile_h

        center_win = arr[H : 2 * H, W : 2 * W, :]
        right_win = arr[H : 2 * H, 2 * W : 3 * W, :]
        bottom_win = arr[2 * H : 3 * H, W : 2 * W, :]
        corner_win = arr[2 * H : 3 * H, 2 * W : 3 * W, :]

        horiz_ok = np.array_equal(center_win, right_win)
        vert_ok = np.array_equal(center_win, bottom_win)
        corner_ok = np.array_equal(center_win, corner_win)

        bytes1 = self.to_png_bytes()
        bytes2 = PatternRenderer(self.config).to_png_bytes()
        hash1 = hashlib.sha256(bytes1).hexdigest()
        hash2 = hashlib.sha256(bytes2).hexdigest()
        determinism_ok = (bytes1 == bytes2) and (hash1 == hash2)

        return {
            "target_width": target,
            "repeat_width": rw,
            "repeats_across": k,
            "width_equation_ok": width_ok,
            "horizontal_ok": horiz_ok,
            "vertical_ok": vert_ok,
            "corner_ok": corner_ok,
            "determinism_ok": determinism_ok,
            "sha256": hash1,
        }
