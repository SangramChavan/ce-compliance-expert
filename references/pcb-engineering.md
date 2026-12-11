# PCB engineering review method

## 1. Principles
- Work on copies; `file_intake.py` hashes every input and the test suite proves originals are unchanged.
- Everything goes through one **canonical board JSON** (`scripts/SCHEMA.md`) so the same checks run on KiCad, Gerber, IPC-2581 and converted EAGLE data, and every finding points back to source ref/net/layer/coordinates with the coordinate frame stated (`source.y_up`: KiCad frame y down, Gerber/IPC-2581 frame y up).
- Record **lost information** for each route (e.g. Gerber without X2 has no nets until merged with IPC-D-356; Gerber never carries component values).
- Keep four kinds of finding apart: **fabrication design rule**, **electrical design rule**, **product-safety requirement**, **EMC/RF/SI recommendation**. DRC answers the first two only, against rules the designer typed.

## 2. What `pcb_checks.py` measures (all rows tested on synthetic boards)
| Check | Output category | Needs | Confidence logic |
|---|---|---|---|
| Unrouted connections (from KiCad connectivity) | electrical-design-rule | KiCad pcbnew route | Verified |
| Hazardous copper to board edge | product-safety | outline + nets; hazardous nets from config (or guessed by name, stated) | Pass/fail only if `hazardous_to_edge.value` given with source; else measurement only |
| Min copper spacing between isolation groups (same layer) | product-safety | config isolation groups; required creepage/clearance with source | Verified measurement; pass/fail only vs reviewer values. Surface creepage paths, under-component paths and inner-layer/through-board paths need inspection |
| Power/hazardous net narrowest segment and IPC-2221 current estimate | thermal-power-integrity | track widths; copper thickness (35 µm assumed if unknown, stated) | Probable when design current supplied; otherwise Requires inspection |
| Crystal/oscillator near edge | emc-recommendation | refdes/value | Probable |
| Protection device distance to connector | emc-recommendation | refdes + values (MOV/TVS/ESD) | Probable; "cannot confirm" when values absent (Gerber) |
| RF module / antenna keep-out copper | rf-design | RF part detection; keep-out radius default 6 mm (heuristic, configurable) | Requires inspection (datasheet keep-out governs) |
| Ground plane coverage per layer | emc-recommendation | zones/regions with net | Probable |
| Differential pair length mismatch | signal-integrity | net-name pairs (_P/_N, DP/DN) | Probable |

`run_drc.py` runs KiCad DRC where available (KiCad 7 here uses pcbnew `WriteDRCReport`). In the test it reported 60 violations and 18 unconnected and **did not** flag the 0.20 mm primary–secondary gap — proof that DRC is not a safety review.

## 3. Visual review
`render_review.py` draws per-layer PNGs plus an annotated overview with finding markers from parsed geometry only. Read them and describe what you see; never describe features the source cannot carry.

## 4. Manual review checklist (human/inspection items)
- Creepage along surface including slots (slot width credit per standard), under optocouplers/transformers, across connectors
- Inner-layer distances and through-board (distance through insulation) requirements
- Component body heights vs enclosure clearance; heatsinks bridging barriers
- Conformal coating/potting claims
- Thermal relief on high-current pads; via current capacity
- Test points, programming headers exposed (cyber: debug ports)
- Fiducials, panelisation, assembly notes (manufacturability, not CE)
- Marking: polarity, warnings, safety symbols on silkscreen where required

## 5. The 11 PCB deliverables (from the build prompt)
1. File inventory and hash log (`intake.json`)
2. Format/parse route and lost-information statement
3. Canonical board summary (layers, stackup, outline, counts)
4. Net classification (hazardous/SELV/ground/high-speed/RF) with source of each classification
5. DRC result (if available) clearly labelled as design-rule only
6. Safety measurements (edge, isolation) with reviewer values and sources
7. EMC/RF/SI findings with confidence
8. Renders (per-layer + annotated)
9. Findings table (finding format in SKILL.md)
10. Information required to close Requires-inspection items
11. Statement that originals were not modified (hash compare)
Template: `templates/pcb-review-report.md`.
