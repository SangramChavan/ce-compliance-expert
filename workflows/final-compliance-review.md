# Workflow: final compliance review (before the manufacturer signs)

Goal: decide whether the evidence file looks complete enough for the manufacturer to sign the DoC. The output status is at most **COMPLIANCE EVIDENCE COMPLETE** — never "compliant" or "certified".

1. **Re-verify law and standards** at today's date (acts in force, transition dates, OJ editions, restrictions). Record dates.
2. **Traceability chain:** product revision ↔ schematic/PCB/BOM revision ↔ tested samples ↔ reports ↔ DoC standards list ↔ labels/manual.
3. **Technical documentation:** `templates/tcf-checklist.md` — all 25 items Complete or N/A with reason.
4. **Reports:** all reviewed per `workflows/test-report-review.md`; open issues closed.
5. **Notified body:** certificates present where the route needs them, scope matches the product (NANDO check).
6. **Material compliance:** RoHS register has no "Supplier declaration required" lines for EEE parts (or a documented risk-based decision); exemptions verified with expiry dates; REACH SVHC check against the current Candidate List date.
7. **Labelling:** CE (≥ 5 mm), manufacturer name/address/contact, importer/EU responsible operator, type/batch/serial, WEEE bin, battery marks, RED information, Class A warning where applicable, safety warnings; language versions.
8. **Production control:** routine tests defined; change control procedure; who approves changes to critical components.
9. **DoC draft:** `templates/eu-doc-template.md` fields complete from records; nothing invented; signatory identified by the manufacturer.
10. **Status decision:**
   - Any Critical/High gap open → ENGINEERING GAPS IDENTIFIED (or EVIDENCE REVIEW PENDING if only documents are missing)
   - Evidence complete, DoC unsigned → MANUFACTURER DECLARATION PENDING
   - Evidence complete and DoC signed by the manufacturer → COMPLIANCE EVIDENCE COMPLETE (workflow label)
11. **Reminders to the user:** keep TD 10 years; monitor standards/law changes; CRA reporting obligations from 11 Sep 2026 for products with digital elements; post-market surveillance and complaint handling (GPSR for consumer products).
