# Technical Design Note: Procedural Seamless Pattern Generator

This document provides a comprehensive technical breakdown of the architecture, mathematical formulations, periodic domain modeling, fixed-width constraint algorithms, determinism controls, and design trade-offs implemented in the `procedural-pattern-generator` repository.

---

## 1. Problem Interpretation

The objective is to build a Python system that procedurally generates decorative floral/rosette motifs and tiles them into a seamless pattern saved as a high-resolution PNG image ($N = 2688$ px).

Key requirements:
1. **Pure Mathematical Procedural Generation**: Shapes constructed entirely from curves, equations, transformations, and symmetry—without pre-drawn SVG assets, photos, or hardcoded coordinates.
2. **True Periodicity by Construction**: Seamless edge continuity guaranteed mathematically on a periodic domain without post-processing edge tricks or blurs.
3. **Byte-Level Determinism**: 100% reproducible binary output for identical configurations.
4. **Exact Width Constraint ($N = 2688$)**: Repeat tile width must strictly divide target width $N$ without resizing, stretching, or cropping.

---

## 2. Design Goals (Correctness First)

- **Mathematical Geometry**: Formulate smooth, explainable parametric curves for petal contours.
- **Strict 2D Periodicity**: Model the rendering surface as a periodic quotient space $\mathbb{R}^2 / (W \mathbb{Z} \times H \mathbb{Z})$.
- **Deterministic Pipeline**: Guarantee pure functional behavior ($f(\text{config}) \to \text{bytes}$).
- **Exact Fit-to-N Logic**: Enforce integer division $N \bmod W_{\text{repeat}} == 0$ via a deterministic divisor selection algorithm.

---

## 3. Architecture & Module Responsibilities

The codebase enforces strict separation of concerns across focused modules:

```
src/
├── config.py     # Typed immutable dataclasses (PatternConfig, Palette) & divisor selection logic
├── geometry.py   # Pure 2D mathematical primitives, polar curves, & transforms (no image deps)
├── motif.py      # DecorativeMotif composition layer building rosettes from primitives
├── tiling.py     # TilingEngine managing periodic grid layout & 3x3 toroidal neighbor offsets
├── renderer.py   # PatternRenderer vector rasterization layer using Pillow & supersampling
└── generate.py   # CLI application entry point, presets, & metadata reporter
```

### Summary of Module Responsibilities:
- **`config.py`**: Holds `PatternConfig` and `Palette` frozen dataclasses. Computes divisors, selects repeat widths deterministically, and validates parameter bounds.
- **`geometry.py`**: Pure 2D mathematical primitives (rotations, translations, scalings, reflections, polar conversions, parametric petal curves, toroidal offset checks). Free of imaging library dependencies.
- **`motif.py`**: Composes primitives into structured rosettes (outer petals, inner interleaved petals, core star, corner lattice emblems).
- **`tiling.py`**: Manages fundamental repeat tile placement and calculates $3 \times 3$ periodic toroidal offset vectors for shapes crossing tile boundaries.
- **`renderer.py`**: Vector rasterization engine utilizing Pillow with $2\times$ supersampling antialiasing and Lanczos downsampling.
- **`generate.py`**: Command-line application supporting CLI flags, presets (`indigo`, `terracotta`, `geometric`), fundamental tile export (`--export-tile`), debug seam grids (`--debug-grid`), and metadata reporting.

---

## 4. Mathematical Primitives

All geometric transformations and curves are implemented in `src/geometry.py` using standard 2D Euclidean linear algebra:

### A. Rotation
A point $(x, y)$ is rotated counter-clockwise around the origin $(0, 0)$ by angle $\theta$:

$$\begin{pmatrix} x' \\ y' \end{pmatrix} = \begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix} \begin{pmatrix} x \\ y \end{pmatrix} = \begin{pmatrix} x\cos\theta - y\sin\theta \\ x\sin\theta + y\cos\theta \end{pmatrix}$$

### B. Translation
A point $(x, y)$ is shifted by translation vector $(\Delta x, \Delta y)$:

$$T(\Delta x, \Delta y) \cdot (x, y) = (x + \Delta x, y + \Delta y)$$

### C. Scaling
A point $(x, y)$ is scaled relative to the origin by factors $(s_x, s_y)$:

$$S(s_x, s_y) \cdot (x, y) = (x \cdot s_x, y \cdot s_y)$$

### D. Polar-to-Cartesian Conversion
Given radial distance $r$ and angle $\theta$:

$$x = r \cos\theta, \quad y = r \sin\theta$$

### E. Canonical Parametric Petal Construction
A canonical petal along the positive X-axis ($\theta = 0$) is generated from a normalized parameter $t \in [0, 1]$:

$$x(t) = R_{\text{motif}} \cdot t$$
$$w(t) = W_{\text{max}} \cdot \left(\sin(\pi t)\right)^p$$

where:
- $t \in [0, 1]$ parameterizes the curve from origin ($t=0$) to petal tip ($t=1$).
- $R_{\text{motif}} = W_{\text{tile}} \cdot \text{motif-radius}$.
- $W_{\text{max}} = R_{\text{motif}} \cdot \tan\left(\frac{\pi}{\text{petal-count}}\right) \cdot 0.90$ ensures petals fit radially without unnatural overlap.
- $p = \text{petal-pointedness}$ is the curvature exponent ($p < 1.0$ bulbous, $p = 1.0$ teardrop, $p > 2.0$ sharp needle).

The closed 2D polygon combines:
1. **Top Contour**: $(x(t), +w(t))$ for $t: 0 \to 1$
2. **Bottom Contour**: $(x(t), -w(t))$ for $t: 1 \to 0$

---

## 5. Motif Construction

A complete rosette motif is constructed by composing mathematical primitives around $(0, 0)$:

1. **Rotational Symmetry ($C_N$)**: The canonical outer petal polygon is rotated $N$ times by angles:
   $$\theta_k = \frac{2 \pi k}{\text{petal-count}} \quad \text{for } k = 0, 1, \dots, \text{petal-count} - 1$$
2. **Interleaved Inner Petals**: Secondary inner petals are scaled down ($R_{\text{inner}} = 0.62 R$) and rotated by $\theta_k + \frac{\pi}{\text{petal-count}}$.
3. **Concentric Core Star**: An $N$-pointed star core polygon with inner ratio $0.45$.
4. **Corner Lattice Emblems**: 4-fold rotation of a leaf primitive positioned at grid corners $(0, 0), (W, 0), (0, H), (W, H)$.

---

## 6. Periodic Tiling Model

### A. Fundamental Domain
The fundamental repeat tile is defined on the rectangle $[0, W) \times [0, H)$ where $W = W_{\text{repeat}}$ and $H = H_{\text{repeat}}$.

### B. Equivalence Relation
The 2D plane is partitioned into equivalence classes modulo tile periods:

$$(x, y) \equiv (x + k W, y + m H) \quad \text{for all integers } k, m \in \mathbb{Z}$$

### C. Toroidal Wrapped Rendering
For any graphic primitive centered at $(x_c, y_c)$ with bounding radius $R_{\text{max}}$:
- The bounding circle is evaluated across all 9 periodic shift vectors in the $3 \times 3$ neighborhood:
  $$(k, m) \in \{-1, 0, 1\} \times \{-1, 0, 1\}$$
- Any offset $(k \cdot W, m \cdot H)$ for which the translated shape intersects $[0, W] \times [0, H]$ is rendered.
- **Result**: A shape crossing $x = 0$ has its exact continuation rendered at $x = W$. Translating the rendered canvas by any integer repeat vector $(k W, m H)$ yields 100% pixel-for-pixel identity across horizontal, vertical, and diagonal corner boundaries.

---

## 7. Fixed-Width Solution ($N = 2688$)

### A. Divisor Selection Algorithm (`choose_repeat_width`)
To fit target canvas width $N = 2688$:

$$N \bmod W_{\text{repeat}} == 0 \quad \text{and} \quad \text{repeats-across} = N // W_{\text{repeat}}$$

Given target width $N$ and a desired approximate repeat size $W_{\text{desired}}$ (e.g. 330 px):

1. Compute sorted positive integer divisors:
   $$\text{divisors}(2688) = [1, 2, 3, 4, 6, 7, 8, 12, 14, 16, 21, 24, 28, 32, 42, 48, 56, 64, 84, 96, 112, 128, 168, 192, 224, 336, 384, 448, 672, 896, 1344, 2688]$$
2. Select divisor $W \in \text{divisors}(N)$ that minimizes $|W - W_{\text{desired}}|$.
3. **Deterministic Tie-Breaking**: If two divisors are equidistant from $W_{\text{desired}}$, the larger divisor is selected.

For example, `choose_repeat_width(2688, 330)` deterministically selects **336 px**, giving $\text{repeats-across} = 2688 // 336 = 8$. Verification: $336 \times 8 = 2688$ px.

---

## 8. Determinism

The pipeline guarantees byte-level binary reproducibility:

1. **Zero Runtime Randomness**: `random` and `numpy.random` are 100% unused.
2. **Ordered Iteration**: Replaced all set/dict key iterations with ordered `List` loops ($k = 0 \dots N-1$).
3. **No Dynamic PNG Metadata**: Standardized Pillow byte serialization omits dynamic creation timestamps.
4. **No External Fonts**: Pure mathematical vector polygons eliminate system font dependencies.
5. **Immutable Configuration**: Parameters are encapsulated in `@dataclass(frozen=True)` instances.

---

## 9. Testing Strategy

The test suite in `tests/` maps 1-to-1 with every specific requirement:

| Requirement | Test Function | Test File | Description |
| :--- | :--- | :--- | :--- |
| **1. Determinism** | `test_1_determinism_byte_and_sha256_identity` | `tests/test_determinism.py` | Renders twice, asserts identical PNG bytes & SHA-256 hash. |
| **2. Parameter Sensitivity** | `test_2_parameter_sensitivity_variation` | `tests/test_determinism.py` | Modifies `petal_count` / `pointedness`, asserts output bytes differ. |
| **3. Horizontal Periodicity** | `test_3_horizontal_periodicity` | `tests/test_seamless.py` | Asserts zero pixel delta across $+W$ horizontal translation. |
| **4. Vertical Periodicity** | `test_4_vertical_periodicity` | `tests/test_seamless.py` | Asserts zero pixel delta across $+H$ vertical translation. |
| **5. Corner Wrapping** | `test_5_corner_wrapping` | `tests/test_seamless.py` | Asserts exact periodic representation across all 4 corner tiles. |
| **6. Exact Width ($N=2688$)** | `test_6_exact_fit_width_2688_invariants` | `tests/test_fit_width.py` | Asserts `img.width == 2688`, $N \bmod W == 0$, $W \cdot K == N$. |
| **7. Divisor Selection** | `test_7_divisor_selection_algorithm` | `tests/test_fit_width.py` | Tests nearest-divisor selection & deterministic tie-breaking. |
| **8. Palette Independence** | `test_8_palette_independence` | `tests/test_parameters.py` | Verifies geometry remains identical while color pixels change. |
| **9. Invalid Configuration** | `test_9_invalid_configuration_validation_errors` | `tests/test_parameters.py` | Asserts `ValueError` handling for invalid inputs. |

---

## 10. Assumptions and Trade-offs

1. **Raster Output Choice**: PNG output was selected for self-contained image deliverables.
2. **$3 \times 3$ Toroidal Offset Rendering**: Evaluating primitives across 9 offsets renders extra off-screen shapes, but guarantees mathematical seamlessness by construction without complex polygon clipping.
3. **Divisor Constraint**: Repeat tile width is strictly constrained to integer divisors of target width $N$, prioritizing geometric integrity over arbitrary non-divisible repeat sizes.
4. **Supersampling Antialiasing**: Vector rasterization uses $2\times$ supersampling and Lanczos downsampling for crisp, deterministic antialiasing across platforms.

---

## 11. Alternatives Considered and Rejected

1. **Clipping Only**: Drawing primitives on a flat tile without periodic offsets clips boundary shapes at $x = 0$ or $x = W$, leaving incomplete, severed motifs at tile edges. *(Rejected)*
2. **Bitmap Mirroring**: Flipping alternate tiles horizontally/vertically creates kaleidoscope symmetry, but fails true translation periodicity. *(Rejected)*
3. **Resizing / Stretching**: Interpolating a non-divisible repeat image to $N = 2688$ introduces sub-pixel blurs, phase shifts, and aspect ratio distortion. *(Rejected)*
4. **Random Jitter**: Applying runtime random offsets destroys byte-level determinism. *(Rejected)*
