# Workflow: product classification

Goal: decide which EU acts apply, which don't and why, and who the economic operators are. Output feeds section B of the assessment.

## Step 1 — Collect facts (ask only what you can't find in the files)
Function; intended use/user; supply voltage(s) and type; radio functions (incl. NFC/RFID, GNSS receive-only); software/connectivity; moving parts/drive system; batteries; where used (home, industry, vehicle, medical, explosive atmosphere, outdoors); whether it is a component or a finished product; who places it on the EU market.

## Step 2 — Decision tree (each "yes" opens an act; check exclusions)
1. **Intentional radio transmit/receive?** → RED (instead of LVD/EMC for the product). Internet-connected → RED 3(3)(d) now (Del. Reg. 2022/30), CRA from 11 Dec 2027.
2. **No radio; electrical/electronic; can generate or be affected by EM disturbance?** → EMC Directive (apparatus or fixed installation). Exclusions: equipment covered by specific EU EMC provisions (vehicles type-approval, aviation, marine…), inherently benign equipment, kits for professionals/test equipment for R&D, amateur radio kits [K].
3. **Rated 50–1000 V AC or 75–1500 V DC (no radio)?** → LVD. Below those (SELV battery/USB products): no LVD, but GPSR for consumer safety and EMC still apply.
4. **Machinery definition met (drive + moving part, specific application)?** → Machinery Directive (before 20 Jan 2027) / Regulation 2023/1230 (from 20 Jan 2027). LVD then does not apply; EMC still does. Safety components (e.g. safety relay, light curtain) are machinery products themselves.
5. **EEE (depends on electric currents/EM fields, ≤1000 V AC/1500 V DC)?** → RoHS (check Art. 2(4) exclusions), WEEE (EPR), REACH (articles).
6. **Contains or is a battery?** → Batteries Reg. 2023/1542 (non-CE parts + staged CE parts).
7. **Consumer product?** → GPSR 2023/988 for aspects not covered by harmonisation law; Toys Directive/Regulation if designed for children < 14.
8. **Product with digital elements?** → CRA from 11 Dec 2027 (reporting from 11 Sep 2026).
9. **Energy-related product with an ecodesign measure or energy label?** → check measure list.
10. **Special sectors:** medical purpose (MDR/IVDR — not this skill's depth; refer), ATEX (explosive atmospheres), PPE, PED (pressure), MID (legal metrology meters), CPR (construction products), outdoor noise (2000/14/EC).
11. **Vehicle-mounted aftermarket electronics (e.g. NFC/RFID vehicle tag, OBD devices, dash units):** vehicle EMC is under type-approval (UNECE R10 / Reg. (EU) 2018/858 family); aftermarket ESAs need R10 approval when related to immunity-related functions or connected to vehicle power, otherwise CE may be accepted. RED still applies to radio parts. A passive NFC tag with no power source is not radio equipment (it doesn't transmit on its own) [K — confirm per design]; the reader side is. Treat this as a "needs decision" item and say why.

## Step 3 — Economic operators
Manufacturer (the one whose name is on the product), EU importer, authorised representative, distributor, fulfilment service provider. For an Indian manufacturer: an EU-established responsible economic operator under Reg. (EU) 2019/1020 Art. 4 is required for products under most CE acts (importer, AR or fulfilment provider), and their name/contact must appear on the product, packaging, parcel or accompanying document.

## Step 4 — Write section B
For every act: Applies / Does not apply / Needs decision + reason + source URL + date checked. Include non-CE obligations separately so the user doesn't confuse them with CE marking.
