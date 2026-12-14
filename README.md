# OpenSCAD Agent Skill Suite

[![OpenSCAD](https://img.shields.io/badge/OpenSCAD-2021.01+-orange.svg)](https://openscad.org)
[![Antigravity](https://img.shields.io/badge/Google_Antigravity-Agent_Skill-blue.svg)](https://github.com/topics/antigravity)
[![BOSL2](https://img.shields.io/badge/Library-BOSL2-green.svg)](https://github.com/BelfrySCAD/BOSL2)
[![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)](LICENSE)

An agent-driven skill suite for **OpenSCAD** parametric 3D model generation, FDM printability validation, headless preview rendering, and slicer CLI metric calculation.

| Parametric Model Render (`/preview-scad`) | Slicer & Printability Metrics (`/export-stl`) |
|:---:|:---:|
| ![OpenSCAD preview](media/OpenSCAD_Model.png) | ![Slicer preview](media/Cura_Model.png) |

---

## 🎯 Use Cases

**Ideal for:**
- Parametric electronics enclosures, project housings, and custom brackets
- Functional mechanical parts with specified tolerances, snap fits, and clearances
- Automated, closed-loop 3D model generation and CLI rendering pipelines

**Not intended for:**
- Sculpted or organic 3D shapes (sculpting mesh modeling)
- High-polygon mesh repair, topology retopology, or raw character modeling

---

## 🔄 Agent Workflow Architecture

The agent operates in a spec-driven, closed-loop multi-modal feedback cycle:

```mermaid
graph TD
    A["User Prompt"] --> B["Spec Review Gate (spec.md)"]
    B --> C["/openscad-designer (Parametric .scad)"]
    C --> D["scad_cli.py render (previews/*.png)"]
    D --> E["/fdm-printability-auditor + Vision Inspection"]
    C --> E
    E --> F{"Printable & Visually Sound?"}
    F -- "No (Iterate)" --> C
    F -- "Yes" --> G["scad_cli.py validate & export (.stl)"]
    G --> H["scad_cli.py slice (Manifold, Supports, Time, Filament & Bed Fit)"]
    H --> I{"Fits Reference Printer Bed?"}
    I -- "No (Optional)" --> J["Generate Printer-Fit parameterSet (.json) & Re-Slice"]
    I -- "Yes" --> K["README, Log & Optional Platform Listing (.md)"]
    J --> K
```

---

## ⚡ Quickstart

### 1. Setup

Choose how you want to run the skill suite:

- **Option A (Standalone Workspace):** Clone this repository and open the folder in **Google Antigravity IDE**.
  ```bash
  git clone https://github.com/alos-source/openSCADSkill.git
  ```
- **Option B (Add to Existing Project):** Copy the `.agents/` and `ai/` directories into your current workspace root:
  ```bash
  # PowerShell / Bash
  cp -r .agents/ ai/ /path/to/your/workspace/
  ```

### 2. Prerequisites

- **OpenSCAD 2021.01+** on PATH or configured via `OPENSCAD_PATH` (e.g. `C:\Program Files\OpenSCAD\openscad.com`).
- **[`uv`](https://docs.astral.sh/uv/)** for running the cross-platform Python CLI (`ai/shared/scripts/scad_cli.py`) and unit tests.
- **BOSL2 Library** *(Required for BOSL2 models)*: The agent automatically detects if BOSL2 is missing in your OpenSCAD libraries directory and offers to clone it on demand. Alternatively, install it manually:
  ```bash
  # Windows (PowerShell)
  git clone https://github.com/BelfrySCAD/BOSL2.git "$HOME\Documents\OpenSCAD\libraries\BOSL2"
  ```
- *(Optional, Recommended)* **PrusaSlicer CLI** (`prusa-slicer-console`) for automated print time, filament weight/cost, support detection, and printer bed-fit verification. Ships with a ready-to-use **Creality Ender-3 S1 Pro + PLA** reference profile (`ai/shared/slicer/ender3_s1_pro_pla.ini`), overridable via `--profile <your.ini>`.

### 3. Example Prompts & CLI Usage

Run prompts directly in your agent interface (Google Antigravity IDE or GitHub Copilot):

```bash
# Core Workflow: Spec review -> parametric SCAD -> renders -> STL -> slicer verification -> optional listing
/openscad-designer Create a 2-part self-draining soap holder with snap fits

# Inspect multi-view renders of an existing model
/preview-scad models/soap-holder/gemini/soap-holder.scad

# Audit FDM printability & overhangs
/fdm-printability-auditor models/soap-holder/gemini/soap-holder.scad

# (Experimental) Generate rounded enclosure with BOSL2 attachments
# /openscad-bosl2-designer Create a parametric junction box with rounded corners and M3 screw bosses
```

Or invoke the cross-platform runner directly from the terminal:

```bash
# Verify OpenSCAD, libraries, and slicer installation
uv run python ai/shared/scripts/scad_cli.py doctor

# Render multi-view previews into previews/ and archive to history/iter_1/
uv run python ai/shared/scripts/scad_cli.py render models/<slug>/<agent>/<slug>.scad --multiview --iteration 1

# Compile-check (--hardwarnings) and export binary STL (supports OpenSCAD Customizer presets via -P)
uv run python ai/shared/scripts/scad_cli.py validate models/<slug>/<agent>/<slug>.scad
uv run python ai/shared/scripts/scad_cli.py export models/<slug>/<agent>/<slug>.scad [-P <preset_name>]

# Programmatic STL metrology & 0-100 DFM score (watertightness, bed contact, overhangs, part gaps)
uv run python ai/shared/scripts/scad_cli.py inspect models/<slug>/<agent>/<slug>.stl --json

# Generate self-contained Three.js interactive browser viewer (orbit, wireframe, Z cross-section slider)
uv run python ai/shared/scripts/scad_cli.py view models/<slug>/<agent>/<slug>.stl [--open]

# Estimate print time, filament weight/cost, supports & bed fit (default: Ender-3 S1 Pro · PLA)
uv run python ai/shared/scripts/scad_cli.py slice models/<slug>/<agent>/<slug>.stl --check-supports --json

# Optional: run as a local MCP server (PEP 723 auto-provisions `mcp` for Claude Code, Cursor, Codex, Windsurf)
uv run --script ai/shared/scripts/scad_mcp.py

# Run CLI, metrology, viewer & MCP unit tests
uv run python -m unittest discover -s tests -v
```

---

## 🧩 Available Skills

### Core Skills (Shipped in Main Repository)

| Command | Engine / Library | Focus / Capabilities | Output |
|---|---|---|---|
| `/openscad-designer` | Vanilla OpenSCAD | Pure SCAD geometry, CSG operations & basic primitives | `.scad` |
| `/preview-scad` | OpenSCAD CLI | Headless offscreen 3D viewport rendering (`--imgsize`) | `.png` |
| `/fdm-printability-auditor` | Rule Engine | Wall thickness, overhang angles, clearances & collision checks | Audit Report |
| `/export-stl` | OpenSCAD CLI | Convert parametric `.scad` to binary `.stl` mesh | `.stl` |
| `/validate-model` | Geometry Auditor | Validate geometry parameters, sanity limits & overhangs | Validation Log |

### 🧪 Experimental Skills (In Active Development)

> [!NOTE]
> The following skills are currently under active development, prototyping, and benchmarking. They are being stabilized and will be merged into the main release once validated.

| Command | Status | Engine / Library | Focus / Capabilities | Output |
|---|:---:|---|---|---|
| `/openscad-bosl2-designer` | 🧪 Experimental | BOSL2 Library | Advanced attachments, anchors, mask rounding & fillets | `.scad` |
| `/openscad-enclosure-designer` | 🧪 Experimental | jl_scad + BOSL2 | PCB project boxes, standoffs, vents & snap-fit lids | `.scad` |
| `/stl-to-openscad` | 🧪 Experimental | Mesh Converter | Re-import or reference STL meshes inside OpenSCAD | `.scad` |
| `/gh-issue-model-bot` | 🧪 Experimental | GitHub Actions API | Scans GitHub issues for model prompts, generates CAD & replies | Issue PR / Comment |
| `/reference-benchmark-analyst` | 🧪 Experimental | Repos & Web Parser | Benchmark external CAD repos, compare features & tech stacks | Markdown Proposal |

---

## 📦 Featured Model Showcase

This repository includes tracked reference models in [`samples/`](samples/):

- 🎲 **[Hexagon Dice Tray](samples/hexagon-dice-tray/gemini)** — Regular hexagonal tray with 105° flared walls, 5 mm anti-catch fillet, 3 mm cardboard floor pocket, `Ender3_S1_Pro_185mm` parameterSet & MakerWorld/Printables listing
- 🔩 **[Fasteners & Magnets Fit-Test Kit](samples/fasteners-magnets-fit-kit/gemini)** — 3-plate calibration kit covering M2.5–M6 SHCS, countersinks, hex nut traps, heat-set inserts, disc/bar neodymium magnets & `+0.05`–`+0.35 mm` tolerance strip (`DFM 100/100`, `0.0°` overhangs, interactive 3D viewer & standalone STLs)
- ⚙️ **[Mechanics Bearing & Washer Fit-Test Kit](samples/mechanics-bearing-fit-kit/gemini)** — 3-plate calibration kit covering 8 ISO ball bearings (`693ZZ`–`608ZZ`), `+0.1`–`+0.4 mm` press-fit tolerance strip, DIN 125 `M3`–`M8` washer counterbores & axle posts (`DFM 100/100`, `0.0°` overhangs, interactive 3D viewer & standalone STLs)
- ⚡ **[Shelly & WAGO Holders Kit](samples/shelly-wago-holders/gemini)** — 10 ready-to-print snap-in holders for Shelly 1 Gen3, Shelly Plus 1 Mini, WAGO 221-41x/2411 & WAGO 2273-20x (`DFM 100/100`, interactive 3D viewer & standalone STLs)
- 🔽 **[Sorting Tray Corner Funnel](samples/sorting-tray-corner-funnel/gemini)** — Single-piece parts tray with integrated corner pouring spout, stacking step & Customizer presets
- 💡 **[Philips Hue Smart Button v2 Base](samples/hue-smart-button-v2-base)** — Wall adapter for German System 55 & 80×80 mm light switch frames with open/internal magnet pocket
- 📷 **[GoPro Battery Box](samples/gopro-battery-box/gopro12_battery_box.md)** — Compact multi-battery travel case with sliding lid & collision-free microSD finger notches *(includes real print photo)*
- 🚪 **[WC Doorframe Sign](samples/wc-doorframe-sign)** — Dual-color doorframe sign with chamfered corner mounting *(includes real print photo)*

---

## 📁 Repository Structure

```
openSCADSkill/
├── .agents/
│   ├── AGENTS.md
│   └── skills/
│       ├── openscad-designer/          # Core: Spec gate, parametric SCAD, verification & optional listing
│       ├── preview-scad/               # Core: Headless CLI multi-angle rendering
│       ├── fdm-printability-auditor/   # Core: FDM printability validation & slicer checks
│       ├── export-stl/                 # Core: Binary STL export & slicer metrics
│       ├── validate-model/             # Core: Geometry & parameter auditor
│       ├── openscad-bosl2-designer/    # [Experimental] BOSL2 anchor & attachments
│       ├── openscad-enclosure-designer/# [Experimental] Enclosure builder (jl_scad)
│       ├── stl-to-openscad/            # [Experimental] STL mesh re-import
│       ├── gh-issue-model-bot/         # [Experimental] Issue-driven model bot
│       └── reference-benchmark-analyst/# [Experimental] External CAD benchmark tool
├── .github/
│   └── agents/
│       └── openscad-designer.agent.md  # GitHub Copilot agent (delegates to shared skill)
├── ai/
│   └── shared/
│       ├── instructions/               # Shared workflow rules & hardware/tolerance libraries
│       ├── scad/lib/                   # Reusable OpenSCAD modules (boards, connectors, fasteners, magnets, mechanics, shelly, wago)
│       ├── scripts/                    # Cross-platform uv CLI (scad_cli.py), STL metrology/viewer (stl_metrology.py) & MCP wrapper (scad_mcp.py)
│       └── slicer/                     # Reference slicer profiles (ender3_s1_pro_pla.ini)
├── tests/                              # Unit tests (test_scad_cli.py, test_stl_metrology.py)
├── .mcp.json                           # Local MCP server manifest (uv run --script ai/shared/scripts/scad_mcp.py)
├── media/
├── samples/                            # Tracked reference models, presets & visual previews
├── models/                             # Local runtime directory for generated outputs (.gitignore)
├── pyproject.toml
└── uv.lock
```

---

## 🛠️ Tested Environment

- **OS**: Windows 11, Linux, macOS
- **IDE / Agents**: Google Antigravity IDE V2.1.1+, VS Code + GitHub Copilot
- **Runtime / Shell**: Python 3.12+ (via `uv`), PowerShell 5.1/7+ or Bash
- **CAD**: OpenSCAD 2021.01+
- **Slicers (Optional)**: PrusaSlicer 2.9.x CLI (reference profile: Creality Ender-3 S1 Pro · PLA), OrcaSlicer CLI

---

## 🔗 Related Links

- [OpenSCAD Official Website](https://openscad.org)
- [BOSL2 Library Documentation](https://github.com/BelfrySCAD/BOSL2)
- [OpenSCAD MCP Server](https://github.com/fboldo/openscad-mcp-server)
- [OpenSCAD Skill Reference](https://github.com/swh/openscad-skill)

---

## 📜 License

[MIT License](LICENSE)