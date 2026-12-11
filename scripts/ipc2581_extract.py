#!/usr/bin/env python3
"""Read an IPC-2581 XML file into the canonical board JSON used by pcb_checks.py and render_review.py.

Usage:
  python ipc2581_extract.py board.xml -o board.json

Reads (namespace-agnostic): units, layers, stack-up, board profile polygon, packages and pins
(StandardPrimitiveRef -> RectCenter/Circle/Oval sizes), components (refDes, package, layer,
rotation, location, part), logical nets (PinRef), and Line features per net and layer.
Pad positions are computed from package pin location + component rotation/location
(bottom-side mirroring is applied for components on the BOTTOM layer).

Not read: arcs/polylines/contours inside LayerFeature (counted and reported as lost),
user-defined primitives, BOM section details, Avl/approved vendor data, drill spans.
Tested only on a hand-written synthetic file, not on CAD-generated IPC-2581: confirm
part count, net count and outline against the CAD tool before relying on it.
Coordinates stay in the file frame (+Y up).
"""
import argparse, collections, hashlib, json, math, re, sys
import xml.etree.ElementTree as ET

SCALE = {"MILLIMETER": 1.0, "MICRON": 0.001, "INCH": 25.4, "MILS": 0.0254}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def it(node, name):
    return [e for e in node.iter() if local(e.tag) == name]


def kids(node, name):
    return [e for e in node if local(e.tag) == name]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("path"); ap.add_argument("-o", "--output")
    a = ap.parse_args()
    h0 = hashlib.sha256(open(a.path, "rb").read()).hexdigest()
    root = ET.parse(a.path).getroot()
    if local(root.tag) != "IPC-2581":
        sys.exit("Not an IPC-2581 file (root element is %s)" % local(root.tag))
    units = (it(root, "CadHeader") or it(root, "DictionaryStandard") or [None])[0]
    u = SCALE.get((units.get("units") if units is not None else "MILLIMETER") or "MILLIMETER", 1.0)
    f = lambda v: float(v) * u if v is not None else None
    lost = []
    prim = {}
    for e in it(root, "EntryStandard"):
        shp = list(e)[0] if len(e) else None
        if shp is None:
            continue
        t = local(shp.tag)
        if t == "RectCenter":
            prim[e.get("id")] = (f(shp.get("width")), f(shp.get("height")))
        elif t == "Circle":
            prim[e.get("id")] = (f(shp.get("diameter")),) * 2
        elif t == "Oval":
            prim[e.get("id")] = (f(shp.get("width")), f(shp.get("height")))
        else:
            prim[e.get("id")] = (0.5, 0.5); lost.append(f"primitive {e.get('id')} ({t}) approximated as 0.5 mm square")
    layers = [{"name": l.get("name"), "function": l.get("layerFunction"), "side": l.get("side")} for l in it(root, "Layer")]
    sig = [l["name"] for l in layers if (l["function"] or "").upper() in ("SIGNAL", "CONDUCTOR", "PLANE", "MIXED", "POWER_GROUND")]
    lname = {}
    for l in layers:
        if l["name"] in sig:
            lname[l["name"]] = "F.Cu" if (l["side"] or "").upper() == "TOP" else ("B.Cu" if (l["side"] or "").upper() == "BOTTOM" else l["name"])
    stack = [{"layer": s.get("layerOrGroupRef"), "thickness_mm": f(s.get("thickness")), "sequence": s.get("sequence")} for s in it(root, "StackupLayer")]
    outline = []
    for prof in it(root, "Profile")[:1]:
        for poly in kids(prof, "Polygon"):
            pts = []
            for seg in poly:
                t = local(seg.tag)
                if t in ("PolyBegin", "PolyStepSegment"):
                    pts.append([f(seg.get("x")), f(seg.get("y"))])
                elif t == "PolyStepCurve":
                    pts.append([f(seg.get("x")), f(seg.get("y"))]); lost.append("profile arcs approximated by their end points")
            outline.append(pts)
    pkgs = {}
    for p in it(root, "Package"):
        pins = []
        for pin in kids(p, "Pin"):
            loc = kids(pin, "Location")
            ref = kids(pin, "StandardPrimitiveRef")
            w, h = prim.get(ref[0].get("id"), (0.5, 0.5)) if ref else (0.5, 0.5)
            pins.append({"number": pin.get("number"), "x": f(loc[0].get("x")) if loc else 0.0, "y": f(loc[0].get("y")) if loc else 0.0,
                         "w": w, "h": h, "type": "PTH" if (pin.get("type") or "").upper() == "THRU" else "SMD"})
        pkgs[p.get("name")] = pins
    pin_net = {}
    for n in it(root, "LogicalNet"):
        for pr in kids(n, "PinRef"):
            pin_net[(pr.get("componentRef"), pr.get("pin"))] = n.get("name")
    comps = []
    for c in it(root, "Component"):
        loc = kids(c, "Location"); xf = kids(c, "Xform")
        cx, cy = (f(loc[0].get("x")), f(loc[0].get("y"))) if loc else (0.0, 0.0)
        rot = float(xf[0].get("rotation") or 0) if xf else 0.0
        bottom = (c.get("layerRef") or "").upper().startswith("BOT")
        pads = []
        for pin in pkgs.get(c.get("packageRef"), []):
            px = -pin["x"] if bottom else pin["x"]
            r = math.radians(rot)
            x = cx + px * math.cos(r) - pin["y"] * math.sin(r)
            y = cy + px * math.sin(r) + pin["y"] * math.cos(r)
            w, h = (pin["h"], pin["w"]) if round(rot) % 180 == 90 else (pin["w"], pin["h"])
            pads.append({"number": pin["number"], "net": pin_net.get((c.get("refDes"), pin["number"]), ""), "x": round(x, 4), "y": round(y, 4),
                         "w": w, "h": h, "angle_deg": 0, "drill_mm": 0, "type": pin["type"],
                         "layers": ["F.Cu", "B.Cu"] if pin["type"] == "PTH" else (["B.Cu"] if bottom else ["F.Cu"])})
        comps.append({"ref": c.get("refDes"), "value": "", "footprint": c.get("packageRef"), "library": "", "side": "bottom" if bottom else "top",
                      "x": cx, "y": cy, "rotation_deg": rot, "pads": pads, "fields": {"part": c.get("part") or ""}})
    tracks, other = [], collections.Counter()
    for lf in it(root, "LayerFeature"):
        lay = lname.get(lf.get("layerRef"))
        if not lay:
            continue
        for st in kids(lf, "Set"):
            net = st.get("net") or ""
            for feat in st.iter():
                t = local(feat.tag)
                if t == "Line":
                    d = kids(feat, "LineDesc")
                    w = f(d[0].get("lineWidth")) if d else 0.1
                    x1, y1, x2, y2 = (f(feat.get(k)) for k in ("startX", "startY", "endX", "endY"))
                    tracks.append({"net": net, "layer": lay, "width_mm": w, "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                                   "length_mm": math.hypot(x2 - x1, y2 - y1)})
                elif t in ("Arc", "Polyline", "Contour", "Pad", "Hole", "SlotCavity"):
                    other[t] += 1
    if other:
        lost.append(f"LayerFeature elements not converted: {dict(other)}")
    lost += ["component values are not in the ECAD section (only part numbers if given)", "plane/region copper not converted unless given as Line features"]
    xs = [p[0] for poly in outline for p in poly]; ys = [p[1] for poly in outline for p in poly]
    out = {"source": {"path": a.path, "format": "IPC-2581", "sha256": h0, "unmodified": True, "coordinate_frame": "IPC-2581 frame, mm, +Y up", "y_up": True},
           "board": {"copper_layer_count": len(sig), "outline_polygons": outline, "outline_bbox_mm": [min(xs), min(ys), max(xs), max(ys)] if xs else None,
                     "stackup": stack, "design_rules": {}},
           "components": comps, "tracks": tracks, "vias": [], "zones": [], "nets": sorted(set(pin_net.values())),
           "connectivity": {"unrouted_connections": None},
           "extraction": {"backend": "ipc2581_extract (xml.etree)", "lost_information": lost}}
    out["source"]["unmodified"] = hashlib.sha256(open(a.path, "rb").read()).hexdigest() == h0
    js = json.dumps(out, indent=1)
    if a.output:
        open(a.output, "w").write(js)
    else:
        print(js)
    print(f"{len(comps)} components, {len(tracks)} tracks, {len(out['nets'])} nets, {len(sig)} signal layers", file=sys.stderr)


if __name__ == "__main__":
    main()
