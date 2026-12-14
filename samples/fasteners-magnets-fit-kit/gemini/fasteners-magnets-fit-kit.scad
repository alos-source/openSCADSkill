// AI Agent: openscad-designer (Gemini)
// Project: fasteners-magnets-fit-kit
// Date: 2026-12-14
// User Verification Checklist
// - Geometry reviewed manually: [ ]
// - Render checked in OpenSCAD: [ ]
// - Printed successfully: [ ]
// - Notes: Ready-to-print metric fastener (DIN 912 SHCS, DIN 7991 CSK, DIN 934 hex nut, heat-set insert) and neodymium magnet fit-test kit using ai/shared/scad/lib/fasteners.scad and magnets.scad.

use <fasteners.scad>
use <magnets.scad>

/* [Render Mode & Part Selector] */
part = "all"; // ["all": Kit with Hardware Mockups, "print_bed": Full Kit on Print Bed (Z=0), "fastener_plate": Metric Fastener Gauge (M2.5-M6), "magnet_bar": Disc & Bar Magnet Gauge, "magnet_tol_strip": Magnet Press-Fit Tolerance Strip]

/* [Tolerance & Fit Tuning (mm)] */
// Diametrical clearance for DIN 934 hex nut traps (mm)
nut_clearance = 0.30; // [0.10:0.05:0.50]
// Diametrical clearance for disc magnet pockets on Magnet Bar (mm)
magnet_clearance = 0.20; // [0.05:0.05:0.45]
// Diametrical clearance for bar magnet pocket on Magnet Bar (mm)
bar_magnet_clearance = 0.25; // [0.10:0.05:0.50]
// Disc magnet size tested on the 4-step Press-Fit Tolerance Strip
cal_magnet = "6x3"; // ["5x2", "6x2", "6x3", "8x2", "8x3", "10x2", "10x3", "12x3", "15x3", "20x3"]

/* [Plate Dimensions (mm)] */
// Corner rounding radius on all test plates (mm)
corner_r = 3.0; // [1.5:0.5:5.0]
// Debossed top label engraving depth (mm)
label_depth = 0.6; // [0.4:0.1:1.0]
// Thickness of Metric Fastener Gauge plate (mm; 15.0 mm fits full M6x12.7 heat-set insert + 1.8 mm floor)
fastener_plate_h = 15.0; // [10.0:0.5:18.0]
// Thickness of Magnet Gauge plates (mm)
magnet_plate_h = 6.0; // [4.5:0.5:8.0]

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

module _debossed_label(txt, size=4.2, depth=0.6, top_z=10.0) {
    translate([0, 0, top_z - depth])
        linear_extrude(height=depth + 0.2)
            text(txt, size=size, font="Liberation Sans:style=Bold", halign="center", valign="center");
}

// ==========================================
// PIECE 1: METRIC FASTENER GAUGE (M2.5 - M6)
// ==========================================

_f_sizes   = ["M2.5", "M3", "M4", "M5", "M6"];
_f_cols_x  = [36.0, 60.0, 86.0, 115.0, 146.0];

module fastener_plate(show_mockups=false) {
    plate_w = 162.0;
    plate_d = 66.0;
    h       = fastener_plate_h;

    y_col_lbl = 4.2;
    y_shcs    = 14.5;
    y_csk     = 29.0;
    y_nut     = 44.5;
    y_ins     = 58.0;
    x_row_lbl = 12.5;

    color("SteelBlue")
    difference() {
        _rounded_plate(plate_w, plate_d, h, r=corner_r);

        // Row legend labels along left margin
        translate([x_row_lbl, y_shcs, 0]) _debossed_label("SHCS", size=3.8, depth=label_depth, top_z=h);
        translate([x_row_lbl, y_csk,  0]) _debossed_label("CSK",  size=3.8, depth=label_depth, top_z=h);
        translate([x_row_lbl, y_nut,  0]) _debossed_label("NUT",  size=3.8, depth=label_depth, top_z=h);
        translate([x_row_lbl, y_ins,  0]) _debossed_label("INS",  size=3.8, depth=label_depth, top_z=h);

        for (i = [0 : len(_f_sizes) - 1]) {
            sz = _f_sizes[i];
            cx = _f_cols_x[i];

            // Column size header
            translate([cx, y_col_lbl, 0])
                _debossed_label(sz, size=4.0, depth=label_depth, top_z=h);

            // Row 1: DIN 912 Socket Head Counterbore (full-pass)
            translate([cx, y_shcs, 0])
                screw_hole(size=sz, depth=h, head="socket", fit="clearance");

            // Row 2: DIN 7991 90-deg Countersink (full-pass)
            translate([cx, y_csk, 0])
                screw_hole(size=sz, depth=h, head="countersink", fit="clearance");

            // Row 3: DIN 934 Hex Nut Trap + Clearance Through-Hole
            nut_seat_z = h - (hex_nut_h(sz) + 0.35);
            translate([cx, y_nut, 0])
                screw_hole(size=sz, depth=h, head="none", fit="clearance");
            translate([cx, y_nut, nut_seat_z])
                hex_nut_trap(size=sz, clearance=nut_clearance, extra_z=0.3);

            // Row 4: Heat-Set Brass Insert Cavity (leaves >= 1.8 mm solid floor)
            ins_d = min(heatset_depth(sz), h - 1.8);
            translate([cx, y_ins, h - ins_d])
                heatset_insert_hole(size=sz, depth_override=ins_d, lead_in=0.4, extra_top=0.3);
        }
    }

    if (show_mockups) {
        for (i = [0 : len(_f_sizes) - 1]) {
            sz = _f_sizes[i];
            cx = _f_cols_x[i];
            // Seated DIN 912 socket screw
            translate([cx, y_shcs, 0.2])
                screw_mockup(size=sz, length=h - 0.2, head="socket");
            // Seated DIN 7991 countersunk screw
            translate([cx, y_csk, 0.2])
                screw_mockup(size=sz, length=h - 0.2, head="countersink");
            // Seated DIN 934 hex nut
            translate([cx, y_nut, h - hex_nut_h(sz) - 0.2])
                hex_nut_mockup(size=sz);
            // Seated brass heat-set insert (flush with top face)
            translate([cx, y_ins, h - (heatset_depth(sz) - 0.5)])
                heatset_insert_mockup(size=sz);
        }
    }
}

// ==========================================
// PIECE 2: NEODYMIUM DISC & BAR MAGNET GAUGE
// ==========================================

_disc_mags   = ["5x2", "6x3", "8x3", "10x3", "12x3", "15x3"];
_disc_labels = ["5x2", "6x3", "8x3", "10x3", "12x3", "15x3"];

function _mag_x(i, clr, gap=5.5, margin=6.0) =
    i == 0
        ? margin + (magnet_disc_d(_disc_mags[0]) + clr) / 2
        : _mag_x(i - 1, clr, gap, margin)
          + (magnet_disc_d(_disc_mags[i - 1]) + clr) / 2
          + gap
          + (magnet_disc_d(_disc_mags[i]) + clr) / 2;

module magnet_bar(show_mockups=false) {
    n = len(_disc_mags);
    gap = 5.5;
    margin = 6.0;
    bar_type = "20x10x3";
    bar_l = magnet_bar_l(bar_type) + bar_magnet_clearance;
    bar_h_mag = magnet_bar_h(bar_type);

    last_disc_right = _mag_x(n - 1, magnet_clearance, gap, margin)
                      + (magnet_disc_d(_disc_mags[n - 1]) + magnet_clearance) / 2;
    bar_cx = last_disc_right + gap + bar_l / 2;
    plate_w = bar_cx + bar_l / 2 + margin;
    plate_d = 36.0;
    h = magnet_plate_h;
    pocket_y = 21.5;
    label_y  = 5.2;

    color("Teal")
    difference() {
        _rounded_plate(plate_w, plate_d, h, r=corner_r);

        // 6 round disc magnet pockets with 2.2 mm bottom push-out holes
        for (i = [0 : n - 1]) {
            m  = _disc_mags[i];
            cx = _mag_x(i, magnet_clearance, gap, margin);
            mh = magnet_disc_h(m);
            seat_z = h - (mh + 0.15);

            translate([cx, pocket_y, seat_z])
                magnet_disc_pocket(
                    type=m,
                    clearance=magnet_clearance,
                    depth_extra=0.15,
                    extra_top=0.3,
                    lead_in=0.35,
                    push_hole_d=2.2,
                    push_depth=seat_z + 0.5
                );

            translate([cx, label_y, 0])
                _debossed_label(_disc_labels[i], size=3.8, depth=label_depth, top_z=h);
        }

        // 20x10x3 bar magnet pocket with dogbone corner relief + bottom push-out hole
        bar_seat_z = h - (bar_h_mag + 0.15);
        translate([bar_cx, pocket_y, bar_seat_z])
            magnet_bar_pocket(
                type=bar_type,
                clearance=bar_magnet_clearance,
                depth_extra=0.15,
                extra_top=0.3,
                corner_relief_r=0.45,
                push_hole_d=2.6,
                push_depth=bar_seat_z + 0.5
            );
        translate([bar_cx, label_y, 0])
            _debossed_label("20x10", size=3.8, depth=label_depth, top_z=h);
    }

    if (show_mockups) {
        for (i = [0 : n - 1]) {
            m  = _disc_mags[i];
            cx = _mag_x(i, magnet_clearance, gap, margin);
            seat_z = h - (magnet_disc_h(m) + 0.15);
            translate([cx, pocket_y, seat_z])
                magnet_disc_mockup(m);
        }
        translate([bar_cx, pocket_y, h - (bar_h_mag + 0.15)])
            magnet_bar_mockup(bar_type);
    }
}

// ==========================================
// PIECE 3: 4-STEP MAGNET TOLERANCE STRIP
// ==========================================

_mag_cal_steps  = [0.05, 0.15, 0.25, 0.35];
_mag_cal_labels = ["+.05", "+.15", "+.25", "+.35"];

module magnet_tol_strip(show_mockups=false) {
    md = magnet_disc_d(cal_magnet);
    mh = magnet_disc_h(cal_magnet);
    h  = max(magnet_plate_h, mh + 2.0);
    plate_d  = max(30.0, md + 14.0);
    pocket_y = plate_d - md / 2 - 4.0;
    label_y  = 5.0;
    pitch    = max(18.0, md + 8.0);
    title_w  = 22.0;
    first_x  = title_w + md / 2 + 4.5;
    plate_w  = first_x + (len(_mag_cal_steps) - 1) * pitch + md / 2 + 6.5;
    seat_z   = h - (mh + 0.15);

    color("SlateBlue")
    difference() {
        _rounded_plate(plate_w, plate_d, h, r=corner_r);

        translate([title_w / 2 + 1.5, pocket_y, 0])
            _debossed_label(cal_magnet, size=4.4, depth=label_depth, top_z=h);
        translate([title_w / 2 + 1.5, label_y, 0])
            _debossed_label("FIT", size=3.8, depth=label_depth, top_z=h);

        for (i = [0 : len(_mag_cal_steps) - 1]) {
            cx  = first_x + i * pitch;
            clr = _mag_cal_steps[i];

            translate([cx, pocket_y, seat_z])
                magnet_disc_pocket(
                    type=cal_magnet,
                    clearance=clr,
                    depth_extra=0.15,
                    extra_top=0.3,
                    lead_in=0.35,
                    push_hole_d=2.2,
                    push_depth=seat_z + 0.5
                );

            translate([cx, label_y, 0])
                _debossed_label(_mag_cal_labels[i], size=3.8, depth=label_depth, top_z=h);
        }
    }

    if (show_mockups) {
        translate([first_x + 1 * pitch, pocket_y, seat_z])
            magnet_disc_mockup(cal_magnet);
    }
}

// ==========================================
// FULL KIT LAYOUT (FITS 220x220 PRINT BED)
// ==========================================

module _full_kit(show_mockups=false) {
    // Row 1 (Y = 0..66)
    fastener_plate(show_mockups=show_mockups);

    // Row 2 (Y = 80..116, 14 mm gap)
    translate([0, 80, 0])
        magnet_bar(show_mockups=show_mockups);

    // Row 3 (Y = 130..160+, 14 mm gap)
    translate([0, 130, 0])
        magnet_tol_strip(show_mockups=show_mockups);
}

// Render dispatcher
if (part == "all") {
    _full_kit(show_mockups=true);
} else if (part == "print_bed") {
    _full_kit(show_mockups=false);
} else if (part == "fastener_plate") {
    fastener_plate(show_mockups=false);
} else if (part == "magnet_bar") {
    magnet_bar(show_mockups=false);
} else if (part == "magnet_tol_strip") {
    magnet_tol_strip(show_mockups=false);
} else {
    assert(false, str("Unknown part: ", part));
}
