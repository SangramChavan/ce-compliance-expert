# PCB compliance design review — [board name, revision]

Date: [date] · Reviewer: [name] · Tools: [script versions, KiCad version]
Scope: design review for CE-related risks. **Not a certification. A clean DRC is not CE conformity.**

## 1. Inputs and integrity
| File | SHA-256 (first 12) | Detected format | Route | Status (tested-synthetic / documented / unsupported) |
|---|---|---|---|---|
Originals unchanged after review: [yes/no — hash compare].

## 2. Parse route and lost information
- Route used: …
- Information not available from the source: … (e.g. no component values from Gerber; stack-up unknown)

## 3. Board summary
Outline [W × H mm]; layers [n]; stack-up [from source / unknown]; components [n]; nets [n]; tracks/vias/zones [n].

## 4. Net classification
| Class | Nets | Basis (review config / name heuristic) |
|---|---|---|
| Hazardous (mains/HV) | | |
| SELV/ES1 | | |
| Ground/PE | | |
| High-speed / clocks | | |
| RF | | |

## 5. DRC (design-rule only)
Violations: [n]; unconnected: [n]. Notable: … DRC rules are the designer's; they are not safety requirements.

## 6. Safety measurements
| Barrier | Measured min. same-layer distance | Location | Required (value, source clause) | Result |
|---|---|---|---|---|
Creepage along surfaces, slots, under components, inner layers: **Requires inspection** (list).

## 7. EMC / RF / SI / thermal findings
(finding table — see 9)

## 8. Renders
Per-layer and annotated overview: [file names]. Observations from renders (only what they show): …

## 9. Findings
| ID | Severity | Category | Location | Observation | Applicable requirement | Compliance impact | Engineering recommendation | Verification | Confidence |
|---|---|---|---|---|---|---|---|---|---|

## 10. Information required to close open items
1. …

## 11. Statement
Review based on the files listed; no files were modified. Findings marked "Requires inspection" need measurement on a sample or information not contained in the design data.
