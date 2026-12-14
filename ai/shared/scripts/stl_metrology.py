#!/usr/bin/env python3
"""Zero-dependency STL metrology, FDM/DFM scoring, and self-contained Three.js viewer generator."""

from __future__ import annotations

import base64
import html
import json
import math
import struct
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

Vec3 = tuple[float, float, float]
Triangle = tuple[Vec3, Vec3, Vec3]


class StlParseError(RuntimeError):
    """Raised when an STL file cannot be parsed or contains no geometry."""


@dataclass(frozen=True)
class BoundingBox:
    """Axis-aligned 3D bounding box in millimeters."""

    min_x: float
    max_x: float
    min_y: float
    max_y: float
    min_z: float
    max_z: float

    @property
    def size_x(self) -> float:
        return self.max_x - self.min_x

    @property
    def size_y(self) -> float:
        return self.max_y - self.min_y

    @property
    def size_z(self) -> float:
        return self.max_z - self.min_z

    def to_dict(self) -> dict[str, float]:
        return {
            "x": round(self.size_x, 2),
            "y": round(self.size_y, 2),
            "z": round(self.size_z, 2),
            "min_x": round(self.min_x, 2),
            "max_x": round(self.max_x, 2),
            "min_y": round(self.min_y, 2),
            "max_y": round(self.max_y, 2),
            "min_z": round(self.min_z, 2),
            "max_z": round(self.max_z, 2),
        }


def _sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(v: Vec3) -> float:
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def _is_binary_stl(data: bytes) -> bool:
    """Distinguish binary STL from ASCII STL robustly (even when header starts with 'solid')."""
    if len(data) < 84:
        return False
    tri_count = struct.unpack_from("<I", data, 80)[0]
    expected_len = 84 + tri_count * 50
    if expected_len == len(data):
        return True
    # Fallback heuristic: if 'facet normal' appears in text prefix, treat as ASCII
    prefix = data[: min(len(data), 1024)]
    return b"facet normal" not in prefix.lower()


def parse_stl_bytes(data: bytes) -> list[Triangle]:
    """Parse binary or ASCII STL bytes into a list of vertex-triple triangles."""
    if not data:
        raise StlParseError("STL file is empty.")

    if _is_binary_stl(data):
        if len(data) < 84:
            raise StlParseError(f"Binary STL too short ({len(data)} bytes).")
        tri_count = struct.unpack_from("<I", data, 80)[0]
        if tri_count == 0:
            raise StlParseError("Binary STL contains 0 triangles.")
        expected = 84 + tri_count * 50
        if len(data) < expected:
            raise StlParseError(
                f"Truncated binary STL: expected {expected} bytes for {tri_count} facets, got {len(data)}."
            )
        triangles: list[Triangle] = []
        offset = 84
        for _ in range(tri_count):
            # Skip stored facet normal (3 floats), read 3 vertices (9 floats)
            vals = struct.unpack_from("<9f", data, offset + 12)
            v0: Vec3 = (vals[0], vals[1], vals[2])
            v1: Vec3 = (vals[3], vals[4], vals[5])
            v2: Vec3 = (vals[6], vals[7], vals[8])
            triangles.append((v0, v1, v2))
            offset += 50
        return triangles

    # ASCII STL
    text = data.decode("utf-8", errors="replace")
    triangles = []
    current: list[Vec3] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.lower().startswith("vertex "):
            parts = line.split()
            if len(parts) >= 4:
                try:
                    current.append((float(parts[1]), float(parts[2]), float(parts[3])))
                except ValueError as exc:
                    raise StlParseError(f"Invalid vertex line in ASCII STL: {line}") from exc
                if len(current) == 3:
                    triangles.append((current[0], current[1], current[2]))
                    current = []
    if not triangles:
        raise StlParseError("ASCII STL contains 0 valid triangles.")
    return triangles


def parse_stl(stl_path: Path) -> list[Triangle]:
    """Read and parse a binary or ASCII STL file from disk."""
    if not stl_path.is_file():
        raise StlParseError(f"STL file not found: {stl_path}")
    return parse_stl_bytes(stl_path.read_bytes())


def to_binary_stl_bytes(triangles: Sequence[Triangle]) -> bytes:
    """Serialize triangles to compact binary STL bytes (used for base64 viewer embedding)."""
    header = b"openSCADSkill Binary STL Viewer Payload".ljust(80, b"\x00")
    chunks = [header, struct.pack("<I", len(triangles))]
    for v0, v1, v2 in triangles:
        cr = _cross(_sub(v1, v0), _sub(v2, v0))
        length = _norm(cr)
        normal = (cr[0] / length, cr[1] / length, cr[2] / length) if length > 1e-12 else (0.0, 0.0, 0.0)
        chunks.append(
            struct.pack(
                "<12fH",
                normal[0], normal[1], normal[2],
                v0[0], v0[1], v0[2],
                v1[0], v1[1], v1[2],
                v2[0], v2[1], v2[2],
                0,
            )
        )
    return b"".join(chunks)


def _compute_bbox(triangles: Iterable[Triangle]) -> BoundingBox:
    min_x = min_y = min_z = math.inf
    max_x = max_y = max_z = -math.inf
    for tri in triangles:
        for x, y, z in tri:
            if x < min_x:
                min_x = x
            if x > max_x:
                max_x = x
            if y < min_y:
                min_y = y
            if y > max_y:
                max_y = y
            if z < min_z:
                min_z = z
            if z > max_z:
                max_z = z
    return BoundingBox(min_x, max_x, min_y, max_y, min_z, max_z)


def _quantize(v: Vec3, scale: float = 1000.0) -> tuple[int, int, int]:
    """Quantize vertex coordinates to 0.001 mm integers for topological hashing."""
    return (round(v[0] * scale), round(v[1] * scale), round(v[2] * scale))


def _connected_components(triangles: Sequence[Triangle]) -> list[list[Triangle]]:
    """Split triangles into disconnected shells via Union-Find over shared vertices."""
    n = len(triangles)
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    vertex_owner: dict[tuple[int, int, int], int] = {}
    for idx, tri in enumerate(triangles):
        for v in tri:
            qv = _quantize(v)
            prev = vertex_owner.get(qv)
            if prev is None:
                vertex_owner[qv] = idx
            else:
                union(prev, idx)

    groups: dict[int, list[Triangle]] = defaultdict(list)
    for idx, tri in enumerate(triangles):
        groups[find(idx)].append(tri)
    return list(groups.values())


def _xy_box_gap(a: BoundingBox, b: BoundingBox) -> float:
    """Return Euclidean XY separation distance between two bounding boxes (0 if overlapping)."""
    dx = max(0.0, max(a.min_x - b.max_x, b.min_x - a.max_x))
    dy = max(0.0, max(a.min_y - b.max_y, b.min_y - a.max_y))
    return math.hypot(dx, dy)


def _xy_boxes_overlap(a: BoundingBox, b: BoundingBox, eps: float = 1e-4) -> bool:
    return (
        a.min_x < b.max_x - eps
        and a.max_x > b.min_x + eps
        and a.min_y < b.max_y - eps
        and a.max_y > b.min_y + eps
    )


def analyze_stl(
    stl_path: Path,
    overhang_threshold_deg: float = 45.0,
    bed_mm: tuple[float, float, float] = (220.0, 220.0, 270.0),
    min_part_gap_mm: float = 10.0,
    expected_bbox_mm: tuple[float | None, float | None, float | None] = (None, None, None),
    bbox_tolerance_mm: float = 0.5,
) -> dict[str, object]:
    """Run programmatic STL metrology and compute a 0-100 FDM/DFM printability score."""
    triangles = parse_stl(stl_path)
    bbox = _compute_bbox(triangles)
    bed_x, bed_y, bed_z = bed_mm

    total_area = 0.0
    signed_volume_6 = 0.0
    bed_contact_area = 0.0
    downward_nonbed_area = 0.0
    overhang_45_60_area = 0.0
    overhang_gt_60_area = 0.0
    severe_overhang_area = 0.0
    max_overhang_angle = 0.0

    # Undirected edge counts for topological manifold/watertight check
    edge_counts: dict[tuple[tuple[int, int, int], tuple[int, int, int]], int] = defaultdict(int)

    z_bed_eps = 0.15  # Faces within 0.15 mm of min_z count as bed-resting
    for v0, v1, v2 in triangles:
        e1 = _sub(v1, v0)
        e2 = _sub(v2, v0)
        cr = _cross(e1, e2)
        cr_len = _norm(cr)
        area = 0.5 * cr_len
        total_area += area
        signed_volume_6 += _dot(v0, _cross(v1, v2))

        q0, q1, q2 = _quantize(v0), _quantize(v1), _quantize(v2)
        for qa, qb in ((q0, q1), (q1, q2), (q2, q0)):
            if qa != qb:
                key = (qa, qb) if qa < qb else (qb, qa)
                edge_counts[key] += 1

        if cr_len <= 1e-12:
            continue
        nz = cr[2] / cr_len

        # Face pointing downward (nz < 0)
        if nz < -0.01:
            tri_max_z = max(v0[2], v1[2], v2[2])
            if tri_max_z <= bbox.min_z + z_bed_eps and nz <= -0.98:
                bed_contact_area += area
            else:
                downward_nonbed_area += area
                # Angle from vertical (0 deg = vertical wall, 90 deg = horizontal ceiling)
                clamped = max(-1.0, min(1.0, -nz))
                angle_from_vertical = math.degrees(math.asin(clamped))
                if angle_from_vertical > max_overhang_angle:
                    max_overhang_angle = angle_from_vertical
                if angle_from_vertical > overhang_threshold_deg + 0.5:
                    severe_overhang_area += area
                if 45.5 < angle_from_vertical <= 60.0:
                    overhang_45_60_area += area
                elif angle_from_vertical > 60.0:
                    overhang_gt_60_area += area

    volume_mm3 = abs(signed_volume_6) / 6.0
    volume_cm3 = volume_mm3 / 1000.0

    boundary_edges = sum(1 for c in edge_counts.values() if c == 1)
    non_manifold_edges = sum(1 for c in edge_counts.values() if c > 2)
    watertight = boundary_edges == 0 and non_manifold_edges == 0

    # Bed contact relative to XY bounding-box footprint
    xy_footprint_mm2 = max(1e-6, bbox.size_x * bbox.size_y)
    contact_ratio_pct = min(100.0, (bed_contact_area / xy_footprint_mm2) * 100.0)
    z_bound_safe = bbox.min_z >= -0.05
    on_print_bed = abs(bbox.min_z) <= 0.05

    # Connected component & multi-part print_bed clearance analysis
    components = _connected_components(triangles)
    part_bboxes = [_compute_bbox(comp) for comp in components]
    min_gap_mm: float | None = None
    any_overlap = False
    if len(part_bboxes) > 1:
        gaps: list[float] = []
        for i in range(len(part_bboxes)):
            for j in range(i + 1, len(part_bboxes)):
                if _xy_boxes_overlap(part_bboxes[i], part_bboxes[j]):
                    any_overlap = True
                    gaps.append(0.0)
                else:
                    gaps.append(_xy_box_gap(part_bboxes[i], part_bboxes[j]))
        min_gap_mm = round(min(gaps), 2) if gaps else None

    fits_normal = bbox.size_x <= bed_x and bbox.size_y <= bed_y and bbox.size_z <= bed_z
    fits_rotated = bbox.size_y <= bed_x and bbox.size_x <= bed_y and bbox.size_z <= bed_z
    fits_bed = fits_normal or fits_rotated

    # Optional expected dimension assertions
    spec_checks: list[dict[str, object]] = []
    spec_passed = True
    for axis_name, actual, expected in (
        ("x", bbox.size_x, expected_bbox_mm[0]),
        ("y", bbox.size_y, expected_bbox_mm[1]),
        ("z", bbox.size_z, expected_bbox_mm[2]),
    ):
        if expected is not None:
            delta = round(actual - expected, 2)
            ok = abs(delta) <= bbox_tolerance_mm
            if not ok:
                spec_passed = False
            spec_checks.append(
                {
                    "axis": axis_name,
                    "expected_mm": expected,
                    "actual_mm": round(actual, 2),
                    "delta_mm": delta,
                    "tolerance_mm": bbox_tolerance_mm,
                    "passed": ok,
                }
            )

    # DFM Printability Score (0-100) with transparent deductions
    score = 100
    findings: list[dict[str, str]] = []

    if not watertight:
        score -= 35
        findings.append(
            {
                "severity": "fail",
                "check": "watertight",
                "message": f"Non-watertight mesh ({boundary_edges} open boundary edges, {non_manifold_edges} non-manifold edges).",
            }
        )
    else:
        findings.append({"severity": "pass", "check": "watertight", "message": "Mesh is watertight and manifold."})

    if not z_bound_safe:
        score -= 20
        findings.append(
            {
                "severity": "fail",
                "check": "z_bound",
                "message": f"Geometry extends below Z=0 (min_z={bbox.min_z:.2f} mm).",
            }
        )
    elif not on_print_bed:
        score -= 10
        findings.append(
            {
                "severity": "warn",
                "check": "z_bound",
                "message": f"Model floats above Z=0 (min_z={bbox.min_z:.2f} mm).",
            }
        )
    else:
        findings.append({"severity": "pass", "check": "z_bound", "message": "Rests cleanly on Z=0."})

    if bed_contact_area < 25.0:
        score -= 20
        findings.append(
            {
                "severity": "warn",
                "check": "bed_contact",
                "message": f"Very small Z=0 bed contact area ({bed_contact_area:.1f} mm2); consider adding a brim or reorienting.",
            }
        )
    elif contact_ratio_pct < 15.0:
        score -= 8
        findings.append(
            {
                "severity": "warn",
                "check": "bed_contact",
                "message": f"Low bed contact ratio ({contact_ratio_pct:.1f}% of XY footprint, {bed_contact_area:.1f} mm2).",
            }
        )
    else:
        findings.append(
            {
                "severity": "pass",
                "check": "bed_contact",
                "message": f"Strong bed contact ({bed_contact_area:.1f} mm2, {contact_ratio_pct:.1f}% of XY footprint).",
            }
        )

    severe_overhang_pct = (severe_overhang_area / max(1e-6, total_area)) * 100.0
    if overhang_gt_60_area > 50.0:
        score -= 20
        findings.append(
            {
                "severity": "fail",
                "check": "overhangs",
                "message": f"Significant steep overhangs >60 deg ({overhang_gt_60_area:.1f} mm2, max {max_overhang_angle:.1f} deg); supports likely needed.",
            }
        )
    elif severe_overhang_area > 25.0:
        score -= 10
        findings.append(
            {
                "severity": "warn",
                "check": "overhangs",
                "message": f"Moderate overhangs >{overhang_threshold_deg:.0f} deg ({severe_overhang_area:.1f} mm2, max {max_overhang_angle:.1f} deg).",
            }
        )
    elif severe_overhang_area > 0.0:
        findings.append(
            {
                "severity": "pass",
                "check": "overhangs",
                "message": f"Negligible overhang area ({severe_overhang_area:.1f} mm2, e.g. small corner chamfer crease; support-free).",
            }
        )
    else:
        findings.append(
            {
                "severity": "pass",
                "check": "overhangs",
                "message": f"Zero overhangs above {overhang_threshold_deg:.0f} deg (max {max_overhang_angle:.1f} deg).",
            }
        )

    if len(part_bboxes) > 1:
        if any_overlap:
            score -= 25
            findings.append(
                {
                    "severity": "fail",
                    "check": "part_clearance",
                    "message": f"Detected {len(part_bboxes)} parts with overlapping XY bounding boxes.",
                }
            )
        elif min_gap_mm is not None and min_gap_mm < min_part_gap_mm:
            score -= 8
            findings.append(
                {
                    "severity": "warn",
                    "check": "part_clearance",
                    "message": f"Multi-part minimum XY gap is {min_gap_mm:.2f} mm (recommended >= {min_part_gap_mm:.0f} mm).",
                }
            )
        else:
            findings.append(
                {
                    "severity": "pass",
                    "check": "part_clearance",
                    "message": f"{len(part_bboxes)} disjoint parts with {min_gap_mm:.2f} mm minimum XY gap.",
                }
            )

    if not fits_bed:
        score -= 15
        findings.append(
            {
                "severity": "warn",
                "check": "bed_fit",
                "message": (
                    f"Model ({bbox.size_x:.2f} x {bbox.size_y:.2f} x {bbox.size_z:.2f} mm) exceeds "
                    f"reference bed ({bed_x:.0f} x {bed_y:.0f} x {bed_z:.0f} mm)."
                ),
            }
        )
    else:
        findings.append(
            {
                "severity": "pass",
                "check": "bed_fit",
                "message": f"Fits inside reference bed ({bed_x:.0f} x {bed_y:.0f} x {bed_z:.0f} mm).",
            }
        )

    if not spec_passed:
        score -= 15
        findings.append(
            {
                "severity": "fail",
                "check": "spec_dimensions",
                "message": "One or more bounding-box dimensions deviate from expected spec values.",
            }
        )

    score = max(0, min(100, score))

    return {
        "file": str(stl_path),
        "triangle_count": len(triangles),
        "bounding_box_mm": bbox.to_dict(),
        "surface_area_mm2": round(total_area, 2),
        "volume_mm3": round(volume_mm3, 2),
        "volume_cm3": round(volume_cm3, 2),
        "watertight": watertight,
        "boundary_edges": boundary_edges,
        "non_manifold_edges": non_manifold_edges,
        "bed_contact": {
            "min_z_mm": round(bbox.min_z, 3),
            "z_bound_safe": z_bound_safe,
            "on_print_bed": on_print_bed,
            "contact_area_mm2": round(bed_contact_area, 2),
            "xy_footprint_mm2": round(xy_footprint_mm2, 2),
            "contact_ratio_pct": round(contact_ratio_pct, 1),
        },
        "overhangs": {
            "threshold_deg": overhang_threshold_deg,
            "max_angle_deg": round(max_overhang_angle, 1),
            "downward_nonbed_area_mm2": round(downward_nonbed_area, 2),
            "severe_overhang_area_mm2": round(severe_overhang_area, 2),
            "severe_overhang_pct": round(severe_overhang_pct, 2),
            "area_45_to_60_deg_mm2": round(overhang_45_60_area, 2),
            "area_gt_60_deg_mm2": round(overhang_gt_60_area, 2),
        },
        "parts": {
            "count": len(part_bboxes),
            "min_inter_part_gap_mm": min_gap_mm,
            "xy_bbox_overlap": any_overlap,
            "part_bboxes_mm": [b.to_dict() for b in part_bboxes],
        },
        "printer_bed_mm": {"x": bed_x, "y": bed_y, "z": bed_z},
        "fits_bed": fits_bed,
        "spec_checks": spec_checks,
        "spec_passed": spec_passed,
        "dfm_score": score,
        "findings": findings,
    }


def generate_viewer_html(
    stl_path: Path,
    output_html: Path,
    title: str | None = None,
    metrics: dict[str, object] | None = None,
    bed_mm: tuple[float, float, float] = (220.0, 220.0, 270.0),
) -> Path:
    """Generate a self-contained Three.js HTML viewer with embedded STL and Z-section slider."""
    raw_bytes = stl_path.read_bytes()
    # Always embed compact binary STL bytes so the browser loader only needs binary parsing
    binary_bytes = raw_bytes if _is_binary_stl(raw_bytes) else to_binary_stl_bytes(parse_stl_bytes(raw_bytes))
    b64_stl = base64.b64encode(binary_bytes).decode("ascii")

    report = metrics if metrics is not None else analyze_stl(stl_path, bed_mm=bed_mm)
    bbox = report["bounding_box_mm"]
    bed_contact = report["bed_contact"]
    overhangs = report["overhangs"]
    parts = report["parts"]
    page_title = html.escape(title or f"{stl_path.stem} — 3D Print Preview")
    bed_x, bed_y, bed_z = bed_mm

    score_val = int(report.get("dfm_score", 0))  # type: ignore[arg-type]
    score_color = "#22c55e" if score_val >= 85 else ("#eab308" if score_val >= 65 else "#ef4444")
    fits_label = "YES" if report.get("fits_bed") else "NO"
    watertight_label = "YES" if report.get("watertight") else "NO"

    findings_html = "\n".join(
        f'<li class="finding-{html.escape(f["severity"])}"><strong>{html.escape(f["check"])}:</strong> {html.escape(f["message"])}</li>'
        for f in report.get("findings", [])  # type: ignore[union-attr]
    )

    meta_json = json.dumps(
        {
            "bbox": bbox,
            "bed": {"x": bed_x, "y": bed_y, "z": bed_z},
        }
    )

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{page_title}</title>
  <style>
    :root {{
      --bg: #0f172a;
      --panel: rgba(15, 23, 42, 0.90);
      --border: rgba(148, 163, 184, 0.25);
      --text: #e2e8f0;
      --muted: #94a3b8;
      --accent: #38bdf8;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; height: 100%; overflow: hidden;
      background: var(--bg); color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }}
    #viewport {{ position: fixed; inset: 0; }}
    #hud {{
      position: fixed; top: 14px; left: 14px; width: 320px; max-height: calc(100vh - 28px);
      overflow-y: auto; padding: 14px 16px; border-radius: 12px;
      background: var(--panel); border: 1px solid var(--border);
      backdrop-filter: blur(8px); font-size: 13px; line-height: 1.45;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }}
    h1 {{ margin: 0 0 8px 0; font-size: 15px; font-weight: 600; color: #f8fafc; }}
    .score-pill {{
      display: inline-block; padding: 2px 9px; border-radius: 999px;
      font-weight: 700; font-size: 12px; color: #0f172a; background: {score_color};
      margin-bottom: 10px;
    }}
    .grid {{
      display: grid; grid-template-columns: 1fr auto; gap: 4px 10px;
      padding: 8px 0; border-top: 1px solid var(--border); border-bottom: 1px solid var(--border);
    }}
    .k {{ color: var(--muted); }}
    .v {{ font-weight: 600; text-align: right; font-variant-numeric: tabular-nums; }}
    .section {{ margin-top: 10px; }}
    .section label {{ display: flex; justify-content: space-between; font-size: 12px; color: var(--muted); margin-bottom: 4px; }}
    input[type="range"] {{ width: 100%; accent-color: var(--accent); }}
    .btn-row {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }}
    button {{
      flex: 1 1 auto; padding: 5px 8px; border-radius: 6px; cursor: pointer;
      border: 1px solid var(--border); background: rgba(30, 41, 59, 0.9);
      color: var(--text); font-size: 12px; font-weight: 500;
    }}
    button:hover {{ border-color: var(--accent); color: #fff; }}
    button.active {{ background: var(--accent); color: #0f172a; border-color: var(--accent); }}
    .findings {{ margin: 8px 0 0 0; padding-left: 16px; font-size: 11.5px; }}
    .findings li {{ margin-bottom: 4px; }}
    .finding-pass {{ color: #86efac; }}
    .finding-warn {{ color: #fde047; }}
    .finding-fail {{ color: #fca5a5; }}
    #offline-banner {{
      display: none; position: fixed; bottom: 14px; right: 14px; max-width: 380px;
      padding: 10px 14px; border-radius: 8px; background: #7f1d1d; color: #fecaca;
      border: 1px solid #ef4444; font-size: 12px;
    }}
  </style>
</head>
<body>
  <div id="viewport"></div>
  <aside id="hud">
    <h1>{page_title}</h1>
    <div class="score-pill">DFM Score: {score_val} / 100</div>
    <div class="grid">
      <span class="k">Dimensions (X×Y×Z)</span><span class="v">{bbox["x"]} × {bbox["y"]} × {bbox["z"]} mm</span>
      <span class="k">Volume / Facets</span><span class="v">{report["volume_cm3"]} cm³ · {report["triangle_count"]} tris</span>
      <span class="k">Watertight / Parts</span><span class="v">{watertight_label} · {parts["count"]}</span>
      <span class="k">Z=0 Bed Contact</span><span class="v">{bed_contact["contact_area_mm2"]} mm² ({bed_contact["contact_ratio_pct"]}%)</span>
      <span class="k">Overhangs (&gt;{overhangs["threshold_deg"]}°)</span><span class="v">{overhangs["severe_overhang_area_mm2"]} mm² (max {overhangs["max_angle_deg"]}°)</span>
      <span class="k">Fits Bed ({bed_x:.0f}×{bed_y:.0f}×{bed_z:.0f})</span><span class="v">{fits_label}</span>
    </div>

    <div class="section">
      <label><span>Z Cross-Section Cut</span><span id="slice-val">100%</span></label>
      <input id="slice-slider" type="range" min="0" max="100" value="100" step="0.5" />
    </div>

    <div class="section">
      <div class="btn-row">
        <button data-cam="iso">Iso</button>
        <button data-cam="top">Top</button>
        <button data-cam="side">Side</button>
        <button data-cam="front">Front</button>
        <button data-cam="bottom">Bottom</button>
      </div>
      <div class="btn-row">
        <button id="btn-wire">Wireframe</button>
        <button id="btn-bed" class="active">Bed Grid</button>
        <button id="btn-spin">Spin</button>
      </div>
    </div>

    <details class="section" open>
      <summary style="cursor:pointer;color:var(--muted);font-size:12px;">DFM Metrology Checks</summary>
      <ul class="findings">{findings_html}</ul>
    </details>
  </aside>
  <div id="offline-banner">Three.js CDN could not be loaded (offline environment). Metrology summary above is still embedded.</div>

  <script type="importmap">
  {{
    "imports": {{
      "three": "https://cdn.jsdelivr.net/npm/three@0.168.0/build/three.module.js",
      "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.168.0/examples/jsm/"
    }}
  }}
  </script>
  <script type="module">
    const STL_B64 = "{b64_stl}";
    const META = {meta_json};

    function decodeBase64(b64) {{
      const bin = atob(b64);
      const buf = new ArrayBuffer(bin.length);
      const view = new Uint8Array(buf);
      for (let i = 0; i < bin.length; i++) view[i] = bin.charCodeAt(i);
      return buf;
    }}

    try {{
      const THREE = await import("three");
      const {{ OrbitControls }} = await import("three/addons/controls/OrbitControls.js");
      const {{ STLLoader }} = await import("three/addons/loaders/STLLoader.js");

      const container = document.getElementById("viewport");
      const scene = new THREE.Scene();
      scene.background = new THREE.Color(0x0f172a);

      const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.5, 5000);
      const renderer = new THREE.WebGLRenderer({{ antialias: true }});
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      renderer.setSize(window.innerWidth, window.innerHeight);
      renderer.localClippingEnabled = true;
      container.appendChild(renderer.domElement);

      const controls = new OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true;
      controls.dampingFactor = 0.08;

      scene.add(new THREE.AmbientLight(0xffffff, 0.55));
      const key = new THREE.DirectionalLight(0xffffff, 0.95);
      key.position.set(180, 260, 220);
      scene.add(key);
      const fill = new THREE.DirectionalLight(0x93c5fd, 0.45);
      fill.position.set(-200, 120, -180);
      scene.add(fill);

      // Parse embedded binary STL and map OpenSCAD Z-up -> Three.js Y-up
      const loader = new STLLoader();
      const geom = loader.parse(decodeBase64(STL_B64));
      geom.rotateX(-Math.PI / 2);
      geom.computeBoundingBox();
      const box = geom.boundingBox;
      const cx = (box.min.x + box.max.x) / 2;
      const cz = (box.min.z + box.max.z) / 2;
      geom.translate(-cx, -box.min.y, -cz);
      geom.computeBoundingBox();
      geom.computeVertexNormals();

      const size = new THREE.Vector3();
      geom.boundingBox.getSize(size);
      const maxDim = Math.max(size.x, size.y, size.z, 10);

      const clipPlane = new THREE.Plane(new THREE.Vector3(0, -1, 0), size.y + 1);
      const mat = new THREE.MeshStandardMaterial({{
        color: 0xf59e0b,
        roughness: 0.42,
        metalness: 0.08,
        side: THREE.DoubleSide,
        clippingPlanes: [clipPlane],
        clipShadows: true,
      }});
      const mesh = new THREE.Mesh(geom, mat);
      scene.add(mesh);

      // Print bed grid & reference printer boundary
      const bedGroup = new THREE.Group();
      const bedSize = Math.max(META.bed.x, META.bed.y);
      const grid = new THREE.GridHelper(bedSize, Math.round(bedSize / 10), 0x38bdf8, 0x1e293b);
      bedGroup.add(grid);
      const outlineGeom = new THREE.EdgesGeometry(new THREE.BoxGeometry(META.bed.x, 0.2, META.bed.y));
      const outline = new THREE.LineSegments(outlineGeom, new THREE.LineBasicMaterial({{ color: 0x38bdf8 }}));
      bedGroup.add(outline);
      scene.add(bedGroup);

      function setCamera(mode) {{
        const d = maxDim * 1.65;
        const cy = size.y * 0.45;
        controls.target.set(0, cy, 0);
        if (mode === "top") camera.position.set(0, d * 1.35, 0.01);
        else if (mode === "bottom") camera.position.set(0, -d * 1.35, 0.01);
        else if (mode === "side") camera.position.set(d * 1.35, cy, 0);
        else if (mode === "front") camera.position.set(0, cy, d * 1.35);
        else camera.position.set(d * 0.9, d * 0.78, d * 0.95);
        controls.update();
      }}
      setCamera("iso");

      // UI hooks
      const slider = document.getElementById("slice-slider");
      const sliceVal = document.getElementById("slice-val");
      slider.addEventListener("input", () => {{
        const pct = parseFloat(slider.value);
        const cutY = (pct / 100) * (size.y + 0.5);
        clipPlane.constant = pct >= 99.9 ? size.y + 10 : cutY;
        sliceVal.textContent = pct >= 99.9 ? "100%" : `${{cutY.toFixed(1)}} mm (${{pct.toFixed(0)}}%)`;
      }});

      document.querySelectorAll("button[data-cam]").forEach((btn) => {{
        btn.addEventListener("click", () => setCamera(btn.dataset.cam));
      }});

      const btnWire = document.getElementById("btn-wire");
      btnWire.addEventListener("click", () => {{
        mat.wireframe = !mat.wireframe;
        btnWire.classList.toggle("active", mat.wireframe);
      }});

      const btnBed = document.getElementById("btn-bed");
      btnBed.addEventListener("click", () => {{
        bedGroup.visible = !bedGroup.visible;
        btnBed.classList.toggle("active", bedGroup.visible);
      }});

      let autoSpin = false;
      const btnSpin = document.getElementById("btn-spin");
      btnSpin.addEventListener("click", () => {{
        autoSpin = !autoSpin;
        btnSpin.classList.toggle("active", autoSpin);
      }});

      window.addEventListener("resize", () => {{
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
      }});

      function animate() {{
        requestAnimationFrame(animate);
        if (autoSpin) mesh.rotation.y += 0.006;
        controls.update();
        renderer.render(scene, camera);
      }}
      animate();
    }} catch (err) {{
      document.getElementById("offline-banner").style.display = "block";
      console.error("Viewer error:", err);
    }}
  </script>
</body>
</html>
"""

    output_html.parent.mkdir(parents=True, exist_ok=True)
    output_html.write_text(html_content, encoding="utf-8")
    return output_html
