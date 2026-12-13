#!/usr/bin/env python3
"""Cross-platform OpenSCAD runner for agentic rendering, export, and validation."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path(__file__).resolve().parents[3]
SHARED_SCAD_LIB = REPO_ROOT / "ai" / "shared" / "scad" / "lib"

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
) -> list[str]:
    """Construct the OpenSCAD CLI argument list for rendering a preview image."""
    cmd: list[str] = [str(openscad_bin), "--imgsize", parse_size(size)]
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
) -> list[str]:
    """Construct the OpenSCAD CLI argument list for STL export."""
    cmd: list[str] = [str(openscad_bin), "--export-format", export_format]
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


def run_render(args: argparse.Namespace) -> dict[str, object]:
    """Execute the `render` subcommand and return a structured result payload."""
    input_file = Path(args.input_file).resolve()
    if not input_file.is_file():
        raise ScadRunnerError(f"Input file not found: {input_file}")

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

    if args.multiview:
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
    export_p.add_argument("--no-auto-part", action="store_true", help="Do not auto-select part='print_bed'.")
    export_p.add_argument("--hardwarnings", action="store_true", help="Fail on OpenSCAD warnings.")
    export_p.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    export_p.set_defaults(func=run_export)

    # validate
    val_p = subparsers.add_parser("validate", help="Compile-check .scad with --hardwarnings and write checklist.")
    val_p.add_argument("input_file", help="Path to input .scad file.")
    val_p.add_argument("--part", help="Explicitly set OpenSCAD `part` variable via -D.")
    val_p.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    val_p.set_defaults(func=run_validate)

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
