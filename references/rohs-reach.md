# RoHS and REACH material compliance

## RoHS — Directive 2011/65/EU as amended (incl. (EU) 2015/863) [K; recent delegated directives 2025/2363 and 2025/2364 exist — content not read, verify]
- **CE-marking act.** Restricted substances (max concentration by weight in homogeneous material): Pb 0.1 %, Hg 0.1 %, Cd 0.01 %, Cr(VI) 0.1 %, PBB 0.1 %, PBDE 0.1 %, DEHP 0.1 %, BBP 0.1 %, DBP 0.1 %, DIBP 0.1 % [K — these ten are long-standing; re-check Annex II for changes].
- Exemptions: Annex III (all EEE) and Annex IV (medical devices, monitoring & control instruments). Exemptions expire or get renewed with different scopes — **always check the exemption number, its scope wording and expiry date for the product category** on EUR-Lex consolidated text before relying on it. Common in electronics: high-Pb solder (7(a)), Pb in glass/ceramic of electronic components (7(c)-I), Pb in steel/aluminium/copper alloys (6(a)/(b)/(c)).
- Technical documentation per EN IEC 63000: risk-based supplier evidence (declarations, material declarations IPC-1752A / IEC 62474, test reports by IEC 62321), plus a process to keep it current.
- Out of scope examples [K]: large-scale stationary industrial tools, large-scale fixed installations, means of transport (except non-type-approved two-wheel electric vehicles), military, space, PV panels for defined installations — check Art. 2(4).
- Category 11 ("other EEE") has been in scope since 22 Jul 2019.

## REACH — Regulation (EC) 1907/2006 [K]
- **Not CE marking**, but mandatory.
- Art. 33: SVHC on the Candidate List > 0.1 % w/w **in an article** → inform recipients (and consumers on request within 45 days). Candidate List updates twice a year — always check the current ECHA list and date.
- SCIP database notification (Waste Framework Directive) for articles with SVHC > 0.1 % placed on the EU market.
- Annex XVII restrictions (e.g. lead in consumer articles, PAHs in rubber/plastic parts, nickel release for skin contact, DMF, PFAS-related restrictions coming) — check per material.
- Annex XIV authorisation list: relevant to EU-based users of substances, rarely to article importers directly.

## Component-level statuses used by this skill (from the build prompt)
| Status | Meaning |
|---|---|
| Evidence available | Supplier declaration/MDS/test report on file, current revision, covers the MPN and the restriction list in force |
| Supplier declaration required | No evidence yet (default for every BOM line) |
| Additional testing required | Risk-based decision: unknown supplier, high-risk material (PVC cables, brass, solder, pigments, rubber) |
| Exemption requires verification | Supplier claims an exemption — check number, scope and expiry |
| Non-compliance identified | Evidence shows a restricted substance above limit with no valid exemption |
| Not applicable | Item not part of the EEE placed on the market (e.g. production jig) |

`scripts/bom_check.py --evidence evidence.csv` writes this register; it never upgrades a line to "Evidence available" without a document reference.

## Typical high-risk parts (heuristic)
Cables and wire insulation (DEHP/phthalates in PVC), brass connectors/screws (Pb — exemption 6(c)), thick-film resistors/ceramic caps (Pb in glass — 7(c)-I), solder and solder paste, rubber/feet/gaskets (PAHs, phthalates), coloured plastics/pigments (Cd, Cr(VI)), plated fasteners (Cr(VI) passivation), old-stock components from brokers.
