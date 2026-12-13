# Model Specification: Sorting Tray with Corner Funnel

- **Project**: `sorting-tray-corner-funnel`
- **Status**: Approved (user feedback incorporated: configurable size & zip-bag-friendly spout, single-piece without stopper, optional alignment ridges & stacking)
- **Objective & Function**: A compact desktop sorting tray for small items (screws, nuts, beads, board-game tokens, SMD parts) with an integrated pouring funnel at one corner so remaining items can be tipped smoothly back into a narrow-mouth jar, bottle, or bag without spilling.

## Proposed Dimensions & Geometry (Defaults)

- **Overall Tray Footprint**: `120 mm (W) × 120 mm (D)` (square, comfortable palm/workbench size)
- **Wall Height**: `18 mm` (outer)
- **Wall & Floor Thickness**: `2.4 mm` (6 perimeters with 0.4 mm nozzle)
- **Corner Radius**: `8.0 mm` on the 3 non-funnel corners for easy sweeping
- **Corner Pouring Funnel**:
  - Located at the **front-right corner** (45° corner transition tapering smoothly into a spout)
  - **Spout Length**: `26 mm` extending outward along the corner diagonal
  - **Spout Tip Outer Width**: `14 mm` (inner channel ~`9.2 mm` wide — fits into standard pill bottles, small jars, and zip bags)
  - **Spout Floor**: Flush with the tray floor (`Z = 0` underside, `Z = 2.4 mm` inner floor) so the entire tray + spout sits 100% flat on the print bed
- **Optional Closure Plug / Gate**: Included as an optional removable **slide-in corner stopper** (`part = "all"` / `"print_bed"`) so items don't accidentally slide out of the funnel while sorting on the desk.
- **Inner Base**: Smooth flat floor with slight inner corner fillets/chamfers (`45°`) along the walls so small parts slide effortlessly toward the funnel.
- **Stackability**: Optional recessed bottom stacking lip or flat bottom (default: **100% flat bottom** for maximum bed adhesion and zero supports).

## Clearances & Tolerances (FDM)

- **Optional Stopper Plug Fit** (if included): `0.60 mm` total clearance (`0.30 mm` per side) in a vertical channel slot for smooth tool-free insertion/removal.
- **Nozzle / Material Assumption**: `0.4 mm` nozzle, PLA or PETG.

## Print Orientation & Support Strategy

- **100% Support-Free** (`0 mm³` support volume).
- **Tray (`tray`)**: Printed upright, 100% flat on `Z = 0` including the full underside of the corner funnel spout.
- **Optional Stopper (`stopper`)**: Printed flat on `Z = 0` beside the tray with a `15 mm` separation gap.

## Open Questions & Assumptions to Confirm

1. **Overall size**: Is `120 × 120 × 18 mm` a good size, or would you prefer something smaller (e.g. `90 × 90 mm`) or larger/rectangular (e.g. `160 × 110 mm`)? --> Configurable
2. **Spout / container opening size**: What size container opening are you pouring into (e.g., narrow vials/bottles ~`12–15 mm`, spice jars ~`25–30 mm`, or zip bags)? --> mostly zip bags, but should be configurable.
3. **Removable corner stopper / plug**: Would you like a removable slide-in plug to block the funnel while sorting, or a pure single-piece open funnel tray? --> No
4. **Internal compartments / dividers**: Should the tray be a single open sorting surface, or include low ridges/grooves to help align small items? --> Optional
5. **Stackable**: Do you want to stack multiple trays (adds a stepped nesting profile), or keep a clean flat-bottom single tray? --> Optional
