# Known limitations (tell the user when relevant)

## Legal and standards knowledge
- Facts in `references/` were checked in December 2026 against the sources listed, with dates, in `regulatory-sources.md`. Law, OJ lists and Candidate Lists change; re-verify before relying on anything for a declaration.
- Several items are marked [U] (not verified) — notably the EMC and LVD OJ lists edition-by-edition, Machinery Regulation harmonised standards, ETSI EN 301 489-1 current listing, EN 303 645 status, and the content of RoHS Delegated Directives 2025/2363 and 2025/2364.
- One EUR-Lex page (Decision (EU) 2026/2003 full text) could not be read during the build; the RED standards status relies on the Commission summary list dated 7 Sep 2026.
- No standard text is reproduced. The skill cannot give clause-level limits, test levels or creepage tables from standards; it needs the user's copy or the lab report.
- Not legal advice. Borderline scope, customs classification, liability, contracts: refer to a qualified professional or notified body.

## Design-file analysis
- Only synthetic fixtures were tested; no real customer CAD file. Real files may contain features the parsers do not handle (arcs in IPC-2581 features, complex polygons with holes, blind/buried vias, rigid-flex, embedded components, Altium rooms/polygons).
- Altium, CADSTAR, Fabmaster, P-CAD imports are documented routes through KiCad 7 importers but untested.
- KiCad 7 pcbnew stack-up could not be read through the Python API in this environment; copper thickness defaults to 35 µm (stated in findings).
- Isolation check measures **same-layer copper-to-copper** distance. It does not compute true creepage along surfaces, slots, under components, through-board distance or distance through insulation. Those are always "Requires inspection".
- Hazardous nets are guessed from net names unless a review config lists them; the report says which.
- RF keep-out uses a radius heuristic, not the module datasheet drawing.
- Ground-plane coverage is area-based; it does not judge return-path continuity under specific nets.
- Gerber gives no component values; value-based checks fall back to refdes prefixes and say "cannot confirm".
- Track-net propagation for non-X2 Gerber + IPC-D-356 uses geometric contact (0.15 mm tolerance).
- No thermal simulation, SI/PI simulation, field solver, or antenna analysis. IPC-2221 current estimates are rough (IPC-2152 is the better method).
- STEP files: inventory only. PDF: text only; scanned PDFs need visual reading.

## Process
- The skill does not sign, submit, register or certify anything. EU DoC output is always a DRAFT for the manufacturer.
- Costs are heuristic bands, not quotes.
- Readiness statuses are workflow labels, not official grades.
