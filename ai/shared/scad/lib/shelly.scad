// OpenSCAD Shared Library: Shelly Smart Relay Reference Models, Cutouts, Keep-Out Zones & Holders
// AI Agent: Antigravity
// Date: 2026-12-14
//
// Coordinate Convention:
// - Origin at (0, 0, 0) by default (matching boards.scad); pass center=true to center X/Y while keeping Z >= 0.
// - X = Width (black recessed screw-terminal strip spans along X at the front Y = 0 face)
// - Y = Depth (wire entry along -Y, straight side walls transitioning into 45-deg chamfered rear corners toward +Y)
// - Z = Height (rests flat on Z = 0)
//
// Verified Official Datasheet Dimensions & Housing Geometry:
// - Shelly 1 Gen3 / Plus 1 / 1PM Gen3 : 42.0 x 37.0 x 16.0 mm (11.5 mm 45-deg rear chamfers, 6 terminals: O, I | SW, 12V, L, N)
// - Shelly Plus 1 Mini / 1 Mini Gen3  : 35.0 x 29.0 x 16.0 mm ( 8.5 mm 45-deg rear chamfers, 5 terminals: O, I, L, N, SW)

// ==========================================
// INTERNAL GEOMETRY HELPERS
// ==========================================

// Exact 2D Shelly Gen3 / Plus / Mini silhouette via single-pass 6-circle hull:
// Straight front & side walls with crisp 45-deg chamfered rear corners and smooth tangent fillets.
// Passing expand > 0 creates an exact concentric outward offset (zero nested offset() artifacts).
module _shelly_body_2d(w, d, chamfer_back=11.5, r_corner=2.0, expand=0.0) {
    cb = min(chamfer_back, w / 2 - 2.0, d - 6.0);
    r  = min(r_corner, cb / 3);
    t  = r * tan(22.5); // Exact tangent inset for 135-deg chamfer transitions: r * (sqrt(2) - 1)
    re = r + expand;
    hull() {
        translate([r, r]) circle(r=re);
        translate([w - r, r]) circle(r=re);
        translate([w - r, d - cb - t]) circle(r=re);
        translate([w - cb - t, d - r]) circle(r=re);
        translate([cb + t, d - r]) circle(r=re);
        translate([r, d - cb - t]) circle(r=re);
    }
}

module _shelly_generic_keepout(
    w,
    d,
    h,
    wire_depth=18.0,
    top_access_h=0.0,
    term_strip_w=36.0,
    term_strip_d=5.8,
    visual=false,
    center=false
) {
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;
    strip_x0 = (w - term_strip_w) / 2;

    module _zones() {
        translate([tx, ty, 0]) {
            // Front wiring bend-radius keep-out zone (-Y in front of screw terminals)
            if (wire_depth > 0) {
                translate([strip_x0, -wire_depth, 0])
                    cube([term_strip_w, wire_depth, h]);
            }
            // Optional top screwdriver access clearance directly above terminal screws
            if (top_access_h > 0) {
                translate([strip_x0, 0, h])
                    cube([term_strip_w, term_strip_d, top_access_h]);
            }
        }
    }

    if (visual) {
        color([0.95, 0.25, 0.25, 0.22]) _zones();
    } else {
        _zones();
    }
}

module _shelly_generic_mockup(
    w,
    d,
    h,
    chamfer_back,
    r_corner,
    terminal_xs,
    term_strip_w,
    term_strip_d=5.8,
    body_color="RoyalBlue",
    show_details=true,
    show_wiring_zone=false,
    wire_depth=18.0,
    center=false
) {
    $fn = $preview ? 24 : 48;
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;
    strip_x0 = (w - term_strip_w) / 2;

    translate([tx, ty, 0]) {
        // Blue main Shelly housing with front recess for black terminal strip
        color(body_color)
            difference() {
                linear_extrude(height=h)
                    _shelly_body_2d(w, d, chamfer_back=chamfer_back, r_corner=r_corner);

                if (show_details) {
                    // Front recessed pocket for black screw-terminal block
                    translate([strip_x0, -0.2, -0.1])
                        cube([term_strip_w, term_strip_d + 0.2, h + 0.2]);
                }
            }

        // Recessed black screw-terminal block flush along Y = 0
        if (show_details) {
            color([0.12, 0.12, 0.14])
                difference() {
                    translate([strip_x0 + 0.1, 0, 0.4])
                        cube([term_strip_w - 0.2, term_strip_d - 0.1, h - 0.8]);
                    for (x_pos = terminal_xs) {
                        // Front wire-entry cavity (-Y)
                        translate([x_pos - 1.8, -0.2, 2.8])
                            cube([3.6, term_strip_d - 0.8, 6.2]);
                        // Top screwdriver bore (+Z)
                        translate([x_pos, term_strip_d / 2, h - 4.2])
                            cylinder(h=4.6, d=3.8);
                    }
                }

            // Silver Phillips screw heads inside each terminal bore
            color("Silver")
                for (x_pos = terminal_xs) {
                    translate([x_pos, term_strip_d / 2, h - 4.4])
                        cylinder(h=1.4, d=3.2);
                }
        }
    }

    if (show_wiring_zone) {
        _shelly_generic_keepout(
            w=w, d=d, h=h,
            wire_depth=wire_depth,
            top_access_h=0.0,
            term_strip_w=term_strip_w,
            term_strip_d=term_strip_d,
            visual=true,
            center=center
        );
    }
}

module _shelly_generic_cutout(
    w,
    d,
    h,
    chamfer_back,
    r_corner,
    clearance=0.4,
    wire_clearance_y=18.0,
    open_top=true,
    center=false
) {
    $fn = $preview ? 24 : 48;
    ch = h + (open_top ? 2.0 : clearance);
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;

    translate([tx, ty, 0]) {
        // Main housing cavity (exact concentric outward expansion preserves 45-deg rear chamfers)
        translate([0, 0, -0.05])
            linear_extrude(height=ch + 0.05)
                _shelly_body_2d(w, d, chamfer_back=chamfer_back, r_corner=r_corner, expand=clearance);

        // Front wire-entry & terminal-block clearance zone (-Y)
        if (wire_clearance_y > 0) {
            wire_w = w - 3.0;
            translate([(w - wire_w) / 2, -clearance - wire_clearance_y, 1.0])
                cube([wire_w, wire_clearance_y + clearance + 1.0, ch - 0.5]);
        }
    }
}

module _shelly_generic_holder(
    w,
    d,
    h,
    chamfer_back,
    r_corner,
    wall=2.0,
    floor_h=2.0,
    grip_h=11.0,
    clearance=0.35,
    clip_lip=0.65,
    vent_slot=true,
    center=false
) {
    $fn = $preview ? 24 : 48;
    offset_total = clearance + wall;
    // Low-profile main perimeter wall (default 11 mm grip -> 13 mm total) for sleek look & easy finger grab
    wall_top_z = floor_h + min(grip_h, h);
    // Localized flex-clip tabs rise only at the two side spring fingers
    clip_top_z = floor_h + h + (clip_lip > 0 ? 2 * clip_lip + 0.6 : 0);
    straight_len = d - chamfer_back;
    tab_len = min(8.0, straight_len * 0.38);
    tab_y = (straight_len - tab_len) / 2 + 1.5;
    slot_w_gap = 1.2;

    // Shift so holder outer bounding box starts at (0, 0, 0) when center=false
    tx = center ? -w / 2 : offset_total;
    ty = center ? -d / 2 : offset_total;

    translate([tx, ty, 0]) {
        difference() {
            // Single solid extrusion to clip_top_z (eliminates coplanar union artifacts)
            linear_extrude(height=clip_top_z)
                _shelly_body_2d(w, d, chamfer_back=chamfer_back, r_corner=r_corner, expand=offset_total);

            // Inner pocket matching Shelly + uniform clearance (sits at Z = floor_h)
            translate([0, 0, floor_h])
                linear_extrude(height=clip_top_z + 2.0)
                    _shelly_body_2d(w, d, chamfer_back=chamfer_back, r_corner=r_corner, expand=clearance);

            // Step perimeter walls down to sleek grip_h everywhere except the two side spring-clip tabs
            if (clip_lip > 0 && clip_top_z > wall_top_z) {
                // Front half step-down (Y < tab_y)
                translate([-offset_total - 1.0, -offset_total - 1.0, wall_top_z])
                    cube([w + 2 * offset_total + 2.0, tab_y + offset_total + 1.0, clip_top_z - wall_top_z + 2.0]);
                // Rear half step-down (Y > tab_y + tab_len)
                translate([-offset_total - 1.0, tab_y + tab_len, wall_top_z])
                    cube([w + 2 * offset_total + 2.0, d + offset_total - (tab_y + tab_len) + 2.0, clip_top_z - wall_top_z + 2.0]);
                // Vertical flex-relief slots flanking each spring clip tab (down to floor_h + 1.6)
                for (sy = [tab_y - slot_w_gap, tab_y + tab_len]) {
                    translate([-offset_total - 1.0, sy, floor_h + 1.6])
                        cube([wall + 1.5, slot_w_gap, clip_top_z]);
                    translate([w + clearance - 0.5, sy, floor_h + 1.6])
                        cube([wall + 1.5, slot_w_gap, clip_top_z]);
                }
            }

            // Open front (-Y) above floor for unobstructed terminal block & wiring
            front_open_w = w - 2.0;
            translate([(w - front_open_w) / 2, -offset_total - 0.5, floor_h])
                cube([front_open_w, offset_total + 3.0, clip_top_z + 2.0]);

            // Optional thermal ventilation slot in floor (full-pass Z = -0.1 .. floor_h + 0.1)
            if (vent_slot) {
                slot_w = w * 0.50;
                slot_d = (d - chamfer_back) * 0.65;
                translate([(w - slot_w) / 2, (d - chamfer_back - slot_d) / 2 + 2.0, -0.1])
                    cube([slot_w, slot_d, floor_h + 0.2]);
            }
        }

        // Exact 45-degree support-free snap beads at the top of the two flex-clip tabs
        // Inset 0.2 mm from tab edges & 0.1 mm below top to avoid coplanar shared-edge artifacts
        if (clip_lip > 0) {
            bead_inset = 0.2;
            bead_len = max(2.0, tab_len - 2 * bead_inset);
            translate([0, 0, floor_h + h - 0.1]) {
                // Left snap bead (+X inward)
                translate([-clearance, tab_y + bead_inset, 0])
                    rotate([-90, 0, 0])
                        linear_extrude(height=bead_len)
                            polygon(points=[
                                [-0.2, 0],
                                [0, 0],
                                [clip_lip, -clip_lip],
                                [clip_lip, -(clip_lip + 0.6)],
                                [0, -(2 * clip_lip + 0.6)],
                                [-0.2, -(2 * clip_lip + 0.6)]
                            ]);
                // Right snap bead (-X inward)
                translate([w + clearance, tab_y + bead_inset, 0])
                    mirror([1, 0, 0])
                        rotate([-90, 0, 0])
                            linear_extrude(height=bead_len)
                                polygon(points=[
                                    [-0.2, 0],
                                    [0, 0],
                                    [clip_lip, -clip_lip],
                                    [clip_lip, -(clip_lip + 0.6)],
                                    [0, -(2 * clip_lip + 0.6)],
                                    [-0.2, -(2 * clip_lip + 0.6)]
                                ]);
            }
        }
    }
}

// ==========================================
// 1. SHELLY 1 GEN3 (also Plus 1 / 1PM Gen3)
// ==========================================
// Datasheet: 42.0 x 37.0 x 16.0 mm, 11.5 mm 45-deg rear chamfers
// 6 recessed black screw terminals along Y=0: [O, I] + gap + [SW, 12V, L, N]

function shelly_1_gen3_dims() = [42.0, 37.0, 16.0];

module shelly_1_gen3_keepout(wire_depth=18.0, top_access_h=0.0, visual=false, center=false) {
    _shelly_generic_keepout(
        w=42.0, d=37.0, h=16.0,
        wire_depth=wire_depth,
        top_access_h=top_access_h,
        term_strip_w=36.0,
        term_strip_d=5.8,
        visual=visual,
        center=center
    );
}

module shelly_1_gen3_mockup(show_details=true, show_wiring_zone=false, wire_depth=18.0, center=false) {
    _shelly_generic_mockup(
        w=42.0, d=37.0, h=16.0,
        chamfer_back=11.5, r_corner=2.0,
        terminal_xs=[5.8, 10.9, 20.8, 25.9, 31.0, 36.1],
        term_strip_w=36.0,
        term_strip_d=5.8,
        body_color="RoyalBlue",
        show_details=show_details,
        show_wiring_zone=show_wiring_zone,
        wire_depth=wire_depth,
        center=center
    );
}

module shelly_1_gen3_cutout(clearance=0.4, wire_clearance_y=18.0, open_top=true, center=false) {
    _shelly_generic_cutout(
        w=42.0, d=37.0, h=16.0,
        chamfer_back=11.5, r_corner=2.0,
        clearance=clearance,
        wire_clearance_y=wire_clearance_y,
        open_top=open_top,
        center=center
    );
}

module shelly_1_gen3_holder(wall=2.0, floor_h=2.0, grip_h=11.0, clearance=0.35, clip_lip=0.65, vent_slot=true, center=false) {
    _shelly_generic_holder(
        w=42.0, d=37.0, h=16.0,
        chamfer_back=11.5, r_corner=2.0,
        wall=wall, floor_h=floor_h, grip_h=grip_h,
        clearance=clearance, clip_lip=clip_lip,
        vent_slot=vent_slot, center=center
    );
}

// ==========================================
// 2. SHELLY PLUS 1 MINI / SHELLY 1 MINI GEN3
// ==========================================
// Datasheet: 35.0 x 29.0 x 16.0 mm, 8.5 mm 45-deg rear chamfers
// 5 recessed black screw terminals along Y=0: [O, I, L, N, SW]

function shelly_plus_1_mini_dims() = [35.0, 29.0, 16.0];

module shelly_plus_1_mini_keepout(wire_depth=16.0, top_access_h=0.0, visual=false, center=false) {
    _shelly_generic_keepout(
        w=35.0, d=29.0, h=16.0,
        wire_depth=wire_depth,
        top_access_h=top_access_h,
        term_strip_w=29.0,
        term_strip_d=5.5,
        visual=visual,
        center=center
    );
}

module shelly_plus_1_mini_mockup(show_details=true, show_wiring_zone=false, wire_depth=16.0, center=false) {
    _shelly_generic_mockup(
        w=35.0, d=29.0, h=16.0,
        chamfer_back=8.5, r_corner=2.0,
        terminal_xs=[7.3, 12.4, 17.5, 22.6, 27.7],
        term_strip_w=29.0,
        term_strip_d=5.5,
        body_color="DodgerBlue",
        show_details=show_details,
        show_wiring_zone=show_wiring_zone,
        wire_depth=wire_depth,
        center=center
    );
}

module shelly_plus_1_mini_cutout(clearance=0.4, wire_clearance_y=16.0, open_top=true, center=false) {
    _shelly_generic_cutout(
        w=35.0, d=29.0, h=16.0,
        chamfer_back=8.5, r_corner=2.0,
        clearance=clearance,
        wire_clearance_y=wire_clearance_y,
        open_top=open_top,
        center=center
    );
}

module shelly_plus_1_mini_holder(wall=2.0, floor_h=2.0, grip_h=11.0, clearance=0.35, clip_lip=0.65, vent_slot=true, center=false) {
    _shelly_generic_holder(
        w=35.0, d=29.0, h=16.0,
        chamfer_back=8.5, r_corner=2.0,
        wall=wall, floor_h=floor_h, grip_h=grip_h,
        clearance=clearance, clip_lip=clip_lip,
        vent_slot=vent_slot, center=center
    );
}

// Convenient aliases for Shelly 1 Mini Gen3 (identical 35 x 29 x 16 mm housing)
module shelly_1_mini_gen3_keepout(wire_depth=16.0, top_access_h=0.0, visual=false, center=false) {
    shelly_plus_1_mini_keepout(wire_depth=wire_depth, top_access_h=top_access_h, visual=visual, center=center);
}
module shelly_1_mini_gen3_mockup(show_details=true, show_wiring_zone=false, wire_depth=16.0, center=false) {
    shelly_plus_1_mini_mockup(show_details=show_details, show_wiring_zone=show_wiring_zone, wire_depth=wire_depth, center=center);
}
module shelly_1_mini_gen3_cutout(clearance=0.4, wire_clearance_y=16.0, open_top=true, center=false) {
    shelly_plus_1_mini_cutout(clearance=clearance, wire_clearance_y=wire_clearance_y, open_top=open_top, center=center);
}
module shelly_1_mini_gen3_holder(wall=2.0, floor_h=2.0, grip_h=11.0, clearance=0.35, clip_lip=0.65, vent_slot=true, center=false) {
    shelly_plus_1_mini_holder(wall=wall, floor_h=floor_h, grip_h=grip_h, clearance=clearance, clip_lip=clip_lip, vent_slot=vent_slot, center=center);
}
