# Workflow: standards selection and verification

## 1. Shortlist
From the classification, list candidate standards per act using `references/harmonised-standards.md`. Prefer, in order: product-specific standard → product-family standard → generic standard. Add basic test-method standards only as referenced by those.

## 2. Verify each candidate (record all fields)
For each standard record: reference and edition (+ amendments); act; OJ status (listed / listed with restrictions / not listed / withdrawn with date of cessation of presumption); the implementing decision number; restrictions text summary; source URL; date checked.

Where to look (see `references/regulatory-sources.md`):
1. European Commission harmonised standards page for the act (summary list PDF/XLS) — fastest overview.
2. The latest implementing decision(s) on EUR-Lex (consolidated version if one exists).
3. CENELEC/ETSI/CEN catalogue for edition and current status (published, superseded, under revision).
4. For RED: check the per-article columns (3(1)(a), 3(1)(b), 3(2), 3(3)(x)) — a standard listed for one article does not cover another.

If you cannot reach the source, mark the item **Not verified** and say what you tried.

## 3. Decide presumption
- Listed, no restriction affecting this product, applied in full → presumption for the covered essential requirements.
- Listed with restriction that affects the product, or applied in part → no presumption for that part → describe other solutions; for RED/Machinery this may require a notified body.
- Not listed → state of the art only; the manufacturer must justify conformity directly against essential requirements.
- Edition superseded but date of cessation not passed → still presumption until that date; plan transition.

## 4. Output
Section D table: Standard + edition | Act | OJ status (date checked, source) | Restrictions | Covers | Applied (full/part) | Notes on transition.
