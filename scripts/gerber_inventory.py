#!/usr/bin/env python3
"""Inventory a Gerber/Excellon fabrication set, and optionally convert copper to canonical JSON.

Usage:
  python gerber_inventory.py <gerber_dir_or_zip> -o inventory.json [--canonical board.json]

Uses gerbonara (layer identification, X2 attributes, Excellon) and cross-checks
each Gerber's extents with pygerber when it is installed. --canonical writes
the copper as tracks/pads/regions in the same schema as kicad_extract.py so
pcb_checks.py and render_review.py can run on fabrication data.

What a Gerber set cannot tell you (recorded in lost_information): schematic
intent, component values and part numbers, stack-up materials (unless a .gbrjob
is present), and nets (unless the files carry Gerber X2 .N attributes).
Coordinates stay in the Gerber frame (mm, +Y up).
"""
import argparse, glob, hashlib, json, os, sys, warnings
from collections import defaultdict

warnings.filterwarnings("ignore", category=SyntaxWarning)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def region_nets_from_text(path):
    """gerbonara 1.6 does not keep X2 object attributes on Region objects, so read
    the .N value active at each G36 (region start) directly from the file, in file order."""
    nets, cur = [], ""
    for line in open(path, errors="replace"):
        for stmt in line.replace("%", "\n").split("\n"):
            st = stmt.strip().rstrip("*")
            if st.startswith("TO.N,"):
                cur = st[5:].split(",")[0]
            elif st == "TD" or st.startswith("TD.N"):
                cur = ""
            elif st.startswith("G36"):
                nets.append(cur)
    return nets


PROTEL = {r".*\.(gtl|GTL)": "top copper", r".*\.(gbl|GBL)": "bottom copper", r".*\.(gts|GTS)": "top mask",
          r".*\.(gbs|GBS)": "bottom mask", r".*\.(gto|GTO)": "top silk", r".*\.(gbo|GBO)": "bottom silk",
          r".*\.(gtp|GTP)": "top paste", r".*\.(gbp|GBP)": "bottom paste", r".*\.(gm1|GM1|gko|GKO|gml|GML)": "mechanical outline",
          r".*\.(drl|DRL|xln|XLN|exc|EXC)": "drill unknown", r".*\.(gbrjob|ipc|IPC|txt|csv|json)": "ignore"}


def user_map(path):
    """--map file: JSON {"regex on file name": "top copper" | "inner_01 copper" | "mechanical outline" | "drill unknown" | "ignore"}"""
    return json.load(open(path)) if path else {}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("path"); ap.add_argument("-o", "--output"); ap.add_argument("--canonical"); ap.add_argument("--map", help="JSON file name->layer map for sets the auto-mapper cannot identify")
    a = ap.parse_args()
    from gerbonara import LayerStack
    from gerbonara.utils import MM
    files = sorted(glob.glob(os.path.join(a.path, "*"))) if os.path.isdir(a.path) else [a.path]
    hashes_before = {f: sha(f) for f in files if os.path.isfile(f)}
    mapping_note = None
    try:
        stack = LayerStack.open(a.path, overrides=user_map(a.map) or None)
    except ValueError as e:
        # Ambiguous names and no X2 file-function attributes: fall back to Protel/common extensions.
        stack = LayerStack.open(a.path, autoguess=False, overrides={**PROTEL, **user_map(a.map)})
        mapping_note = f"automatic layer identification failed ({str(e)[:80]}...); used file-extension map; confirm layer roles"
    inv = {"source": os.path.abspath(a.path), "generator": str(getattr(stack, "generator", "")), "layers": [], "drill": [], "job": None,
           "lost_information": []}
    if mapping_note:
        inv["lost_information"].append(mapping_note)
    x2_nets = set()
    canon = {"board": {"copper_layer_count": 0, "outline_polygons": [], "outline_bbox_mm": None, "stackup": [], "design_rules": {}},
             "components": [], "tracks": [], "vias": [], "zones": [], "connectivity": {"unrouted_connections": None}}
    comps = defaultdict(list)
    cu_names = {}
    for (side, use), layer in stack.graphic_layers.items():
        objs = list(layer.objects)
        types = defaultdict(int)
        widths = []
        for o in objs:
            types[type(o).__name__] += 1
            if type(o).__name__ == "Line":
                d = getattr(o.aperture, "diameter", None) or getattr(o.aperture, "equivalent_width", lambda u=None: None)(MM)
                if d: widths.append(o.aperture.unit.convert_to(MM, d) if hasattr(o.aperture.unit, "convert_to") else d)
            n = (getattr(o, "attrs", {}) or {}).get(".N") if isinstance(getattr(o, "attrs", {}), dict) else None
            if n: x2_nets.add(n[0])
        bb = layer.bounding_box(unit=MM)
        rec = {"side": side, "function": use, "file": os.path.basename(str(layer.original_path)) if getattr(layer, "original_path", None) else None,
               "objects": dict(types), "bbox_mm": bb, "min_line_width_mm": round(min(widths), 4) if widths else None}
        try:
            from pygerber.gerberx3.api.v2 import GerberFile
            info = GerberFile.from_file(str(layer.original_path)).parse().get_info()
            pb = ((float(info.min_x_mm), float(info.min_y_mm)), (float(info.max_x_mm), float(info.max_y_mm)))
            rec["pygerber_bbox_mm"] = pb
            rec["pygerber_max_difference_mm"] = round(max(abs(pb[i][j] - bb[i][j]) for i in range(2) for j in range(2)), 3)
            rec["pygerber_agrees"] = rec["pygerber_max_difference_mm"] < 0.05
        except Exception as e:
            rec["pygerber_bbox_mm"] = f"not checked: {e.__class__.__name__}: {str(e)[:120]}"
        inv["layers"].append(rec)
        if use == "copper":
            lname = {"top": "F.Cu", "bottom": "B.Cu"}.get(side, side)
            cu_names[(side, use)] = lname
            try:
                rnets = iter(region_nets_from_text(str(layer.original_path)))
            except Exception:
                rnets = iter([])
            for o in objs:
                t = type(o).__name__
                at = o.attrs if isinstance(getattr(o, "attrs", None), dict) else {}  # Region.attrs is not populated by gerbonara 1.6
                net = at.get(".N", ("",))[0]
                if t == "Line":
                    w = getattr(o.aperture, "diameter", None) or 0.1
                    canon["tracks"].append({"net": net, "layer": lname, "width_mm": w, "x1": o.x1, "y1": o.y1, "x2": o.x2, "y2": o.y2,
                                            "length_mm": ((o.x2 - o.x1) ** 2 + (o.y2 - o.y1) ** 2) ** 0.5, "kind": "gerber_line"})
                elif t == "Flash":
                    ap_ = o.aperture
                    w = getattr(ap_, "w", None) or getattr(ap_, "diameter", None) or 0.5
                    h = getattr(ap_, "h", None) or getattr(ap_, "diameter", None) or w
                    p = at.get(".P")
                    pad = {"number": p[1] if p else "", "net": net, "x": o.x, "y": o.y, "w": w, "h": h, "angle_deg": 0,
                           "drill_mm": 0, "type": "SMD", "layers": [lname]}
                    comps[p[0] if p else "?"].append(pad)
                elif t == "Region":
                    rnet = next(rnets, "")
                    if not getattr(o, "polarity_dark", True):
                        continue
                    net = net or rnet
                    pts = [list(pt) for pt in o.outline]
                    canon["zones"].append({"net": net, "layers": [lname], "is_keepout": False, "outline_bbox_mm": None,
                                           "filled_area_mm2": None, "filled_polygons": {lname: [pts]}, "is_filled": True})
    canon["board"]["copper_layer_count"] = len(cu_names)
    drill_hits = []
    for d in stack.drill_layers:
        tools = defaultdict(int)
        for o in d.objects:
            tl = getattr(o, "tool", None)
            if tl is not None:
                tools[round(tl.diameter, 3)] += 1
                drill_hits.append((o.x, o.y, tl.diameter))
                pass  # drill hits are reported in the inventory, not converted
        inv["drill"].append({"file": os.path.basename(str(getattr(d, "original_path", ""))), "plating": str(getattr(d, "plating_type", "unknown")),
                             "hits_by_diameter_mm": dict(sorted(tools.items())), "min_hole_mm": min(tools) if tools else None})
    if stack.outline is not None:
        ob = stack.outline.bounding_box(unit=MM)
        inv["outline_bbox_mm"] = ob
        inv["board_size_mm"] = [round(ob[1][0] - ob[0][0], 3), round(ob[1][1] - ob[0][1], 3)]
        canon["board"]["outline_bbox_mm"] = [ob[0][0], ob[0][1], ob[1][0], ob[1][1]]
        try:
            from shapely.geometry import LineString
            from shapely.ops import polygonize, unary_union
            segs = [LineString([(o.x1, o.y1), (o.x2, o.y2)]) for o in stack.outline.objects if type(o).__name__ == "Line"]
            polys = list(polygonize(unary_union(segs)))
            canon["board"]["outline_polygons"] = [[list(c) for c in pg.exterior.coords] for pg in polys]
            if any(type(o).__name__ == "Arc" for o in stack.outline.objects):
                inv["lost_information"].append("outline arcs approximated/ignored in polygon reconstruction; check bounding box")
            if not polys:
                inv["lost_information"].append("outline did not close into a polygon; bounding box only")
        except Exception as e:
            inv["lost_information"].append(f"outline polygon not reconstructed ({e.__class__.__name__}); bounding box used")
    for j in glob.glob(os.path.join(a.path, "*.gbrjob")) if os.path.isdir(a.path) else []:
        job = json.load(open(j))
        inv["job"] = {"file": os.path.basename(j), "general_specs": job.get("GeneralSpecs"), "design_rules": job.get("DesignRules"),
                      "material_stackup": job.get("MaterialStackup")}
        gs = job.get("GeneralSpecs", {})
        canon["board"]["thickness_mm"] = gs.get("BoardThickness")
        canon["board"]["stackup"] = job.get("MaterialStackup") or []
    for ref, pads in comps.items():
        if ref == "?":
            continue
        canon["components"].append({"ref": ref, "value": "", "footprint": "", "library": "", "side": "top" if pads[0]["layers"] == ["F.Cu"] else "bottom",
                                    "x": sum(p["x"] for p in pads) / len(pads), "y": sum(p["y"] for p in pads) / len(pads), "rotation_deg": 0, "pads": pads, "fields": {}})
    rest = []
    seen_vias = set()
    for pad in comps.get("?", []):
        hit = next((h for h in drill_hits if abs(h[0] - pad["x"]) < 0.01 and abs(h[1] - pad["y"]) < 0.01), None)
        if hit:
            key = (round(pad["x"], 3), round(pad["y"], 3))
            if key not in seen_vias:
                seen_vias.add(key)
                canon["vias"].append({"net": pad["net"], "x": pad["x"], "y": pad["y"], "diameter_mm": pad["w"], "drill_mm": hit[2], "layers": ["F.Cu", "B.Cu"]})
        else:
            rest.append(pad)
    comps["?"] = rest
    if comps.get("?"):
        canon["components"].append({"ref": "UNATTRIBUTED_FLASHES", "value": "", "footprint": "", "library": "", "side": "top", "x": 0, "y": 0, "rotation_deg": 0, "pads": comps["?"], "fields": {}})
    inv["x2_net_attributes"] = sorted(x2_nets)
    if not x2_nets:
        inv["lost_information"].append("no Gerber X2 net attributes: nets cannot be identified; isolation/spacing checks need a netlist (IPC-D-356) or the CAD source")
    if not inv["job"]:
        inv["lost_information"].append("no .gbrjob: stack-up, copper weight and board thickness unknown")
    inv["lost_information"] += ["component values, part numbers and schematic intent are not in Gerber data",
                                "PTH barrels and drill-only features are not modelled as copper in the canonical conversion",
                                "silkscreen/mask not used for safety assessment (copper only)"]
    inv["sources_unmodified"] = all(sha(f) == h for f, h in hashes_before.items())
    js = json.dumps(inv, indent=1, default=str)
    if a.output:
        open(a.output, "w").write(js)
    else:
        print(js)
    if a.canonical:
        canon["nets"] = sorted(x2_nets)
        canon["extraction"] = {"backend": "gerbonara", "tool_version": "gerbonara", "lost_information": inv["lost_information"]}
        canon["source"] = {"path": os.path.abspath(a.path), "format": "gerber", "unmodified": inv["sources_unmodified"],
                           "coordinate_frame": "Gerber frame, mm, +Y up", "y_up": True}
        open(a.canonical, "w").write(json.dumps(canon, indent=1, default=str))
    print(f"layers={len(inv['layers'])} drill_files={len(inv['drill'])} x2_nets={len(x2_nets)} job={'yes' if inv['job'] else 'no'}", file=sys.stderr)


if __name__ == "__main__":
    main()
