"""
Pure mathematical primitives, parametric curve equations, and 2D transformations.
No dependence on imaging libraries.
"""

import math
from typing import List, Tuple

Point2D = Tuple[float, float]
Polygon = List[Point2D]


def polar_to_cartesian(r: float, theta_rad: float) -> Point2D:
    """Converts polar coordinates (r, theta) to Cartesian (x, y)."""
    return (r * math.cos(theta_rad), r * math.sin(theta_rad))


def rotate_point(pt: Point2D, angle_rad: float) -> Point2D:
    """Rotates a 2D point counter-clockwise around origin (0, 0)."""
    x, y = pt
    cos_a = math.cos(angle_rad)
    sin_a = math.sin(angle_rad)
    return (x * cos_a - y * sin_a, x * sin_a + y * cos_a)


def rotate_polygon(poly: Polygon, angle_rad: float) -> Polygon:
    """Rotates all points in a polygon counter-clockwise around (0, 0)."""
    return [rotate_point(pt, angle_rad) for pt in poly]


def translate_polygon(poly: Polygon, dx: float, dy: float) -> Polygon:
    """Translates all points in a polygon by (dx, dy)."""
    return [(x + dx, y + dy) for x, y in poly]


def scale_polygon(poly: Polygon, scale_x: float, scale_y: float = None) -> Polygon:
    """Scales a polygon relative to origin (0, 0)."""
    if scale_y is None:
        scale_y = scale_x
    return [(x * scale_x, y * scale_y) for x, y in poly]


def reflect_polygon(poly: Polygon, axis: str = "x") -> Polygon:
    """Reflects a polygon across specified axis ('x' or 'y')."""
    if axis.lower() == "x":
        return [(x, -y) for x, y in poly]
    elif axis.lower() == "y":
        return [(-x, y) for x, y in poly]
    raise ValueError(f"Reflection axis must be 'x' or 'y', got '{axis}'")


def get_bounding_radius(poly: Polygon) -> float:
    """Returns maximum Euclidean distance of any point in polygon from (0, 0)."""
    return max(math.hypot(x, y) for x, y in poly)


def get_toroidal_neighbor_offsets(
    center_x: float, center_y: float, bounding_radius: float, tile_w: float, tile_h: float
) -> List[Tuple[float, float]]:
    """
    Computes set of periodic shift offsets (dx, dy) in {-tile_w, 0, tile_w} x {-tile_h, 0, tile_h}
    whose translated geometry intersects the fundamental tile domain [0, tile_w] x [0, tile_h].
    Guarantees seamless boundary rendering across all 9 periodic toroidal neighbors.
    """
    offsets = []
    for dx in (-tile_w, 0.0, tile_w):
        for dy in (-tile_h, 0.0, tile_h):
            cx = center_x + dx
            cy = center_y + dy
            # Check overlap of bounding circle with tile bounding box [0, tile_w] x [0, tile_h]
            if (
                cx + bounding_radius >= 0.0
                and cx - bounding_radius <= tile_w
                and cy + bounding_radius >= 0.0
                and cy - bounding_radius <= tile_h
            ):
                offsets.append((dx, dy))
    return offsets


def generate_parametric_petal(
    radius: float,
    max_half_width: float,
    pointedness: float = 1.6,
    samples: int = 40,
) -> Polygon:
    """
    Generates a canonical parametric 2D petal polygon along the positive X-axis (angle 0)
    from a normalized parameter t in [0, 1].

    Parametric Equations:
      x(t) = radius * t
      w(t) = max_half_width * (sin(pi * t) ** pointedness)

    Top curve:   (x(t), +w(t)) for t in [0, 1]
    Bottom curve: (x(t), -w(t)) for t in [1, 0] (reversed)
    """
    top_half: Polygon = []
    bot_half: Polygon = []

    for i in range(samples + 1):
        t = i / float(samples)
        x = radius * t
        w = max_half_width * (math.sin(math.pi * t) ** pointedness)
        top_half.append((x, w))
        bot_half.append((x, -w))

    return top_half + bot_half[::-1]


def generate_star_primitive(
    radius: float, points: int, inner_ratio: float = 0.45
) -> Polygon:
    """Generates an N-pointed star polygon centered at (0, 0)."""
    pts: Polygon = []
    total_vertices = points * 2
    angle_step = math.pi / points

    for i in range(total_vertices):
        angle = i * angle_step - math.pi / 2.0
        r = radius if (i % 2 == 0) else (radius * inner_ratio)
        pts.append(polar_to_cartesian(r, angle))

    return pts


def generate_diamond_primitive(size: float, aspect_ratio: float = 1.4) -> Polygon:
    """Generates a diamond shape centered at (0, 0)."""
    w = size
    h = size * aspect_ratio
    return [(0.0, -h), (w, 0.0), (0.0, h), (-w, 0.0)]
