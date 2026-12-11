# BOM compliance review

## Tooling: `scripts/bom_check.py`
- Reads CSV or XLSX; finds the header row even under title rows; maps common column names (Designator/Reference/RefDes, Value/Comment, Footprint/Package, Manufacturer, MPN/Part Number, Qty/Quantity, DNP).
- Expands designator ranges (R1-R4), checks quantity vs designator count, flags missing MPN (High for safety-critical and RF parts), classifies critical components, cross-checks against the board JSON (in BOM not on board / on board not in BOM) and the pick-and-place file.
- Writes the RoHS/REACH register with default status **Supplier declaration required** for every line; only an `--evidence` CSV (MPN, status, document, date) changes a status, and "Evidence available" requires a document reference.
- Tested on synthetic CSV and XLSX of the same BOM: identical results (15 lines, 11 findings, 3 High: F1 fuse, T1 transformer, C3 Y-capacitor without MPN; C3 in BOM but not on board; AE1 in PnP but not BOM).

## Critical component classes the script flags
| Class | Why critical | Evidence to collect |
|---|---|---|
| Fuse, thermal fuse, PTC | Safety: fault protection | Rating, breaking capacity, approvals (EN 60127 / UL 248), manufacturer certificate |
| X/Y capacitors | Safety: insulation, touch current | Class (X1/X2/Y1/Y2), EN/IEC 60384-14 approval certificate |
| Transformers, optocouplers, isolators | Safety: reinforced insulation | Insulation approvals (VDE, UL, CQC with IEC standard), creepage of the part |
| Varistors / MOV, GDT, TVS | EMC/safety: surge | Voltage, energy, thermal protection, approvals (UL 1449 etc.) |
| Mains connectors, inlets, terminal blocks, relays | Safety | Ratings, approvals, creepage |
| Batteries / cells | Safety + Batteries Reg. | EN 62133-2 / IEC 62619 test reports, UN 38.3, MSDS |
| RF modules | RED | Module RED certificate/test reports, DoC, integration guide, FW version |
| Crystals, CM chokes, filters | EMC | Datasheet; alternates may change emission |
| Enclosure, plastics | Fire, IP, mechanical | UL 94 rating / glow-wire data |

## Alternate parts policy
For each critical part record "alternates allowed: no / yes (list) / only equivalent approvals". A substitution of a critical part after testing may invalidate test reports; record in the technical documentation and assess.

## Supplier evidence requests (template text to send to suppliers — the user sends, not the skill)
Ask for: RoHS declaration listing the Directive and amendments (incl. (EU) 2015/863) with any exemptions used by number; REACH SVHC declaration against the Candidate List with its date; full material declaration (IPC-1752A class D or IEC 62474) for high-risk parts; safety approvals certificates for critical parts.
