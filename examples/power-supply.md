# Worked example 2 — Open-frame AC-DC power supply (24 V, 60 W)

> **Illustrative example** — no design files; shows the shape of the answer. Standards/OJ status must be re-verified before use.

## Input
"We make a 60 W 24 V open-frame AC-DC PSU (universal input 90–264 V AC) for industrial panels, sold to OEMs in the EU. What applies?"

## Key points of the assessment
**A. Summary** — Component-type PSU sold B2B for building into equipment (Fact from user). Open-frame: enclosure provided by the end product (Assumption → confirm the marketing/instructions say "for building in").

**B. Legislation**
| Act | Decision | Reason |
|---|---|---|
| LVD | Applies | 90–264 V AC input is within 50–1000 V AC. Components intended for incorporation can still be in LVD scope when they are "electrical equipment" placed on the market — PSUs are generally treated as in scope [K — check LVD Guide] |
| EMC | Applies (apparatus or component with direct function to the end user? — **needs decision**) | Built-in PSUs sold to OEMs are usually assessed and CE-marked; document the decision using the EMC Guide's component criteria |
| RoHS | Applies | EEE |
| Ecodesign Reg. (EU) 2019/1782 (external power supplies) | **Does not apply** | It covers external power supplies in a separate housing for specific product types; open-frame internal PSU is excluded [K — verify scope] |
| WEEE / REACH | Apply | non-CE |

**C. Route** Module A for LVD/EMC/RoHS.

**D. Standards (verify)** EN IEC 62368-1 (ICT end use) or EN 61558-2-16 / EN 61010-1 depending on end use; EMC: EN 55032 or EN IEC 61000-6-3/-6-4 + -6-1/-6-2 per environment; EN IEC 61000-3-2 (60 W at 230 V is below the 75 W threshold where harmonic limits apply for most classes [K — confirm in the standard edition]).

**E. Design review focus** Reinforced insulation primary–secondary (transformer, optocoupler, Y-cap class Y1, slot under opto), fuse rating and breaking capacity, MOV with thermal protection, X-cap bleeder, creepage on open-frame (pollution degree assumption of end equipment), thermal derating curve, hold-up, inrush, output overload/short circuit.

**G. Tests** Hipot, leakage/touch current, abnormal/fault tests, temperature rise at worst input; conducted/radiated emission with resistive load; surge/EFT/dips.

**H. Cost (heuristic)** India ₹4 L–₹12 L; EU €10k–€30k; 6–10 weeks. A CB report helps OEM customers who use it in their own approvals.

**K. Status** INFORMATION REQUIRED — need intended end-use markets (ICT vs industrial vs household), installation instructions, schematic, transformer construction.
