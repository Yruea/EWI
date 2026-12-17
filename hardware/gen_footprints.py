"""Write the three EWI custom footprints to hardware/lib/EWI.pretty.

Dimensions come from the package drawings named in each footprint's description.
Run: python hardware/gen_footprints.py  (gen_schematics.py links them by name).
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent / "lib" / "EWI.pretty"


def pad(num, x, y, w, h, shape="roundrect", paste=True, extra=""):
    layers = '"F.Cu" "F.Mask"' + (' "F.Paste"' if paste else "")
    rr = " (roundrect_rratio 0.25)" if shape == "roundrect" else ""
    return f'  (pad "{num}" smd {shape} (at {x:.3f} {y:.3f}) (size {w:.3f} {h:.3f}) (layers {layers}){rr}{extra})\n'


def rect(layer, x0, y0, x1, y1, width):
    return f'  (fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width {width}) (type solid)) (fill no) (layer "{layer}"))\n'


def line(layer, x0, y0, x1, y1, width=0.12):
    return f'  (fp_line (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width {width}) (type solid)) (layer "{layer}"))\n'


def circle(layer, x, y, r, width=0.12, fill="no"):
    return f'  (fp_circle (center {x:.3f} {y:.3f}) (end {x + r:.3f} {y:.3f}) (stroke (width {width}) (type solid)) (fill {fill}) (layer "{layer}"))\n'


def footprint(name, descr, tags, body, crt, ref_y, items, attr="smd"):
    """body/crt: (x0, y0, x1, y1) for fab outline and courtyard."""
    crt = [round(v * 20) / 20 for v in crt]  # courtyard on a 0.05 mm grid
    s = (f'(footprint "{name}" (version 20241229) (generator "ewi") (generator_version "10.0") (layer "F.Cu")\n'
         f'  (descr "{descr}")\n  (tags "{tags}")\n  (attr {attr})\n'
         f'  (property "Reference" "REF**" (at 0 {ref_y:.3f} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
         f'  (property "Value" "{name}" (at 0 {crt[3] + 1.0:.3f} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
         f'  (property "Footprint" "" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1.27 1.27))))\n'
         f'  (property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1.27 1.27))))\n'
         f'  (property "Description" "{descr}" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1.27 1.27))))\n'
         f'  (fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.08))))\n'
         + rect("F.Fab", *body, 0.1) + rect("F.CrtYd", *crt, 0.05) + "".join(items) + ")\n")
    (OUT / f"{name}.kicad_mod").write_text(s, encoding="utf8")
    return s


def bq25185():
    """TI DLH0010A WSON-10, 2 x 2 mm, 0.4 mm pitch. Land pattern from the TI example board layout
    (BQ25185 datasheet SLUSF65B, DLH0010A pages): pads 0.5 x 0.2, 2.1 mm centre to centre, thermal pad
    0.9 x 1.5, paste 0.85 x 1.38 (88 %). Pins 1-5 down the left side, 6-10 up the right."""
    items = []
    for i in range(5):
        y = -0.8 + 0.4 * i
        items.append(pad(i + 1, -1.05, y, 0.5, 0.2))
        items.append(pad(10 - i, 1.05, y, 0.5, 0.2))
    items.append(pad(11, 0, 0, 0.9, 1.5, paste=False))  # thermal pad: GND
    items.append('  (pad "" smd roundrect (at 0 0) (size 0.85 1.38) (layers "F.Paste") (roundrect_rratio 0.05))\n')
    b = 1.0  # half body
    items += [line("F.SilkS", -0.7, -b - 0.12, 0.7, -b - 0.12), line("F.SilkS", -0.7, b + 0.12, 0.7, b + 0.12),
              circle("F.SilkS", -1.05, -1.4, 0.08, 0.16, "yes"), line("F.Fab", -b, -0.6, -0.6, -b)]
    return footprint("TI_WSON-10_2x2mm_P0.4mm_DLH0010A", "TI DLH0010A WSON-10 2x2 mm 0.4 mm pitch, thermal pad 0.9x1.5 (BQ25185)",
                     "WSON DLH BQ25185", (-1.1, -b, 1.1, b), (-1.55, -1.55, 1.55, 1.55), -2.2, items)


def ms4525do():
    """TE MS4525DO, single side port, J-lead (ordering code SS...S). Package drawing, datasheet
    07/2023 page 12: 4 leads per side at 2.54 mm (0.100 in), lead width 0.5 mm, lead span 12.7 mm
    overall and 10.4 mm inside the J bend, body 9.9 mm, port 7.5 mm beyond the body, its axis 4.3 mm from
    the pin 5-8 lead edge (2.05 mm toward pins 5-8).
    TE's PCB layout note was not obtained: pads span the J contact (10.4 to 12.7 mm) with 0.4 mm
    extra each way. Pins 1-4 up the right side, 5-8 down the left (top view), port at +Y."""
    items = []
    px, pl, pw = (10.4 + 12.7) / 4, (12.7 - 10.4) / 2 + 0.8, 1.0
    for i in range(4):
        y = 3.81 - 2.54 * i
        items.append(pad(i + 1, px, y, pl, pw))
        items.append(pad(5 + i, -px, -y, pl, pw))
    bw, bh, port = 10.4 / 2, 9.9 / 2, 7.5
    items += [rect("F.Fab", -2.05 - 1.05, bh, -2.05 + 1.05, bh + port, 0.1),  # barb, 2.1 mm
              line("F.SilkS", -bw + 0.9, -bh - 0.12, bw - 0.9, -bh - 0.12), line("F.SilkS", -bw + 0.9, bh + 0.12, bw - 0.9, bh + 0.12),
              circle("F.SilkS", px, 5.0, 0.15, 0.3, "yes")]
    return footprint("TE_MS4525DO_SS_J-Lead", "TE MS4525DO single side port, J-lead (pin style S), 8 pins 2.54 mm, port 7.5 mm at +Y",
                     "MS4525DO pressure sensor", (-bw, -bh, bw, bh), (-px - pl / 2 - 0.25, -bh - 0.25, px + pl / 2 + 0.25, bh + port + 0.25), -bh - 1.2, items)


def mp3v5004gp():
    """NXP case 1369-01 (98ASA99303D), 8-lead SOP with side port. Minimum recommended footprint,
    MPxx5004 datasheet section 4.2: pads 2.54 x 1.52 mm, 2.54 mm pitch, 16.76 mm row-to-row.
    Body 12.32 x 12.32 max, port F = 6.47 max beyond the body at +Y, its axis N = 2.15 mm off centre
    toward pins 5-8.
    Pins 1-4 up the right side, 5-8 down the left."""
    items = []
    for i in range(4):
        y = 3.81 - 2.54 * i
        items.append(pad(i + 1, 8.38, y, 2.54, 1.52))
        items.append(pad(5 + i, -8.38, -y, 2.54, 1.52))
    b, port = 12.32 / 2, 6.47
    items += [rect("F.Fab", -2.15 - 1.46, b, -2.15 + 1.46, b + port, 0.1),  # port, T = 2.92 min
              line("F.SilkS", -b, -b - 0.12, b, -b - 0.12), line("F.SilkS", -b, b + 0.12, b, b + 0.12),
              circle("F.SilkS", 8.38, 5.4, 0.15, 0.3, "yes")]
    return footprint("NXP_SOP-8_Case1369_SidePort", "NXP case 1369-01 (98ASA99303D) SOP-8 side port, 2.54 mm pitch (MP3V5004GP, MPXV5004GP)",
                     "SOP pressure sensor MPXV5004", (-b, -b, b, b), (-9.9, -b - 0.25, 9.9, b + port + 0.25), -b - 1.2, items)


# Board mounting: an SMT threaded spacer on the part side. A screw from outside the body's back wall comes up
# through a printed pillar into it. Sizes follow PEM's SMTSO-M2 pattern for 1.6 mm boards (the "+1.53"
# shank in the part name). ASSUMPTION: the YIYUAN datasheet could not be read; confirm the hole and pad
# against its drawing before ordering.
STANDOFF = dict(hole=4.25, pad=6.6, flange=5.56, height=3.0, keepout=3.5)


def smt_standoff():
    d = STANDOFF
    r = d["pad"] / 2
    items = [f'  (pad "1" thru_hole circle (at 0 0) (size {d["pad"]:.3f} {d["pad"]:.3f}) (drill {d["hole"]:.3f})'
             f' (layers "*.Cu" "F.Mask" "F.Paste"))\n',
             circle("F.SilkS", 0, 0, r + 0.25, 0.12), circle("F.Fab", 0, 0, d["flange"] / 2, 0.1)]
    k = d["keepout"]
    return footprint("SMT_Standoff_M2_D5.56_L3", "M2 SMT threaded spacer, 5.56 mm flange, 3 mm tall, 1.53 mm shank"
                     " (YIYUAN SMTSOM230BTR, LCSC C5221851); board-only, no net",
                     "standoff spacer M2 SMTSO mounting", (-r, -r, r, r), (-k, -k, k, k), -k - 1.0, items,
                     attr="smd board_only")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for f in (bq25185, ms4525do, mp3v5004gp, smt_standoff):
        s = f()
        n = s.count('(pad "') - s.count('(pad ""')
        assert n == {"bq25185": 11, "ms4525do": 8, "mp3v5004gp": 8, "smt_standoff": 1}[f.__name__], (f.__name__, n)
        print(f.__name__, n, "pads")
