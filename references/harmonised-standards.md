# Harmonised standards database (electronics, radio, machinery)

**Read first.** This file says which standards are *usually relevant* and what each covers. It is **not** an OJ list. Each row gives the OJ status known at this build (with date and source) or "verify". Before citing a standard in a report or DoC, run the verification recipe in `regulatory-sources.md` and record the decision number, edition, restrictions and date checked. Never quote clause text or limits from memory: standards are copyrighted and editions change limits; ask the user for the edition they hold or refer to the accredited lab's report.

Fields per entry (10): **1** Reference · **2** Title/scope (short) · **3** Act(s) · **4** OJ status (date checked) · **5** Restrictions/notes · **6** Product applicability · **7** Key tests/requirements areas · **8** Superseded/next edition · **9** Typical test location (internal/pre-compliance/accredited) · **10** Verification action.

Status codes: **OJ-listed** (seen in the Commission list/decision, with date) · **OJ-listed w/ restrictions** · **Not cited** (state-of-the-art only; no presumption) · **Verify** (not checked in this build).

## EMC (Directive 2014/30/EU; RED Art. 3(1)(b) uses ETSI EN 301 489 series)

| 1 Ref | 2 Scope | 3 Act | 4 OJ status | 5 Notes | 6 Applicability | 7 Areas | 8 Edition notes | 9 Where | 10 Action |
|---|---|---|---|---|---|---|---|---|---|
| EN IEC 61000-6-1 | Generic immunity, residential/commercial/light-industrial | EMC | Verify (2019 edition cited by 2019/1326 family per older lists) | Use only when no product/product-family standard applies | Generic electronics in residential/light industry | ESD, RF field, EFT, surge, conducted RF, dips | Check for newer edition | Pre-compliance in-house possible for ESD/EFT; accredited for report | Check EMC summary list |
| EN IEC 61000-6-2 | Generic immunity, industrial | EMC | Verify (2019 edition) | Higher levels than -6-1 | Industrial controllers, PLC-type products | as above, industrial levels, power-frequency H-field | | | |
| EN IEC 61000-6-3 | Generic emission, residential | EMC | Verify; **EN IEC 61000-6-3:2026 published 28 May 2026, OJ status unknown** | | Residential-class products | Conducted/radiated emission, (harmonics/flicker via -3-2/-3-3) | 2021 edition widely used; 2026 edition new | Pre-scan in-house; accredited for report | Check |
| EN IEC 61000-6-4 | Generic emission, industrial | EMC | Verify (2019) | Class A environment only; user warning | Industrial-only equipment | Conducted/radiated emission | | | |
| EN IEC 61000-3-2 | Harmonic current, ≤16 A/phase | EMC | Verify | Equipment classes A–D | Mains-powered products | Harmonics | | Accredited | |
| EN 61000-3-3 | Voltage fluctuations/flicker, ≤16 A | EMC | Verify | | Mains products with varying load | Flicker | | | |
| EN 55032 | Multimedia equipment emission (CISPR 32) | EMC; also referenced in RED context | Verify | Class A/B | IT/AV/multimedia incl. many IoT gateways | Conducted, radiated, telecom port | | | |
| EN 55035 | Multimedia equipment immunity (CISPR 35) | EMC; RED summary list shows EN 55035:2017 listed | OJ-listed under RED summary (generated 7 Sep 2026) [V]; EMC list verify | | Multimedia/IT equipment | Immunity suite | | | |
| EN 55011 | ISM equipment emission (CISPR 11) | EMC | Verify | Group 1/2, Class A/B | Industrial, scientific, medical RF-using; also often for industrial drives/controls | | | | |
| EN 55014-1 / -2 | Household appliances, tools emission/immunity | EMC | Verify | | Appliances, power tools | | | | |
| EN IEC 61326-1 | Measurement, control, lab equipment EMC | EMC | Verify | Product family standard (preferred over generic for M/C/L equipment) | Instruments, process control | Emission + immunity tables by environment | | | |
| EN IEC 61000-4-2/-3/-4/-5/-6/-8/-11 | Basic immunity test methods (ESD, radiated RF, EFT, surge, conducted RF, magnetic field, dips) | Referenced by product/generic standards | Basic standards — not usually cited themselves | Levels come from the product/generic standard, not from -4-x | All | Methods | | In-house ESD/EFT gun possible | Use edition referenced by the product standard |
| EN IEC 61800-3 | Adjustable speed drives EMC | EMC | Verify | Categories C1–C4 | VFDs, servo drives | | | | |
| ETSI EN 301 489-1 | Radio equipment EMC common requirements | RED 3(1)(b) | **Not confirmed** in 7 Sep 2026 summary list read [U] | Used with part -3, -17, -52 etc. | All radio products | Emission/immunity of radio products | V2.2.3 common; check | Accredited | Check RED list |
| ETSI EN 301 489-17 | Broadband data (Wi-Fi, BLE in 2.4/5 GHz) | RED 3(1)(b) | OJ-listed V3.3.1 (summary list 7 Sep 2026) [V] | | Wi-Fi/BLE | | | | |
| ETSI EN 301 489-3 | SRD 9 kHz–246 GHz | RED 3(1)(b) | OJ-listed V2.3.2 [V] | | NFC/RFID, sub-GHz SRD | | | | |
| ETSI EN 301 489-52 | Cellular UE | RED 3(1)(b) | OJ-listed V1.3.1 [V] | | LTE/5G modules | | | | |

## Electrical safety (LVD; RED Art. 3(1)(a))

| 1 Ref | 2 Scope | 3 Act | 4 OJ status | 5 Notes | 6 Applicability | 7 Areas | 8 Edition | 9 Where | 10 Action |
|---|---|---|---|---|---|---|---|---|---|
| EN IEC 62368-1 | AV, ICT and communication technology equipment safety (hazard-based) | LVD, RED 3(1)(a) | 2020+A11:2020 cited under LVD; 2023/2024 editions reported unlikely to be cited (SIQ, Dec 2025, secondary) | Under RED check restrictions in the RED list | ICT/AV, many IoT devices, PSUs for ICT | Energy sources ES/PS/MS/TS/RS, safeguards, insulation, fault tests | Verify current | Accredited (CB scheme report common) | Check LVD + RED lists |
| EN 61010-1 | Measurement, control, lab equipment safety | LVD | Verify (2010+A1:2019 family) | | Instruments, controllers, test equipment | Shock, fire, mechanical; clearances/creepage tables by OVC/PD | | | |
| EN 60335-1 (+ Part 2-x) | Household and similar appliances | LVD | Verify; LVD decisions include EN 60335-2-x updates (e.g. 2025/1464 for 2-14) | Part 2 needed | Appliances | | | | |
| EN 60204-1 | Electrical equipment of machines | Machinery | Verify | | Machines, conveyor control panels | Protective bonding, emergency stop, control circuits, wiring | | | |
| EN 60529 | IP codes | Referenced by product standards | Not cited alone for presumption [K] | | Enclosures | Ingress | | | |
| EN IEC 60664-1 | Insulation coordination LV | Basic/group safety standard | Usually not cited for presumption; used via product standards [K] | Source of creepage/clearance method | All mains/high-voltage designs | OVC, PD, material group | | | Use the end-product standard's tables first |
| EN 61558-1/-2-x | Transformers, power supply units | LVD | Verify | | Safety isolating transformers, PSUs not under 62368 | | | | |
| EN 62133-2 | Li-ion cells/batteries safety (portable) | LVD/RED context; Batteries Reg. | Verify | | Battery products | | | | |
| EN 62311 / EN 62479 / EN 50663 / EN 50566 | RF exposure assessment | RED 3(1)(a) | EN 50566:2017/A1:2023+A2:2025 listed [V]; others not confirmed [U] | | Radio products; body-worn | SAR/MPE or low-power exclusion | | | |

## Radio (RED Art. 3(2))

| 1 Ref | 2 Scope | 4 OJ status [V summary list 7 Sep 2026] | 5 Notes |
|---|---|---|---|
| ETSI EN 300 328 V2.2.2 | 2.4 GHz wideband (Wi-Fi 2.4, BLE, Zigbee, proprietary) | OJ-listed; V2.1.1 ended 06.08.2021 | Receiver blocking, adaptivity, power, OOB |
| ETSI EN 301 893 V2.2.1 | 5 GHz RLAN | OJ-listed; V2.1.1 presumption ends 15.05.2028 | DFS, TPC |
| ETSI EN 300 330 V2.1.1 | SRD 9 kHz–25 MHz, inductive loops (NFC 13.56 MHz, LF RFID) | OJ-listed | NFC readers/tags with active readers |
| ETSI EN 300 220-2 V3.3.1 | SRD 25–1000 MHz non-specific (LoRa 868, sub-GHz) | OJ-listed; V3.1.1 ends 11.06.2027 | Duty cycle/LBT |
| ETSI EN 301 908-1 V15.2.1 (+ parts) | IMT cellular | OJ-listed | Module vs host |
| ETSI EN 301 511 V12.5.1 | GSM | OJ-listed | |
| ETSI EN 303 413 V1.2.1 | GNSS receivers | OJ-listed | |
| ETSI EN 303 417 | Wireless power transfer | not confirmed [U] | |

## Cybersecurity (RED Art. 3(3)(d)(e)(f))

| Ref | Scope | OJ status | Restrictions |
|---|---|---|---|
| EN 18031-1:2024 | Internet-connected radio equipment (network protection) | OJ-listed by Decision (EU) 2025/138 (OJ 30.01.2025) [V] | No presumption for rationale/guidance sections; no presumption if the user may choose not to set/use a password (clauses 6.2.5.1/6.2.5.2) |
| EN 18031-2:2024 | Personal data / privacy | as above | Also no presumption if parental/guardian access control not ensured for categories in 6.1.3–6.1.6 |
| EN 18031-3:2024 | Financial (monetary value transfer) | as above | Clause 6.3.2.4 criteria: no presumption |
| ETSI EN 303 645 | Consumer IoT cyber baseline | **Not confirmed as OJ-cited under RED** [U] | Useful state-of-the-art; not a substitute for EN 18031 |

A restriction that hits the product means Module A is not available for that requirement → notified body.

## Machinery (Directive 2006/42/EC; Regulation (EU) 2023/1230)

| Ref | Type | Scope | OJ status | Notes |
|---|---|---|---|---|
| EN ISO 12100 | A-type | Risk assessment and risk reduction | Verify (cited under MD; MR citations to be built) | Basis of every machinery risk assessment |
| EN ISO 13849-1 / -2 | B-type | Safety-related parts of control systems (PL a–e), validation | Verify (2023 edition) | Conveyor e-stop, guard interlocks |
| EN IEC 62061 | B-type | Functional safety of control systems (SIL) | Verify | Alternative to 13849 |
| EN 60204-1 | B-type | Electrical equipment of machines | Verify | Control panels, bonding |
| EN ISO 13850 | B-type | Emergency stop function | Verify | |
| EN ISO 14119 / 14120 | B-type | Interlocks / guards | Verify | |
| EN 619 | C-type | Continuous handling equipment for unit loads (conveyors) | Verify | Check edition and MR status |
| EN IEC 61800-5-1 / -5-2 | Product | Drives safety / functional safety | Verify | |

**Transition note:** standards harmonised under the Machinery Directive do not automatically carry over to Regulation 2023/1230; check the Commission's MR standards list before claiming presumption for products placed from 20 Jan 2027 [V for dates; standards list U].

## RoHS

| Ref | Scope | OJ status |
|---|---|---|
| EN IEC 63000:2018 | Technical documentation for RoHS assessment | Harmonised under RoHS [K — verify] |
| IEC 62321 series | Test methods for restricted substances | Test methods (not for presumption) |
