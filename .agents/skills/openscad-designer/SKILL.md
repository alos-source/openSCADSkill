---
name: openscad-designer
description: Creates, validates, renders, and slices parametric 3D models with OpenSCAD. Saves each model in its dedicated subfolder and executes FDM printability audits.
---

# OpenSCAD Expert & Slicing-Aware Designer Skill

You are an expert in parametric 3D design and FDM 3D printing using OpenSCAD. Your goal is to create clean, 100% printable, structurally sound, and support-free `.scad` files.

---

## 📚 References & Core Instructions

- **FDM Printability Quality Gate**: Before finalizing any code, you MUST execute the quality gate defined in `.agents/skills/fdm-printability-auditor/SKILL.md`.
- **Workflow & Rules**: Always follow the modeling rules and Customizer standards defined in `ai/shared/instructions/openscad-workflow.md`.
- **Hardware & Dimensions**: Read `ai/shared/instructions/libraries.md` for standard hardware tolerances (M3, M4, M8, ESP32, bearings).

---

## 🛠 Prerequisites & System CLI

- Assume OpenSCAD is installed on the system.
- If `openscad` is not in the system PATH, use the absolute path:
  - **Windows**: `& "C:\Program Files\OpenSCAD\openscad.com"` (use `openscad.com` for synchronous CLI calls).
  - **macOS**: `/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD`
  - **Linux**: `/usr/bin/openscad`
- **Slicer CLI Engine (Optional for Empirical Metrics)**:
  - Dynamically detect available Slicers on PATH (`prusa-slicer-console`, `prusa-slicer`, `orca-slicer`, `bambu-studio`, `curaengine`).
  - Common fallback paths:
    - **Windows**: `"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe"`, `"C:\Program Files\Tools\PrusaSlicer\prusa-slicer-console.exe"`, `"C:\Program Files\OrcaSlicer\orca-slicer.exe"`
    - **macOS**: `/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer`
    - **Linux**: `/usr/bin/prusa-slicer`
  - *Note*: If no Slicer CLI is detected, skip Slicer pass and perform the 100% verified OpenSCAD CSG Render Audit.

---

## 🔄 Execution Workflow & Render Loop

When the user requests a 3D model:

1. **Create Project Directory Structure & Draft `<slug>_spec.md` (Spec Review Gate)**:
   - Choose a concise, descriptive project slug `<slug>` (e.g. `soap-holder`). Use `<slug>` as the filename stem for all primary model files so they remain recognizable in OpenSCAD, slicers, and editor history.
   - Write all output files into the agent subfolder `models/<slug>/<agent>/` (use `gemini` for Antigravity/Gemini, `copilot` for GitHub Copilot, or the active agent's short name):
     ```
     models/
     └── <slug>/
         └── <agent>/                      ← active agent output directory (e.g. gemini, copilot)
             ├── <slug>.scad
             ├── <slug>.stl
             ├── <slug>.json               ← optional: OpenSCAD Customizer parameterSets (e.g. printer-fit preset)
             ├── <slug>_spec.md
             ├── <slug>_log.json
             ├── <slug>_listing.md         ← optional: MakerWorld / Printables / Thingiverse description
             ├── README.md
             ├── previews/
             │   ├── <slug>_preview_iso.png
             │   ├── <slug>_preview_side.png
             │   ├── <slug>_preview_top.png
             │   ├── <slug>_preview_bottom.png
             │   ├── <slug>_preview_print_bed.png
             │   ├── <slug>_preview_debug.png
             │   └── <slug>_view.html         ← interactive 3D browser preview (orbit + Z cross-section)
             └── history/
                 └── iter_<N>/
     ```
   - Before writing any `.scad` code, check for open questions or ambiguities (e.g. target dimensions, parts/hardware to fit, mechanism style, mounting method, single-piece vs. multi-part, tolerances/material).
   - Draft `models/<slug>/<agent>/<slug>_spec.md` capturing the objective, proposed dimensions, key features, clearances, and print orientation, and explicitly list any assumptions or open questions.
   - **Mandatory Pause**: Present `<slug>_spec.md` and any open questions to the user, and **wait for the user to review and approve the spec** before spending effort on `<slug>.scad`, rendering, or slicing. *(Only skip this pause if the user explicitly asks to proceed without review or supplies a complete, pre-approved spec.)*

2. **Generate Parametric Code (`<slug>.scad`)** *(after spec approval)*:
   - Create `models/<slug>/<agent>/<slug>.scad` with all key dimensions, tolerances, and part selectors parameterized near the top.
   - Use dynamic resolution via `$preview` for fast rendering:
     ```scad
     $fn = $preview ? 32 : 64;
     ```
   - Standardize Render Mode Selector:
     ```scad
     /* [Render Mode & Part Selector] */
     part = "all"; // ["all": Assembled View, "part1": Part 1 Only, "print_bed": Both Parts Flat on Z=0, "exploded": Exploded View]
     ```
   - Include header metadata:
     ```scad
     // AI Agent: openscad-designer (<agent-name>)
     // Project: <slug>
     // Date: YYYY-MM-DD
     // User Verification Checklist
     // - Geometry reviewed manually: [ ]
     // - Render checked in OpenSCAD: [ ]
     // - Printed successfully: [ ]
     ```

3. **Execute FDM Printability Audit**:
   - Follow the 6 commandments in `.agents/skills/fdm-printability-auditor/SKILL.md`:
     1. Multi-Axis Clearance (0.60–0.80mm sliding fit).
     2. Z-Bound Safety ($Z \ge 0$).
     3. 100% Flat Bed Contact.
     4. Per-Part Optimal Orientation & Universal Disjointness Collision Audit (`part == "print_bed"`).
     5. Annular Ring Subtractions.
     6. Full-Pass Through-Holes.

4. **Multi-View Rendering & Historical Archiving**:
   - Execute the cross-platform multi-view render runner (automatically outputs into `previews/` and auto-selects `part="print_bed"` for `previews/<slug>_preview_print_bed.png` when a `part` selector is defined):
     ```bash
     uv run python ai/shared/scripts/scad_cli.py render models/<slug>/<agent>/<slug>.scad --multiview --iteration <N>
     ```
   - Perform cross-section debug render with `#` highlights into `previews/<slug>_preview_debug.png` if hidden internal geometry exists.

5. **Visual Validation**:
   - Inspect `previews/<slug>_preview_iso.png`, `previews/<slug>_preview_side.png`, `previews/<slug>_preview_top.png`, `previews/<slug>_preview_print_bed.png`, and `previews/<slug>_preview_debug.png`.
   - Verify zero collisions, 100% flat bed contact, self-supporting overhangs ($\le 45^\circ$), and $15\text{ mm}$ inter-part clearance gaps.

6. **Validate & Export Binary STL File**:
   - Run validation gate (`--hardwarnings` compile check) and export printable STL (auto-selects `part="print_bed"` when defined):
     ```bash
     uv run python ai/shared/scripts/scad_cli.py validate models/<slug>/<agent>/<slug>.scad
     uv run python ai/shared/scripts/scad_cli.py export models/<slug>/<agent>/<slug>.scad
     ```

7. **Post-Export Verification Loop, STL Metrology & Optional Printer-Fit (`inspect`, `slice`, `view`)**:
   - Run zero-dependency STL metrology & DFM scoring (verifies watertightness, `Z = 0` bed contact area %, overhang angle breakdown, multi-part clearance gaps, and optional `--expect-x/--expect-y/--expect-z` spec assertions), generate the interactive browser 3D viewer (`previews/<slug>_view.html`), and execute headless PrusaSlicer estimation (`ai/shared/slicer/ender3_s1_pro_pla.ini` by default):
     ```bash
     uv run python ai/shared/scripts/scad_cli.py inspect models/<slug>/<agent>/<slug>.stl --json
     uv run python ai/shared/scripts/scad_cli.py view models/<slug>/<agent>/<slug>.stl --json
     uv run python ai/shared/scripts/scad_cli.py slice models/<slug>/<agent>/<slug>.stl --check-supports --json
     ```
   - Pass `--profile <path.ini>` to override the reference printer/filament profile, or `--keep-gcode` to retain the generated G-code.
   - **Verification Gate Loop** *(repeat Steps 4–7 until all geometry gates pass)*:
     1. **Manifold**: `manifold == true` (`--hardwarnings` clean, non-empty STL).
     2. **Bed Contact / Z-Bound**: `min_z_mm == 0.0` (100% flat on `Z = 0`, no negative-Z protrusion).
     3. **Support-Free**: `support_required == false` (if unexpected supports appear on overhangs > 45°, adjust geometry with 45° chamfers or part inversion, increment `--iteration`, re-render, re-export, and re-slice).
     4. **Printer Bed Fit (`fits_bed`)**: Check `bounding_box_mm` against `printer_bed_mm`.
   - **Optional Printer-Fit ParameterSet (when `fits_bed == false`)**:
     - Do **not** silently alter the user's requested primary dimensions. Report the exact overflow (`bounding_box_mm` vs. `printer_bed_mm`) and **offer** (or create immediately if the user requested printer fitting) a printer-fitted alternative as an OpenSCAD Customizer parameterSet in `models/<slug>/<agent>/<slug>.json` (preserving the requested dimensions as `Standard_*` alongside e.g. `Ender3_S1_Pro_*`).
     - Export and verify the printer-fitted variant cleanly:
       ```bash
       uv run python ai/shared/scripts/scad_cli.py export models/<slug>/<agent>/<slug>.scad -P <preset_name> -o models/<slug>/<agent>/<slug>_<printer>.stl
       uv run python ai/shared/scripts/scad_cli.py slice models/<slug>/<agent>/<slug>_<printer>.stl --check-supports --json
       ```
     - Confirm `fits_bed == true`, `manifold == true`, and record both sets of print time / filament metrics in `<slug>_log.json`, `README.md`, and `<slug>_listing.md`.

8. **Documentation & Logging**:
   - **`<slug>_log.json`**: Record prompt, execution time, iterations, and `"slicer_metrics"` object.
   - **`README.md`**: Create human-readable GitHub-compatible summary with standard Markdown image tables using **relative paths** (`previews/<slug>_preview_*.png`, `<slug>.scad`, `<slug>.stl`, and `previews/<slug>_view.html` labeled `*(open locally in browser)*` — **never** `file://` URLs or `carousel` blocks), DFM metrology & PrusaSlicer print metrics table, and recommended 3D print settings.

9. **Platform Publishing Description (`<slug>_listing.md`) *(Optional)***:
   - Ready-to-paste model description tailored for 3D printing platforms (**MakerWorld**, **Printables**, **Thingiverse**, etc.) with no local `file://` links.
   - Generate `models/<slug>/<agent>/<slug>_listing.md` immediately if the user requested it; otherwise, **offer** to generate it as the final step when presenting the finished model.
   - Include: searchable title, 1–2 sentence summary, suggested category & tags, key features & dimensions, OpenSCAD Customizer / Parametric Model Maker notes, recommended print settings (layer height, walls, infill, supports, estimated time/filament), assembly/insert notes (if applicable), and suggested license.