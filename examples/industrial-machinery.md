# Worked example 5 — Belt conveyor with PLC control panel

> **Illustrative example.** Machinery Regulation dates verified Dec 2026; standards status to be verified.

## Input
"3 m belt conveyor, 0.75 kW motor with VFD, our own PLC board in the control panel, e-stop buttons at both ends. Export to the Netherlands, first units ship March 2027."

## Assessment (condensed)
**B. Legislation**
- **Machinery Regulation (EU) 2023/1230 — applies** (shipping after 20 Jan 2027; Directive 2006/42/EC is repealed from that date) [V].
- **EMC Directive — applies** to the machine (and separately to the PLC board if sold on its own).
- **LVD — does not apply** to the machine (electrical risks covered by Machinery essential requirements); does apply to the PLC board if sold separately as electrical equipment.
- RoHS (large-scale fixed installations/industrial tools exclusions? a 3 m conveyor is normally not "large-scale" — needs decision and documentation), WEEE (same exclusions question), REACH.
- CRA from 11 Dec 2027 if the PLC has network connectivity [V date]; Machinery Reg. Annex III protection-against-corruption requirements apply from 20 Jan 2027 [K — verify wording].

**C. Route** Conveyor is not in Annex I (high-risk list) [K — verify] → internal production control (Module A). If the PLC board implements the e-stop safety function and is placed on the market separately, it may be a safety component — avoid by using a certified safety relay for e-stop.

**D. Standards (verify OJ under the Regulation — MD lists do not automatically carry over)** EN ISO 12100, EN ISO 13849-1/-2, EN 60204-1, EN ISO 13850, EN 619 (conveyors), EN ISO 14120, EN ISO 13857, EN IEC 61800-3 (VFD EMC) + -5-1, EN IEC 61000-6-2/-6-4.

**E. Engineering focus** Risk assessment (nips at drive/return drums, transfer points, unexpected start-up, pull-wire along the length vs buttons at ends), PLr for e-stop (typically c/d — determine by risk graph), category architecture with monitored safety relay, VFD STO use, panel per EN 60204-1 (main isolator lockable, PE bonding, wiring colours, IP54+ for the environment, short-circuit rating), EMC of VFD (shielded motor cable 360° bonding, line filter, C2/C3 category).

**I. Documentation** Risk assessment, safety function calculations (e.g. SISTEMA output), electrical drawings, instructions (Dutch on request where national rules require — verify), EU DoC under 2023/1230, CE on the machine nameplate.

**H. Cost (heuristic)** Risk assessment + TF consultancy ₹1 L–₹5 L / €5k–€20k; EMC test of panel + motor/VFD at a lab or on-site ₹2 L–₹6 L / €5k–€15k; 6–12 weeks.

**K. Status** INFORMATION REQUIRED — layout drawing, electrical schematic, VFD model and EMC category, safety relay choice, intended installation (fixed in a plant?).
