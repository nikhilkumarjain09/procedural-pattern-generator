"""
Periodic tiling orchestrator. Manages fundamental tile grid layout and toroidal coordinate wrapping.
"""

from dataclasses import dataclass
from typing import List, Tuple
from .config import PatternConfig
from .geometry import (
    Polygon,
    get_bounding_radius,
    get_toroidal_neighbor_offsets,
    translate_polygon,
)
from .motif import DecorativeMotif, MotifElement


@dataclass(frozen=True)
class PositionedPrimitive:
    """Represents a motif primitive placed at an absolute position with toroidal offsets."""
    polygon: Polygon
    role: str
    center_x: float
    center_y: float
    stroke_width: float
    offsets: List[Tuple[float, float]]


class TilingEngine:
    """
    Orchestrates fundamental repeat tile layout and generates positioned primitives
    with complete toroidal boundary wrapping.
    """

    def __init__(self, config: PatternConfig):
        self.config = config
        self.tile_w = float(config.repeat_width)
        self.tile_h = float(config.repeat_height)
        self.motif_builder = DecorativeMotif(config, self.tile_w)

    def generate_tile_primitives(self) -> List[PositionedPrimitive]:
        """
        Generates all graphic primitives required to render a seamless fundamental tile,
        with complete toroidal neighbor offset calculations.
        """
        positioned: List[PositionedPrimitive] = []

        # --- 1. Lattice Accents (at corner (0,0)) ---
        lattice_elements = self.motif_builder.build_lattice_accents()
        for elem in lattice_elements:
            r_max = get_bounding_radius(elem.polygon)
            offsets = get_toroidal_neighbor_offsets(0.0, 0.0, r_max, self.tile_w, self.tile_h)
            positioned.append(
                PositionedPrimitive(
                    polygon=elem.polygon,
                    role=elem.role,
                    center_x=0.0,
                    center_y=0.0,
                    stroke_width=elem.stroke_width,
                    offsets=offsets,
                )
            )

        # --- 2. Central Rosette Motif (at center (tile_w / 2, tile_h / 2)) ---
        center_x = self.tile_w / 2.0
        center_y = self.tile_h / 2.0

        rosette_layers = self.motif_builder.build_rosette_layers()
        for elem in rosette_layers:
            r_max = get_bounding_radius(elem.polygon)
            offsets = get_toroidal_neighbor_offsets(center_x, center_y, r_max, self.tile_w, self.tile_h)
            positioned.append(
                PositionedPrimitive(
                    polygon=elem.polygon,
                    role=elem.role,
                    center_x=center_x,
                    center_y=center_y,
                    stroke_width=elem.stroke_width,
                    offsets=offsets,
                )
            )

        # --- 3. Central Core Star ---
        core_star = self.motif_builder.build_core_star()
        r_max = get_bounding_radius(core_star.polygon)
        offsets = get_toroidal_neighbor_offsets(center_x, center_y, r_max, self.tile_w, self.tile_h)
        positioned.append(
            PositionedPrimitive(
                polygon=core_star.polygon,
                role=core_star.role,
                center_x=center_x,
                center_y=center_y,
                stroke_width=core_star.stroke_width,
                offsets=offsets,
            )
        )

        return positioned
