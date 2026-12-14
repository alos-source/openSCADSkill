#!/usr/bin/env python3
"""Cross-platform OpenSCAD runner for agentic rendering, export, and validation."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import stl_metrology  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[3]
SHARED_SCAD_LIB = REPO_ROOT / "ai" / "shared" / "scad" / "lib"
DEFAULT_SLICER_PROFILE = REPO_ROOT / "ai" / "shared" / "slicer" / "ender3_s1_pro_pla.ini"

WINDOWS_OPENSCAD_CANDIDATES = (
    r"C:\Program Files\OpenSCAD\openscad.com",
    r"C:\Program Files\Tools\openSCAD\openscad.com",
)
MACOS_OPENSCAD_CANDIDATES = (
    "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD",
)
LINUX_OPENSCAD_CANDIDATES = (
    "/usr/bin/openscad",
    "/usr/local/bin/openscad",
)

SLICER_CANDIDATES: dict[str, tuple[str, ...]] = {
    "prusaslicer": (
        "prusa-slicer-console",
        "prusa-slicer",
        r"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe",
        r"C:\Program Files\Tools\PrusaSlicer\prusa-slicer-console.exe",
        "/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer",
        "/usr/bin/prusa-slicer",
    ),
    "orcaslicer": (
        "orca-slicer",
        r"C:\Program Files\OrcaSlicer\orca-slicer.exe",
        "/usr/bin/orca-slicer",
    ),
    "curaengine": (
        "curaengine",
        "CuraEngine",
        r"C:\Program Files\UltiMaker Cura\CuraEngine.exe",
    ),
}


@dataclass(frozen=True)
class CameraPreset:
    """Camera configuration for a standardized multi-view render."""

    name: str
    suffix: str
    camera: str
    projection: str | None = None
    autocenter: bool = True
    viewall: bool = True
    default_part: str | None = None


CAMERA_PRESETS: dict[str, CameraPreset] = {
    "iso": CameraPreset(
        name="iso",
        suffix="_preview_iso.png",
        camera="0,0,0,60,0,315,200",
    ),
    "side": CameraPreset(
        name="side",
        suffix="_preview_side.png",
        camera="0,0,0,90,0,90,200",
    ),
    "top": CameraPreset(
        name="top",
        suffix="_preview_top.png",
        camera="0,0,0,0,0,0,200",
        projection="ortho",
    ),
    "bottom": CameraPreset(
        name="bottom",
        suffix="_preview_bottom.png",
        camera="0,0,0,180,0,0,200",
        projection="ortho",
    ),
    "print_bed": CameraPreset(
        name="print_bed",
        suffix="_preview_print_bed.png",
        camera="0,0,0,120,0,315,200",
        default_part="print_bed",
    ),
}

DEFAULT_MULTIVIEW_ORDER = ("iso", "side", "top", "bottom", "print_bed")


class ScadRunnerError(RuntimeError):
    """Raised when configuration, inputs, or OpenSCAD execution fail."""


def _safe_is_file(path: Path) -> bool:
    """Return True if path is an accessible regular file, False on missing or PermissionError."""
    try:
        return path.is_file()
    except OSError:
        return False


def find_openscad(
    platform_name: str | None = None,
    env: dict[str, str] | None = None,
) -> Path:
    """Locate the OpenSCAD CLI binary across Windows, macOS, and Linux."""
    env_map = os.environ if env is None else env
    plat = platform_name or sys.platform

    override = env_map.get("OPENSCAD_PATH", "").strip()
    if override:
        override_path = Path(override)
        if _safe_is_file(override_path):
            return override_path
        raise ScadRunnerError(f"OPENSCAD_PATH does not point to a file: {override}")

    if plat.startswith("win"):
        prog_files = env_map.get("ProgramFiles", r"C:\Program Files")
        candidates: list[str] = [
            *WINDOWS_OPENSCAD_CANDIDATES,
            str(Path(prog_files) / "OpenSCAD" / "openscad.com"),
        ]
        # Prefer openscad.com on Windows so CLI invocations stay synchronous.
        for cmd_name in ("openscad.com", "openscad"):
            found = shutil.which(cmd_name)
            if found:
                return Path(found)
    elif plat == "darwin":
        found = shutil.which("openscad")
        if found:
            return Path(found)
        candidates = list(MACOS_OPENSCAD_CANDIDATES)
    else:
        found = shutil.which("openscad")
        if found:
            return Path(found)
        candidates = list(LINUX_OPENSCAD_CANDIDATES)

    for candidate in candidates:
        candidate_path = Path(candidate)
        if _safe_is_file(candidate_path):
            return candidate_path

    raise ScadRunnerError(
        "OpenSCAD CLI was not found. Install OpenSCAD, add it to PATH, "
        "or set OPENSCAD_PATH."
    )


def find_slicers() -> dict[str, str]:
    """Discover installed slicer CLIs on PATH or standard install locations."""
    discovered: dict[str, str] = {}
    for name, candidates in SLICER_CANDIDATES.items():
        for candidate in candidates:
            resolved = shutil.which(candidate)
            if resolved:
                discovered[name] = resolved
                break
            if _safe_is_file(Path(candidate)):
                discovered[name] = candidate
                break
    return discovered


def find_openscad_libraries(
    platform_name: str | None = None,
    home: Path | None = None,
) -> dict[str, object]:
    """Check whether BOSL2 and jl_scad are installed in standard library dirs."""
    plat = platform_name or sys.platform
    user_home = home or Path.home()
    if plat.startswith("win") or plat == "darwin":
        lib_root = user_home / "Documents" / "OpenSCAD" / "libraries"
    else:
        lib_root = user_home / ".local" / "share" / "OpenSCAD" / "libraries"

    return {
        "library_dir": str(lib_root),
        "BOSL2": _safe_is_file(lib_root / "BOSL2" / "std.scad"),
        "jl_scad": _safe_is_file(lib_root / "jl_scad" / "box.scad"),
    }


def build_openscad_env(
    base_env: dict[str, str] | None = None,
    lib_dir: Path | None = None,
) -> dict[str, str]:
    """Return process environment with shared SCAD libraries added to OPENSCADPATH."""
    env = dict(os.environ if base_env is None else base_env)
    shared_lib = lib_dir or SHARED_SCAD_LIB
    if not shared_lib.is_dir():
        return env

    shared_str = str(shared_lib)
    existing = env.get("OPENSCADPATH", "").strip()
    if not existing:
        env["OPENSCADPATH"] = shared_str
        return env

    parts = [p for p in existing.split(os.pathsep) if p]
    if shared_str not in parts:
        env["OPENSCADPATH"] = os.pathsep.join([shared_str, *parts])
    return env


def parse_size(size: str) -> str:
    """Validate WxH image size and return OpenSCAD's W,H format."""
    match = re.fullmatch(r"\s*(\d+)\s*[xX,]\s*(\d+)\s*", size)
    if not match:
        raise ScadRunnerError(f"Invalid image size '{size}'. Expected WxH (e.g. 800x600).")
    width, height = int(match.group(1)), int(match.group(2))
    if width <= 0 or height <= 0:
        raise ScadRunnerError(f"Image dimensions must be positive: '{size}'.")
    return f"{width},{height}"


def has_print_bed_selector(scad_file: Path) -> bool:
    """Return True if the .scad file defines a `part` selector with a `print_bed` mode."""
    try:
        content = scad_file.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    has_part_var = re.search(r"(?m)^\s*part\s*=", content) is not None
    has_print_bed = '"print_bed"' in content
    return has_part_var and has_print_bed


def maybe_wrap_headless(
    cmd: Sequence[str],
    needs_display: bool,
    platform_name: str | None = None,
    env: dict[str, str] | None = None,
) -> list[str]:
    """Wrap Linux image-rendering commands with xvfb-run when no display server is active."""
    plat = platform_name or sys.platform
    env_map = os.environ if env is None else env
    cmd_list = list(cmd)

    if not needs_display or not plat.startswith("linux"):
        return cmd_list
    if env_map.get("DISPLAY") or env_map.get("WAYLAND_DISPLAY"):
        return cmd_list

    xvfb = shutil.which("xvfb-run")
    if xvfb:
        return [xvfb, "-a", *cmd_list]
    return cmd_list


def build_render_command(
    openscad_bin: Path,
    input_file: Path,
    output_file: Path,
    size: str = "800x600",
    preset: CameraPreset | None = None,
    part: str | None = None,
    full_render: bool = False,
    hardwarnings: bool = False,
    param_file: Path | None = None,
    param_set: str | None = None,
) -> list[str]:
    """Construct the OpenSCAD CLI argument list for rendering a preview image."""
    cmd: list[str] = [str(openscad_bin), "--imgsize", parse_size(size)]
    if param_file is not None:
        cmd.extend(["-p", str(param_file)])
    if param_set:
        cmd.extend(["-P", param_set])
    if preset is not None:
        cmd.extend(["--camera", preset.camera])
        if preset.projection:
            cmd.extend(["--projection", preset.projection])
        if preset.autocenter:
            cmd.append("--autocenter")
        if preset.viewall:
            cmd.append("--viewall")
    if full_render:
        cmd.append("--render")
    if hardwarnings:
        cmd.append("--hardwarnings")
    if part:
        cmd.extend(["-D", f'part="{part}"'])
    cmd.extend(["-o", str(output_file), str(input_file)])
    return cmd


def build_export_command(
    openscad_bin: Path,
    input_file: Path,
    output_file: Path,
    export_format: str = "binstl",
    part: str | None = None,
    hardwarnings: bool = False,
    param_file: Path | None = None,
    param_set: str | None = None,
) -> list[str]:
    """Construct the OpenSCAD CLI argument list for STL export."""
    cmd: list[str] = [str(openscad_bin), "--export-format", export_format]
    if param_file is not None:
        cmd.extend(["-p", str(param_file)])
    if param_set:
        cmd.extend(["-P", param_set])
    if hardwarnings:
        cmd.append("--hardwarnings")
    if part:
        cmd.extend(["-D", f'part="{part}"'])
    cmd.extend(["-o", str(output_file), str(input_file)])
    return cmd


def extract_openscad_warnings(stderr: str) -> list[str]:
    """Extract WARNING and ERROR lines from OpenSCAD CLI output."""
    findings: list[str] = []
    for raw_line in stderr.splitlines():
        line = raw_line.strip()
        if line.startswith(("WARNING:", "ERROR:")):
            findings.append(line)
    return findings


def invoke_openscad(
    cmd: Sequence[str],
    env: dict[str, str],
    needs_display: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Execute an OpenSCAD command and raise ScadRunnerError on failure."""
    wrapped = maybe_wrap_headless(cmd, needs_display=needs_display, env=env)
    try:
        proc = subprocess.run(
            wrapped,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as exc:
        raise ScadRunnerError(f"Failed to launch OpenSCAD ({wrapped[0]}): {exc}") from exc

    if proc.returncode != 0:
        details = (proc.stderr or proc.stdout or "").strip()
        raise ScadRunnerError(
            f"OpenSCAD exited with code {proc.returncode}: {' '.join(wrapped)}\n{details}"
        )
    return proc


def archive_iteration(files: Sequence[Path], base_dir: Path, iteration: int) -> list[Path]:
    """Copy rendered files into history/iter_<N>/ and return archived paths."""
    if iteration <= 0:
        return []
    history_dir = base_dir / "history" / f"iter_{iteration}"
    history_dir.mkdir(parents=True, exist_ok=True)
    archived: list[Path] = []
    for src in files:
        if src.is_file():
            dst = history_dir / src.name
            shutil.copy2(src, dst)
            archived.append(dst)
    return archived


def resolve_views(views_arg: str | None) -> list[CameraPreset]:
    """Parse a comma-separated view list into CameraPreset objects."""
    if not views_arg:
        return [CAMERA_PRESETS[name] for name in DEFAULT_MULTIVIEW_ORDER]

    presets: list[CameraPreset] = []
    for raw_name in views_arg.split(","):
        name = raw_name.strip().lower()
        if not name:
            continue
        if name not in CAMERA_PRESETS:
            valid = ", ".join(CAMERA_PRESETS.keys())
            raise ScadRunnerError(f"Unknown view '{name}'. Valid views: {valid}")
        presets.append(CAMERA_PRESETS[name])

    if not presets:
        raise ScadRunnerError("No valid views specified.")
    return presets


def _resolve_param_set(
    input_file: Path,
    param_file_arg: str | None,
    param_set_arg: str | None,
) -> tuple[Path | None, str | None]:
    """Resolve optional OpenSCAD Customizer parameterSet file (-p) and preset (-P).

    Validates that the requested preset exists in `parameterSets` because OpenSCAD
    silently ignores unknown `-P` names and falls back to default values.
    """
    param_file: Path | None = None
    if param_file_arg:
        param_file = Path(param_file_arg).resolve()
        if not param_file.is_file():
            raise ScadRunnerError(f"Parameter file not found: {param_file}")
    elif param_set_arg:
        candidate = input_file.with_suffix(".json")
        if not candidate.is_file():
            raise ScadRunnerError(
                f"Preset '{param_set_arg}' requested, but no companion JSON file found: {candidate}"
            )
        param_file = candidate

    if param_file and param_set_arg:
        try:
            data = json.loads(param_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ScadRunnerError(f"Failed to parse parameter file {param_file}: {exc}") from exc
        param_sets = data.get("parameterSets") if isinstance(data, dict) else None
        if not isinstance(param_sets, dict) or param_set_arg not in param_sets:
            available = ", ".join(sorted(param_sets.keys())) if isinstance(param_sets, dict) else "none"
            raise ScadRunnerError(
                f"Preset '{param_set_arg}' not found in {param_file.name}. Available presets: {available}"
            )
    return param_file, param_set_arg


def run_render(args: argparse.Namespace) -> dict[str, object]:
    """Execute the `render` subcommand and return a structured result payload."""
    input_file = Path(args.input_file).resolve()
    if not input_file.is_file():
        raise ScadRunnerError(f"Input file not found: {input_file}")

    param_file, param_set = _resolve_param_set(
        input_file, getattr(args, "param_file", None), getattr(args, "preset", None)
    )

    source_file = input_file
    if args.highlight:
        highlight_file = input_file.with_suffix(".highlight.scad")
        if not highlight_file.is_file():
            raise ScadRunnerError(f"Highlight file not found: {highlight_file}")
        source_file = highlight_file

    openscad_bin = find_openscad()
    env = build_openscad_env()
    out_dir = input_file.parent
    preview_dir = out_dir / "previews"
    stem = input_file.stem
    supports_print_bed = has_print_bed_selector(source_file)

    generated: list[Path] = []
    warnings: list[str] = []

    if args.multiview or args.views:
        preview_dir.mkdir(parents=True, exist_ok=True)
        presets = resolve_views(args.views)
        for preset in presets:
            suffix = (
                preset.suffix.replace("_preview_", "_preview_highlight_")
                if args.highlight
                else preset.suffix
            )
            dest = preview_dir / f"{stem}{suffix}"
            part_value = args.part
            if part_value is None and preset.default_part == "print_bed" and supports_print_bed:
                part_value = "print_bed"

            cmd = build_render_command(
                openscad_bin=openscad_bin,
                input_file=source_file,
                output_file=dest,
                size=args.size,
                preset=preset,
                part=part_value,
                full_render=args.full_render,
                hardwarnings=args.hardwarnings,
                param_file=param_file,
                param_set=param_set,
            )
            if not args.json:
                print(f"Rendering ({preset.name}): {source_file} -> {dest}")
            proc = invoke_openscad(cmd, env=env, needs_display=True)
            warnings.extend(extract_openscad_warnings(proc.stderr))
            generated.append(dest)
    else:
        default_suffix = "_preview_highlight.png" if args.highlight else "_preview.png"
        dest = (
            Path(args.output_file).resolve()
            if args.output_file
            else preview_dir / f"{stem}{default_suffix}"
        )
        dest.parent.mkdir(parents=True, exist_ok=True)
        cmd = build_render_command(
            openscad_bin=openscad_bin,
            input_file=source_file,
            output_file=dest,
            size=args.size,
            preset=None,
            part=args.part,
            full_render=args.full_render,
            hardwarnings=args.hardwarnings,
            param_file=param_file,
            param_set=param_set,
        )
        if not args.json:
            print(f"Rendering: {source_file} -> {dest}")
        proc = invoke_openscad(cmd, env=env, needs_display=True)
        warnings.extend(extract_openscad_warnings(proc.stderr))
        generated.append(dest)

    archived = archive_iteration(generated, base_dir=out_dir, iteration=args.iteration)
    if archived and not args.json:
        print(f"Archived iteration {args.iteration} ({len(archived)} files)")

    return {
        "status": "ok",
        "command": "render",
        "openscad": str(openscad_bin),
        "input": str(source_file),
        "outputs": [str(p) for p in generated],
        "archived": [str(p) for p in archived],
        "warnings": list(dict.fromkeys(warnings)),
    }


def run_export(args: argparse.Namespace) -> dict[str, object]:
    """Execute the `export` subcommand and return a structured result payload."""
    input_file = Path(args.input_file).resolve()
    if not input_file.is_file():
        raise ScadRunnerError(f"Input file not found: {input_file}")

    param_file, param_set = _resolve_param_set(
        input_file, getattr(args, "param_file", None), getattr(args, "preset", None)
    )
    openscad_bin = find_openscad()
    env = build_openscad_env()
    dest = Path(args.output_file).resolve() if args.output_file else input_file.with_suffix(".stl")
    dest.parent.mkdir(parents=True, exist_ok=True)

    part_value = args.part
    if part_value is None and not args.no_auto_part and has_print_bed_selector(input_file):
        part_value = "print_bed"

    cmd = build_export_command(
        openscad_bin=openscad_bin,
        input_file=input_file,
        output_file=dest,
        export_format=args.format,
        part=part_value,
        hardwarnings=args.hardwarnings,
        param_file=param_file,
        param_set=param_set,
    )
    if not args.json:
        print(f"Exporting: {input_file} -> {dest}")
    proc = invoke_openscad(cmd, env=env, needs_display=False)
    warnings = extract_openscad_warnings(proc.stderr)

    return {
        "status": "ok",
        "command": "export",
        "openscad": str(openscad_bin),
        "input": str(input_file),
        "output": str(dest),
        "part": part_value,
        "size_bytes": dest.stat().st_size if dest.is_file() else 0,
        "warnings": list(dict.fromkeys(warnings)),
    }


def run_validate(args: argparse.Namespace) -> dict[str, object]:
    """Validate OpenSCAD compilation/warnings and write a validation report."""
    input_file = Path(args.input_file).resolve()
    if not input_file.is_file():
        raise ScadRunnerError(f"Input file not found: {input_file}")

    param_file, param_set = _resolve_param_set(
        input_file, getattr(args, "param_file", None), getattr(args, "preset", None)
    )
    openscad_bin = find_openscad()
    env = build_openscad_env()
    part_value = args.part
    if part_value is None and has_print_bed_selector(input_file):
        part_value = "print_bed"

    with tempfile.TemporaryDirectory(prefix="scad_validate_") as tmp_dir:
        tmp_stl = Path(tmp_dir) / f"{input_file.stem}.stl"
        cmd = build_export_command(
            openscad_bin=openscad_bin,
            input_file=input_file,
            output_file=tmp_stl,
            export_format="binstl",
            part=part_value,
            hardwarnings=True,
            param_file=param_file,
            param_set=param_set,
        )
        proc = invoke_openscad(cmd, env=env, needs_display=False)
        warnings = extract_openscad_warnings(proc.stderr)
        stl_bytes = tmp_stl.stat().st_size if tmp_stl.is_file() else 0

    if stl_bytes <= 84:
        raise ScadRunnerError(
            f"Validation failed: exported STL is empty ({stl_bytes} bytes)."
        )

    checklist_path = input_file.parent / f"{input_file.stem}_validation.txt"
    checklist_lines = [
        "Model validation checklist",
        "==========================",
        f"- OpenSCAD compile & --hardwarnings: [x] ({stl_bytes} bytes STL)",
        "- Geometry reviewed: [ ]",
        "- Preview checked: [ ]",
        "- Overhangs acceptable: [ ]",
        "- Supports avoided where possible: [ ]",
        "- Printed successfully: [ ]",
        "- Notes:",
    ]
    checklist_path.write_text("\n".join(checklist_lines) + "\n", encoding="utf-8")

    if not args.json:
        print(f"Validation passed ({stl_bytes} bytes STL). Checklist written to {checklist_path}")

    return {
        "status": "ok",
        "command": "validate",
        "openscad": str(openscad_bin),
        "input": str(input_file),
        "part": part_value,
        "stl_bytes": stl_bytes,
        "checklist_path": str(checklist_path),
        "warnings": list(dict.fromkeys(warnings)),
    }


def parse_bed_dimensions_from_ini(profile_path: Path | None) -> tuple[float, float, float]:
    """Read (bed_x, bed_y, max_z) in mm from a PrusaSlicer .ini profile."""
    bed_x, bed_y, max_z = 220.0, 220.0, 270.0
    if profile_path is None or not profile_path.is_file():
        return bed_x, bed_y, max_z

    for raw_line in profile_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = (part.strip() for part in line.split("=", 1))
        if key == "bed_shape":
            xs: list[float] = []
            ys: list[float] = []
            for pair in value.split(","):
                match = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*[xX]\s*(-?\d+(?:\.\d+)?)\s*", pair)
                if match:
                    xs.append(float(match.group(1)))
                    ys.append(float(match.group(2)))
            if xs and ys:
                width = max(xs) - min(xs)
                depth = max(ys) - min(ys)
                if width > 0 and depth > 0:
                    bed_x, bed_y = width, depth
        elif key == "max_print_height":
            try:
                parsed_z = float(value)
                if parsed_z > 0:
                    max_z = parsed_z
            except ValueError:
                pass
    return bed_x, bed_y, max_z


def parse_prusaslicer_info(stdout: str) -> dict[str, object]:
    """Parse key-value geometry info emitted by `prusa-slicer-console --info`."""
    raw: dict[str, str] = {}
    for line in stdout.splitlines():
        match = re.match(r"^\s*([a-zA-Z0-9_]+)\s*=\s*(.+?)\s*$", line)
        if match:
            raw[match.group(1)] = match.group(2)

    def _float(key: str) -> float | None:
        if key not in raw:
            return None
        try:
            return round(float(raw[key]), 2)
        except ValueError:
            return None

    def _int(key: str) -> int | None:
        if key not in raw:
            return None
        try:
            return int(float(raw[key]))
        except ValueError:
            return None

    manifold_val = raw.get("manifold", "").lower()
    manifold: bool | None = None
    if manifold_val in ("yes", "true", "1"):
        manifold = True
    elif manifold_val in ("no", "false", "0"):
        manifold = False

    volume_mm3 = _float("volume")
    return {
        "manifold": manifold,
        "number_of_parts": _int("number_of_parts"),
        "number_of_facets": _int("number_of_facets"),
        "bounding_box_mm": {
            "x": _float("size_x"),
            "y": _float("size_y"),
            "z": _float("size_z"),
        },
        "min_z_mm": _float("min_z"),
        "model_volume_mm3": volume_mm3,
        "model_volume_cm3": round(volume_mm3 / 1000.0, 2) if volume_mm3 is not None else None,
    }


def parse_duration_seconds(duration: str) -> int | None:
    """Convert PrusaSlicer duration strings (e.g. '4h 12m 30s') into total seconds."""
    if not duration:
        return None
    matches = re.findall(r"(\d+)\s*([dhms])", duration.lower())
    if not matches:
        return None
    multipliers = {"d": 86400, "h": 3600, "m": 60, "s": 1}
    return sum(int(amount) * multipliers[unit] for amount, unit in matches)


def parse_prusaslicer_gcode(gcode_path: Path) -> dict[str, object]:
    """Extract print time, filament consumption, cost, and support metrics from G-code."""
    slicer_engine: str | None = None
    filament_mm: float | None = None
    filament_cm3: float | None = None
    filament_g: float | None = None
    filament_cost: float | None = None
    print_time: str | None = None
    support_material_flag: int | None = None
    support_extrusions = 0

    with gcode_path.open("r", encoding="utf-8", errors="ignore") as handle:
        for raw_line in handle:
            if not raw_line.startswith(";"):
                continue
            line = raw_line.strip()
            if slicer_engine is None and line.startswith("; generated by "):
                match = re.match(r"^;\s*generated by\s+(.+?)\s+on\s+", line)
                slicer_engine = match.group(1) if match else line.removeprefix("; generated by ").strip()
            elif line.startswith(";TYPE:Support"):
                support_extrusions += 1
            elif line.startswith("; filament used [mm] ="):
                try:
                    filament_mm = round(float(line.split("=", 1)[1].strip().split(",")[0]), 2)
                except ValueError:
                    pass
            elif line.startswith("; filament used [cm3] ="):
                try:
                    filament_cm3 = round(float(line.split("=", 1)[1].strip().split(",")[0]), 2)
                except ValueError:
                    pass
            elif line.startswith("; filament used [g] =") or line.startswith("; total filament used [g] ="):
                try:
                    val = round(float(line.split("=", 1)[1].strip().split(",")[0]), 2)
                    if val > 0 or filament_g is None:
                        filament_g = val
                except ValueError:
                    pass
            elif line.startswith("; filament cost =") or line.startswith("; total filament cost ="):
                try:
                    val = round(float(line.split("=", 1)[1].strip().split(",")[0]), 2)
                    if val > 0 or filament_cost is None:
                        filament_cost = val
                except ValueError:
                    pass
            elif line.startswith("; estimated printing time (normal mode) ="):
                print_time = line.split("=", 1)[1].strip()
            elif print_time is None and line.startswith("; estimated printing time ="):
                print_time = line.split("=", 1)[1].strip()
            elif line.startswith("; support_material ="):
                try:
                    support_material_flag = int(line.split("=", 1)[1].strip())
                except ValueError:
                    pass

    return {
        "slicer_engine": slicer_engine or "PrusaSlicer",
        "estimated_printing_time": print_time,
        "estimated_printing_time_seconds": parse_duration_seconds(print_time or ""),
        "filament_used_mm": filament_mm,
        "filament_used_cm3": filament_cm3,
        "filament_used_g": filament_g,
        "filament_cost": filament_cost,
        "support_material": support_material_flag,
        "support_extrusions": support_extrusions,
        "support_required": support_extrusions > 0,
    }


def build_slice_command(
    slicer_bin: Path,
    input_file: Path,
    output_gcode: Path,
    profile_path: Path | None = None,
    bed_shape: str | None = None,
    center: str | None = None,
    layer_height: float | None = None,
    fill_density: str | None = None,
    perimeters: int | None = None,
    filament_density: float | None = None,
    filament_cost: float | None = None,
    check_supports: bool = False,
    disable_skirts: bool = False,
) -> list[str]:
    """Construct the PrusaSlicer CLI argument list for slicing an STL to G-code."""
    cmd: list[str] = [str(slicer_bin)]
    if profile_path is not None:
        cmd.extend(["--load", str(profile_path)])
    if bed_shape:
        cmd.extend(["--bed-shape", bed_shape])
    if center:
        cmd.extend(["--center", center])
    if layer_height is not None:
        cmd.extend(["--layer-height", str(layer_height)])
    if fill_density:
        cmd.extend(["--fill-density", fill_density])
    if perimeters is not None:
        cmd.extend(["--perimeters", str(perimeters)])
    if filament_density is not None:
        cmd.extend(["--filament-density", str(filament_density)])
    if filament_cost is not None:
        cmd.extend(["--filament-cost", str(filament_cost)])
    if disable_skirts:
        cmd.extend(["--skirts", "0"])
    if check_supports:
        cmd.extend(["--support-material", "--support-material-auto"])
    cmd.extend(["--export-gcode", "-o", str(output_gcode), str(input_file)])
    return cmd


def invoke_slicer(cmd: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """Execute a slicer CLI command and raise ScadRunnerError on failure."""
    try:
        proc = subprocess.run(
            list(cmd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as exc:
        raise ScadRunnerError(f"Failed to launch slicer ({cmd[0]}): {exc}") from exc

    if proc.returncode != 0:
        details = (proc.stderr or proc.stdout or "").strip()
        raise ScadRunnerError(
            f"Slicer exited with code {proc.returncode}: {' '.join(cmd)}\n{details}"
        )
    return proc


def run_slice(args: argparse.Namespace) -> dict[str, object]:
    """Slice an STL with PrusaSlicer CLI to estimate print time, filament, and bed fit."""
    input_file = Path(args.input_file).resolve()
    if not input_file.is_file():
        raise ScadRunnerError(f"Input STL file not found: {input_file}")

    slicers = find_slicers()
    prusa_bin_str = slicers.get("prusaslicer")
    if not prusa_bin_str:
        raise ScadRunnerError(
            "PrusaSlicer CLI was not found on PATH or standard installation paths."
        )
    slicer_bin = Path(prusa_bin_str)

    profile_path: Path | None = None
    if args.profile:
        profile_path = Path(args.profile).resolve()
        if not profile_path.is_file():
            raise ScadRunnerError(f"Slicer profile not found: {profile_path}")
    elif DEFAULT_SLICER_PROFILE.is_file():
        profile_path = DEFAULT_SLICER_PROFILE

    bed_x, bed_y, max_z = parse_bed_dimensions_from_ini(profile_path)

    # 1. Inspect mesh geometry (--info)
    info_proc = invoke_slicer([str(slicer_bin), "--info", str(input_file)])
    info_metrics = parse_prusaslicer_info(info_proc.stdout)
    bbox = info_metrics["bounding_box_mm"]
    size_x = bbox["x"] if isinstance(bbox, dict) else None
    size_y = bbox["y"] if isinstance(bbox, dict) else None
    size_z = bbox["z"] if isinstance(bbox, dict) else None

    fits_bed = True
    bed_warning: str | None = None
    slice_bed_shape: str | None = None
    slice_center = f"{bed_x / 2:.1f},{bed_y / 2:.1f}"
    disable_skirts = False

    if isinstance(size_x, (int, float)) and isinstance(size_y, (int, float)) and isinstance(size_z, (int, float)):
        fits_normal = size_x <= bed_x and size_y <= bed_y and size_z <= max_z
        fits_rotated = size_y <= bed_x and size_x <= bed_y and size_z <= max_z
        fits_bed = fits_normal or fits_rotated
        if not fits_bed:
            bed_warning = (
                f"Model ({size_x:.2f} x {size_y:.2f} x {size_z:.2f} mm) exceeds "
                f"printer bed ({bed_x:.0f} x {bed_y:.0f} x {max_z:.0f} mm); "
                "sliced with enlarged virtual bed for time/filament estimation."
            )
            virt_x = max(bed_x, float(math.ceil(size_x + 24)))
            virt_y = max(bed_y, float(math.ceil(size_y + 24)))
            slice_bed_shape = f"0x0,{virt_x:.0f}x0,{virt_x:.0f}x{virt_y:.0f},0x{virt_y:.0f}"
            slice_center = f"{virt_x / 2:.1f},{virt_y / 2:.1f}"
        elif not fits_normal and fits_rotated:
            # Fits on bed when rotated 90 deg; enlarge virtual bed slightly so CLI can slice unrotated STL
            virt_x = max(bed_x, float(math.ceil(size_x + 24)))
            virt_y = max(bed_y, float(math.ceil(size_y + 24)))
            slice_bed_shape = f"0x0,{virt_x:.0f}x0,{virt_x:.0f}x{virt_y:.0f},0x{virt_y:.0f}"
            slice_center = f"{virt_x / 2:.1f},{virt_y / 2:.1f}"
        elif size_x > bed_x - 10 or size_y > bed_y - 10:
            disable_skirts = True

    keep_gcode = bool(args.keep_gcode or args.output_file)
    if args.output_file:
        gcode_path = Path(args.output_file).resolve()
        gcode_path.parent.mkdir(parents=True, exist_ok=True)
        cleanup_dir: tempfile.TemporaryDirectory[str] | None = None
    elif args.keep_gcode:
        gcode_path = input_file.with_suffix(".gcode")
        cleanup_dir = None
    else:
        cleanup_dir = tempfile.TemporaryDirectory(prefix="scad_slice_")
        gcode_path = Path(cleanup_dir.name) / f"{input_file.stem}.gcode"

    try:
        cmd = build_slice_command(
            slicer_bin=slicer_bin,
            input_file=input_file,
            output_gcode=gcode_path,
            profile_path=profile_path,
            bed_shape=slice_bed_shape,
            center=slice_center,
            layer_height=args.layer_height,
            fill_density=args.infill,
            perimeters=args.perimeters,
            filament_density=args.filament_density,
            filament_cost=args.filament_cost,
            check_supports=args.check_supports,
            disable_skirts=disable_skirts,
        )
        invoke_slicer(cmd)
        if not gcode_path.is_file():
            raise ScadRunnerError(
                f"PrusaSlicer completed without writing G-code: {gcode_path}"
            )
        gcode_metrics = parse_prusaslicer_gcode(gcode_path)
    finally:
        if cleanup_dir is not None:
            cleanup_dir.cleanup()

    payload: dict[str, object] = {
        "status": "ok",
        "command": "slice",
        "input": str(input_file),
        "profile": str(profile_path) if profile_path else None,
        "printer_bed_mm": {"x": bed_x, "y": bed_y, "z": max_z},
        "fits_bed": fits_bed,
        "bed_warning": bed_warning,
        "gcode_path": str(gcode_path) if keep_gcode else None,
        **info_metrics,
        **gcode_metrics,
    }

    if not args.json:
        print(f"Slicer: {payload['slicer_engine']} (Profile: {profile_path.name if profile_path else 'default'})")
        print(f"Manifold: {'yes' if payload['manifold'] else 'no'} | Parts: {payload['number_of_parts']} | Facets: {payload['number_of_facets']}")
        print(f"Bounding Box: {size_x} x {size_y} x {size_z} mm | Fits Bed ({bed_x:.0f}x{bed_y:.0f}x{max_z:.0f} mm): {'YES' if fits_bed else 'NO'}")
        if bed_warning:
            print(f"Warning: {bed_warning}")
        print(f"Estimated Print Time: {payload['estimated_printing_time']}")
        print(
            f"Filament Used: {payload['filament_used_g']} g | "
            f"{payload['filament_used_cm3']} cm3 | "
            f"{payload['filament_used_mm']} mm | Est. Cost: {payload['filament_cost']}"
        )
        print(f"Supports Required: {'YES' if payload['support_required'] else 'NO'} (support_extrusions={payload['support_extrusions']})")

    return payload


def run_inspect(args: argparse.Namespace) -> dict[str, object]:
    """Run zero-dependency STL metrology and DFM scoring on an exported STL."""
    input_file = Path(args.input_file).resolve()
    if not input_file.is_file():
        raise ScadRunnerError(f"Input STL file not found: {input_file}")

    profile_path: Path | None = None
    if args.profile:
        profile_path = Path(args.profile).resolve()
        if not profile_path.is_file():
            raise ScadRunnerError(f"Slicer profile not found: {profile_path}")
    elif DEFAULT_SLICER_PROFILE.is_file():
        profile_path = DEFAULT_SLICER_PROFILE

    bed_mm = parse_bed_dimensions_from_ini(profile_path)
    try:
        report = stl_metrology.analyze_stl(
            stl_path=input_file,
            overhang_threshold_deg=args.overhang_angle,
            bed_mm=bed_mm,
            min_part_gap_mm=args.min_part_gap,
            expected_bbox_mm=(args.expect_x, args.expect_y, args.expect_z),
            bbox_tolerance_mm=args.tolerance,
        )
    except stl_metrology.StlParseError as exc:
        raise ScadRunnerError(str(exc)) from exc

    payload: dict[str, object] = {
        "status": "ok" if report["watertight"] and report["spec_passed"] else "warn",
        "command": "inspect",
        "profile": str(profile_path) if profile_path else None,
        **report,
    }

    if not args.json:
        bbox = report["bounding_box_mm"]
        bc = report["bed_contact"]
        oh = report["overhangs"]
        parts = report["parts"]
        print(f"STL Metrology: {input_file.name} | DFM Score: {report['dfm_score']}/100")
        print(
            f"Bounding Box: {bbox['x']} x {bbox['y']} x {bbox['z']} mm | "
            f"Volume: {report['volume_cm3']} cm3 | Facets: {report['triangle_count']}"
        )
        print(
            f"Watertight: {'YES' if report['watertight'] else 'NO'} "
            f"(boundary={report['boundary_edges']}, non_manifold={report['non_manifold_edges']}) | "
            f"Parts: {parts['count']}"
        )
        print(
            f"Bed Contact (Z=0): {bc['contact_area_mm2']} mm2 ({bc['contact_ratio_pct']}% of XY footprint) | "
            f"Fits Bed ({bed_mm[0]:.0f}x{bed_mm[1]:.0f}x{bed_mm[2]:.0f}): {'YES' if report['fits_bed'] else 'NO'}"
        )
        print(
            f"Overhangs (>{oh['threshold_deg']:.0f} deg): {oh['severe_overhang_area_mm2']} mm2 "
            f"(max {oh['max_angle_deg']} deg, >60 deg: {oh['area_gt_60_deg_mm2']} mm2)"
        )
        for finding in report["findings"]:  # type: ignore[union-attr]
            print(f"  [{finding['severity'].upper()}] {finding['check']}: {finding['message']}")

    return payload


def run_view(args: argparse.Namespace) -> dict[str, object]:
    """Generate a self-contained interactive Three.js HTML viewer for an STL file."""
    input_file = Path(args.input_file).resolve()
    if not input_file.is_file():
        raise ScadRunnerError(f"Input STL file not found: {input_file}")

    profile_path: Path | None = None
    if args.profile:
        profile_path = Path(args.profile).resolve()
        if not profile_path.is_file():
            raise ScadRunnerError(f"Slicer profile not found: {profile_path}")
    elif DEFAULT_SLICER_PROFILE.is_file():
        profile_path = DEFAULT_SLICER_PROFILE

    bed_mm = parse_bed_dimensions_from_ini(profile_path)
    out_html = (
        Path(args.output_file).resolve()
        if args.output_file
        else input_file.parent / "previews" / f"{input_file.stem}_view.html"
    )

    try:
        report = stl_metrology.analyze_stl(stl_path=input_file, bed_mm=bed_mm)
        stl_metrology.generate_viewer_html(
            stl_path=input_file,
            output_html=out_html,
            title=args.title,
            metrics=report,
            bed_mm=bed_mm,
        )
    except stl_metrology.StlParseError as exc:
        raise ScadRunnerError(str(exc)) from exc

    if args.open_browser:
        webbrowser.open(out_html.as_uri())

    if not args.json:
        print(f"Interactive 3D viewer written to {out_html} (DFM Score: {report['dfm_score']}/100)")

    return {
        "status": "ok",
        "command": "view",
        "input": str(input_file),
        "output": str(out_html),
        "dfm_score": report["dfm_score"],
        "fits_bed": report["fits_bed"],
    }


def run_doctor(_args: argparse.Namespace) -> dict[str, object]:
    """Inspect local OpenSCAD, library, and slicer availability."""
    openscad_path: str | None = None
    openscad_version: str | None = None
    openscad_error: str | None = None

    try:
        binary = find_openscad()
        openscad_path = str(binary)
        proc = subprocess.run(
            [openscad_path, "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if proc.returncode == 0:
            openscad_version = (proc.stdout or proc.stderr or "").strip() or None
        else:
            openscad_error = (proc.stderr or proc.stdout or "").strip() or f"Exited with {proc.returncode}"
    except (ScadRunnerError, OSError) as exc:
        openscad_error = str(exc)

    libs = find_openscad_libraries()
    slicers = find_slicers()
    env = build_openscad_env()

    payload: dict[str, object] = {
        "status": "ok" if openscad_path else "error",
        "command": "doctor",
        "platform": sys.platform,
        "python": sys.version.split()[0],
        "openscad_path": openscad_path,
        "openscad_version": openscad_version,
        "openscad_error": openscad_error,
        "openscadpath_env": env.get("OPENSCADPATH"),
        "shared_scad_lib_exists": SHARED_SCAD_LIB.is_dir(),
        "libraries": libs,
        "slicers": slicers,
    }
    return payload


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for scad_cli."""
    parser = argparse.ArgumentParser(
        prog="scad_cli",
        description="Cross-platform OpenSCAD runner for rendering, exporting, and validating models.",
    )
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    # render
    render_p = subparsers.add_parser("render", help="Render single or multi-view PNG previews.")
    render_p.add_argument("input_file", help="Path to input .scad file.")
    render_p.add_argument("-o", "--output", dest="output_file", help="Output PNG path (single-view).")
    render_p.add_argument("--size", default="800x600", help="Image resolution WxH (default: 800x600).")
    render_p.add_argument("--multiview", action="store_true", help="Render iso, side, top, bottom, and print_bed views.")
    render_p.add_argument("--views", help="Comma-separated subset of views for --multiview.")
    render_p.add_argument("--part", help="Explicitly set OpenSCAD `part` variable via -D.")
    render_p.add_argument("-p", "--param-file", dest="param_file", help="Path to OpenSCAD Customizer .json parameterSet file.")
    render_p.add_argument("-P", "--preset", dest="preset", help="Preset name inside the Customizer .json file.")
    render_p.add_argument("--iteration", type=int, default=0, help="Archive renders to history/iter_<N>/.")
    render_p.add_argument("--render", dest="full_render", action="store_true", help="Use full CGAL --render.")
    render_p.add_argument("--highlight", action="store_true", help="Render companion <stem>.highlight.scad file.")
    render_p.add_argument("--hardwarnings", action="store_true", help="Fail on OpenSCAD warnings.")
    render_p.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    render_p.set_defaults(func=run_render)

    # export
    export_p = subparsers.add_parser("export", help="Export .scad file to binary or ASCII STL.")
    export_p.add_argument("input_file", help="Path to input .scad file.")
    export_p.add_argument("-o", "--output", dest="output_file", help="Output STL path.")
    export_p.add_argument("--format", default="binstl", choices=("binstl", "asciistl"), help="STL output format.")
    export_p.add_argument("--part", help="Explicitly set OpenSCAD `part` variable via -D.")
    export_p.add_argument("-p", "--param-file", dest="param_file", help="Path to OpenSCAD Customizer .json parameterSet file.")
    export_p.add_argument("-P", "--preset", dest="preset", help="Preset name inside the Customizer .json file.")
    export_p.add_argument("--no-auto-part", action="store_true", help="Do not auto-select part='print_bed'.")
    export_p.add_argument("--hardwarnings", action="store_true", help="Fail on OpenSCAD warnings.")
    export_p.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    export_p.set_defaults(func=run_export)

    # validate
    val_p = subparsers.add_parser("validate", help="Compile-check .scad with --hardwarnings and write checklist.")
    val_p.add_argument("input_file", help="Path to input .scad file.")
    val_p.add_argument("--part", help="Explicitly set OpenSCAD `part` variable via -D.")
    val_p.add_argument("-p", "--param-file", dest="param_file", help="Path to OpenSCAD Customizer .json parameterSet file.")
    val_p.add_argument("-P", "--preset", dest="preset", help="Preset name inside the Customizer .json file.")
    val_p.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    val_p.set_defaults(func=run_validate)

    # slice
    slice_p = subparsers.add_parser(
        "slice",
        help="Slice an STL with PrusaSlicer CLI to estimate print time, filament weight/cost, and bed fit.",
    )
    slice_p.add_argument("input_file", help="Path to input .stl file.")
    slice_p.add_argument("--profile", help="Path to PrusaSlicer .ini config (default: Ender-3 S1 Pro PLA profile).")
    slice_p.add_argument("--layer-height", type=float, help="Override layer height in mm (e.g. 0.2).")
    slice_p.add_argument("--infill", help="Override fill density (e.g. 15%%).")
    slice_p.add_argument("--perimeters", type=int, help="Override wall perimeter count (e.g. 3).")
    slice_p.add_argument("--filament-density", type=float, help="Override filament density in g/cm3 (PLA=1.24).")
    slice_p.add_argument("--filament-cost", type=float, help="Override filament cost per kg.")
    slice_p.add_argument("--check-supports", action="store_true", help="Enable auto-supports to empirically verify 0 support paths.")
    slice_p.add_argument("--keep-gcode", action="store_true", help="Keep generated .gcode next to STL.")
    slice_p.add_argument("-o", "--output", dest="output_file", help="Explicit output .gcode path (implies keeping G-code).")
    slice_p.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    slice_p.set_defaults(func=run_slice)

    # inspect
    insp_p = subparsers.add_parser(
        "inspect",
        help="Run zero-dependency STL metrology (watertightness, bed contact, overhangs, part gaps, DFM score).",
    )
    insp_p.add_argument("input_file", help="Path to input .stl file.")
    insp_p.add_argument("--profile", help="PrusaSlicer .ini profile for bed-size check (default: Ender-3 S1 Pro).")
    insp_p.add_argument("--overhang-angle", type=float, default=45.0, help="Overhang angle threshold from vertical (default: 45).")
    insp_p.add_argument("--min-part-gap", type=float, default=10.0, help="Minimum XY clearance between multi-part shells in mm (default: 10).")
    insp_p.add_argument("--expect-x", type=float, help="Optional expected X bounding-box size in mm.")
    insp_p.add_argument("--expect-y", type=float, help="Optional expected Y bounding-box size in mm.")
    insp_p.add_argument("--expect-z", type=float, help="Optional expected Z bounding-box size in mm.")
    insp_p.add_argument("--tolerance", type=float, default=0.5, help="Allowed tolerance in mm for --expect-* assertions (default: 0.5).")
    insp_p.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    insp_p.set_defaults(func=run_inspect)

    # view
    view_p = subparsers.add_parser(
        "view",
        help="Generate a self-contained Three.js interactive 3D HTML viewer (orbit, wireframe, Z cross-section).",
    )
    view_p.add_argument("input_file", help="Path to input .stl file.")
    view_p.add_argument("-o", "--output", dest="output_file", help="Output HTML path (default: previews/<stem>_view.html).")
    view_p.add_argument("--profile", help="PrusaSlicer .ini profile for bed outline (default: Ender-3 S1 Pro).")
    view_p.add_argument("--title", help="Custom page title for the viewer HUD.")
    view_p.add_argument("--open", dest="open_browser", action="store_true", help="Open generated HTML in default browser.")
    view_p.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    view_p.set_defaults(func=run_view)

    # doctor
    doc_p = subparsers.add_parser("doctor", help="Inspect local OpenSCAD, library, and slicer setup.")
    doc_p.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    doc_p.set_defaults(func=run_doctor)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = args.func(args)
    except ScadRunnerError as exc:
        if getattr(args, "json", False):
            print(json.dumps({"status": "error", "error": str(exc)}, indent=2))
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1

    if getattr(args, "json", False) or args.subcommand == "doctor":
        print(json.dumps(result, indent=2))
    return 0 if result.get("status", "ok") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
