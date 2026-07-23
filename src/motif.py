"""
Motif composition layer. Constructs radial floral rosettes by rotating canonical parametric primitives.
"""

import math
from dataclasses import dataclass
from typing import List
from .config import PatternConfig
from .geometry import (
    Polygon,
    generate_parametric_petal,
    generate_star_primitive,
    generate_diamond_primitive,
    rotate_polygon,
)


@dataclass(frozen=True)
class MotifElement:
    """Represents a graphic primitive polygon paired with its role/color designation."""
    polygon: Polygon
    role: str  # 'primary', 'secondary', 'accent', 'ground'
    stroke_width: float = 1.0


class DecorativeMotif:
    """
    Procedural floral rosette motif built by composing mathematical primitives.
    
    Hierarchy:
      Mathematical Primitive (t in [0,1]) -> Petal/Leaf Primitive -> Radial Motif -> Repeated Tile
    """

    def __init__(self, config: PatternConfig, tile_size: float):
        self.config = config
        self.tile_size = tile_size
        self.motif_radius = tile_size * config.motif_radius

    def build_rosette_layers(self) -> List[MotifElement]:
        """
        Builds full floral rosette by rotating a canonical parametric petal by:
          theta_k = 2 * pi * k / petal_count  for k = 0 ... petal_count - 1
        """
        elements: List[MotifElement] = []
        n_petals = self.config.petal_count

        # Compute max half width so petals tile radially without unnatural overlap
        angle_step = (2.0 * math.pi) / n_petals
        max_half_w = self.motif_radius * math.tan(angle_step / 2.0) * 0.90

        # 1. Canonical outer petal primitive (t in [0, 1])
        outer_canonical = generate_parametric_petal(
            radius=self.motif_radius,
            max_half_width=max_half_w,
            pointedness=self.config.petal_pointedness,
        )

        # 2. Canonical inner secondary petal primitive (scaled down)
        inner_canonical = generate_parametric_petal(
            radius=self.motif_radius * 0.62,
            max_half_width=max_half_w * 0.55,
            pointedness=max(0.4, self.config.petal_pointedness * 0.85),
        )

        half_step = angle_step / 2.0

        # Rotate outer petals around center (0, 0)
        for k in range(n_petals):
            angle = k * angle_step
            rotated_outer = rotate_polygon(outer_canonical, angle)
            elements.append(MotifElement(polygon=rotated_outer, role="primary", stroke_width=1.5))

        # Rotate inner secondary petals (interleaved by half_step)
        for k in range(n_petals):
            angle = k * angle_step + half_step
            rotated_inner = rotate_polygon(inner_canonical, angle)
            elements.append(MotifElement(polygon=rotated_inner, role="secondary", stroke_width=1.0))

        return elements

    def build_core_star(self) -> MotifElement:
        """Builds central multi-pointed star rosette core."""
        star_radius = self.motif_radius * 0.38 * self.config.accent_scale
        star_poly = generate_star_primitive(
            radius=star_radius,
            points=self.config.petal_count,
            inner_ratio=0.45,
        )
        return MotifElement(polygon=star_poly, role="accent", stroke_width=1.2)

    def build_lattice_accents(self) -> List[MotifElement]:
        """Builds corner/intersection leaf and diamond accents using 4-fold rotation."""
        if not self.config.enable_lattice_accents:
            return []

        accent_scale = self.motif_radius * 0.42 * self.config.accent_scale
        elements: List[MotifElement] = []

        # Canonical corner leaf primitive
        canonical_leaf = generate_parametric_petal(
            radius=accent_scale,
            max_half_width=accent_scale * 0.45,
            pointedness=1.6,
        )

        # 4-fold rotation for lattice corner emblem
        for k in range(4):
            angle = k * (math.pi / 2.0)
            elements.append(MotifElement(polygon=rotate_polygon(canonical_leaf, angle), role="secondary", stroke_width=1.0))

        # Corner diamond star
        diamond = generate_diamond_primitive(accent_scale * 0.45)
        elements.append(MotifElement(polygon=diamond, role="accent", stroke_width=1.0))

        return elements
