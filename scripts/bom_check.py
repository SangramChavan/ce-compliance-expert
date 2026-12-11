#!/usr/bin/env python3
"""Normalise a BOM (CSV or XLSX), flag compliance-relevant gaps and build a material-compliance register.

Usage:
  python bom_check.py bom.csv|bom.xlsx -o bom_review.json [--md bom_review.md]
         [--board board.json] [--pnp pos.csv] [--evidence evidence.csv]

What it does (read-only on every input):
  * finds the header row (skips title/comment rows), maps common column names
  * expands designator lists ("C1, C2-C4")
  * classifies parts into compliance-critical classes (safety, EMC, RF, battery)
  * flags missing manufacturer/MPN, generic values on safety-critical parts
  * writes a RoHS/REACH register: every line starts as "Supplier declaration required"
    unless an evidence CSV (columns: MPN, status, document, date) says otherwise.
    It never marks a part compliant on its own: a part number alone proves nothing.
  * cross-checks designators against a canonical board JSON and/or pick-and-place file.
"""
import argparse, csv, hashlib, json, os, re, sys

COLS = {
    "ref": ["designator", "reference", "references", "ref", "refdes", "ref des", "part reference", "parts"],
    "qty": ["qty", "quantity", "qnty", "count"],
    "value": ["value", "val", "comment"],
    "footprint": ["footprint", "package", "pcb footprint", "case", "case/package"],
    "manufacturer": ["manufacturer", "mfr", "mfg", "manufacturer name", "mfr name", "manufacturer 1"],
    "mpn": ["mpn", "manufacturer part number", "mfr part number", "mfr. part #", "mfr part #", "part number", "manufacturer part", "mfr pn", "manufacturer part number 1"],
    "description": ["description", "desc", "part description"],
    "supplier_pn": ["supplier part number", "digikey", "mouser", "lcsc", "supplier pn", "spn"],
}

STATUSES = ["Evidence available", "Supplier declaration required", "Additional testing required",
            "Exemption requires verification", "Non-compliance identified", "Not applicable"]

CRITICAL = [
    ("safety: mains fuse / protection", r"\bFUSE\b|\bT\d+(\.\d+)?A\b|\bF\d+(\.\d+)?A\b|PTC|POLYFUSE", r"^F\d", "Certified component (e.g. IEC 60127 / UL 248) with rating matching the risk assessment; keep identical part in production."),
    ("safety: Y capacitor", r"\bY[12]\b|Y-CAP|YCAP|SAFETY CAP", r"^C", "Must be a certified Y-class capacitor (IEC 60384-14) of the class the safety standard requires across the barrier."),
    ("safety: X capacitor", r"\bX[12]\b|X-CAP|XCAP", r"^C", "Certified X-class capacitor (IEC 60384-14); check discharge requirement."),
    ("safety: transformer / isolation", r"XFMR|TRANSFORMER|FLYBACK|EE\d|EFD\d", r"^(T|TR)\d", "Insulation system, creepage/clearance and construction must be specified and verified to the end-product safety standard."),
    ("safety: optocoupler / isolator", r"PC817|TLP\d|LTV|EL817|ISO\d|ADUM|SI86|6N13|OPTO", r"^(U|OK|IC)\d", "Certified reinforced/basic insulation rating (e.g. IEC 60747-5-5 / IEC 62368-1 Annex) matching the barrier."),
    ("safety: varistor / surge", r"VARISTOR|MOV|S\d+K\d+|B722", r"^(RV|MOV|VR)\d", "Rating and certification (e.g. IEC 61051) and its behaviour in fault tests."),
    ("safety: mains connector / terminal", r"230V|250V|AC_IN|MAINS|TERMINAL", r"^(J|X|CN|P)\d", "Rated voltage/current, insulation, wire range; often needs component certification."),
    ("safety: relay", r"RELAY", r"^(K|RL)\d", "Contact rating and insulation between coil and contacts."),
    ("safety: battery / cell", r"BATT|LI-?ION|LIPO|18650|CR20|CELL", r"^(BT|BAT)\d", "IEC 62133-2 / UN 38.3 evidence; Batteries Regulation (EU) 2023/1542 duties."),
    ("EMC: transient protection", r"TVS|ESD|USBLC|PESD|SMBJ|SMAJ|TPD\d|SP05|PRTR", r"^(D|U|TVS)\d", "Check working voltage/clamping vs. the port and test level."),
    ("EMC: filter / choke", r"CMC|COMMON MODE|CHOKE|FERRITE|BLM", r"^(L|FB|FL)\d", "Impedance at frequency and current rating; keep same part in production."),
    ("RF: radio module / transceiver", r"ESP32|WROOM|WROVER|NRF5|NINA|BGM|CC26|SIM7|SIM8|BG9|SARA|LORA|RFM9|SX12|CYW|WL18", r"^(U|M|MOD)\d", "Module certificates/test reports, antenna and integration conditions; RED applies to the end product."),
    ("timing: crystal / oscillator", r"MHZ|KHZ|XTAL|CRYSTAL|OSC", r"^(Y|X|XT)\d", "Not a compliance part by itself; relevant to emissions."),
]


def norm(h):
    return re.sub(r"\s+", " ", (h or "").strip().lower())


def read_rows(path):
    if path.lower().endswith((".xlsx", ".xlsm")):
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        ws = wb.worksheets[0]
        rows = [["" if v is None else str(v) for v in r] for r in ws.iter_rows(values_only=True)]
        return rows, f"xlsx sheet '{ws.title}'"
    raw = open(path, encoding="utf-8-sig", errors="replace").read()
    lines = [l for l in raw.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    try:
        dialect = csv.Sniffer().sniff("\n".join(lines[:20]), delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    return list(csv.reader(lines, dialect)), "csv"


def find_header(rows):
    best, bi = 0, None
    for i, r in enumerate(rows[:30]):
        cells = {norm(c) for c in r}
        score = sum(1 for k, al in COLS.items() if cells & set(al))
        if score > best:
            best, bi = score, i
    return bi


def expand_refs(s):
    out = []
    for tok in re.split(r"[,\s;]+", s or ""):
        m = re.match(r"^([A-Za-z_]+)(\d+)\s*-\s*(?:[A-Za-z_]+)?(\d+)$", tok)
        if m:
            out += [f"{m.group(1)}{n}" for n in range(int(m.group(2)), int(m.group(3)) + 1)]
        elif tok:
            out.append(tok)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bom"); ap.add_argument("-o", "--output"); ap.add_argument("--md")
    ap.add_argument("--board"); ap.add_argument("--pnp"); ap.add_argument("--evidence")
    a = ap.parse_args()
    h0 = hashlib.sha256(open(a.bom, "rb").read()).hexdigest()
    rows, kind = read_rows(a.bom)
    hi = find_header(rows)
    if hi is None:
        sys.exit("No header row recognised (need at least a designator or MPN column).")
    header = [norm(c) for c in rows[hi]]
    colmap = {}
    for key, aliases in COLS.items():
        for i, hname in enumerate(header):
            if hname in aliases and key not in colmap:
                colmap[key] = i
    unmapped = [rows[hi][i] for i in range(len(header)) if i not in colmap.values() and rows[hi][i]]
    evidence = {}
    if a.evidence:
        for r in csv.DictReader(open(a.evidence, encoding="utf-8-sig")):
            evidence[(r.get("MPN") or "").strip().upper()] = r
    lines, findings = [], []
    fid = 0

    def add(sev, ref, obs, req, rec, conf="Verified"):
        nonlocal fid
        fid += 1
        findings.append({"id": f"BOM-{fid:03d}", "severity": sev, "location": ref, "observation": obs, "applicable_requirement": req,
                         "engineering_recommendation": rec, "confidence": conf})

    for r in rows[hi + 1:]:
        if not any(c.strip() for c in r):
            continue
        g = lambda k: (r[colmap[k]].strip() if k in colmap and colmap[k] < len(r) else "")
        refs = expand_refs(g("ref"))
        txt = f"{g('value')} {g('description')} {g('footprint')} {g('mpn')}".upper()
        classes, notes = [], []
        for name, vpat, rpat, note in CRITICAL:
            if any(re.search(rpat, x.upper()) for x in refs) and re.search(vpat, txt):
                classes.append(name); notes.append(note)
        line = {"refs": refs, "qty": g("qty"), "value": g("value"), "footprint": g("footprint"), "manufacturer": g("manufacturer"),
                "mpn": g("mpn"), "description": g("description"), "classes": classes, "class_notes": notes}
        if refs and g("qty") and g("qty").isdigit() and int(g("qty")) != len(refs):
            add("Low", ",".join(refs), f"Quantity {g('qty')} does not match {len(refs)} designators.", "BOM integrity", "Correct the quantity or the designator list.")
        crit = [c for c in classes if c.startswith("safety") or c.startswith("RF")]
        if not g("mpn"):
            sev = "High" if crit else ("Medium" if classes else "Low")
            add(sev, ",".join(refs) or "(no designator)", f"No manufacturer part number for {g('value') or g('description')}{' (' + ', '.join(classes) + ')' if classes else ''}.",
                "Technical documentation must identify the product and its critical components (e.g. LVD Annex IV, EMC Annex II/III, RED Annex V); safety standards require certified parts for safety-critical positions; RoHS evidence is per part.",
                "Specify an exact manufacturer and part number; for safety-critical parts also record the certificate (body, number, standard)." if crit else "Specify an exact manufacturer and part number.",
                "Verified")
        elif crit:
            add("Informational", ",".join(refs), f"{', '.join(crit)}: {g('manufacturer')} {g('mpn')}. Certification and ratings not verified by this script.",
                "End-product safety / radio standard component requirements.", notes[0], "Requires inspection")
        mpn_key = g("mpn").upper()
        ev = evidence.get(mpn_key) if mpn_key else None
        status = ev.get("status", "").strip() if ev else ""
        if status not in STATUSES:
            status = "Supplier declaration required"
        if status == "Evidence available" and not (ev.get("document") or "").strip():
            add("Medium", ",".join(refs), f"Evidence CSV marks {g('mpn')} as 'Evidence available' but gives no document reference; kept as 'Supplier declaration required'.",
                "RoHS technical documentation (EN IEC 63000): evidence must be identifiable.", "Add the document name/revision and date to the evidence CSV.", "Verified")
            status = "Supplier declaration required"
        line["rohs_reach_status"] = status
        line["evidence"] = {k: ev.get(k) for k in ("document", "date")} if ev else None
        lines.append(line)
    bom_refs = {x for l in lines for x in l["refs"]}
    xcheck = {}
    if a.board:
        b = json.load(open(a.board))
        board_refs = {c["ref"] for c in b.get("components", []) if c.get("ref") and c.get("pads")}
        xcheck["in_bom_not_on_board"] = sorted(bom_refs - board_refs)
        xcheck["on_board_not_in_bom"] = sorted(board_refs - bom_refs)
        for ref in xcheck["in_bom_not_on_board"]:
            add("Medium", ref, f"{ref} is in the BOM but not on the board data.", "Technical documentation consistency (BOM must match the product)", "Confirm the BOM revision matches the PCB revision; remove or place the part.")
        for ref in xcheck["on_board_not_in_bom"]:
            add("Medium", ref, f"{ref} is on the board data but not in the BOM.", "Technical documentation consistency", "Add the part to the BOM or explain (e.g. fiducial, test point, mechanical).")
    if a.pnp:
        prow, _ = read_rows(a.pnp)
        ph = find_header(prow)
        ri = [i for i, c in enumerate(prow[ph]) if norm(c) in COLS["ref"] or norm(c) == "ref"]
        pnp_refs = {r[ri[0]].strip() for r in prow[ph + 1:] if ri and len(r) > ri[0] and r[ri[0]].strip()}
        xcheck["in_bom_not_in_pnp"] = sorted(bom_refs - pnp_refs)
        xcheck["in_pnp_not_in_bom"] = sorted(pnp_refs - bom_refs)
    out = {"source": {"path": os.path.abspath(a.bom), "kind": kind, "sha256": h0, "header_row_index": hi,
                      "unmodified": hashlib.sha256(open(a.bom, "rb").read()).hexdigest() == h0},
           "column_map": {k: rows[hi][v] for k, v in colmap.items()}, "unmapped_columns": unmapped,
           "lines": lines, "findings": findings, "cross_check": xcheck,
           "register_status_values": STATUSES,
           "disclaimer": "Classification is by designator prefix and text patterns. A part number alone is not evidence of RoHS/REACH conformity or of safety certification; obtain supplier declarations, certificates and (for RoHS) IEC 63000-style technical documentation."}
    js = json.dumps(out, indent=1)
    if a.output:
        open(a.output, "w").write(js)
    else:
        print(js)
    if a.md:
        md = ["| ID | Severity | Location | Observation | Recommendation | Confidence |", "|---|---|---|---|---|---|"]
        md += [f"| {f['id']} | {f['severity']} | {f['location']} | {f['observation']} | {f['engineering_recommendation']} | {f['confidence']} |" for f in findings]
        md += ["", "## Material compliance register", "", "| Designators | Manufacturer | MPN | Classes | RoHS/REACH status |", "|---|---|---|---|---|"]
        md += [f"| {', '.join(l['refs'])} | {l['manufacturer']} | {l['mpn'] or '(missing)'} | {'; '.join(l['classes'])} | {l['rohs_reach_status']} |" for l in lines]
        open(a.md, "w").write("\n".join(md) + "\n")
    from collections import Counter
    print(f"{len(lines)} lines, {len(findings)} findings {dict(Counter(f['severity'] for f in findings))}", file=sys.stderr)


if __name__ == "__main__":
    main()
