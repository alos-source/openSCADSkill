# OpenSCAD Hardware & Standard Dimensions Library

Use these reference values as a basis for OpenSCAD designs, enclosure cutouts, and mechanical components.

---

## 1. 3D Printing Tolerances & Fits

These values are intended as a starting point for FDM printers. Adjust them based on material, printer, and calibration.

| Fit type | Diameter/size allowance | Use case |
| :--- | :--- | :--- |
| **Press fit (Tight Fit)** | `+ 0.15 mm` to `+ 0.20 mm` | Interlocking parts, tightly fitted components |
| **Sliding fit (Medium Fit)** | `+ 0.30 mm` to `+ 0.40 mm` | Moving parts, sliders, guides |
| **Clearance fit (Loose Fit)** | `+ 0.50 mm` to `+ 0.60 mm` | Holes, cable passages, loose fits |

---

## 2. Standard Metric Screws, Nuts & Heat-Set Inserts (`ai/shared/scad/lib/fasteners.scad`)

Verified DIN/ISO metric fastener lookup table (`fastener_dims(size)`) for `M2`, `M2.5`, `M3`, `M4`, `M5`, `M6`, `M8` (mm):

| Size | Clearance / Tap Ø | DIN 912 SHCS Head (Ø × H) | DIN 7991 90° CSK Ø | DIN 934 Hex Nut (AF × H) | Heat-Set Insert (Hole Ø × Depth) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **M2** | `2.3 / 1.7` | `3.8 × 2.0` | `4.2` | `4.0 × 1.6` | `3.2 × 3.5` |
| **M2.5** | `2.8 / 2.2` | `4.5 × 2.5` | `5.0` | `5.0 × 2.0` | `4.0 × 4.5` |
| **M3** | `3.3 / 2.7` | `5.5 × 3.0` | `6.2` | `5.5 × 2.4` | `4.2 × 5.5` |
| **M4** | `4.3 / 3.6` | `7.0 × 4.0` | `8.2` | `7.0 × 3.2` | `5.6 × 8.5` |
| **M5** | `5.4 / 4.5` | `8.5 × 5.0` | `10.2` | `8.0 × 4.0` | `6.4 × 10.0` |
| **M6** | `6.4 / 5.5` | `10.0 × 6.0` | `12.2` | `10.0 × 5.0` | `8.0 × 13.2` |
| **M8** | `8.5 / 7.4` | `13.0 × 8.0` | `16.2` | `13.0 × 6.5` | `9.6 × 13.2` |

- **Modules**: `screw_hole(size, depth, head="none"|"socket"|"countersink", fit="clearance"|"tap")`, `teardrop_hole(d, length, axis="Y")`, `hex_nut_trap(size, clearance=0.30, side_slot=false)`, `heatset_insert_hole(size)`, `heatset_insert_boss(size)`, `keyhole_slot(screw_d, head_d, ...)`, `screw_mockup()`, `hex_nut_mockup()`, `heatset_insert_mockup()` *(plus legacy `pcb_standoff()`, `heatset_boss()`, `screw_hole_m3()`)*.

### Neodymium Magnets (`ai/shared/scad/lib/magnets.scad`)
- **Standard Disc Magnets** (`magnet_disc_dims(type)`): `"5x2"`, `"6x2"`, `"6x3"`, `"8x2"`, `"8x3"`, `"10x2"`, `"10x3"`, `"12x3"`, `"15x3"`, `"20x3"` *(or pass custom `d=..., h=...`)*.
- **Standard Bar Magnets** (`magnet_bar_dims(type)`): `"10x5x2"`, `"20x5x2"`, `"20x10x2"`, `"20x10x3"`, `"30x10x3"`.
- **Modules**: `magnet_disc_mockup()`, `magnet_disc_pocket(clearance=0.20, lead_in=0.35, push_hole_d=0, captive=false)` *(set `captive=true` for pause-at-layer sealed pockets)*, `magnet_disc_boss()`, `magnet_bar_mockup()`, `magnet_bar_pocket(corner_relief_r=0.45)` *(includes dogbone corner relief so square bars never bind)*.

---

## 3. Electronics & Single-Board Computers (SBC)

### Raspberry Pi 4 Model B
```openscad
// Raspberry Pi 4 B mounting holes
rpi4_hole_pitch_x  = 58.0;
rpi4_hole_pitch_y  = 49.0;
rpi4_hole_radius   = (2.7 + 0.3) / 2; // M2.5 screws
rpi4_board_x       = 85.0;
rpi4_board_y       = 56.0;
rpi4_corner_radius = 3.0;
```

### ESP32 WROOM-32 DevKit v1 (30 pins)
```openscad
esp32_board_x      = 51.5;
esp32_board_y      = 28.5;
esp32_hole_pitch_x = 45.0;
esp32_hole_pitch_y = 23.0;
esp32_hole_radius  = (2.0 + 0.2) / 2;
```

---

## 4. Stepper Motors & Mechanics

### NEMA 17 Stepper Motor
```openscad
nema17_width               = 42.3;
nema17_hole_pitch          = 31.0;           // square hole spacing
nema17_hole_radius         = (3.0 + 0.3) / 2; // M3
nema17_center_pilot_radius = 11.0;           // pilot diameter 22 mm
nema17_shaft_radius        = 2.5;            // 5 mm shaft
```

### Ball Bearings & Washers (`ai/shared/scad/lib/mechanics.scad`)

Verified **ISO 15 / DIN 625** deep-groove ball bearings (`[ID, OD, Width]` mm, centered on `X=0, Y=0`, resting flat on `Z=0`):

| Bearing | ID × OD × Width | Shoulder Bore (`bearing_shoulder_bore_d`) | Inner Collar (`bearing_inner_collar_d`) |
| :--- | :--- | :--- | :--- |
| **693ZZ** | `3 × 8 × 4 mm` | `6.2 mm` | `4.6 mm` |
| **623ZZ** | `3 × 10 × 4 mm` | `7.5 mm` | `5.2 mm` |
| **685ZZ** | `5 × 11 × 5 mm` | `8.8 mm` | `6.9 mm` |
| **624ZZ** | `4 × 13 × 5 mm` | `9.8 mm` | `6.9 mm` |
| **687ZZ** | `7 × 14 × 5 mm` | `11.5 mm` | `9.2 mm` |
| **625ZZ** | `5 × 16 × 5 mm` | `12.4 mm` | `8.5 mm` |
| **627ZZ** | `7 × 22 × 7 mm` | `18.4 mm` | `10.2 mm` |
| **608ZZ** | `8 × 22 × 7 mm` | `18.4 mm` | `11.2 mm` |

- **Bearing Modules**: `bearing_dims(type)`, `bearing_id/od/width(type)`, `bearing_mockup(type)`, `bearing_pocket(type, clearance=0.20, lead_in=0.4, through_bore=true)`, `bearing_housing(type, wall=3.0, shoulder_h=1.6)`, `bearing_axle_post(type, base_collar_h=1.0, shaft_clearance=0.15, center_screw_d=0)`.
- **Washer Standards (`washer_dims(size, standard)`)**:
  - **DIN 125 / ISO 7089**: `M2` (`2.2×5×0.3`), `M2.5` (`2.7×6×0.5`), `M3` (`3.2×7×0.5`), `M4` (`4.3×9×0.8`), `M5` (`5.3×10×1.0`), `M6` (`6.4×12×1.6`), `M8` (`8.4×16×1.6`).
  - **DIN 9021 (Fender)**: `M3` (`3.2×9×0.8`), `M4` (`4.3×12×1.0`), `M5` (`5.3×15×1.2`), `M6` (`6.4×18×1.6`), `M8` (`8.4×24×2.0`).
- **Washer Modules**: `washer_mockup(size, standard)`, `washer_recess(size, standard, clearance=0.4, through_hole=false, annular=false)` *(use `annular=true` around central shafts)*, `printable_washer(size, standard, thickness_override=0)`.

---

## 5. Standard Connectors & Cutouts

```openscad
// USB-C cutout
usbc_cutout_width  = 12.5;
usbc_cutout_height = 6.5;

// Wall thickness guidelines for FDM
wall_thickness_light = 1.6;  // 4 walls with 0.4 mm nozzle
wall_thickness_std   = 2.4;  // 6 walls (standard)
wall_thickness_heavy = 3.2;  // high stress
```

---

## 6. Smart-Home Relays (Shelly) & WAGO Connectors

Verified official datasheet envelopes (Width × Depth × Height, wire entry on `-Y`, flat on `Z = 0`):

### Shelly Smart Relays (`ai/shared/scad/lib/shelly.scad`)
| Model | Dimensions (W × D × H) | Modules |
| :--- | :--- | :--- |
| **Shelly 1 Gen3** *(also Plus 1 / 1PM Gen3)* | `42.0 × 37.0 × 16.0 mm` *(11.5 mm 45° rear chamfers, 6 terminals)* | `shelly_1_gen3_mockup(show_wiring_zone)`, `shelly_1_gen3_cutout()`, `shelly_1_gen3_keepout()`, `shelly_1_gen3_holder(grip_h=11.0)` |
| **Shelly Plus 1 Mini** *(also 1 Mini Gen3)* | `35.0 × 29.0 × 16.0 mm` *(8.5 mm 45° rear chamfers, 5 terminals)* | `shelly_plus_1_mini_mockup(show_wiring_zone)`, `shelly_plus_1_mini_cutout()`, `shelly_plus_1_mini_keepout()`, `shelly_plus_1_mini_holder(grip_h=11.0)` |

### WAGO Splicing Connectors (`ai/shared/scad/lib/wago.scad`)
| Series & Part Numbers | Dimensions (W × D × H) | Modules |
| :--- | :--- | :--- |
| **WAGO 221-412 / 413 / 415** *(4 mm² lever, 2/3/5-way)* | `13.1 / 18.7 / 29.9 × 18.6 × 8.3 mm` | `wago_221_mockup(ways, levers_open, show_wiring_zone)`, `wago_221_cutout()`, `wago_221_keepout()`, `wago_221_holder()` |
| **WAGO 221-2411** *(2-way inline lever)* | `8.1 × 35.5 × 8.9 mm` | `wago_221_2411_mockup(levers_open, show_wiring_zone)`, `wago_221_2411_cutout()`, `wago_221_2411_keepout()`, `wago_221_2411_holder()` |
| **WAGO 2273-202 / 203 / 204 / 205** *(push-wire, 2–5-way)* | `10.0 / 14.0 / 18.0 / 22.0 × 16.7 × 5.8 mm` | `wago_2273_mockup(ways, show_wiring_zone)`, `wago_2273_cutout()`, `wago_2273_keepout()`, `wago_2273_holder()` |

> **Wiring Keep-Out Rule**: Use `*_keepout()` (or `show_wiring_zone=true` on mockups) to reserve `14–18 mm` of clear wire bend-radius depth in front of terminals (both ends on `221-2411`) and optional lever-swing clearance above WAGO 221 levers. Verify `intersection() { my_housing(); shelly_1_gen3_keepout(); }` is empty during design!

---

## 7. Shared OpenSCAD 3D Library & Housing Workflow

The SCAD libraries under `ai/shared/scad/lib/` are automatically injected into `OPENSCADPATH` by `scad_cli.py`, so models can include them directly (e.g. `use <shelly.scad>`):

- `boards.scad` (RPi 4, WEMOS D1 Mini, ESP32)
- `connectors.scad` (USB-C, Micro-USB, HDMI, RJ45)
- `fasteners.scad` (M2–M8 screws, DIN 912/7991 heads, DIN 934 hex nut traps, heat-set inserts, teardrops, keyholes & PCB standoffs)
- `magnets.scad` (neodymium disc `5×2`–`20×3` & bar `10×5×2`–`30×10×3` press-fit/captive pockets, bosses & mockups)
- `mechanics.scad` (ISO ball bearings `693ZZ`–`608ZZ` & DIN 125 / DIN 9021 washers: mockups, press-fit pockets, housings, axle posts & recesses)
- `shelly.scad` (Shelly 1 Gen3, Shelly Plus 1 Mini / 1 Mini Gen3 mockups, cutouts & holders)
- `wago.scad` (WAGO 221-41x, 221-2411 inline, 2273-20x mockups, cutouts & holders)

### Example: Bearing Housing & Flush Washer Recess
```openscad
use <mechanics.scad>

// Standalone 627ZZ boss + printable axle post with inner-race spacer collar
bearing_housing("627ZZ", wall=3.0, shoulder_h=2.0, clearance=0.20);
translate([36, 0, 0]) bearing_axle_post("627ZZ", base_collar_h=1.2, shaft_clearance=0.15);

// Optional debug mockups (comment out for STL export)
#translate([0, 0, 2.0]) bearing_mockup("627ZZ");
#translate([36, 0, 1.2]) bearing_mockup("627ZZ");
```

### Example: Shelly 1 Gen3 + WAGO 221-413 Junction Organizer
```openscad
use <shelly.scad>
use <wago.scad>

// Printable snap-in cradle + dual WAGO 221-413 holders side-by-side on Z=0
shelly_1_gen3_holder();
translate([50, 0, 0]) wago_221_holder(ways=3);
translate([75, 0, 0]) wago_221_holder(ways=3);

// Optional debug mockups (comment out for STL export)
#translate([2.35, 2.35, 2.0]) shelly_1_gen3_mockup();
#translate([52.05, 0.25, 1.6]) wago_221_mockup(ways=3);
```

### Example: Enclosure with Board Integration
```openscad
include <../../ai/shared/scad/lib/boards.scad>

difference() {
    union() {
        // 1. enclosure base / lower shell
        cube([95, 66, 25]);
        // 2. place PCB standoffs at board mounting holes
        translate([5, 5, 2])
            rpi4_b_mounting_hole_coords()
                pcb_standoff(height=5.0, inner_r=1.35);
    }
    // 3. subtract port cutouts
    translate([5, 5, 7])
        rpi4_b_cutout(margin=0.4, tunnel_length=20);
}

// 4. show the debug mockup
#translate([5, 5, 7])
    rpi4_b_mockup(show_components=true);
```

