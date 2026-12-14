// OpenSCAD Shared Library: Metric Fasteners, Nut Traps, Heat-Set Inserts & Wall Mounts
// AI Agent: Antigravity
// Date: 2026-12-14
//
// Coordinate Convention:
// - All bosses, standoffs, mockups, and vertical cutters are centered on X=0, Y=0 and start at Z=0.
// - Horizontal teardrop_hole() is centered on the hole axis along X or Y.
// - Backwards-compatible with legacy pcb_standoff(), heatset_boss(), and screw_hole_m3().
//
// Supported Metric Sizes: "M2", "M2.5", "M3", "M4", "M5", "M6", "M8"
// Dimension Table Format:
// [0] nominal_d, [1] clearance_d, [2] tap_d,
// [3] shcs_head_d (DIN 912), [4] shcs_head_h (DIN 912),
// [5] csk_head_d (DIN 7991 90-deg),
// [6] nut_af (DIN 934 across flats), [7] nut_h (DIN 934),
// [8] heatset_hole_d (Ruthex/Voron), [9] heatset_depth

// ==========================================
// 1. METRIC DIMENSION TABLE (M2 - M8)
// ==========================================

function fastener_dims(size="M3") =
    size == "M2"   ? [2.0, 2.3, 1.7,  3.8, 2.0,  4.2,  4.0, 1.6, 3.2,  3.5] :
    size == "M2.5" ? [2.5, 2.8, 2.2,  4.5, 2.5,  5.0,  5.0, 2.0, 4.0,  4.5] :
    size == "M3"   ? [3.0, 3.3, 2.7,  5.5, 3.0,  6.2,  5.5, 2.4, 4.2,  5.5] :
    size == "M4"   ? [4.0, 4.3, 3.6,  7.0, 4.0,  8.2,  7.0, 3.2, 5.6,  8.5] :
    size == "M5"   ? [5.0, 5.4, 4.5,  8.5, 5.0, 10.2,  8.0, 4.0, 6.4, 10.0] :
    size == "M6"   ? [6.0, 6.4, 5.5, 10.0, 6.0, 12.2, 10.0, 5.0, 8.0, 13.2] :
    size == "M8"   ? [8.0, 8.5, 7.4, 13.0, 8.0, 16.2, 13.0, 6.5, 9.6, 13.2] :
    undef;

function screw_nominal_d(size="M3")   = fastener_dims(size)[0];
function screw_clearance_d(size="M3") = fastener_dims(size)[1];
function screw_tap_d(size="M3")       = fastener_dims(size)[2];
function shcs_head_d(size="M3")       = fastener_dims(size)[3];
function shcs_head_h(size="M3")       = fastener_dims(size)[4];
function csk_head_d(size="M3")        = fastener_dims(size)[5];
function hex_nut_af(size="M3")        = fastener_dims(size)[6];
function hex_nut_h(size="M3")         = fastener_dims(size)[7];
function heatset_hole_d(size="M3")    = fastener_dims(size)[8];
function heatset_depth(size="M3")     = fastener_dims(size)[9];

// Across-corners circumdiameter of a DIN 934 hex nut with diametrical clearance
function hex_nut_od(size="M3", clearance=0.30) =
    (hex_nut_af(size) + clearance) / cos(30);

// ==========================================
// 2. SCREW HOLES (THROUGH, SOCKET, COUNTERSINK)
// ==========================================

// Negative metric screw cutter spanning Z = -extra_z to Z = depth + extra_z.
// - head: "none" | "socket" (DIN 912 counterbore at top) | "countersink" (DIN 7991 90-deg flush cone)
// - fit:  "clearance" | "tap"
// Uses a single rotate_extrude() profile to avoid coplanar union seams.
module screw_hole(
    size="M3",
    depth=10.0,
    head="none",
    head_clearance=0.4,
    head_depth_extra=0.2,
    fit="clearance",
    extra_z=0.2
) {
    $fn = $preview ? 28 : 56;
    dims = fastener_dims(size);
    assert(!is_undef(dims), str("Unknown fastener size: ", size));

    shaft_r = (fit == "tap" ? dims[2] : dims[1]) / 2;
    cb_r    = (dims[3] + head_clearance) / 2;
    cb_h    = dims[4] + head_depth_extra;
    csk_r   = (dims[5] + head_clearance) / 2;
    csk_h   = max(0.5, csk_r - shaft_r); // exact 45-deg (90-deg included) countersink

    top_z = depth + extra_z;

    rotate_extrude()
        polygon(
            head == "socket" ? [
                [0, -extra_z],
                [shaft_r, -extra_z],
                [shaft_r, max(0, depth - cb_h)],
                [cb_r, max(0, depth - cb_h)],
                [cb_r, top_z],
                [0, top_z]
            ] :
            head == "countersink" ? [
                [0, -extra_z],
                [shaft_r, -extra_z],
                [shaft_r, max(0, depth - csk_h)],
                [csk_r + extra_z, top_z],
                [0, top_z]
            ] : [
                [0, -extra_z],
                [shaft_r, -extra_z],
                [shaft_r, top_z],
                [0, top_z]
            ]
        );
}

// Support-free horizontal teardrop screw hole along X or Y (45-deg roof eliminates bridging droop).
// Centered on X=0, Y=0, Z=0 along its axis.
module teardrop_hole(d=3.3, length=12.0, axis="Y", flat_top=true) {
    $fn = $preview ? 28 : 56;
    r = d / 2;
    peak_z = flat_top ? r * 1.28 : r * sqrt(2);
    half_flat = flat_top ? max(0.15, (r * sqrt(2) - peak_z)) : 0.0;

    rot = axis == "X" ? [90, 0, 90] : [90, 0, 0];

    rotate(rot)
        translate([0, 0, -length / 2])
            linear_extrude(height=length)
                hull() {
                    circle(r=r);
                    if (flat_top) {
                        polygon([
                            [-half_flat, peak_z],
                            [ half_flat, peak_z],
                            [ r * cos(45), r * sin(45)],
                            [-r * cos(45), r * sin(45)]
                        ]);
                    } else {
                        polygon([
                            [0, peak_z],
                            [ r * cos(45), r * sin(45)],
                            [-r * cos(45), r * sin(45)]
                        ]);
                    }
                }
}

// ==========================================
// 3. HEX NUT TRAPS (DIN 934)
// ==========================================

// Negative DIN 934 hex nut pocket resting on Z = 0.
// - side_slot=false: vertical drop-in hex recess (orient flats parallel to X/Y)
// - side_slot=true:  horizontal captive slide-in nut chute extending along +Y
module hex_nut_trap(
    size="M3",
    clearance=0.30,
    depth=0.0,
    side_slot=false,
    slot_len=15.0,
    extra_z=0.2
) {
    dims = fastener_dims(size);
    assert(!is_undef(dims), str("Unknown fastener size: ", size));

    af = dims[6] + clearance;
    od = af / cos(30);
    h  = depth > 0 ? depth : (dims[7] + 0.35);

    if (side_slot) {
        // Flats parallel to Y axis so nut slides cleanly in from +Y
        linear_extrude(height=h)
            hull() {
                rotate([0, 0, 30]) circle(d=od, $fn=6);
                translate([0, slot_len, 0])
                    square([af, 0.2], center=true);
            }
    } else {
        translate([0, 0, -0.05])
            cylinder(h=h + extra_z + 0.05, d=od, $fn=6);
    }
}

// ==========================================
// 4. HEAT-SET BRASS INSERTS (M2 - M8)
// ==========================================

// Negative heat-set insert cavity resting with bottom at Z = 0 and opening upward to Z = depth + extra_top.
module heatset_insert_hole(
    size="M3",
    depth_override=0.0,
    clearance=0.0,
    lead_in=0.4,
    extra_top=0.2
) {
    $fn = $preview ? 28 : 56;
    dims = fastener_dims(size);
    assert(!is_undef(dims), str("Unknown fastener size: ", size));

    r = (dims[8] + clearance) / 2;
    d = depth_override > 0 ? depth_override : dims[9];
    eff_lead = min(lead_in, d * 0.25);
    top_z = d + extra_top;

    rotate_extrude()
        polygon(
            eff_lead > 0 ? [
                [0, 0],
                [r, 0],
                [r, d - eff_lead],
                [r + eff_lead + extra_top, top_z],
                [0, top_z]
            ] : [
                [0, 0],
                [r, 0],
                [r, top_z],
                [0, top_z]
            ]
        );
}

// Positive printable heat-set insert boss resting flat on Z = 0 for any metric size (M2 - M8)
module heatset_insert_boss(
    size="M3",
    height=0.0,
    wall=2.0,
    chamfer=0.8,
    lead_in=0.4
) {
    $fn = $preview ? 28 : 56;
    dims = fastener_dims(size);
    assert(!is_undef(dims), str("Unknown fastener size: ", size));

    ins_r = dims[8] / 2;
    ins_d = dims[9];
    h     = height > 0 ? height : (ins_d + 1.5);
    out_r = ins_r + wall;
    eff_ch = min(chamfer, h * 0.3);
    eff_lead = min(lead_in, ins_d * 0.25, wall * 0.5);
    hole_bot = max(0.8, h - ins_d);

    rotate_extrude()
        polygon(
            eff_ch > 0 ? [
                [0, 0],
                [out_r + eff_ch, 0],
                [out_r, eff_ch],
                [out_r, h],
                [ins_r + eff_lead, h],
                [ins_r, h - eff_lead],
                [ins_r, hole_bot],
                [0, hole_bot]
            ] : [
                [0, 0],
                [out_r, 0],
                [out_r, h],
                [ins_r + eff_lead, h],
                [ins_r, h - eff_lead],
                [ins_r, hole_bot],
                [0, hole_bot]
            ]
        );
}

// ==========================================
// 5. WALL-MOUNT KEYHOLE SLOT
// ==========================================

// Negative wall-mount keyhole slot cutter resting on back face Z = 0 (entering from Z = -0.2 upward).
// Entry circle sits at Y = 0; narrow locking shaft slot runs toward +Y by slot_len.
module keyhole_slot(
    screw_d=4.5,
    head_d=9.0,
    head_depth=3.2,
    front_wall_depth=2.4,
    slot_len=10.0,
    extra_bottom=0.2
) {
    $fn = $preview ? 28 : 56;
    total_h = front_wall_depth + head_depth;

    union() {
        // Full-depth entry hole for screw head
        translate([0, 0, -extra_bottom])
            cylinder(h=total_h + extra_bottom, d=head_d);

        // Narrow front slot for screw shank (from Z = -extra_bottom through front_wall_depth)
        translate([0, 0, -extra_bottom])
            linear_extrude(height=total_h + extra_bottom)
                hull() {
                    circle(d=screw_d);
                    translate([0, slot_len, 0]) circle(d=screw_d);
                }

        // Recessed rear cavity behind front_wall_depth for screw head to slide up into
        translate([0, 0, front_wall_depth])
            linear_extrude(height=head_depth)
                hull() {
                    circle(d=head_d);
                    translate([0, slot_len, 0]) circle(d=head_d);
                }
    }
}

// ==========================================
// 6. HARDWARE REFERENCE MOCKUPS
// ==========================================

// Metallic DIN 912 / DIN 7991 screw reference mockup with head top flush at Z = length (or bottom at Z = 0)
module screw_mockup(size="M3", length=10.0, head="socket") {
    $fn = $preview ? 24 : 48;
    dims = fastener_dims(size);
    assert(!is_undef(dims), str("Unknown fastener size: ", size));

    nom_d  = dims[0];
    shcs_d = dims[3];
    shcs_h = dims[4];
    csk_d  = dims[5];
    csk_h  = max(0.5, (csk_d - nom_d) / 2);

    color("Silver")
    if (head == "countersink") {
        union() {
            cylinder(h=max(0.5, length - csk_h), d=nom_d);
            translate([0, 0, max(0.5, length - csk_h)])
                difference() {
                    cylinder(h=csk_h, d1=nom_d, d2=csk_d);
                    translate([0, 0, csk_h * 0.35])
                        cylinder(h=csk_h, d=nom_d * 0.72, $fn=6);
                }
        }
    } else {
        union() {
            cylinder(h=max(0.5, length - shcs_h), d=nom_d);
            translate([0, 0, max(0.5, length - shcs_h)])
                difference() {
                    cylinder(h=shcs_h, d=shcs_d);
                    translate([0, 0, shcs_h * 0.45])
                        cylinder(h=shcs_h, d=nom_d * 0.85, $fn=6);
                }
        }
    }
}

// Metallic DIN 934 hex nut reference mockup resting flat on Z = 0
module hex_nut_mockup(size="M3") {
    dims = fastener_dims(size);
    assert(!is_undef(dims), str("Unknown fastener size: ", size));
    od = dims[6] / cos(30);
    h  = dims[7];
    color("Silver")
        difference() {
            cylinder(h=h, d=od, $fn=6);
            translate([0, 0, -0.1]) cylinder(h=h + 0.2, d=dims[0], $fn=24);
        }
}

// Brass heat-set insert reference mockup resting flat on Z = 0
module heatset_insert_mockup(size="M3") {
    $fn = $preview ? 24 : 48;
    dims = fastener_dims(size);
    assert(!is_undef(dims), str("Unknown fastener size: ", size));
    color("Goldenrod")
        difference() {
            cylinder(h=dims[9] - 0.5, d=dims[8] + 0.15);
            translate([0, 0, -0.1]) cylinder(h=dims[9], d=dims[0]);
        }
}

// ==========================================
// 7. LEGACY COMPATIBILITY MODULES
// ==========================================

// PCB Standoff Pillar (kept backwards-compatible with boards.scad)
module pcb_standoff(height=5.0, outer_r=3.0, inner_r=1.35, chamfer=0.8) {
    $fn = $preview ? 24 : 48;
    eff_ch = min(chamfer, height * 0.5);
    rotate_extrude()
        polygon(
            eff_ch > 0 ? [
                [inner_r, 0],
                [outer_r + eff_ch, 0],
                [outer_r, eff_ch],
                [outer_r, height],
                [inner_r, height]
            ] : [
                [inner_r, 0],
                [outer_r, 0],
                [outer_r, height],
                [inner_r, height]
            ]
        );
}

// Legacy M3 Heat-Set Insert Boss Pillar (kept backwards-compatible)
module heatset_boss(height=6.0, outer_r=3.6, insert_r=2.1, insert_depth=5.0, chamfer=0.8) {
    $fn = $preview ? 24 : 48;
    eff_ch = min(chamfer, height * 0.4);
    hole_bot = max(0.6, height - insert_depth);
    eff_lead = min(0.4, (outer_r - insert_r) * 0.5);
    rotate_extrude()
        polygon(
            eff_ch > 0 ? [
                [0, 0],
                [outer_r + eff_ch, 0],
                [outer_r, eff_ch],
                [outer_r, height],
                [insert_r + eff_lead, height],
                [insert_r, height - eff_lead],
                [insert_r, hole_bot],
                [0, hole_bot]
            ] : [
                [0, 0],
                [outer_r, 0],
                [outer_r, height],
                [insert_r + eff_lead, height],
                [insert_r, height - eff_lead],
                [insert_r, hole_bot],
                [0, hole_bot]
            ]
        );
}

// Legacy M3 Screw Clearance / Tap Hole Cutter (kept backwards-compatible)
module screw_hole_m3(depth=10, clearance=true, countersink=false) {
    screw_hole(
        size="M3",
        depth=depth,
        head=countersink ? "countersink" : "none",
        fit=clearance ? "clearance" : "tap"
    );
}
