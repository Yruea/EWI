"""JLCPCB order files for each routed board: gerber + drill zip, BOM and CPL (pick and place).

Run with KiCad's own Python after gen_pcb.py:
    "%LOCALAPPDATA%/Programs/KiCad/10.0/bin/python.exe" hardware/gen_jlc.py [board ...]
Writes hardware/jlcpcb/<board>/<board>-gerbers.zip, <board>-bom.csv and <board>-cpl.csv.
"""
import csv
import json
import math
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import pcbnew

from gen_pcb import CLI, HERE, netlist

CACHE = HERE / ".tools" / "easyeda"  # EasyEDA footprints of the LCSC parts, fetched once

# (value, footprint) -> LCSC part, looked up in the JLCPCB parts library on 2026-12-16 (basic parts
# first, then the in-stock part named in the schematic). No number: TPA6132A2 (listed, 0 stock) and
# MS4525DO (not listed). Those lines need JLCPCB global sourcing or hand soldering.
LCSC = {
    ("SMTSOM230BTR", "SMT_Standoff_M2_D5.56_L3"): "C5221851",  # M2 SMT spacer, 6,080 in stock (LCSC, 2026-12-17)
    # resistors, 0402 1% thick film unless noted
    ("10", "R_0402_1005Metric"): "C25077",            # basic
    ("1k", "R_0402_1005Metric"): "C11702",            # basic
    ("4.7k", "R_0402_1005Metric"): "C25900",          # basic
    ("5.1k", "R_0402_1005Metric"): "C25905",          # basic
    ("10k", "R_0402_1005Metric"): "C25744",           # basic
    ("18k", "R_0402_1005Metric"): "C25762",           # preferred
    ("100k", "R_0402_1005Metric"): "C25741",          # basic
    ("1M", "R_0402_1005Metric"): "C26083",            # basic
    ("33", "R_1206_3216Metric"): "C25375",            # 5 %
    # capacitors, X5R/X7R
    ("470p", "C_0402_1005Metric"): "C26412",          # 50 V
    ("10n", "C_0402_1005Metric"): "C15195",           # basic, 50 V
    ("100n", "C_0402_1005Metric"): "C1525",           # basic, 16 V
    ("330n", "C_0402_1005Metric"): "C107013",         # 10 V
    ("1u", "C_0603_1608Metric"): "C15849",            # basic, 50 V
    ("2.2u", "C_0603_1608Metric"): "C23630",          # basic, 16 V
    ("4.7u", "C_0805_2012Metric"): "C1779",           # basic, 25 V
    ("10u", "C_0805_2012Metric"): "C15850",           # basic, 25 V
    ("Status", "LED_0603_1608Metric"): "C12624",      # KT-0603G green
    # semiconductors
    ("AO3401A", "SOT-23"): "C15127",                  # basic
    ("AP2112K-3.3", "SOT-23-5"): "C51118",
    ("TPS7A2033PDBV", "SOT-23-5"): "C2862740",
    ("USBLC6-2SC6", "SOT-23-6"): "C7519",             # ST
    ("PCM5102A", "TSSOP-20_4.4x6.5mm_P0.65mm"): "C107671",
    ("BQ25185", "TI_WSON-10_2x2mm_P0.4mm_DLH0010A"): "C19725033",  # BQ25185DLHR, listed by 2026-12-16 (rev 0.2 review)
    ("MP3V5004GP", "NXP_SOP-8_Case1369_SidePort"): "C3253855",     # stocked, about $21 each
    ("ESP32-S3-MINI-1-N8", "ESP32-S2-MINI-1"): "C2913206",
    ("DRV5033FAQDBZR", "SOT-23"): "C2869057",         # key hall switches
    ("74HC165PW", "TSSOP-16_4.4x5mm_P0.65mm"): "C80696",  # Nexperia 74HC165PW,118
    # connectors and switches
    ("USB-C", "USB_C_Receptacle_HRO_TYPE-C-31-M-12"): "C165948",
    ("Headphones", "Jack_3.5mm_PJ320D_Horizontal"): "C431535",
    ("MIDI OUT (TRS-A)", "Jack_3.5mm_PJ320D_Horizontal"): "C431535",
    ("Battery 1S 2000 mAh, 10k NTC", "JST_PH_S3B-PH-SM4-TB_1x03-1MP_P2.00mm_Horizontal"): "C265101",
    ("OLED SSD1306 128x64", "JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"): "C160404",
    ("To neck board", "JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal"): "C136657",
    ("To main board", "JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal"): "C136657",
    ("To main board", "JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal"): "C160406",
    ("To upper key board", "JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal"): "C160406",
    ("To lower key board", "JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal"): "C160406",
    ("Power", "SW_SPDT_PCM12"): "C221841",            # PCM12SMTR
    **{(v, "SW_SPST_TL3342"): "C2886894" for v in ("MENU / BOOT", "UP", "DOWN")},  # TL3342F260QG
}


def gerbers(pcb, out, layers):
    with tempfile.TemporaryDirectory() as tmp:
        # Protel extensions, mask subtracted from silk, no X2: the settings JLCPCB asks for from KiCad
        subprocess.run([str(CLI), "pcb", "export", "gerbers", "--layers", ",".join(layers), "--no-x2", "--no-netlist",
                        "--subtract-soldermask", "-o", tmp, str(pcb)], check=True, capture_output=True)
        subprocess.run([str(CLI), "pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm",
                        "--excellon-separate-th", "-o", tmp + "/", str(pcb)], check=True, capture_output=True)
        files = sorted(Path(tmp).iterdir())
        assert any(f.suffix == ".gm1" for f in files) and any(f.suffix == ".drl" for f in files), files
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for f in files:
                z.write(f, f.name)
    return [f.name for f in files]


def bom(board, out):
    parts, _ = netlist(board)
    lines = {}
    for ref, p in parts.items():
        if p["fp"].startswith("TestPoint:"):
            continue  # bare pads, not assembled
        fp = p["fp"].split(":")[1]
        lines.setdefault((p["value"], fp), []).append(ref)
    for f in pcbnew.LoadBoard(str(HERE / board / f"{board}.kicad_pcb")).GetFootprints():
        if f.GetReference().startswith("H"):  # board-only mounting spacers: not in the schematic, still assembled
            lines.setdefault((f.GetValue(), f.GetFPID().GetLibItemName().wx_str()), []).append(f.GetReference())
    key = lambda r: (r.rstrip("0123456789"), int(r[len(r.rstrip("0123456789")):]))
    with open(out, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (value, fp), refs in sorted(lines.items(), key=lambda kv: key(min(kv[1], key=key))):
            w.writerow([value, ",".join(sorted(refs, key=key)), fp, LCSC.get((value, fp), "")])
    return {r for refs in lines.values() for r in refs}, sum(1 for k in lines if k in LCSC), len(lines)


def easyeda_pads(lcsc):
    """Pads and holes (number, x, y) in mm, y down, about the origin JLCPCB places the part by:
    the footprint of the LCSC part in the EasyEDA library, which JLCPCB's machines use at rotation 0."""
    f = CACHE / f"{lcsc}.json"
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-s", "-m", "30", "-o", str(f), f"https://easyeda.com/api/products/{lcsc}/components?version=6.4.19.5"],
                       check=True)
    ds = json.loads(f.read_text(encoding="utf8"))["result"]["packageDetail"]["dataStr"]
    ox, oy = float(ds["head"]["x"]), float(ds["head"]["y"])
    pads = []
    for shape in ds["shape"]:
        p = shape.split("~")
        if p[0] in ("PAD", "HOLE"):  # PAD~shape~x~y~...~number, HOLE~x~y~diameter; units are 10 mil
            i = 2 if p[0] == "PAD" else 1
            x, y = (float(p[i]) - ox) * 0.254, (float(p[i + 1]) - oy) * 0.254
            pads.append((p[8] if p[0] == "PAD" else "", x, y))
    return pads


def turn(x, y, deg):
    """Rotate by deg counter-clockwise as seen on the board (y points down)."""
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def correction(fp, lcsc):
    """JLCPCB rotation correction and the offset (mm, footprint frame) from the KiCad origin to the
    point JLCPCB places by, found by fitting the KiCad pads onto the LCSC part's EasyEDA pads."""
    o, a = fp.GetPosition(), fp.GetOrientationDegrees()
    K = [(p.GetNumber(), *turn(pcbnew.ToMM(p.GetPosition().x - o.x), pcbnew.ToMM(p.GetPosition().y - o.y), -a)) for p in fp.Pads()]
    E = easyeda_pads(lcsc)

    def unique(pads):
        names = [n for n, *_ in pads]
        return {n: (x, y) for n, x, y in pads if n and names.count(n) == 1}

    Ku = unique(K)
    fits = []
    for c in (0, 90, 180, 270):
        Er = [(n, *turn(x, y, c)) for n, x, y in E]
        Eu = unique(Er)
        common = [n for n in Ku if n in Eu]
        if len(common) >= 2:  # by pad number
            d = [sum(Ku[n][i] - Eu[n][i] for n in common) / len(common) for i in (0, 1)]
            err = max(math.hypot(Ku[n][0] - Eu[n][0] - d[0], Ku[n][1] - Eu[n][1] - d[1]) for n in common)
        else:  # numbering differs (holes, shared pins): best shift that lands every EasyEDA pad on a KiCad pad
            err, d = min((max(min(math.hypot(kx - ex - dx, ky - ey - dy) for _, kx, ky in K) for _, ex, ey in Er), [dx, dy])
                         for _, kx0, ky0 in K for _, ex0, ey0 in Er for dx, dy in [(kx0 - ex0, ky0 - ey0)])
        fits.append((err, c, d))
    err, c, d = min(fits, key=lambda f: f[0])
    assert err < 0.5, f"{fp.GetReference()}: KiCad footprint does not match {lcsc} (best fit off by {err:.2f} mm)"
    return c, d


def cpl(pcb, out, refs):
    """Placement at the point and angle JLCPCB's machines use for each part (KiCad's pos-file axes:
    y up). Parts with no LCSC number keep KiCad's origin and angle: check them in the preview."""
    b = pcbnew.LoadBoard(str(pcb))
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    assert set(fps) >= refs, f"in BOM, not on board: {refs - set(fps)}"
    unchecked = []
    with open(out, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for ref in sorted(refs, key=lambda r: (r.rstrip("0123456789"), int(r[len(r.rstrip("0123456789")):]))):
            fp = fps[ref]
            assert not fp.IsFlipped(), f"{ref} is on the bottom: add bottom-side handling"
            lcsc = LCSC.get((fp.GetValue(), fp.GetFPID().GetLibItemName().wx_str()))
            c, d = correction(fp, lcsc) if lcsc else (0, (0.0, 0.0))
            if not lcsc:
                unchecked.append(ref)
            a = fp.GetOrientationDegrees()
            dx, dy = turn(*d, a)
            x, y = pcbnew.ToMM(fp.GetPosition().x) + dx, pcbnew.ToMM(fp.GetPosition().y) + dy
            w.writerow([ref, f"{x:.4f}mm", f"{-y:.4f}mm", "Top", f"{(a + c) % 360:g}"])
    return unchecked


if __name__ == "__main__":
    for name in sys.argv[1:] or ["ewi-main", "ewi-neck", "ewi-keys-upper", "ewi-keys-lower"]:
        pcb = HERE / name / f"{name}.kicad_pcb"
        out = HERE / "jlcpcb" / name
        shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
        n = pcbnew.LoadBoard(str(pcb)).GetCopperLayerCount()
        copper = ["F.Cu"] + [f"In{i}.Cu" for i in range(1, n - 1)] + ["B.Cu"]
        files = gerbers(pcb, out / f"{name}-gerbers.zip",
                        copper + ["F.Paste", "B.Paste", "F.Silkscreen", "B.Silkscreen", "F.Mask", "B.Mask", "Edge.Cuts"])
        refs, matched, total = bom(name, out / f"{name}-bom.csv")
        unchecked = cpl(pcb, out / f"{name}-cpl.csv", refs)
        print(f"{name}: {len(files)} gerber/drill files, BOM {total} lines ({matched} with LCSC part), CPL {len(refs)} parts;"
              f" rotation unchecked (no LCSC part): {unchecked or 'none'}")
