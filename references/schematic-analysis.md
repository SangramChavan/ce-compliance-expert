# Schematic review

## Tooling
- KiCad `.kicad_sch`: `scripts/sch_extract.py` runs `kicad-cli sch export netlist` on a temporary copy and parses the netlist. Tested on a synthetic schematic (2 components, 3 nets). Automated checks: unconnected connector pins, external-connector nets without a protection-class part (directly or behind one series element), missing MPN field.
- KiCad `.net` netlist: parsed directly.
- Schematic PDF: text extraction with `pdftotext` (poppler) if installed — gives refdes/values text only, no connectivity. Read the PDF visually page by page for topology; say that connectivity was not machine-checked.
- Altium `.SchDoc`, OrCAD `.dsn`/`.opj`, EAGLE `.sch`, EasyEDA JSON: **not parsed**. Ask for a PDF plus a netlist export (KiCad/Protel/OrCAD netlist or IPC-D-356) and the BOM.

## Review checklist (engineer-led)
**Power entry and protection**
- Fuse type/rating vs inrush and fault current; position (before MOV/filter)
- MOV/TVS ratings vs supply and surge level; thermal disconnect where the standard requires it
- X/Y capacitor classes and values (touch current limits); bleeder resistor for X-caps (discharge after unplug)
- Reverse-polarity protection on DC inputs; inrush limiting
- Hold-up and brown-out behaviour

**Isolation barriers**
- Every element crossing primary–secondary is a certified isolation part (transformer, opto/digital isolator, Y-cap) with the right insulation grade
- Feedback loop isolation; isolated gate drivers

**Interfaces (each external port)**
- ESD/TVS, series R, CM choke, filtering; cable shield connection
- Industrial I/O: 24 V tolerance, miswiring, inductive load clamping, surge for long lines
- RS-485/CAN: termination, bias, TVS rated for the bus, isolation if field wiring

**Digital/MCU**
- Reset and supervisory circuits; watchdog; brown-out
- Unused pins defined; boot strapping; crystals with correct load caps
- Debug/programming ports (cyber: locked in production?)

**Radio**
- Module reference design followed; antenna matching network; RF power configuration source (firmware)

**Battery**
- Protection IC (OV/UV/OC/SC/temperature), fuse, charger settings vs cell spec, NTC placement

**Safety functions (machinery)**
- E-stop circuit category, redundancy, monitoring; safety relay/PLC certified to required PL/SIL

Every finding uses the SKILL.md finding format with `SCH-xxx` IDs and confidence (most schematic findings are Probable or Requires inspection unless a datasheet confirms them).
