// AI Agent: openscad-designer (Gemini)
// Project: shelly-wago-holders
// Date: 2026-12-14
// User Verification Checklist
// - Geometry reviewed manually: [ ]
// - Render checked in OpenSCAD: [ ]
// - Printed successfully: [ ]
// - Notes: Ready-to-print standalone holders kit generated directly from ai/shared/scad/lib/shelly.scad and wago.scad.

use <shelly.scad>
use <wago.scad>

/* [Render Mode & Part Selector] */
part = "all"; // ["all": Kit with Hardware Mockups, "print_bed": All 10 Printable Holders (Z=0), "shelly_1_gen3": Shelly 1 Gen3 Holder, "shelly_plus_1_mini": Shelly Plus 1 Mini Holder, "wago_221_412": WAGO 221-412 (2-way), "wago_221_413": WAGO 221-413 (3-way), "wago_221_415": WAGO 221-415 (5-way), "wago_221_2411": WAGO 221-2411 (Inline), "wago_2273_202": WAGO 2273-202 (2-way), "wago_2273_203": WAGO 2273-203 (3-way), "wago_2273_204": WAGO 2273-204 (4-way), "wago_2273_205": WAGO 2273-205 (5-way)]

/* [Holder Tuning (mm)] */
// Show translucent red wiring bend-radius keep-out zones in "all" preview mode
show_wiring_zones = true;
// Shelly holder wall thickness (mm)
shelly_wall = 2.0; // [1.6:0.2:4.0]
// Shelly holder floor thickness (mm)
shelly_floor = 2.0; // [1.6:0.2:4.0]
// Shelly perimeter grip height (mm; side flex-clip tabs rise to full 16 mm)
shelly_grip_h = 11.0; // [8.0:1.0:16.0]
// Shelly slip clearance per side (mm)
shelly_clearance = 0.35; // [0.15:0.05:0.60]
// Include bottom cooling vent slot in Shelly holders
shelly_vent_slot = true;
// WAGO holder wall thickness (mm)
wago_wall = 1.8; // [1.4:0.2:3.0]
// WAGO holder floor thickness (mm)
wago_floor = 1.6; // [1.2:0.2:3.0]
// WAGO slip clearance per side (mm)
wago_clearance = 0.25; // [0.15:0.05:0.50]

/* [Mesh Resolution] */
$fn = $preview ? 24 : 48;

module _kit_plate(show_mockups=false) {
    wz = show_mockups && show_wiring_zones;
    // Row 1 (Y = 0): Shelly 1 Gen3, Shelly Plus 1 Mini, WAGO 221-412, WAGO 221-413
    shelly_1_gen3_holder(wall=shelly_wall, floor_h=shelly_floor, grip_h=shelly_grip_h, clearance=shelly_clearance, vent_slot=shelly_vent_slot);
    if (show_mockups)
        translate([shelly_wall + shelly_clearance, shelly_wall + shelly_clearance, shelly_floor])
            shelly_1_gen3_mockup(show_wiring_zone=wz);

    translate([60, 0, 0]) {
        shelly_plus_1_mini_holder(wall=shelly_wall, floor_h=shelly_floor, grip_h=shelly_grip_h, clearance=shelly_clearance, vent_slot=shelly_vent_slot);
        if (show_mockups)
            translate([shelly_wall + shelly_clearance, shelly_wall + shelly_clearance, shelly_floor])
                shelly_plus_1_mini_mockup(show_wiring_zone=wz);
    }

    translate([115, 0, 0]) {
        wago_221_holder(ways=2, wall=wago_wall, floor_h=wago_floor, clearance=wago_clearance);
        if (show_mockups)
            translate([wago_wall + wago_clearance, wago_clearance, wago_floor])
                wago_221_mockup(ways=2, show_wiring_zone=wz);
    }

    translate([148, 0, 0]) {
        wago_221_holder(ways=3, wall=wago_wall, floor_h=wago_floor, clearance=wago_clearance);
        if (show_mockups)
            translate([wago_wall + wago_clearance, wago_clearance, wago_floor])
                wago_221_mockup(ways=3, levers_open=true, show_wiring_zone=wz);
    }

    // Row 2 (Y = 66): spaced so Row 2's front wiring keep-out zones clear Row 1 cleanly
    translate([0, 66, 0]) {
        wago_221_holder(ways=5, wall=wago_wall, floor_h=wago_floor, clearance=wago_clearance);
        if (show_mockups)
            translate([wago_wall + wago_clearance, wago_clearance, wago_floor])
                wago_221_mockup(ways=5, show_wiring_zone=wz);
    }

    translate([50, 66, 0]) {
        wago_221_2411_holder(wall=wago_wall, floor_h=wago_floor, clearance=wago_clearance);
        if (show_mockups)
            translate([wago_wall + wago_clearance, wago_clearance, wago_floor])
                wago_221_2411_mockup(show_wiring_zone=wz);
    }

    translate([78, 66, 0]) {
        wago_2273_holder(ways=2, wall=1.6, floor_h=wago_floor, clearance=wago_clearance);
        if (show_mockups)
            translate([1.6 + wago_clearance, wago_clearance, wago_floor])
                wago_2273_mockup(ways=2, show_wiring_zone=wz);
    }

    translate([106, 66, 0]) {
        wago_2273_holder(ways=3, wall=1.6, floor_h=wago_floor, clearance=wago_clearance);
        if (show_mockups)
            translate([1.6 + wago_clearance, wago_clearance, wago_floor])
                wago_2273_mockup(ways=3, show_wiring_zone=wz);
    }

    translate([138, 66, 0]) {
        wago_2273_holder(ways=4, wall=1.6, floor_h=wago_floor, clearance=wago_clearance);
        if (show_mockups)
            translate([1.6 + wago_clearance, wago_clearance, wago_floor])
                wago_2273_mockup(ways=4, show_wiring_zone=wz);
    }

    translate([174, 66, 0]) {
        wago_2273_holder(ways=5, wall=1.6, floor_h=wago_floor, clearance=wago_clearance);
        if (show_mockups)
            translate([1.6 + wago_clearance, wago_clearance, wago_floor])
                wago_2273_mockup(ways=5, show_wiring_zone=wz);
    }
}

// Render dispatcher
if (part == "all") {
    _kit_plate(show_mockups=true);
} else if (part == "print_bed") {
    _kit_plate(show_mockups=false);
} else if (part == "shelly_1_gen3") {
    shelly_1_gen3_holder(wall=shelly_wall, floor_h=shelly_floor, grip_h=shelly_grip_h, clearance=shelly_clearance, vent_slot=shelly_vent_slot);
} else if (part == "shelly_plus_1_mini") {
    shelly_plus_1_mini_holder(wall=shelly_wall, floor_h=shelly_floor, grip_h=shelly_grip_h, clearance=shelly_clearance, vent_slot=shelly_vent_slot);
} else if (part == "wago_221_412") {
    wago_221_holder(ways=2, wall=wago_wall, floor_h=wago_floor, clearance=wago_clearance);
} else if (part == "wago_221_413") {
    wago_221_holder(ways=3, wall=wago_wall, floor_h=wago_floor, clearance=wago_clearance);
} else if (part == "wago_221_415") {
    wago_221_holder(ways=5, wall=wago_wall, floor_h=wago_floor, clearance=wago_clearance);
} else if (part == "wago_221_2411") {
    wago_221_2411_holder(wall=wago_wall, floor_h=wago_floor, clearance=wago_clearance);
} else if (part == "wago_2273_202") {
    wago_2273_holder(ways=2, wall=1.6, floor_h=wago_floor, clearance=wago_clearance);
} else if (part == "wago_2273_203") {
    wago_2273_holder(ways=3, wall=1.6, floor_h=wago_floor, clearance=wago_clearance);
} else if (part == "wago_2273_204") {
    wago_2273_holder(ways=4, wall=1.6, floor_h=wago_floor, clearance=wago_clearance);
} else if (part == "wago_2273_205") {
    wago_2273_holder(ways=5, wall=1.6, floor_h=wago_floor, clearance=wago_clearance);
}
