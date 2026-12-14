// OpenSCAD Shared Library: Mechanical Components (ISO Ball Bearings & DIN Washers)
// AI Agent: Antigravity
// Date: 2026-12-14
//
// Coordinate Convention:
// - All bearings, pockets, housings, posts, and washers are centered on X=0, Y=0 and rest flat on Z=0.
// - Pocket / recess cutters extend slightly past Z=0 or top surface (0.1 mm) for clean boolean subtractions.
//
// Verified ISO 15 / DIN 625 Deep-Groove Ball Bearing Dimensions [ID, OD, Width] (mm):
// - 693ZZ :  3 x  8 x 4 mm
// - 623ZZ :  3 x 10 x 4 mm
// - 624ZZ :  4 x 13 x 5 mm
// - 685ZZ :  5 x 11 x 5 mm
// - 625ZZ :  5 x 16 x 5 mm
// - 687ZZ :  7 x 14 x 5 mm
// - 627ZZ :  7 x 22 x 7 mm
// - 608ZZ :  8 x 22 x 7 mm
//
// Verified Metric Washer Dimensions [ID, OD, Thickness] (mm):
// - DIN 125 / ISO 7089 : M2, M2.5, M3, M4, M5, M6, M8
// - DIN 9021 (Fender)  : M3, M4, M5, M6, M8

// ==========================================
// 1. DEEP-GROOVE BALL BEARINGS (ISO 15)
// ==========================================

function bearing_dims(type="608ZZ") =
    type == "693ZZ" ? [3.0,  8.0, 4.0] :
    type == "623ZZ" ? [3.0, 10.0, 4.0] :
    type == "624ZZ" ? [4.0, 13.0, 5.0] :
    type == "685ZZ" ? [5.0, 11.0, 5.0] :
    type == "625ZZ" ? [5.0, 16.0, 5.0] :
    type == "687ZZ" ? [7.0, 14.0, 5.0] :
    type == "627ZZ" ? [7.0, 22.0, 7.0] :
    type == "608ZZ" ? [8.0, 22.0, 7.0] :
    undef;

function bearing_id(type="608ZZ")    = bearing_dims(type)[0];
function bearing_od(type="608ZZ")    = bearing_dims(type)[1];
function bearing_width(type="608ZZ") = bearing_dims(type)[2];

// Outer-race shoulder bore diameter: supports outer race while clearing inner race & shields
function bearing_shoulder_bore_d(type="608ZZ") =
    let(
        id = bearing_id(type),
        od = bearing_od(type),
        shoulder_radial = max(0.8, min(1.8, (od - id) * 0.18))
    )
    od - 2 * shoulder_radial;

// Inner-race spacer collar diameter: contacts ONLY the inner race so outer race spins freely
function bearing_inner_collar_d(type="608ZZ") =
    let(
        id = bearing_id(type),
        od = bearing_od(type),
        collar_radial = max(0.8, min(1.6, (od - id) * 0.16))
    )
    id + 2 * collar_radial;

// Realistic metallic reference mockup resting flat on Z = 0
module bearing_mockup(type="608ZZ") {
    $fn = $preview ? 32 : 64;
    dims = bearing_dims(type);
    assert(!is_undef(dims), str("Unknown bearing type: ", type));
    id = dims[0];
    od = dims[1];
    w  = dims[2];

    ring_t = max(0.7, (od - id) * 0.16);
    shield_inset = min(0.6, w * 0.14);

    // Outer race (bright steel)
    color("Silver")
        difference() {
            cylinder(h=w, d=od);
            translate([0, 0, -0.1]) cylinder(h=w + 0.2, d=od - 2 * ring_t);
        }

    // Inner race (bright steel)
    color("Silver")
        difference() {
            cylinder(h=w, d=id + 2 * ring_t);
            translate([0, 0, -0.1]) cylinder(h=w + 0.2, d=id);
        }

    // Recessed ZZ metal shields (darker brushed steel)
    color("SlateGray")
        translate([0, 0, shield_inset])
            difference() {
                cylinder(h=w - 2 * shield_inset, d=od - 2 * ring_t + 0.1);
                translate([0, 0, -0.1]) cylinder(h=w, d=id + 2 * ring_t - 0.1);
            }
}

// Negative bearing press-fit pocket cutter.
// Place at Z = seat_z (where the bottom of the bearing rests):
// - Cuts main OD pocket upward by (width + extra_top)
// - Adds 45-deg top lead-in chamfer for smooth FDM insertion
// - Optionally cuts stepped inner-race clearance bore downward through floor (through_bore=true)
module bearing_pocket(
    type="608ZZ",
    clearance=0.20,
    extra_top=0.2,
    lead_in=0.4,
    through_bore=true,
    through_depth=10.0
) {
    $fn = $preview ? 32 : 64;
    dims = bearing_dims(type);
    assert(!is_undef(dims), str("Unknown bearing type: ", type));
    od = dims[1];
    w  = dims[2];
    pocket_r = (od + clearance) / 2;
    bore_r   = bearing_shoulder_bore_d(type) / 2;
    eff_lead = min(lead_in, w * 0.4);
    top_z    = w + extra_top;
    top_r    = pocket_r + (eff_lead > 0 ? (eff_lead + extra_top) : 0);

    // Single rotate_extrude profile avoids coplanar union seams between bore, pocket, and chamfer
    rotate_extrude()
        polygon(
            through_bore && through_depth > 0 ? [
                [0, -through_depth],
                [bore_r, -through_depth],
                [bore_r, 0],
                [pocket_r, 0],
                [pocket_r, w - eff_lead],
                [top_r, top_z],
                [0, top_z]
            ] : [
                [0, 0],
                [pocket_r, 0],
                [pocket_r, w - eff_lead],
                [top_r, top_z],
                [0, top_z]
            ]
        );
}

// Ready-to-print circular bearing boss / housing resting flat on Z = 0
module bearing_housing(
    type="608ZZ",
    wall=3.0,
    shoulder_h=1.6,
    clearance=0.20,
    lead_in=0.4,
    bottom_chamfer=0.4
) {
    $fn = $preview ? 32 : 64;
    dims = bearing_dims(type);
    assert(!is_undef(dims), str("Unknown bearing type: ", type));
    od = dims[1];
    w  = dims[2];
    outer_r  = (od + clearance) / 2 + wall;
    pocket_r = (od + clearance) / 2;
    bore_r   = bearing_shoulder_bore_d(type) / 2;
    total_h  = shoulder_h + w;
    eff_lead = min(lead_in, w * 0.4, wall * 0.6);
    eff_ch   = min(bottom_chamfer, shoulder_h * 0.5, wall * 0.5);

    rotate_extrude()
        polygon(
            eff_ch > 0 ? [
                [bore_r, 0],
                [outer_r - eff_ch, 0],
                [outer_r, eff_ch],
                [outer_r, total_h],
                [pocket_r + eff_lead, total_h],
                [pocket_r, total_h - eff_lead],
                [pocket_r, shoulder_h],
                [bore_r, shoulder_h]
            ] : [
                [bore_r, 0],
                [outer_r, 0],
                [outer_r, total_h],
                [pocket_r + eff_lead, total_h],
                [pocket_r, total_h - eff_lead],
                [pocket_r, shoulder_h],
                [bore_r, shoulder_h]
            ]
        );
}

// Ready-to-print vertical bearing axle post resting on Z = 0 with integrated inner-race spacer collar
// so the bearing's outer race clears the mounting base and spins freely.
module bearing_axle_post(
    type="608ZZ",
    base_collar_h=1.0,
    shaft_clearance=0.15,
    tip_chamfer=0.5,
    extra_shaft_h=0.5,
    center_screw_d=0.0
) {
    $fn = $preview ? 32 : 64;
    dims = bearing_dims(type);
    assert(!is_undef(dims), str("Unknown bearing type: ", type));
    id = dims[0];
    w  = dims[2];

    shaft_r  = max(0.8, (id - shaft_clearance) / 2);
    collar_r = max(shaft_r + 0.4, bearing_inner_collar_d(type) / 2);
    shaft_h  = w + extra_shaft_h;
    total_h  = base_collar_h + shaft_h;
    eff_tip  = min(tip_chamfer, shaft_r * 0.4, shaft_h * 0.3);
    inner_r  = (center_screw_d > 0 && center_screw_d < shaft_r * 2 - 1.2) ? center_screw_d / 2 : 0;

    rotate_extrude()
        polygon(
            base_collar_h > 0 ? [
                [inner_r, 0],
                [collar_r, 0],
                [collar_r, base_collar_h],
                [shaft_r, base_collar_h],
                [shaft_r, total_h - eff_tip],
                [shaft_r - eff_tip, total_h],
                [inner_r, total_h]
            ] : [
                [inner_r, 0],
                [shaft_r, 0],
                [shaft_r, total_h - eff_tip],
                [shaft_r - eff_tip, total_h],
                [inner_r, total_h]
            ]
        );
}

// ==========================================
// 2. METRIC WASHERS (DIN 125 & DIN 9021)
// ==========================================

function washer_dims(size="M3", standard="DIN125") =
    standard == "DIN125" || standard == "ISO7089" ? (
        size == "M2"   ? [2.2,  5.0, 0.3] :
        size == "M2.5" ? [2.7,  6.0, 0.5] :
        size == "M3"   ? [3.2,  7.0, 0.5] :
        size == "M4"   ? [4.3,  9.0, 0.8] :
        size == "M5"   ? [5.3, 10.0, 1.0] :
        size == "M6"   ? [6.4, 12.0, 1.6] :
        size == "M8"   ? [8.4, 16.0, 1.6] :
        undef
    ) :
    standard == "DIN9021" ? (
        size == "M3"   ? [3.2,  9.0, 0.8] :
        size == "M4"   ? [4.3, 12.0, 1.0] :
        size == "M5"   ? [5.3, 15.0, 1.2] :
        size == "M6"   ? [6.4, 18.0, 1.6] :
        size == "M8"   ? [8.4, 24.0, 2.0] :
        undef
    ) :
    undef;

function washer_id(size="M3", standard="DIN125")        = washer_dims(size, standard)[0];
function washer_od(size="M3", standard="DIN125")        = washer_dims(size, standard)[1];
function washer_thickness(size="M3", standard="DIN125") = washer_dims(size, standard)[2];

// Metallic washer reference mockup resting flat on Z = 0
module washer_mockup(size="M3", standard="DIN125") {
    $fn = $preview ? 28 : 56;
    dims = washer_dims(size, standard);
    assert(!is_undef(dims), str("Unknown washer size/standard: ", size, " / ", standard));
    color("LightSteelBlue")
        difference() {
            cylinder(h=dims[2], d=dims[1]);
            translate([0, 0, -0.1]) cylinder(h=dims[2] + 0.2, d=dims[0]);
        }
}

// Negative washer counterbore / recessed pocket cutter.
// Place at Z = seat_z (where the underside of the washer rests).
// Set annular=true when subtracting around a central shaft/post so the post stays solid!
module washer_recess(
    size="M3",
    standard="DIN125",
    clearance=0.4,
    extra_depth=0.2,
    through_hole=false,
    through_depth=10.0,
    annular=false
) {
    $fn = $preview ? 28 : 56;
    dims = washer_dims(size, standard);
    assert(!is_undef(dims), str("Unknown washer size/standard: ", size, " / ", standard));
    id = dims[0];
    od = dims[1];
    th = dims[2];

    if (annular) {
        difference() {
            cylinder(h=th + extra_depth, d=od + clearance);
            translate([0, 0, -0.1]) cylinder(h=th + extra_depth + 0.2, d=id + 0.2);
        }
    } else {
        union() {
            cylinder(h=th + extra_depth, d=od + clearance);
            if (through_hole && through_depth > 0) {
                translate([0, 0, -through_depth])
                    cylinder(h=through_depth + 0.1, d=id + 0.2);
            }
        }
    }
}

// Printable custom spacer / shim washer resting flat on Z = 0 with subtle bottom chamfer
module printable_washer(
    size="M3",
    standard="DIN125",
    thickness_override=0.0,
    id_clearance=0.2,
    bottom_chamfer=0.2
) {
    $fn = $preview ? 28 : 56;
    dims = washer_dims(size, standard);
    assert(!is_undef(dims), str("Unknown washer size/standard: ", size, " / ", standard));
    id_r = (dims[0] + id_clearance) / 2;
    od_r = dims[1] / 2;
    th   = thickness_override > 0 ? thickness_override : max(0.6, dims[2]);
    ch   = min(bottom_chamfer, th * 0.35, (od_r - id_r) * 0.4);

    rotate_extrude()
        polygon(
            ch > 0 ? [
                [id_r, 0],
                [od_r - ch, 0],
                [od_r, ch],
                [od_r, th],
                [id_r, th]
            ] : [
                [id_r, 0],
                [od_r, 0],
                [od_r, th],
                [id_r, th]
            ]
        );
}
