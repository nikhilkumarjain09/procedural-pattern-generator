"""
Command-line interface (CLI) for procedural parametric motif & pattern generation.
"""

import argparse
import sys
import time

from src.config import (
    PatternConfig,
    Palette,
    parse_color,
    PALETTE_FLORAL_INDIGO,
    PALETTE_FLORAL_TERRACOTTA,
    PALETTE_GEOMETRIC_DARK,
)
from src.renderer import PatternRenderer


PRESETS = {
    "indigo": PatternConfig(
        target_width=2688,
        target_height=2688,
        motif_density=8,
        petal_count=8,
        motif_radius=0.38,
        petal_pointedness=1.0,
        accent_scale=0.45,
        palette=PALETTE_FLORAL_INDIGO,
    ),
    "terracotta": PatternConfig(
        target_width=2688,
        target_height=2688,
        motif_density=6,
        petal_count=12,
        motif_radius=0.42,
        petal_pointedness=2.0,
        accent_scale=0.55,
        palette=PALETTE_FLORAL_TERRACOTTA,
    ),
    "geometric": PatternConfig(
        target_width=2688,
        target_height=2688,
        motif_density=12,
        petal_count=16,
        motif_radius=0.44,
        petal_pointedness=3.2,
        accent_scale=0.65,
        palette=PALETTE_GEOMETRIC_DARK,
    ),
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Procedural Seamless Pattern Generator (Parametric Rosettes & Tiling)."
    )
    parser.add_argument(
        "--preset",
        choices=["indigo", "terracotta", "geometric"],
        help="Use a preconfigured design preset.",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=2688,
        help="Target pattern canvas width in pixels (default: 2688).",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=2688,
        help="Target pattern canvas height in pixels (default: 2688).",
    )
    parser.add_argument(
        "--petals",
        type=int,
        default=8,
        help="Number of petals in the rotational motif (default: 8).",
    )
    parser.add_argument(
        "--radius",
        type=float,
        default=0.38,
        help="Motif radius relative to fundamental tile size (default: 0.38).",
    )
    parser.add_argument(
        "--pointedness",
        type=float,
        default=1.6,
        help="Petal curvature exponent p (default: 1.6).",
    )
    parser.add_argument(
        "--density",
        type=int,
        default=8,
        help="Number of repeat tiles across the width/height (default: 8).",
    )
    parser.add_argument(
        "--desired-repeat-width",
        type=int,
        help="Approximate desired repeat tile width in pixels.",
    )
    parser.add_argument(
        "--ground",
        type=str,
        help="Hex color for background ground.",
    )
    parser.add_argument(
        "--motif",
        type=str,
        help="Hex color for primary motif petals.",
    )
    parser.add_argument(
        "--accent",
        type=str,
        help="Hex color for inner accent star.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="outputs/pattern_output.png",
        help="Output PNG file path (default: outputs/pattern_output.png).",
    )
    parser.add_argument(
        "--export-tile",
        action="store_true",
        help="Also export the fundamental repeat tile PNG.",
    )
    parser.add_argument(
        "--debug-grid",
        action="store_true",
        help="Also export a 3x3 debug seam grid PNG with inspection lines.",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Perform non-destructive pattern integrity verification checks.",
    )
    return parser


def generate_showcase_deliverables():
    """Generates the three required showcase PNG pattern deliverables."""
    print("Generating final showcase pattern outputs (width = 2688 px)...\n")

    for preset_name, filepath in [
        ("indigo", "outputs/floral_indigo.png"),
        ("terracotta", "outputs/floral_terracotta.png"),
        ("geometric", "outputs/geometric_variant.png"),
    ]:
        cfg = PRESETS[preset_name]
        renderer = PatternRenderer(cfg)
        renderer.save_png(filepath)
        report = renderer.verify_pattern_integrity()

        print("=" * 50)
        print(f"Target size             : {cfg.target_width} x {cfg.target_height} px")
        print(f"Fundamental repeat size : {cfg.repeat_width} x {cfg.repeat_height} px")
        print(f"Number of repeats       : {cfg.repeats_across} across ({cfg.repeats_across}x{cfg.repeats_across} grid)")
        print(f"Petal count             : {cfg.petal_count}")
        print(f"Pointedness             : {cfg.petal_pointedness}")
        print(f"Palette                 : ground={cfg.palette.ground}, motif={cfg.palette.primary}, accent={cfg.palette.accent}")
        print(f"Output path             : '{filepath}'")
        print(f"SHA-256                 : {report['sha256']}")
        print("=" * 50)


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.preset:
        base_cfg = PRESETS[args.preset]
        cfg = PatternConfig(
            target_width=args.width,
            target_height=args.height,
            motif_density=args.density if args.density != 8 else base_cfg.motif_density,
            petal_count=args.petals if args.petals != 8 else base_cfg.petal_count,
            motif_radius=args.radius if args.radius != 0.38 else base_cfg.motif_radius,
            petal_pointedness=args.pointedness if args.pointedness != 1.6 else base_cfg.petal_pointedness,
            accent_scale=base_cfg.accent_scale,
            palette=base_cfg.palette,
        )
    elif args.desired_repeat_width:
        cfg = PatternConfig.from_desired_repeat_width(
            target_width=args.width,
            desired_repeat_width=args.desired_repeat_width,
            target_height=args.height,
            petal_count=args.petals,
            motif_radius=args.radius,
            petal_pointedness=args.pointedness,
        )
    else:
        palette = PALETTE_FLORAL_INDIGO
        if args.ground or args.motif or args.accent:
            palette = Palette(
                ground=args.ground or palette.ground,
                primary=args.motif or palette.primary,
                accent=args.accent or palette.accent,
                name="custom",
            )
        cfg = PatternConfig(
            target_width=args.width,
            target_height=args.height,
            motif_density=args.density,
            petal_count=args.petals,
            motif_radius=args.radius,
            petal_pointedness=args.pointedness,
            palette=palette,
        )

    renderer = PatternRenderer(cfg)

    if args.verify:
        report = renderer.verify_pattern_integrity()
        print("=" * 50)
        print("PATTERN VERIFICATION\n")
        print(f"Target width           : {report['target_width']} px")
        print(f"Repeat width           : {report['repeat_width']} px")
        print(f"Repeats across         : {report['repeats_across']}")
        print(f"Width equation         : {report['repeat_width']} * {report['repeats_across']} = {report['target_width']} [{'PASS' if report['width_equation_ok'] else 'FAIL'}]\n")
        print(f"Horizontal periodicity : {'PASS' if report['horizontal_ok'] else 'FAIL'}")
        print(f"Vertical periodicity   : {'PASS' if report['vertical_ok'] else 'FAIL'}")
        print(f"Corner wrapping        : {'PASS' if report['corner_ok'] else 'FAIL'}")
        print(f"Determinism check      : {'PASS' if report['determinism_ok'] else 'FAIL'}\n")
        print(f"Output SHA-256         : {report['sha256']}")
        print("=" * 50)
        return

    renderer.save_png(args.output)

    if args.export_tile:
        tile_img = renderer.render_tile()
        tile_img.save("outputs/fundamental_tile.png")

    if args.debug_grid:
        grid_img = renderer.render_debug_grid()
        grid_img.save("outputs/debug_3x3_grid.png")


if __name__ == "__main__":
    main()
