# Procedural Seamless Pattern Generator

A parametric Python system that procedurally generates mathematical floral and rosette decorative motifs and seamlessly repeats them across a two-dimensional periodic domain. Built entirely from parametric mathematical functions, polar equations, rotational symmetry, and geometric primitives—without external raster images, SVGs, photos, or pre-drawn artwork.

---

## Example Outputs

<div align="center">
  <table>
    <tr>
      <td align="center" width="33%">
        <a href="outputs/floral_indigo.png">
          <img src="outputs/floral_indigo.png" width="100%" alt="Floral Indigo"/>
        </a>
        <br/>
        <b>Floral Indigo</b>
        <br/>
        <sub>8-petal rosette ($K=8$, $336\times 336$ px tile)</sub>
      </td>
      <td align="center" width="33%">
        <a href="outputs/floral_terracotta.png">
          <img src="outputs/floral_terracotta.png" width="100%" alt="Floral Terracotta"/>
        </a>
        <br/>
        <b>Floral Terracotta</b>
        <br/>
        <sub>12-petal starflower ($K=6$, $448\times 448$ px tile)</sub>
      </td>
      <td align="center" width="33%">
        <a href="outputs/geometric_variant.png">
          <img src="outputs/geometric_variant.png" width="100%" alt="Geometric Dark"/>
        </a>
        <br/>
        <b>Geometric Dark</b>
        <br/>
        <sub>16-petal needle star ($K=12$, $224\times 224$ px tile)</sub>
      </td>
    </tr>
  </table>
</div>

---

## Requirements & Core Features

- **Parametric Generation**: Design parameters (`petal_count`, `motif_radius`, `petal_pointedness`, `accent_scale`, `motif_density`, `palette`).
- **Seamless Tiling**: Guaranteed periodic continuity via 2D toroidal coordinate wrapping across tile boundaries.
- **Byte-Level Determinism**: 100% reproducible binary PNG outputs verified via SHA-256 hashes (zero runtime randomness).
- **Decoupled Palette**: Pure geometric primitives separated from RGBA color maps for fast recolouring.
- **Exact Fit-to-N Constraint**: Enforces target canvas width $N = 2688$ via exact integer divisor selection without stretching or cropping.

---

## Mathematical Construction & Tiling Model

### 1. Canonical Parametric Petal
A canonical petal along $\theta = 0$ is generated from parameter $t \in [0, 1]$:

$$x(t) = R_{\text{motif}} \cdot t, \quad w(t) = W_{\text{max}} \cdot \left(\sin(\pi t)\right)^p$$

- **Peak Half-Width**: $W_{\text{max}} = R_{\text{motif}} \cdot \tan\left(\frac{\pi}{\text{petal-count}}\right) \cdot 0.90$
- **Curvature Exponent ($p$)**: Controls contour curvature ($p < 1.0$ bulbous, $p = 1.0$ teardrop, $p > 2.0$ sharp needle).

### 2. Rotational Symmetry ($C_N$)
Rotates canonical petal primitives around the origin $(0, 0)$ by angles:

$$\theta_k = \frac{2 \pi k}{\text{petal-count}} \quad \text{for } k = 0, 1, \dots, \text{petal-count} - 1$$

### 3. Toroidal Wrapped Rendering
Shapes crossing tile boundaries are evaluated across all 9 periodic shift vectors in the $3 \times 3$ neighborhood:

$$\delta \in \{-W_{\text{repeat}}, 0, W_{\text{repeat}}\} \times \{-H_{\text{repeat}}, 0, H_{\text{repeat}}\}$$

Any primitive crossing $x = 0$ has its exact continuation drawn at $x = W_{\text{repeat}}$, ensuring 100% boundary continuity.

---

## Exact Width Constraint ($N = 2688$)

Target width $N = 2688$ is satisfied strictly via integer division:

$$N \bmod W_{\text{repeat}} == 0 \quad \text{and} \quad K = N // W_{\text{repeat}}$$

### Divisor Selection Algorithm (`choose_repeat_width`)
`choose_repeat_width(2688, 330)` deterministically selects the nearest valid integer divisor of 2688 (**336 px**), resulting in an exact $8 \times 8$ tile grid ($336 \times 8 = 2688$ px) without non-uniform stretching or cropping.

---

## Installation & Usage

### 1. Installation
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run Preset Generators
```bash
python main.py --preset indigo --output outputs/floral_indigo.png
python main.py --preset terracotta --output outputs/floral_terracotta.png
python main.py --preset geometric --output outputs/geometric_variant.png
```

### 3. Non-Destructive Verification CLI
```bash
python main.py --preset indigo --width 2688 --verify
```

### 4. Run Automated Test Suite
```bash
pytest -v
```

### 5. Generate Real-World Product Demonstrations
```bash
python demo/generate_mockups.py
```
Generates cylindrical mug/cup wrapping, upholstered chair scaling, and tabletop mockups in `demo_outputs/`.

---

## Project Structure

```
.
├── main.py                   # Top-level CLI entry point
├── generate_examples.py      # Script to render all 2688x2688 showcase PNGs
├── requirements.txt          # Minimal dependencies (Pillow, numpy, pytest)
├── src/                      # Core assignment package
│   ├── config.py             # PatternConfig dataclass & divisor selection logic
│   ├── geometry.py           # Pure 2D math primitives & polar equations
│   ├── motif.py              # DecorativeMotif composition layer
│   ├── tiling.py             # TilingEngine & 3x3 toroidal wrapping
│   ├── renderer.py           # Pillow vector rasterization & verification engine
│   └── generate.py           # CLI application & preset definitions
├── demo/                     # Product visualization layer (mug, chair, table)
│   ├── product_mockups.py    # Product mockup engine & ProductApplicationConfig
│   └── generate_mockups.py   # Script to generate demo_outputs/
├── tests/                    # Automated pytest test suite
│   ├── test_determinism.py   # Determinism & parameter sensitivity tests
│   ├── test_seamless.py      # Periodicity & corner wrapping tests
│   ├── test_fit_width.py     # Exact fit-to-N width & divisor tests
│   └── test_parameters.py    # Palette independence & validation tests
├── outputs/                  # High-resolution pattern deliverables (2688x2688 px)
└── demo_outputs/             # Real-world product visualization deliverables
```
