// OpenSCAD Shared Library: WAGO Splicing Connector Reference Models, Cutouts, Keep-Out Zones & Holders
// AI Agent: Antigravity
// Date: 2026-12-14
//
// Coordinate Convention:
// - Origin at (0, 0, 0) by default (matching boards.scad); pass center=true to center X/Y while keeping Z >= 0.
// - X = Width (scales with number of ways)
// - Y = Depth (wire entry along -Y for 221-41x & 2273-20x; both -Y and +Y for 221-2411 inline)
// - Z = Height (rests flat on Z = 0, levers on +Z)
//
// Verified Official WAGO Datasheet Dimensions (W x D x H):
// - WAGO 221-412 (2-way lever, 4 mm2) : 13.1 x 18.6 x 8.3 mm
// - WAGO 221-413 (3-way lever, 4 mm2) : 18.7 x 18.6 x 8.3 mm
// - WAGO 221-415 (5-way lever, 4 mm2) : 29.9 x 18.6 x 8.3 mm
// - WAGO 221-2411 (2-way inline lever):  8.1 x 35.5 x 8.9 mm
// - WAGO 2273-202 (2-way push-wire)   : 10.0 x 16.7 x 5.8 mm
// - WAGO 2273-203 (3-way push-wire)   : 14.0 x 16.7 x 5.8 mm
// - WAGO 2273-204 (4-way push-wire)   : 18.0 x 16.7 x 5.8 mm
// - WAGO 2273-205 (5-way push-wire)   : 22.0 x 16.7 x 5.8 mm

// ==========================================
// 1. WAGO 221-41x SERIES (4 mm2 LEVER)
// ==========================================

function wago_221_width(ways=3) =
    ways == 2 ? 13.1 :
    ways == 3 ? 18.7 :
    ways == 5 ? 29.9 :
    13.1 + (ways - 2) * 5.6;

function wago_221_dims(ways=3) = [wago_221_width(ways), 18.6, 8.3];

module wago_221_keepout(ways=3, wire_depth=16.0, lever_swing_h=0.0, visual=false, center=false) {
    w = wago_221_width(ways);
    d = 18.6;
    h = 8.3;
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;

    module _zones() {
        translate([tx, ty, 0]) {
            if (wire_depth > 0) {
                translate([0, -wire_depth, 0])
                    cube([w, wire_depth, h]);
            }
            if (lever_swing_h > 0) {
                translate([0, 0, h])
                    cube([w, d, lever_swing_h]);
            }
        }
    }

    if (visual) {
        color([0.95, 0.25, 0.25, 0.22]) _zones();
    } else {
        _zones();
    }
}

module wago_221_mockup(ways=3, levers_open=false, show_wiring_zone=false, wire_depth=16.0, center=false) {
    $fn = $preview ? 16 : 32;
    w = wago_221_width(ways);
    d = 18.6;
    h = 8.3;
    pitch = 5.6;
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;

    translate([tx, ty, 0]) {
        // Translucent polycarbonate housing
        color([0.82, 0.85, 0.88, 0.65])
            difference() {
                cube([w, d, h - 1.6]);
                // Wire entry ports along front (-Y)
                span = (ways - 1) * pitch;
                x0 = (w - span) / 2;
                for (i = [0 : ways - 1]) {
                    translate([x0 + i * pitch, -0.2, 3.2])
                        rotate([-90, 0, 0]) cylinder(h=6.0, d=3.6);
                }
            }

        // Characteristic WAGO orange operating levers on top
        span = (ways - 1) * pitch;
        x0 = (w - span) / 2;
        color("DarkOrange")
            for (i = [0 : ways - 1]) {
                translate([x0 + i * pitch - 2.1, 2.2, h - 1.6])
                    if (levers_open) {
                        // Swung open 90 deg around hinge near Y = 2.2
                        translate([0, 1.5, 0])
                            rotate([90, 0, 0])
                                cube([4.2, 13.5, 1.6]);
                    } else {
                        cube([4.2, 14.8, 1.6]);
                    }
            }
    }

    if (show_wiring_zone) {
        wago_221_keepout(ways=ways, wire_depth=wire_depth, lever_swing_h=0.0, visual=true, center=center);
    }
}

module wago_221_cutout(ways=3, clearance=0.3, wire_clearance_y=16.0, lever_clearance_z=0.0, center=false) {
    w = wago_221_width(ways);
    d = 18.6;
    h = 8.3;
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;

    translate([tx, ty, 0]) {
        // Main housing pocket
        translate([-clearance, -clearance, -0.05])
            cube([w + 2 * clearance, d + 2 * clearance, h + clearance + lever_clearance_z + 0.05]);
        // Wire entry channel along -Y
        if (wire_clearance_y > 0) {
            translate([-clearance, -clearance - wire_clearance_y, 0.5])
                cube([w + 2 * clearance, wire_clearance_y + clearance + 1.0, h - 0.5 + clearance]);
        }
    }
}

module wago_221_holder(ways=3, wall=1.8, floor_h=1.6, clearance=0.25, clip_lip=0.35, center=false) {
    w = wago_221_width(ways);
    d = 18.6;
    // Walls stop flush with the 6.5 mm polycarbonate body so orange levers sit completely proud & accessible
    body_grip_h = 6.5;
    inner_w = w + 2 * clearance;
    inner_d = d + 2 * clearance;
    outer_w = inner_w + 2 * wall;
    outer_d = inner_d + wall;  // Open front (-Y) for wire entry, solid rear stop (+Y)
    total_h = floor_h + body_grip_h;

    tx = center ? -outer_w / 2 : 0;
    ty = center ? -outer_d / 2 : 0;

    translate([tx, ty, 0]) {
        difference() {
            cube([outer_w, outer_d, total_h]);
            // Open-front slot for connector body
            translate([wall, -0.1, floor_h])
                cube([inner_w, inner_d + 0.1, total_h]);
        }

        // Flush-height 45-degree retention ribs tucked cleanly inside the 6.5 mm wall height
        if (clip_lip > 0) {
            rib_len = inner_d * 0.60;
            rib_y = inner_d * 0.22;
            bead_h = 2 * clip_lip + 0.4;
            translate([wall, rib_y, total_h - bead_h])
                rotate([-90, 0, 0])
                    linear_extrude(height=rib_len)
                        polygon(points=[
                            [-0.2, 0],
                            [0, 0],
                            [clip_lip, -clip_lip],
                            [clip_lip, -(clip_lip + 0.4)],
                            [0, -bead_h],
                            [-0.2, -bead_h]
                        ]);
            translate([outer_w - wall, rib_y, total_h - bead_h])
                mirror([1, 0, 0])
                    rotate([-90, 0, 0])
                        linear_extrude(height=rib_len)
                            polygon(points=[
                                [-0.2, 0],
                                [0, 0],
                                [clip_lip, -clip_lip],
                                [clip_lip, -(clip_lip + 0.4)],
                                [0, -bead_h],
                                [-0.2, -bead_h]
                            ]);
        }
    }
}

// ==========================================
// 2. WAGO 221-2411 (INLINE 2-WAY LEVER)
// ==========================================
// Datasheet: 8.1 x 35.5 x 8.9 mm (wires enter at BOTH -Y and +Y)

function wago_221_2411_dims() = [8.1, 35.5, 8.9];

module wago_221_2411_keepout(wire_depth=14.0, lever_swing_h=0.0, visual=false, center=false) {
    w = 8.1;
    d = 35.5;
    h = 8.9;
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;

    module _zones() {
        translate([tx, ty, 0]) {
            if (wire_depth > 0) {
                // Wire keep-out at BOTH ends (-Y and +Y)
                translate([0, -wire_depth, 0]) cube([w, wire_depth, h]);
                translate([0, d, 0])           cube([w, wire_depth, h]);
            }
            if (lever_swing_h > 0) {
                translate([0, 0, h]) cube([w, d, lever_swing_h]);
            }
        }
    }

    if (visual) {
        color([0.95, 0.25, 0.25, 0.22]) _zones();
    } else {
        _zones();
    }
}

module wago_221_2411_mockup(levers_open=false, show_wiring_zone=false, wire_depth=14.0, center=false) {
    $fn = $preview ? 16 : 32;
    w = 8.1;
    d = 35.5;
    h = 8.9;
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;

    translate([tx, ty, 0]) {
        color([0.82, 0.85, 0.88, 0.65])
            difference() {
                cube([w, d, h - 1.6]);
                // Pass-through wire holes at both ends
                translate([w / 2, -0.2, 3.6]) rotate([-90, 0, 0]) cylinder(h=6.0, d=3.6);
                translate([w / 2, d - 5.8, 3.6]) rotate([-90, 0, 0]) cylinder(h=6.0, d=3.6);
            }

        // Opposing orange levers on top
        color("DarkOrange") {
            // Front lever
            translate([1.4, 2.0, h - 1.6])
                if (levers_open) {
                    translate([0, 12.0, 0]) rotate([-90, 0, 0]) cube([w - 2.8, 12.0, 1.6]);
                } else {
                    cube([w - 2.8, 13.0, 1.6]);
                }
            // Rear lever
            translate([1.4, d - 15.0, h - 1.6])
                if (levers_open) {
                    rotate([90, 0, 0]) cube([w - 2.8, 12.0, 1.6]);
                } else {
                    cube([w - 2.8, 13.0, 1.6]);
                }
        }
    }

    if (show_wiring_zone) {
        wago_221_2411_keepout(wire_depth=wire_depth, lever_swing_h=0.0, visual=true, center=center);
    }
}

module wago_221_2411_cutout(clearance=0.3, wire_clearance_y=14.0, lever_clearance_z=0.0, center=false) {
    w = 8.1;
    d = 35.5;
    h = 8.9;
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;

    translate([tx, ty, 0]) {
        translate([-clearance, -clearance, -0.05])
            cube([w + 2 * clearance, d + 2 * clearance, h + clearance + lever_clearance_z + 0.05]);
        if (wire_clearance_y > 0) {
            // Wire clearance at BOTH ends (-Y and +Y)
            translate([-clearance, -clearance - wire_clearance_y, 0.5])
                cube([w + 2 * clearance, d + 2 * (clearance + wire_clearance_y), h - 0.5 + clearance]);
        }
    }
}

module wago_221_2411_holder(wall=1.8, floor_h=1.6, clearance=0.25, clip_lip=0.35, center=false) {
    w = 8.1;
    d = 35.5;
    // Flush with 7.0 mm polycarbonate body so opposing orange levers sit completely proud
    body_grip_h = 7.0;
    inner_w = w + 2 * clearance;
    inner_d = d + 2 * clearance;
    outer_w = inner_w + 2 * wall;
    outer_d = inner_d;  // Open at BOTH -Y and +Y for inline wires
    total_h = floor_h + body_grip_h;

    tx = center ? -outer_w / 2 : 0;
    ty = center ? -outer_d / 2 : 0;

    translate([tx, ty, 0]) {
        difference() {
            cube([outer_w, outer_d, total_h]);
            translate([wall, -0.1, floor_h])
                cube([inner_w, outer_d + 0.2, total_h]);
        }
        // Center retention lips tucked flush inside wall height
        if (clip_lip > 0) {
            rib_len = outer_d * 0.45;
            rib_y = (outer_d - rib_len) / 2;
            bead_h = 2 * clip_lip + 0.4;
            translate([wall, rib_y, total_h - bead_h])
                rotate([-90, 0, 0])
                    linear_extrude(height=rib_len)
                        polygon(points=[
                            [-0.2, 0],
                            [0, 0],
                            [clip_lip, -clip_lip],
                            [clip_lip, -(clip_lip + 0.4)],
                            [0, -bead_h],
                            [-0.2, -bead_h]
                        ]);
            translate([outer_w - wall, rib_y, total_h - bead_h])
                mirror([1, 0, 0])
                    rotate([-90, 0, 0])
                        linear_extrude(height=rib_len)
                            polygon(points=[
                                [-0.2, 0],
                                [0, 0],
                                [clip_lip, -clip_lip],
                                [clip_lip, -(clip_lip + 0.4)],
                                [0, -bead_h],
                                [-0.2, -bead_h]
                            ]);
        }
    }
}

// ==========================================
// 3. WAGO 2273-20x SERIES (COMPACT PUSH WIRE)
// ==========================================
// Datasheet: W = 10/14/18/22 mm (2/3/4/5-way), D = 16.7 mm, H = 5.8 mm

function wago_2273_width(ways=3) =
    ways == 2 ? 10.0 :
    ways == 3 ? 14.0 :
    ways == 4 ? 18.0 :
    ways == 5 ? 22.0 :
    10.0 + (ways - 2) * 4.0;

function wago_2273_dims(ways=3) = [wago_2273_width(ways), 16.7, 5.8];

function _wago_2273_color(ways) =
    ways == 2 ? "WhiteSmoke" :
    ways == 3 ? "DarkOrange" :
    ways == 4 ? "Crimson" :
    ways == 5 ? "Gold" :
    "LightGray";

module wago_2273_keepout(ways=3, wire_depth=16.0, visual=false, center=false) {
    w = wago_2273_width(ways);
    d = 16.7;
    h = 5.8;
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;

    module _zones() {
        translate([tx, ty, 0]) {
            if (wire_depth > 0) {
                translate([0, -wire_depth, 0])
                    cube([w, wire_depth, h]);
            }
        }
    }

    if (visual) {
        color([0.95, 0.25, 0.25, 0.22]) _zones();
    } else {
        _zones();
    }
}

module wago_2273_mockup(ways=3, show_wiring_zone=false, wire_depth=16.0, center=false) {
    $fn = $preview ? 16 : 32;
    w = wago_2273_width(ways);
    d = 16.7;
    h = 5.8;
    pitch = 4.0;
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;

    translate([tx, ty, 0]) {
        // Color-coded front wire-entry cap
        color(_wago_2273_color(ways))
            difference() {
                cube([w, 3.5, h]);
                span = (ways - 1) * pitch;
                x0 = (w - span) / 2;
                for (i = [0 : ways - 1]) {
                    translate([x0 + i * pitch, -0.2, h / 2])
                        rotate([-90, 0, 0]) cylinder(h=4.0, d=2.4);
                }
            }
        // Transparent polycarbonate rear housing
        color([0.82, 0.85, 0.88, 0.65])
            translate([0, 3.5, 0])
                cube([w, d - 3.5, h]);
    }

    if (show_wiring_zone) {
        wago_2273_keepout(ways=ways, wire_depth=wire_depth, visual=true, center=center);
    }
}

module wago_2273_cutout(ways=3, clearance=0.3, wire_clearance_y=16.0, center=false) {
    w = wago_2273_width(ways);
    d = 16.7;
    h = 5.8;
    tx = center ? -w / 2 : 0;
    ty = center ? -d / 2 : 0;

    translate([tx, ty, 0]) {
        translate([-clearance, -clearance, -0.05])
            cube([w + 2 * clearance, d + 2 * clearance, h + clearance + 0.05]);
        if (wire_clearance_y > 0) {
            translate([-clearance, -clearance - wire_clearance_y, 0.4])
                cube([w + 2 * clearance, wire_clearance_y + clearance + 1.0, h - 0.4 + clearance]);
        }
    }
}

module wago_2273_holder(ways=3, wall=1.6, floor_h=1.6, clearance=0.25, clip_lip=0.35, center=false) {
    w = wago_2273_width(ways);
    d = 16.7;
    h = 5.8;
    inner_w = w + 2 * clearance;
    inner_d = d + 2 * clearance;
    outer_w = inner_w + 2 * wall;
    outer_d = inner_d + wall;
    // Flush with 5.8 mm connector top (7.4 mm total height)
    total_h = floor_h + h;

    tx = center ? -outer_w / 2 : 0;
    ty = center ? -outer_d / 2 : 0;

    translate([tx, ty, 0]) {
        difference() {
            cube([outer_w, outer_d, total_h]);
            translate([wall, -0.1, floor_h])
                cube([inner_w, inner_d + 0.1, total_h]);
        }
        // Subtle 45-degree retention beads tucked cleanly inside the 5.8 mm wall height
        if (clip_lip > 0) {
            rib_len = inner_d * 0.60;
            rib_y = inner_d * 0.22;
            bead_h = 2 * clip_lip + 0.3;
            translate([wall, rib_y, total_h - bead_h])
                rotate([-90, 0, 0])
                    linear_extrude(height=rib_len)
                        polygon(points=[
                            [-0.2, 0],
                            [0, 0],
                            [clip_lip, -clip_lip],
                            [clip_lip, -(clip_lip + 0.3)],
                            [0, -bead_h],
                            [-0.2, -bead_h]
                        ]);
            translate([outer_w - wall, rib_y, total_h - bead_h])
                mirror([1, 0, 0])
                    rotate([-90, 0, 0])
                        linear_extrude(height=rib_len)
                            polygon(points=[
                                [-0.2, 0],
                                [0, 0],
                                [clip_lip, -clip_lip],
                                [clip_lip, -(clip_lip + 0.3)],
                                [0, -bead_h],
                                [-0.2, -bead_h]
                            ]);
        }
    }
}
