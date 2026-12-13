# Polished OpenSCAD Workflow

This workflow is a simple, repeatable process for creating printable OpenSCAD models.

## 1. Define the goal & Approve Spec
- Clarify the object, size, mounting method, mechanism, and print constraints.
- Note any important tolerances, hardware, or support-free requirements.
- Draft `<slug>_spec.md` in `models/<slug>/<agent>/` with proposed dimensions, features, clearances, and print orientation.
- **Spec Review Gate:** Surface any open questions or assumptions and ask the user to review and approve `<slug>_spec.md` before writing `<slug>.scad` or rendering previews (unless the user explicitly asks to skip review).

## 2. Create a clean first version
- Create or reuse a dedicated project folder `models/<slug>/<agent>/`.
- Start with a simple, valid model and keep parameters at the top of the file.
- Use `<slug>.scad` as the filename stem so it stays recognizable across OpenSCAD, slicers, and editor history.

## 3. Code-Audit & Symmetry Check
- Audit all `translate()` and `linear_extrude()` commands for nested/stacked geometry (lips, steps, chamfers).
- Verify that scaled or inset features are explicitly centered relative to parent dimensions (`translate([(W-w)/2, (D-d)/2])`).
- Prevent asymmetric offsets caused by default `(0,0)` corner placement of OpenSCAD primitives.
- **CSG & Hull Optimization:** Group continuous organic shapes (e.g. fingers from base to tip) into a **single** `hull()` block with multiple spheres/cylinders instead of nesting multiple separate overlapping `hull()` calls. This speeds up CGAL boolean evaluations dramatically.
- **Dynamic Resolution:** Use `$fn = $preview ? 32 : 48;` to ensure fast PNG preview generation while retaining smooth mesh quality for exports.

## 4. Preview early
- Run a small multi-view render loop before refining the model further.
- Render at least one isometric preview (`preview_iso.png`), one side view (`preview_side.png`), and one orthogonal top-down view (`preview_top.png`).
- Use the top-down view (`--projection=ortho`) to explicitly verify wall thickness symmetry, lip insets, and hole alignment.

## 5. Iterate deliberately
- Fix one issue at a time.
- If a design changes significantly, keep historic render snapshots by passing `-Iteration <N>` to `render-scad.ps1`.
- Old iteration previews are automatically preserved under `history/iter_<N>/` while root preview images update to the latest state.
- Prefer small, focused improvements over large rewrites.

## 6. Validate & Verify Print Readiness (Verification Loop)
- Run `scad_cli.py validate` (`--hardwarnings`), export `<slug>.stl`, and run `scad_cli.py slice <slug>.stl --check-supports --json` against the reference printer profile (`ai/shared/slicer/ender3_s1_pro_pla.ini` or `--profile <path.ini>`).
- Verify all four gates: `manifold == true`, `min_z_mm == 0.0`, `support_required == false`, and `fits_bed`.
- If any geometry gate fails, fix `<slug>.scad`, re-render (`--iteration <N+1>`), re-export, and re-slice until clean.
- **Optional Printer Fit**: If `fits_bed == false`, keep the user's requested dimensions intact, report the bed-size overflow, and offer (or generate when requested) a printer-fitted OpenSCAD parameterSet in `<slug>.json`, exporting and slicing `<slug>_<printer>.stl` with `-P <preset>` to verify `fits_bed == true`.

## 7. Export and document
- Export the final model to binary STL (`--export-format binstl` or `ai/shared/scripts/export-stl.ps1`) when the design is stable.
- Save the final artifacts in `models/<slug>/<agent>/`:
  - `<slug>.scad`
  - `<slug>.stl`
  - `<slug>.json` *(optional — OpenSCAD Customizer parameterSets, e.g. printer-fit alternative)*
  - `<slug>_spec.md`
  - `<slug>_log.json`
  - `<slug>_listing.md` *(optional — platform publishing description for MakerWorld, Printables, Thingiverse, etc.)*
  - `README.md`
  - `previews/<slug>_preview_iso.png`
  - `previews/<slug>_preview_side.png`
  - `previews/<slug>_preview_top.png`
  - `previews/<slug>_preview_bottom.png`
  - `previews/<slug>_preview_debug.png`
  - `previews/<slug>_preview_print_bed.png`
  - `history/iter_1/`, `history/iter_2/` (Iteration snapshots)

## 8. Generate Platform Listing *(Optional)*
- If requested (or accepted when offered at the end of the workflow), create `models/<slug>/<agent>/<slug>_listing.md` containing a copy-paste-ready model description for **MakerWorld**, **Printables**, **Thingiverse**, etc. (title, short summary, tags, features, dimensions, Customizer notes, recommended print settings, and assembly/insert instructions, without local `file://` links).

## Quality bar
A design is ready when:
- the shape matches the request,
- the model is printable without obvious issues,
- the file structure is clear,
- and the result is easy to review later.
