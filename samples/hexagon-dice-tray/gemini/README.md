# Parametric Hexagon Dice Tray

A 3D-printable, monolithic regular hexagonal dice tray designed in OpenSCAD. Engineered with exact apothem-plane profile geometry so all six walls flare outward at **105°** from the rolling floor, with a smooth **5 mm floor-to-wall fillet**, a **1.5 mm top rim chamfer**, and a **3.0 mm recessed floor pocket** over a sturdy **2.0 mm solid plastic base** so standard single-wall corrugated cardboard sits completely flush with the fillet seam (toggleable in Customizer for a smooth bare floor).

---

## 📸 Model Previews

````carousel
![Isometric View](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model_preview_iso.png)
<!-- slide -->
![Side View](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model_preview_side.png)
<!-- slide -->
![Top View](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model_preview_top.png)
<!-- slide -->
![Bottom View](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model_preview_bottom.png)
<!-- slide -->
![Print Bed View](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model_preview_print_bed.png)
<!-- slide -->
![Debug Cutaway](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model_preview_debug.png)
````

---

## 📊 Empirical PrusaSlicer Metrics (Creality Ender-3 S1 Pro · PLA)

Sliced using **PrusaSlicer 2.9.6** CLI with `ai/shared/slicer/ender3_s1_pro_pla.ini` (`0.20 mm` layer height, `3` perimeters, `15%` gyroid infill, `1.24 g/cm³` PLA, `220 × 220 × 270 mm` bed):

| Metric | `Ender3_S1_Pro_185mm` (Fits 220×220 Bed) | `Standard_210mm` (256×256+ Bed) |
| :--- | :--- | :--- |
| **Geometry Status** | 100% Manifold (`432` facets, `1` part) | 100% Manifold (`432` facets, `1` part) |
| **Outer Dimensions (X × Y × Z)** | **213.62 × 185.00 × 30.00 mm** | **242.49 × 210.00 × 30.00 mm** |
| **Fits Ender-3 S1 Pro (220×220)** | **YES** (`168.85 mm` F2F bed contact) | NO (exceeds 220 mm X-axis) |
| **Cardboard Floor Pocket (3.0 mm deep)** | **155.42 mm F2F** (`89.73 mm` side) | **180.42 mm F2F** (`104.16 mm` side) |
| **Estimated Print Time** | **9h 12m 46s** | **11h 14m 4s** *(virtual bed)* |
| **Filament Consumption (PLA)** | **117.28 g** (`94.58 cm³`, `39.32 m`) | **143.65 g** (`115.85 cm³`, `48.16 m`) |
| **Estimated Filament Cost (20/kg)** | **2.35** | **2.87** |
| **Support Requirements** | **0.00 mm³ (100% Support-Free)** | **0.00 mm³ (100% Support-Free)** |

---

## 🎛️ OpenSCAD Parameter Sets (`model.json`)

Load `model.scad` in OpenSCAD (with `model.json` in the same folder) and pick a preset in the Customizer dropdown:

| Preset Name | Outer F2F × Height | Point-to-Point X | Cardboard Cut (F2F / Side) | Target Printer Bed |
| :--- | :--- | :--- | :--- | :--- |
| `Ender3_S1_Pro_185mm` | `185 × 30 mm` | `213.6 mm` | `154.6 mm` / `89.3 mm` | **220 × 220 mm** (Ender-3 S1 Pro, etc.) |
| `Version180mm` | `180 × 25 mm` | `207.8 mm` | `150.9 mm` / `87.1 mm` | **220 × 220 mm** (lower-profile alternative) |
| `Standard_210mm` | `210 × 30 mm` | `242.5 mm` | `179.6 mm` / `103.7 mm` | **256 × 256 mm** (or 250×210 without skirt) |

---

## ⚙️ Key Parameters (`model.scad`)

All parameters are customizable via the OpenSCAD Customizer:

| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `outer_flat_to_flat` | `210.0 mm` | Maximum outer flat-to-flat width |
| `total_height` | `30.0 mm` | Overall tray height from `Z = 0` to top rim |
| `wall_thick` | `4.5 mm` | Exact perpendicular thickness of the six walls |
| `base_thick` | `3.5 mm` | Bare floor thickness (when `include_lining_recess = false`) |
| `wall_angle_from_floor` | `105.0°` | Interior angle from rolling floor (`15°` outward flare) |
| `floor_fillet_r` | `5.0 mm` | Tangent circular fillet radius along the floor-to-wall seam |
| `include_lining_recess` | `true` | Toggle recessed floor pocket vs. completely smooth bare floor |
| `lining_recess_depth` | `3.0 mm` | Recessed floor pocket depth (standard B-flute corrugated cardboard) |
| `min_solid_base` | `2.0 mm` | Minimum solid plastic thickness preserved underneath the recess |
| `rim_chamfer` | `1.5 mm` | 45° chamfer along inner and outer top rim edges (`1.66 mm` flat crown) |
| `bottom_chamfer` | `0.6 mm` | 45° elephant-foot relief chamfer along base edge |

---

## 🖨️ Recommended 3D Print Settings & Cardboard Cutout Guide

- **Material**: PLA, PLA+, or PETG
- **Layer Height**: 0.20 mm (0.16 mm for extra-smooth 5 mm fillet curvature)
- **Perimeters / Walls**: 3–4 (yields near-solid 4.5 mm walls with crisp top chamfer)
- **Infill**: 15%–20% (Gyroid or Grid)
- **Supports**: **NONE required** (exterior flare is only 15° from vertical)
- **Bed Size Note**: Outer footprint is `242.5 × 210.0 mm` (fits a `250 × 210 mm` Prusa bed with skirt disabled, or any `256 × 256 mm`+ build plate with skirt enabled)
- **Cardboard Floor Insert**:
  - Exact pocket dimensions: **180.4 mm flat-to-flat** (**104.2 mm side length**), **3.0 mm deep** (flush with the `5.0 mm` fillet at `Z = 5.0 mm`).
  - Recommended cut size for easy drop-in fit (~`0.8 mm` clearance): **179.6 mm flat-to-flat** (**103.7 mm side length**).

---

## 📁 Generated Files

- **Printable STL (Ender-3 S1 Pro 185 mm)**: [model_ender3_s1_pro.stl](model_ender3_s1_pro.stl)
- **Parameter Sets**: [model.json](model.json)
- **Platform Listing**: [hexagon-dice-tray_listing.md](hexagon-dice-tray_listing.md)
- **Source Code**: [model.scad](model.scad)
- **Printable STL (Standard 210 mm)**: [model.stl](model.stl)
- **Sliced G-code**: [model.gcode](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model.gcode)
- **Specification**: [requirements.md](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/requirements.md)
- **Validation Checklist**: [model_validation.txt](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model_validation.txt)
- **Audit Log**: [model_log.json](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model_log.json)
