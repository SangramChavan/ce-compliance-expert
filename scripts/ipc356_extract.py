#!/usr/bin/env python3
"""Parse an IPC-D-356(A) netlist (bare-board test file) into nets and test points.

Usage:
  python ipc356_extract.py board.ipc -o netlist.json [--apply-to gerber_canonical.json --out-board merged.json]

IPC-D-356 gives net names, reference designator/pin and pad position/size for every
test access point. It has no tracks, no copper geometry, no values. Its main use here
is to put net names onto a Gerber set that lacks X2 attributes (--apply-to): pads and
regions in the canonical Gerber JSON get the net of the 356 point at the same place.

Units: "P  UNITS CUST 0" = inch (0.0001 in, the default), "CUST 1" = mm (0.001 mm),
"CUST 2" = inch with degrees; "SI" = mm. Y in the file is as exported (KiCad writes the
Gerber/IPC frame, +Y up). Records 317 = through-hole, 327 = SMD, 367 = non-plated;
conductor (378) and adjacency records, if present, are counted but not used.
"""
import argparse, collections, hashlib, json, re, sys

REC = re.compile(r"^(?P<type>3[0-9]{2})(?P<net>.{14})(?P<pad>.{3})(?P<ref>.{6})(?P<dash>.)(?P<pin>.{4})(?P<mid>.)(?P<rest>.*)$")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("path"); ap.add_argument("-o", "--output")
    ap.add_argument("--apply-to"); ap.add_argument("--out-board"); ap.add_argument("--tol", type=float, default=0.15)
    a = ap.parse_args()
    raw = open(a.path, encoding="ascii", errors="replace").read().splitlines()
    h0 = hashlib.sha256(open(a.path, "rb").read()).hexdigest()
    scale, unit = 0.00254, "inch(0.0001)"  # default: 0.0001 in = 0.00254 mm
    counts = collections.Counter()
    points, notes = [], []
    for ln in raw:
        if ln.startswith("P "):
            if re.search(r"UNITS\s+CUST\s+1", ln) or re.search(r"UNITS\s+SI", ln):
                scale, unit = 0.001, "mm(0.001)"
            elif re.search(r"UNITS\s+CUST\s+[02]", ln):
                scale, unit = 0.00254, "inch(0.0001)"
            continue
        if ln.startswith("C ") or not ln.strip():
            continue
        if ln.startswith("999"):
            break
        counts[ln[:3]] += 1
        if ln[:3] not in ("317", "327", "367"):
            continue
        m = REC.match(ln.ljust(80))
        if not m:
            notes.append(f"unparsed line: {ln[:40]}")
            continue
        rest = ln[32:]
        xy = re.search(r"X([+-]?\d+)Y([+-]?\d+)", rest)
        size = re.search(r"X(\d{4})Y(\d{4})", rest[xy.end():]) if xy else None
        drill = re.search(r"D(\d{4})", ln[32:39])
        acc = re.search(r"A(\d\d)", rest)
        points.append({"record": ln[:3], "net": m.group("net").strip(), "ref": m.group("ref").strip(), "pin": m.group("pin").strip(),
                       "x": int(xy.group(1)) * scale if xy else None, "y": int(xy.group(2)) * scale if xy else None,
                       "w": int(size.group(1)) * scale if size else None, "h": int(size.group(2)) * scale if size else None,
                       "drill_mm": int(drill.group(1)) * scale if drill else None,
                       "access": acc.group(1) if acc else None, "plated": ln[:3] != "367"})
    nets = collections.defaultdict(list)
    for p in points:
        nets[p["net"]].append(f"{p['ref']}-{p['pin']}")
    out = {"source": {"path": a.path, "sha256": h0}, "units": unit, "record_counts": dict(counts), "points": points,
           "nets": {k: v for k, v in sorted(nets.items())}, "notes": notes,
           "lost_information": ["IPC-D-356 has no copper geometry, track widths, stack-up or component values"]}
    if a.apply_to:
        b = json.load(open(a.apply_to))
        hit = miss = 0
        for c in b.get("components", []):
            for pad in c.get("pads", []):
                cand = [p for p in points if abs(p["x"] - pad["x"]) < a.tol and abs(p["y"] - pad["y"]) < a.tol]
                if cand:
                    if not pad.get("net"):
                        pad["net"] = cand[0]["net"]
                    if c["ref"] in ("UNATTRIBUTED_FLASHES", "?") and cand[0]["ref"]:
                        pad["ipc356_ref"] = f"{cand[0]['ref']}-{cand[0]['pin']}"
                    hit += 1
                else:
                    miss += 1
        # regroup anonymous pads into components using the 356 ref/pin
        regroup = collections.defaultdict(list)
        # flashes on drill hits were taken for vias by gerber_inventory; 356 tells which are component PTH pads
        vias_kept = []
        for v in b.get("vias", []):
            cand = [p for p in points if abs(p["x"] - v["x"]) < a.tol and abs(p["y"] - v["y"]) < a.tol]
            if cand and cand[0]["ref"] and cand[0]["ref"].upper() != "VIA":
                regroup[cand[0]["ref"]].append({"number": cand[0]["pin"], "net": cand[0]["net"], "x": v["x"], "y": v["y"], "w": v["diameter_mm"],
                                                "h": v["diameter_mm"], "angle_deg": 0, "drill_mm": v["drill_mm"], "type": "PTH", "layers": ["F.Cu", "B.Cu"]})
                hit += 1
            else:
                vias_kept.append(v)
        b["vias"] = vias_kept
        keep = []
        for c in b.get("components", []):
            if c["ref"] in ("UNATTRIBUTED_FLASHES", "?"):
                for pad in c["pads"]:
                    if pad.get("ipc356_ref"):
                        ref, pin = pad["ipc356_ref"].rsplit("-", 1)
                        pad["number"] = pin
                        regroup[ref].append(pad)
                    else:
                        regroup["UNATTRIBUTED_FLASHES"].append(pad)
            else:
                keep.append(c)
        for ref, pads in regroup.items():
            keep.append({"ref": ref, "value": "", "footprint": "", "library": "", "side": "top" if pads[0]["layers"] == ["F.Cu"] else "bottom",
                         "x": sum(p["x"] for p in pads) / len(pads), "y": sum(p["y"] for p in pads) / len(pads), "rotation_deg": 0, "pads": pads, "fields": {}})
        b["components"] = keep
        # propagate nets to un-netted tracks through endpoint contact (pads, vias, netted tracks), same layer
        def touches(x, y, layer, w):
            for c in b["components"]:
                for pad in c["pads"]:
                    if pad.get("net") and layer in pad["layers"] and abs(pad["x"] - x) <= pad["w"] / 2 + w / 2 and abs(pad["y"] - y) <= pad["h"] / 2 + w / 2:
                        return pad["net"]
            for v in b.get("vias", []):
                if v.get("net") and (x - v["x"]) ** 2 + (y - v["y"]) ** 2 <= (v["diameter_mm"] / 2 + w / 2) ** 2:
                    return v["net"]
            for t in b["tracks"]:
                if t.get("net") and t["layer"] == layer:
                    for ex, ey in ((t["x1"], t["y1"]), (t["x2"], t["y2"])):
                        if (ex - x) ** 2 + (ey - y) ** 2 <= ((t["width_mm"] + w) / 2) ** 2:
                            return t["net"]
            return None
        for v in b.get("vias", []):
            if not v.get("net"):
                cand = [p for p in points if abs(p["x"] - v["x"]) < a.tol and abs(p["y"] - v["y"]) < a.tol]
                v["net"] = cand[0]["net"] if cand else ""
        changed, assigned = True, 0
        while changed:
            changed = False
            for t in b["tracks"]:
                if not t.get("net"):
                    n = touches(t["x1"], t["y1"], t["layer"], t["width_mm"]) or touches(t["x2"], t["y2"], t["layer"], t["width_mm"])
                    if n:
                        t["net"] = n; t["net_source"] = "propagated from IPC-D-356 pad by endpoint contact"; changed = True; assigned += 1
        out["tracks_netted_by_propagation"] = assigned
        out["tracks_without_net"] = sum(1 for t in b["tracks"] if not t.get("net"))
        try:
            from shapely.geometry import Point, Polygon
            for z in b.get("zones", []):
                if z.get("net"):
                    continue
                for layer, polys in (z.get("filled_polygons") or {}).items():
                    for poly in polys:
                        P = Polygon(poly)
                        inside = collections.Counter(p["net"] for p in points if P.contains(Point(p["x"], p["y"])))
                        if inside:
                            z["net"] = inside.most_common(1)[0][0]
                            z["net_source"] = "IPC-D-356 points inside the region"
        except ImportError:
            notes.append("shapely missing: region nets not assigned")
        b.setdefault("nets", [])
        b["nets"] = sorted(set(b["nets"]) | set(nets))
        b.setdefault("extraction", {}).setdefault("lost_information", []).append(
            f"nets added from IPC-D-356 by position match (tolerance {a.tol} mm): {hit} pads matched, {miss} not matched; track nets propagated by endpoint contact (mid-segment T-junctions are not detected)")
        out["applied"] = {"pads_matched": hit, "pads_unmatched": miss}
        if a.out_board:
            open(a.out_board, "w").write(json.dumps(b, indent=1))
    js = json.dumps(out, indent=1)
    if a.output:
        open(a.output, "w").write(js)
    else:
        print(js)
    print(f"{len(points)} test points, {len(nets)} nets, units {unit}", file=sys.stderr)


if __name__ == "__main__":
    main()
