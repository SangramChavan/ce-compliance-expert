# Workflow: PCB / design-file analysis

Python: `/opt/cevenv/bin/python` for most scripts; KiCad's Python (`/usr/bin/python3` with `import pcbnew`) for `convert_native.py`. Set up with `scripts/setup.sh` (read it first; it installs packages).

## 1. Intake (never modify originals)
```bash
python scripts/file_intake.py UPLOADS/ -o work/intake.json
```
Read `detected`, `parse_route`, `route_status`. Tell the user which files will be parsed, which only inventoried, which are unsupported and what you need instead (`references/file-format-matrix.md`).

## 2. Get a canonical board JSON
| Source | Command |
|---|---|
| KiCad | `python scripts/kicad_extract.py board.kicad_pcb -o work/board.json` (+ `python scripts/run_drc.py board.kicad_pcb -o work/drc.json`) |
| Gerber X2 set | `python scripts/gerber_inventory.py GERBER_DIR -o work/inv.json --canonical work/board.json` |
| Gerber without X2 + IPC-D-356 | as above, then `python scripts/ipc356_extract.py net.ipc --apply-to work/board.json --out-board work/board.merged.json` |
| Gerber with odd file names | add `--map map.json`: JSON of file-name regex to layer name, e.g. `{".*\\.top$": "top copper", ".*\\.bot$": "bottom copper", ".*\\.out$": "mechanical outline", ".*\\.nc$": "drill unknown"}` (other names: "inner_01 copper", "ignore") |
| IPC-2581 | `python scripts/ipc2581_extract.py design.xml -o work/board.json` |
| EAGLE XML / Altium / CADSTAR / Fabmaster / P-CAD | `/usr/bin/python3 scripts/convert_native.py IN -o work/conv/` then the KiCad route on the converted copy; read `conversion_log.json` known losses |

Always read `lost_information` in the output and repeat it in the report.

## 3. Review config (before believing safety findings)
Copy `templates/pcb-review-config.example.json` and fill: hazardous net patterns, isolation groups (net lists per side of each barrier), design currents, and — only after you've established them from the applicable standard with the user — required distances with their source clause. Leave values `null` when unknown: the script then measures and reports without pass/fail.

## 4. Checks and renders
```bash
python scripts/pcb_checks.py work/board.json -c work/review-config.json -o work/findings.json --md work/findings.md
python scripts/render_review.py work/board.json -f work/findings.json -o work/renders/
```
Look at every PNG (Read tool). Describe only what is drawn. Add your own visual findings with confidence "Requires inspection" unless measured.

## 5. Schematic and BOM
```bash
python scripts/sch_extract.py design.kicad_sch -o work/sch.json --md work/sch.md
python scripts/bom_check.py bom.csv -o work/bom.json --md work/bom.md --board work/board.json --pnp pos.csv [--evidence evidence.csv]
```

## 6. Merge and report
Use `templates/pcb-review-report.md`. Keep categories apart (fabrication rule / electrical rule / product safety / EMC-RF-SI recommendation / material). Re-run `file_intake.py` and compare hashes; state that originals are unchanged.

## Pitfalls
- Coordinates: KiCad y grows downward; Gerber/IPC-2581 y grows upward. State the frame with every location (`source.y_up`).
- Gerber gives no component values; don't claim missing protection parts — say "cannot confirm".
- A finding at "Critical" needs a reviewer-supplied requirement with a source; without it, report the measurement.
