#!/usr/bin/env python3
"""Inventory an upload folder: identify each design file, hash it, and name the parse route.

Usage:  python file_intake.py <upload_dir> [-o manifest.json]

Read-only. The SHA-256 manifest lets later steps prove the originals were never
modified (re-run and compare). Format detection uses extension plus file
signature, because extensions collide (e.g. EAGLE .brd vs Allegro .brd).
"""
import argparse, hashlib, json, os, sys, zipfile

OLE_MAGIC = bytes.fromhex("D0CF11E0A1B11AE1")

# route: what the skill can actually do with the file (see references/file-format-matrix.md)
# route_status: tested-synthetic = parser run on a synthetic fixture in tests/ (KiCad-generated or hand-written);
# documented = route described but not run here; read = context only; unsupported = cannot be parsed here.
ROUTES = {
    "kicad_pcb": ("KiCad board", "scripts/kicad_extract.py (pcbnew or kiutils); kicad-cli exports; scripts/run_drc.py", "tested-synthetic"),
    "kicad_sch": ("KiCad schematic", "scripts/sch_extract.py (kicad-cli netlist export + parser)", "tested-synthetic"),
    "kicad_pro": ("KiCad project", "context only (net classes, rules)", "read"),
    "kicad_mod": ("KiCad footprint", "kiutils Footprint.from_file", "documented"),
    "kicad_sym": ("KiCad symbol library", "kiutils SymbolLib.from_file", "documented"),
    "eagle_xml_brd": ("EAGLE board (XML, v6+)", "scripts/convert_native.py --plugin EAGLE -> .kicad_pcb", "tested-synthetic"),
    "eagle_xml_sch": ("EAGLE schematic (XML)", "KiCad GUI import only (no CLI in KiCad 7); else ask for PDF + netlist", "documented"),
    "eagle_binary": ("EAGLE <=5 binary", "not parseable here; ask for EAGLE 6+ XML or Gerber/IPC-2581", "unsupported"),
    "allegro_brd": ("Allegro binary .brd", "not parseable here; ask for Fabmaster ASCII extract (.txt), IPC-2581 or ODB++", "unsupported"),
    "fabmaster": ("Allegro Fabmaster ASCII extract", "scripts/convert_native.py --plugin FABMASTER", "documented"),
    "altium_ole": ("Altium binary (PcbDoc/SchDoc/PcbLib/SchLib)", "scripts/convert_native.py --plugin ALTIUM_DESIGNER (PcbDoc only); SchDoc needs KiCad GUI or PDF+netlist", "documented"),
    "altium_ascii": ("Altium ASCII export", "not supported by KiCad importer; ask for binary PcbDoc or IPC-2581", "unsupported"),
    "altium_prj": ("Altium project (.PrjPcb, INI text)", "context only (lists documents)", "read"),
    "easyeda_json": ("EasyEDA Standard JSON", "KiCad 8+ importer only (not in KiCad 7 here); else Gerber/BOM/PnP export", "documented"),
    "easyeda_pro": ("EasyEDA Pro project (.epro zip)", "KiCad 8+ importer only; else Gerber/BOM/PnP export", "documented"),
    "orcad_dsn": ("OrCAD Capture .dsn/.opj", "no open parser; ask for PDF schematic + netlist (Allegro/Telesis) or EDIF", "unsupported"),
    "pads": ("PADS .pcb/.sch", "binary not parseable; ask for PADS ASCII (KiCad 9 importer) or IPC-2581/ODB++", "unsupported"),
    "pads_ascii": ("PADS ASCII", "KiCad 9+ importer only (not here)", "documented"),
    "gerber": ("Gerber RS-274X / X2", "scripts/gerber_inventory.py (gerbonara; pygerber cross-check)", "tested-synthetic"),
    "gerber_job": ("Gerber X2 job file (.gbrjob, JSON)", "scripts/gerber_inventory.py reads stack-up/thickness", "tested-synthetic"),
    "excellon": ("Excellon NC drill", "scripts/gerber_inventory.py (gerbonara)", "tested-synthetic"),
    "odbpp": ("ODB++ archive/folder", "no parser bundled; ask for IPC-2581 or Gerber X2 set", "documented"),
    "ipc2581": ("IPC-2581 XML", "scripts/ipc2581_extract.py", "tested-synthetic"),
    "ipc356": ("IPC-D-356 netlist", "scripts/ipc356_extract.py", "tested-synthetic"),
    "bom": ("BOM (CSV/XLSX)", "scripts/bom_check.py", "tested-synthetic"),
    "pnp": ("Pick-and-place / position file", "scripts/bom_check.py --pnp (cross-check refs)", "tested-synthetic"),
    "step": ("STEP 3D model", "header/entity inventory only (scripts/file_intake.py); no geometry analysis", "tested-inventory"),
    "pdf": ("PDF (schematic, datasheet, test report)", "pdftotext text extraction + visual reading; no netlist from PDF", "tested-text"),
    "image": ("Photo / drawing image", "visual inspection only; findings marked 'Requires inspection'", "read"),
    "other": ("Unrecognised", "ask the user what it is", "unsupported"),
}

GERBER_EXT = {".gbr", ".gtl", ".gbl", ".gts", ".gbs", ".gto", ".gbo", ".gtp", ".gbp", ".gm1", ".gko", ".g1", ".g2", ".g3", ".g4", ".gml", ".gd1", ".gg1"}
DRILL_EXT = {".drl", ".xln", ".exc", ".ncd", ".drd", ".txt"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def head(path, n=4096):
    with open(path, "rb") as fh:
        return fh.read(n)


def classify(path):
    ext = os.path.splitext(path)[1].lower()
    name = os.path.basename(path).lower()
    b = head(path)
    t = b.decode("latin-1", "replace")
    if b.startswith(OLE_MAGIC) and ext in {".pcbdoc", ".schdoc", ".pcblib", ".schlib"}:
        return "altium_ole"
    if ext in {".pcbdoc", ".schdoc"}:
        return "altium_ascii"
    if ext == ".prjpcb":
        return "altium_prj"
    if ext == ".kicad_pcb" or t.lstrip().startswith("(kicad_pcb"):
        return "kicad_pcb"
    if ext == ".kicad_sch":
        return "kicad_sch"
    if ext in {".kicad_pro", ".kicad_mod", ".kicad_sym"}:
        return ext[1:]
    if ext in {".brd", ".sch", ".lbr"}:
        if "<eagle" in t:
            return "eagle_xml_brd" if ext == ".brd" else "eagle_xml_sch"
        if ext == ".brd" and b[:4] in (b"\x10\x00\x00\x00",) :
            return "eagle_binary"
        if ext == ".brd":
            return "allegro_brd"
        return "eagle_binary"
    if ext in {".dsn", ".opj"}:
        return "orcad_dsn"
    if ext in {".pcb"}:
        return "pads_ascii" if t.startswith("!PADS") else "pads"
    if ext == ".asc" and t.startswith("!PADS"):
        return "pads_ascii"
    if ext == ".epro" and zipfile.is_zipfile(path):
        return "easyeda_pro"
    if ext == ".json" and ('"docType"' in t or '"editorVersion"' in t or '"head"' in t and 'easyeda' in t.lower()):
        return "easyeda_json"
    if ext == ".gbrjob":
        return "gerber_job"
    if ext == ".xml" and ("<IPC-2581" in t or "IPC-2581" in t[:600]):
        return "ipc2581"
    if ext in {".cvg", ".xml"} and "<IPC-2581" in t:
        return "ipc2581"
    if ext in {".ipc", ".d356"} or (t.startswith("C ") or t.startswith("P  JOB")) and "317" in t[:4096]:
        return "ipc356"
    if ext in {".tgz", ".tar", ".zip"} and "odb" in name:
        return "odbpp"
    if ext in GERBER_EXT or ("%FS" in t and ("%MO" in t or "G04" in t)):
        return "gerber"
    if ext in DRILL_EXT and ("M48" in t[:200]):
        return "excellon"
    if ext in {".step", ".stp"} or t.startswith("ISO-10303-21"):
        return "step"
    if ext == ".pdf":
        return "pdf"
    if ext in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}:
        return "image"
    if ext in {".csv", ".xlsx", ".xls", ".tsv"}:
        low = t.lower()
        if any(k in low for k in ("posx", "pos x", "mid x", "center-x", "rotation", "rot,")):
            return "pnp"
        return "bom"
    if "fabmaster" in t.lower()[:2000] or t.startswith("A!"):
        return "fabmaster"
    return "other"


def step_inventory(path):
    counts = {}
    with open(path, "r", errors="replace") as fh:
        for line in fh:
            if line.startswith("#") and "=" in line:
                ent = line.split("=", 1)[1].strip().split("(", 1)[0]
                counts[ent] = counts.get(ent, 0) + 1
    top = sorted(counts.items(), key=lambda kv: -kv[1])[:8]
    return {"entities_total": sum(counts.values()), "top_entities": top,
            "has_solids": any(k in counts for k in ("MANIFOLD_SOLID_BREP", "BREP_WITH_VOIDS"))}


def pdf_inventory(path):
    """Text-only look at a PDF using poppler's pdftotext/pdfinfo if installed. No connectivity is derived."""
    import re, shutil, subprocess
    if not shutil.which("pdftotext"):
        return {"text_extracted": False, "note": "pdftotext not installed; read the PDF visually"}
    try:
        txt = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, timeout=60).stdout
    except Exception as e:  # noqa
        return {"text_extracted": False, "note": f"pdftotext failed: {e}"}
    pages = None
    if shutil.which("pdfinfo"):
        info = subprocess.run(["pdfinfo", path], capture_output=True, text=True, timeout=30).stdout
        m = re.search(r"^Pages:\s+(\d+)", info, re.M)
        pages = int(m.group(1)) if m else None
    refs = sorted(set(re.findall(r"\b(?:R|C|L|D|Q|U|J|P|F|T|K|Y|X|RV|TP|SW|FB|AE|TVS)\d{1,4}\b", txt)))
    return {"text_extracted": bool(txt.strip()), "pages": pages, "characters": len(txt),
            "refdes_like_tokens": refs[:200],
            "note": "Text only. Connectivity is NOT derived from PDF; review the drawing visually and ask for a netlist."}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("upload_dir")
    ap.add_argument("-o", "--output")
    a = ap.parse_args()
    items = []
    for root, _, files in os.walk(a.upload_dir):
        for f in sorted(files):
            p = os.path.join(root, f)
            kind = classify(p)
            desc, route, status = ROUTES[kind]
            rec = {"path": os.path.relpath(p, a.upload_dir), "bytes": os.path.getsize(p), "sha256": sha256(p),
                   "detected": kind, "description": desc, "parse_route": route, "route_status": status}
            if kind == "step":
                rec["step_inventory"] = step_inventory(p)
            if kind == "pdf":
                rec["pdf_inventory"] = pdf_inventory(p)
            items.append(rec)
    out = {"upload_dir": os.path.abspath(a.upload_dir), "files": items,
           "note": "Hashes prove originals are untouched; re-run and compare before issuing any report."}
    js = json.dumps(out, indent=2)
    if a.output:
        open(a.output, "w").write(js)
    print(js if not a.output else f"manifest: {a.output} ({len(items)} files)")


if __name__ == "__main__":
    main()
