"""Unit tests for stl_metrology.py, scad_cli inspect/view, and scad_mcp.py."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "ai" / "shared" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import scad_cli  # noqa: E402
import scad_mcp  # noqa: E402
import stl_metrology  # noqa: E402


def _make_box_triangles(
    x0: float,
    y0: float,
    z0: float,
    sx: float,
    sy: float,
    sz: float,
) -> list[stl_metrology.Triangle]:
    """Generate 12 outward-wound triangles for an axis-aligned watertight box."""
    x1, y1, z1 = x0 + sx, y0 + sy, z0 + sz
    v000 = (x0, y0, z0)
    v100 = (x1, y0, z0)
    v110 = (x1, y1, z0)
    v010 = (x0, y1, z0)
    v001 = (x0, y0, z1)
    v101 = (x1, y0, z1)
    v111 = (x1, y1, z1)
    v011 = (x0, y1, z1)
    return [
        # Bottom (-Z)
        (v000, v010, v110),
        (v000, v110, v100),
        # Top (+Z)
        (v001, v101, v111),
        (v001, v111, v011),
        # Front (-Y)
        (v000, v100, v101),
        (v000, v101, v001),
        # Back (+Y)
        (v010, v011, v111),
        (v010, v111, v110),
        # Left (-X)
        (v000, v001, v011),
        (v000, v011, v010),
        # Right (+X)
        (v100, v110, v111),
        (v100, v111, v101),
    ]


def _write_ascii_stl(path: Path, triangles: list[stl_metrology.Triangle]) -> None:
    lines = ["solid box"]
    for v0, v1, v2 in triangles:
        lines.append("  facet normal 0 0 0")
        lines.append("    outer loop")
        lines.append(f"      vertex {v0[0]} {v0[1]} {v0[2]}")
        lines.append(f"      vertex {v1[0]} {v1[1]} {v1[2]}")
        lines.append(f"      vertex {v2[0]} {v2[1]} {v2[2]}")
        lines.append("    endloop")
        lines.append("  endfacet")
    lines.append("endsolid box")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class TestStlMetrology(unittest.TestCase):
    """Tests for STL parsing, watertightness, bed contact, part gaps, and DFM scoring."""

    def test_watertight_box_binary_and_ascii_perfect_score(self) -> None:
        tris = _make_box_triangles(0.0, 0.0, 0.0, 40.0, 30.0, 20.0)
        with tempfile.TemporaryDirectory() as tmp:
            bin_stl = Path(tmp) / "box_bin.stl"
            bin_stl.write_bytes(stl_metrology.to_binary_stl_bytes(tris))
            asc_stl = Path(tmp) / "box_asc.stl"
            _write_ascii_stl(asc_stl, tris)

            for path in (bin_stl, asc_stl):
                report = stl_metrology.analyze_stl(
                    path,
                    expected_bbox_mm=(40.0, 30.0, 20.0),
                    bbox_tolerance_mm=0.1,
                )
                self.assertEqual(report["triangle_count"], 12)
                self.assertTrue(report["watertight"])
                self.assertEqual(report["volume_cm3"], 24.0)
                self.assertEqual(report["surface_area_mm2"], 5200.0)
                self.assertEqual(report["bed_contact"]["contact_area_mm2"], 1200.0)  # type: ignore[index]
                self.assertEqual(report["bed_contact"]["contact_ratio_pct"], 100.0)  # type: ignore[index]
                self.assertEqual(report["overhangs"]["severe_overhang_area_mm2"], 0.0)  # type: ignore[index]
                self.assertTrue(report["fits_bed"])
                self.assertTrue(report["spec_passed"])
                self.assertEqual(report["dfm_score"], 100)

    def test_open_mesh_and_negative_z_penalties(self) -> None:
        tris = _make_box_triangles(0.0, 0.0, -2.0, 20.0, 20.0, 10.0)[:-1]  # drop 1 triangle
        with tempfile.TemporaryDirectory() as tmp:
            stl = Path(tmp) / "broken.stl"
            stl.write_bytes(stl_metrology.to_binary_stl_bytes(tris))
            report = stl_metrology.analyze_stl(stl)

        self.assertFalse(report["watertight"])
        self.assertGreater(report["boundary_edges"], 0)  # type: ignore[arg-type]
        self.assertFalse(report["bed_contact"]["z_bound_safe"])  # type: ignore[index]
        self.assertLessEqual(report["dfm_score"], 45)  # type: ignore[operator]

    def test_multipart_clearance_and_overlap_detection(self) -> None:
        part1 = _make_box_triangles(0.0, 0.0, 0.0, 30.0, 30.0, 10.0)
        part2_spaced = _make_box_triangles(45.0, 0.0, 0.0, 30.0, 30.0, 10.0)  # 15 mm X gap
        part2_colliding = _make_box_triangles(25.0, 0.0, 0.0, 30.0, 30.0, 10.0)

        with tempfile.TemporaryDirectory() as tmp:
            ok_stl = Path(tmp) / "plate_ok.stl"
            ok_stl.write_bytes(stl_metrology.to_binary_stl_bytes(part1 + part2_spaced))
            ok_rep = stl_metrology.analyze_stl(ok_stl)

            bad_stl = Path(tmp) / "plate_collide.stl"
            bad_stl.write_bytes(stl_metrology.to_binary_stl_bytes(part1 + part2_colliding))
            bad_rep = stl_metrology.analyze_stl(bad_stl)

        self.assertEqual(ok_rep["parts"]["count"], 2)  # type: ignore[index]
        self.assertEqual(ok_rep["parts"]["min_inter_part_gap_mm"], 15.0)  # type: ignore[index]
        self.assertFalse(ok_rep["parts"]["xy_bbox_overlap"])  # type: ignore[index]

        self.assertEqual(bad_rep["parts"]["count"], 2)  # type: ignore[index]
        self.assertTrue(bad_rep["parts"]["xy_bbox_overlap"])  # type: ignore[index]
        self.assertLess(bad_rep["dfm_score"], ok_rep["dfm_score"])  # type: ignore[operator]


class TestCliInspectViewAndMcp(unittest.TestCase):
    """Tests for scad_cli inspect/view subcommands and scad_mcp tool wrappers."""

    def _run_cli(self, argv: list[str]) -> tuple[int, dict[str, object]]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = scad_cli.main(argv)
        return code, json.loads(buf.getvalue())

    def test_cli_inspect_and_view_subcommands(self) -> None:
        tris = _make_box_triangles(0.0, 0.0, 0.0, 50.0, 40.0, 15.0)
        with tempfile.TemporaryDirectory() as tmp:
            stl = Path(tmp) / "widget.stl"
            stl.write_bytes(stl_metrology.to_binary_stl_bytes(tris))

            code_ok, payload = self._run_cli(
                ["inspect", str(stl), "--expect-x", "50", "--expect-z", "15", "--json"]
            )
            self.assertEqual(code_ok, 0)
            self.assertEqual(payload["dfm_score"], 100)
            self.assertTrue(payload["spec_passed"])

            code_fail, bad_spec = self._run_cli(
                ["inspect", str(stl), "--expect-x", "80", "--json"]
            )
            self.assertEqual(code_fail, 1)
            self.assertFalse(bad_spec["spec_passed"])

            code_view, view_payload = self._run_cli(["view", str(stl), "--json"])
            self.assertEqual(code_view, 0)
            out_html = Path(str(view_payload["output"]))
            self.assertTrue(out_html.is_file())
            self.assertEqual(out_html.parent.name, "previews")
            html_text = out_html.read_text(encoding="utf-8")
            self.assertIn("DFM Score: 100 / 100", html_text)
            self.assertIn("slice-slider", html_text)
            self.assertIn("STLLoader", html_text)

    def test_mcp_tool_wrappers_and_registry(self) -> None:
        names = {name for name, _ in scad_mcp.TOOL_REGISTRY}
        self.assertEqual(
            names,
            {
                "scad_doctor",
                "scad_render",
                "scad_validate",
                "scad_export",
                "scad_inspect",
                "scad_slice",
                "scad_view",
            },
        )

        # Missing file returns structured error dict instead of raising
        err = scad_mcp.tool_inspect("/nonexistent/file.stl")
        self.assertEqual(err["status"], "error")

        tris = _make_box_triangles(0.0, 0.0, 0.0, 25.0, 25.0, 10.0)
        with tempfile.TemporaryDirectory() as tmp:
            stl = Path(tmp) / "part.stl"
            stl.write_bytes(stl_metrology.to_binary_stl_bytes(tris))

            insp = scad_mcp.tool_inspect(str(stl))
            self.assertEqual(insp["status"], "ok")
            self.assertEqual(insp["dfm_score"], 100)

            viewed = scad_mcp.tool_view(str(stl), title="Test Part")
            self.assertEqual(viewed["status"], "ok")
            self.assertTrue(Path(str(viewed["output"])).is_file())

    def test_mcp_create_server_registers_all_tools_with_mock_fastmcp(self) -> None:
        registered: list[str] = []

        class FakeFastMCP:
            def __init__(self, name: str, instructions: str = "") -> None:
                self.name = name
                self.instructions = instructions

            def tool(self, name: str):  # type: ignore[no-untyped-def]
                def decorator(fn):  # type: ignore[no-untyped-def]
                    registered.append(name)
                    return fn

                return decorator

        fake_mod = mock.MagicMock()
        fake_mod.FastMCP = FakeFastMCP
        with mock.patch.dict(sys.modules, {"mcp.server.fastmcp": fake_mod}):
            server = scad_mcp.create_server()

        self.assertEqual(server.name, "openscad-skill")
        self.assertEqual(len(registered), 7)


if __name__ == "__main__":
    unittest.main()
