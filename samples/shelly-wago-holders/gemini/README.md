# Shelly & WAGO Standalone Holders Kit

Ready-to-print, low-profile support-free snap-in holders for common **Shelly smart relays** and **WAGO splicing connectors**, generated directly from the shared OpenSCAD reference libraries [`ai/shared/scad/lib/shelly.scad`](../../../ai/shared/scad/lib/shelly.scad) and [`ai/shared/scad/lib/wago.scad`](../../../ai/shared/scad/lib/wago.scad). Includes translucent **wiring bend-radius keep-out zones** (`*_keepout()` / `show_wiring_zones = true`) in preview mode so wire clearance is verified visually and programmatically.

---

## 📸 Render Previews

| Isometric (with Hardware Mockups) | Side Profile | Top Orthographic |
| :---: | :---: | :---: |
| ![Isometric View](previews/shelly-wago-holders_preview_iso.png) | ![Side View](previews/shelly-wago-holders_preview_side.png) | ![Top View](previews/shelly-wago-holders_preview_top.png) |

| Underside | Print Bed Layout (All 10 Holders, Z=0) |
| :---: | :---: |
| ![Bottom View](previews/shelly-wago-holders_preview_bottom.png) | ![Print Bed View](previews/shelly-wago-holders_preview_print_bed.png) |

---

## 📊 STL Metrology & Creality Ender-3 S1 Pro Metrics (Full 10-Part Kit)

Verified with `scad_cli.py inspect` and **PrusaSlicer 2.9.6** CLI (`ai/shared/slicer/ender3_s1_pro_pla.ini`, `0.20 mm` layers, `3` walls, `15%` gyroid infill, `1.24 g/cm³` PLA):

| Metric | Empirical Value |
| :--- | :--- |
| **DFM Printability Score** | **100 / 100** (`Watertight: YES`, `0` boundary/non-manifold edges) |
| **Parts & Clearance** | **10 disjoint shells** (`13.30 mm` minimum XY separation gap) |
| **Plate Footprint (X × Y × Z)** | **199.70 × 102.00 × 19.90 mm** (`Z_min = 0.000 mm`) |
| **Fits Ender-3 S1 Pro (`220×220×270`)** | **YES** (`5,888 mm²` / `28.9%` Z=0 bed contact) |
| **Overhangs (>45°)** | **0.0 mm²** (`max 45.0°` chamfered snap beads, 100% support-free) |
| **Estimated Print Time (Full Kit)** | **2h 22m 40s** |
| **Filament Consumption (PLA)** | **24.38 g** (`19.66 cm³`, `8.17 m`, est. cost `0.49` at `20/kg`) |

---

## 📁 Ready-to-Print Standalone STLs

Drop any individual holder straight into your slicer, or print the full 10-holder plate ([shelly-wago-holders.stl](shelly-wago-holders.stl)):

| Component | Hardware Envelope (W × D × H) | Standalone STL |
| :--- | :--- | :--- |
| **Shelly 1 Gen3** *(also Plus 1 / 1PM Gen3)* | `42.0 × 37.0 × 16.0 mm` | [shelly_1_gen3_holder.stl](stl/shelly_1_gen3_holder.stl) |
| **Shelly Plus 1 Mini / 1 Mini Gen3** | `35.0 × 29.0 × 16.0 mm` | [shelly_plus_1_mini_holder.stl](stl/shelly_plus_1_mini_holder.stl) |
| **WAGO 221-412** *(2-way lever, 4 mm²)* | `13.1 × 18.6 × 8.3 mm` | [wago_221_412_holder.stl](stl/wago_221_412_holder.stl) |
| **WAGO 221-413** *(3-way lever, 4 mm²)* | `18.7 × 18.6 × 8.3 mm` | [wago_221_413_holder.stl](stl/wago_221_413_holder.stl) |
| **WAGO 221-415** *(5-way lever, 4 mm²)* | `29.9 × 18.6 × 8.3 mm` | [wago_221_415_holder.stl](stl/wago_221_415_holder.stl) |
| **WAGO 221-2411** *(2-way inline lever)* | `8.1 × 35.5 × 8.9 mm` | [wago_221_2411_holder.stl](stl/wago_221_2411_holder.stl) |
| **WAGO 2273-202** *(2-way push-wire)* | `10.0 × 16.7 × 5.8 mm` | [wago_2273_202_holder.stl](stl/wago_2273_202_holder.stl) |
| **WAGO 2273-203** *(3-way push-wire)* | `14.0 × 16.7 × 5.8 mm` | [wago_2273_203_holder.stl](stl/wago_2273_203_holder.stl) |
| **WAGO 2273-204** *(4-way push-wire)* | `18.0 × 16.7 × 5.8 mm` | [wago_2273_204_holder.stl](stl/wago_2273_204_holder.stl) |
| **WAGO 2273-205** *(5-way push-wire)* | `22.0 × 16.7 × 5.8 mm` | [wago_2273_205_holder.stl](stl/wago_2273_205_holder.stl) |

### Project Files
- **Full Kit STL (All 10 Holders)**: [shelly-wago-holders.stl](shelly-wago-holders.stl)
- **Interactive 3D Viewer** *(open locally in browser)*: [shelly-wago-holders_view.html](previews/shelly-wago-holders_view.html)
- **Parametric OpenSCAD Source**: [shelly-wago-holders.scad](shelly-wago-holders.scad)
- **OpenSCAD Parameter Sets**: [shelly-wago-holders.json](shelly-wago-holders.json)
- **Audit Log**: [shelly-wago-holders_log.json](shelly-wago-holders_log.json)

---

## 🖨️ Recommended Print Settings
- **Material**: PETG or flame-retardant ABS/ASA recommended near mains wiring (PLA fine for dry low-temp test fits)
- **Layer Height**: `0.20 mm`
- **Perimeters / Walls**: `3` (gives solid, resilient snap walls)
- **Infill**: `15%` Gyroid
- **Supports**: **None** (`0%`; all snap beads use exact `45.0°` undersides)
