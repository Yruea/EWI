"""JLCPCB order files for each routed board: gerber + drill zip, BOM and CPL (pick and place).

Run with KiCad's own Python after gen_pcb.py:
    "C:/Users/Shane/AppData/Local/Programs/KiCad/10.0/bin/python.exe" hardware/gen_jlc.py [board ...]
Writes hardware/jlcpcb/<board>/<board>-gerbers.zip, <board>-bom.csv and <board>-cpl.csv.
"""
import csv
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import pcbnew

from gen_pcb import CLI, HERE, netlist

# (value, footprint) -> LCSC part, looked up in the JLCPCB parts library on 2026-12-16 (basic parts
# first, then the in-stock part named in the schematic). Not in the library, so no number: BQ25185,
# TPA6132A2, MS4525DO, MP3V5004GP. Those lines need JLCPCB global sourcing or hand soldering.
LCSC = {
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
    ("ESP32-S3-MINI-1-N8", "ESP32-S2-MINI-1"): "C2913206",
    # connectors and switches
    ("USB-C", "USB_C_Receptacle_HRO_TYPE-C-31-M-12"): "C165948",
    ("Headphones", "Jack_3.5mm_PJ320D_Horizontal"): "C431535",
    ("MIDI OUT (TRS-A)", "Jack_3.5mm_PJ320D_Horizontal"): "C431535",
    ("Battery 1S 2000 mAh, 10k NTC", "JST_PH_S3B-PH-SM4-TB_1x03-1MP_P2.00mm_Horizontal"): "C265101",
    ("OLED SSD1306 128x64", "JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"): "C160404",
    ("To neck board", "JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal"): "C136657",
    ("To main board", "JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal"): "C136657",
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
        fp = p["fp"].split(":")[1]
        lines.setdefault((p["value"], fp), []).append(ref)
    key = lambda r: (r.rstrip("0123456789"), int(r[len(r.rstrip("0123456789")):]))
    with open(out, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (value, fp), refs in sorted(lines.items(), key=lambda kv: key(min(kv[1], key=key))):
            w.writerow([value, ",".join(sorted(refs, key=key)), fp, LCSC.get((value, fp), "")])
    return set(parts), sum(1 for k in lines if k in LCSC), len(lines)


def cpl(pcb, out, refs):
    with tempfile.TemporaryDirectory() as tmp:
        pos = Path(tmp) / "pos.csv"
        subprocess.run([str(CLI), "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both",
                        "-o", str(pos), str(pcb)], check=True, capture_output=True)
        rows = list(csv.DictReader(open(pos, encoding="utf8")))
    with open(out, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for r in rows:
            if r["Ref"] in refs:  # parts JLCPCB places; anything else in the CPL makes the upload fail
                w.writerow([r["Ref"], r["PosX"] + "mm", r["PosY"] + "mm", "Top" if r["Side"] == "top" else "Bottom", r["Rot"]])
    assert {r["Ref"] for r in rows} >= refs, f"in BOM, not on board: {refs - {r['Ref'] for r in rows}}"
    return len(rows)


if __name__ == "__main__":
    for name in sys.argv[1:] or ["ewi-main", "ewi-neck"]:
        pcb = HERE / name / f"{name}.kicad_pcb"
        out = HERE / "jlcpcb" / name
        shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
        n = pcbnew.LoadBoard(str(pcb)).GetCopperLayerCount()
        copper = ["F.Cu"] + [f"In{i}.Cu" for i in range(1, n - 1)] + ["B.Cu"]
        files = gerbers(pcb, out / f"{name}-gerbers.zip",
                        copper + ["F.Paste", "B.Paste", "F.Silkscreen", "B.Silkscreen", "F.Mask", "B.Mask", "Edge.Cuts"])
        refs, matched, total = bom(name, out / f"{name}-bom.csv")
        placed = cpl(pcb, out / f"{name}-cpl.csv", refs)
        print(f"{name}: {len(files)} gerber/drill files, BOM {total} lines ({matched} with LCSC part), CPL {len(refs)} of {placed} placements")
