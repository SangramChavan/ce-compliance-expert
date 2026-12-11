# Radio equipment (RED 2014/53/EU) engineering guide

## 1. Is it radio equipment? [K]
Any product that intentionally emits and/or receives radio waves for communication or radiodetermination — including receive-only (GNSS, broadcast receivers) and products containing a module. NFC readers, RFID, BLE beacons, LoRa, Wi-Fi, cellular, UWB, wireless chargers that communicate, are radio equipment. Then RED covers safety (3(1)(a)), EMC (3(1)(b)), radio (3(2)) and any delegated requirements (3(3)), and **replaces** LVD/EMC for that product (LVD voltage limits do not apply under RED).

## 2. Pre-certified module ≠ compliant product
A module's RED certificate/test report/DoC is evidence, not the end product's conformity. The host manufacturer must:
- Follow the module's integration conditions (antenna type/gain, trace design, RF power settings, ground plane, keep-out, host firmware settings)
- Re-assess radio 3(2) where integration changes the module's performance (antenna, power table, firmware) — often partial re-tests (conducted/radiated spurious, receiver blocking)
- Test end-product EMC (EN 301 489-1 + relevant part) and safety (62368-1 or other) with the module operating
- Assess RF exposure for the final product (EN 62479 low-power exclusion, EN 62311, EN 50663 or body-worn standards)
- Assess cybersecurity (3(3)(d)(e)(f)) for the **final product** — the module's EN 18031 assessment does not cover the host's password policy, update mechanism or data handling
- Check the module's certificate and report scope covers the bands, versions and firmware you use (record module FW version)

## 3. Typical standard map
| Technology | 3(2) radio | 3(1)(b) EMC | Notes |
|---|---|---|---|
| Wi-Fi 2.4 GHz / BLE / Zigbee / Thread | EN 300 328 | EN 301 489-1 + -17 | Adaptivity, receiver blocking categories |
| Wi-Fi 5 GHz | EN 301 893 | -1 + -17 | DFS/TPC, indoor-only restrictions in some sub-bands |
| Wi-Fi 6 GHz | EN 303 687 [U] | -1 + -17 | check |
| NFC 13.56 MHz / LF RFID | EN 300 330 | -1 + -3 | H-field limits |
| Sub-GHz SRD (868 MHz LoRa) | EN 300 220-2 | -1 + -3 | Duty-cycle/LBT, Rec 70-03 sub-band rules |
| UWB | EN 302 065 series [U] | -1 + -33 [U] | |
| Cellular LTE/5G | EN 301 908-1/-13 etc. | -1 + -52 | Module certified; host antenna changes |
| GNSS receive-only | EN 303 413 | -1 + -19 [U] | |
Check every row against the current RED summary list (see `harmonised-standards.md`, list generated 7 Sep 2026).

## 4. RF layout review checks (heuristic)
- Antenna keep-out free of copper/components on all layers per module datasheet
- 50 Ω feed line geometry matches stackup (coplanar waveguide with ground; via fencing)
- Matching network footprint (pi) present near antenna for tuning
- Module ground pads stitched to solid ground
- Antenna not shadowed by metal enclosure, battery or display
- Crystal/clock and switching regulators away from the antenna and RF line
- Shield can footprint where the design requires one
`pcb_checks.py` reports RF module parts (by refdes/value patterns) and copper inside a user-defined keep-out polygon if given in the review config; otherwise "Requires inspection".

## 5. Labelling and information under RED [K]
Type/batch/serial; manufacturer name, trade name/mark, postal address; CE; instructions with frequency bands and max transmitted power; restrictions on putting into service (if any, with country list/pictogram); simplified DoC with URL or full DoC; for products with installation constraints, antenna information.

## 6. Cyber (Art. 3(3)(d)(e)(f))
Applies from 1 Aug 2025 under Delegated Regulation 2022/30 for internet-connected radio equipment, toys, wearables, childcare products [V]. Delegated Regulation 2022/30 is repealed by 2026/339 with effect from 11 Dec 2027, when the CRA's essential requirements start to apply [V]. See `cybersecurity.md`.
