#!/usr/bin/env python3
"""Geometry and heuristic checks on a canonical board JSON (from kicad_extract.py,
convert_native.py or ipc2581_extract.py).

Usage:
  python pcb_checks.py board.json [-c review_config.json] [-o findings.json] [--md findings.md]

What it does and does not do
- Measures copper geometry that is actually in the file (edge distance,
  spacing between isolation groups, track widths, placement distances) and
  reports every number with its coordinates.
- Never decides that a spacing is "compliant" on its own. Pass/fail against a
  safety distance happens only when the reviewer supplies the required value
  (and its source clause) in the config, because the required creepage and
  clearance depend on the product standard, working voltage, overvoltage
  category, pollution degree, material group, insulation grade and altitude.
- Surface spacing on one layer is a lower bound for creepage and an
  approximation of clearance through air; slots, conformal coating, component
  bodies and 3D paths are not modelled. Findings say so.
- Every finding carries a category so the report keeps fabrication rules,
  electrical rules, product-safety items and EMC recommendations apart.

See templates/pcb-review-config.example.json for the config format.
"""
import argparse, json, math, re, sys
from collections import defaultdict

try:
    from shapely.geometry import LineString, Point, Polygon, box
    from shapely.ops import unary_union, nearest_points
    from shapely import affinity
except ImportError:
    sys.exit("shapely is required: pip install shapely")

DEFAULT_CFG = {
    "hazardous_net_patterns": [r"^AC_", r"MAINS", r"LINE", r"NEUTRAL", r"^HV", r"VAC", r"^L$", r"^N$", r"_PRI$", r"^PRI_", r"HV_GND", r"SW_PRI"],
    "isolation_groups": {},
    "required_distances_mm": {},
    "net_currents_A": {},
    "copper_thickness_um": {"outer": 35, "inner": 35},
    "allowed_temp_rise_C": 10,
    "power_net_patterns": [r"^\+?\d+V", r"VIN", r"VBUS", r"VBAT", r"VCC", r"VDD", r"PWR", r"_24V", r"_12V", r"_5V", r"SEC_"],
    "switch_node_patterns": [r"(^|_)SW($|_)", r"^LX", r"PHASE", r"SW_NODE", r"SW_BUCK", r"SW_BOOST"],
    "heuristics": {"crystal_edge_mm": 5.0, "esd_max_distance_mm": 10.0, "switch_node_length_mm": 15.0,
                    "antenna_copper_radius_mm": 6.0, "hazard_edge_flag_mm": 3.0},
}

CLASS_RULES = [
    ("rf_module", r"ESP32|WROOM|WROVER|NRF5|NINA|BGM|CC26|SIM7|SIM8|BG9|SARA|LORA|RFM9|SX12|CYW|WL18|RF_Module", r"^(U|M|MOD)"),
    ("antenna", r"ANT|ANTENNA", r"^(AE|ANT|E)"),
    ("switching_regulator", r"LM259|LM267|MP15|MP23|TPS5|TPS6|TPS54|LMR|LT36|LT86|AP63|XL40|MC34063|BUCK|BOOST|VIPER|TOP2|TNY|LNK|UCC28|FLYBACK", r"^U"),
    ("crystal_oscillator", r"MHZ|KHZ|XTAL|CRYSTAL|OSC", r"^(Y|X|XT|OSC)"),
    ("esd_tvs", r"TVS|ESD|USBLC|PESD|SMBJ|SMAJ|SMCJ|P6KE|SP05|TPD|PRTR|CDSOT|SRV05", r"^(D|TVS|U)"),
    ("fuse", r"FUSE|PTC|POLYFUSE|^T\d|^F\d|\dA\b", r"^(F|PTC)"),
    ("varistor", r"MOV|VARISTOR|S\d+K\d+|275V|V\d+ZA", r"^(RV|VR|MOV)"),
    ("transformer", r"XFMR|TRANSFORMER|EE\d|EFD|EP\d", r"^(T|TR)"),
    ("optocoupler_isolator", r"PC817|TLP|LTV|EL817|ISO\d|ADUM|SI86|OPTO|6N13", r"^(U|OK|IC)"),
    ("common_mode_choke", r"CMC|CHOKE|COMMON", r"^(L|FL)"),
    ("ferrite", r"FERRITE|BLM|FB\b|MPZ", r"^(FB|L)"),
    ("inductor", r"UH\b|NH\b|MH\b|INDUCTOR", r"^L"),
    ("power_switch", r"MOSFET|IRF|IPD|BSC|AO\d|SI\d{4}|IGBT", r"^Q"),
    ("connector", r"", r"^(J|P|CN|X)\d"),
    ("relay", r"RELAY|G5|HF\d", r"^(K|RL)"),
    ("y_capacitor", r"\bY1\b|\bY2\b|Y-CAP|YCAP", r"^C"),
    ("x_capacitor", r"\bX1\b|\bX2\b|X-CAP|XCAP", r"^C"),
    ("battery", r"BATT|LIPO|LI-ION|CR20|18650", r"^(BT|BAT)"),
]


REF_ONLY = [("varistor", r"^(RV|MOV)\d"), ("esd_tvs", r"^TVS\d"), ("crystal_oscillator", r"^(Y|XT|XTAL)\d"),
            ("transformer", r"^(T|TR)\d"), ("fuse", r"^F\d"), ("antenna", r"^(AE|ANT)\d"), ("connector", r"^(J|P|CN)\d"),
            ("relay", r"^(K|RL)\d"), ("battery", r"^(BT|BAT)\d")]


def classify(comp):
    ref = (comp.get("ref") or "").upper()
    txt = f"{comp.get('value','')} {comp.get('footprint','')}".upper()
    hits = []
    if not txt.strip():
        # Fabrication data (Gerber) has reference designators only: classify by prefix, conservatively.
        return [cls for cls, rpat in REF_ONLY if re.search(rpat, ref)]
    for cls, vpat, rpat in CLASS_RULES:
        if re.search(rpat, ref) and (not vpat or re.search(vpat, txt)):
            hits.append(cls)
    return hits


def pad_shape(p):
    if p["w"] == 0 and p["h"] == 0:
        return None
    if abs(p["w"] - p["h"]) < 1e-6 and p.get("type") in ("PTH", "NPTH"):
        return Point(p["x"], p["y"]).buffer(p["w"] / 2, 16)
    r = box(p["x"] - p["w"] / 2, p["y"] - p["h"] / 2, p["x"] + p["w"] / 2, p["y"] + p["h"] / 2)
    return affinity.rotate(r, -(p.get("angle_deg") or 0), origin=(p["x"], p["y"]))


def is_copper_on(layers, layer):
    if not layers:
        return False
    for l in layers:
        if l == layer or l in ("*.Cu", "F&B.Cu") or (l.endswith(".Cu") and l == layer):
            return True
    return False


def build_copper(data):
    """Return {(net, layer): geometry} for all copper the file actually contains."""
    copper_layers = sorted({t["layer"] for t in data["tracks"]} | {l for z in data["zones"] for l in z["layers"] if l.endswith(".Cu")} | {"F.Cu", "B.Cu"})
    acc = defaultdict(list)
    for t in data["tracks"]:
        g = LineString([(t["x1"], t["y1"]), (t["x2"], t["y2"])]).buffer(t["width_mm"] / 2, 8) if (t["x1"], t["y1"]) != (t["x2"], t["y2"]) else Point(t["x1"], t["y1"]).buffer(t["width_mm"] / 2, 8)
        acc[(t["net"], t["layer"])].append(g)
    for v in data["vias"]:
        g = Point(v["x"], v["y"]).buffer(v["diameter_mm"] / 2, 16)
        for l in copper_layers:
            acc[(v["net"], l)].append(g)
    for c in data["components"]:
        for p in c["pads"]:
            g = pad_shape(p)
            if g is None or p.get("type") == "NPTH":
                continue
            lays = p.get("layers") or []
            if p.get("type") == "PTH" or any(l == "*.Cu" for l in lays):
                targets = copper_layers
            else:
                targets = [l for l in lays if l.endswith(".Cu")] or (["B.Cu"] if c.get("side") == "bottom" else ["F.Cu"])
            for l in targets:
                acc[(p["net"], l)].append(g)
    for z in data["zones"]:
        if z.get("is_keepout"):
            continue
        for l, polys in (z.get("filled_polygons") or {}).items():
            for pts in polys:
                if len(pts) >= 3:
                    pg = Polygon(pts)
                    if not pg.is_valid:
                        pg = pg.buffer(0)
                    acc[(z["net"], l)].append(pg)
    return {k: unary_union(v) for k, v in acc.items()}, copper_layers


def board_polygon(data):
    b = data["board"]
    polys = [Polygon(p) for p in b.get("outline_polygons") or [] if len(p) >= 3]
    if polys:
        return unary_union(polys), "outline polygon from file"
    if b.get("outline_bbox_mm"):
        x0, y0, x1, y1 = b["outline_bbox_mm"]
        return box(x0, y0, x1, y1), "bounding box of Edge.Cuts (outline polygon not available; cut-outs/slots not modelled)"
    return None, "no outline"


def ipc2221_current(width_mm, thickness_um, dT, external=True):
    """IPC-2221 (legacy chart fit). Conservative/approximate; IPC-2152 is the current method."""
    k = 0.048 if external else 0.024
    area_mil2 = (width_mm / 0.0254) * (thickness_um / 25.4)
    return k * (dT ** 0.44) * (area_mil2 ** 0.725)


class Findings:
    def __init__(self):
        self.items = []

    def add(self, sev, cat, loc, obs, req, impact, rec, verif, conf):
        fid = f"PCB-{len(self.items)+1:03d}"
        self.items.append({"id": fid, "severity": sev, "category": cat, "location": loc, "observation": obs,
                           "applicable_requirement": req, "compliance_impact": impact,
                           "engineering_recommendation": rec, "verification": verif, "confidence": conf})
        return fid


def fmt(p):
    return {"x": round(p.x, 3), "y": round(p.y, 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("board_json")
    ap.add_argument("-c", "--config")
    ap.add_argument("-o", "--output")
    ap.add_argument("--md")
    a = ap.parse_args()
    data = json.load(open(a.board_json))
    cfg = json.loads(json.dumps(DEFAULT_CFG))
    assumed = []
    if a.config:
        user = json.load(open(a.config))
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    else:
        assumed.append("No review config supplied: hazardous nets and isolation groups were guessed from net names. Confirm them before relying on the findings.")
    H = cfg["heuristics"]
    F = Findings()
    copper, layers = build_copper(data)
    outline, outline_src = board_polygon(data)
    nets = sorted({k[0] for k in copper})
    haz_re = [re.compile(p, re.I) for p in cfg["hazardous_net_patterns"]]
    hazardous = [n for n in nets if n and any(r.search(n) for r in haz_re)]
    power_re = [re.compile(p, re.I) for p in cfg["power_net_patterns"]]
    sw_re = [re.compile(p, re.I) for p in cfg["switch_node_patterns"]]

    # ---- isolation groups
    groups = {}
    if cfg["isolation_groups"]:
        for g, pats in cfg["isolation_groups"].items():
            rx = [re.compile(p, re.I) for p in pats]
            groups[g] = [n for n in nets if n and any(r.search(n) for r in rx)]
    elif hazardous:
        groups = {"assumed_hazardous": hazardous, "assumed_other": [n for n in nets if n and n not in hazardous]}
        assumed.append("Isolation groups assumed as 'hazardous-named nets' vs 'all other nets'. Real barriers (functional vs basic vs reinforced) must be defined by the reviewer.")

    # ---- component classes
    classes = defaultdict(list)
    for c in data["components"]:
        for k in classify(c):
            classes[k].append(c)
    comp_table = [{"ref": c["ref"], "value": c["value"], "footprint": c["footprint"], "classes": classify(c), "x": c["x"], "y": c["y"], "side": c.get("side")} for c in data["components"]]

    # ---- C10 unrouted
    un = (data.get("connectivity") or {}).get("unrouted_connections")
    if un:
        F.add("High", "electrical-design-rule", {"component": None, "net": None, "layer": None},
              f"{un} unrouted connection(s) reported by the KiCad connectivity engine.",
              "Design completeness (fabrication/electrical design rule, not a CE requirement in itself).",
              "An incomplete board cannot be tested or assessed; any test result would not represent the product.",
              "Complete routing or confirm intentional (e.g. net-ties, jumpers) and re-run DRC.",
              "Re-run scripts/run_drc.py and confirm zero unconnected items.", "Verified")

    # ---- C1 copper to edge
    if outline is not None:
        edge = outline.boundary
        rule = data["board"].get("design_rules", {}).get("copper_edge_clearance_mm")
        for (net, layer), g in sorted(copper.items()):
            if not net:
                continue
            d = g.distance(edge) if outline.contains(g.representative_point()) else 0.0
            if not outline.contains(g):
                d = 0.0
            pa, pb = nearest_points(g, edge)
            req = cfg["required_distances_mm"].get(f"edge:{net}") or cfg["required_distances_mm"].get("hazardous_to_edge") if net in hazardous else None
            if isinstance(req, (int, float)):
                req = {"value": float(req), "source": "reviewer-supplied value (no source recorded)"}
            if isinstance(req, dict) and req.get("value") is None:
                req = None
            if net in hazardous:
                if req:
                    ok = d >= req["value"]
                    if not ok:
                        F.add("Critical", "product-safety", {"net": net, "layer": layer, **fmt(pa)},
                              f"Hazardous-voltage copper on net {net} is {d:.2f} mm from the board edge; reviewer-required minimum is {req['value']} mm.",
                              req.get("source", "reviewer-supplied requirement"),
                              "Accessible board edge, mounting hardware or enclosure may come within the required distance of hazardous voltage.",
                              "Pull copper back from the edge or add a slot/insulating barrier; re-check against the enclosure drawing.",
                              "Measure on the assembled product; dielectric strength test per the product standard.", "Verified")
                elif d < H["hazard_edge_flag_mm"]:
                    F.add("High", "product-safety", {"net": net, "layer": layer, **fmt(pa)},
                          f"Hazardous-voltage copper on net {net} is {d:.2f} mm from the board edge ({outline_src}).",
                          "Clearance/creepage to accessible or earthed parts per the applicable safety standard (value not yet established).",
                          "Possible insufficient insulation to enclosure, fixings or user-accessible parts.",
                          "Establish the required distance (working voltage, OVC, pollution degree, material group, insulation grade) and confirm what sits at this edge in the enclosure.",
                          "Calculation against the standard's tables plus measurement on the assembly.", "Requires inspection")
            elif rule is not None and d < rule - 1e-6:
                F.add("Medium", "fabrication-design-rule", {"net": net, "layer": layer, **fmt(pa)},
                      f"Copper on {net} is {d:.2f} mm from the board edge, below the board's own copper-to-edge rule of {rule} mm.",
                      "Board design rule / fabricator capability.", "Risk of exposed copper after routing/V-scoring.",
                      "Move copper or adjust the rule with the fabricator.", "DRC", "Verified")

    # ---- C2 isolation spacing
    gnames = list(groups)
    for i in range(len(gnames)):
        for j in range(i + 1, len(gnames)):
            ga, gb = gnames[i], gnames[j]
            key = f"{ga}-{gb}"
            req = cfg["required_distances_mm"].get(key) or cfg["required_distances_mm"].get(f"{gb}-{ga}")
            best = None
            for layer in layers:
                A = unary_union([copper[(n, layer)] for n in groups[ga] if (n, layer) in copper])
                B = unary_union([copper[(n, layer)] for n in groups[gb] if (n, layer) in copper])
                if A.is_empty or B.is_empty:
                    continue
                d = A.distance(B)
                if best is None or d < best[0]:
                    pa, pb = nearest_points(A, B)
                    na = next((n for n in groups[ga] if (n, layer) in copper and copper[(n, layer)].distance(pa) < 1e-6), "?")
                    nb = next((n for n in groups[gb] if (n, layer) in copper and copper[(n, layer)].distance(pb) < 1e-6), "?")
                    best = (d, layer, pa, pb, na, nb)
            if best is None:
                continue
            d, layer, pa, pb, na, nb = best
            loc = {"net": f"{na} <-> {nb}", "layer": layer, **fmt(pa), "x2": round(pb.x, 3), "y2": round(pb.y, 3)}
            if req and req.get("creepage") is not None:
                need = max(req.get("creepage") or 0, req.get("clearance") or 0)
                if d < need:
                    F.add("Critical", "product-safety", loc,
                          f"Minimum same-layer copper spacing between isolation groups '{ga}' and '{gb}' is {d:.2f} mm; required (reviewer-supplied) creepage {req.get('creepage')} mm / clearance {req.get('clearance')} mm.",
                          req.get("source", "reviewer-supplied requirement"),
                          "Insulation across this barrier would not meet the stated requirement.",
                          "Increase spacing, add a routed slot (check slot width the standard credits), or move parts; re-verify creepage along all surface paths including under components.",
                          "Dielectric strength (hipot) test and creepage/clearance measurement per the product standard.", "Verified")
                else:
                    F.add("Informational", "product-safety", loc,
                          f"Minimum same-layer spacing between '{ga}' and '{gb}' is {d:.2f} mm, which meets the reviewer-supplied value; 3D paths, component bodies and slots were not modelled.",
                          req.get("source", "reviewer-supplied requirement"), "None identified on the PCB surface.",
                          "Confirm creepage under/around components (optocoupler, transformer) and inside the enclosure.",
                          "Physical measurement on the assembly.", "Probable")
            else:
                F.add("High", "product-safety", loc,
                      f"Minimum same-layer copper spacing between isolation groups '{ga}' and '{gb}' is {d:.2f} mm (nearest copper on {na} and {nb}).",
                      "Creepage and clearance for the insulation grade of this barrier per the applicable product safety standard (e.g. EN IEC 62368-1, EN 61010-1, EN 60335-1, EN 60204-1). Required value not yet established.",
                      "If this is a protective (basic/reinforced) barrier, the spacing may be insufficient; cannot be judged until the requirement is set.",
                      "Supply working voltage, peak/impulse voltage, OVC, pollution degree, material group (CTI), insulation grade and altitude, read the required values from the standard and re-run with required_distances_mm.",
                      "Creepage/clearance calculation sheet, then hipot test.", "Requires inspection")

    # ---- C3 track width vs current
    tk = cfg["copper_thickness_um"]; dT = cfg["allowed_temp_rise_C"]
    minw = defaultdict(lambda: (1e9, None))
    for t in data["tracks"]:
        if t["width_mm"] < minw[t["net"]][0]:
            minw[t["net"]] = (t["width_mm"], t)
    for net, (w, t) in sorted(minw.items()):
        if not net:
            continue
        ext = t["layer"] in ("F.Cu", "B.Cu")
        cap = ipc2221_current(w, tk["outer"] if ext else tk["inner"], dT, ext)
        cur = cfg["net_currents_A"].get(net)
        loc = {"net": net, "layer": t["layer"], "x": round((t["x1"] + t["x2"]) / 2, 3), "y": round((t["y1"] + t["y2"]) / 2, 3)}
        if cur is not None:
            if cur > cap:
                F.add("High", "thermal-power-integrity", loc,
                      f"Narrowest segment of {net} is {w:.2f} mm; IPC-2221 estimate ~{cap:.2f} A for {dT} °C rise at {tk['outer' if ext else 'inner']} µm copper, below the stated {cur} A.",
                      "Temperature limits of the product safety standard (heating test); IPC-2152 for trace sizing.",
                      "Excess temperature rise, possible failure of the heating test or fire-enclosure assumptions.",
                      "Widen the trace / add copper on another layer / use a pour; recompute with IPC-2152 including adjacent planes.",
                      "Thermal imaging under maximum load, then heating test.", "Probable")
        elif net in hazardous or any(r.search(net) for r in power_re):
            F.add("Medium" if net in hazardous and w < 0.5 else "Informational", "thermal-power-integrity", loc,
                  f"Power/hazardous net {net}: narrowest segment {w:.2f} mm (IPC-2221 estimate ~{cap:.2f} A at {dT} °C rise). Design current not supplied.",
                  "Trace sizing practice (IPC-2152); heating test of the product standard.",
                  "Cannot judge without the design current; fuse rating and fault current also matter for mains paths.",
                  "Provide the continuous and fault currents for this net (config net_currents_A).", "Calculation, then thermal test.", "Requires inspection")

    # ---- C5 crystals near edge
    if outline is not None:
        for c in classes["crystal_oscillator"]:
            d = Point(c["x"], c["y"]).distance(outline.boundary)
            if d < H["crystal_edge_mm"]:
                F.add("Medium", "emc-recommendation", {"component": c["ref"], **{"x": c["x"], "y": c["y"]}},
                      f"Crystal/oscillator {c['ref']} ({c['value'] or 'value unknown'}) is {d:.1f} mm from the board edge.",
                      "EMC design practice; radiated emission limits of the applicable emission standard (e.g. EN 55032 / EN IEC 61000-6-3/-4).",
                      "Edge placement increases fringing fields and coupling to cables/enclosure seams; raises radiated-emission risk and ESD susceptibility.",
                      "Move the crystal inboard next to the MCU, keep its traces short over unbroken ground, guard with ground copper and vias.",
                      "Near-field probe scan and pre-compliance radiated emission scan.", "Probable")

    # ---- C6 ESD/TVS near connectors
    comp_by_ref = {c["ref"]: c for c in data["components"]}
    prot = [c for c in data["components"] if set(classify(c)) & {"esd_tvs", "varistor"}]
    for c in classes["connector"]:
        cnets = {p["net"] for p in c["pads"] if p["net"] and not re.search(r"GND|PE|EARTH|SHIELD", p["net"], re.I)}
        if not cnets:
            continue
        guards = [(pd, Point(pd["x"], pd["y"]).distance(Point(c["x"], c["y"]))) for pd in prot if cnets & {p["net"] for p in pd["pads"]}]
        if not guards and not any(x.get("value") for x in data["components"]):
            F.add("Informational", "emc-recommendation", {"component": c["ref"], "net": ", ".join(sorted(cnets)), "x": c["x"], "y": c["y"]},
                  f"Cannot confirm transient protection on connector {c['ref']} ({', '.join(sorted(cnets))}): the source has no component values or part numbers.",
                  "Immunity: EN 61000-4-2 (ESD), -4-4 (EFT), -4-5 (surge) as called up by the applicable immunity standard.",
                  "Unknown until the BOM or schematic is reviewed.",
                  "Supply the BOM or schematic so protection parts can be identified.",
                  "BOM/schematic review.", "Requires inspection")
            continue
        if not guards:
            F.add("Medium", "emc-recommendation", {"component": c["ref"], "net": ", ".join(sorted(cnets)), "x": c["x"], "y": c["y"]},
                  f"No TVS/ESD/varistor device on the board shares a net with connector {c['ref']} ({', '.join(sorted(cnets))}).",
                  "Immunity: EN 61000-4-2 (ESD), -4-4 (EFT), -4-5 (surge) as called up by the applicable immunity standard.",
                  "External ports without protection are a common cause of ESD/surge test failures.",
                  "Confirm in the schematic whether protection exists elsewhere (e.g. inside a module or upstream); if not, add a suitably rated device at the connector.",
                  "Schematic review, then ESD/EFT/surge pre-compliance tests.", "Probable")
            continue
        for pd, d in guards:
            if d > H["esd_max_distance_mm"]:
                F.add("Medium", "emc-recommendation", {"component": f"{pd['ref']} / {c['ref']}", "x": pd["x"], "y": pd["y"]},
                      f"Protection device {pd['ref']} ({pd['value'] or 'value unknown'}) is {d:.1f} mm from connector {c['ref']} it protects.",
                      "EMC design practice for EN 61000-4-2/-4-4/-4-5 immunity.",
                      "Long trace between connector and clamp lets the transient couple into other circuitry before it is diverted.",
                      "Place the clamp at the connector with a short, low-inductance path to the chassis/ground reference.",
                      "ESD pre-compliance test at the connector (contact/air).", "Probable")

    # ---- C7 switching node
    swlen = defaultdict(float)
    for t in data["tracks"]:
        if any(r.search(t["net"] or "") for r in sw_re):
            swlen[t["net"]] += t["length_mm"]
    for net, L in swlen.items():
        if L > H["switch_node_length_mm"]:
            t = next(t for t in data["tracks"] if t["net"] == net)
            F.add("High", "emc-recommendation", {"net": net, "layer": t["layer"], "x": t["x1"], "y": t["y1"]},
                  f"Switching node {net} has {L:.1f} mm of routed track.",
                  "EMC design practice; conducted (EN 55032 / EN IEC 61000-6-3/-4, CISPR 11 where applicable) and radiated emission limits.",
                  "Long high-dv/dt nodes act as antennas and couple to neighbours; frequent cause of radiated emission failures.",
                  "Place the inductor/transformer and switch together, keep the SW node a short compact pour, minimise the hot loop (input cap–switch–diode/FET) area.",
                  "Near-field scan; conducted and radiated pre-compliance.", "Probable")

    # ---- C8 RF / antenna
    for c in classes["rf_module"] + classes["antenna"]:
        d_edge = Point(c["x"], c["y"]).distance(outline.boundary) if outline is not None else None
        near = []
        for (net, layer), g in copper.items():
            if any(p["net"] == net for p in c["pads"]):
                continue
            if g.distance(Point(c["x"], c["y"])) < H["antenna_copper_radius_mm"] and net:
                near.append(f"{net}@{layer}")
        F.add("Medium" if near else "Informational", "rf-design", {"component": c["ref"], "x": c["x"], "y": c["y"]},
              f"RF part {c['ref']} ({c['value'] or 'value unknown'}): centre {d_edge:.1f} mm from edge; foreign copper within {H['antenna_copper_radius_mm']} mm: {', '.join(sorted(near)[:8]) or 'none found'}.",
              "Module integration guide antenna keep-out; RED Art. 3(2) radio performance and Art. 3(1)(a) RF exposure assessment; module grant conditions.",
              "Copper or components in the antenna keep-out detune the antenna and can change radiated power/spurious emissions, invalidating reliance on module test data.",
              "Check the module datasheet keep-out drawing, place the antenna at the board edge with no copper on any layer beneath it, keep switching circuits away.",
              "Antenna return-loss/OTA check; RED radio tests on the final product configuration.", "Requires inspection")

    # ---- C9 ground reference
    area = outline.area if outline is not None else None
    gnd_cover = defaultdict(float)
    for (net, layer), g in copper.items():
        if re.search(r"GND|VSS|EARTH", net or "", re.I):
            gnd_cover[layer] += g.area
    if area:
        cov = {l: round(100 * a / area, 1) for l, a in gnd_cover.items()}
        if not any(v > 60 for v in cov.values()):
            F.add("Medium", "emc-recommendation", {"layer": ", ".join(sorted(cov)) or "none"},
                  f"No layer has a ground plane covering more than 60 % of the board (coverage by layer: {cov}).",
                  "EMC design practice (return-path control).",
                  "Signals without a continuous adjacent reference have large loop areas: higher emissions and lower immunity.",
                  "Provide a continuous ground plane under high-speed and switching circuits (4-layer stack-up or a solid bottom pour with stitching vias).",
                  "Review return paths of critical nets; pre-compliance emission scan.", "Probable")

    # ---- C11 differential pairs
    pairs = defaultdict(dict)
    for net in nets:
        m = re.match(r"(.*?)(_?)(DP|DN|P|N|\+|-)$", net or "")
        if m and m.group(1) and m.group(3) in ("DP", "DN", "P", "N"):
            base = m.group(1)
            pol = "P" if m.group(3) in ("DP", "P") else "N"
            if re.search(r"USB|ETH|LVDS|CAN|RS485|MIPI|HDMI|PCIE|TX|RX|D", base, re.I):
                pairs[base][pol] = net
    for base, pn in pairs.items():
        if "P" in pn and "N" in pn:
            lp = sum(t["length_mm"] for t in data["tracks"] if t["net"] == pn["P"])
            ln = sum(t["length_mm"] for t in data["tracks"] if t["net"] == pn["N"])
            if lp and ln:
                F.add("Low" if abs(lp - ln) > 1 else "Informational", "signal-integrity", {"net": f"{pn['P']}/{pn['N']}"},
                      f"Differential pair {base}: routed lengths {lp:.1f} mm / {ln:.1f} mm (mismatch {abs(lp-ln):.1f} mm).",
                      "Interface specification (e.g. USB 2.0 90 Ω differential) and EMC practice.",
                      "Skew converts differential to common-mode current, which radiates from cables.",
                      "Length-match and keep the pair over continuous ground; set an impedance-controlled stack-up with the fabricator.",
                      "Impedance coupon / TDR if needed; radiated emissions with cable attached.", "Probable")

    out = {"source": data.get("source"), "extraction_losses": data["extraction"].get("lost_information", []),
           "assumptions": assumed, "outline_basis": outline_src, "hazardous_nets": hazardous,
           "isolation_groups": groups, "component_classes": {k: [c["ref"] for c in v] for k, v in classes.items()},
           "component_table": comp_table, "findings": F.items,
           "disclaimer": "Automated geometric screening of design data. Not a laboratory result and not proof of conformity; a DRC/ERC pass is not CE compliance."}
    js = json.dumps(out, indent=1)
    if a.output:
        open(a.output, "w").write(js)
    if a.md:
        with open(a.md, "w") as fh:
            fh.write("| ID | Severity | Category | Location | Observation | Applicable requirement | Compliance impact | Engineering recommendation | Verification | Confidence |\n")
            fh.write("|---|---|---|---|---|---|---|---|---|---|\n")
            for f in F.items:
                loc = ", ".join(f"{k}={v}" for k, v in f["location"].items() if v not in (None, ""))
                row = [f["id"], f["severity"], f["category"], loc, f["observation"], f["applicable_requirement"], f["compliance_impact"],
                       f["engineering_recommendation"], f["verification"], f["confidence"]]
                fh.write("| " + " | ".join(str(x).replace("|", "/") for x in row) + " |\n")
            if assumed:
                fh.write("\n**Assumptions:** " + " ".join(assumed) + "\n")
            if out["extraction_losses"]:
                fh.write("\n**Information not available from the source:** " + "; ".join(out["extraction_losses"]) + "\n")
    if not a.output:
        print(js)
    else:
        sev = defaultdict(int)
        for f in F.items:
            sev[f["severity"]] += 1
        print(f"{a.output}: {len(F.items)} findings {dict(sev)}")


if __name__ == "__main__":
    main()
