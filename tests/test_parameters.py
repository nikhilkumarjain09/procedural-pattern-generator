"""
Palette independence and configuration validation unit tests.
"""

import os
import sys
import numpy as np
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.config import (
    PatternConfig,
    parse_color,
    PALETTE_FLORAL_INDIGO,
    PALETTE_FLORAL_TERRACOTTA,
)
from src.renderer import PatternRenderer


def test_palette_independence():
    """Verify geometry parameters remain unchanged while image color output changes."""
    config_indigo = PatternConfig(
        target_width=256,
        target_height=256,
        motif_density=4,
        petal_count=8,
        motif_radius=0.38,
        petal_pointedness=1.6,
        accent_scale=0.45,
        palette=PALETTE_FLORAL_INDIGO,
    )

    config_terracotta = PatternConfig(
        target_width=256,
        target_height=256,
        motif_density=4,
        petal_count=8,
        motif_radius=0.38,
        petal_pointedness=1.6,
        accent_scale=0.45,
        palette=PALETTE_FLORAL_TERRACOTTA,
    )

    assert config_indigo.petal_count == config_terracotta.petal_count
    assert config_indigo.motif_radius == config_terracotta.motif_radius
    assert config_indigo.petal_pointedness == config_terracotta.petal_pointedness
    assert config_indigo.accent_scale == config_terracotta.accent_scale
    assert config_indigo.motif_density == config_terracotta.motif_density

    img_indigo = PatternRenderer(config_indigo).render_pattern()
    img_terracotta = PatternRenderer(config_terracotta).render_pattern()

    arr_indigo = np.array(img_indigo)
    arr_terracotta = np.array(img_terracotta)

    assert not np.array_equal(arr_indigo, arr_terracotta), "Palette independence failure: Images were identical despite different palettes"


def test_invalid_configuration():
    """Test validation errors for invalid parameters."""
    with pytest.raises(ValueError) as exc_info:
        PatternConfig(petal_count=2)
    assert "petal_count must be at least 3" in str(exc_info.value)

    with pytest.raises(ValueError) as exc_info:
        PatternConfig(motif_radius=0.0)
    assert "motif_radius must be in (0.0, 0.8]" in str(exc_info.value)

    with pytest.raises(ValueError) as exc_info:
        PatternConfig(motif_radius=-0.2)
    assert "motif_radius must be in (0.0, 0.8]" in str(exc_info.value)

    with pytest.raises(ValueError) as exc_info:
        PatternConfig(target_width=0, motif_density=4)
    assert "target_width must be positive" in str(exc_info.value)

    with pytest.raises(ValueError) as exc_info:
        PatternConfig(target_width=2688, motif_density=5)
    assert "must be exactly divisible by motif_density" in str(exc_info.value)

    with pytest.raises(ValueError) as exc_info:
        parse_color("#ZZZZZZ")
    assert "Invalid hex color string format" in str(exc_info.value)

    with pytest.raises(ValueError) as exc_info:
        parse_color("#12345")
    assert "Invalid hex color string format" in str(exc_info.value)
