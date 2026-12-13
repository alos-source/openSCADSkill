// AI Agent: openscad-designer (Gemini)
// Project: hexagon-dice-tray
// Date: 2026-12-13
// User Verification Checklist
// - Geometry reviewed manually: [ ]
// - Render checked in OpenSCAD: [ ]
// - Printed successfully: [ ]
// - Notes: Regular hexagonal dice tray with 105-deg flared walls, 5mm floor-to-wall fillet, 1.5mm rim chamfer, and 3.0mm cardboard lining recess over a 2.0mm solid base.

/* [Render Mode & Part Selector] */
part = "all"; // ["all": Assembled Tray, "print_bed": 3D Print Layout (Z=0), "cross_section": Cutaway Inspection View]

/* [Overall Dimensions (mm)] */
// Outer flat-to-flat width at maximum envelope (mm)
outer_flat_to_flat = 210.0; // [120:1:300]
// Overall tray height from build plate to top rim (mm)
total_height = 30.0; // [15:0.5:60]
// Perpendicular thickness of the six hexagonal walls (mm)
wall_thick = 4.5; // [2.5:0.1:10]
// Nominal rolling floor height / base thickness (mm)
base_thick = 3.5; // [2.0:0.1:10]

/* [Wall & Rim Geometry] */
// Interior angle between rolling floor and walls (degrees; 105 = 15 deg outward flare)
wall_angle_from_floor = 105.0; // [90:1:130]
// 45-degree chamfer along inner and outer top rim edges (mm)
rim_chamfer = 1.5; // [0:0.1:3.0]
// 45-degree bottom elephant-foot relief chamfer at Z=0 (mm)
bottom_chamfer = 0.6; // [0:0.1:2.0]

/* [Interior Rolling Surface] */
// Fillet radius along the floor-to-wall seam to prevent dice catching (mm)
floor_fillet_r = 5.0; // [0:0.5:12]
// Include recessed floor pocket for cardboard / felt / leather lining
include_lining_recess = true;
// Depth of recessed floor lining pocket (mm; 3.0mm for standard corrugated cardboard)
lining_recess_depth = 3.0; // [0:0.1:6.0]
// Minimum solid plastic thickness preserved underneath the recessed floor pocket (mm)
min_solid_base = 2.0; // [1.2:0.1:4.0]

/* [Mesh Resolution] */
$fn = $preview ? 32 : 64;

/* [Hidden] */
// Derived geometric constants in the apothem (perpendicular-to-flat) cross-section plane
flare_angle = wall_angle_from_floor - 90.0;            // 15 deg outward from vertical
tan_flare   = tan(flare_angle);
cos_flare   = cos(flare_angle);
cos_30      = cos(30);                                 // sqrt(3)/2; converts apothem -> circumradius

outer_apothem = outer_flat_to_flat / 2.0;              // 105.0 mm at widest outer edge
wall_thick_h  = wall_thick / cos_flare;                // Horizontal wall thickness for exact perpendicular wall_thick

// Clamp top chamfer so inner and outer chamfers never cross even under extreme Customizer values
eff_recess_depth   = include_lining_recess ? max(0, lining_recess_depth) : 0.0;
recess_floor_z     = include_lining_recess ? max(min_solid_base, base_thick - eff_recess_depth) : base_thick;
rolling_floor_z    = recess_floor_z + eff_recess_depth;

eff_rim_chamfer    = min(rim_chamfer, max(0, (wall_thick_h - 0.4) / 2.0), (total_height - rolling_floor_z) / 4.0);
eff_bottom_chamfer = min(bottom_chamfer, recess_floor_z / 2.0);

// Outer & inner wall apothem as a function of Z
// Anchored so max outer apothem (at z = total_height - eff_rim_chamfer) equals outer_apothem exactly
function a_out(z) = outer_apothem - (total_height - eff_rim_chamfer - z) * tan_flare;
function a_in(z)  = a_out(z) - wall_thick_h;

// Exact analytical floor-to-wall fillet geometry in the apothem (a, z) plane
// Interior corner angle is wall_angle_from_floor (105 deg); tangent offset along floor & wall:
// d_t = R * tan((90 - flare_angle) / 2) = R * (1 - sin(flare_angle)) / cos(flare_angle)
fillet_tangent_dist = floor_fillet_r * tan((90.0 - flare_angle) / 2.0);
wall_floor_corner_a = a_in(rolling_floor_z);
fillet_center_a     = wall_floor_corner_a - fillet_tangent_dist;
fillet_center_z     = rolling_floor_z + floor_fillet_r;

// Clamp fillet radius if customizer makes tray too small/shallow
max_safe_fillet_z   = (total_height - eff_rim_chamfer - rolling_floor_z - 1.0) / max(0.01, (1.0 - sin(flare_angle)));
eff_fillet_r        = min(floor_fillet_r, max(0, max_safe_fillet_z));
eff_tangent_dist    = eff_fillet_r * tan((90.0 - flare_angle) / 2.0);
eff_fillet_ca       = wall_floor_corner_a - eff_tangent_dist;
eff_fillet_cz       = rolling_floor_z + eff_fillet_r;

// Calculated user-facing reference metrics
liner_flat_to_flat  = 2.0 * eff_fillet_ca;
liner_side_length   = liner_flat_to_flat / sqrt(3);
bed_flat_to_flat    = 2.0 * (a_out(eff_bottom_chamfer) - eff_bottom_chamfer);
point_to_point_x    = outer_flat_to_flat / cos_30;

echo(str("Hexagon Dice Tray | Outer F2F: ", outer_flat_to_flat, " mm | Point-to-Point X: ", round(point_to_point_x * 100) / 100, " mm | Height: ", total_height, " mm"));
echo(str("Base Bed Contact F2F: ", round(bed_flat_to_flat * 100) / 100, " mm | Wall Perp Thick: ", wall_thick, " mm | Top Crown Width: ", round((wall_thick_h - 2 * eff_rim_chamfer) * 100) / 100, " mm"));
echo(str("Liner Pocket F2F: ", round(liner_flat_to_flat * 100) / 100, " mm | Side Length: ", round(liner_side_length * 100) / 100, " mm | Recess Depth: ", eff_recess_depth, " mm | Solid Base Under Pocket: ", recess_floor_z, " mm | Rolling Surface Z: ", rolling_floor_z, " mm"));

// Generate 2D apothem cross-section polygon (all coordinates >= 0, Z >= 0)
function tray_apothem_profile() =
    let(
        z_top_ch = total_height - eff_rim_chamfer,
        a_bed    = a_out(eff_bottom_chamfer) - eff_bottom_chamfer,
        a_in_top = a_in(z_top_ch),
        fillet_steps = $preview ? 14 : 28,
        // Bottom edge from Z-axis center outward along Z=0
        pts_bottom = eff_bottom_chamfer > 0
            ? [
                [0, 0],
                [a_bed, 0],
                [a_out(eff_bottom_chamfer), eff_bottom_chamfer]
              ]
            : [
                [0, 0],
                [a_out(0), 0]
              ],
        // Outer wall top & chamfered rim to inner wall top
        pts_rim = eff_rim_chamfer > 0
            ? [
                [outer_apothem, z_top_ch],
                [outer_apothem - eff_rim_chamfer, total_height],
                [a_in_top + eff_rim_chamfer, total_height],
                [a_in_top, z_top_ch]
              ]
            : [
                [outer_apothem, total_height],
                [a_in(total_height), total_height]
              ],
        // Interior floor-to-wall fillet arc (wall tangency phi = -flare_angle -> floor tangency phi = -90 deg)
        pts_fillet = eff_fillet_r > 0
            ? [
                for (i = [0 : fillet_steps])
                    let(phi = -flare_angle - (90.0 - flare_angle) * (i / fillet_steps))
                    [eff_fillet_ca + eff_fillet_r * cos(phi), eff_fillet_cz + eff_fillet_r * sin(phi)]
              ]
            : [
                [wall_floor_corner_a, rolling_floor_z]
              ],
        // Rolling floor (recessed cardboard lining pocket or completely smooth flat floor)
        pts_floor = eff_recess_depth > 0
            ? [
                [eff_fillet_ca, recess_floor_z],
                [0, recess_floor_z]
              ]
            : [
                [0, rolling_floor_z]
              ]
    )
    concat(pts_bottom, pts_rim, pts_fillet, pts_floor);

// Monolithic regular hexagonal dice tray resting flat on Z=0
module hexagon_dice_tray() {
    // Scale radial axis by 1/cos(30) before 6-segment rotate_extrude so every flat wall's
    // perpendicular (apothem) cross-section matches tray_apothem_profile() with exact dimensions.
    rotate_extrude(angle = 360, convexity = 4, $fn = 6)
        scale([1 / cos_30, 1])
            polygon(points = tray_apothem_profile());
}

// Render dispatcher
if (part == "all" || part == "print_bed") {
    hexagon_dice_tray();
} else if (part == "cross_section") {
    // Cut at X = 0 to expose exact apothem cross-section perpendicular to front (-Y) and back (+Y) flat walls
    intersection() {
        hexagon_dice_tray();
        translate([0, -outer_flat_to_flat, -1])
            cube([point_to_point_x, outer_flat_to_flat * 2, total_height + 2]);
    }
}
