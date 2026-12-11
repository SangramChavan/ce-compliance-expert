# Machinery: Directive 2006/42/EC → Regulation (EU) 2023/1230

## Dates [V, checked Dec 2026]
- Regulation (EU) 2023/1230 applies from **20 Jan 2027**; Directive 2006/42/EC repealed from that date. Amended by Reg. 2024/2748 and 2026/1744 (read the consolidated text before quoting articles).
- Products placed on the market before 20 Jan 2027 under the Directive stay lawful; products placed from that date must meet the Regulation. Notified body certificates under the Directive: check transitional provisions.

## Is it machinery? [K]
Assembly of linked parts, at least one moving, fitted with a drive system other than direct human/animal effort, joined for a specific application. Includes partly completed machinery (declaration of incorporation + assembly instructions), interchangeable equipment, safety components, lifting accessories, chains/ropes/webbing, removable mechanical transmission devices. Regulation 2023/1230 adds explicit treatment of software providing safety functions placed on the market separately, and of AI-related safety components (in Annex I).

**Conveyor PLC example:** a conveyor with its control panel is machinery. A standalone PLC/controller sold for integration is **not** machinery itself — it is EMC/LVD (and later CRA) — unless sold as a safety component (e.g. a safety PLC/safety relay performing a safety function), which is machinery in its own right.

## Interfaces with other acts
- LVD does not apply to machinery for electrical risks — the Machinery Regulation essential requirements cover them (EN 60204-1). EMC still applies. RED applies to radio parts. CRA applies from 11 Dec 2027 to products with digital elements (machinery cybersecurity requirements in Annex III of 2023/1230 interact — verify).

## Conformity assessment (Regulation 2023/1230) [K — verify article references]
- Annex I Part A (high-risk, e.g. certain software ensuring safety functions, AI-enabled safety components): third party (NB) mandatory.
- Annex I Part B: NB unless harmonised standards/common specifications applied in full.
- All other machinery: internal production control (Module A).

## Engineering deliverables for a machine
1. Risk assessment per EN ISO 12100 (hazard identification across life-cycle: transport, installation, operation, cleaning, maintenance, decommissioning) — template `templates/risk-assessment.md`
2. Safety functions list with required PLr (EN ISO 13849-1) or SIL (EN IEC 62061), design and validation (13849-2)
3. Electrical equipment per EN 60204-1: main disconnect, protective bonding, e-stop category 0/1, control circuits, IP rating, wiring colours, documentation
4. Guarding and interlocks (EN ISO 14120, 14119), safety distances (EN ISO 13857)
5. Type-C standard where it exists (e.g. EN 619 for conveyors)
6. Instructions (Regulation allows digital format with paper on request [K — verify conditions])
7. Technical documentation, EU DoC (or Declaration of Incorporation for partly completed machinery), CE marking on the machine

## Conveyor-specific hazard prompts (heuristic)
In-running nips at drums/rollers, shear points at transfers, entanglement, falling loads, unexpected start-up after power return, e-stop pull-wire coverage along length, accessibility of drives during maintenance (lockout), noise, stored energy (pneumatics), multi-zone start warnings.
