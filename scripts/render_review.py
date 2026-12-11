#!/usr/bin/env python3
"""Render review images from canonical board JSON, optionally annotated with findings.

Usage: python render_review.py board.json -f findings.json -o out_dir/

Produces PNGs: one per copper layer, placement view, power/hazard routing view,
isolation view and an annotated overview. Every marker is drawn at the
coordinates stored in the finding, which come from the board geometry, so an
image can never show a problem the data does not contain. Y axis is inverted
to match the CAD view (KiCad frame, +Y down).
"""
import argparse, json, os, re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon as MPoly
from matplotlib import transforms

SEV_COL = {"Critical": "#b00020", "High": "#e65100", "Medium": "#f9a825", "Low": "#1565c0", "Informational": "#607d8b"}


def base(ax, data, title):
    b = data["board"]
    for poly in b.get("outline_polygons") or []:
        ax.add_patch(MPoly(poly, closed=True, fill=False, ec="black", lw=1.2))
    if not b.get("outline_polygons") and b.get("outline_bbox_mm"):
        x0, y0, x1, y1 = b["outline_bbox_mm"]
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="black", lw=1.2, ls="--"))
    if b.get("outline_bbox_mm"):
        x0, y0, x1, y1 = b["outline_bbox_mm"]
        m = 0.06 * max(x1 - x0, y1 - y0)
        y_up = (data.get("source") or {}).get("y_up", False)
        ax.set_xlim(x0 - m, x1 + m)
        ax.set_ylim((y0 - m, y1 + m) if y_up else (y1 + m, y0 - m))
    y_up = (data.get("source") or {}).get("y_up", False)
    ax.set_aspect("equal"); ax.set_title(title, fontsize=10); ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm, +up, Gerber frame)" if y_up else "y (mm, +down, KiCad frame)")
    ax.grid(alpha=0.2)


def draw_copper(ax, data, layer, colour_fn, alpha=0.8):
    for z in data["zones"]:
        for l, polys in (z.get("filled_polygons") or {}).items():
            if l == layer:
                for p in polys:
                    if len(p) >= 3:
                        ax.add_patch(MPoly(p, closed=True, fc=colour_fn(z["net"]), ec="none", alpha=0.35))
    for t in data["tracks"]:
        if t["layer"] == layer:
            ax.plot([t["x1"], t["x2"]], [t["y1"], t["y2"]], color=colour_fn(t["net"]), lw=max(0.6, t["width_mm"] * 4), solid_capstyle="round", alpha=alpha)
    for c in data["components"]:
        for p in c["pads"]:
            lays = p.get("layers") or []
            on = p.get("type") == "PTH" or "*.Cu" in lays or layer in lays or (not lays and ((c.get("side") == "bottom") == (layer == "B.Cu")))
            if not on:
                continue
            if p.get("type") == "PTH":
                ax.add_patch(Circle((p["x"], p["y"]), p["w"] / 2, fc=colour_fn(p["net"]), ec="k", lw=0.3))
            else:
                r = Rectangle((p["x"] - p["w"] / 2, p["y"] - p["h"] / 2), p["w"], p["h"], fc=colour_fn(p["net"]), ec="k", lw=0.3)
                r.set_transform(transforms.Affine2D().rotate_deg_around(p["x"], p["y"], -(p.get("angle_deg") or 0)) + ax.transData)
                ax.add_patch(r)
    for v in data["vias"]:
        ax.add_patch(Circle((v["x"], v["y"]), v["diameter_mm"] / 2, fc=colour_fn(v["net"]), ec="k", lw=0.3))


def palette(nets):
    cmap = plt.get_cmap("tab20")
    return {n: cmap(i % 20) for i, n in enumerate(sorted(nets))}


def annotate(ax, findings):
    for f in findings:
        loc = f["location"]
        if "x" in loc and "y" in loc and loc["x"] is not None:
            col = SEV_COL.get(f["severity"], "k")
            ax.add_patch(Circle((loc["x"], loc["y"]), 1.6, fill=False, ec=col, lw=2))
            if "x2" in loc:
                ax.plot([loc["x"], loc["x2"]], [loc["y"], loc["y2"]], color=col, lw=2)
            ax.annotate(f["id"], (loc["x"], loc["y"]), xytext=(4, -4), textcoords="offset points", fontsize=7, color=col, weight="bold")


def save(fig, path):
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig); return path


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("board_json"); ap.add_argument("-f", "--findings"); ap.add_argument("-o", "--outdir", required=True)
    a = ap.parse_args()
    data = json.load(open(a.board_json))
    fnd = json.load(open(a.findings)) if a.findings else {"findings": [], "hazardous_nets": [], "isolation_groups": {}}
    os.makedirs(a.outdir, exist_ok=True)
    nets = {t["net"] for t in data["tracks"]} | {p["net"] for c in data["components"] for p in c["pads"]} | {z["net"] for z in data["zones"]}
    pal = palette(nets)
    layers = sorted({t["layer"] for t in data["tracks"]} | {l for z in data["zones"] for l in z["layers"] if l.endswith(".Cu")} | {"F.Cu", "B.Cu"})
    made = []
    for layer in layers:
        fig, ax = plt.subplots(figsize=(9, 7)); base(ax, data, f"Copper {layer} (colour = net)")
        draw_copper(ax, data, layer, lambda n: pal.get(n, "grey")); made.append(save(fig, os.path.join(a.outdir, f"layer_{layer.replace('.', '_')}.png")))
    # ground view
    fig, ax = plt.subplots(figsize=(9, 7)); base(ax, data, "Ground copper (all layers)")
    for layer in layers:
        draw_copper(ax, data, layer, lambda n: "#2e7d32" if re.search(r"GND|VSS|EARTH|PE", n or "", re.I) else (0, 0, 0, 0.05))
    made.append(save(fig, os.path.join(a.outdir, "ground_view.png")))
    # placement
    fig, ax = plt.subplots(figsize=(9, 7)); base(ax, data, "Component placement (pad extents)")
    for c in data["components"]:
        xs = [p["x"] for p in c["pads"]] or [c["x"]]; ys = [p["y"] for p in c["pads"]] or [c["y"]]
        ax.add_patch(Rectangle((min(xs) - 1, min(ys) - 1), max(xs) - min(xs) + 2, max(ys) - min(ys) + 2, fill=False, ec="#37474f", lw=0.8, ls="-" if c.get("side") != "bottom" else ":"))
        ax.text(c["x"], c["y"], c["ref"], fontsize=6, ha="center", va="center")
    made.append(save(fig, os.path.join(a.outdir, "placement.png")))
    # power / hazardous
    haz = set(fnd.get("hazardous_nets", []))
    pw = re.compile(r"^\+?\d+V|VIN|VBUS|VBAT|VCC|VDD|PWR|_\d+V|SEC_|SW", re.I)
    fig, ax = plt.subplots(figsize=(9, 7)); base(ax, data, "Power routing (red = hazardous-named nets, orange = power/switching nets)")
    for layer in layers:
        draw_copper(ax, data, layer, lambda n: "#c62828" if n in haz else ("#ef6c00" if pw.search(n or "") else (0, 0, 0, 0.06)))
    made.append(save(fig, os.path.join(a.outdir, "power_routing.png")))
    # isolation
    groups = fnd.get("isolation_groups") or {}
    gcol = {}
    cols = ["#c62828", "#1565c0", "#2e7d32", "#6a1b9a"]
    for i, (g, ns) in enumerate(groups.items()):
        for n in ns: gcol[n] = cols[i % len(cols)]
    fig, ax = plt.subplots(figsize=(9, 7)); base(ax, data, "Isolation groups: " + ", ".join(f"{g}={cols[i % 4]}" for i, g in enumerate(groups)))
    for layer in layers:
        draw_copper(ax, data, layer, lambda n: gcol.get(n, (0, 0, 0, 0.08)))
    annotate(ax, [f for f in fnd["findings"] if f["category"] == "product-safety"])
    made.append(save(fig, os.path.join(a.outdir, "isolation_view.png")))
    # annotated overview
    fig, ax = plt.subplots(figsize=(10, 8)); base(ax, data, "Annotated findings (marker = finding location from board data)")
    for layer in layers:
        draw_copper(ax, data, layer, lambda n: (0.5, 0.5, 0.5, 0.35))
    for c in data["components"]:
        ax.text(c["x"], c["y"], c["ref"], fontsize=5, ha="center", color="#263238")
    annotate(ax, fnd["findings"])
    made.append(save(fig, os.path.join(a.outdir, "annotated_findings.png")))
    print("\n".join(made))


if __name__ == "__main__":
    main()
