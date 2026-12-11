#!/usr/bin/env python3
"""Extract components and nets from a KiCad schematic (or a KiCad netlist) and run schematic-level checks.

Usage:
  python sch_extract.py design.kicad_sch -o sch.json [--md sch.md]
  python sch_extract.py design.net -o sch.json            # KiCad S-expression netlist

For a .kicad_sch the script runs `kicad-cli sch export netlist` into a temporary
directory (the schematic is never written to) and parses the result. Hierarchical
sheets are followed by kicad-cli. Other schematic formats (Altium .SchDoc, OrCAD .DSN,
EAGLE .sch, PDF) are not parsed here: export a netlist/BOM from the CAD tool, or
review the PDF visually (see references/schematic-analysis.md).

Checks (all heuristics; confirm against the circuit):
  * connector pins left unconnected
  * external connector nets with no protection-class part (TVS/ESD/varistor/fuse/PTC/
    ferrite/common-mode choke) directly on the same net
  * parts with no MPN/manufacturer field
  * power-entry connectors without a fuse/PTC within one series element
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile

PROT = r"TVS|ESD|USBLC|PESD|SMBJ|SMAJ|SMCJ|P6KE|TPD\d|SP05|PRTR|VARISTOR|MOV|S\d+K\d+|FUSE|PTC|POLYFUSE|FERRITE|BLM|CMC|CHOKE"
PROT_REF = r"^(TVS|RV|MOV|F|FB|FL|D)\d"
MPN_KEYS = ["MPN", "Manufacturer Part Number", "Mfr Part Number", "MFR_PN", "PartNumber", "Part Number", "LCSC", "Manufacturer_Part_Number"]


def sexp(text):
    tok = re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+', text)
    stack, cur = [], []
    for t in tok:
        if t == "(":
            stack.append(cur); cur = []
        elif t == ")":
            done = cur; cur = stack.pop(); cur.append(done)
        else:
            cur.append(t[1:-1].replace('\\"', '"') if t.startswith('"') else t)
    return cur[0]


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def val(node, key, default=""):
    f = find(node, key)
    return f[0][1] if f and len(f[0]) > 1 else default


def parse_netlist(path):
    root = sexp(open(path, encoding="utf-8", errors="replace").read())
    comps = []
    for cs in find(root, "components"):
        for c in find(cs, "comp"):
            fields = {}
            for fl in find(c, "fields"):
                for f in find(fl, "field"):
                    nm = val(f, "name")
                    fields[nm] = f[-1] if isinstance(f[-1], str) and f[-1] != nm else ""
            for p in find(c, "property"):
                fields[val(p, "name")] = val(p, "value")
            comps.append({"ref": val(c, "ref"), "value": val(c, "value"), "footprint": val(c, "footprint"),
                          "datasheet": val(c, "datasheet"), "fields": fields,
                          "sheet": val(find(c, "sheetpath")[0], "names") if find(c, "sheetpath") else ""})
    nets = []
    for ns in find(root, "nets"):
        for n in find(ns, "net"):
            nodes = [{"ref": val(x, "ref"), "pin": val(x, "pin"), "pinfunction": val(x, "pinfunction"), "pintype": val(x, "pintype")} for x in find(n, "node")]
            nets.append({"name": val(n, "name"), "nodes": nodes})
    return comps, nets


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("path"); ap.add_argument("-o", "--output"); ap.add_argument("--md")
    a = ap.parse_args()
    src = os.path.abspath(a.path)
    h0 = hashlib.sha256(open(src, "rb").read()).hexdigest()
    lost = []
    if src.endswith(".kicad_sch"):
        cli = shutil.which("kicad-cli")
        if not cli:
            sys.exit("kicad-cli not found: install KiCad 7+ or pass a netlist exported from KiCad.")
        tmp = tempfile.mkdtemp(prefix="schx-")
        shutil.copy(src, tmp)  # work on a copy so nothing is written next to the original
        for sib in os.listdir(os.path.dirname(src)):
            if sib.endswith((".kicad_sch", ".kicad_pro", "sym-lib-table")) and sib != os.path.basename(src):
                shutil.copy(os.path.join(os.path.dirname(src), sib), tmp)
        net = os.path.join(tmp, "out.net")
        r = subprocess.run([cli, "sch", "export", "netlist", "-o", net, os.path.join(tmp, os.path.basename(src))], capture_output=True, text=True)
        if r.returncode or not os.path.exists(net):
            sys.exit(f"kicad-cli netlist export failed: {r.stderr[-500:]}")
        version = subprocess.run([cli, "--version"], capture_output=True, text=True).stdout.strip()
        backend = f"kicad-cli {version} sch export netlist"
    else:
        net, backend = src, "KiCad S-expression netlist parser"
    comps, nets = parse_netlist(net)
    if src.endswith(".kicad_sch"):
        shutil.rmtree(tmp, ignore_errors=True)
        for c in comps:
            c["fields"].pop("Sheetfile", None)
    lost += ["graphical intent (notes, drawn boundaries, isolation markings) is not in a netlist; review the PDF/plot for it",
             "symbol pin electrical types depend on the library; library errors propagate"]
    byref = {c["ref"]: c for c in comps}
    pin_net = {}
    for n in nets:
        for nd in n["nodes"]:
            pin_net[(nd["ref"], nd["pin"])] = n["name"]
    F, fid = [], 0

    def add(sev, cat, loc, obs, req, rec, ver, conf):
        nonlocal fid
        fid += 1
        F.append({"id": f"SCH-{fid:03d}", "severity": sev, "category": cat, "location": loc, "observation": obs,
                  "applicable_requirement": req, "engineering_recommendation": rec, "verification": ver, "confidence": conf})

    def is_prot(ref):
        c = byref.get(ref, {})
        return bool(re.search(PROT, f"{c.get('value','')} {c.get('footprint','')}", re.I)) or (bool(re.match(PROT_REF, ref)) and re.match(r"^(TVS|RV|MOV)", ref) is not None)

    connectors = [c for c in comps if re.match(r"^(J|P|CN|X)\d", c["ref"])]
    for c in connectors:
        cnets = sorted({pin_net[k] for k in pin_net if k[0] == c["ref"]})
        unconn = [k[1] for k, v in pin_net.items() if k[0] == c["ref"] and v.startswith("unconnected-")]
        if unconn:
            add("Medium", "electrical-design-rule", f"component={c['ref']}", f"Connector {c['ref']} ({c['value']}) has unconnected pin(s): {', '.join(unconn)}.",
                "Schematic integrity (ERC).", "Confirm the pin is intentionally unused; a missing return/ground connection is a common wiring error.",
                "ERC in the CAD tool; continuity test on the first article.", "Verified")
        signal_nets = [n for n in cnets if not n.startswith("unconnected-") and not re.search(r"GND|PE|EARTH|SHIELD", n, re.I)]
        for n in signal_nets:
            others = [nd["ref"] for x in nets if x["name"] == n for nd in x["nodes"] if nd["ref"] != c["ref"]]
            prot = [r for r in others if is_prot(r)]
            hop = []
            if not prot:
                for r in others:  # one series element away (e.g. fuse or resistor then TVS)
                    for k, v in pin_net.items():
                        if k[0] == r and v != n:
                            hop += [nd["ref"] for x in nets if x["name"] == v for nd in x["nodes"] if is_prot(nd["ref"])]
            if not prot:
                add("Medium" if not hop else "Low", "emc-recommendation", f"component={c['ref']}, net={n}",
                    f"Net {n} at connector {c['ref']} has no protection-class part directly on it" + (f"; found one series element away: {', '.join(sorted(set(hop)))}" if hop else "; none found one series element away either") + ".",
                    "Immunity tests called up by the applicable EMC standard (EN 61000-4-2/-4-4/-4-5/-4-6); for power ports also the safety standard's fault/overcurrent requirements.",
                    "Decide per port whether ESD/EFT/surge protection and overcurrent protection are needed (depends on port type, cable length and environment); document the decision.",
                    "Schematic review with the port classification; ESD/EFT/surge pre-compliance.", "Probable")
    for c in comps:
        if c["ref"].startswith("#") or c["value"].upper() in ("DNP",):
            continue
        if not any((c["fields"].get(k) or "").strip() for k in MPN_KEYS):
            add("Low", "documentation", f"component={c['ref']}", f"{c['ref']} ({c['value']}) has no manufacturer part number field.",
                "Technical documentation must identify critical components; RoHS evidence is per part.",
                "Add an MPN (and manufacturer) field to every BOM part, at least to safety-, EMC- and RF-relevant parts.", "BOM review.", "Verified")
    out = {"source": {"path": src, "sha256": h0, "unmodified": hashlib.sha256(open(src, "rb").read()).hexdigest() == h0},
           "extraction": {"backend": backend, "lost_information": lost},
           "components": comps, "nets": nets, "findings": F,
           "disclaimer": "Netlist heuristics. A missing protection part may be intentional or located elsewhere (e.g. inside a module); confirm each finding against the circuit and the port classification."}
    js = json.dumps(out, indent=1)
    if a.output:
        open(a.output, "w").write(js)
    else:
        print(js)
    if a.md:
        md = ["| ID | Severity | Category | Location | Observation | Recommendation | Confidence |", "|---|---|---|---|---|---|---|"]
        md += [f"| {f['id']} | {f['severity']} | {f['category']} | {f['location']} | {f['observation']} | {f['engineering_recommendation']} | {f['confidence']} |" for f in F]
        open(a.md, "w").write("\n".join(md) + "\n")
    print(f"{len(comps)} components, {len(nets)} nets, {len(F)} findings ({backend})", file=sys.stderr)


if __name__ == "__main__":
    main()
