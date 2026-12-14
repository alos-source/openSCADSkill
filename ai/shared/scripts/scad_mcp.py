#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "mcp>=1.2.0",
# ]
# ///
"""Thin local MCP server wrapping ai/shared/scripts/scad_cli.py over stdio.

Run with (PEP 723 auto-provisions `mcp` without adding core project dependencies):
    uv run --script ai/shared/scripts/scad_mcp.py
"""

from __future__ import annotations

import argparse
import contextlib
import inspect
import sys
from pathlib import Path
from typing import Any

SERVER_VERSION = "0.2.0"

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import scad_cli  # noqa: E402


def _call_cli(func: Any, **kwargs: Any) -> dict[str, object]:
    """Invoke a scad_cli `run_*` handler with json=True and structured error capture.

    Redirects stdout to stderr during execution so stray prints never corrupt
    the MCP JSON-RPC stdio stream.
    """
    args = argparse.Namespace(json=True, **kwargs)
    try:
        with contextlib.redirect_stdout(sys.stderr):
            return func(args)
    except scad_cli.ScadRunnerError as exc:
        return {"status": "error", "error": str(exc)}


def tool_doctor() -> dict[str, object]:
    """Inspect local OpenSCAD, library (BOSL2/jl_scad), and slicer CLI availability."""
    return _call_cli(scad_cli.run_doctor)


def tool_render(
    input_file: str,
    multiview: bool = True,
    views: str | None = None,
    size: str = "800x600",
    part: str | None = None,
    param_file: str | None = None,
    preset: str | None = None,
    iteration: int = 0,
    full_render: bool = False,
    highlight: bool = False,
    hardwarnings: bool = False,
    output_file: str | None = None,
) -> dict[str, object]:
    """Render single or multi-view OpenSCAD PNG previews into previews/."""
    return _call_cli(
        scad_cli.run_render,
        input_file=input_file,
        output_file=output_file,
        size=size,
        multiview=multiview,
        views=views,
        part=part,
        param_file=param_file,
        preset=preset,
        iteration=iteration,
        full_render=full_render,
        highlight=highlight,
        hardwarnings=hardwarnings,
    )


def tool_validate(
    input_file: str,
    part: str | None = None,
    param_file: str | None = None,
    preset: str | None = None,
) -> dict[str, object]:
    """Compile-check an OpenSCAD model with --hardwarnings and write a validation checklist."""
    return _call_cli(
        scad_cli.run_validate,
        input_file=input_file,
        part=part,
        param_file=param_file,
        preset=preset,
    )


def tool_export(
    input_file: str,
    output_file: str | None = None,
    export_format: str = "binstl",
    part: str | None = None,
    param_file: str | None = None,
    preset: str | None = None,
    no_auto_part: bool = False,
    hardwarnings: bool = False,
) -> dict[str, object]:
    """Export an OpenSCAD model (or Customizer preset) to binary or ASCII STL."""
    return _call_cli(
        scad_cli.run_export,
        input_file=input_file,
        output_file=output_file,
        format=export_format,
        part=part,
        param_file=param_file,
        preset=preset,
        no_auto_part=no_auto_part,
        hardwarnings=hardwarnings,
    )


def tool_inspect(
    input_file: str,
    profile: str | None = None,
    overhang_angle: float = 45.0,
    min_part_gap: float = 10.0,
    expect_x: float | None = None,
    expect_y: float | None = None,
    expect_z: float | None = None,
    tolerance: float = 0.5,
) -> dict[str, object]:
    """Run zero-dependency STL metrology (watertightness, bed contact, overhangs, part gaps, DFM score)."""
    return _call_cli(
        scad_cli.run_inspect,
        input_file=input_file,
        profile=profile,
        overhang_angle=overhang_angle,
        min_part_gap=min_part_gap,
        expect_x=expect_x,
        expect_y=expect_y,
        expect_z=expect_z,
        tolerance=tolerance,
    )


def tool_slice(
    input_file: str,
    profile: str | None = None,
    layer_height: float | None = None,
    infill: str | None = None,
    perimeters: int | None = None,
    filament_density: float | None = None,
    filament_cost: float | None = None,
    check_supports: bool = True,
    keep_gcode: bool = False,
    output_file: str | None = None,
) -> dict[str, object]:
    """Slice an STL with PrusaSlicer CLI to estimate print time, filament weight/cost, supports, and bed fit."""
    return _call_cli(
        scad_cli.run_slice,
        input_file=input_file,
        profile=profile,
        layer_height=layer_height,
        infill=infill,
        perimeters=perimeters,
        filament_density=filament_density,
        filament_cost=filament_cost,
        check_supports=check_supports,
        keep_gcode=keep_gcode,
        output_file=output_file,
    )


def tool_view(
    input_file: str,
    output_file: str | None = None,
    profile: str | None = None,
    title: str | None = None,
) -> dict[str, object]:
    """Generate a self-contained interactive Three.js HTML viewer with Z cross-section slider."""
    return _call_cli(
        scad_cli.run_view,
        input_file=input_file,
        output_file=output_file,
        profile=profile,
        title=title,
        open_browser=False,
    )


TOOL_REGISTRY: tuple[tuple[str, Any], ...] = (
    ("scad_doctor", tool_doctor),
    ("scad_render", tool_render),
    ("scad_validate", tool_validate),
    ("scad_export", tool_export),
    ("scad_inspect", tool_inspect),
    ("scad_slice", tool_slice),
    ("scad_view", tool_view),
)


def _load_server_class() -> Any:
    """Import MCPServer (mcp 2.x) with fallback to FastMCP (mcp 1.x)."""
    try:
        from mcp.server.mcpserver import MCPServer

        return MCPServer
    except ImportError:
        try:
            from mcp.server.fastmcp import FastMCP

            return FastMCP
        except ImportError as exc:
            raise RuntimeError(
                "The optional `mcp` package is required to run scad_mcp.py. "
                "Launch with: uv run --script ai/shared/scripts/scad_mcp.py"
            ) from exc


def create_server() -> Any:
    """Create and configure the MCP server exposing all scad_cli tools."""
    server_cls = _load_server_class()
    kwargs: dict[str, Any] = {
        "name": "openscad-skill",
        "instructions": (
            "Local OpenSCAD CAD, STL metrology/DFM scoring, interactive 3D HTML viewer, "
            "and PrusaSlicer CLI estimation tools backed by ai/shared/scripts/scad_cli.py."
        ),
    }
    if "version" in inspect.signature(server_cls.__init__).parameters:
        kwargs["version"] = SERVER_VERSION
    server = server_cls(**kwargs)
    for tool_name, handler in TOOL_REGISTRY:
        server.tool(name=tool_name)(handler)
    return server


def main() -> int:
    """Run the openscad-skill MCP server over stdio."""
    try:
        server = create_server()
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    server.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
