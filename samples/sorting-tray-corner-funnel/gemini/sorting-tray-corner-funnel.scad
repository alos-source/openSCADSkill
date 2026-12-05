// AI Agent: openscad-designer (Gemini 4 Neon)
// Project: sorting-tray-corner-funnel
// Date: 2026-12-05
// User Verification Checklist
// - Geometry reviewed manually: [ ]
// - Render checked in OpenSCAD: [ ]
// - Printed successfully: [ ]
// - Notes: Single-piece support-free sorting tray with corner pouring funnel (zip-bag friendly), optional alignment ridges, and optional 45-deg support-free stacking base.

/* [Render Mode & Part Selector] */
part = "all"; // ["all": Tray View, "print_bed": 3D Print Layout (Z=0), "stacked_preview": Stacked Pair Preview (2 Trays)]

/* [Overall Tray Dimensions] */
tray_width        = 120.0; // [80:5:220]
tray_depth        = 120.0; // [80:5:220]
tray_height       = 18.0;  // [12:2:36]
wall_thickness    = 2.4;   // [1.6:0.4:3.6]
floor_thickness   = 2.4;   // [1.6:0.4:4.0]
corner_radius     = 8.0;   // [3:1:16]

/* [Corner Pouring Funnel] */
spout_length      = 28.0;  // [16:2:50]
spout_tip_width   = 20.0;  // [12:2:42] Outer tip width (default 20mm -> ~15.2mm inner channel for zip bags)
funnel_throat_w   = 42.0;  // [24:2:70] Inner transition flare width at corner
spout_tip_radius  = 2.0;   // [0.5:0.5:4.0]

/* [Inner Floor Chamfer & Optional Alignment Ridges] */
inner_floor_chamfer     = 2.0;   // [0:0.5:4.0] 45-deg inner floor-to-wall bevel for smooth sliding
enable_alignment_ridges = false; // [true, false] Optional low sorting ridges on tray floor
ridge_count             = 4;     // [1:1:10]
ridge_height            = 2.0;   // [1.0:0.5:5.0]
ridge_width             = 2.0;   // [1.6:0.4:3.6]

/* [Optional Support-Free Stackability] */
enable_stacking   = false; // [true, false] Add 45-deg chamfered bottom nesting step
stack_step_height = 2.4;   // [1.6:0.4:4.0]
stack_clearance   = 0.50;  // [0.3:0.1:0.8] Per-side radial clearance when nesting

/* [Hidden] */
$fn = $preview ? 32 : 64;
eps = 0.2;

// Derived funnel geometry (front-right corner at [tray_width, 0], pointing along +45 deg into +X, -Y)
// Rotate -45 deg around Z maps local +X -> (+cos45, -sin45) = front-right outward diagonal!
spout_angle       = -45.0;
spout_inner_tip_w = max(4.0, spout_tip_width - 2 * wall_thickness);
stack_inset       = wall_thickness + stack_clearance;

// ============================================================
// 2D PROFILE HELPERS
// ============================================================

// Main tray outer 2D silhouette + seamlessly blended corner funnel (zero protruding ears)
module tray_outer_2d() {
    r          = min(corner_radius, tray_width / 4, tray_depth / 4);
    throat_leg = min(funnel_throat_w / sqrt(2), min(tray_width, tray_depth) * 0.45);
    c45        = cos(45);
    tip_r      = min(spout_tip_radius, spout_tip_width / 2 - 0.5);
    blend_r    = 4.0; // smooth concave fillet where funnel meets tray walls

    // Spout tip center along -45 deg diagonal from corner [tray_width, 0]
    tip_cx = tray_width + spout_length * c45;
    tip_cy = -spout_length * c45;
    hw     = spout_tip_width / 2;

    offset(r = -blend_r)
        offset(r = blend_r)
            union() {
                // 1. Main rectangular body with rounded non-funnel corners
                hull() {
                    translate([r, r])                           circle(r = r); // front-left
                    translate([r, tray_depth - r])              circle(r = r); // back-left
                    translate([tray_width - r, tray_depth - r]) circle(r = r); // back-right
                    // Front-right interior anchor (blends cleanly into funnel)
                    translate([tray_width - throat_leg, throat_leg]) circle(r = 1.0);
                    translate([tray_width - throat_leg, 0.5])        circle(r = 0.5);
                    translate([tray_width - 0.5, throat_leg])        circle(r = 0.5);
                }

                // 2. Tangent tapered corner funnel starting flush on front wall (Y=0) & right wall (X=W)
                hull() {
                    // Flush wall transition anchors
                    translate([tray_width - throat_leg, 0.5]) circle(r = 0.5);
                    translate([tray_width - 0.5, throat_leg]) circle(r = 0.5);
                    translate([tray_width - throat_leg, throat_leg]) circle(r = 1.0);

                    // Rounded spout tip corners
                    translate([tip_cx - hw * c45 - tip_r * c45, tip_cy - hw * c45 + tip_r * c45]) circle(r = tip_r);
                    translate([tip_cx + hw * c45 - tip_r * c45, tip_cy + hw * c45 + tip_r * c45]) circle(r = tip_r);
                }
            }
}

// Open-ended inner cavity 2D profile (uniform wall_thickness everywhere + open spout mouth)
module tray_inner_2d(extra_inset = 0.0) {
    c45        = cos(45);
    tip_open_w = max(2.0, spout_inner_tip_w - 2 * extra_inset);
    tip_cx     = tray_width + spout_length * c45;
    tip_cy     = -spout_length * c45;

    union() {
        // Uniformly offset inner tray & funnel cavity
        offset(r = -(wall_thickness + extra_inset))
            tray_outer_2d();

        // Full-pass open spout exit channel cutting cleanly through the tip wall
        translate([tip_cx, tip_cy])
            rotate([0, 0, spout_angle])
                translate([-(wall_thickness + 4.0), -tip_open_w / 2])
                    square([wall_thickness + 10.0, tip_open_w]);
    }
}

// ============================================================
// MAIN TRAY MODULE (100% FLAT ON Z=0, 100% SUPPORT-FREE)
// ============================================================
module sorting_tray() {
    r = min(corner_radius, tray_width / 4, tray_depth / 4);
    chamfer_h = min(inner_floor_chamfer, (tray_height - floor_thickness) * 0.4);
    // Keep stacking transition strictly below tray_height with 45-deg flare
    eff_stack_inset = enable_stacking ? min(stack_inset, (tray_height - stack_step_height - 4.0)) : 0;

    union() {
        difference() {
            // 1. Outer Solid Shell
            if (enable_stacking) {
                union() {
                    // Bottom nesting step (100% flat on Z=0, inset by wall_thickness + clearance)
                    linear_extrude(height = stack_step_height)
                        offset(r = -eff_stack_inset)
                            tray_outer_2d();

                    // Exact 45-deg support-free concave-safe flare from nesting base to full outer wall
                    flare_steps = 10;
                    step_dz = eff_stack_inset / flare_steps;
                    for (i = [0 : flare_steps - 1]) {
                        t = (i + 1) / flare_steps;
                        translate([0, 0, stack_step_height + i * step_dz - 0.02])
                            linear_extrude(height = step_dz + 0.04)
                                offset(r = -eff_stack_inset * (1 - t))
                                    tray_outer_2d();
                    }

                    // Upper vertical outer wall
                    translate([0, 0, stack_step_height + eff_stack_inset - 0.02])
                        linear_extrude(height = tray_height - (stack_step_height + eff_stack_inset) + 0.02)
                            tray_outer_2d();
                }
            } else {
                // Simple 100% flat-bottom vertical shell from Z=0 to tray_height
                linear_extrude(height = tray_height)
                    tray_outer_2d();
            }

            // 2. Inner Sorting Cavity + Open Funnel Channel
            if (chamfer_h > 0.1) {
                // Lower 45-deg concave-safe chamfered floor-to-wall transition (solid from below -> 0 overhang)
                chamfer_steps = 8;
                c_dz = chamfer_h / chamfer_steps;
                for (i = [0 : chamfer_steps - 1]) {
                    t = i / chamfer_steps;
                    translate([0, 0, floor_thickness + i * c_dz - 0.02])
                        linear_extrude(height = c_dz + 0.04)
                            tray_inner_2d(extra_inset = chamfer_h * (1 - t));
                }

                // Upper vertical inner cavity (extends past tray_height by eps for clean top rim)
                translate([0, 0, floor_thickness + chamfer_h - 0.05])
                    linear_extrude(height = tray_height - floor_thickness - chamfer_h + eps + 0.05)
                        tray_inner_2d(extra_inset = 0.0);
            } else {
                translate([0, 0, floor_thickness])
                    linear_extrude(height = tray_height - floor_thickness + eps)
                        tray_inner_2d(extra_inset = 0.0);
            }
        }

        // 3. Optional Low Alignment Ridges on Tray Floor (stop well clear of funnel throat)
        if (enable_alignment_ridges && ridge_count > 0) {
            usable_y = tray_depth - 2 * (wall_thickness + corner_radius + 4.0);
            spacing  = usable_y / (ridge_count + 1);
            // Ridges run along X, stopping short of the front-right funnel zone
            ridge_x_start = wall_thickness + corner_radius + 4.0;
            ridge_x_end   = tray_width - wall_thickness - funnel_throat_w * 0.65;
            ridge_len     = max(15.0, ridge_x_end - ridge_x_start);

            intersection() {
                // Clip safely inside inner tray cavity
                translate([0, 0, floor_thickness - 0.1])
                    linear_extrude(height = ridge_height + 0.2)
                        tray_inner_2d(extra_inset = chamfer_h + 2.0);

                for (i = [1 : ridge_count]) {
                    ry = wall_thickness + corner_radius + 4.0 + i * spacing;
                    translate([ridge_x_start, ry, floor_thickness - 0.1])
                        rotate([90, 0, 90])
                            linear_extrude(height = ridge_len)
                                // Triangular/trapezoidal 45-deg profile so parts don't snag
                                polygon(points = [
                                    [-ridge_width / 2, 0],
                                    [ ridge_width / 2, 0],
                                    [ ridge_width / 4, ridge_height + 0.1],
                                    [-ridge_width / 4, ridge_height + 0.1]
                                ]);
                }
            }
        }
    }
}

// ============================================================
// RENDER MODE DISPATCHER
// ============================================================
if (part == "all" || part == "print_bed") {
    color("Teal") sorting_tray();
}
else if (part == "stacked_preview") {
    color("Teal")      sorting_tray();
    color("SteelBlue") translate([0, 0, tray_height - stack_step_height]) sorting_tray();
}
