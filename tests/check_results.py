#!/usr/bin/env python3
"""Assertions on tests/output after run_tests.sh. Each line: PASS/FAIL <what>. Exit 1 on any FAIL.
Expected values come from the faults planted in the synthetic fixtures (see each SYNTHETIC_README.txt)."""
import json, os, sys

O = sys.argv[1] if len(sys.argv) > 1 else "tests/output"
J = lambda p: json.load(open(os.path.join(O, p)))
res = []


def check(name, cond):
    res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name)


def obs(fs):
    return " || ".join(f["observation"] for f in fs["findings"])


k = J("syn-ctrl-01.pcbnew.json"); ku = J("syn-ctrl-01.kiutils.json")
check("kicad: 15 footprints, 20 tracks, 1 via, 1 zone (pcbnew)", (len(k["components"]), len(k["tracks"]), len(k["vias"]), len(k["zones"])) == (15, 20, 1, 1))
check("kicad: kiutils backend agrees on counts", (len(ku["components"]), len(ku["tracks"])) == (15, 20))
check("kicad: source file unmodified", k["source"]["unmodified"])
fk = J("findings.kicad.json"); t = obs(fk)
check("checks: AC_L near edge found", "AC_L is 0.47 mm from the board edge" in t)
check("checks: HV/SELV 0.20 mm spacing found", "0.20 mm" in t and "isolation groups" in t)
check("checks: no pass/fail without required values (isolation finding 'Requires inspection')",
      any(f["category"] == "product-safety" and f["confidence"] == "Requires inspection" for f in fk["findings"]))
check("checks: crystal near edge found", any("Crystal/oscillator Y1" in f["observation"] for f in fk["findings"]))
check("checks: ESD part far from USB connector found", any("D1" in f["observation"] and "J2" in f["observation"] for f in fk["findings"]))
fc = J("findings.config.json")
check("config: Critical findings appear only with reviewer-supplied values", sum(f["severity"] == "Critical" for f in fc["findings"]) >= 2
      and all(f["severity"] != "Critical" for f in fk["findings"]))
d = J("drc.json")
check("drc: ran and reported unconnected items", d.get("summary", {}).get("unconnected pads", 0) == 18)
check("drc: DRC did not flag the 0.20 mm HV/SELV gap (DRC is not a safety check)",
      not any("HV_DC+" in str(i) and "SEC_24V" in str(i) and "clearance" in str(i).lower() for i in d.get("items", [])))
gi = J("gerber_inventory.json")
check("gerber: 6 layers, 1 drill file, 18 X2 nets, job file read", (len(gi["layers"]), len(gi["drill"]), len(gi["x2_net_attributes"]), bool(gi["job"])) == (6, 1, 18, True))
check("gerber: pygerber cross-check ran on every layer", all(isinstance(l.get("pygerber_bbox_mm"), list) for l in gi["layers"]))
fg = J("findings.gerber.json"); tg = obs(fg)
check("gerber: same AC_L edge and HV/SELV findings as KiCad", "AC_L is 0.47 mm" in tg and "0.20 mm" in tg)
ni = J("nox2_inventory.json")
check("no-X2 gerber: missing nets reported as lost information", any("no Gerber X2 net" in x for x in ni["lost_information"]))
ip = J("ipc356.json")
check("ipc356: 45 test points, 18 nets, all pads matched", (len(ip["points"]), len(ip["nets"]), ip["applied"]["pads_unmatched"]) == (45, 18, 0))
fn = J("findings.nox2.json"); tn = obs(fn)
check("no-X2 + IPC-D-356: safety findings recovered", "AC_L is 0.47 mm" in tn and "0.20 mm" in tn)
cl = J("eagle/conversion_log.json") if os.path.exists(os.path.join(O, "eagle/conversion_log.json")) else {}
check("eagle: converted, original and its folder untouched", cl.get("result") == "converted" and cl.get("source_unmodified") and cl.get("source_folder_unchanged"))
e = J("eagle/board.json")
check("eagle: 2 parts, 3 tracks, nets VIN_24V/GND/VIN_PROT", len(e["components"]) == 2 and len(e["tracks"]) == 3 and {"VIN_24V", "GND", "VIN_PROT"} <= set(e["nets"]))
i2 = J("ipc2581.json")
check("ipc2581: 2 parts, 3 tracks, 3 nets, stack-up 3 layers", (len(i2["components"]), len(i2["tracks"]), len(i2["nets"]), len(i2["board"]["stackup"])) == (2, 3, 3, 3))
r1 = [p for c in i2["components"] if c["ref"] == "R1" for p in c["pads"]]
check("ipc2581: rotated pad positions computed (R1 pads at y 14.05 / 15.95)", sorted(round(p["y"], 2) for p in r1) == [14.05, 15.95])
it = J("intake.json")
pdfs = [f for f in it["files"] if f["detected"] == "pdf"]
check("pdf: schematic PDF text extracted with refdes J1, R1 (text only, no netlist)",
      len(pdfs) == 1 and pdfs[0]["pdf_inventory"]["text_extracted"] and {"J1", "R1"} <= set(pdfs[0]["pdf_inventory"]["refdes_like_tokens"]))
s = J("sch.json")
check("schematic: J1 unconnected pin and missing MPN on R1 found", "unconnected pin" in obs(s) and "R1 (0R 2512) has no manufacturer part number" in obs(s))
b = J("bom.csv.json"); bx = J("bom.xlsx.json")
be = J("bom.evidence.json"); st = {l["refs"][0]: l["rohs_reach_status"] for l in be["lines"]}
check("bom evidence: documented line accepted, undocumented 'Evidence available' refused, exemption flagged",
      st.get("J1") == "Evidence available" and st.get("U3") == "Supplier declaration required" and st.get("RV1") == "Exemption requires verification")
check("bom: CSV and XLSX give identical lines", b["lines"] == bx["lines"])
check("bom: Y-capacitor without MPN flagged High", any(f["severity"] == "High" and "Y capacitor" in f["observation"] for f in b["findings"]))
check("bom: C3 in BOM but not on board", "C3" in b["cross_check"]["in_bom_not_on_board"])
check("bom: no line marked compliant without evidence", all(l["rohs_reach_status"] == "Supplier declaration required" for l in b["lines"]))
for sub in ("render-kicad", "render-gerber"):
    check(f"render: 7 images in {sub}", len([f for f in os.listdir(os.path.join(O, sub)) if f.endswith(".png")]) == 7)
print(f"{sum(res)}/{len(res)} assertions passed")
sys.exit(0 if all(res) else 1)
