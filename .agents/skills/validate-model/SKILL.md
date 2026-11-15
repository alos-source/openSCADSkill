---
name: validate-model
description: Create a simple validation checklist for a model before export or sharing.
---

# Validate Model

Use this skill to leave a short review checklist for print readiness and manual verification.

## Workflow
1. Run `uv run python ai/shared/scripts/scad_cli.py validate <path>` (or `ai/shared/scripts/validate-model.ps1 -InputFile <path>` on Windows).
2. Review the `--hardwarnings` check result and generated checklist (`<input>_validation.txt`).
3. Update the remaining manual/print checkboxes after visual inspection or after printing.

## Output
- A text checklist is written next to the source file.
