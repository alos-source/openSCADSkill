// AI Agent: openscad-designer (Gemini)
// Project: mechanics-bearing-fit-kit
// Date: 2026-12-14
// User Verification Checklist
// - Geometry reviewed manually: [ ]
// - Render checked in OpenSCAD: [ ]
// - Printed successfully: [ ]
// - Notes: Ready-to-print bearing press-fit, tolerance calibration, washer counterbore, and axle-post test kit using ai/shared/scad/lib/mechanics.scad.

use <mechanics.scad>

/* [Render Mode & Part Selector] */
part = "all"; // ["all": Kit with Hardware Mockups, "print_bed": Full Kit on Print Bed (Z=0), "bearing_bar": Multi-Bearing Test Bar, "tolerance_strip": Press-Fit Tolerance Strip, "washer_plate": Washer & Axle Post Plate]

/* [Tolerance & Fit Tuning (mm)] */
// Nominal diametrical clearance for Multi-Bearing Test Bar pockets (mm)
bearing_clearance = 0.20; // [0.05:0.05:0.45]
// Bearing type tested on the 4-step Press-Fit Tolerance Strip
cal_bearing = "627ZZ"; // ["693ZZ", "623ZZ", "685ZZ", "624ZZ", "687ZZ", "625ZZ", "627ZZ", "608ZZ"]
// Diametrical shaft clearance for printable bearing axle posts (mm)
axle_clearance = 0.15; // [0.05:0.05:0.35]
// Diametrical clearance for DIN 125 washer recesses (mm)
washer_clearance = 0.40; // [0.20:0.05:0.60]

/* [Plate Dimensions (mm)] */
// Corner rounding radius on all test plates (mm)
corner_r = 3.0; // [1.5:0.5:5.0]
// Debossed label engraving depth on top surface (mm)
label_depth = 0.6; // [0.4:0.1:1.0]
// Minimum bottom shoulder thickness under deepest bearing pocket (mm)
min_shoulder_h = 2.0; // [1.6:0.2:3.0]
// Base thickness of the Washer & Axle Post Plate (mm)
washer_plate_h = 4.0; // [3.0:0.5:6.0]

/* [Mesh Resolution] */
$fn = $preview ? 28 : 56;

// ==========================================
// INTERNAL HELPERS
// ==========================================

module _rounded_plate(w, d, h, r=3.0) {
    cr = min(r, w / 2 - 0.5, d / 2 - 0.5);
    linear_extrude(height=h)
        hull() {
            translate([cr,     cr])     circle(r=cr);
            translate([w - cr, cr])     circle(r=cr);
            translate([w - cr, d - cr]) circle(r=cr);
            translate([cr,     d - cr]) circle(r=cr);
        }
}

module _debossed_label(txt, size=4.6, depth=0.6, top_z=9.0) {
    translate([0, 0, top_z - depth])
        linear_extrude(height=depth + 0.2)
            text(txt, size=size, font="Liberation Sans:style=Bold", halign="center", valign="center");
}

// ==========================================
// PIECE 1: MULTI-BEARING PRESS-FIT TEST BAR
// ==========================================

_bar_bearings = ["693ZZ", "623ZZ", "685ZZ", "624ZZ", "687ZZ", "625ZZ", "627ZZ", "608ZZ"];
_bar_labels   = ["693",   "623",   "685",   "624",   "687",   "625",   "627",   "608"];

function _bar_x(i, clr, gap=5.0, margin=5.5) =
    i == 0
        ? margin + (bearing_od(_bar_bearings[0]) + clr) / 2
        : _bar_x(i - 1, clr, gap, margin)
          + (bearing_od(_bar_bearings[i - 1]) + clr) / 2
          + gap
          + (bearing_od(_bar_bearings[i]) + clr) / 2;

module bearing_bar(show_mockups=false) {
    n = len(_bar_bearings);
    gap = 5.0;
    margin = 5.5;
    bar_w = _bar_x(n - 1, bearing_clearance, gap, margin)
            + (bearing_od(_bar_bearings[n - 1]) + bearing_clearance) / 2
            + margin;
    bar_d = 36.0;
    bar_h = min_shoulder_h + 7.0; // 9.0 mm default -> 627ZZ/608ZZ sit flush
    pocket_y = 21.5;
    label_y  = 5.2;

    color("SteelBlue")
    difference() {
        _rounded_plate(bar_w, bar_d, bar_h, r=corner_r);

        for (i = [0 : n - 1]) {
            b  = _bar_bearings[i];
            cx = _bar_x(i, bearing_clearance, gap, margin);
            seat_z = bar_h - bearing_width(b);

            translate([cx, pocket_y, seat_z])
                bearing_pocket(
                    type=b,
                    clearance=bearing_clearance,
                    extra_top=0.3,
                    lead_in=0.4,
                    through_bore=true,
                    through_depth=seat_z + 0.5
                );

            translate([cx, label_y, 0])
                _debossed_label(_bar_labels[i], size=4.5, depth=label_depth, top_z=bar_h);
        }
    }

    if (show_mockups) {
        for (i = [0 : n - 1]) {
            b  = _bar_bearings[i];
            cx = _bar_x(i, bearing_clearance, gap, margin);
            seat_z = bar_h - bearing_width(b);
            translate([cx, pocket_y, seat_z])
                bearing_mockup(b);
        }
    }
}

// ==========================================
// PIECE 2: 4-STEP PRESS-FIT TOLERANCE STRIP
// ==========================================

_cal_steps  = [0.10, 0.20, 0.30, 0.40];
_cal_labels = ["+0.1", "+0.2", "+0.3", "+0.4"];

module tolerance_strip(show_mockups=false) {
    od = bearing_od(cal_bearing);
    w  = bearing_width(cal_bearing);
    bar_h = min_shoulder_h + w;
    bar_d = max(32.0, od + 14.0);
    pocket_y = bar_d - od / 2 - 3.5;
    label_y  = 5.2;
    pitch = max(20.0, od + 6.5);
    title_w = 26.0;
    first_x = title_w + od / 2 + 2.5;
    bar_w = first_x + (len(_cal_steps) - 1) * pitch + od / 2 + 6.0;

    color("Teal")
    difference() {
        _rounded_plate(bar_w, bar_d, bar_h, r=corner_r);

        // Horizontal bearing title badge on left end (reads left-to-right with clearance steps)
        translate([title_w / 2 + 1.5, pocket_y, 0])
            _debossed_label(cal_bearing, size=4.6, depth=label_depth, top_z=bar_h);
        translate([title_w / 2 + 1.5, label_y, 0])
            _debossed_label("FIT", size=4.0, depth=label_depth, top_z=bar_h);

        for (i = [0 : len(_cal_steps) - 1]) {
            cx = first_x + i * pitch;
            clr = _cal_steps[i];

            translate([cx, pocket_y, min_shoulder_h])
                bearing_pocket(
                    type=cal_bearing,
                    clearance=clr,
                    extra_top=0.3,
                    lead_in=0.4,
                    through_bore=true,
                    through_depth=min_shoulder_h + 0.5
                );

            translate([cx, label_y, 0])
                _debossed_label(_cal_labels[i], size=4.2, depth=label_depth, top_z=bar_h);
        }
    }

    // Seat one reference bearing in the +0.20 mm nominal slot in preview mode
    if (show_mockups) {
        translate([first_x + 1 * pitch, pocket_y, min_shoulder_h])
            bearing_mockup(cal_bearing);
    }
}

// ==========================================
// PIECE 3: DIN 125 WASHER & AXLE POST PLATE
// ==========================================

_washer_sizes  = ["M3", "M4", "M5", "M6", "M8"];
_axle_bearings = ["623ZZ", "624ZZ", "685ZZ", "687ZZ", "608ZZ"];
_axle_labels   = ["623",   "624",   "685",   "687",   "608"];
_plate_cols_x  = [16.0, 40.0, 65.0, 93.0, 126.0];

module washer_plate(show_mockups=false) {
    plate_w  = 142.0;
    plate_d  = 58.0;
    washer_y = 16.0;
    wlabel_y = 4.2;
    alabel_y = 28.5;
    axle_y   = 44.0;
    collar_h = 1.2;

    color("SlateBlue")
    union() {
        difference() {
            _rounded_plate(plate_w, plate_d, washer_plate_h, r=corner_r);

            for (i = [0 : len(_washer_sizes) - 1]) {
                ws = _washer_sizes[i];
                cx = _plate_cols_x[i];
                seat_z = washer_plate_h - washer_thickness(ws, "DIN125");

                // Flush DIN 125 washer counterbore with full-pass bolt clearance hole
                translate([cx, washer_y, seat_z])
                    washer_recess(
                        size=ws,
                        standard="DIN125",
                        clearance=washer_clearance,
                        extra_depth=0.3,
                        through_hole=true,
                        through_depth=seat_z + 0.5
                    );

                // Washer size label (front strip)
                translate([cx, wlabel_y, 0])
                    _debossed_label(ws, size=4.2, depth=label_depth, top_z=washer_plate_h);

                // Axle bearing label (mid strip)
                translate([cx, alabel_y, 0])
                    _debossed_label(_axle_labels[i], size=4.2, depth=label_depth, top_z=washer_plate_h);
            }
        }

        // Integrated bearing axle posts with inner-race spacer collars (embedded 0.4 mm into plate)
        for (i = [0 : len(_axle_bearings) - 1]) {
            cx = _plate_cols_x[i];
            translate([cx, axle_y, washer_plate_h - 0.4])
                bearing_axle_post(
                    type=_axle_bearings[i],
                    base_collar_h=collar_h + 0.4,
                    shaft_clearance=axle_clearance,
                    tip_chamfer=0.5,
                    extra_shaft_h=0.5
                );
        }
    }

    if (show_mockups) {
        for (i = [0 : len(_washer_sizes) - 1]) {
            ws = _washer_sizes[i];
            cx = _plate_cols_x[i];
            seat_z = washer_plate_h - washer_thickness(ws, "DIN125");
            translate([cx, washer_y, seat_z])
                washer_mockup(ws, "DIN125");
        }
        for (i = [0 : len(_axle_bearings) - 1]) {
            cx = _plate_cols_x[i];
            translate([cx, axle_y, washer_plate_h + collar_h])
                bearing_mockup(_axle_bearings[i]);
        }
    }
}

// ==========================================
// FULL KIT LAYOUT (FITS 220x220 PRINT BED)
// ==========================================

module _full_kit(show_mockups=false) {
    // Row 1 (Y = 0..36)
    bearing_bar(show_mockups=show_mockups);

    // Row 2 (Y = 50..86, 14 mm gap)
    translate([0, 50, 0])
        tolerance_strip(show_mockups=show_mockups);

    // Row 3 (Y = 100..158, 14 mm gap)
    translate([0, 100, 0])
        washer_plate(show_mockups=show_mockups);
}

// Render dispatcher
if (part == "all") {
    _full_kit(show_mockups=true);
} else if (part == "print_bed") {
    _full_kit(show_mockups=false);
} else if (part == "bearing_bar") {
    bearing_bar(show_mockups=false);
} else if (part == "tolerance_strip") {
    tolerance_strip(show_mockups=false);
} else if (part == "washer_plate") {
    washer_plate(show_mockups=false);
} else {
    assert(false, str("Unknown part: ", part));
}
