# Worked example 4 — Handheld battery-powered NFC reader with USB-C charging

> **Illustrative example** (relevant to an NFC/IoT maker). Verify all dates before use.

## Input
"Handheld NFC reader, 1S Li-ion 2000 mAh built in, USB-C charging 5 V 1 A, BLE to a phone. For shops and event check-in in the EU."

## Assessment (condensed)
**B. Legislation**
| Act | Applies | Note |
|---|---|---|
| RED | Yes | NFC 13.56 MHz reader + BLE are intentional radio |
| RED 3(3) (Del. Reg. 2022/30) | Check | BLE to phone only, no direct internet: "internet-connected" test — can it communicate over the internet directly or via the phone? Document the decision; personal data (attendee IDs) may bring 3(3)(e) anyway |
| Common charger (Dir. 2022/2380) | Probably no | Handheld reader isn't a listed category [V list] — keep USB-C anyway |
| Batteries Reg. 2023/1542 | Yes | portable battery in a product: labelling, EPR producer registration per Member State, removability/replaceability from 18 Feb 2027 (Art. 11, exceptions — verify) |
| RoHS, WEEE, REACH, PPWR | Yes | |
| GPSR | Only if consumers can buy it | professional use mostly |

**D. Standards (verify)** EN 300 330 (NFC), EN 300 328 (BLE), EN 301 489-1 + -3 + -17, EN IEC 62368-1 (incl. battery/PS clauses), EN 62133-2 for the cell (from cell supplier), EN 62479/EN 62311 (RF exposure), EN 18031-x if applicable.

**E. Design review focus** Charger IC settings vs cell datasheet (4.20 V, 0.5C, 0–45 °C charge window), NTC on cell, protection IC + MOSFETs, fuse/PTC, USB-C CC resistors (5.1 kΩ sink), VBUS TVS and ESD on CC/D±, NFC antenna matching and H-field limits, BLE antenna keep-out near the battery, ground plane under NFC antenna (detuning), enclosure venting/flammability near cell.

**G. Tests** Radio: EN 300 330 H-field and spurious; EN 300 328. EMC with charging and NFC active. Safety: 62368-1 with abnormal charging tests. UN 38.3 for transport (logistics, not CE).

**H. Cost (heuristic)** India ₹7 L–₹20 L; EU €18k–€50k; 3–5 months.

**K. Status** INFORMATION REQUIRED — battery pack datasheet + EN 62133-2 report, schematic of charger/protection, NFC antenna design, data flows.
