"""
Horizontal periodicity, vertical periodicity, and corner wrapping unit tests.
"""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.config import PatternConfig, PALETTE_FLORAL_INDIGO
from src.renderer import PatternRenderer


def test_horizontal_periodicity():
    """Verify translating the pattern by one repeat width produces equivalent content."""
    config = PatternConfig(
        target_width=256,
        target_height=256,
        motif_density=4,
        petal_count=8,
        motif_radius=0.38,
        petal_pointedness=1.6,
        accent_scale=0.45,
        palette=PALETTE_FLORAL_INDIGO,
        enable_lattice_accents=True,
    )

    renderer = PatternRenderer(config)
    grid_img = renderer.render_debug_grid(grid_cols=3, grid_rows=3, draw_grid_lines=False)
    arr = np.array(grid_img)

    W = config.repeat_width
    H = config.repeat_height

    center_window = arr[H : 2 * H, W : 2 * W, :]
    right_window = arr[H : 2 * H, 2 * W : 3 * W, :]
    left_window = arr[H : 2 * H, 0 : W, :]

    assert np.array_equal(center_window, right_window), "Horizontal periodicity failure: +1 repeat width mismatch"
    assert np.array_equal(center_window, left_window), "Horizontal periodicity failure: -1 repeat width mismatch"


def test_vertical_periodicity():
    """Verify translating by one repeat height produces equivalent content."""
    config = PatternConfig(
        target_width=256,
        target_height=256,
        motif_density=4,
        petal_count=8,
        motif_radius=0.38,
        petal_pointedness=1.6,
        accent_scale=0.45,
        palette=PALETTE_FLORAL_INDIGO,
        enable_lattice_accents=True,
    )

    renderer = PatternRenderer(config)
    grid_img = renderer.render_debug_grid(grid_cols=3, grid_rows=3, draw_grid_lines=False)
    arr = np.array(grid_img)

    W = config.repeat_width
    H = config.repeat_height

    center_window = arr[H : 2 * H, W : 2 * W, :]
    bottom_window = arr[2 * H : 3 * H, W : 2 * W, :]
    top_window = arr[0 : H, W : 2 * W, :]

    assert np.array_equal(center_window, bottom_window), "Vertical periodicity failure: +1 repeat height mismatch"
    assert np.array_equal(center_window, top_window), "Vertical periodicity failure: -1 repeat height mismatch"


def test_corner_wrapping():
    """Verify motifs crossing corners are represented through periodic copies across corner tiles."""
    config = PatternConfig(
        target_width=256,
        target_height=256,
        motif_density=4,
        petal_count=8,
        motif_radius=0.38,
        petal_pointedness=1.6,
        accent_scale=0.45,
        palette=PALETTE_FLORAL_INDIGO,
        enable_lattice_accents=True,
    )

    renderer = PatternRenderer(config)
    grid_img = renderer.render_debug_grid(grid_cols=3, grid_rows=3, draw_grid_lines=False)
    arr = np.array(grid_img)

    W = config.repeat_width
    H = config.repeat_height

    center_window = arr[H : 2 * H, W : 2 * W, :]

    top_left = arr[0 : H, 0 : W, :]
    top_right = arr[0 : H, 2 * W : 3 * W, :]
    bottom_left = arr[2 * H : 3 * H, 0 : W, :]
    bottom_right = arr[2 * H : 3 * H, 2 * W : 3 * W, :]

    assert np.array_equal(center_window, top_left), "Corner wrapping failure: top-left tile mismatch"
    assert np.array_equal(center_window, top_right), "Corner wrapping failure: top-right tile mismatch"
    assert np.array_equal(center_window, bottom_left), "Corner wrapping failure: bottom-left tile mismatch"
    assert np.array_equal(center_window, bottom_right), "Corner wrapping failure: bottom-right tile mismatch"
