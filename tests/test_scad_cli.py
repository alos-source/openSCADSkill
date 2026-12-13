"""Unit tests for ai/shared/scripts/scad_cli.py."""

from __future__ import annotations

import io
import json
import os
import subprocess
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


class TestDiscoveryAndEnv(unittest.TestCase):
    """Tests for OpenSCAD binary discovery, env injection, and headless wrapping."""

    def test_find_openscad_honors_override(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_bin = Path(tmp) / "openscad"
            fake_bin.write_text("", encoding="utf-8")
            resolved = scad_cli.find_openscad(env={"OPENSCAD_PATH": str(fake_bin)})
            self.assertEqual(resolved, fake_bin)

    def test_find_openscad_rejects_missing_override(self) -> None:
        with self.assertRaises(scad_cli.ScadRunnerError):
            scad_cli.find_openscad(env={"OPENSCAD_PATH": "/nonexistent/openscad"})

    def test_find_openscad_prefers_com_on_windows(self) -> None:
        def fake_which(name: str) -> str | None:
            if name == "openscad.com":
                return r"C:\Tools\openscad.com"
            if name == "openscad":
                return r"C:\Tools\openscad.exe"
            return None

        with mock.patch("scad_cli.shutil.which", side_effect=fake_which):
            resolved = scad_cli.find_openscad(platform_name="win32", env={})
            self.assertEqual(resolved, Path(r"C:\Tools\openscad.com"))

    def test_build_openscad_env_prepends_shared_lib(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lib_dir = Path(tmp) / "lib"
            lib_dir.mkdir()
            existing = "/custom/libs"
            env = scad_cli.build_openscad_env(
                base_env={"OPENSCADPATH": existing},
                lib_dir=lib_dir,
            )
            parts = env["OPENSCADPATH"].split(os.pathsep)
            self.assertEqual(parts[0], str(lib_dir))
            self.assertEqual(parts[1], existing)

    def test_maybe_wrap_headless_linux_without_display(self) -> None:
        cmd = ["openscad", "-o", "out.png", "model.scad"]
        with mock.patch("scad_cli.shutil.which", return_value="/usr/bin/xvfb-run"):
            wrapped = scad_cli.maybe_wrap_headless(
                cmd,
                needs_display=True,
                platform_name="linux",
                env={},
            )
        self.assertEqual(wrapped, ["/usr/bin/xvfb-run", "-a", *cmd])

    def test_maybe_wrap_headless_skipped_when_display_set(self) -> None:
        cmd = ["openscad", "-o", "out.png", "model.scad"]
        with mock.patch("scad_cli.shutil.which", return_value="/usr/bin/xvfb-run"):
            wrapped = scad_cli.maybe_wrap_headless(
                cmd,
                needs_display=True,
                platform_name="linux",
                env={"DISPLAY": ":0"},
            )
        self.assertEqual(wrapped, cmd)


class TestCommandConstruction(unittest.TestCase):
    """Tests for OpenSCAD CLI argument building and SCAD selector detection."""

    def test_parse_size_valid_and_invalid(self) -> None:
        self.assertEqual(scad_cli.parse_size("1024x768"), "1024,768")
        with self.assertRaises(scad_cli.ScadRunnerError):
            scad_cli.parse_size("invalid")
        with self.assertRaises(scad_cli.ScadRunnerError):
            scad_cli.parse_size("0x600")

    def test_has_print_bed_selector(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scad = Path(tmp) / "model.scad"
            scad.write_text('part = "all"; // ["all", "print_bed"]\ncube(10);\n', encoding="utf-8")
            self.assertTrue(scad_cli.has_print_bed_selector(scad))

            plain = Path(tmp) / "plain.scad"
            plain.write_text("cube(10);\n", encoding="utf-8")
            self.assertFalse(scad_cli.has_print_bed_selector(plain))

    def test_build_render_command_ortho_and_part(self) -> None:
        cmd = scad_cli.build_render_command(
            openscad_bin=Path("openscad"),
            input_file=Path("model.scad"),
            output_file=Path("top.png"),
            size="800x600",
            preset=scad_cli.CAMERA_PRESETS["top"],
            part="print_bed",
            full_render=True,
            hardwarnings=True,
        )
        self.assertEqual(
            cmd,
            [
                "openscad",
                "--imgsize",
                "800,600",
                "--camera",
                "0,0,0,0,0,0,200",
                "--projection",
                "ortho",
                "--autocenter",
                "--viewall",
                "--render",
                "--hardwarnings",
                "-D",
                'part="print_bed"',
                "-o",
                "top.png",
                "model.scad",
            ],
        )


class TestSubcommands(unittest.TestCase):
    """End-to-end tests for render, export, validate, and doctor with mocked subprocess."""

    def _run_cli(self, argv: list[str]) -> tuple[int, dict[str, object]]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = scad_cli.main(argv)
        return code, json.loads(buf.getvalue())

    def test_render_multiview_auto_part_and_iteration_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scad = Path(tmp) / "model.scad"
            scad.write_text('part = "all"; // ["all", "print_bed"]\ncube(10);\n', encoding="utf-8")

            recorded_cmds: list[list[str]] = []

            def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                recorded_cmds.append(cmd)
                out_idx = cmd.index("-o") + 1
                Path(cmd[out_idx]).write_bytes(b"PNG")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="WARNING: test warning\n")

            with (
                mock.patch("scad_cli.find_openscad", return_value=Path("openscad")),
                mock.patch("scad_cli.subprocess.run", side_effect=fake_run),
            ):
                code, payload = self._run_cli(
                    ["render", str(scad), "--multiview", "--iteration", "2", "--json"]
                )

            self.assertEqual(code, 0)
            self.assertEqual(payload["status"], "ok")
            self.assertEqual(len(payload["outputs"]), 5)  # type: ignore[arg-type]
            self.assertEqual(len(payload["archived"]), 5)  # type: ignore[arg-type]
            self.assertEqual(payload["warnings"], ["WARNING: test warning"])
            # Only the print_bed view should auto-inject -D part="print_bed"
            print_bed_cmds = [c for c in recorded_cmds if 'part="print_bed"' in c]
            self.assertEqual(len(print_bed_cmds), 1)
            self.assertEqual(
                Path(print_bed_cmds[0][-2]).resolve(),
                (Path(tmp) / "previews" / "model_preview_print_bed.png").resolve(),
            )
            self.assertTrue((Path(tmp) / "previews" / "model_preview_iso.png").is_file())
            self.assertTrue((Path(tmp) / "history" / "iter_2" / "model_preview_iso.png").is_file())

    def test_export_auto_selects_print_bed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scad = Path(tmp) / "model.scad"
            scad.write_text('part = "all"; // ["all", "print_bed"]\ncube(10);\n', encoding="utf-8")

            def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                out_idx = cmd.index("-o") + 1
                Path(cmd[out_idx]).write_bytes(b"\x00" * 134)
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with (
                mock.patch("scad_cli.find_openscad", return_value=Path("openscad")),
                mock.patch("scad_cli.subprocess.run", side_effect=fake_run),
            ):
                code, payload = self._run_cli(["export", str(scad), "--json"])

            self.assertEqual(code, 0)
            self.assertEqual(payload["part"], "print_bed")
            self.assertEqual(payload["size_bytes"], 134)
            self.assertTrue((Path(tmp) / "model.stl").is_file())

    def test_validate_writes_checklist_and_rejects_empty_stl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scad = Path(tmp) / "model.scad"
            scad.write_text("cube(10);\n", encoding="utf-8")

            def fake_valid_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                out_idx = cmd.index("-o") + 1
                Path(cmd[out_idx]).write_bytes(b"\x00" * 184)
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with (
                mock.patch("scad_cli.find_openscad", return_value=Path("openscad")),
                mock.patch("scad_cli.subprocess.run", side_effect=fake_valid_run),
            ):
                code, payload = self._run_cli(["validate", str(scad), "--json"])

            self.assertEqual(code, 0)
            self.assertEqual(payload["stl_bytes"], 184)
            checklist = Path(tmp) / "model_validation.txt"
            self.assertTrue(checklist.is_file())
            self.assertIn("--hardwarnings: [x]", checklist.read_text(encoding="utf-8"))

            def fake_empty_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                out_idx = cmd.index("-o") + 1
                Path(cmd[out_idx]).write_bytes(b"\x00" * 84)
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with (
                mock.patch("scad_cli.find_openscad", return_value=Path("openscad")),
                mock.patch("scad_cli.subprocess.run", side_effect=fake_empty_run),
            ):
                code, payload = self._run_cli(["validate", str(scad), "--json"])

            self.assertEqual(code, 1)
            self.assertEqual(payload["status"], "error")

    def test_doctor_reports_oserror_cleanly(self) -> None:
        with (
            mock.patch("scad_cli.find_openscad", return_value=Path("openscad")),
            mock.patch("scad_cli.subprocess.run", side_effect=OSError("blocked")),
        ):
            code, payload = self._run_cli(["doctor", "--json"])

        self.assertEqual(code, 0)
        self.assertIn("blocked", str(payload["openscad_error"]))


if __name__ == "__main__":
    unittest.main()
