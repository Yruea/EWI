"""Build the EWI PCBs from the generated schematics: outline, stackup, placement, Freerouting, zones, DRC.

Run with KiCad's own Python (it has pcbnew):
    "%LOCALAPPDATA%/Programs/KiCad/10.0/bin/python.exe" hardware/gen_pcb.py [board ...]
Needs Java and hardware/.tools/freerouting-2.6.0.jar (or FREEROUTING_JAR). Run gen_schematics.py first.

ICs and connectors sit at fixed coordinates; each decoupling cap is placed against its pin;
leftover passives are packed into regions. Silkscreen still wants a hand tidy in KiCad.
The key boards wait for key positions measured on a real alto (SPEC M4).
"""
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
KICAD = Path(sys.executable).resolve().parents[1]  # KiCad install: bin/python.exe
CLI = KICAD / "bin" / "kicad-cli.exe"
FP_DIR = KICAD / "share" / "kicad" / "footprints"
JAR = Path(os.environ.get("FREEROUTING_JAR", HERE / ".tools" / "freerouting-2.6.0.jar"))
MM = pcbnew.FromMM
GAP = 0.4  # mm between packed courtyards

POWER = ["GND", "VBUS", "SYS", "BAT", "+3V3", "A3V3", "PWR_EN", "KEY_VDD", "HPVDD", "HPVSS"]

# side an edge part opens toward, in its own footprint frame (found from courtyard vs pads)
OPENS = {"Jack_3.5mm_PJ320D_Horizontal": "-x", "USB_C_Receptacle_HRO_TYPE-C-31-M-12": "+y", "SW_SPDT_PCM12": "+y",
         "TE_MS4525DO_SS_J-Lead": "+y", "NXP_SOP-8_Case1369_SidePort": "+y"}  # sensors: port side

# Mounting spacers (SMT threaded M2, part side), KiCad mm. Each sits on the one spot with 3.5 mm clear of
# copper and parts after routing; the card guides in the body hold the rest, so dense boards get one.
# The body's pillars (cad/ewi_body.py, board_mounts) read these.
MOUNTS = {"ewi-main": [(4.0, 89.0)], "ewi-neck": [(22.0, 47.5)],
          "ewi-keys-upper": [(15.5, 16.5), (34.5, 108.0)], "ewi-keys-lower": [(18.0, 5.0), (32.0, 68.0)]}


def add_mounts(b, name):
    """Board-only standoff footprints H1.. at MOUNTS[name]; no net, so planes clear round them."""
    out = {}
    for i, (x, y) in enumerate(MOUNTS.get(name, [])):
        fp = load_fp("EWI:SMT_Standoff_M2_D5.56_L3")
        fp.SetReference(f"H{i + 1}"); fp.SetValue("SMTSOM230BTR")
        fp.Reference().SetLayer(pcbnew.F_Fab)  # the spacer's own silk ring marks it; a label won't fit by an edge
        fp.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        b.Add(fp)
        out[fp.GetReference()] = fp
    return out


BOARDS = {
    "ewi-main": dict(
        size=(32, 110), layers=4,
        planes={"In1.Cu": "GND"},  # In2 routes signals: with a +3V3 plane too, 2 layers were not enough at full width
        # ref: (x, y, faces) — faces = board edge the part opens to, or an angle in degrees
        keepout=[(0, 0, 32, 6)],                    # beside the ESP32 antenna
        fixed={
            "U5": (16, 10.6, 0),                    # antenna at the top edge
            "J7": (5.2, None, "bottom"), "J1": (16, None, "bottom"), "J8": (26.8, None, "bottom"),
            "J5": (None, 27, "left"), "J6": (None, 27, "right"),
            "J4": (None, 40, "left"), "J3": (None, 40, "right"),
            "J2": (None, 62, "left"), "SW1": (None, 62, "right"),
            "SW2": (11.2, 25.4, 0), "SW3": (20.6, 25.4, 0), "SW4": (11.2, 31.9, 0),
            "Q1": (21, 32, 0), "U3": (14, 40, 0), "U4": (20, 47, 0),  # SYS stays short; quiet A3V3 runs to the audio
            "U2": (16, 58, 0),                      # charger beside the battery connector J2
            # audio at the bottom, ~50 mm from the ESP32: DAC, then the amp above the jacks
            "U6": (20, 74, 0), "U7": (16, 86, 0),
        },
        # cap or resistor: (part, pad) it sits against, placed outside that pad's side of the part
        near={
            "C9": ("U5", "3"), "C10": ("U5", "3"), "C11": ("U5", "45"), "C12": ("U5", "5"),
            "R18": ("Q1", "1"),
            "C5": ("U3", "1"), "R9": ("U3", "3"), "C6": ("U3", "5"),
            "C3": ("U2", "2"), "C2": ("U2", "1"), "C1": ("U2", "10"), "R3": ("U2", "7"), "R4": ("U2", "8"),
            "C7": ("U4", "1"), "C8": ("U4", "5"),
            "C17": ("U6", "1"), "C13": ("U6", "2"), "C14": ("U6", "5"), "C26": ("U6", "8"),
            "C18": ("U6", "20"), "C15": ("U6", "18"), "R19": ("U6", "17"),
            "C20": ("U7", "1"), "C22": ("U7", "4"), "C25": ("U7", "8"), "C24": ("U7", "12"), "C23": ("U7", "11"),
            "C16": ("U7", "14"),
        },
        # (x0, y0, x1, y1): refs packed left to right, top to bottom, around parts already placed
        regions=[
            ((0.8, 6, 8, 21), ["R10", "R11", "R12", "D1"]),
            ((24, 6, 31.7, 21), ["R13", "R14", "R15", "R16", "R17"]),
            ((10.6, 61.8, 25.2, 67), ["R5", "R6", "R7", "R8", "C4"]),
            ((10, 78.5, 24, 83.5), ["C19", "C21"]),
            ((10.5, 90, 21.5, 100), ["U1", "R1", "R2"]),
            ((21, 88, 31.7, 95), ["R20", "R21"]),
            # test points: serial and reset beside the ESP32's TXD0/RXD0/EN pins, power between the LDOs
            # and the charger, A3V3 by the audio
            ((24, 11, 31.7, 21), ["TP1", "TP2", "TP3", "TP4"], 1.6),  # 2 x 2, room for labels between
            ((0.8, 48.6, 31.2, 53.6), ["TP5", "TP6", "TP7", "TP8", "TP9"], 1.0),
            ((22.5, 77, 31.2, 86), ["TP10", "TP11"], 1.0),
        ],
        # C3's GND pad sits between its BAT pad and J2: take BAT to the battery at 0.3 mm on B.Cu
        hand=[("BAT", ("C3", "1"), ("J2", "1"), 0.6, 0.3, 0.3, 1.0)],
        silk_first=["D1"]),  # the status LED is named in docs/bringup.md
    "ewi-neck": dict(
        size=(26, 52), layers=2, planes={"B.Cu": "GND"},
        fixed={"U1": (13, None, "top"), "U2": (13, 33, "top"), "J1": (13, None, "bottom")},
        regions=[((1, 43, 25, 45.5), ["C1", "C2", "C3", "C4"])]),
}

# Key sensor positions, mm in the player's view (x to the player's right, y toward the bell), about
# the key stack's centre line. APPROXIMATE, from alto key spacing in fingering charts and photos:
# replace with measurements from a real alto (SPEC M4) and rerun. Each key's hall switch sits under
# its key; U<n> reads K<first + n - 1>. Front F is left out to fit 12 keys on the left hand.
KEYS = {
    "ewi-keys-upper": dict(first=1, size=(40, 112), centre=(26, 3), keys=[  # left hand
        ("octave (thumb, back)", 8, 30), ("palm D", -17, 6), ("palm Eb", -21, 17), ("palm F", -15, 26),
        ("B (LH1)", 0, 18), ("bis Bb", 0, 31), ("A (LH2)", 0, 44), ("G (LH3)", 0, 70),
        ("G# (pinky table)", -14, 82), ("low C#", -20, 93), ("low B", -12, 95), ("low Bb", -17, 105)],
        regs=[(32, 58), (32, 90)], link=26),
    "ewi-keys-lower": dict(first=13, size=(36, 100), centre=(12, 3), keys=[  # right hand
        ("high E (side)", 16, 6), ("side C", 16, 22), ("side Bb", 16, 31), ("F (RH1)", 0, 12),
        ("E (RH2)", 0, 37), ("alt F#", 8, 50), ("D (RH3)", 0, 62), ("high F# (side)", 17, 48),
        ("low Eb (pinky)", 9, 80), ("low C (pinky)", 9, 91)],
        regs=[(5, 30), (5, 80)], link=6),
}


def key_board(name, first, size, centre, keys, regs, link):
    """Sensors at the key positions, each with its pull-up and decoupling cap against its pins;
    shift registers and the link connector in the space between keys."""
    n = len(keys)
    fixed = {f"U{i + 1}": (centre[0] + x, centre[1] + y, 0) for i, (_, x, y) in enumerate(keys)}
    fixed |= {f"U{n + r + 1}": (x, y, 0) for r, (x, y) in enumerate(regs)}
    fixed["J1"] = (link, None, "top")
    near = {}
    for i in range(n):
        near[f"C{i + 1}"] = (f"U{i + 1}", "1")  # VDD
        near[f"R{i + 1}"] = (f"U{i + 1}", "2")  # OUT
    near |= {f"C{n + r + 1}": (f"U{n + r + 1}", "16") for r in range(len(regs))}
    near[f"C{n + len(regs) + 1}"] = ("J1", "2")  # KEY_VDD
    return dict(size=size, layers=2, planes={"B.Cu": "GND"}, fixed=fixed, near=near, regions=[])


BOARDS |= {name: key_board(name, **cfg) for name, cfg in KEYS.items()}


def netlist(board):
    out = HERE / board / f"{board}.xml"
    subprocess.run([str(CLI), "sch", "export", "netlist", "--format", "kicadxml", "-o", str(out), str(HERE / board / f"{board}.kicad_sch")],
                   check=True, capture_output=True)
    root = ET.parse(out).getroot()
    out.unlink()
    parts = {c.get("ref"): dict(fp=c.findtext("footprint"), value=c.findtext("value"), uuid=c.findtext("tstamps").split()[0],
                                fields={f.get("name"): f.text or "" for f in c.find("fields")}) for c in root.find("components")}
    pins = {}  # (ref, pad) -> net
    for n in root.find("nets"):
        for node in n.findall("node"):
            pins[(node.get("ref"), node.get("pin"))] = n.get("name")
    return parts, pins


def load_fp(fpid):
    lib, name = fpid.split(":")
    path = HERE / "lib" / "EWI.pretty" if lib == "EWI" else FP_DIR / f"{lib}.pretty"
    fp = pcbnew.FootprintLoad(str(path), name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def crt(fp):
    c = fp.GetCourtyard(pcbnew.F_CrtYd)
    return c.BBox() if c.OutlineCount() else fp.GetBoundingBox(False)


def opening_angle(fp, want):
    """Rotation (deg) that turns the footprint's opening side to the wanted board edge."""
    side = OPENS.get(fp.GetFPID().GetLibItemName().wx_str())
    if side is None:  # JST horizontal: plug enters on the side away from the signal pins
        sig = [p.GetPosition() for p in fp.Pads() if p.GetNumber().isdigit()]
        mp = [p.GetPosition() for p in fp.Pads() if not p.GetNumber().isdigit()]
        dy = sum(p.y for p in mp) / len(mp) - sum(p.y for p in sig) / len(sig)
        side = "+y" if dy > 0 else "-y"
    base = {"+x": 0, "-y": 90, "-x": 180, "+y": 270}[side]  # KiCad angles are CCW as seen, y points down
    target = {"right": 0, "top": 90, "left": 180, "bottom": 270}[want]
    return (target - base) % 360


def build(name, cfg):
    parts, pins = netlist(name)
    path = HERE / name / f"{name}.kicad_pcb"
    for f in (path, path.with_suffix(".kicad_pro")):
        f.unlink(missing_ok=True)
    (HERE / name / f"{name}.kicad_pro").write_text(json.dumps({"meta": {"filename": f"{name}.kicad_pro", "version": 3}}), encoding="utf8")
    b = pcbnew.NewBoard(str(path))
    W, H = cfg["size"]
    b.SetCopperLayerCount(cfg["layers"])
    for ln in cfg["planes"]:
        if ln.startswith("In"):
            b.SetLayerType(b.GetLayerID(ln), pcbnew.LT_POWER)

    ds = b.GetDesignSettings()
    ns = ds.m_NetSettings
    d = ns.GetDefaultNetclass()
    d.SetTrackWidth(MM(0.15)); d.SetClearance(MM(0.15))  # signals; JLCPCB minimum is 0.09; d.SetViaDiameter(MM(0.6)); d.SetViaDrill(MM(0.3))
    pw = pcbnew.NETCLASS("Power")
    pw.SetTrackWidth(MM(0.3)); pw.SetClearance(MM(0.2))  # 500 mA input, 300 mA charge; 0.4 did not route; pw.SetViaDiameter(MM(0.8)); pw.SetViaDrill(MM(0.4))
    ns.SetNetclass("Power", pw)
    ds.m_MinThroughDrill = MM(0.2)          # JLCPCB 4-layer via drill 0.15 min
    ds.m_TrackMinWidth = MM(0.15)
    ds.m_CopperEdgeClearance = MM(0.3)
    ds.m_HoleClearance = MM(0.2)
    for pat in POWER:
        ns.SetNetclassPatternAssignment("/" + pat, "Power")

    # outline
    pts = [(0, 0), (W, 0), (W, H), (0, H)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pcbnew.VECTOR2I(MM(x0), MM(y0))); s.SetEnd(pcbnew.VECTOR2I(MM(x1), MM(y1)))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); b.Add(s)

    nets = {}
    for net in sorted(set(pins.values())):
        ni = pcbnew.NETINFO_ITEM(b, net); b.Add(ni); nets[net] = ni

    fps = {}
    for ref, part in parts.items():
        fp = load_fp(part["fp"])
        fp.SetReference(ref); fp.SetValue(part["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + part["uuid"]))
        for k in ("Datasheet", "Description"):
            fp.GetField(getattr(pcbnew, f"FIELD_T_{k.upper()}")).SetText(part["fields"].get(k, ""))
        b.Add(fp)
        for p in fp.Pads():
            net = pins.get((ref, p.GetNumber()))
            if net:
                p.SetNet(nets[net])
        fps[ref] = fp

    def move_to(fp, x, y):
        """Put the courtyard centre at (x, y) mm."""
        c = crt(fp)
        fp.Move(pcbnew.VECTOR2I(MM(x) - c.GetCenter().x, MM(y) - c.GetCenter().y))

    mounts = add_mounts(b, name)  # placed first, so the packing keeps clear of them
    fps |= mounts
    placed = set(mounts)
    for ref, (x, y, face) in cfg["fixed"].items():
        fp = fps[ref]
        ang = face if isinstance(face, (int, float)) else opening_angle(fp, face)
        fp.SetOrientationDegrees(ang)
        c = crt(fp); w, h = pcbnew.ToMM(c.GetWidth()), pcbnew.ToMM(c.GetHeight())
        if y is None: y = H - h / 2 if face == "bottom" else h / 2
        if x is None: x = w / 2 if face == "left" else W - w / 2
        if isinstance(face, (int, float)):  # x, y given as footprint origin
            fp.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        else:
            move_to(fp, x, y)
        placed.add(ref)

    def box(fp):
        """Occupied area (x0, y0, x1, y1) mm: the courtyard, or for a module whose courtyard
        includes its antenna keepout (wider than the board), its pads plus 0.5 mm.
        Silkscreen that pokes out of the courtyard (pin-1 marks) counts too."""
        c = crt(fp)
        if c.GetWidth() > MM(W):
            c = fp.Pads()[0].GetBoundingBox()
            for p in fp.Pads():
                c.Merge(p.GetBoundingBox())
            c.Inflate(MM(0.5))
        else:
            for g in fp.GraphicalItems():
                if g.GetLayer() == pcbnew.F_SilkS:
                    c.Merge(g.GetBoundingBox())
        return [pcbnew.ToMM(v) for v in (c.GetLeft(), c.GetTop(), c.GetRight(), c.GetBottom())]

    def free(ref, gap):
        x0, y0, x1, y1 = box(fps[ref])
        if x0 < 0.3 or y0 < 0.3 or x1 > W - 0.3 or y1 > H - 0.3:
            return False
        return not any(x0 < o[2] + gap and o[0] < x1 + gap and y0 < o[3] + gap and o[1] < y1 + gap
                       for o in [box(fps[r]) for r in placed if r != ref] + cfg.get("keepout", []))

    for ref, (ic, num) in cfg.get("near", {}).items():
        fp, pad = fps[ref], fps[ic].FindPadByNumber(num)
        x0, y0, x1, y1 = box(fps[ic])
        px, py = pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y)
        pw, ph = pcbnew.ToMM(pad.GetBoundingBox().GetWidth()), pcbnew.ToMM(pad.GetBoundingBox().GetHeight())
        if pw > 1.2 * ph:  # a long pad points out of its pin row
            nx, ny = (1 if px > (x0 + x1) / 2 else -1), 0
        elif ph > 1.2 * pw:
            nx, ny = 0, (1 if py > (y0 + y1) / 2 else -1)
        else:  # square pad: the part's edge nearest it
            side = {(-1, 0): px - x0, (1, 0): x1 - px, (0, -1): py - y0, (0, 1): y1 - py}
            nx, ny = min(side, key=side.get)
        for ang in ((0, 180) if nx else (90, 270)):  # pads in line with the way out, shared-net pad toward the IC
            fp.SetOrientationDegrees(ang); move_to(fp, px + nx * 5, py + ny * 5)
            near_pad = min(fp.Pads(), key=lambda p: (p.GetPosition() - pad.GetPosition()).EuclideanNorm())
            if near_pad.GetNetCode() == pad.GetNetCode():
                break
        c = crt(fp); w, h = pcbnew.ToMM(c.GetWidth()), pcbnew.ToMM(c.GetHeight())
        ok = False
        for out in (0.1, 0.6, 1.1):  # then slide along the edge, nearest spot first
            for s in [0] + [k * sg * 0.25 for k in range(1, 25) for sg in (1, -1)]:
                cx = (x1 + out + w / 2 if nx > 0 else x0 - out - w / 2) if nx else px + s
                cy = (y1 + out + h / 2 if ny > 0 else y0 - out - h / 2) if ny else py + s
                move_to(fp, cx, cy)
                if free(ref, 0.1):
                    ok = True
                    break
            if ok:
                break
        if not ok:
            sys.exit(f"{name}: no room for {ref} beside {ic} pad {num}")
        placed.add(ref)

    for (x0, y0, x1, y1), refs, *opt in cfg["regions"]:
        gap = opt[0] if opt else GAP
        cx, cy, row_h = x0, y0, 0
        for ref in refs:
            fp = fps[ref]
            c = crt(fp); w, h = pcbnew.ToMM(c.GetWidth()), pcbnew.ToMM(c.GetHeight())
            if w > h and w > (x1 - x0):  # too wide for the region: stand it up
                fp.SetOrientationDegrees(90); w, h = h, w
            while True:  # step right past anything already placed there
                if cx + w > x1 + 1e-6:
                    cx, cy, row_h = x0, cy + row_h + gap, 0
                if cy + h > y1 + 1e-6:
                    inside = [r for r in placed if (lambda o: o[0] < x1 and x0 < o[2] and o[1] < y1 and y0 < o[3])(box(fps[r]))]
                    sys.exit(f"{name}: region {x0, y0, x1, y1} full at {ref}; already there: {sorted(inside)}")
                move_to(fp, cx + w / 2, cy + h / 2)
                if free(ref, gap):
                    break
                cx += 0.25; row_h = max(row_h, 0.25)
            cx += w + gap; row_h = max(row_h, h)
            placed.add(ref)
    missing = set(fps) - placed
    if missing:
        sys.exit(f"{name}: not placed: {sorted(missing)}")

    for ln, net in cfg["planes"].items():
        z = pcbnew.ZONE(b)
        z.SetLayer(b.GetLayerID(ln)); z.SetNet(nets[net] if net in nets else nets["/" + net])  # local labels carry the sheet prefix
        z.SetIsFilled(False); z.SetLocalClearance(MM(0.3)); z.SetMinThickness(MM(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        ol = z.Outline(); ol.NewOutline()
        for x, y in [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)]:
            ol.Append(MM(x), MM(y))
        b.Add(z)
    tidy_silk(b, W, H, first=cfg.get("silk_first", ()))
    b.BuildConnectivity()
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(str(path), b)
    return path


def tidy_silk(b, W, H, size=0.8, width=0.15, first=()):
    """Reference labels at JLCPCB's minimum legible size, each at the first spot beside its part
    that is clear of pads, silkscreen, other parts and other labels. A label with no such spot
    moves to F.Fab, so it still shows on the assembly drawing."""
    def rect(bb, grow=0.0):
        return (pcbnew.ToMM(bb.GetLeft()) - grow, pcbnew.ToMM(bb.GetTop()) - grow,
                pcbnew.ToMM(bb.GetRight()) + grow, pcbnew.ToMM(bb.GetBottom()) + grow)

    def hits(r, rs):
        return any(r[0] < o[2] and o[0] < r[2] and r[1] < o[3] and o[1] < r[3] for o in rs)

    # labels in `first` (wanted on the board) pick spots before the rest; then small parts, which have fewest spots
    fps = sorted(b.GetFootprints(), key=lambda f: (f.GetReference() not in first, crt(f).GetArea()))
    taken = [rect(p.GetBoundingBox(), 0.15) for f in fps for p in f.Pads()]
    taken += [rect(g.GetBoundingBox(), 0.1) for f in fps for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_SilkS]
    def pads_box(f):  # the part's pads and the body between them; courtyards would leave no room between parts
        bb = f.Pads()[0].GetBoundingBox()
        for p in f.Pads():
            bb.Merge(p.GetBoundingBox())
        return bb

    bodies = {f.GetReference(): rect(pads_box(f), 0.1) for f in fps}
    for f in fps:  # fab clips silk at the edge anyway: pull outline lines (the module's) back from it
        for g in list(f.GraphicalItems()):
            if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                for get, put in ((g.GetStart, g.SetStart), (g.GetEnd, g.SetEnd)):
                    v = get()
                    put(pcbnew.VECTOR2I(min(max(v.x, MM(0.2)), MM(W - 0.2)), min(max(v.y, MM(0.2)), MM(H - 0.2))))
    hidden = []
    for f in fps:
        t = f.Reference()
        t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(width))
        x0, y0, x1, y1 = rect(crt(f) if crt(f).GetWidth() <= MM(W) else pads_box(f))  # module: not its antenna keepout
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        others = [r for ref, r in bodies.items() if ref != f.GetReference()]
        t.SetTextAngleDegrees(0)
        hh = pcbnew.ToMM(t.GetBoundingBox().GetHeight()) / 2  # text box is about twice the glyph height
        spots = []
        for s in [0] + [k * sg * 0.4 for k in range(1, 11) for sg in (1, -1)]:
            spots += [(cx + s, y0 - hh - 0.1, 0), (cx + s, y1 + hh + 0.1, 0),
                      (x0 - hh - 0.1, cy + s, 90), (x1 + hh + 0.1, cy + s, 90)]
        for x, y, ang in spots:
            t.SetTextAngleDegrees(ang); t.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
            r = rect(t.GetBoundingBox(), 0.05)
            if r[0] > 0.3 and r[1] > 0.3 and r[2] < W - 0.3 and r[3] < H - 0.3 and not hits(r, taken + others):
                taken.append(r)
                break
        else:
            t.SetLayer(pcbnew.F_Fab); t.SetTextAngleDegrees(0); t.SetPosition(pcbnew.VECTOR2I(MM(cx), MM(cy)))
            hidden.append(f.GetReference())
    if hidden:
        print(f"{b.GetFileName()}: labels moved to F.Fab, no room on silk: {hidden}")


def freeroute(path, passes, stage, extra_env):
    b = pcbnew.LoadBoard(str(path))
    dsn, ses = path.with_suffix(".dsn"), path.with_suffix(".ses")
    assert pcbnew.ExportSpecctraDSN(b, str(dsn)), "DSN export failed"
    # router settings only take effect as environment variables; Freerouting ignores the CLI forms
    env = {**os.environ, "FREEROUTING__ROUTER__NECK_WIDTH_UM": "150", **extra_env}  # neck only to leave 0.4-0.5 mm pitch pins
    r = subprocess.run(["java", "-jar", str(JAR), "-de", str(dsn), "-do", str(ses), "-mp", str(passes), "--gui.enabled=false"],
                       capture_output=True, text=True, timeout=3600, env=env)
    path.with_name(f"freerouting-{stage}.log").write_text(r.stdout + r.stderr, encoding="utf8")
    if not ses.exists():
        sys.exit(f"Freerouting gave no session file:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    assert pcbnew.ImportSpecctraSES(b, str(ses)), "SES import failed"
    pcbnew.SaveBoard(str(path), b)
    dsn.unlink(); ses.unlink()


def hand_route(path, routes):
    """Pre-route nets the autorouter would neck: Freerouting's necked retry routes a whole power
    connection at 0.15 mm when one end is a fine-pitch pin. Each route is (net, from pad, to pad,
    escape mm, neck, width[, end via dy mm]): a neck-width escape straight out of the first pad's pin row to a via,
    full width on B.Cu, and a via beside the second pad. B.Cu keeps F.Cu free for the other pins of
    the fine-pitch part. Tracks are locked; Freerouting joins the net's other pads to them."""
    b = pcbnew.LoadBoard(str(path))

    def seg(s0, s1, w, layer, net):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(s0); t.SetEnd(s1); t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(net); t.SetLocked(True)
        b.Add(t)

    def via(at, net):
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(at); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(net); v.SetLocked(True)
        b.Add(v)

    for net, (r0, n0), (r1, n1), esc, neck, width, *dy in routes:
        a, z = b.FindFootprintByReference(r0).FindPadByNumber(n0), b.FindFootprintByReference(r1).FindPadByNumber(n1)
        p0, p3 = a.GetPosition(), z.GetPosition()
        side = 1 if p0.x > b.FindFootprintByReference(r0).GetPosition().x else -1  # leave on the pad's side of the part
        p1 = pcbnew.VECTOR2I(p0.x + side * MM(esc), p0.y)
        p2 = pcbnew.VECTOR2I(p1.x, p3.y + MM(dy[0] if dy else 0))  # dy keeps the via off neighbouring pads
        seg(p0, p1, neck, pcbnew.F_Cu, a.GetNet()); via(p1, a.GetNet())
        seg(p1, p2, width, pcbnew.B_Cu, a.GetNet()); via(p2, a.GetNet())
        seg(p2, p3, width, pcbnew.F_Cu, a.GetNet())
    pcbnew.SaveBoard(str(path), b)


def route(path, cfg, passes=60):
    hand_route(path, cfg.get("hand", []))
    freeroute(path, passes, "all", {})
    b = pcbnew.LoadBoard(str(path))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(str(path), b)


def widen_power(path, steps=(0.3, 0.25, 0.2)):
    """Freerouting's necked retry routes a whole power connection at the 0.15 mm neck, not just the
    pin escape. Widen each thin power segment back up; where DRC objects, step down a width."""
    rpt = path.with_name("widen-drc.json")
    b = pcbnew.LoadBoard(str(path))
    full = b.GetDesignSettings().m_NetSettings.GetNetClassByName("Power").GetTrackWidth()
    orig = {t.m_Uuid.AsString(): t.GetWidth() for t in b.GetTracks()
            if t.GetClass() != "PCB_VIA" and t.GetNetClassName() == "Power" and t.GetWidth() < full}
    todo = set(orig)

    def set_widths(widths):
        b = pcbnew.LoadBoard(str(path))
        for t in b.GetTracks():
            u = t.m_Uuid.AsString()
            if u in widths:
                t.SetWidth(widths[u])
        pcbnew.SaveBoard(str(path), b)

    for w in steps:
        if not todo:
            break
        set_widths({u: max(MM(w), orig[u]) for u in todo})
        failed = set()
        while True:  # the routed board was clean, so reverting offenders always converges
            subprocess.run([str(CLI), "pcb", "drc", "--format", "json", "--refill-zones", "--severity-error", "-o", str(rpt), str(path)],
                           capture_output=True)
            bad = {i.get("uuid") for v in json.loads(rpt.read_text(encoding="utf8"))["violations"] for i in v["items"]} & (todo - failed)
            if not bad:
                break
            failed |= bad
            set_widths({u: orig[u] for u in bad})
        todo = failed  # retry these at the next, narrower step
    rpt.unlink(missing_ok=True)


def drc(path):
    rpt = path.with_name(path.stem + "-drc.json")
    subprocess.run([str(CLI), "pcb", "drc", "--format", "json", "--schematic-parity", "--refill-zones", "--save-board", "--severity-error", "--severity-warning",
                    "-o", str(rpt), str(path)], capture_output=True)
    data = json.loads(rpt.read_text(encoding="utf8"))
    v = data.get("violations", []); u = data.get("unconnected_items", []); s = data.get("schematic_parity", [])
    kinds = {}
    for x in v + s:
        kinds[x["type"]] = kinds.get(x["type"], 0) + 1
    print(f"{path.stem}: {len(v)} DRC, {len(u)} unconnected, {len(s)} parity; {kinds}")
    # power may neck only to leave fine-pitch pins: flag any thin power run longer than 1.5 mm
    b = pcbnew.LoadBoard(str(path))
    thin = [(t.GetNetname(), t.GetLayerName(), round(pcbnew.ToMM(t.GetLength()), 1)) for t in b.GetTracks()
            if t.GetClass() != "PCB_VIA" and t.GetNetClassName() == "Power"
            and t.GetWidth() < b.GetDesignSettings().m_NetSettings.GetNetClassByName("Power").GetTrackWidth()
            and t.GetLength() > MM(1.5)]
    print(f"{path.stem}: thin power runs over 1.5 mm: {thin or 'none'}")
    real = [x for x in v + s if not x["type"].startswith("silk_") and x["type"] != "lib_footprint_issues"]
    return 100 * len(u) + 10 * len(real) + len(thin)  # 0 = clean apart from silkscreen


if __name__ == "__main__":
    names = sys.argv[1:] or list(BOARDS)
    # Freerouting's optimizer is multi-threaded, so each run differs: keep the best of a few
    place_only = "--place-only" in os.environ.get("EWI_PCB", "")
    tries = 1 if place_only else int(os.environ.get("EWI_TRIES", 5))
    for n in names:
        best = None
        for i in range(tries):
            p = build(n, BOARDS[n])
            if not place_only:
                route(p, BOARDS[n])
                widen_power(p)
            score = drc(p)
            if best is None or score < best[0]:
                best = (score, p.read_bytes())
            if score == 0:
                break
        if score != best[0]:
            p.write_bytes(best[1])
            print(f"{n}: kept the try scoring {best[0]}")
            drc(p)
