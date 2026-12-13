# Parametric Hexagon Dice Tray (Support-Free, Flared Walls & Cardboard/Felt Floor Pocket)

## Short Summary
A sleek, 100% support-free regular hexagonal dice tray with 105° outward-flared walls, a smooth 5 mm floor-to-wall fillet so dice never get stuck in corners, a chamfered top rim, and a recessed 3.0 mm floor pocket sized for standard corrugated cardboard (or easily customized in OpenSCAD for felt, leather, neoprene, or a bare flat floor).

## Suggested Category & Tags
- **Category**: Toys & Games → Board Games / Tabletop RPG Accessories
- **Tags**: `dice tray`, `hexagon`, `parametric`, `openscad`, `tabletop`, `dnd`, `rpg`, `board games`, `support-free`, `dice rolling`, `gaming accessories`, `customizable`

---

## Description

Roll with confidence and keep every D20 on the table! This **regular hexagonal dice tray** is engineered from the ground up for clean, support-free FDM 3D printing and great table presence.

### Key Features
- **Generous Rolling Area**: 210 mm outer flat-to-flat width (242.5 mm point-to-point) and 30 mm overall height—plenty of room for full polyhedral RPG sets or handfuls of D6s.
- **105° Flared Walls**: All six 4.5 mm-thick walls angle outward 15° from vertical for effortless dice visibility from around the table, natural bounce room, and zero supports needed.
- **5 mm Anti-Catch Floor Fillet**: A smooth circular 5 mm fillet runs continuously around the floor-to-wall seam so dice roll cleanly onto the flat surface instead of cocking against sharp corners.
- **Recessed Cardboard / Liner Floor Pocket**: Built-in **3.0 mm deep recessed pocket** (`180.4 mm` flat-to-flat) over a sturdy **2.0 mm solid base** lets you drop in standard single-wall corrugated cardboard for a quiet, cushioned rolling surface that sits completely flush with the 5 mm fillet. Prefer felt, neoprene, leather, or bare plastic? Adjust a single parameter in OpenSCAD!
- **Finished Edges**: Symmetric **1.5 mm 45° chamfers** along the inner and outer top rim create a comfortable, refined edge, while a subtle **0.6 mm 45° bottom chamfer** prevents elephant-foot flare on the first layer.

---

## Dimensions & Included Presets (`model.json`)
| Dimension | `Ender3_S1_Pro_185mm` (220×220 Beds) | `Standard_210mm` (256×256+ Beds) |
| :--- | :--- | :--- |
| Outer Flat-to-Flat Width | 185.0 mm | 210.0 mm |
| Outer Point-to-Point Width | 213.6 mm | 242.5 mm |
| Overall Height | 30.0 mm | 30.0 mm |
| Wall Thickness (Perpendicular) | 4.5 mm | 4.5 mm |
| Wall Angle from Floor | 105° (15° outward flare) | 105° (15° outward flare) |
| Floor-to-Wall Fillet Radius | 5.0 mm | 5.0 mm |
| Top Rim Chamfer | 1.5 mm (45°, inner & outer) | 1.5 mm (45°, inner & outer) |
| Recessed Floor Pocket (3.0 mm deep) | 155.4 mm F2F (`89.7 mm` side) | 180.4 mm F2F (`104.2 mm` side) |

*(Also includes a lower-profile `Version180mm` preset at `180 mm` F2F × `25 mm` height for compact prints.)*

---

## Customization (OpenSCAD / Parametric Model Maker)
The included `.scad` file is fully parametric and works directly in **OpenSCAD Customizer**, **MakerWorld Parametric Model Maker**, or **Thingiverse Customizer**:

- `outer_flat_to_flat` *(default `210.0 mm`)* — Scale the tray smaller for travel or compact beds (e.g., `160–180 mm` fits 180×180 mm beds like Prusa MINI / Bambu A1 mini).
- `total_height` *(default `30.0 mm`)* — Increase for deeper bounce walls.
- `include_lining_recess` *(default `true`)* — Toggle off (`false`) for a completely smooth, flat bare plastic rolling floor (`3.5 mm` thick).
- `lining_recess_depth` *(default `3.0 mm`)* — Match your exact liner material (`0.4–1.0 mm` for thin felt/leather, `2.0 mm` for chipboard/neoprene, `3.0 mm` for single-wall corrugated cardboard).
- `min_solid_base` *(default `2.0 mm`)* — Guarantees sturdy solid plastic beneath any recess depth.
- `wall_angle_from_floor` *(default `105°`)*, `floor_fillet_r` *(default `5.0 mm`)*, `rim_chamfer` *(default `1.5 mm`)*.

*(Tip: OpenSCAD prints the exact calculated liner flat-to-flat width and side length in the console whenever you change parameters.)*

---

## Recommended Print Settings
- **Supports**: **None** (100% support-free; maximum exterior overhang is 15° from vertical)
- **Orientation**: Print flat on the hexagonal base (`Z = 0`, ready as exported)
- **Material**: PLA, PLA+, Matte PLA, or PETG
- **Layer Height**: `0.20 mm` (or `0.16 mm` for an even smoother 5 mm fillet transition)
- **Walls / Perimeters**: `3–4`
- **Infill**: `15%–20%` (Gyroid or Grid)
- **Estimated Filament & Print Time (Creality Ender-3 S1 Pro, 0.20 mm PLA, 3 walls, 15% gyroid)**:
  - **`Ender3_S1_Pro_185mm` (`213.6 × 185 mm`)**: ~**`117 g`** (`94.6 cm³`) · ~**`9h 13m`** · Fits natively on `220 × 220 mm` beds!
  - **`Standard_210mm` (`242.5 × 210 mm`)**: ~**`144 g`** (`115.9 cm³`) · ~**`11h 14m`** · Requires `256 × 256 mm`+ beds (or `250 × 210 mm` without skirt).
- **Build Plate Note**: Use the `Ender3_S1_Pro_185mm` (or `Version180mm`) preset in `model.json` for standard `220 × 220 mm` printers, or reduce `outer_flat_to_flat` to `155 mm` for `180 × 180 mm` mini beds.

---

## Adding the Cardboard / Felt Floor Insert
1. Cut a regular hexagon from **3.0 mm single-wall corrugated cardboard** (or optionally glue felt/craft foam onto thinner cardboard to total ~3.0 mm) with ~`0.8 mm` drop-in clearance:
   - **`Ender3_S1_Pro_185mm` preset**: **154.6 mm flat-to-flat** (**89.3 mm side length**) *(exact pocket: 155.4 mm F2F / 89.7 mm side)*.
   - **`Standard_210mm` preset**: **179.6 mm flat-to-flat** (**103.7 mm side length**) *(exact pocket: 180.4 mm F2F / 104.2 mm side)*.
2. Test-fit dry into the recessed pocket—the top surface will sit flush with the start of the 5 mm fillet.
3. Optional: secure with a few strips of double-sided tape or PVA craft glue (or leave removable so you can swap liners anytime).

---

## License Suggestion
MIT or CC BY-SA 4.0 (parametric `.scad` source included for remixes and custom sizing).
