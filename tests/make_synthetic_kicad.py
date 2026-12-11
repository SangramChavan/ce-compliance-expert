#!/usr/bin/env python3
"""Generate a SYNTHETIC KiCad 7 board used only to validate the parsing workflow.

The design is fictitious and deliberately contains layout problems (narrow mains
track, copper close to the board edge, tight primary/secondary spacing, ESD
diode far from its connector, crystal at the board edge) so the analysis scripts
have something to find. It is NOT a reference design. Requires KiCad's pcbnew
Python module (tested with KiCad 7.0.11).
"""
import sys, os, json
import pcbnew

MM = pcbnew.FromMM
out_dir = sys.argv[1]
os.makedirs(out_dir, exist_ok=True)
board = pcbnew.BOARD()
board.SetCopperLayerCount(2)

def net(name):
    n = board.FindNet(name)
    if n is None:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
    return n

def line(layer, x1, y1, x2, y2, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(MM(x1), MM(y1)))
    s.SetEnd(pcbnew.VECTOR2I(MM(x2), MM(y2)))
    s.SetLayer(layer); s.SetWidth(MM(w)); board.Add(s)

# 80 x 60 mm outline
for a in [(0,0,80,0),(80,0,80,60),(80,60,0,60),(0,60,0,0)]:
    line(pcbnew.Edge_Cuts, *a)

def fp(ref, value, fpname, x, y, pads):
    """pads: list of (number, netname, dx, dy, w, h, tht)"""
    f = pcbnew.FOOTPRINT(board)
    f.SetReference(ref); f.SetValue(value)
    f.SetFPID(pcbnew.LIB_ID("Synthetic", fpname))
    f.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    board.Add(f)
    for num, netname, dx, dy, w, h, tht in pads:
        p = pcbnew.PAD(f)
        p.SetNumber(str(num))
        p.SetSize(pcbnew.VECTOR2I(MM(w), MM(h)))
        if tht:
            p.SetAttribute(pcbnew.PAD_ATTRIB_PTH); p.SetDrillSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0)))
            p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        else:
            p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetLayerSet(pcbnew.PAD.SMDMask()); p.SetShape(pcbnew.PAD_SHAPE_RECT)
        p.SetNet(net(netname))
        f.Add(p)
        if hasattr(p, "SetPos0"):
            p.SetPos0(pcbnew.VECTOR2I(MM(dx), MM(dy)))
        p.SetPosition(pcbnew.VECTOR2I(MM(x+dx), MM(y+dy)))
    return f

# --- mains input side (primary) ---
fp("J1", "230VAC_IN", "TerminalBlock_3P_5.08mm", 4, 15, [(1,"AC_L",0,-5.08,2,2,1),(2,"AC_N",0,0,2,2,1),(3,"PE",0,5.08,2,2,1)])
fp("F1", "T2A 250V", "Fuse_5x20", 12, 10, [(1,"AC_L",-3,0,2,2,1),(2,"AC_L_F",3,0,2,2,1)])
fp("RV1", "MOV 275VAC", "Varistor_D7mm", 20, 15, [(1,"AC_L_F",0,-2.5,1.8,1.8,1),(2,"AC_N",0,2.5,1.8,1.8,1)])
fp("BR1", "MB6S", "SOIC-4_bridge", 26, 15, [(1,"AC_L_F",-2,-1.5,1,1,0),(2,"AC_N",-2,1.5,1,1,0),(3,"HV_DC+",2,-1.5,1,1,0),(4,"HV_GND",2,1.5,1,1,0)])
fp("T1", "EE16 flyback xfmr", "Transformer_EE16", 38, 15, [(1,"HV_DC+",-5,-3,1.6,1.6,1),(2,"SW_PRI",-5,3,1.6,1.6,1),(3,"SEC_24V",5,-3,1.6,1.6,1),(4,"GND",5,3,1.6,1.6,1)])
fp("U3", "PC817", "SMD-4_optocoupler", 38, 26, [(1,"FB_PRI",-2.5,-1.27,1.2,0.8,0),(2,"HV_GND",-2.5,1.27,1.2,0.8,0),(3,"FB_SEC",2.5,-1.27,1.2,0.8,0),(4,"GND",2.5,1.27,1.2,0.8,0)])
# --- secondary / logic side ---
fp("U1", "LM2596S-5.0", "TO-263-5", 52, 15, [(1,"SEC_24V",-3.4,-2,1,1.5,0),(2,"SW_BUCK",-1.7,-2,1,1.5,0),(3,"GND",0,-2,1,1.5,0),(4,"+5V",1.7,-2,1,1.5,0),(5,"GND",3.4,-2,1,1.5,0)])
fp("L1", "33uH 3A", "L_Bourns_SRR1260", 52, 26, [(1,"SW_BUCK",-4,0,2.5,3,0),(2,"+5V",4,0,2.5,3,0)])
fp("C1", "470uF 35V", "CP_Elec_8x10", 60, 15, [(1,"SEC_24V",0,-1.5,1.6,1.6,0),(2,"GND",0,1.5,1.6,1.6,0)])
fp("C2", "100nF", "C_0603", 66, 30, [(1,"+3V3",-0.8,0,0.8,0.9,0),(2,"GND",0.8,0,0.8,0.9,0)])
fp("U2", "ESP32-S3-WROOM-1", "RF_Module_ESP32-S3-WROOM-1", 66, 45, [(1,"GND",-8,-6,0.9,1.5,0),(2,"+3V3",-8,-4,0.9,1.5,0),(3,"USB_DP",-8,-2,0.9,1.5,0),(4,"USB_DN",-8,0,0.9,1.5,0),(5,"XTAL_IN",-8,2,0.9,1.5,0)])
fp("Y1", "8MHz", "Crystal_SMD_3225", 78.6, 40, [(1,"XTAL_IN",0,-1.1,1.4,1.2,0),(2,"GND",0,1.1,1.4,1.2,0)])
fp("J2", "USB_C_Receptacle", "USB_C_Receptacle_GCT_USB4085", 40, 57, [(1,"USB_DP",-1,0,0.3,1.2,0),(2,"USB_DN",1,0,0.3,1.2,0),(3,"GND",-3,0,0.6,1.2,0),(4,"VBUS",3,0,0.6,1.2,0)])
fp("D1", "USBLC6-2SC6", "SOT-23-6", 62, 38, [(1,"USB_DP",-1,-1,0.6,1,0),(2,"GND",0,-1,0.6,1,0),(3,"USB_DN",1,-1,0.6,1,0)])
fp("AE1", "Antenna_keepout_marker", "Antenna_PCB_keepout", 74, 52, [])

def track(netname, pts, w, layer=pcbnew.F_Cu):
    n = net(netname)
    for (x1,y1),(x2,y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(pcbnew.VECTOR2I(MM(x1),MM(y1))); t.SetEnd(pcbnew.VECTOR2I(MM(x2),MM(y2)))
        t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(n); board.Add(t)

# Deliberate issues:
track("AC_L", [(4,9.92),(9,9.92),(9,10)], 0.25)            # mains path only 0.25 mm wide
track("AC_L", [(4,9.92),(4,0.6),(9,0.6),(9,10)], 0.25)    # mains copper 0.6 mm from board edge (redundant loop)
track("AC_L_F", [(15,10),(20,10),(20,12.5)], 1.0)
track("HV_DC+", [(28,13.5),(33,12)], 1.0)
track("SW_PRI", [(33,18),(30,22)], 1.0)
track("HV_DC+", [(33,12),(41.5,12)], 1.0)                  # primary copper runs close to secondary pad T1.3 (43,12)
track("SEC_24V", [(43,12),(48.6,13)], 1.5)
track("SW_BUCK", [(50.3,13),(48,26)], 0.3)                 # switching node, long thin loop
track("+5V", [(56,26),(53.7,13)], 0.8)
track("USB_DP", [(39,57),(39,47),(58,43)], 0.2)
track("USB_DN", [(41,57),(41,49),(58,45)], 0.2)
track("XTAL_IN", [(58,47),(78.6,38.9)], 0.2)
track("FB_SEC", [(40.5,24.73),(44,24.73)], 0.25)
track("FB_PRI", [(35.5,24.73),(32,24.73)], 0.25)

v = pcbnew.PCB_VIA(board); v.SetPosition(pcbnew.VECTOR2I(MM(60),MM(20))); v.SetDrill(MM(0.3)); v.SetWidth(MM(0.6)); v.SetNet(net("GND")); board.Add(v)

# GND pour on B.Cu over the secondary side only (x 34..80)
z = pcbnew.ZONE(board)
z.SetLayer(pcbnew.B_Cu); z.SetNet(net("GND"))
ol = z.Outline(); ol.NewOutline()
for x,y in [(45,1),(79,1),(79,59),(45,59)]:
    ol.Append(MM(x),MM(y))
z.SetLocalClearance(MM(0.3)); z.SetMinThickness(MM(0.25))
board.Add(z)

pcb_path = os.path.join(out_dir, "syn-ctrl-01.kicad_pcb")
board.Save(pcb_path)
with open(os.path.join(out_dir, "syn-ctrl-01.kicad_pro"), "w") as fh:
    json.dump({"meta": {"filename": "syn-ctrl-01.kicad_pro", "version": 1}, "SYNTHETIC_FIXTURE": True}, fh, indent=2)
with open(os.path.join(out_dir, "SYNTHETIC_README.txt"), "w") as fh:
    fh.write("SYNTHETIC test fixture generated by tests/make_synthetic_kicad.py. Fictitious design with deliberate layout faults. Not a real product.\n")
# Zone fill on a freshly built in-memory board crashes KiCad 7 headless; reload then fill.
b2 = pcbnew.LoadBoard(pcb_path)
try:
    pcbnew.ZONE_FILLER(b2).Fill(b2.Zones()); b2.Save(pcb_path); print("zones filled")
except Exception as e:
    print("zone fill skipped:", e)
print("wrote", pcb_path)
