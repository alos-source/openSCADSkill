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

## 📊 Empirical PrusaSlicer Metrics

Sliced using **PrusaSlicer 2.9.6** CLI (`0.20 mm` layer height, `3` perimeters, `15%` infill, `256 × 256 mm` bed):

| Metric | Empirical Value |
| :--- | :--- |
| **Geometry Status** | 100% Manifold (`manifold = yes`, `432` facets, `1` part) |
| **Outer Dimensions (X × Y × Z)** | **242.49 mm × 210.00 mm × 30.00 mm** (`210.00 mm` exact flat-to-flat) |
| **Base Bed Contact (Flat-to-Flat)** | **193.85 mm** (`Z_min = 0.000 mm`) |
| **Cardboard Floor Pocket** | **180.42 mm F2F × 3.00 mm deep** (`2.00 mm` solid plastic base underneath) |
| **Estimated Print Time** | **11h 17m 12s** *(generic CLI default speed profile)* |
| **Filament Consumption** | **109.38 cm³** (`45.48 m`, ~`136 g` PLA) |
| **Support Requirements** | **0.00 mm³ (`support_material = 0`, 100% support-free)** |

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

- **Source Code**: [model.scad](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model.scad)
- **Printable STL**: [model.stl](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model.stl)
- **Sliced G-code**: [model.gcode](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model.gcode)
- **Specification**: [requirements.md](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/requirements.md)
- **Validation Checklist**: [model_validation.txt](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model_validation.txt)
- **Audit Log**: [model_log.json](file:///c:/Users/alexa/SynologyDrive/Dokumente/Projekte/Skripte/openScadSkill/GithubRepo/models/hexagon-dice-tray/gemini/model_log.json)
