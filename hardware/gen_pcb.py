"""Build the EWI PCBs from the generated schematics: outline, stackup, placement, Freerouting, zones, DRC.

Run with KiCad's own Python (it has pcbnew):
    "C:/Users/Shane/AppData/Local/Programs/KiCad/10.0/bin/python.exe" hardware/gen_pcb.py [board ...]
Needs Java and hardware/.tools/freerouting-2.6.0.jar (or FREEROUTING_JAR). Run gen_schematics.py first.

Rev 0.1 placement is a first pass from this file's coordinates: parts are grouped by function and
packed into regions. Decoupling and audio placement still want a hand review in KiCad.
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

BOARDS = {
    "ewi-main": dict(
        size=(32, 110), layers=4,
        planes={"In1.Cu": "GND"},  # In2 routes signals: with a +3V3 plane too, 2 layers were not enough at full width
        # ref: (x, y, faces) — faces = board edge the part opens to, or an angle in degrees
        fixed={
            "U5": (16, 10.6, 0),                    # antenna at the top edge, keepout above y 5.4
            "J7": (5.2, None, "bottom"), "J1": (16, None, "bottom"), "J8": (26.8, None, "bottom"),
            "J5": (None, 27, "left"), "J6": (None, 27, "right"),
            "J4": (None, 40, "left"), "J3": (None, 40, "right"),
            "J2": (None, 62, "left"), "SW1": (None, 62, "right"),
        },
        # (x0, y0, x1, y1): refs packed left to right, top to bottom
        regions=[
            ((0.3, 6, 8, 21), ["C9", "C10", "R10", "C11", "R11", "R12", "D1"]),
            ((24, 6, 31.7, 21), ["R13", "R14", "R15", "R16", "R17", "C12"]),
            ((6.8, 21.5, 25.2, 34.5), ["SW2", "SW3", "SW4", "Q1", "R18"]),
            ((6.8, 35, 25.2, 46), ["U3", "C5", "C6", "U4", "C7", "C8", "R9"]),
            # charger beside the battery connector J2, spaced out so BAT and SYS route at full width
            ((11, 48, 25.2, 67), ["U2", "C3", "C2", "R3", "R4", "R5", "R6", "R7", "R8", "C4"], 1.0),
            ((0.3, 68, 31.7, 94.5), ["U6", "C13", "C14", "C15", "C16", "C17", "C18", "R19", "C19", "C20", "C21", "C22",
                                   "U7", "C23", "C24", "C25", "C26", "U1", "R1", "R2", "C1", "R20", "R21"]),
        ],
        # charger power pins out to their far ends, 0.3 mm on B.Cu (BAT up to 300 mA, VBUS up to 500 mA)
        hand=[("BAT", ("U2", "2"), ("J2", "1"), 1.2, 0.15, 0.3),
              ("VBUS", ("U2", "10"), ("C1", "1"), 1.2, 0.15, 0.3, -1.5)]),
    "ewi-neck": dict(
        size=(26, 52), layers=2, planes={"B.Cu": "GND"},
        fixed={"U1": (13, None, "top"), "U2": (13, 33, "top"), "J1": (13, None, "bottom")},
        regions=[((1, 43, 25, 45.5), ["C1", "C2", "C3", "C4"])]),
}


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

    placed = set()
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

    for (x0, y0, x1, y1), refs, *opt in cfg["regions"]:
        gap = opt[0] if opt else GAP
        cx, cy, row_h = x0, y0, 0
        for ref in refs:
            fp = fps[ref]
            c = crt(fp); w, h = pcbnew.ToMM(c.GetWidth()), pcbnew.ToMM(c.GetHeight())
            if w > h and w > (x1 - x0):  # too wide for the region: stand it up
                fp.SetOrientationDegrees(90); w, h = h, w
            if cx + w > x1 + 1e-6:
                cx, cy, row_h = x0, cy + row_h + gap, 0
            if cy + h > y1 + 1e-6:
                sys.exit(f"{name}: region {x0, y0, x1, y1} full at {ref}")
            move_to(fp, cx + w / 2, cy + h / 2)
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
    b.BuildConnectivity()
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(str(path), b)
    return path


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
    return v, u, s


if __name__ == "__main__":
    names = sys.argv[1:] or list(BOARDS)
    for n in names:
        p = build(n, BOARDS[n])
        if "--place-only" not in os.environ.get("EWI_PCB", ""):
            route(p, BOARDS[n])
            widen_power(p)
        drc(p)
