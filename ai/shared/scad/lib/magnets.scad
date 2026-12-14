// OpenSCAD Shared Library: Neodymium Magnets (Disc & Bar)
// AI Agent: Antigravity
// Date: 2026-12-14
//
// Coordinate Convention:
// - All magnet mockups, pockets, and bosses are centered on X=0, Y=0 and rest flat on Z=0.
// - Pocket cutters extend slightly above their nominal height (extra_top) for clean boolean subtractions.
// - Standard disc sizes [Diameter, Height] (mm):
//   "5x2", "6x2", "6x3", "8x2", "8x3", "10x2", "10x3", "12x3", "15x3", "20x3"
// - Standard bar sizes [Length, Width, Height] (mm):
//   "10x5x2", "20x5x2", "20x10x2", "20x10x3", "30x10x3"

// ==========================================
// 1. DISC MAGNETS
// ==========================================

function magnet_disc_dims(type="6x3") =
    type == "5x2"  ? [ 5.0, 2.0] :
    type == "6x2"  ? [ 6.0, 2.0] :
    type == "6x3"  ? [ 6.0, 3.0] :
    type == "8x2"  ? [ 8.0, 2.0] :
    type == "8x3"  ? [ 8.0, 3.0] :
    type == "10x2" ? [10.0, 2.0] :
    type == "10x3" ? [10.0, 3.0] :
    type == "12x3" ? [12.0, 3.0] :
    type == "15x3" ? [15.0, 3.0] :
    type == "20x3" ? [20.0, 3.0] :
    undef;

function magnet_disc_d(type="6x3") = magnet_disc_dims(type)[0];
function magnet_disc_h(type="6x3") = magnet_disc_dims(type)[1];

// Metallic nickel-plated disc magnet reference mockup resting flat on Z = 0
module magnet_disc_mockup(type="6x3", d=0, h=0) {
    $fn = $preview ? 28 : 56;
    dims = (d > 0 && h > 0) ? [d, h] : magnet_disc_dims(type);
    assert(!is_undef(dims), str("Unknown disc magnet type: ", type));

    r  = dims[0] / 2;
    mh = dims[1];
    ch = min(0.25, mh * 0.15, r * 0.15);

    color("LightSteelBlue")
        rotate_extrude()
            polygon([
                [0, 0],
                [r - ch, 0],
                [r, ch],
                [r, mh - ch],
                [r - ch, mh],
                [0, mh]
            ]);
}

// Negative disc magnet pocket cutter resting with seat floor at Z = 0.
// - captive=false: open press-fit pocket with 45-deg top lead-in chamfer + optional bottom punch/glue hole
// - captive=true:  sealed internal cavity for slicer pause-at-layer insertion (leaves cover_h skin above magnet)
module magnet_disc_pocket(
    type="6x3",
    d=0,
    h=0,
    clearance=0.20,
    depth_extra=0.20,
    extra_top=0.20,
    lead_in=0.35,
    push_hole_d=0.0,
    push_depth=5.0,
    captive=false
) {
    $fn = $preview ? 28 : 56;
    dims = (d > 0 && h > 0) ? [d, h] : magnet_disc_dims(type);
    assert(!is_undef(dims), str("Unknown disc magnet type: ", type));

    pr    = (dims[0] + clearance) / 2;
    ph    = dims[1] + depth_extra;
    pr_lo = push_hole_d > 0 ? push_hole_d / 2 : 0;

    if (captive) {
        // Closed internal pocket (place at Z = top_z - cover_h - ph)
        // Slight extra Z clearance (0.3-0.4 mm total) ensures nozzle never strikes magnet during resume
        cylinder(h=ph, r=pr);
    } else {
        eff_lead = min(lead_in, ph * 0.35);
        top_z    = ph + extra_top;
        top_r    = pr + (eff_lead > 0 ? (eff_lead + extra_top) : 0);

        rotate_extrude()
            polygon(
                pr_lo > 0 && push_depth > 0 ? [
                    [0, -push_depth],
                    [pr_lo, -push_depth],
                    [pr_lo, 0],
                    [pr, 0],
                    [pr, ph - eff_lead],
                    [top_r, top_z],
                    [0, top_z]
                ] : [
                    [0, 0],
                    [pr, 0],
                    [pr, ph - eff_lead],
                    [top_r, top_z],
                    [0, top_z]
                ]
            );
    }
}

// Ready-to-print circular disc magnet cup/boss resting flat on Z = 0
module magnet_disc_boss(
    type="6x3",
    d=0,
    h=0,
    wall=2.0,
    floor_h=1.2,
    clearance=0.20,
    depth_extra=0.10,
    lead_in=0.35,
    push_hole_d=2.0,
    bottom_chamfer=0.3
) {
    $fn = $preview ? 28 : 56;
    dims = (d > 0 && h > 0) ? [d, h] : magnet_disc_dims(type);
    assert(!is_undef(dims), str("Unknown disc magnet type: ", type));

    pr      = (dims[0] + clearance) / 2;
    ph      = dims[1] + depth_extra;
    outer_r = pr + wall;
    total_h = floor_h + ph;
    eff_ch  = min(bottom_chamfer, floor_h * 0.4, wall * 0.4);
    eff_ld  = min(lead_in, ph * 0.35, wall * 0.5);
    bore_r  = push_hole_d > 0 ? min(push_hole_d / 2, pr - 0.8) : 0;

    rotate_extrude()
        polygon(
            bore_r > 0 ? [
                [bore_r, 0],
                [outer_r - eff_ch, 0],
                [outer_r, eff_ch],
                [outer_r, total_h],
                [pr + eff_ld, total_h],
                [pr, total_h - eff_ld],
                [pr, floor_h],
                [bore_r, floor_h]
            ] : [
                [0, 0],
                [outer_r - eff_ch, 0],
                [outer_r, eff_ch],
                [outer_r, total_h],
                [pr + eff_ld, total_h],
                [pr, total_h - eff_ld],
                [pr, floor_h],
                [0, floor_h]
            ]
        );
}

// ==========================================
// 2. BAR / RECTANGULAR MAGNETS
// ==========================================

function magnet_bar_dims(type="20x10x3") =
    type == "10x5x2"  ? [10.0,  5.0, 2.0] :
    type == "20x5x2"  ? [20.0,  5.0, 2.0] :
    type == "20x10x2" ? [20.0, 10.0, 2.0] :
    type == "20x10x3" ? [20.0, 10.0, 3.0] :
    type == "30x10x3" ? [30.0, 10.0, 3.0] :
    undef;

function magnet_bar_l(type="20x10x3") = magnet_bar_dims(type)[0];
function magnet_bar_w(type="20x10x3") = magnet_bar_dims(type)[1];
function magnet_bar_h(type="20x10x3") = magnet_bar_dims(type)[2];

// Metallic bar magnet reference mockup centered on X=0, Y=0, resting flat on Z = 0
module magnet_bar_mockup(type="20x10x3", l=0, w=0, h=0) {
    dims = (l > 0 && w > 0 && h > 0) ? [l, w, h] : magnet_bar_dims(type);
    assert(!is_undef(dims), str("Unknown bar magnet type: ", type));

    color("LightSteelBlue")
        translate([-dims[0] / 2, -dims[1] / 2, 0])
            cube([dims[0], dims[1], dims[2]]);
}

// Negative bar magnet pocket cutter centered on X=0, Y=0 with seat floor at Z = 0.
// Includes tiny corner relief cylinders (dogbone relief) so sharp magnet corners never bind in FDM prints.
module magnet_bar_pocket(
    type="20x10x3",
    l=0,
    w=0,
    h=0,
    clearance=0.25,
    depth_extra=0.20,
    extra_top=0.20,
    corner_relief_r=0.45,
    push_hole_d=0.0,
    push_depth=5.0
) {
    $fn = $preview ? 20 : 40;
    dims = (l > 0 && w > 0 && h > 0) ? [l, w, h] : magnet_bar_dims(type);
    assert(!is_undef(dims), str("Unknown bar magnet type: ", type));

    pl = dims[0] + clearance;
    pw = dims[1] + clearance;
    ph = dims[2] + depth_extra + extra_top;

    union() {
        linear_extrude(height=ph) {
            square([pl, pw], center=true);
            if (corner_relief_r > 0) {
                for (sx = [-1, 1], sy = [-1, 1]) {
                    translate([sx * (pl / 2 - corner_relief_r * 0.45), sy * (pw / 2 - corner_relief_r * 0.45)])
                        circle(r=corner_relief_r);
                }
            }
        }
        if (push_hole_d > 0 && push_depth > 0) {
            translate([0, 0, -push_depth])
                cylinder(h=push_depth + 0.1, d=push_hole_d);
        }
    }
}
