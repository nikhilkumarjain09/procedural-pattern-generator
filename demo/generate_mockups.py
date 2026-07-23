"""
Generator script for real-world product mockups.
Consumes seamless pattern outputs and generates product demonstration visualizations in demo_outputs/.
Includes physical repeat scale demonstrations for Small (0.25), Medium (0.50), and Large (0.85).
"""

import os
import sys

# Handle execution from repo root or demo/ directory
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.config import (
    PatternConfig,
    PALETTE_FLORAL_INDIGO,
    PALETTE_FLORAL_TERRACOTTA,
    PALETTE_GEOMETRIC_DARK,
)
from src.renderer import PatternRenderer
from demo.product_mockups import ProductMockupEngine, ProductApplicationConfig


def generate_all_product_mockups():
    os.makedirs("demo_outputs", exist_ok=True)

    # Instantiate renderer configs
    cfg_indigo = PatternConfig(
        target_width=2688,
        target_height=2688,
        motif_density=8,
        petal_count=8,
        motif_radius=0.38,
        petal_pointedness=1.0,
        accent_scale=0.45,
        palette=PALETTE_FLORAL_INDIGO,
    )

    cfg_terracotta = PatternConfig(
        target_width=2688,
        target_height=2688,
        motif_density=6,
        petal_count=12,
        motif_radius=0.42,
        petal_pointedness=2.0,
        accent_scale=0.55,
        palette=PALETTE_FLORAL_TERRACOTTA,
    )

    cfg_geometric = PatternConfig(
        target_width=2688,
        target_height=2688,
        motif_density=12,
        petal_count=16,
        motif_radius=0.44,
        petal_pointedness=3.2,
        accent_scale=0.65,
        palette=PALETTE_GEOMETRIC_DARK,
    )

    print("Rendering base pattern images for product mockups...")
    img_indigo = PatternRenderer(cfg_indigo).render_pattern()
    img_terracotta = PatternRenderer(cfg_terracotta).render_pattern()
    img_geometric = PatternRenderer(cfg_geometric).render_pattern()

    mockups = [
        # Product Mockups
        ("demo_outputs/mug_indigo.png", "Indigo Floral Ceramic Mug", lambda path: ProductMockupEngine.render_mug_mockup(img_indigo, path, is_cup=False)),
        ("demo_outputs/mug_terracotta.png", "Terracotta Floral Ceramic Cup", lambda path: ProductMockupEngine.render_mug_mockup(img_terracotta, path, is_cup=True)),
        ("demo_outputs/mug_geometric.png", "Geometric Dark Ceramic Mug", lambda path: ProductMockupEngine.render_mug_mockup(img_geometric, path, is_cup=False)),
        ("demo_outputs/chair_indigo.png", "Upholstered Chair - Floral Indigo", lambda path: ProductMockupEngine.render_chair_mockup(img_indigo, path, repeat_scale=0.50)),
        ("demo_outputs/chair_geometric.png", "Upholstered Chair - Geometric Dark", lambda path: ProductMockupEngine.render_chair_mockup(img_geometric, path, repeat_scale=0.25)),
        ("demo_outputs/table_indigo.png", "Decorative Ceramic Mosaic Table - Floral Indigo", lambda path: ProductMockupEngine.render_table_mockup(img_indigo, path, surface_type="ceramic", repeat_scale=0.45)),
        ("demo_outputs/table_geometric.png", "Printed Laminate Table - Geometric Dark", lambda path: ProductMockupEngine.render_table_mockup(img_geometric, path, surface_type="laminate", repeat_scale=0.35)),

        # Physical Repeat Scale Demonstrations (Indigo Floral Design at 3 Physical Scales)
        ("demo_outputs/scale_small_indigo.png", "Indigo Floral - Small Physical Scale (repeat_scale=0.25)", lambda path: ProductMockupEngine.render_chair_mockup(img_indigo, path, repeat_scale=0.25)),
        ("demo_outputs/scale_medium_indigo.png", "Indigo Floral - Medium Physical Scale (repeat_scale=0.50)", lambda path: ProductMockupEngine.render_chair_mockup(img_indigo, path, repeat_scale=0.50)),
        ("demo_outputs/scale_large_indigo.png", "Indigo Floral - Large Physical Scale (repeat_scale=0.85)", lambda path: ProductMockupEngine.render_chair_mockup(img_indigo, path, repeat_scale=0.85)),
    ]

    print("\nGenerating product visualization mockups in demo_outputs/...")
    for filepath, desc, render_func in mockups:
        render_func(filepath)
        size_kb = os.path.getsize(filepath) / 1024.0
        print(f"  [OK] Saved '{filepath}' ({desc}) - {size_kb:.1f} KB")


if __name__ == "__main__":
    generate_all_product_mockups()
