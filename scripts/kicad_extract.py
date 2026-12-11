#!/usr/bin/env python3
"""Extract a KiCad board (.kicad_pcb) into the skill's canonical JSON (schema: scripts/SCHEMA.md).

Usage:  python kicad_extract.py board.kicad_pcb -o board.json [--backend auto|pcbnew|kiutils]

Read-only on the source. Coordinates stay in KiCad's own frame (mm, Y grows
downward) so every finding can be traced to the original file. The pcbnew
backend (KiCad's Python module) is preferred: it resolves nets, pads and filled
zones exactly as KiCad does. The kiutils backend is a pure-Python fallback that
does not fill zones and approximates pad geometry; it records that loss.
"""
import argparse, hashlib, json, math, os, sys


def sha256(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def rot(dx, dy, deg):
    r = math.radians(deg)
    return dx * math.cos(r) + dy * math.sin(r), -dx * math.sin(r) + dy * math.cos(r)


# ----------------------------------------------------------------- pcbnew backend
def extract_pcbnew(path):
    import pcbnew
    TO = pcbnew.ToMM
    b = pcbnew.LoadBoard(path)
    b.BuildConnectivity()
    ds = b.GetDesignSettings()
    out = {"extraction": {"backend": "pcbnew", "tool_version": pcbnew.Version(), "lost_information": []}}
    # outline
    ps = pcbnew.SHAPE_POLY_SET()
    outline = []
    try:
        ok = b.GetBoardPolygonOutlines(ps)
        for i in range(ps.OutlineCount()):
            ch = ps.Outline(i)
            outline.append([[TO(ch.CPoint(k).x), TO(ch.CPoint(k).y)] for k in range(ch.PointCount())])
    except Exception as e:  # pragma: no cover
        out["extraction"]["lost_information"].append(f"board outline polygon unavailable: {e}")
    bb = b.GetBoardEdgesBoundingBox()
    stack = []
    try:
        for it in ds.GetStackupDescriptor().GetList():
            stack.append({"name": it.GetLayerName(), "type": it.GetTypeName(),
                          "thickness_mm": TO(it.GetThickness()), "material": it.GetMaterial(),
                          "epsilon_r": it.GetEpsilonR() if hasattr(it, "GetEpsilonR") else None})
    except Exception as e:
        out["extraction"]["lost_information"].append(f"stack-up not readable: {e}")
    if not stack:
        out["extraction"]["lost_information"].append("no explicit stack-up in file; copper weight and dielectric unknown")
    out["board"] = {
        "copper_layer_count": b.GetCopperLayerCount(),
        "thickness_mm": TO(ds.GetBoardThickness()),
        "outline_bbox_mm": [TO(bb.GetX()), TO(bb.GetY()), TO(bb.GetRight()), TO(bb.GetBottom())],
        "outline_polygons": outline,
        "stackup": stack,
        "design_rules": {"min_clearance_mm": TO(ds.m_MinClearance), "min_track_mm": TO(ds.m_TrackMinWidth),
                          "copper_edge_clearance_mm": TO(ds.m_CopperEdgeClearance), "min_hole_mm": TO(ds.m_MinThroughDrill)},
    }
    comps = []
    for f in b.GetFootprints():
        pads = []
        for p in f.Pads():
            sz = p.GetSize(); dr = p.GetDrillSize()
            pads.append({"number": p.GetNumber(), "net": p.GetNetname(), "x": TO(p.GetPosition().x), "y": TO(p.GetPosition().y),
                         "w": TO(sz.x), "h": TO(sz.y), "angle_deg": p.GetOrientationDegrees(),
                         "drill_mm": TO(dr.x) if dr.x else 0.0,
                         "type": {0: "PTH", 1: "SMD", 2: "CONN", 3: "NPTH"}.get(p.GetAttribute(), str(p.GetAttribute())),
                         "layers": [n for n in [p.GetLayerName()]]})
        comps.append({"ref": f.GetReference(), "value": f.GetValue(), "footprint": f.GetFPID().GetUniStringLibItemName(),
                      "library": f.GetFPID().GetUniStringLibNickname(),
                      "side": "bottom" if f.IsFlipped() else "top", "x": TO(f.GetPosition().x), "y": TO(f.GetPosition().y),
                      "rotation_deg": f.GetOrientationDegrees(), "pads": pads,
                      "fields": {k: str(v) for k, v in (f.GetFieldsText().items() if hasattr(f, "GetFieldsText") else [])}})
    tracks, vias = [], []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vias.append({"net": t.GetNetname(), "x": TO(t.GetPosition().x), "y": TO(t.GetPosition().y),
                         "diameter_mm": TO(t.GetWidth()), "drill_mm": TO(t.GetDrillValue()),
                         "layers": [b.GetLayerName(t.TopLayer()), b.GetLayerName(t.BottomLayer())]})
        else:
            s, e = t.GetStart(), t.GetEnd()
            tracks.append({"net": t.GetNetname(), "layer": t.GetLayerName(), "width_mm": TO(t.GetWidth()),
                           "x1": TO(s.x), "y1": TO(s.y), "x2": TO(e.x), "y2": TO(e.y),
                           "length_mm": TO(t.GetLength()), "kind": t.GetClass()})
    zones = []
    for z in b.Zones():
        layers = [b.GetLayerName(l) for l in z.GetLayerSet().Seq()]
        filled = {}
        try:
            z.CalculateFilledArea()
            for lid in z.GetLayerSet().Seq():
                fp = z.GetFilledPolysList(lid)
                polys = []
                for i in range(fp.OutlineCount()):
                    ch = fp.Outline(i)
                    polys.append([[TO(ch.CPoint(k).x), TO(ch.CPoint(k).y)] for k in range(ch.PointCount())])
                filled[b.GetLayerName(lid)] = polys
        except Exception as e:
            out["extraction"]["lost_information"].append(f"zone {z.GetNetname()} fill polygons unavailable: {e}")
        obb = z.Outline().BBox()
        zones.append({"net": z.GetNetname(), "layers": layers, "is_keepout": bool(z.GetIsRuleArea()),
                      "outline_bbox_mm": [TO(obb.GetX()), TO(obb.GetY()), TO(obb.GetRight()), TO(obb.GetBottom())],
                      "filled_area_mm2": z.GetFilledArea() / 1e12 if hasattr(z, "GetFilledArea") else None,
                      "filled_polygons": filled, "is_filled": bool(z.IsFilled())})
        if not z.IsFilled() and not z.GetIsRuleArea():
            out["extraction"]["lost_information"].append(f"zone on {z.GetNetname()} is not filled in the file; refill in KiCad before relying on plane analysis")
    con = b.GetConnectivity()
    try:
        unrouted = con.GetUnconnectedCount(False)
    except TypeError:
        unrouted = con.GetUnconnectedCount()
    out.update({"components": comps, "tracks": tracks, "vias": vias, "zones": zones,
                "nets": sorted({str(n) for n in b.GetNetsByName().keys() if str(n)}),
                "connectivity": {"unrouted_connections": unrouted}})
    return out


# ----------------------------------------------------------------- kiutils backend
def extract_kiutils(path):
    from kiutils.board import Board
    bd = Board().from_file(path)
    out = {"extraction": {"backend": "kiutils", "tool_version": "kiutils", "lost_information": [
        "kiutils backend: zones not refilled (uses fill polygons stored in file if present)",
        "pad geometry approximated as rotated rectangles/circles; custom pad shapes not modelled",
        "no connectivity solver: unrouted connections not computed"]}}
    nets = {n.number: n.name for n in bd.nets}
    xs, ys, segs = [], [], []
    for g in bd.graphicItems:
        if getattr(g, "layer", None) == "Edge.Cuts":
            for attr in ("start", "end", "center", "mid"):
                pt = getattr(g, attr, None)
                if pt is not None:
                    xs.append(pt.X); ys.append(pt.Y)
            if hasattr(g, "start") and hasattr(g, "end") and g.start and g.end:
                segs.append([[g.start.X, g.start.Y], [g.end.X, g.end.Y]])
    stack = []
    st = getattr(bd.setup, "stackup", None)
    if st:
        for l in st.layers:
            stack.append({"name": l.name, "type": l.type, "thickness_mm": l.thickness, "material": l.material, "epsilon_r": l.epsilonR})
    else:
        out["extraction"]["lost_information"].append("no explicit stack-up in file; copper weight and dielectric unknown")
    copper = [l for l in bd.layers if l.name.endswith(".Cu")]
    out["board"] = {"copper_layer_count": len(copper), "thickness_mm": bd.general.thickness,
                    "outline_bbox_mm": [min(xs), min(ys), max(xs), max(ys)] if xs else None,
                    "outline_segments": segs, "outline_polygons": [], "stackup": stack, "design_rules": {}}
    comps = []
    for f in bd.footprints:
        ref = next((p.value for p in f.properties if getattr(p, "key", "") == "Reference"), None) if isinstance(f.properties, list) else f.properties.get("Reference")
        val = next((p.value for p in f.properties if getattr(p, "key", "") == "Value"), None) if isinstance(f.properties, list) else f.properties.get("Value")
        if ref is None:  # KiCad 7 stores ref/value as fp_text
            for t in f.graphicItems:
                if getattr(t, "type", None) == "reference": ref = t.text
                if getattr(t, "type", None) == "value": val = t.text
        ang = f.position.angle or 0
        pads = []
        for p in f.pads:
            dx, dy = rot(p.position.X, p.position.Y, ang)
            pads.append({"number": p.number, "net": p.net.name if p.net else "", "x": f.position.X + dx, "y": f.position.Y + dy,
                         "w": p.size.X, "h": p.size.Y, "angle_deg": (p.position.angle or 0),
                         "drill_mm": (p.drill.diameter if p.drill else 0.0) or 0.0,
                         "type": {"thru_hole": "PTH", "smd": "SMD", "np_thru_hole": "NPTH", "connect": "CONN"}.get(p.type, p.type),
                         "layers": p.layers})
        comps.append({"ref": ref, "value": val, "footprint": f.entryName, "library": f.libraryNickname,
                      "side": "bottom" if f.layer.startswith("B.") else "top", "x": f.position.X, "y": f.position.Y,
                      "rotation_deg": ang, "pads": pads, "fields": {}})
    tracks, vias = [], []
    for t in bd.traceItems:
        cls = type(t).__name__
        if cls == "Via":
            vias.append({"net": nets.get(t.net, ""), "x": t.position.X, "y": t.position.Y, "diameter_mm": t.size, "drill_mm": t.drill, "layers": t.layers})
        elif cls == "Segment":
            L = math.hypot(t.end.X - t.start.X, t.end.Y - t.start.Y)
            tracks.append({"net": nets.get(t.net, ""), "layer": t.layer, "width_mm": t.width, "x1": t.start.X, "y1": t.start.Y,
                           "x2": t.end.X, "y2": t.end.Y, "length_mm": L, "kind": "PCB_TRACK"})
        else:
            out["extraction"]["lost_information"].append(f"track item type {cls} not modelled (arcs approximated as missing)")
    zones = []
    for z in bd.zones:
        filled = {}
        for fp in (z.filledPolygons or []):
            filled.setdefault(fp.layer, []).append([[c.X, c.Y] for c in fp.coordinates])
        pts = [[c.X, c.Y] for poly in z.polygons for c in poly.coordinates]
        zones.append({"net": z.netName, "layers": z.layers or ([z.layer] if getattr(z, "layer", None) else []),
                      "is_keepout": z.keepoutSettings is not None,
                      "outline_bbox_mm": [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)] if pts else None,
                      "filled_area_mm2": None, "filled_polygons": filled, "is_filled": bool(filled)})
    out.update({"components": comps, "tracks": tracks, "vias": vias, "zones": zones,
                "nets": sorted(n for n in nets.values() if n), "connectivity": {"unrouted_connections": None}})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("board")
    ap.add_argument("-o", "--output")
    ap.add_argument("--backend", default="auto", choices=["auto", "pcbnew", "kiutils"])
    a = ap.parse_args()
    before = sha256(a.board)
    data = None
    if a.backend in ("auto", "pcbnew"):
        try:
            data = extract_pcbnew(a.board)
        except ImportError:
            if a.backend == "pcbnew":
                sys.exit("pcbnew module not available; install KiCad or use --backend kiutils")
    if data is None:
        data = extract_kiutils(a.board)
    after = sha256(a.board)
    data["source"] = {"path": os.path.abspath(a.board), "format": "kicad_pcb", "sha256": before,
                      "unmodified": before == after, "coordinate_frame": "KiCad board frame, mm, +Y down"}
    js = json.dumps(data, indent=1)
    if a.output:
        open(a.output, "w").write(js)
        print(f"{a.output}: {len(data['components'])} components, {len(data['tracks'])} track segments, "
              f"{len(data['vias'])} vias, {len(data['zones'])} zones, backend={data['extraction']['backend']}")
    else:
        print(js)


if __name__ == "__main__":
    main()
