"""
Product visualization layer.
Applies seamless pattern PNGs onto real-world product mockups:
1. Ceramic Mug / Cup (cylindrical projection u = theta / (2*pi))
2. Decorative Tabletop (ceramic mosaic, printed laminate, textile covering - seamless tiling & physical boundary cropping)
3. Upholstered Lounge Chair (separated frame, seat upholstery, backrest upholstery, textile scaling)

Supports typed ProductApplicationConfig with Physical Repeat Scale controls.
"""

import math
import os
from dataclasses import dataclass
from typing import Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


@dataclass(frozen=True)
class ProductApplicationConfig:
    """
    Configuration encapsulating physical product application scale parameters.
    Decouples pure MOTIF GEOMETRY from PHYSICAL APPLICATION SCALE.
    """
    product_type: str        # "mug", "cup", "chair", "table"
    surface_width: int       # Canvas width in pixels
    surface_height: int      # Canvas height in pixels
    repeat_scale: float      # Scale factor: 0.25 (small/dense), 0.5 (medium), 0.85 (large/statement)
    pattern_preset: str      # "indigo", "terracotta", "geometric"


def apply_cylindrical_projection(pattern_img: Image.Image, body_w: int, body_h: int) -> Image.Image:
    """
    Applies mathematical cylindrical projection mapping:
      x_norm = 2*x / body_w - 1  in [-1, 1]
      theta = arcsin(x_norm)     in [-pi/2, pi/2]
      u = (theta + pi/2) / pi    in [0, 1]

    Because the source pattern is horizontally periodic:
      pattern(u = 0) == pattern(u = 1)
    The texture wraps around the cylindrical surface without any seam discontinuity.
    Cosine lighting shading I(x) = cos(theta) = sqrt(1 - x_norm^2) is applied.
    """
    pattern_arr = np.array(pattern_img.convert("RGBA"))
    src_h, src_w, _ = pattern_arr.shape

    cyl_arr = np.zeros((body_h, body_w, 4), dtype=np.uint8)
    y_indices = (np.linspace(0, src_h - 1, body_h)).astype(int)

    x_coords = np.arange(body_w)
    x_norm = np.clip(2.0 * x_coords / float(body_w - 1) - 1.0, -0.9999, 0.9999)
    theta = np.arcsin(x_norm)
    u = (theta + math.pi / 2.0) / math.pi

    x_src = (u * (src_w - 1)).astype(int) % src_w

    mesh_x, mesh_y = np.meshgrid(x_src, y_indices)
    sampled = pattern_arr[mesh_y, mesh_x]

    cos_theta = np.sqrt(1.0 - x_norm**2)
    specular = np.exp(-((x_norm + 0.25) ** 2) / 0.15) * 40.0
    shadow_factor = 0.45 + 0.55 * cos_theta

    rgb = sampled[:, :, :3].astype(float)
    rgb = rgb * shadow_factor[None, :, None] + specular[None, :, None]
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)

    cyl_arr[:, :, :3] = rgb
    cyl_arr[:, :, 3] = sampled[:, :, 3]

    return Image.fromarray(cyl_arr, mode="RGBA")


def tile_pattern_surface(pattern_img: Image.Image, target_w: int, target_h: int, repeat_scale: float = 0.5) -> Image.Image:
    """
    Tiles a seamless pattern onto a target product surface based on PHYSICAL REPEAT SCALE.
    Calculates integer repeat counts mathematically to preserve 1:1 tile aspect ratio:
      base_size = round(min(target_w, target_h) * repeat_scale)
      repeats_x = max(1, round(target_w / base_size))
      tile_size = target_w / repeats_x
    This guarantees 1:1 aspect ratio and zero non-uniform stretching.
    """
    min_dim = min(target_w, target_h)
    target_tile_size = max(30, int(round(min_dim * repeat_scale)))
    repeats_x = max(1, int(round(target_w / float(target_tile_size))))
    exact_tile_size = max(30, target_w // repeats_x)

    tile_resized = pattern_img.resize((exact_tile_size, exact_tile_size), Image.Resampling.LANCZOS)
    surface = Image.new("RGBA", (target_w, target_h))

    for y in range(0, target_h, exact_tile_size):
        for x in range(0, target_w, exact_tile_size):
            surface.paste(tile_resized, (x, y))

    return surface


class ProductMockupEngine:
    """
    Renders product visualization mockups applying seamless patterns to 3D product geometry representations.
    """

    @staticmethod
    def _create_studio_backdrop(width: int, height: int, bg_color: Tuple[int, int, int]) -> Image.Image:
        """Creates a soft studio backdrop with ambient floor shading."""
        img = Image.new("RGBA", (width, height), bg_color + (255,))
        draw = ImageDraw.Draw(img)

        horizon = int(height * 0.7)
        for y in range(horizon, height):
            alpha = int(40 * ((y - horizon) / float(height - horizon)))
            draw.line([(0, y), (width, y)], fill=(0, 0, 0, alpha))

        return img

    @staticmethod
    def render_mug_mockup(pattern_img: Image.Image, output_path: str, is_cup: bool = False) -> Image.Image:
        """
        Visualizes the pattern wrapped continuously around a cylindrical ceramic mug/cup.
        Uses mathematical projection u = theta / (2*pi) to map periodic coordinates seamlessly.
        """
        w, h = 800, 800
        canvas = ProductMockupEngine._create_studio_backdrop(w, h, (240, 240, 242))

        mug_cx, mug_cy = 400, 420
        mug_w = 340 if is_cup else 360
        mug_h = 320 if is_cup else 400

        shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        s_draw = ImageDraw.Draw(shadow)
        s_draw.ellipse(
            [(mug_cx - 190, mug_cy + mug_h // 2 - 30), (mug_cx + 190, mug_cy + mug_h // 2 + 25)],
            fill=(0, 0, 0, 65),
        )
        shadow = shadow.filter(ImageFilter.GaussianBlur(15))
        canvas.alpha_composite(shadow)

        if not is_cup:
            handle_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            h_draw = ImageDraw.Draw(handle_img)
            h_draw.ellipse(
                [(mug_cx + 120, mug_cy - 120), (mug_cx + 240, mug_cy + 120)],
                fill=(235, 235, 238, 255),
                outline=(200, 200, 205, 255),
                width=3,
            )
            h_draw.ellipse(
                [(mug_cx + 155, mug_cy - 85), (mug_cx + 205, mug_cy + 85)],
                fill=(0, 0, 0, 0),
            )
            canvas.alpha_composite(handle_img)

        cyl_wrapped_pattern = apply_cylindrical_projection(pattern_img, mug_w, mug_h)

        mask = Image.new("L", (mug_w, mug_h), 0)
        m_draw = ImageDraw.Draw(mask)
        m_draw.rounded_rectangle([(0, 0), (mug_w, mug_h)], radius=20, fill=255)

        body_x = mug_cx - mug_w // 2
        body_y = mug_cy - mug_h // 2
        canvas.paste(cyl_wrapped_pattern, (body_x, body_y), mask)

        rim_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        r_draw = ImageDraw.Draw(rim_img)
        r_draw.ellipse(
            [(body_x + 8, body_y - 18), (body_x + mug_w - 8, body_y + 22)],
            fill=(40, 42, 45, 255),
        )
        r_draw.ellipse(
            [(body_x, body_y - 20), (body_x + mug_w, body_y + 20)],
            fill=None,
            outline=(245, 245, 248, 255),
            width=6,
        )
        canvas.alpha_composite(rim_img)

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        canvas.save(output_path)
        return canvas

    @staticmethod
    def render_table_mockup(
        pattern_img: Image.Image,
        output_path: str,
        surface_type: str = "ceramic",
        repeat_scale: float = 0.45,
    ) -> Image.Image:
        """
        Visualizes the pattern applied to a tabletop surface.
        Preserves 1:1 tile aspect ratio using PHYSICAL REPEAT SCALE.
        """
        w, h = 1000, 800
        canvas = ProductMockupEngine._create_studio_backdrop(w, h, (230, 228, 225))

        table_cx, table_cy = 500, 360
        top_w, top_h = 760, 440

        shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        s_draw = ImageDraw.Draw(shadow)
        s_draw.ellipse([(table_cx - 380, table_cy + 160), (table_cx + 380, table_cy + 280)], fill=(0, 0, 0, 70))
        shadow = shadow.filter(ImageFilter.GaussianBlur(25))
        canvas.alpha_composite(shadow)

        legs = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        l_draw = ImageDraw.Draw(legs)
        leg_color = (35, 30, 25, 255) if surface_type == "ceramic" else (20, 22, 25, 255)
        l_draw.rectangle([(table_cx - 320, table_cy + 50), (table_cx - 295, table_cy + 360)], fill=leg_color)
        l_draw.rectangle([(table_cx - 180, table_cy + 60), (table_cx - 158, table_cy + 340)], fill=leg_color)
        l_draw.rectangle([(table_cx + 158, table_cy + 60), (table_cx + 180, table_cy + 340)], fill=leg_color)
        l_draw.rectangle([(table_cx + 295, table_cy + 50), (table_cx + 320, table_cy + 360)], fill=leg_color)
        canvas.alpha_composite(legs)

        top_x = table_cx - top_w // 2
        top_y = table_cy - top_h // 2

        top_mask = Image.new("L", (top_w, top_h), 0)
        tm_draw = ImageDraw.Draw(top_mask)
        if surface_type == "ceramic":
            tm_draw.ellipse([(0, 0), (top_w, top_h)], fill=255)
        else:
            tm_draw.rounded_rectangle([(0, 0), (top_w, top_h)], radius=30, fill=255)

        table_surface = tile_pattern_surface(pattern_img, top_w, top_h, repeat_scale=repeat_scale)

        sheen = Image.new("RGBA", (top_w, top_h), (0, 0, 0, 0))
        sh_draw = ImageDraw.Draw(sheen)
        for y in range(top_h):
            alpha = int(35 * (1.0 - (y / float(top_h))))
            sh_draw.line([(0, y), (top_w, y)], fill=(255, 255, 255, alpha))
        table_surface.alpha_composite(sheen)

        rim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        r_draw = ImageDraw.Draw(rim)
        rim_color = (195, 155, 95, 255) if surface_type == "ceramic" else (140, 145, 155, 255)
        
        if surface_type == "ceramic":
            r_draw.ellipse([(top_x - 3, top_y - 3), (top_x + top_w + 3, top_y + top_h + 3)], fill=None, outline=rim_color, width=8)
        else:
            r_draw.rounded_rectangle([(top_x - 3, top_y - 3), (top_x + top_w + 3, top_y + top_h + 3)], radius=32, fill=None, outline=rim_color, width=8)
            
        canvas.alpha_composite(rim)
        canvas.paste(table_surface, (top_x, top_y), top_mask)

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        canvas.save(output_path)
        return canvas

    @staticmethod
    def render_chair_mockup(
        pattern_img: Image.Image,
        output_path: str,
        repeat_scale: float = 0.5,
        wood_tone: Tuple[int, int, int] = (45, 35, 30),
    ) -> Image.Image:
        """
        Visualizes the pattern applied as textile upholstery on a lounge chair.
        Demonstrates PHYSICAL REPEAT SCALE flexibility (repeat_scale):
          - repeat_scale = 0.25: Small dense textile repeat
          - repeat_scale = 0.50: Medium balanced textile repeat
          - repeat_scale = 0.85: Large statement motif layout
        """
        w, h = 800, 1000
        canvas = ProductMockupEngine._create_studio_backdrop(w, h, (235, 235, 238))

        cx = 400

        shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        s_draw = ImageDraw.Draw(shadow)
        s_draw.ellipse([(cx - 260, 780), (cx + 260, 880)], fill=(0, 0, 0, 75))
        shadow = shadow.filter(ImageFilter.GaussianBlur(25))
        canvas.alpha_composite(shadow)

        frame_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        f_draw = ImageDraw.Draw(frame_img)
        frame_color = wood_tone + (255,)

        f_draw.polygon([(cx - 200, 680), (cx - 180, 680), (cx - 220, 840), (cx - 240, 840)], fill=frame_color)
        f_draw.polygon([(cx - 100, 680), (cx - 80, 680), (cx - 110, 820), (cx - 130, 820)], fill=frame_color)
        f_draw.polygon([(cx + 80, 680), (cx + 100, 680), (cx + 110, 820), (cx + 130, 820)], fill=frame_color)
        f_draw.polygon([(cx + 180, 680), (cx + 200, 680), (cx + 240, 840), (cx + 220, 840)], fill=frame_color)

        f_draw.rounded_rectangle([(cx - 245, 420), (cx - 220, 660)], radius=8, fill=frame_color)
        f_draw.rounded_rectangle([(cx + 220, 420), (cx + 245, 660)], radius=8, fill=frame_color)
        f_draw.rounded_rectangle([(cx - 255, 400), (cx - 210, 430)], radius=10, fill=frame_color)
        f_draw.rounded_rectangle([(cx + 210, 400), (cx + 255, 430)], radius=10, fill=frame_color)

        canvas.alpha_composite(frame_img)

        back_w, back_h = 440, 420
        back_x, back_y = cx - back_w // 2, 220

        back_mask = Image.new("L", (back_w, back_h), 0)
        bm_draw = ImageDraw.Draw(back_mask)
        bm_draw.rounded_rectangle([(0, 0), (back_w, back_h)], radius=45, fill=255)

        pattern_back = tile_pattern_surface(pattern_img, back_w, back_h, repeat_scale=repeat_scale)
        cushion_shading = Image.new("RGBA", (back_w, back_h), (0, 0, 0, 0))
        cs_draw = ImageDraw.Draw(cushion_shading)
        for y in range(back_h):
            val = int(55 * (y / float(back_h)) ** 1.5)
            cs_draw.line([(0, y), (back_w, y)], fill=(0, 0, 0, val))

        back_surface = Image.new("RGBA", (back_w, back_h), (255, 255, 255, 255))
        back_surface.paste(pattern_back, (0, 0), back_mask)
        back_surface.alpha_composite(cushion_shading)

        b_edge = Image.new("RGBA", (back_w, back_h), (0, 0, 0, 0))
        be_draw = ImageDraw.Draw(b_edge)
        be_draw.rounded_rectangle([(2, 2), (back_w - 2, back_h - 2)], radius=44, fill=None, outline=(0, 0, 0, 40), width=4)
        back_surface.alpha_composite(b_edge)

        canvas.paste(back_surface, (back_x, back_y), back_mask)

        seat_w, seat_h = 480, 220
        seat_x, seat_y = cx - seat_w // 2, 540

        seat_mask = Image.new("L", (seat_w, seat_h), 0)
        sm_draw = ImageDraw.Draw(seat_mask)
        sm_draw.rounded_rectangle([(0, 0), (seat_w, seat_h)], radius=35, fill=255)

        pattern_seat = tile_pattern_surface(pattern_img, seat_w, seat_h, repeat_scale=repeat_scale)

        seat_surface = Image.new("RGBA", (seat_w, seat_h), (255, 255, 255, 255))
        seat_surface.paste(pattern_seat, (0, 0), seat_mask)

        seat_shading = Image.new("RGBA", (seat_w, seat_h), (0, 0, 0, 0))
        ss_draw = ImageDraw.Draw(seat_shading)
        for y in range(seat_h):
            val = int(60 * (y / float(seat_h)))
            ss_draw.line([(0, y), (seat_w, y)], fill=(0, 0, 0, val))
        seat_surface.alpha_composite(seat_shading)

        s_edge = Image.new("RGBA", (seat_w, seat_h), (0, 0, 0, 0))
        se_draw = ImageDraw.Draw(s_edge)
        se_draw.rounded_rectangle([(2, 2), (seat_w - 2, seat_h - 2)], radius=34, fill=None, outline=(0, 0, 0, 40), width=4)
        seat_surface.alpha_composite(s_edge)

        canvas.paste(seat_surface, (seat_x, seat_y), seat_mask)

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        canvas.save(output_path)
        return canvas
