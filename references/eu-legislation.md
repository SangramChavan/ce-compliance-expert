# EU legislation knowledge base

Markers: **[V yyyy-mm-dd]** = checked at an official source on that date (see `regulatory-sources.md`); **[K]** = long-standing provision from the act's text, not re-checked in this build — confirm on EUR-Lex before quoting in a deliverable; **[U]** = not verified.

## Contents
1. How the acts fit together (CE vs non-CE obligations)
2. Economic operators (common to NLF acts)
3. EMC Directive 2014/30/EU
4. Low Voltage Directive 2014/35/EU
5. Radio Equipment Directive 2014/53/EU (+ cybersecurity)
6. RoHS Directive 2011/65/EU
7. Machinery Directive 2006/42/EC → Machinery Regulation (EU) 2023/1230
8. General Product Safety Regulation (EU) 2023/988
9. Cyber Resilience Act (EU) 2024/2847
10. Other CE acts in brief (ATEX, MDR, PPE, PED, MID, Toys, CPR)
11. Non-CE obligations (REACH, WEEE, Batteries, packaging, ecodesign, common charger)
12. Out of scope of CE: vehicle aftermarket electronics
13. Emergency procedures amendment (Directive (EU) 2024/2749)

---

## 1. How the acts fit together

- **CE-marking acts** (New Legislative Framework, NLF): EMC, LVD, RED, RoHS, Machinery, ATEX, PED, PPE, Toys, MDR/IVDR, MID/NAWI, outdoor noise (marking), CRA (from 2027), and others. One CE mark and **one** EU Declaration of Conformity covering all applicable CE acts.
- **Exclusivity rules matter:** RED covers the EMC and safety objectives of radio equipment (Art. 3(1)(a)/(b)), so radio equipment is **not** additionally assessed under EMC/LVD — but the RED essential requirements reference the LVD/EMC objectives and the LVD voltage limits do not apply under RED (no lower voltage limit) [K]. Machinery covers electrical hazards of machinery; LVD then does not apply to the electrical safety of machinery, but EMC still does [K].
- **Non-CE obligations** that still gate market access: REACH, WEEE, Batteries Regulation, packaging (PPWR), GPSR (residual, and its own operator duties), ecodesign/energy labelling, common charger (via RED). They carry their own marks/labels (crossed-out wheelie bin, battery labels) and documentation.
- **Harmonised standards** give presumption of conformity only for the essential requirements they cover and only when OJ-cited.

## 2. Economic operators (NLF, Decision 768/2008/EC model) [K]

- **Manufacturer**: designs/manufactures or has designed/manufactured and markets under own name or trademark. Duties: meet essential requirements, draw up technical documentation, carry out conformity assessment, draw up DoC, affix CE, keep TD + DoC 10 years, series-production conformity, product identification (type/batch/serial), name + postal address + contact on product (or packaging/document where size doesn't allow), instructions and safety information in a language easily understood in the Member State, corrective action and cooperation with authorities.
- **Authorised representative** (AR): mandated in writing by the manufacturer; can hold TD/DoC for authorities and cooperate; cannot do the design/conformity assessment duties.
- **Importer**: places a third-country product on the EU market. Must check that conformity assessment was done, TD exists, CE + documents present, manufacturer identification present; add own name/address; ensure storage/transport conditions; keep DoC 10 years; act on non-conformity.
- **Distributor**: due care, checks CE/documents/identification, acts on non-conformity.
- **Fulfilment service providers / online marketplaces**: Market Surveillance Regulation (EU) 2019/1020 Art. 4 requires an EU-established economic operator for products under many CE acts (EMC, LVD, RED, RoHS, Machinery, Toys, ATEX, PPE, PED…), whose details must be on the product/packaging/parcel/document [K]. GPSR adds a "responsible person" requirement for all consumer products [V 2026-12].
- **Indian manufacturers (e.g. Pune EMS/OEM)**: you cannot place directly on the EU market without an EU importer or, for direct online sales to EU consumers, an EU-established responsible economic operator (AR, fulfilment service provider). Plan this early.

## 3. EMC Directive 2014/30/EU

- **Status:** applies since 20 April 2016 (repealed 2004/108/EC) [V 2026-11-13 stored copy of Commission page]. Consolidated version 30.05.2026: amended by Reg. 2018/1139 (aviation exclusion reference) and Directive (EU) 2024/2749 (emergency procedures, Chapter 5a Arts 40a–40c) [V 2026-12-10].
- **Scope:** apparatus and fixed installations that can generate electromagnetic disturbance or whose performance can be affected by it [K].
- **Exclusions (Art. 2)** [K]: equipment covered by RED; aeronautical products under the aviation regulation; radio equipment used by amateurs not commercially available; marine equipment (MED); vehicle EMC under specific type-approval legislation; equipment inherently benign; custom-built evaluation kits for professionals at R&D facilities. Also not where Union legislation lays down more specific EMC requirements.
- **Essential requirements (Annex I)** [K]: emissions not exceeding levels allowing radio/telecom and other equipment to operate as intended; immunity adequate for intended use; for fixed installations good engineering practice.
- **Conformity assessment** [K]: Module A internal production control (Annex II), **or** at manufacturer's choice EU-type examination (Module B, by notified body, technical documentation assessment) + Module C (Annex III). EMC assessment can be done with harmonised standards; without them (or partially) the manufacturer must document an EMC assessment against the essential requirements.
- **Technical documentation (Annex II/III)** [K]: general description, design and manufacturing drawings/schemes, explanations, list of harmonised standards applied (or solutions used), EMC assessment, test reports.
- **Marking** [K]: CE; type/batch/serial; manufacturer name/trademark and postal address; importer; instructions with any special measures for assembly/installation/maintenance/use and restrictions of use (e.g. "Class A: may cause radio interference in residential environments").
- **DoC (Annex IV model)** [K]. Guide: Commission EMC Guide (file name indicates Rev. 8, April 2025) [V inferred from file name].
- **Harmonised standards:** Implementing Decision (EU) 2019/1326 + amendments up to (EU) 2022/910; Commission summary list generated 19.9.2022 [V 2026-12-07 stored copy]. Newer decisions **not verified** — check before citing.

## 4. Low Voltage Directive 2014/35/EU

- **Scope:** electrical equipment designed for use with a voltage rating 50–1000 V AC or 75–1500 V DC (rating of the equipment, not internal voltages) [K]. Battery/SELV products below these limits are outside LVD; their safety is then under GPSR (consumer) — or RED Art. 3(1)(a) for radio equipment (no voltage limit).
- **Exclusions (Annex II)** [K]: explosive atmospheres equipment, radiology/medical, lift parts, electricity meters, domestic plugs and sockets, electric fence controllers, specialised aircraft/ship/railway equipment, custom-built evaluation kits for professionals.
- **Safety objectives (Annex I)** [K]: protection against hazards from the equipment itself (electric shock, temperature, radiation, fire, mechanical) and from external influences; risk assessment required.
- **Conformity:** Module A internal production control only (no notified body route) [K]. Where no harmonised standard exists, IEC standards, then national standards, can be used (Arts 13–14) [K].
- **TD (Annex III)**: description, drawings, **risk analysis and assessment**, list of standards applied, calculations, examinations, test reports [K].
- **Harmonised standards:** Implementing Decision (EU) 2023/2723, amended by 2024/1198, 2024/2764, 2025/1457, 2025/1488 (and 2025/1464 for EN 60335-2-14) [V 2026-12]. A 2026-04-30 consolidated version implies a 2026 amendment not identified here [U]. EN IEC 62368-1:2020+A11:2020 is the version cited; the 2023/2024 editions were reported as unlikely to be cited (SIQ, Dec 2025) [V secondary source].

## 5. Radio Equipment Directive 2014/53/EU

- **Scope:** electrical or electronic product that intentionally emits and/or receives radio waves for radio communication and/or radiodetermination, or needs an accessory (e.g. antenna) to do so; 9 kHz–3000 GHz [K]. Receive-only (e.g. GNSS, broadcast receivers) is in scope.
- **Exclusions (Annex I)** [K]: amateur equipment not commercially available, marine equipment (MED), airborne products under aviation law, custom-built evaluation kits for professionals at R&D facilities.
- **Essential requirements (Art. 3)** [K]: 3(1)(a) health and safety incl. LVD objectives without voltage limit (and RF exposure); 3(1)(b) EMC (EMC Directive objectives); 3(2) efficient use of spectrum; 3(3)(a)–(i) only where activated by delegated acts (common charger 3(3)(a) via Directive (EU) 2022/2380; cybersecurity 3(3)(d)(e)(f) via Delegated Regulation (EU) 2022/30).
- **Conformity (Art. 17)** [K]: Art. 3(1)(a)/(b): Module A allowed. Art. 3(2)/3(3): Module A only if harmonised standards cited in the OJ are applied **in full** (and restrictions don't bite); otherwise Module B+C (notified body EU-type examination) or Module H.
- **Other obligations** [K]: information on frequency bands and maximum power in instructions; restrictions/authorisation info (and the Member-State restriction info on packaging if applicable); product registration only for categories designated (none currently designated, verify); accessories/software combinations.
- **Cybersecurity:** Delegated Regulation (EU) 2022/30 applies from **1 August 2025**; repealed by Delegated Regulation (EU) **2026/339** with effect from **11 December 2027** when the CRA applies fully [V 2026-11-27 stored copy]. EN 18031-1/-2/-3:2024 are OJ-cited with restrictions (Decision (EU) 2025/138) [V]. Details: `cybersecurity.md`.
- **Common charger:** Directive (EU) 2022/2380 — specified categories (phones, tablets, cameras, headphones, consoles, speakers, e-readers, keyboards, mice, navigation, earbuds) from 28 Dec 2024; laptops from 28 Apr 2026; USB-C receptacle, USB PD where >15 W, unbundling option, pictogram and label [V 2026-12]. Details: `batteries-packaging-ecodesign.md`.
- **Harmonised standards:** Decision (EU) 2022/2191 + amendments of 3 Oct 2023, 2023/2669, 2025/138, 2025/893, 2025/1741, 2025/2499, 2026/2003 (4 Sep 2026); summary list generated 7 Sep 2026 [V]. Content of 2026/2003 not read [U].
- **Guide:** Commission "Guide to the RED", updated 2026 (October 2026 edition) [V 2026-11-27 stored copy]. The RED revision initiative was abandoned on 20 Jan 2026 [V same source].

## 6. RoHS Directive 2011/65/EU

- **Scope:** EEE (dependent on electric currents or EM fields, ≤1000 V AC / 1500 V DC) — open scope since 22 July 2019 (category 11) [K].
- **Restricted substances (Annex II)** [K]: Pb 0.1 %, Hg 0.1 %, Cd 0.01 %, Cr(VI) 0.1 %, PBB 0.1 %, PBDE 0.1 %, DEHP, BBP, DBP, DIBP 0.1 % each, by weight in **homogeneous material**.
- **Exclusions (Art. 2(4))** [K]: e.g. large-scale stationary industrial tools, large-scale fixed installations, means of transport (except non-type-approved two-wheel electric vehicles), non-road mobile machinery for professional use, active implantables, PV panels for defined installations, R&D-only equipment, military/space.
- **Exemptions (Annexes III/IV)** with expiry dates; recent delegated directives include (EU) 2025/2363 and 2025/2364 [V existence only, content not read]. Always check the current exemption wording and expiry for each used exemption.
- **Conformity:** Module A internal production control; TD per **EN IEC 63000:2018** (harmonised under RoHS) [K — verify OJ status]; DoC; CE.
- Details: `rohs-reach.md`.

## 7. Machinery: Directive 2006/42/EC → Regulation (EU) 2023/1230

- **Dates:** Regulation applies on a mandatory basis from **20 January 2027**; machinery placed on the market before then must comply with Directive 2006/42/EC [V 2026-12-08]. Consolidated text 02023R1230-20260727: amended by Reg. (EU) 2024/2748 (emergency instrument) and Reg. (EU) 2026/1744 ("Digital Omnibus on AI", entry into force 27 July 2026) [V]; exact effect of 2026/1744 on machinery articles not verified [U].
- **Scope:** machinery, interchangeable equipment, safety components, lifting accessories, chains/ropes/webbing, removable mechanical transmission devices, partly completed machinery; software performing safety functions placed independently counts as a safety component [K].
- **Annex I (high-risk) machinery:** Part A requires third-party (notified body) assessment; Part B allows internal control if harmonised standards/common specifications covering all relevant EHSRs are applied [K].
- **New EHSR themes** vs the Directive [K]: protection against corruption (cyber), safety-related software and AI-based self-evolving behaviour, autonomous/mobile machinery, human-machine interaction, psychological stress.
- **Documents:** digital instructions allowed (paper on request at purchase), EU DoC (or declaration of incorporation for partly completed machinery + assembly instructions), TD retained 10 years [K].
- **Electrical:** LVD does not apply to machinery's electrical hazards (covered by EHSR); EMC Directive still applies; RED if radio fitted [K].
- **Guides:** MD guide ed. 2.3 (April 2024); MR guide expected to be finalised during 2027 [V 2026-12-08].
- Details: `machinery-compliance.md`.

## 8. General Product Safety Regulation (EU) 2023/988

- Applies from **13 December 2024**; repealed the GPSD 2001/95/EC [V]. Consolidated version 2026-05-29 exists (amending act not identified) [U].
- Covers consumer products; for products under harmonised (CE) legislation it applies only to risks/aspects not covered by that legislation (e.g. certain chemical, cyber, mental-health aspects, operator duties) [V].
- Duties: internal risk analysis and technical documentation for manufacturers; product identification; EU responsible person for products made available in the EU; online marketplace duties; accident notification via Safety Business Gateway; recall rules [V summary].

## 9. Cyber Resilience Act (EU) 2024/2847

- In force 10 Dec 2024; notified-body chapter from 11 June 2026; reporting obligations (actively exploited vulnerabilities, severe incidents) from **11 Sep 2026**; full application **11 Dec 2027** [V 2026-12-06].
- Applies to "products with digital elements" (hardware and software with a data connection). Categories: default (Module A self-assessment), important class I (self-assessment only with harmonised standards/common specs/certification), important class II and critical (third party / EU certification) [V].
- CE marking applies to CRA conformity. Relationship to RED: RED cyber delegated act repealed from 11 Dec 2027 [V].
- Details: `cybersecurity.md`.

## 10. Other CE acts (screen for applicability)

| Act | When it can bite for electronics/industrial products | Note |
|---|---|---|
| ATEX 2014/34/EU | Equipment for explosive atmospheres (dust, gas) | Usually notified body (category-dependent) [K] |
| MDR (EU) 2017/745 / IVDR 2017/746 | Medical purpose (diagnosis, monitoring, treatment) — including software and wellness claims that cross into medical | Classification rules, notified body for most classes [K] |
| PPE (EU) 2016/425 | Products worn for protection (e.g. smart helmets, hi-vis with electronics) | [K] |
| PED 2014/68/EU | Pressure equipment above thresholds (compressors, vessels in machines) | [K] |
| MID 2014/32/EU / NAWI 2014/31/EU | Utility meters, weighing instruments used for trade | Metrology marking + notified body [K] |
| Toys: Directive 2009/48/EC → Regulation (EU) 2025/2509 | Products designed for play by children under 14 | Regulation applies from 1 Aug 2030 (some provisions earlier); digital product passport replaces DoC [V] |
| CPR (EU) 2024/3110 (replacing 305/2011) | Construction products (e.g. fire detection, cables installed permanently in buildings) | Dates [U] |
| Outdoor noise 2000/14/EC | Outdoor equipment (generators, compressors…) | [K] |

## 11. Non-CE obligations

- **REACH (EC) 1907/2006:** Art. 33 SVHC information duty (>0.1 % w/w per article), SCIP notification (Waste Framework Directive), Annex XVII restrictions (e.g. lead in consumer articles, PAHs, phthalates, PFAS restrictions as adopted) [K]. See `rohs-reach.md`.
- **WEEE 2012/19/EU:** producer registration in **each** Member State where EEE is sold (or via authorised representative), crossed-out wheelie bin marking (EN 50419), take-back financing [K].
- **Batteries Regulation (EU) 2023/1542:** applies since 18 Feb 2024 with staggered obligations; labels, QR code, removability, due diligence, EPR; amended by (EU) 2025/1561 and (EU) 2026/1738 [V]. See `batteries-packaging-ecodesign.md`.
- **Packaging (PPWR) (EU) 2025/40:** applies from 12 Aug 2026; harmonised labelling and recyclability requirements phase in later [V].
- **Ecodesign (EU) 2024/1781 (ESPR)** and product-specific implementing measures (external power supplies Reg. (EU) 2019/1782, standby/networked standby Reg. (EU) 2023/826, etc.) [K — check which measure covers the product]. EPS and standby measures are often missed for adapters and IoT devices.

## 12. Vehicle aftermarket electronics

Electronic sub-assemblies fitted to road vehicles fall under vehicle type-approval EMC (UNECE Regulation No. 10 via Regulation (EU) 2018/858 / 2019/2144) where they are "ESA" for vehicles; aftermarket equipment not related to immunity-related functions may alternatively be assessed under the EMC Directive per the EMC Working Party paper "Application of EMC directive and/or EMC vehicle directive to after-market equipment" (18 Feb 2025, not legally binding) [V 2026-11-13 stored copy]. Radio functions (e.g. NFC/RFID tag readers, telematics) bring RED in addition. Decide per product with the type-approval authority or a technical service; do not default to CE.

## 13. Emergency procedures (Directive (EU) 2024/2749)

Amends several CE directives (confirmed for EMC Directive: new Chapter 5a, Arts 40a–40c, consolidated 30.05.2026) to support the Internal Market Emergency and Resilience Act (Regulation (EU) 2024/2747): in an activated emergency mode, conformity assessment of crisis-relevant goods can be prioritised and alternative technical solutions may be allowed [V for EMC]. Only relevant if an emergency mode is activated.
