# Workflow: test report review

Check every report the DoC will rely on.

| # | Check | Why |
|---|---|---|
| 1 | Lab name, accreditation body/number, and that the accreditation scope covers this standard and edition on the test date | Unaccredited results carry less weight; scope gaps are common |
| 2 | Report number, issue date, revision, signatures, page count complete | Traceability |
| 3 | EUT identification matches the product: model, HW revision, FW version, photos, serials | Reports on a different revision may not represent the product |
| 4 | Standard reference and edition match the DoC and the OJ-listed edition (or justification) | Presumption depends on edition |
| 5 | Test configuration and operating modes represent worst case and all variants (or variant rationale) | Common gap |
| 6 | All ports/tests required by the standard performed, or exclusions justified | Missing tests |
| 7 | Results: margins to limits for emission; performance criteria and observed behaviour for immunity | Low margins → production variation risk |
| 8 | Deviations, modifications made during testing (ferrites added, firmware changed) — are they in production? | Very common source of non-conformity |
| 9 | Measurement uncertainty statement and decision rule | Pass with uncertainty |
| 10 | For radio: bands, channels, power settings, antenna used; module vs host; RF exposure covered | RED reuse conditions |
| 11 | For safety: critical component list in the report matches BOM and approved alternates | Substitutions |
| 12 | Report date vs product changes since (change control) | Validity |

Output: one finding per issue in the finding format, category `documentation`, with confidence Verified (read in the report) or Requires inspection.
