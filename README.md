# ce-compliance-expert — install and usage

A Claude skill for engineering-grade CE marking and EU product-compliance work on electronic, wireless, battery and industrial products, with native PCB/schematic/BOM analysis scripts. Built 11 Dec 2026.

## What's in the folder
```
SKILL.md                 entry point (rules, 12-step workflow, output format A–K, script table)
references/  (17)        EU law, conformity assessment, harmonised standards, EMC, safety, radio, cyber,
                         batteries/packaging/ecodesign, RoHS/REACH, machinery, PCB, schematic, BOM,
                         file-format matrix, cost estimation, regulatory sources (with check dates), limitations
templates/   (9)         product assessment, PCB review report, EU DoC (DRAFT), TCF checklist (25 items),
                         EMC test plan, lab test matrix, risk assessment, gap report, PCB review config
workflows/   (6)         classification, standards verification, PCB analysis, lab assessment,
                         test-report review, final review
examples/    (5)         industrial controller (real script output), AC-DC PSU, ESP32 device,
                         battery NFC reader, conveyor machine
scripts/     (11 + docs) intake, KiCad/Gerber/IPC-D-356/IPC-2581/EAGLE extraction, checks, DRC, renders,
                         schematic, BOM; SCHEMA.md; setup.sh; requirements.txt
tests/                   synthetic fixtures, run_tests.sh, check_results.py, VALIDATION.md
evals/       (3)         test prompts for skill-level evaluation (not yet run)
```

## Install
1. **As a skill:** copy the whole `ce-compliance-expert/` folder into your skills directory (Claude Code: `~/.claude/skills/`; or upload the zip where your Claude app manages skills, if it accepts folders/zips). Saving only `SKILL.md` gives you the rules and workflow but not the references, templates or scripts.
2. **Script dependencies (optional, for design-file analysis):** read `scripts/setup.sh` first, then run it on a Linux machine. It creates a venv at `/opt/cevenv` with kiutils, gerbonara, pygerber, shapely, matplotlib, numpy, openpyxl (versions in `scripts/requirements.txt`) and tells you to install KiCad 7+ (`kicad-cli` + `pcbnew` Python) and poppler-utils with your package manager.
3. **Check it works:** `REGEN=1 bash tests/run_tests.sh` → expect `passed=25 failed=0` and `30/30 assertions passed`.

## Use
Ask in plain words, e.g.:
- "What do I need to sell this 230 V controller with an ESP32 in Germany?"
- "Review this KiCad board for CE risks" (attach .kicad_pcb, BOM, schematic)
- "Here are our Gerbers and IPC-356 netlist — check mains spacing"
- "Draft the EU DoC and technical-file checklist for our PSU"
- "Estimate EMC and RED test cost in India vs Germany"

For design reviews, fill `templates/pcb-review-config.example.json` (hazardous nets, isolation groups, design currents, and required distances **only** once established from the applicable standard). Without it the scripts measure and report, but don't give pass/fail.

## Important
- Outputs are engineering assessments and drafts. The manufacturer declares conformity and signs the DoC.
- Re-verify law and standards status before relying on them (sources and check dates: `references/regulatory-sources.md`).
- Format support is honest in `references/file-format-matrix.md`; only synthetic files were tested.
