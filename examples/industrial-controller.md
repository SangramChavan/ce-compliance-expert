# Worked example 1 — Industrial controller (synthetic board SYN-CTRL-01)

> **Synthetic example.** The board is the test fixture in `tests/fixtures/synthetic/kicad/syn-ctrl-01/`, with deliberately planted faults. Findings below are the **real outputs** of the scripts on 11 Dec 2026 (`tests/output/`). Legal status facts as verified in `references/` (Dec 2026). Not a real product.

## Input (as a user would give it)
"230 V AC powered controller with an ESP32-S3 module, 24 V output for sensors, USB-C for service. Sold to factories in Germany. Here's the KiCad project, the BOM and the schematic of the 24 V input. What do we need for CE?"

## A. Product summary
| Item | Value | Basis |
|---|---|---|
| Supply | 230 V AC, internal flyback (HV_DC+ → SEC_24V) | Fact (nets AC_L, HV_DC+, SEC_24V in PCB) + Assumption (230 V from user) |
| Radio | ESP32-S3-WROOM-1 (Wi-Fi/BLE 2.4 GHz) | Fact (U2 value, BOM) |
| Environment | Industrial | Assumption (user says factories) |
| Connectivity | Wi-Fi — internet-connected? | **Info required** |

## B. Applicable legislation (dates verified Dec 2026, see regulatory-sources.md)
- **RED 2014/53/EU — applies** (intentional radio). Covers safety 3(1)(a) and EMC 3(1)(b); LVD and EMC Directive do not apply separately to a radio product.
- **RED 3(3)(d)(e)(f) via Del. Reg. 2022/30 — applies if internet-connected** (in force since 1 Aug 2025); CRA replaces it from 11 Dec 2027.
- **RoHS — applies** (CE). **WEEE, REACH — apply** (non-CE). **Machinery — does not apply** to this controller alone (not a safety component — confirm it performs no safety function). **GPSR — no** (professional product, unless also sold to consumers).

## C. Route
RED 3(1)(a)/(b): Module A with harmonised standards. 3(2): Module A if OJ standards applied in full. 3(3): Module A only if EN 18031-1 applied in full **and** no restriction hits (e.g. the user can't skip setting a password); else notified body.

## D. Standards (verify editions before use)
EN IEC 62368-1 or EN 61010-1/-2-201 (decide by intended use — control equipment suggests 61010) · EN 301 489-1 + -17 (-17 V3.3.1 listed in RED summary 7 Sep 2026) plus EN IEC 61000-6-2/-6-4 for industrial immunity/emission of non-radio parts · EN 300 328 V2.2.2 (listed) · EN 62479 or EN 62311 (RF exposure) · EN 18031-1:2024 (listed with restrictions, Decision 2025/138) · EN IEC 63000 (RoHS TD).

## E. Design review (real script output, 17 findings without review config)
| ID | Sev. | Category | Observation | Confidence |
|---|---|---|---|---|
| PCB-002 | High → **Critical with review config** | product-safety | AC_L copper 0.47 mm from board edge | Verified |
| PCB-003 | High → **Critical with review config** | product-safety | 0.20 mm between HV_DC+ and SEC_24V (primary–secondary) on F.Cu | Verified (measurement); creepage paths Requires inspection |
| PCB-005 | Medium → **High with review config** | thermal | AC_L 0.25 mm wide; IPC-2221 ≈ 0.88 A at 10 °C rise; with the config (2.0 A design current) it is below the need | Probable |
| PCB-011 | Medium | emc | Crystal Y1 1.4 mm from edge | Probable |
| PCB-012/013 | Medium | emc | MOV RV1 16 mm from J1; ESD array D1 29 mm from USB J2 | Probable |
| PCB-015 | Medium | rf | GND copper on B.Cu within the antenna keep-out marker AE1 | Requires inspection |
| PCB-016 | Medium | emc | No layer > 60 % ground coverage (B.Cu 41 %) | Probable |
| PCB-017 | Low | SI | USB pair mismatch 4.0 mm | Probable |
| PCB-001 | High | electrical rule | 18 unrouted connections | Verified |
DRC: 60 violations, 18 unconnected — and DRC **did not** flag the 0.20 mm primary–secondary gap.
BOM (11 findings): no MPN for fuse F1, transformer T1 and Y-cap C3 (High); C3 in BOM but not on the board; AE1 on the board/PnP but not in BOM.
Schematic (24 V input sheet): J1 pin 2 unconnected; /VIN_24V has no protection part; R1 no MPN.

(The "Critical" grades appear only with `tests/review-config.TEST.json`, whose distances are labelled TEST VALUES, not from a standard. A real review needs distances established from the chosen standard.)

## F. Top gaps
1. Primary–secondary spacing and mains-to-edge distance (redesign) — Critical
2. Safety-critical parts without MPN/approvals (F1, T1, C3) — High
3. Unrouted board — High (cannot be tested as is)
4. Protection placement and ground plane — Medium (EMC risk)
5. Cyber evidence for EN 18031-1 — depends on connectivity answer

## G–H. Test plan and cost (estimate)
Pre-compliance EMC day after layout fixes; then accredited: safety (62368-1 or 61010-1), RED EMC (301 489-1/-17 + industrial levels), radio EN 300 328 (partial if module report reusable within its conditions), RF exposure, EN 18031-1 assessment. Indicative total (heuristic bands, cost-estimation.md): India ₹8 L–₹25 L / EU €20k–€60k, 3–6 months including one re-spin.

## I–J. Documentation and DoC
TCF: about 6/25 items available (schematic, layout, BOM, module datasheet…); DoC draft possible once standards are confirmed — manufacturer identity and signatory from the user only.

## K. Readiness status
**ENGINEERING GAPS IDENTIFIED** (workflow label). Next: fix PCB-002/003/001; add MPNs and approvals for F1/T1/C3; answer connectivity and intended use (61010 vs 62368); then pre-compliance.
