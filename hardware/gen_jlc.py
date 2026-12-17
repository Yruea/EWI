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

# (value, footprint) -> LCSC part, checked against the JLCPCB parts library. Lines without one
# upload with an empty "LCSC Part #": match them in JLCPCB's BOM review or fill them in here.
LCSC = {
    ("10k", "R_0402_1005Metric"): "C25744",     # basic, 0402WGF1002TCE
    ("100n", "C_0402_1005Metric"): "C1525",     # basic, CL05B104KO5NNNC 16 V
    ("AP2112K-3.3", "SOT-23-5"): "C51118",      # AP2112K-3.3TRG1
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
