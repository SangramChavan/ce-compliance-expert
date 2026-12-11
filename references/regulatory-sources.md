# Regulatory sources and how to verify

Law and standard lists change. Before citing anything in a deliverable, check it at the source below and write the URL and the date you checked next to it. If a source can't be reached, say "not verified" rather than relying on memory.

## Source priority (highest first)

1. **EUR-Lex** (https://eur-lex.europa.eu) — the legal text. Use the *consolidated* version for the current text, and the OJ (original) publication for dates of entry into force/application. Check the "All versions" list: a newer consolidated date means an amendment you may not know about (e.g. the EMC Directive has a consolidated version of 30.05.2026 after Directive (EU) 2024/2749).
2. **Official Journal (OJ) references of harmonised standards** — published as Commission Implementing Decisions per act. Only these give presumption of conformity.
3. **European Commission sector pages** (https://single-market-economy.ec.europa.eu/…, https://environment.ec.europa.eu/…, https://digital-strategy.ec.europa.eu/…) — guides, FAQs, harmonised-standards summary lists (XLS/PDF; note the "generated on" date in the file).
4. **CEN-CENELEC** (https://www.cencenelec.eu, https://standards.cencenelec.eu) and **ETSI** (https://www.etsi.org/standards-search) — current editions, amendments, dates of withdrawal (DOW). Publication by CENELEC/ETSI ≠ OJ citation.
5. **IEC** (https://webstore.iec.ch) and **ISO** (https://www.iso.org) — international base editions.
6. **NANDO** (https://webgate.ec.europa.eu/single-market-compliance-space/notified-bodies) — notified bodies, their numbers, acts and modules. Never name a notified body without checking it here.
7. **ECHA** (https://echa.europa.eu) — REACH Candidate List (SVHC), Annex XIV/XVII, SCIP; RoHS exemption tables.
8. Secondary sources (test labs, consultancies, national bodies such as BOE copies of OJ texts) — useful for finding things; confirm at 1–6 before relying on them. Label anything still resting on a secondary source.

## Verification recipe for a standard

1. Identify the act (EMC, LVD, RED Art. 3(1)(a)/(b)/3(2)/3(3)(x), Machinery, RoHS…).
2. Open the Commission harmonised-standards page for that act; find the base Implementing Decision and **all** amending decisions; open the latest summary list.
3. Find the exact reference: edition year, amendments (A1, A11…), corrigenda.
4. Read the "restrictions" / "notes" column — presumption may be limited (e.g. EN 18031 series, EN IEC 62368-1:2020+A11 limited to certain clauses under RED).
5. Check the date of cessation of presumption for the superseded edition.
6. Record: reference, act, decision number, OJ date, restrictions, URL, date checked.

## Verification log of this skill's reference files (build of 2026-12)

| Item | Source | Checked |
|---|---|---|
| Machinery Reg. (EU) 2023/1230 applies 20 Jan 2027; consolidated with 2024/2748 and 2026/1744 | Commission machinery page; EUR-Lex consolidated 02023R1230-20260727 | 2026-12-08 |
| RED cybersecurity: Del. Reg. 2022/30 applied 1 Aug 2025; repealed by Del. Reg. (EU) 2026/339 with effect 11 Dec 2027 | Commission RED page | 2026-11-27 (stored copy) |
| RED harmonised standards decisions up to (EU) 2026/2003 (4 Sep 2026); summary list generated 7 Sep 2026 | Commission RED standards page + summary list | 2026-12 |
| EN 18031-1/-2/-3:2024 OJ citation with restrictions (Decision (EU) 2025/138) | BOE copy of OJ L 2025/138 | 2026-12 |
| CRA (EU) 2024/2847 dates | Commission CRA summary | 2026-12-06 |
| EMC harmonised standards decisions up to 2022/910; summary list generated 19.9.2022 | Commission EMC standards page | 2026-12-07 (stored copy) |
| EMC Directive consolidated 30.05.2026 (amended by Directive (EU) 2024/2749, emergency procedures) | EUR-Lex ELI page | 2026-12-10 |
| EMC Guide: file name indicates Rev. 8, April 2025 (inferred from file name) | Commission EMC page | 2026-11-13 (stored copy) |
| LVD harmonised standards: Decision (EU) 2023/2723 + amendments 2024/1198, 2024/2764, 2025/1457, 2025/1488 (+2025/1464) | Commission LVD standards page / EUR-Lex | 2026-12 |
| Batteries Reg. (EU) 2023/1542 key dates; amended by 2025/1561, 2026/1738 | EUR-Lex summary + consolidated list | 2026-12 |
| GPSR (EU) 2023/988 applies 13 Dec 2024 | EUR-Lex summary (updated 25.9.2026) | 2026-12 |
| Toy Safety Reg. (EU) 2025/2509 | EUR-Lex | 2026-12 |
| PPWR (EU) 2025/40 applies 12 Aug 2026 | Commission environment news | 2026-12 |
| RoHS exemption Delegated Directives 2025/2363, 2025/2364 (exist; content not read) | EUR-Lex search result | 2026-12-10 |

Not verified in this build (check before use): the content of RED Decision (EU) 2026/2003; the exact changes made to the Machinery Regulation by 2026/1744; the 2026 LVD standards amendment implied by a 2026-04-30 consolidated version; the CPR (EU) 2024/3110 application dates; Batteries Regulation due-diligence postponement date (secondary sources say 18 Aug 2027).
