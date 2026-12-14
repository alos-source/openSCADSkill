# Fasteners & Magnets Fit-Test Kit

Ready-to-print workshop calibration kit for **metric hardware** (`M2.5`–`M6` DIN 912 socket screws, DIN 7991 90° countersinks, DIN 934 hex nut traps, and Ruthex/Voron heat-set brass inserts) and **neodymium disc & bar magnets** (`5×2`–`15×3 mm` discs + `20×10×3 mm` bar), generated directly from the shared OpenSCAD reference libraries [`ai/shared/scad/lib/fasteners.scad`](../../../ai/shared/scad/lib/fasteners.scad) and [`ai/shared/scad/lib/magnets.scad`](../../../ai/shared/scad/lib/magnets.scad).

---

## 📸 Render Previews

| Isometric (with Hardware Mockups) | Side Profile | Top Orthographic |
| :---: | :---: | :---: |
| ![Isometric View](previews/fasteners-magnets-fit-kit_preview_iso.png) | ![Side View](previews/fasteners-magnets-fit-kit_preview_side.png) | ![Top View](previews/fasteners-magnets-fit-kit_preview_top.png) |

| Underside | Print Bed Layout (All 3 Plates, Z=0) |
| :---: | :---: |
| ![Bottom View](previews/fasteners-magnets-fit-kit_preview_bottom.png) | ![Print Bed View](previews/fasteners-magnets-fit-kit_preview_print_bed.png) |

---

## 🧩 What's Included in the Kit

1. **Metric Fastener Gauge (`fastener_plate.stl`, `162.0 × 66.0 × 15.0 mm`)** — 5×4 matrix across `M2.5`, `M3`, `M4`, `M5`, and `M6`:
   - **SHCS**: Flush DIN 912 socket-head counterbores with full-pass clearance shafts.
   - **CSK**: Flush DIN 7991 90° countersinks with full-pass clearance shafts.
   - **NUT**: Flush DIN 934 hex nut traps (`+0.30 mm` clearance) with full-pass clearance shafts.
   - **INS**: Ruthex/Voron heat-set brass insert pockets (`15.0 mm` plate fits full `M6×12.7 mm` inserts flush with `1.8 mm` solid floor).
2. **Neodymium Disc & Bar Magnet Gauge (`magnet_bar.stl`, `122.45 × 36.0 × 6.0 mm`)** — Flush press-fit pockets (`+0.20 mm` default diametrical clearance) for `5×2`, `6×3`, `8×3`, `10×3`, `12×3`, and `15×3 mm` round disc magnets plus a `20×10×3 mm` bar magnet with dogbone corner reliefs. Every pocket has a `0.35 mm` 45° lead-in chamfer and a bottom push-out / glue-relief hole so test magnets pop right back out.
3. **4-Step Magnet Press-Fit Tolerance Strip (`magnet_tol_strip_6x3.stl` / `magnet_tol_strip_10x3.stl`)** — Calibrates your printer's exact glue-free press-fit vs drop-in clearance across `+0.05`, `+0.15`, `+0.25`, and `+0.35 mm` (customizable to any disc size via `cal_magnet`).

---

## 📊 STL Metrology & Creality Ender-3 S1 Pro Metrics (Full 3-Plate Kit)

Verified with `scad_cli.py inspect` and **PrusaSlicer 2.9.6** CLI (`ai/shared/slicer/ender3_s1_pro_pla.ini`, `0.20 mm` layers, `3` walls, `15%` gyroid infill, `1.24 g/cm³` PLA):

| Metric | Empirical Value |
| :--- | :--- |
| **DFM Printability Score** | **100 / 100** (`Watertight: YES`, `0` boundary/non-manifold edges) |
| **Parts & Clearance** | **3 disjoint plates** (`14.00 mm` minimum XY separation gap) |
| **Plate Footprint (X × Y × Z)** | **162.00 × 160.00 × 15.00 mm** (`Z_min = 0.000 mm`) |
| **Fits Ender-3 S1 Pro (`220×220×270`)** | **YES** (`17,571.2 mm²` / `67.8%` Z=0 bed contact) |
| **Overhangs (>45°)** | **0.0 mm²** (`max 0.0°` — 100% support-free) |
| **Estimated Print Time (Full Kit)** | **8h 04m 26s** |
| **Filament Consumption (PLA)** | **87.92 g** (`70.90 cm³`, `29.48 m`, est. cost `1.76` at `20/kg`) |

---

## 📁 Ready-to-Print Standalone STLs

Print the entire 3-plate kit ([fasteners-magnets-fit-kit.stl](fasteners-magnets-fit-kit.stl)) or grab an individual gauge:

| Plate | Coverage | Standalone STL |
| :--- | :--- | :--- |
| **Metric Fastener Gauge** | `M2.5`–`M6` SHCS, CSK, DIN 934 Hex Nut Traps & Heat-Set Inserts | [fastener_plate.stl](stl/fastener_plate.stl) |
| **Disc & Bar Magnet Gauge** | `5×2`, `6×3`, `8×3`, `10×3`, `12×3`, `15×3` discs + `20×10×3` bar | [magnet_bar.stl](stl/magnet_bar.stl) |
| **6×3 mm Magnet Tolerance Strip** | `6×3 mm` across `+0.05 / +0.15 / +0.25 / +0.35 mm` | [magnet_tol_strip_6x3.stl](stl/magnet_tol_strip_6x3.stl) |
| **10×3 mm Magnet Tolerance Strip** | `10×3 mm` across `+0.05 / +0.15 / +0.25 / +0.35 mm` | [magnet_tol_strip_10x3.stl](stl/magnet_tol_strip_10x3.stl) |

### Project Files
- **Full Kit STL (All 3 Plates)**: [fasteners-magnets-fit-kit.stl](fasteners-magnets-fit-kit.stl)
- **Interactive 3D Viewer** *(open locally in browser)*: [fasteners-magnets-fit-kit_view.html](previews/fasteners-magnets-fit-kit_view.html)
- **Parametric OpenSCAD Source**: [fasteners-magnets-fit-kit.scad](fasteners-magnets-fit-kit.scad)
- **OpenSCAD Parameter Sets**: [fasteners-magnets-fit-kit.json](fasteners-magnets-fit-kit.json)
- **Audit Log**: [fasteners-magnets-fit-kit_log.json](fasteners-magnets-fit-kit_log.json)

---

## 🖨️ Recommended Print Settings
- **Material**: PLA or PETG (print with your project's target filament so measured tolerances transfer directly)
- **Layer Height**: `0.20 mm`
- **Perimeters / Walls**: `3`–`4` (extra wall meat around heat-set brass inserts prevents pull-out)
- **Infill**: `15%`–`20%` Gyroid
- **Supports**: **None** (`0%`; `max 0.0°` overhangs)
