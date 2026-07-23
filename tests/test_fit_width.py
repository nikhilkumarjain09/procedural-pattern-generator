"""
Exact fit-to-N width and divisor selection algorithm unit tests.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.config import (
    PatternConfig,
    get_divisors,
    choose_repeat_width,
)
from src.renderer import PatternRenderer


def test_exact_fit_width_2688():
    """For N = 2688, assert final_image.width == 2688 and integer division invariants."""
    N = 2688
    valid_densities = [4, 6, 8, 12, 14, 16]

    for k in valid_densities:
        config = PatternConfig(
            target_width=N,
            target_height=N,
            motif_density=k,
        )

        rw = config.repeat_width
        repeats = config.repeats_across

        assert N % rw == 0, f"Exact width failure: N={N} not divisible by repeat_width={rw}"
        assert rw * repeats == N, f"Exact width failure: {rw} * {repeats} != {N}"
        assert isinstance(repeats, int), "Exact width failure: repeats_across must be integer"

        renderer = PatternRenderer(config)
        img = renderer.render_pattern()
        assert img.width == 2688, f"Image width failure: Expected 2688, got {img.width}"


def test_divisor_selection():
    """Verify nearest-divisor selection algorithm and deterministic tie-breaking."""
    N = 2688

    selected_1 = choose_repeat_width(N, desired_repeat_width=330)
    assert selected_1 in get_divisors(N), f"{selected_1} is not a valid divisor of {N}"
    assert N % selected_1 == 0
    assert selected_1 == 336

    selected_2 = choose_repeat_width(N, desired_repeat_width=500)
    assert selected_2 in get_divisors(N)
    assert N % selected_2 == 0
    assert selected_2 == 448

    selected_tie = choose_repeat_width(100, desired_repeat_width=15)
    assert selected_tie == 20
    assert 100 % selected_tie == 0
