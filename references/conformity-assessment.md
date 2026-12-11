# Conformity assessment, technical documentation, DoC and CE marking

Markers as in `eu-legislation.md` ([V] verified with date, [K] long-standing, re-check, [U] unverified).

## Modules (Decision 768/2008/EC) [K]

| Module | What | Notified body role | Typical use |
|---|---|---|---|
| A | Internal production control | none | EMC, LVD, RoHS, RED 3(1)(a)/(b), RED 3(2)/3(3) when OJ standards applied in full |
| A1/A2 | Internal control + supervised tests | tests/checks | some acts (e.g. PED) |
| B | EU-type examination | examines TD (and/or a specimen), issues EU-type examination certificate | RED when standards not applied in full; Machinery Annex I; EMC (optional) |
| C | Conformity to type (internal production control) | none (C1/C2 variants add checks) | follows B |
| D / E | Quality assurance of production / product | approves QA system | follows B |
| F | Product verification | verifies each product or samples | |
| G | Unit verification | per unit | one-off machinery/installations |
| H | Full quality assurance | approves QA system incl. design | RED alternative; Machinery Annex I |

Choose per act; one product can need Module A for EMC and B+C for RED 3(2).

## When is a notified body needed (electronics view)

- **EMC:** never mandatory; optional Module B for the manufacturer's choice [K].
- **LVD:** never (no NB route; "Notified Bodies" under LVD only issue reports on request under Art. 22 conformity disputes) [K].
- **RED:** Art. 3(2)/3(3) requirements when harmonised standards were not applied, applied only in part, or are cited with a restriction that affects the product (e.g. EN 18031 password-choice restriction) [K + V for EN 18031 restrictions].
- **Machinery:** Annex I Part A always; Part B unless full harmonised standards/common specs [K].
- **CRA (from 11 Dec 2027):** important class I without full harmonised standards; class II; critical [V].
- Always pick a notified body from NANDO for the right act **and module**. Never name one without checking.

## Technical documentation (TD / "technical file") — common core [K]

1. General description (functions, variants, intended use, foreseeable misuse, photos/drawings)
2. Conceptual design and manufacturing drawings, schematics, PCB layouts, BOM / list of critical components
3. Descriptions and explanations needed to understand the drawings and operation
4. Risk assessment (LVD, RED 3(1)(a), Machinery, GPSR) and EMC assessment (EMC)
5. List of harmonised standards applied (full/part) and other solutions used for essential requirements not covered
6. Design calculations, examinations, test reports (emission, immunity, safety, radio, RF exposure, cyber)
7. Critical component certificates/data (safety-certified parts, module certificates & integration conditions)
8. Material compliance evidence (RoHS per IEC 63000; REACH)
9. Instructions, safety information, labels/markings artwork
10. Production control description (end-of-line tests, e.g. hipot, earth continuity, RF output)
11. Copy of the EU DoC; NB certificates where applicable
12. Software/firmware version identification (and, for cyber, the security documentation)
Keep 10 years after the last unit is placed on the market. Must be available to market-surveillance authorities on reasoned request (language acceptable to them). See `templates/tcf-checklist.md` (25 items).

## EU Declaration of Conformity [K]

- One DoC for all applicable EU acts (or a dossier of DoCs).
- Content follows the annex model of each act (e.g. EMC Annex IV, LVD Annex IV, RED Annex VI): product identification (allowing traceability, may include photo for RED), manufacturer (and AR) name/address, statement of sole responsibility, object of the declaration, the acts, references to harmonised standards **with dates/editions** or other specifications, notified body name/number/action/certificate where applicable, (RED: description of accessories/software), place and date of issue, name/function and signature.
- Translated into language(s) required by the Member State where the product is made available. RED allows a simplified DoC in the instructions with the URL of the full one [K].
- **Only the manufacturer (or AR when mandated) signs.** Template: `templates/eu-doc-template.md` (always "DRAFT").

## CE marking rules (Reg. (EC) 765/2008 Art. 30, Decision 768/2008 Annex II) [K]

- Affixed by the manufacturer or AR only, after the conformity assessment procedure.
- Visible, legible, indelible; on the product or its data plate (or packaging/documents where not possible); minimum height 5 mm unless an act says otherwise; proportions per the graphic.
- Followed by the NB identification number where the NB is involved in the **production control** phase (e.g. Module D/E/H) — not for a Module B type examination alone [K].
- No marks that could be confused with CE; other marks allowed if they don't impair it.
- CE is not a quality or safety certification mark and is not "certified by the EU".

## Workflow status vs legal status

The skill's readiness statuses (see SKILL.md) are internal workflow states. Legal status is created only by the manufacturer drawing up the DoC after completing the procedure. Phrase outputs accordingly: "Evidence appears complete for the manufacturer to sign the DoC", never "the product is CE certified".
