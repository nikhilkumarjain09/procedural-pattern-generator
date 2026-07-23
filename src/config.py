"""
Typed configuration dataclasses, color palette definitions, and validation logic.
"""

import math
from dataclasses import dataclass, field
from typing import List, Tuple, Union

ColorInput = Union[str, Tuple[int, int, int], Tuple[int, int, int, int]]


def parse_color(color: ColorInput) -> Tuple[int, int, int, int]:
    """Parses hex color string (#RGB, #RGBA, #RRGGBB, #RRGGBBAA) or tuple into RGBA tuple."""
    if isinstance(color, tuple):
        if len(color) == 3:
            return (color[0], color[1], color[2], 255)
        elif len(color) == 4:
            return color
        raise ValueError(f"Color tuple must have 3 or 4 elements, got {len(color)}")

    if isinstance(color, str):
        c = color.lstrip("#")
        try:
            if len(c) == 3:  # #RGB
                r, g, b = [int(ch * 2, 16) for ch in c]
                return (r, g, b, 255)
            elif len(c) == 4:  # #RGBA
                r, g, b, a = [int(ch * 2, 16) for ch in c]
                return (r, g, b, a)
            elif len(c) == 6:  # #RRGGBB
                r, g, b = [int(c[i : i + 2], 16) for i in (0, 2, 4)]
                return (r, g, b, 255)
            elif len(c) == 8:  # #RRGGBBAA
                r, g, b, a = [int(c[i : i + 2], 16) for i in (0, 2, 4, 6)]
                return (r, g, b, a)
        except ValueError as err:
            raise ValueError(f"Invalid hex color string format: '{color}'") from err

        raise ValueError(f"Invalid hex color string format: '{color}'")

    raise TypeError(f"Unsupported color format type: {type(color)}")


def get_divisors(n: int) -> List[int]:
    """Returns a sorted list of all positive integer divisors of n."""
    if n < 1:
        raise ValueError(f"n must be positive integer, got {n}")
    divs = []
    for i in range(1, math.isqrt(n) + 1):
        if n % i == 0:
            divs.append(i)
            if i * i != n:
                divs.append(n // i)
    return sorted(divs)


def choose_repeat_width(target_width: int, desired_repeat_width: int) -> int:
    """
    Selects a mathematically valid integer divisor of target_width closest to desired_repeat_width.

    Tie-breaking rule: If two valid divisors are equidistant from desired_repeat_width,
    selects the larger divisor (favouring larger, fewer repeat tiles).
    """
    if target_width < 1:
        raise ValueError(f"target_width must be positive, got {target_width}")
    if desired_repeat_width < 1:
        raise ValueError(f"desired_repeat_width must be positive, got {desired_repeat_width}")

    divs = get_divisors(target_width)
    return min(divs, key=lambda d: (abs(d - desired_repeat_width), -d))


@dataclass(frozen=True)
class Palette:
    """
    Represents a color scheme for background, primary motif, accents, and strokes.
    Cleanly separates color representation from geometry functions.
    """
    ground: ColorInput = "#FDFBF7"
    primary: ColorInput = "#1D2B53"
    accent: ColorInput = "#D4AF37"
    secondary: ColorInput = "#2A3B68"
    outline: ColorInput = "#00000018"
    name: str = "custom"

    @property
    def motif(self) -> ColorInput:
        return self.primary

    @property
    def ground_rgba(self) -> Tuple[int, int, int, int]:
        return parse_color(self.ground)

    @property
    def primary_rgba(self) -> Tuple[int, int, int, int]:
        return parse_color(self.primary)

    @property
    def accent_rgba(self) -> Tuple[int, int, int, int]:
        return parse_color(self.accent)

    @property
    def secondary_rgba(self) -> Tuple[int, int, int, int]:
        return parse_color(self.secondary)

    @property
    def outline_rgba(self) -> Tuple[int, int, int, int]:
        return parse_color(self.outline)


# Presets for showcase deliverables
PALETTE_FLORAL_INDIGO = Palette(
    ground="#FDFBF7",
    primary="#1D2B53",
    accent="#D4AF37",
    secondary="#2A3B68",
    outline="#00000018",
    name="floral_indigo",
)

PALETTE_FLORAL_TERRACOTTA = Palette(
    ground="#F5EBE0",
    primary="#C85A32",
    accent="#4A3B32",
    secondary="#8B4513",
    outline="#0000001A",
    name="floral_terracotta",
)

PALETTE_GEOMETRIC_DARK = Palette(
    ground="#0D1117",
    primary="#E6EDF3",
    accent="#58A6FF",
    secondary="#21262D",
    outline="#FFFFFF20",
    name="geometric_dark",
)


@dataclass(frozen=True)
class PatternConfig:
    """
    Immutable pattern configuration enforcing exact fit-to-N width constraints.
    """
    target_width: int = 2688
    target_height: int = 2688
    motif_density: int = 8
    petal_count: int = 8
    motif_radius: float = 0.38
    petal_pointedness: float = 1.6
    accent_scale: float = 0.45
    palette: Palette = field(default_factory=lambda: PALETTE_FLORAL_INDIGO)
    enable_lattice_accents: bool = True
    supersample: int = 2

    def __post_init__(self):
        if self.target_width < 1:
            raise ValueError(f"target_width must be positive, got {self.target_width}")

        if self.target_height < 1:
            raise ValueError(f"target_height must be positive, got {self.target_height}")

        if self.motif_density < 1:
            raise ValueError(f"motif_density must be >= 1, got {self.motif_density}")

        if self.target_width % self.motif_density != 0:
            raise ValueError(
                f"Fixed width constraint violation: target_width ({self.target_width}) "
                f"must be exactly divisible by motif_density ({self.motif_density}). "
                f"Remainder is {self.target_width % self.motif_density}."
            )

        if self.target_height % self.motif_density != 0:
            raise ValueError(
                f"Fixed height constraint violation: target_height ({self.target_height}) "
                f"must be exactly divisible by motif_density ({self.motif_density})."
            )

        if self.petal_count < 3:
            raise ValueError(f"petal_count must be at least 3, got {self.petal_count}")

        if self.motif_radius <= 0.0 or self.motif_radius > 0.8:
            raise ValueError(f"motif_radius must be in (0.0, 0.8], got {self.motif_radius}")

        if self.petal_pointedness <= 0.0:
            raise ValueError(f"petal_pointedness must be positive, got {self.petal_pointedness}")

        if self.accent_scale <= 0.0:
            raise ValueError(f"accent_scale must be positive, got {self.accent_scale}")

        if self.supersample < 1 or self.supersample > 4:
            raise ValueError(f"supersample must be in [1, 4], got {self.supersample}")

    @classmethod
    def from_desired_repeat_width(
        cls,
        target_width: int,
        desired_repeat_width: int,
        target_height: int = None,
        **kwargs,
    ) -> "PatternConfig":
        if target_height is None:
            target_height = target_width

        selected_width = choose_repeat_width(target_width, desired_repeat_width)
        density = target_width // selected_width
        return cls(
            target_width=target_width,
            target_height=target_height,
            motif_density=density,
            **kwargs,
        )

    @property
    def repeat_width(self) -> int:
        return self.target_width // self.motif_density

    @property
    def repeat_height(self) -> int:
        return self.target_height // self.motif_density

    @property
    def repeats_across(self) -> int:
        return self.motif_density

    def report_width_constraint(self) -> str:
        tw = self.target_width
        rw = self.repeat_width
        k = self.repeats_across
        return f"Target: {tw} px | Repeat: {rw} px | Repeats across: {k} | Verification: {rw} * {k} = {rw * k}"
