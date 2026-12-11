# EMC engineering review guide

Engineering heuristics, not legal text. Every item here is a **design heuristic** unless it says "requirement". Limits and test levels come from the applicable product/generic standard edition — never quote them from memory; ask for the standard edition or the lab report.

## 1. Classify the EMC environment first
| Question | Why |
|---|---|
| Residential/commercial/light-industrial vs industrial-only? | Decides Class B vs Class A emission and -6-1 vs -6-2 immunity (or product-family equivalents). |
| Ports: AC mains, DC power, signal/control (length > 3 m? > 30 m?), telecom/network, antenna | Port type decides which tests apply (surge and conducted RF apply by port and cable length in most standards). |
| Highest internal frequency / clock | Decides upper radiated emission measurement frequency in multimedia standards. |
| Radio inside? | Radio product: RED, EMC via EN 301 489-x plus non-radio parts via EMC standards. |
| Installation (fixed installation, large machine) | Fixed installations have different obligations (good engineering practice, documentation). |

## 2. Emission — where noise comes from
- **Switching converters:** hot loop (input cap–switch–diode/sync FET) area; switch node copper area; snubbers; spread spectrum; input filter (differential L-C, common-mode choke); output ripple.
- **Clocks and fast edges:** series termination near drivers; edge-rate control; routing over continuous reference plane; avoid clocks near board edge/connectors.
- **Cables are antennas:** common-mode current on cables dominates radiated emission below ~300 MHz. Filter or ground every cable at the entry point (CM choke, ferrite, filtered connector, shield bonded 360° to chassis).
- **Return paths:** every fast signal needs an unbroken return plane beneath it; plane splits/slots under traces create loop area. `pcb_checks.py` flags high-speed nets crossing plane gaps only where the layout data allows (heuristic).
- **Motors/relays/solenoids:** flyback/RC snubbers, contact suppression.

## 3. Immunity — where energy gets in
| Phenomenon | Typical entry | Design measures (heuristic) |
|---|---|---|
| ESD (contact/air) | exposed connectors, buttons, seams, displays | TVS/ESD diodes at connector pins with short path to chassis/ground; series R; guard rings; no sensitive traces at board edge; insulated enclosure creepage paths |
| Radiated RF field | cables, long traces, sensor inputs | filtering at ports, shielded cables, RC on analog inputs, firmware debouncing, ground planes |
| EFT/burst | AC/DC power and long signal lines | CM choke, Y-caps (safety-limited), MOV, ferrites, robust firmware/watchdog |
| Surge | AC mains, DC long lines, outdoor lines | MOV/GDT/TVS coordination, fuse/thermal fuse before MOV, creepage on surge path, series impedance; size by surge energy |
| Conducted RF (CS) | cables | same as radiated; CM filtering |
| Voltage dips/interruptions | AC input | bulk capacitance hold-up, brown-out detection, defined reset behaviour |
| Power-frequency magnetic field | Hall sensors, CRT-like, magnetics | layout/shielding |

Performance criteria (A/B/C) are defined in the standard; agree the **intended functional behaviour** with the user before testing (what "normal operation" means for this product).

## 4. Typical design-review checks (what the scripts can and cannot see)
| Check | Data needed | Script support |
|---|---|---|
| Protection device near each external connector | footprints + refdes/values + nets | `pcb_checks.py` ESD/transient heuristics (needs values; otherwise "cannot confirm") |
| Ground plane coverage per layer | zones/regions with nets | `pcb_checks.py` ground coverage (Gerber needs X2 or IPC-D-356) |
| Hot-loop area of SMPS | identifying switch, diode, caps | manual review; flagged as "Requires inspection" |
| Clock trace length / near edge | net names or user list | heuristic using net-name patterns; edit config |
| Stackup (signal adjacent to reference plane) | stackup from .kicad_pcb / .gbrjob / IPC-2581 | reported; judgement manual |
| Cable shield termination | mechanical drawings | not visible in PCB data — ask |

## 5. Pre-compliance test approach
1. Near-field probe scan + spectrum analyser (in-house) to find sources.
2. Conducted emission with LISN (in-house feasible; ~±3–6 dB vs accredited, heuristic).
3. ESD gun and EFT generator in-house if available; surge often lab-only.
4. Radiated emission pre-scan at a lab chamber (3 m/10 m) before the formal test.
5. Formal tests at an accredited lab (ISO/IEC 17025 with the standard in scope) — check scope on the accreditation certificate.

## 6. Common failure patterns (heuristic list)
- USB/Ethernet cable radiated emission from a missing CM choke or poor shield bond.
- DC-DC converter harmonics at 30–200 MHz from long switch-node traces.
- ESD resets from un-debounced reset line or floating unused pins.
- Surge failure from MOV without coordination or with insufficient creepage behind it.
- Class A product sold into residential use (warning missing).
