# Specification — Hexagon Dice Tray

## Objective & Function
A monolithic, regular hexagonal 3D-printable dice tray designed for tabletop gaming. Features flared walls for easy visibility and generous dice bounce room, a smooth 5 mm floor-to-wall fillet so dice never catch in corners, a chamfered top rim, and a **3.0 mm recessed floor pocket** over a sturdy **2.0 mm solid plastic base** so a standard single-wall corrugated cardboard floor sits flush with the fillet seam (toggleable in Customizer for a smooth bare 3.5 mm flat floor).

## Target Dimensions & Geometry
| Feature | Specification | Implementation Notes |
| :--- | :--- | :--- |
| Shape | Regular hexagon | Flat-to-flat along Y (210 mm), point-to-point along X (242.5 mm) for standard 250×210 mm print beds |
| Outer Flat-to-Flat Width | **210.0 mm** | Maximum outer flat-to-flat envelope at top of outer wall (`Z = 28.5 mm`) |
| Overall Height | **30.0 mm** | From `Z = 0` build plate to flat top rim (`Z = 30.0 mm`) |
| Wall Thickness | **4.5 mm** | Exact perpendicular wall thickness across all 6 angled walls |
| Base Thickness | **2.0 mm solid under pocket** (`3.5 mm` bare) | Preserves `2.0 mm` solid plastic underneath the `3.0 mm` cardboard pocket (`Z = 5.0 mm` flush rolling surface) |
| Wall Flare Angle | **105° from floor** | Walls angle outward 15° from vertical (`da/dz = tan(15°)`) |
| Floor-to-Wall Fillet | **5.0 mm radius** | Exact tangent circular arc in the apothem plane along all 6 interior floor-to-wall seams (starts flush at `Z = 5.0 mm`) |
| Floor Lining Recess | **3.0 mm depth** | Recessed hexagonal pocket (`180.4 mm` flat-to-flat / `104.2 mm` side) for standard single-wall corrugated cardboard; toggleable to smooth flat floor |
| Top Rim Chamfer | **1.5 mm** | 45° chamfer on both inner and outer top edges, leaving a ~1.66 mm flat crown |
| Bottom Edge Relief | **0.6 mm** | 45° elephant-foot relief chamfer at `Z = 0` (parameterized, default `0.6 mm`) |

## FDM Printability & Orientation
- **Single-piece monolithic print** resting flat on `Z = 0` (`part = "print_bed"` identical to upright orientation).
- **Support-Free**: Max exterior overhang is 15° from vertical (bottom relief is 45°), well within the 45° FDM support-free threshold.
- **Bed Contact**: Large 193.5 mm flat-to-flat hexagonal base directly on `Z = 0` for strong adhesion and zero warping.
- **Recommended Material**: PLA, PLA+, or PETG; 0.20 mm layer height, 3–4 perimeters, 15–20% gyroid infill, 0% supports.
