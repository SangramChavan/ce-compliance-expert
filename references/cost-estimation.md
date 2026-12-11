# Cost and timeline estimation (INR and EUR)

**These are planning heuristics, not quotations and not a market survey.** They were not checked against current lab price lists in this build. Always: state assumptions, give ranges, convert at the day's EUR/INR rate (state the rate and date), and recommend written quotes from at least two accredited labs (ISO/IEC 17025 with the exact standards in scope).

## Drivers
- Number of standards and ports (each port type adds immunity tests)
- Product size/configuration (table-top vs floor-standing; number of operating modes; radio channels/bands)
- Lab type: in-house pre-compliance; Indian NABL lab (accreditation scope must include the EN/IEC standard; check whether the EU buyer accepts the report); EU lab; CB scheme (IECEE) report for safety
- Re-tests after failure (plan 1 re-test for a first product)
- Notified body fees (RED Module B, Machinery Annex I) — quoted per project
- Travel/shipping of samples, witness by staff, report fees, translation

## Indicative bands (heuristic; widen or narrow with evidence)
| Item | India (NABL lab), INR | EU lab, EUR | Typical duration (lab time) |
|---|---|---|---|
| EMC pre-compliance day (chamber rental, conducted + radiated scan) | 40k–1.5 L | 1.5k–3k | 1 day |
| EMC full test, simple non-radio product (emission + immunity, 2–3 ports) | 2 L–6 L | 5k–15k | 1–2 weeks incl. scheduling |
| Electrical safety (EN 62368-1 / 61010-1) report | 2 L–8 L | 6k–20k | 2–6 weeks |
| CB test report + certificate (if needed for global use) | add 1 L–4 L | add 2k–6k | |
| RED radio 3(2) for one 2.4 GHz technology (e.g. EN 300 328) | 2 L–6 L | 5k–15k | 1–3 weeks |
| RED EMC (EN 301 489-1/-17) | 1.5 L–4 L | 3k–10k | |
| RF exposure assessment (EN 62479/62311 low-power) | 25k–1 L | 0.5k–3k | days |
| RED cyber (EN 18031) assessment/report by a lab | 3 L–10 L+ | 8k–30k+ | 3–8 weeks (documentation heavy) |
| Notified body RED type examination | — | 3k–10k+ | 2–6 weeks |
| RoHS XRF screening per sample set | 5k–30k | 0.3k–1.5k | days |
| Machinery: risk assessment + TF consultancy (small conveyor) | 1 L–5 L | 5k–20k | 2–6 weeks |

(1 L = ₹1,00,000.) Bands overlap on purpose; a single figure would suggest precision that doesn't exist.

## Timeline template (typical first product)
1. Design review and fixes: 1–4 weeks
2. Pre-compliance and fixes: 2–6 weeks (often iterative)
3. Formal testing incl. lab scheduling: 3–8 weeks
4. Re-test after failure: +2–4 weeks
5. Documentation, DoC, labels, manuals: 1–3 weeks (in parallel)
6. Notified body (if needed): +2–8 weeks
Total for a simple product: about 2–4 months; radio + cyber + NB: 4–8 months (heuristic).

## How to present
Give a table with: activity, where (internal/Indian lab/EU lab/NB), INR range, EUR range, duration, assumptions, and what would change the estimate. Note explicitly that Indian lab reports must be accepted by whoever relies on them (the manufacturer for Module A, the notified body for Module B, the EU importer's due diligence).
