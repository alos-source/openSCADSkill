# Mechanics Bearing & Washer Fit-Test Kit

Ready-to-print calibration and fit-test kit for common **ISO deep-groove ball bearings** (`693ZZ`, `623ZZ`, `685ZZ`, `624ZZ`, `687ZZ`, `625ZZ`, `627ZZ`, `608ZZ`) and **DIN 125 metric washers** (`M3`–`M8`), generated directly from the shared OpenSCAD reference library [`ai/shared/scad/lib/mechanics.scad`](../../../ai/shared/scad/lib/mechanics.scad).

---

## 📸 Render Previews

| Isometric (with Hardware Mockups) | Side Profile | Top Orthographic |
| :---: | :---: | :---: |
| ![Isometric View](previews/mechanics-bearing-fit-kit_preview_iso.png) | ![Side View](previews/mechanics-bearing-fit-kit_preview_side.png) | ![Top View](previews/mechanics-bearing-fit-kit_preview_top.png) |

| Underside | Print Bed Layout (All 3 Plates, Z=0) |
| :---: | :---: |
| ![Bottom View](previews/mechanics-bearing-fit-kit_preview_bottom.png) | ![Print Bed View](previews/mechanics-bearing-fit-kit_preview_print_bed.png) |

---

## 🧩 What's Included in the Kit

1. **Multi-Bearing Press-Fit Test Bar (`bearing_bar.stl`, `163.6 × 36.0 × 9.0 mm`)** — Flush press-fit pockets (`+0.20 mm` default diametrical clearance) for all 8 ISO bearings (`693ZZ`, `623ZZ`, `685ZZ`, `624ZZ`, `687ZZ`, `625ZZ`, `627ZZ`, `608ZZ`), each with an outer-race shoulder, `0.4 mm` 45° lead-in chamfer, and stepped inner-race through-bore so bearings spin freely and pop out from underneath.
2. **4-Step Press-Fit Tolerance Strip (`tolerance_strip_627zz.stl` / `tolerance_strip_608zz.stl`, `142.0 × 36.0 × 9.0 mm`)** — Dial in your printer's exact press-fit tolerance across `+0.10`, `+0.20`, `+0.30`, and `+0.40 mm` diametrical clearances (customizable to any of the 8 bearings via `cal_bearing`).
3. **DIN 125 Washer & Bearing Axle Post Plate (`washer_plate.stl`, `142.0 × 58.0 × 12.7 mm`)** — Front row with flush `M3`, `M4`, `M5`, `M6`, and `M8` DIN 125 washer counterbores + full-pass bolt holes; back row with printable vertical axle posts (`623ZZ`, `624ZZ`, `685ZZ`, `687ZZ`, `608ZZ`) featuring integrated `1.2 mm` inner-race spacer collars so outer races clear the plate and spin freely.

---

## 📊 STL Metrology & Creality Ender-3 S1 Pro Metrics (Full 3-Plate Kit)

Verified with `scad_cli.py inspect` and **PrusaSlicer 2.9.6** CLI (`ai/shared/slicer/ender3_s1_pro_pla.ini`, `0.20 mm` layers, `3` walls, `15%` gyroid infill, `1.24 g/cm³` PLA):

| Metric | Empirical Value |
| :--- | :--- |
| **DFM Printability Score** | **100 / 100** (`Watertight: YES`, `0` boundary/non-manifold edges) |
| **Parts & Clearance** | **3 disjoint plates** (`14.00 mm` minimum XY separation gap) |
| **Plate Footprint (X × Y × Z)** | **163.60 × 158.00 × 12.70 mm** (`Z_min = 0.000 mm`) |
| **Fits Ender-3 S1 Pro (`220×220×270`)** | **YES** (`17,046.7 mm²` / `65.9%` Z=0 bed contact) |
| **Overhangs (>45°)** | **0.0 mm²** (`max 0.0°` — 100% support-free) |
| **Estimated Print Time (Full Kit)** | **6h 11m 31s** |
| **Filament Consumption (PLA)** | **68.27 g** (`55.06 cm³`, `22.89 m`, est. cost `1.37` at `20/kg`) |

---

## 📁 Ready-to-Print Standalone STLs

Print the entire 3-plate kit ([mechanics-bearing-fit-kit.stl](mechanics-bearing-fit-kit.stl)) or grab an individual calibration gauge:

| Plate | Coverage | Standalone STL |
| :--- | :--- | :--- |
| **Multi-Bearing Test Bar** | `693ZZ`, `623ZZ`, `685ZZ`, `624ZZ`, `687ZZ`, `625ZZ`, `627ZZ`, `608ZZ` | [bearing_bar.stl](stl/bearing_bar.stl) |
| **627ZZ Tolerance Strip** | `7×22×7 mm` across `+0.10 / +0.20 / +0.30 / +0.40 mm` | [tolerance_strip_627zz.stl](stl/tolerance_strip_627zz.stl) |
| **608ZZ Tolerance Strip** | `8×22×7 mm` across `+0.10 / +0.20 / +0.30 / +0.40 mm` | [tolerance_strip_608zz.stl](stl/tolerance_strip_608zz.stl) |
| **Washer & Axle Post Plate** | DIN 125 `M3`–`M8` counterbores + `623/624/685/687/608ZZ` axle posts | [washer_plate.stl](stl/washer_plate.stl) |

### Project Files
- **Full Kit STL (All 3 Plates)**: [mechanics-bearing-fit-kit.stl](mechanics-bearing-fit-kit.stl)
- **Interactive 3D Viewer** *(open locally in browser)*: [mechanics-bearing-fit-kit_view.html](previews/mechanics-bearing-fit-kit_view.html)
- **Parametric OpenSCAD Source**: [mechanics-bearing-fit-kit.scad](mechanics-bearing-fit-kit.scad)
- **OpenSCAD Parameter Sets**: [mechanics-bearing-fit-kit.json](mechanics-bearing-fit-kit.json)
- **Audit Log**: [mechanics-bearing-fit-kit_log.json](mechanics-bearing-fit-kit_log.json)

---

## 🖨️ Recommended Print Settings
- **Material**: PLA or PETG (print with your project's target filament so measured tolerances transfer directly)
- **Layer Height**: `0.20 mm`
- **Perimeters / Walls**: `3` (clean circular pocket walls and sturdy axle posts)
- **Infill**: `15%` Gyroid
- **Supports**: **None** (`0%`; `max 0.0°` overhangs)
- **Seam / XY Compensation**: Keep `XY Size Compensation = 0` during calibration; record which tolerance slot (`+0.10`–`+0.40 mm`) gives your preferred thumb press-fit and pass that value as `clearance=` to `bearing_pocket()` / `bearing_housing()`.
