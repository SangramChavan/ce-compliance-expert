#!/usr/bin/env python3
"""Run KiCad's DRC headless and summarise it as JSON.

Usage: python run_drc.py board.kicad_pcb -o drc.json [--report drc.rpt]

KiCad 7 has no `kicad-cli pcb drc`; this uses pcbnew.WriteDRCReport (KiCad >= 7).
On KiCad 8+ you may instead run `kicad-cli pcb drc --format json`. The board
file is loaded read-only and never saved. A clean DRC only means the layout
obeys its own rule set: it says nothing about creepage required by a safety
standard (unless those rules were entered and justified) and nothing about EMC.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, tempfile, sys

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("board"); ap.add_argument("-o", "--output"); ap.add_argument("--report")
    a = ap.parse_args()
    before = sha(a.board)
    rpt = a.report or tempfile.mktemp(suffix=".rpt")
    method = None
    if shutil.which("kicad-cli") and subprocess.run(["kicad-cli", "pcb", "drc", "--help"], capture_output=True).returncode == 0:
        method = "kicad-cli pcb drc"
        subprocess.run(["kicad-cli", "pcb", "drc", "--severity-all", "-o", rpt, a.board], check=False, capture_output=True)
    else:
        import pcbnew
        method = f"pcbnew.WriteDRCReport (KiCad {pcbnew.Version()})"
        # work on a temporary copy so nothing can ever be written next to the original
        tmpdir = tempfile.mkdtemp(); cp = os.path.join(tmpdir, os.path.basename(a.board)); shutil.copy2(a.board, cp)
        b = pcbnew.LoadBoard(cp)
        ok = pcbnew.WriteDRCReport(b, rpt, pcbnew.EDA_UNITS_MILLIMETRES, True)
        if not ok:
            sys.exit("WriteDRCReport failed")
    text = open(rpt, errors="replace").read()
    items, cur = [], None
    for line in text.splitlines():
        m = re.match(r"\[(\w+)\]:\s*(.*)", line)
        if m:
            cur = {"type": m.group(1), "message": m.group(2), "details": []}; items.append(cur); continue
        if cur is not None and line.strip():
            if line.strip().startswith(("**", "-", "@")) or "Rule:" in line or "@(" in line:
                cur["details"].append(line.strip())
    counts = {}
    for it in items: counts[it["type"]] = counts.get(it["type"], 0) + 1
    hdr = {k: v for k, v in re.findall(r"\*\* Found (\d+) (DRC violations|unconnected pads|Footprint errors)", text) and
           [(b_, int(a_)) for a_, b_ in re.findall(r"\*\* Found (\d+) (DRC violations|unconnected pads|Footprint errors)", text)]}
    out = {"board": os.path.abspath(a.board), "method": method, "summary": hdr, "counts_by_type": counts, "items": items,
           "source_unmodified": sha(a.board) == before,
           "note": "Fabrication/electrical design-rule result only. Not evidence of CE conformity."}
    js = json.dumps(out, indent=1)
    if a.output: open(a.output, "w").write(js); print(f"{a.output}: {hdr} types={counts}")
    else: print(js)

if __name__ == "__main__":
    main()
