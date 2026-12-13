# Sorting Tray with Corner Funnel

A 100% support-free, single-piece parametric sorting tray with a seamlessly blended corner pouring funnel for easily returning screws, nuts, beads, SMD components, or tokens into zip bags, jars, and bottles.

## Features & Customizer Options

- **Configurable Tray Dimensions**: Adjust `tray_width`, `tray_depth`, `tray_height` (default `120 × 120 × 18 mm`), `wall_thickness` (`2.4 mm`), and `corner_radius` (`8.0 mm`).
- **Configurable Zip-Bag-Friendly Corner Funnel**: Seamlessly tangent corner funnel tapering to `spout_tip_width = 20 mm` outer (`~15.2 mm` inner channel) over `spout_length = 28 mm` — adjustable from narrow vials (`12 mm`) to wide bags/jars (`42 mm`).
- **45° Inner Floor-to-Wall Chamfer**: Smooth `2.0 mm` inner base chamfer (`inner_floor_chamfer`) prevents tiny parts from sticking in 90° corners.
- **Optional Alignment Ridges**: Toggle `enable_alignment_ridges = true` to add low trapezoidal sorting ridges on the tray floor (stopping well clear of the funnel throat).
- **Optional Support-Free Stackability**: Toggle `enable_stacking = true` to add a `45°`-flared recessed nesting base (`0.50 mm` per-side clearance) so multiple trays stack cleanly without supports (previewable with `part = "stacked_preview"`).

---

## Render Previews

| Isometric | Side Profile | Top Orthographic |
| :---: | :---: | :---: |
| ![Iso](previews/sorting-tray-corner-funnel_preview_iso.png) | ![Side](previews/sorting-tray-corner-funnel_preview_side.png) | ![Top](previews/sorting-tray-corner-funnel_preview_top.png) |

| Underside | Print Bed View | Cross-Section Debug |
| :---: | :---: | :---: |
| ![Bottom](previews/sorting-tray-corner-funnel_preview_bottom.png) | ![Print Bed](previews/sorting-tray-corner-funnel_preview_print_bed.png) | ![Debug](previews/sorting-tray-corner-funnel_preview_debug.png) |

---

## PrusaSlicer Empirical Print Metrics

Sliced headlessly from `sorting-tray-corner-funnel.stl` (`part = "print_bed"`):

| Metric | Value |
| :--- | :--- |
| **Manifold** | `yes` |
| **Parts** | `1` (single-piece print) |
| **Footprint (X × Y × Z)** | `147.45 × 147.45 × 18.00 mm` |
| **Min Z (`Z_min`)** | `0.000 mm` (100% flat bed contact) |
| **Support Material** | `0` (**100% support-free**) |
| **Filament Used** | `49.72 cm³` (`20.67 m`, ~`61.7 g` PLA) |
| **Estimated Print Time** | `4h 0m 6s` |

---

## Recommended 3D Print Settings

- **Material**: PLA, PLA+, or PETG
- **Nozzle**: `0.4 mm`
- **Layer Height**: `0.20 mm` (or `0.24 mm` for faster prints)
- **Perimeters / Walls**: `3` (`2.4 mm` walls print solid)
- **Infill**: `15%` Gyroid or Grid
- **Supports**: **None** (`0%`)
- **Brim**: Not required
