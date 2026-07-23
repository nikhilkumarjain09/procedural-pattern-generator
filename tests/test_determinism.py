"""
Determinism and parameter sensitivity unit tests.
"""

import hashlib
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.config import PatternConfig, PALETTE_FLORAL_INDIGO
from src.renderer import PatternRenderer


def test_determinism_identity():
    """Verify that rendering twice with identical config produces 100% byte-identical PNG output."""
    config = PatternConfig(
        target_width=256,
        target_height=256,
        motif_density=4,
        petal_count=8,
        motif_radius=0.38,
        petal_pointedness=1.6,
        accent_scale=0.45,
        palette=PALETTE_FLORAL_INDIGO,
        supersample=2,
    )

    renderer_a = PatternRenderer(config)
    bytes_a = renderer_a.to_png_bytes()
    hash_a = hashlib.sha256(bytes_a).hexdigest()

    renderer_b = PatternRenderer(config)
    bytes_b = renderer_b.to_png_bytes()
    hash_b = hashlib.sha256(bytes_b).hexdigest()

    assert bytes_a == bytes_b, "Determinism failure: Rendered PNG byte buffers are not identical"
    assert hash_a == hash_b, f"Determinism failure: SHA-256 mismatch ({hash_a} != {hash_b})"


def test_parameter_sensitivity():
    """Verify that changing a parameter alters the rendered output bytes."""
    config_base = PatternConfig(
        target_width=256,
        target_height=256,
        motif_density=4,
        petal_count=8,
        petal_pointedness=1.6,
    )

    config_changed_petals = PatternConfig(
        target_width=256,
        target_height=256,
        motif_density=4,
        petal_count=12,
        petal_pointedness=1.6,
    )

    bytes_base = PatternRenderer(config_base).to_png_bytes()
    bytes_changed = PatternRenderer(config_changed_petals).to_png_bytes()

    assert bytes_base != bytes_changed, "Parameter sensitivity failure: Changing petal_count produced identical output"
