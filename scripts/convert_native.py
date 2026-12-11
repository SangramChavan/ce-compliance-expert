#!/usr/bin/env python3
"""Convert a non-KiCad PCB file to a .kicad_pcb COPY using KiCad's own importers, so the
rest of the pipeline (kicad_extract.py, pcb_checks.py, run_drc.py, render_review.py) can run.

Usage (needs KiCad's pcbnew Python module, i.e. the system python3 that ships with KiCad):
  python3 convert_native.py <input> -o <outdir> [--plugin EAGLE|ALTIUM_DESIGNER|...]

Importers present in KiCad 7: EAGLE (XML .brd), ALTIUM_DESIGNER (.PcbDoc),
ALTIUM_CIRCUIT_STUDIO (.CSPcbDoc), ALTIUM_CIRCUIT_MAKER (.CMPcbDoc), CADSTAR_PCB_ARCHIVE
(.cpa), FABMASTER (Allegro FABMASTER ASCII export), PCAD (ASCII .pcb), GEDA_PCB.
Not available: EasyEDA (KiCad 8+ has one), OrCAD/Allegro native .brd, PADS (KiCad 9),
ODB++ and IPC-2581 import (use their own scripts).

The original is hashed before and after; the output and a conversion log are written
only to <outdir>. Importers are lossy: the log lists what to re-check by hand.
"""
import argparse, hashlib, json, os, shutil, sys

EXT = {".brd": "EAGLE", ".pcbdoc": "ALTIUM_DESIGNER", ".cspcbdoc": "ALTIUM_CIRCUIT_STUDIO", ".cmpcbdoc": "ALTIUM_CIRCUIT_MAKER",
       ".cpa": "CADSTAR_PCB_ARCHIVE", ".fab": "FABMASTER", ".txt": "FABMASTER", ".pcb": "PCAD"}
KNOWN_LOSSES = {
    "EAGLE": ["polygon pour priorities/thermal settings may differ; re-pour before trusting copper", "design rules (DRU) partly mapped", "library attributes (MPN) may not carry over"],
    "ALTIUM_DESIGNER": ["rules/classes partially mapped", "embedded 3D models and some region types may be dropped", "polygons may need re-pour; compare against Altium's own output"],
    "ALTIUM_CIRCUIT_STUDIO": ["as ALTIUM_DESIGNER"], "ALTIUM_CIRCUIT_MAKER": ["as ALTIUM_DESIGNER"],
    "CADSTAR_PCB_ARCHIVE": ["design rules and templates partially mapped"],
    "FABMASTER": ["FABMASTER is a text export: stack-up and rules depend on what was exported"],
    "PCAD": ["older format; check pads, polygons and text"],
}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def sniff(path):
    head = open(path, "rb").read(4096)
    ext = os.path.splitext(path)[1].lower()
    if head.startswith(bytes.fromhex("D0CF11E0A1B11AE1")):
        return {"brd": None}.get(ext, EXT.get(ext, "ALTIUM_DESIGNER"))
    if ext == ".brd":
        if b"<eagle" in head:
            return "EAGLE"
        return None  # binary EAGLE (<6) or Allegro .brd: no importer here
    return EXT.get(ext)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("input"); ap.add_argument("-o", "--outdir", required=True); ap.add_argument("--plugin")
    a = ap.parse_args()
    try:
        import pcbnew
    except ImportError:
        sys.exit("pcbnew module not available: run with the python3 that KiCad installs (e.g. /usr/bin/python3 on Ubuntu).")
    src = os.path.abspath(a.input)
    h0 = sha(src)
    plugin = a.plugin or sniff(src)
    log = {"source": src, "sha256": h0, "plugin": plugin, "kicad_version": pcbnew.GetBuildVersion(), "known_losses": KNOWN_LOSSES.get(plugin, [])}
    if not plugin or not hasattr(pcbnew.IO_MGR, plugin):
        log["result"] = "unsupported"
        log["note"] = ("No KiCad importer for this file. Binary EAGLE (<6.0) and Cadence Allegro .brd cannot be read here; "
                       "ask for an EAGLE XML/KiCad/ODB++/IPC-2581 export or Gerber X2 + IPC-D-356 + BOM.")
        print(json.dumps(log, indent=1)); sys.exit(2)
    os.makedirs(a.outdir, exist_ok=True)
    # Importers may write side files (the EAGLE importer writes a .kicad_dru next to its input),
    # so load a copy inside outdir and leave the original folder untouched.
    work = os.path.join(a.outdir, "_import_copy"); os.makedirs(work, exist_ok=True)
    shutil.copy2(src, work)
    before = set(os.listdir(os.path.dirname(src)))
    p = pcbnew.IO_MGR.PluginFind(getattr(pcbnew.IO_MGR, plugin))
    board = p.Load(os.path.join(work, os.path.basename(src)), None, None)
    out = os.path.join(a.outdir, os.path.splitext(os.path.basename(src))[0] + ".converted.kicad_pcb")
    log.update({"footprints": len(board.GetFootprints()), "tracks_and_vias": len(board.GetTracks()),
                "zones": board.GetAreaCount(), "nets": len([n for n in board.GetNetsByName().keys() if str(n)])})
    # BOARD.Save() segfaults in KiCad 7 when no project is loaded; IO_MGR.Save does not.
    pcbnew.IO_MGR.Save(pcbnew.IO_MGR.KICAD_SEXP, out, board)
    log.update({"result": "converted", "output": out, "source_unmodified": sha(src) == h0,
                "source_folder_unchanged": set(os.listdir(os.path.dirname(src))) == before,
                "side_files_written_by_importer": sorted(set(os.listdir(work)) - {os.path.basename(src)}),
                "next": "Run kicad_extract.py on the output; compare part count, net count and board size with the original tool before relying on findings."})
    open(os.path.join(a.outdir, "conversion_log.json"), "w").write(json.dumps(log, indent=1))
    print(json.dumps(log, indent=1), flush=True)
    os._exit(0)  # skip KiCad teardown, which can crash outside the GUI


if __name__ == "__main__":
    main()
