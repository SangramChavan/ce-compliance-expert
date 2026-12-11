# Electrical safety review guide (LVD / RED 3(1)(a) / Machinery electrical)

**Rule: identify the applicable safety standard and edition before judging any distance, insulation or test.** The same 230 V design can need different creepage under EN IEC 62368-1, EN 61010-1, EN 60335-1 or EN 60204-1. The scripts never pick a distance themselves: they compare the layout against numbers the reviewer types into the review config, with the clause/table source.

## 1. Which standard family (heuristic selection — confirm against scope clauses)
| Product | Usual standard |
|---|---|
| ICT/AV, IoT gateway, PSU for ICT | EN IEC 62368-1 |
| Measurement/control/lab, industrial controller, PLC I/O, test instruments | EN 61010-1 (+ -2-x), or EN 61010-2-201 for control equipment (verify edition/OJ) |
| Household appliance | EN 60335-1 + Part 2 |
| Machine electrical equipment / control panel | EN 60204-1 |
| Standalone transformer/PSU | EN 61558 series |
| Luminaire | EN 60598 series |
| Battery packs | EN 62133-2 (cells), EN IEC 62619 (industrial), plus end-product standard |

## 2. Data to collect before any distance assessment
- Rated input voltage(s)/frequency, max working voltage on each barrier (incl. peak and recurring peaks from SMPS)
- Overvoltage category (OVC I–IV) of the mains connection; altitude limit (> 2000 m changes clearances)
- Pollution degree (PD1/2/3) of each area (inside sealed enclosure vs open)
- Material group (CTI) of PCB laminate and plastic parts — ask for datasheet
- Insulation type required per barrier: functional, basic, supplementary, double, reinforced
- Coatings/potting (affect PD and creepage method)
- Class I (earthed) or Class II construction; earth continuity path

## 3. Barriers to identify on the PCB
1. Mains L–N (functional; fuse placement)
2. Mains to earth (basic)
3. Primary to SELV/ES1 secondary (reinforced/double) — transformer, optocouplers, Y-caps, slots
4. Hazardous voltage to accessible metal/edge/mounting holes
5. Battery/high-energy circuits (fire: PS3 sources in 62368 terms)

`pcb_checks.py` with a review config reports, for each net group pair, the minimum copper-to-copper distance (clearance proxy on the same layer) and flags shortfalls against the reviewer's number. Creepage along the surface, through slots, across components (e.g. under optocouplers) and through-board paths need **manual inspection**; the script says so.

## 4. Typical safety-critical components (must be in BOM with certified MPN)
Fuses (and their rating/breaking capacity), X/Y capacitors (class X1/X2/Y1/Y2 with EN/IEC 60384-14 approval), varistors (with thermal protection where required), safety transformers, optocouplers/digital isolators (with VDE/UL insulation approvals), mains connectors, relays (reinforced coil-contact insulation when required), thermal cut-outs, PTCs, power cords, appliance inlets, enclosures (flammability class).
A substitute must have equal or better approvals — record "alternate allowed: yes/no" in the critical component list.

## 5. Tests usually required (names only; levels from the standard)
Electric strength (hipot), insulation resistance, leakage/touch current, protective earth continuity, temperature rise (normal and abnormal), single-fault conditions (component shorts/opens), stability/mechanical, ball pressure (thermoplastics supporting live parts), flammability, marking durability, instructions review. Production line: hipot and earth continuity on 100 % of units for many mains products (check the product standard's routine test annex).

## 6. Red flags (heuristic)
- Y-cap across a barrier without Y1 class where reinforced insulation is claimed
- Optocoupler footprint with creepage under the body smaller than the barrier needs and no slot
- Mounting hole connected to mains-side copper area or too close to it
- Fuse after the MOV (MOV failure becomes a fire risk)
- Heatsink bridging primary and secondary
- No fuse in a mains product, or fuse in neutral only
- SELV claimed on outputs while a ground loop via PE could make them hazardous
