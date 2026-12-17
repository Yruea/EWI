"""Generate the EWI schematics (KiCad 10) from the netlists in this file.

One table per board drives everything: each part is placed on the page, every pin gets a
short wire and a net label, unused pins get a no-connect flag. KiCad ERC then checks it.

Run:  python hardware/gen_schematics.py      (needs KiCad 10 installed, see kisym.SHARE)
Out:  hardware/<board>/<board>.kicad_sch, ERC reports and PDFs next to them.

Sources for the values: docs/SPEC.md, docs/block-diagram.md, hardware/README.md.
"""
import json
import math
import re
import subprocess
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kisym import SHARE, block, lib_symbol, pins, prop  # noqa: E402

HERE = Path(__file__).resolve().parent
CLI = SHARE.parent.parent / "bin" / "kicad-cli.exe"
G = 2.54  # grid
uid = lambda *k: str(uuid.uuid5(uuid.NAMESPACE_URL, "ewi/" + "/".join(map(str, k))))

# ---------------------------------------------------------------- custom symbols (lib/EWI.kicad_sym)
# Pin tables from the datasheets named in hardware/README.md. (number, name, electrical type)
CUSTOM = {
    "BQ25185": dict(
        ref="U", fp="EWI:TI_WSON-10_2x2mm_P0.4mm_DLH0010A", ds="https://www.ti.com/lit/gpn/bq25185",
        desc="1 A linear charger with power path, SYS 4.5 V, WSON-10 (DLH 2x2 mm)",
        left=[("10", "IN", "power_in"), ("4", "~{CE}", "input"), ("7", "ILIM/VSET", "passive"), ("8", "ISET", "passive"), ("6", "TS/MR", "passive"), ("5", "GND", "power_in"), ("11", "EP", "passive")],
        right=[("1", "SYS", "power_out"), ("2", "BAT", "passive"), ("9", "STAT1", "open_collector"), ("3", "STAT2", "open_collector")]),
    "MS4525DO": dict(
        ref="U", fp="EWI:TE_MS4525DO_SS_J-Lead", ds="https://www.te.com/commerce/DocumentDelivery/DDEController?Action=showdoc&DocId=Data+Sheet%7FMS4525DO%7FC2%7Fpdf%7FEnglish%7FENG_DS_MS4525DO_C2.pdf",
        desc="Digital pressure sensor, I2C, 14-bit",
        left=[("2", "SUPPLY", "power_in"), ("1", "GND", "power_in")],
        right=[("3", "SDA", "bidirectional"), ("4", "SCL", "input"), ("5", "INT", "output"), ("6", "NC", "no_connect"), ("7", "NC", "no_connect"), ("8", "NC", "no_connect")]),
    "MP3V5004GP": dict(
        ref="U", fp="EWI:NXP_SOP-8_Case1369_SidePort", ds="https://www.nxp.com.cn/docs/en/data-sheet/MPXV5004G.pdf",
        desc="0-3.92 kPa gauge pressure sensor, analog out, 3 V. Pins 1, 5-8 are internal: do not connect",
        left=[("2", "VS", "power_in"), ("3", "GND", "power_in")],
        right=[("4", "VOUT", "output"), ("1", "DNC", "no_connect"), ("5", "DNC", "no_connect"), ("6", "DNC", "no_connect"), ("7", "DNC", "no_connect"), ("8", "DNC", "no_connect")]),
}


def custom_symbol(name, d):
    n = max(len(d["left"]), len(d["right"]))
    h = (n + 1) * G
    w = 7 * G
    def pin_block(side, i, num, pname, ptype):
        x = -w / 2 - G if side == "L" else w / 2 + G
        y = h / 2 - G * (i + 1)
        ang = 0 if side == "L" else 180
        return (f'(pin {ptype} line (at {x:.2f} {y:.2f} {ang}) (length {G}) (name "{pname}" (effects (font (size 1.27 1.27)))) '
                f'(number "{num}" (effects (font (size 1.27 1.27)))))')
    p = [pin_block("L", i, *t) for i, t in enumerate(d["left"])] + [pin_block("R", i, *t) for i, t in enumerate(d["right"])]
    props = (f'(property "Reference" "{d["ref"]}" (at 0 {h/2 + 1.5:.2f} 0) (effects (font (size 1.27 1.27))))'
             f'(property "Value" "{name}" (at 0 {-h/2 - 1.5:.2f} 0) (effects (font (size 1.27 1.27))))'
             f'(property "Footprint" "{d["fp"]}" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))'
             f'(property "Datasheet" "{d["ds"]}" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))'
             f'(property "Description" "{d["desc"]}" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))')
    return (f'(symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes) {props}'
            f'(symbol "{name}_0_1" (rectangle (start {-w/2:.2f} {h/2:.2f}) (end {w/2:.2f} {-h/2:.2f}) (stroke (width 0.254) (type default)) (fill (type background))))'
            f'(symbol "{name}_1_1" {" ".join(p)}))')


def write_custom_lib():
    (HERE / "lib").mkdir(exist_ok=True)
    body = "\n".join(custom_symbol(k, v) for k, v in CUSTOM.items())
    (HERE / "lib" / "EWI.kicad_sym").write_text(f'(kicad_symbol_lib (version 20241209) (generator "ewi") (generator_version "10.0")\n{body})\n', encoding="utf8")


# ---------------------------------------------------------------- part helpers
FP_R = {"0402": "Resistor_SMD:R_0402_1005Metric", "1206": "Resistor_SMD:R_1206_3216Metric"}
FP_C = {"0402": "Capacitor_SMD:C_0402_1005Metric", "0603": "Capacitor_SMD:C_0603_1608Metric", "0805": "Capacitor_SMD:C_0805_2012Metric"}


def P(ref, sym, value, nets, fp=None, note=""):
    lib, name = sym.split(":")
    return dict(ref=ref, lib=lib, name=name, value=value, nets=nets, fp=fp, note=note)


def R(ref, value, a, b, size="0402", note=""):
    return P(ref, "Device:R", value, {"1": a, "2": b}, FP_R[size], note)


def C(ref, value, a, b, size=None, note=""):
    size = size or ("0402" if value.endswith("n") or value.endswith("p") else "0603" if value in ("1u", "2.2u") else "0805")
    return P(ref, "Device:C", value, {"1": a, "2": b}, FP_C[size], note)


def FLAG(ref, net):
    return P(ref, "power:PWR_FLAG", "PWR_FLAG", {"1": net})


NC = None  # pin left unconnected on purpose (gets a no-connect flag)

# ---------------------------------------------------------------- main board
ESP = {  # ESP32-S3-MINI-1 pin number -> net. GPIO plan: docs/block-diagram.md section 4
    "1": "GND", "2": "GND", "3": "+3V3", "4": "BTN_MENU", "5": "BITE_ADC", "6": "VBAT_SENSE", "7": NC,
    "8": "I2S_BCK", "9": "I2S_LRCK", "10": "I2S_DIN", "11": "DAC_XSMT", "12": "SDA0", "13": "SCL0",
    "14": "KEY_EN_N", "15": "KEY_PL", "16": "KEY_SCK", "17": "KEY_QH", "18": NC, "19": "AMP_EN",
    "20": "CHG_STAT1", "21": "MIDI_TX", "22": "CHG_STAT2", "23": "USB_DN", "24": "USB_DP", "25": "LED",
    "26": NC, "27": NC, "28": NC, "29": NC, "30": NC, "31": NC, "32": NC, "33": NC,
    "34": "SDA1", "35": "SCL1", "36": "BTN_UP", "37": "BTN_DOWN", "38": NC, "39": "U0TXD", "40": "U0RXD",
    "41": NC, "44": NC, "45": "ESP_EN",
    **{str(n): "GND" for n in (42, 43, *range(46, 66))},
}

MAIN = {
    "USB-C and protection": [
        P("J1", "Connector:USB_C_Receptacle_USB2.0_14P", "USB-C", {"A1": "GND", "A4": "VBUS", "A5": "CC1", "A6": "USB_DP", "A7": "USB_DN", "A9": "VBUS", "A12": "GND",
          "B1": "GND", "B4": "VBUS", "B5": "CC2", "B6": "USB_DP", "B7": "USB_DN", "B9": "VBUS", "B12": "GND", "SH": "GND"}, "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12"),
        R("R1", "5.1k", "CC1", "GND", note="USB-C sink Rd"), R("R2", "5.1k", "CC2", "GND", note="USB-C sink Rd"),
        P("U1", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", {"1": "USB_DP", "6": "USB_DP", "3": "USB_DN", "4": "USB_DN", "2": "GND", "5": "VBUS"}),
        C("C1", "10u", "VBUS", "GND", note="25 V X5R"), FLAG("#FLG01", "VBUS"), FLAG("#FLG02", "GND"),
    ],
    "Charger and battery": [
        P("U2", "EWI:BQ25185", "BQ25185", {"10": "VBUS", "4": "GND", "7": "ILIM", "8": "ISET", "6": "BAT_NTC", "5": "GND", "1": "SYS", "2": "BAT", "9": "CHG_STAT1", "3": "CHG_STAT2", "11": "GND"},
          note="Thermal pad to GND"),
        R("R3", "18k", "ILIM", "GND", note="1 %: VBATREG 4.2 V, input limit 500 mA (Table 6-1)"),
        R("R4", "1k", "ISET", "GND", note="1 %: ICHG = 300 AOhm / 1 k = 300 mA"),
        C("C2", "10u", "SYS", "GND", note="25 V"), C("C3", "4.7u", "BAT", "GND"),
        R("R5", "10k", "CHG_STAT1", "+3V3"), R("R6", "10k", "CHG_STAT2", "+3V3"),
        P("J2", "Connector_Generic:Conn_01x03", "Battery 1S 2000 mAh, 10k NTC", {"1": "BAT", "2": "BAT_NTC", "3": "GND"}, "Connector_JST:JST_PH_S3B-PH-SM4-TB_1x03-1MP_P2.00mm_Horizontal",
          note="Cell with 10 k / B3435 NTC, as the BQ25185 TS input expects"),
        R("R7", "1M", "BAT", "VBAT_SENSE", note="Battery level divider, 2 uA"), R("R8", "1M", "VBAT_SENSE", "GND"), C("C4", "100n", "VBAT_SENSE", "GND"),
    ],
    "Power switch and regulators": [
        P("SW1", "Switch:SW_SPST", "Power", {"1": "SYS", "2": "PWR_EN"}, "Button_Switch_SMD:SW_SPDT_PCM12", note="Slide switch, enables both LDOs"),
        R("R9", "100k", "PWR_EN", "GND"),
        P("U3", "Regulator_Linear:AP2112K-3.3", "AP2112K-3.3", {"1": "SYS", "2": "GND", "3": "PWR_EN", "4": NC, "5": "+3V3"}),
        C("C5", "1u", "SYS", "GND"), C("C6", "10u", "+3V3", "GND"),
        P("U4", "Regulator_Linear:TPS7A20xxxDBV", "TPS7A2033PDBV", {"1": "SYS", "2": "GND", "3": "PWR_EN", "4": NC, "5": "A3V3"}, note="Low-noise rail for DAC and headphone amp"),
        C("C7", "1u", "SYS", "GND"), C("C8", "1u", "A3V3", "GND"),
    ],
    "MCU": [
        P("U5", "RF_Module:ESP32-S3-MINI-1", "ESP32-S3-MINI-1-N8", ESP),
        C("C9", "10u", "+3V3", "GND"), C("C10", "100n", "+3V3", "GND"),
        R("R10", "10k", "ESP_EN", "+3V3"), C("C11", "1u", "ESP_EN", "GND"),
    ],
    "Buttons, LED, OLED": [
        P("SW2", "Switch:SW_Push", "MENU / BOOT", {"1": "BTN_MENU", "2": "GND"}, "Button_Switch_SMD:SW_SPST_TL3342"),
        R("R11", "10k", "BTN_MENU", "+3V3", note="GPIO0 strapping pull-up"),
        P("SW3", "Switch:SW_Push", "UP", {"1": "BTN_UP", "2": "GND"}, "Button_Switch_SMD:SW_SPST_TL3342"),
        P("SW4", "Switch:SW_Push", "DOWN", {"1": "BTN_DOWN", "2": "GND"}, "Button_Switch_SMD:SW_SPST_TL3342"),
        R("R12", "1k", "LED", "LED_A"), P("D1", "Device:LED", "Status", {"2": "LED_A", "1": "GND"}, "LED_SMD:LED_0603_1608Metric"),
        P("J3", "Connector_Generic:Conn_01x04", "OLED SSD1306 128x64", {"1": "GND", "2": "+3V3", "3": "SCL1", "4": "SDA1"}, "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
          note="Pin order of common 4-pin SSD1306 modules; check against the module bought"),
        R("R13", "4.7k", "SDA1", "+3V3"), R("R14", "4.7k", "SCL1", "+3V3"),
    ],
    "Neck board link (breath, bite)": [
        P("J4", "Connector_Generic:Conn_01x05", "To neck board", {"1": "+3V3", "2": "GND", "3": "SDA0", "4": "SCL0", "5": "BITE_RAW"}, "Connector_JST:JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal"),
        R("R15", "4.7k", "SDA0", "+3V3"), R("R16", "4.7k", "SCL0", "+3V3"),
        R("R17", "1k", "BITE_RAW", "BITE_ADC", note="ADC RC, fc 482 Hz"), C("C12", "330n", "BITE_ADC", "GND"),
    ],
    "Key boards link": [
        P("Q1", "Transistor_FET:AO3401A", "AO3401A", {"1": "KEY_EN_N", "2": "+3V3", "3": "KEY_VDD"}, note="Key sensor rail, strobed 100 us every 1 ms"),
        R("R18", "100k", "KEY_EN_N", "+3V3", note="Rail off at reset"),
        P("J5", "Connector_Generic:Conn_01x07", "To upper key board", {"1": "+3V3", "2": "KEY_VDD", "3": "GND", "4": "KEY_SCK", "5": "KEY_PL", "6": "KEY_QH", "7": "KEY_CHAIN"},
          "Connector_JST:JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal"),
        P("J6", "Connector_Generic:Conn_01x07", "To lower key board", {"1": "+3V3", "2": "KEY_VDD", "3": "GND", "4": "KEY_SCK", "5": "KEY_PL", "6": "KEY_CHAIN", "7": "GND"},
          "Connector_JST:JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal", note="Pin 7 ties the end of the shift chain low"),
    ],
    "Audio: DAC and headphone amp": [
        P("U6", "Audio:PCM5102A", "PCM5102A", {"1": "A3V3", "2": "CAPP", "3": "GND", "4": "CAPM", "5": "VNEG", "6": "DAC_L", "7": "DAC_R", "8": "A3V3", "9": "GND",
          "10": "GND", "11": "GND", "12": "GND", "13": "I2S_BCK", "14": "I2S_DIN", "15": "I2S_LRCK", "16": "GND", "17": "DAC_XSMT", "18": "LDOO", "19": "GND", "20": "+3V3"},
          note="SCK grounded: internal PLL from BCK. FMT low: I2S. FLT, DEMP low"),
        C("C13", "2.2u", "CAPP", "CAPM"), C("C14", "2.2u", "VNEG", "GND"), C("C15", "1u", "LDOO", "GND"),
        C("C16", "10u", "A3V3", "GND"), C("C17", "100n", "A3V3", "GND"), C("C18", "100n", "+3V3", "GND"),
        R("R19", "10k", "DAC_XSMT", "GND", note="Muted until firmware is ready"),
        C("C19", "1u", "DAC_L", "AMP_INL_P"), C("C20", "1u", "AMP_INL_N", "GND"), C("C21", "1u", "DAC_R", "AMP_INR_P"), C("C22", "1u", "AMP_INR_N", "GND"),
        P("U7", "Amplifier_Audio:TPA6132A2RTE", "TPA6132A2", {"1": "AMP_INL_N", "2": "AMP_INL_P", "3": "AMP_INR_P", "4": "AMP_INR_N", "5": "HP_R", "6": "GND", "7": "GND",
          "8": "HPVSS", "9": "CPN", "10": "GND", "11": "CPP", "12": "HPVDD", "13": "AMP_EN", "14": "A3V3", "15": "GND", "16": "HP_L", "17": "GND"},
          note="G0 = G1 = 0: -6 dB, keeps the 2.1 Vrms DAC out of clipping"),
        C("C23", "1u", "CPP", "CPN"), C("C24", "1u", "HPVDD", "GND"), C("C25", "1u", "HPVSS", "GND"), C("C26", "2.2u", "A3V3", "GND"),
        FLAG("#FLG03", "HPVSS"), FLAG("#FLG04", "HPVDD"),
        P("J7", "Connector_Audio:AudioJack4", "Headphones", {"T": "HP_L", "R1": "HP_R", "R2": "GND", "S": "GND"}, "Connector_Audio:Jack_3.5mm_PJ320D_Horizontal"),
    ],
    "MIDI out, TRS type A": [
        R("R20", "33", "+3V3", "MIDI_SRC", size="1206", note="CA-033 RA for 3.3 V, 0.5 W"),
        R("R21", "10", "MIDI_TX", "MIDI_SINK", note="CA-033 RC for 3.3 V"),
        P("J8", "Connector_Audio:AudioJack4", "MIDI OUT (TRS-A)", {"R1": "MIDI_SRC", "T": "MIDI_SINK", "R2": "GND", "S": "GND"}, "Connector_Audio:Jack_3.5mm_PJ320D_Horizontal",
          note="Type A: ring = DIN pin 4, tip = DIN pin 5, sleeve = pin 2 (assumed, RP-054 drawing not read)"),
    ],
    # Rev 0.2: bare pads for bring-up (docs/bringup.md). Not assembled: the footprint keeps them out of the BOM and CPL.
    # TP1-TP4 are 1.0 mm to fit beside the ESP32 with room for their labels; the power pads are 1.5 mm.
    "Test points": [
        *(P(f"TP{i + 1}", "Connector:TestPoint", net, {"1": net}, f"TestPoint:TestPoint_Pad_D{1.0 if i < 4 else 1.5}mm", note=note) for i, (net, note) in enumerate([
            ("U0TXD", "Serial log out, 115200 baud: the ESP-IDF console (native USB is MIDI)"), ("U0RXD", "Serial in"),
            ("ESP_EN", "Short to GND to reset"), ("GND", "Ground for the serial adapter"),
            ("VBUS", ""), ("SYS", ""), ("BAT", ""), ("+3V3", ""), ("GND", ""), ("A3V3", ""), ("GND", "Ground at the audio end")])),
    ],
}

# ---------------------------------------------------------------- neck board
NECK = {
    "Breath sensor": [
        P("U1", "EWI:MS4525DO", "MS4525DO-SS3AI001GS", {"2": "+3V3", "1": "GND", "3": "SDA0", "4": "SCL0", "5": NC, "6": NC, "7": NC, "8": NC},
          note="1 psi gauge, 3.3 V, I2C 0x28 (code I). Ordering code to confirm with TE"),
        C("C1", "100n", "+3V3", "GND", note="Within 2 cm of the sensor (datasheet)"),
    ],
    "Bite sensor": [
        P("U2", "EWI:MP3V5004GP", "MP3V5004GP", {"2": "+3V3", "3": "GND", "4": "BITE_RAW", "1": NC, "5": NC, "6": NC, "7": NC, "8": NC}),
        C("C2", "1u", "+3V3", "GND"), C("C3", "10n", "+3V3", "GND"), C("C4", "470p", "BITE_RAW", "GND", note="Output filter from the MPxx5004 application figure"),
    ],
    "Link to main board": [
        P("J1", "Connector_Generic:Conn_01x05", "To main board", {"1": "+3V3", "2": "GND", "3": "SDA0", "4": "SCL0", "5": "BITE_RAW"}, "Connector_JST:JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal"),
        FLAG("#FLG01", "+3V3"), FLAG("#FLG02", "GND"),
    ],
}


# ---------------------------------------------------------------- key boards
def key_board(first_key, n_keys, chain_note):
    """n_keys hall switches with pull-ups into a chain of 74HC165 (8 inputs each)."""
    regs = math.ceil(n_keys / 8)
    sensors, shift = [], []
    for i in range(n_keys):
        k = f"K{first_key + i:02d}"
        sensors += [P(f"U{i + 1}", "Sensor_Magnetic:DRV5033FAxDBZ", "DRV5033FAQDBZR", {"1": "KEY_VDD", "2": k, "3": "GND"}),
                    R(f"R{i + 1}", "10k", k, "KEY_VDD"), C(f"C{i + 1}", "10n", "KEY_VDD", "GND")]
    for r in range(regs):
        ins = {d: (f"K{first_key + r * 8 + j:02d}" if r * 8 + j < n_keys else "GND") for j, d in enumerate(("11", "12", "13", "14", "3", "4", "5", "6"))}
        q7 = "KEY_QH" if r == 0 else f"CHAIN{r}"
        ds = "KEY_DS" if r == regs - 1 else f"CHAIN{r + 1}"
        shift += [P(f"U{n_keys + r + 1}", "74xx:74HC165", "74HC165PW", {"1": "KEY_PL", "2": "KEY_SCK", **ins, "7": NC, "8": "GND", "9": q7, "10": ds, "15": "GND", "16": "+3V3"},
                    "Package_SO:TSSOP-16_4.4x5mm_P0.65mm"),
                  C(f"C{n_keys + r + 1}", "100n", "+3V3", "GND")]
    link = [P("J1", "Connector_Generic:Conn_01x07", "To main board", {"1": "+3V3", "2": "KEY_VDD", "3": "GND", "4": "KEY_SCK", "5": "KEY_PL", "6": "KEY_QH", "7": "KEY_DS"},
              "Connector_JST:JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal", note=chain_note),
            C(f"C{n_keys + regs + 1}", "1u", "KEY_VDD", "GND"),
            FLAG("#FLG01", "+3V3"), FLAG("#FLG02", "GND"), FLAG("#FLG03", "KEY_VDD")]
    return {"Hall key sensors": sensors, "Shift registers": shift, "Link to main board": link}


BOARDS = {
    "ewi-main": ("EWI main board", MAIN),
    "ewi-neck": ("EWI neck board: breath and bite", NECK),
    "ewi-keys-upper": ("EWI upper key board (left hand)", key_board(1, 12, "Pin 7 KEY_DS comes from the lower board via the main board")),
    "ewi-keys-lower": ("EWI lower key board (right hand)", key_board(13, 10, "Pin 7 KEY_DS is tied low on the main board")),
}


# ---------------------------------------------------------------- schematic writer
class Sheet:
    def __init__(self, name, title):
        self.name, self.title, self.items, self.root, self.libs = name, title, [], uid(name, "root"), {}
        self.n = 0

    def _id(self, *k):
        self.n += 1
        return uid(self.name, self.n, *k)

    def libsym(self, lib, name):
        key = f"{lib}:{name}"
        if key not in self.libs:
            text = lib_symbol(lib, name, HERE / "lib" if lib == "EWI" else None)
            self.libs[key] = text.replace(f'(symbol "{name}"', f'(symbol "{key}"', 1)
        return self.libs[key]

    def place(self, part, x, y):
        sym = self.libsym(part["lib"], part["name"])
        ps = pins(sym)
        units = sorted({u for u, *_ in ps if u > 0}) or [1]
        fp = part["fp"] if part["fp"] is not None else prop(sym, "Footprint")
        is_flag = part["lib"] == "power"
        for unit in units:
            upins = [p for p in ps if p[0] in (0, unit)]
            top, bot = self.vert_ext(upins, part)
            side_only = all(q[5] in (90, 270) for q in upins)
            if side_only:  # vertical 2-3 pin part: text to the right of the body
                ref_at, val_at, just = (2.5, -1.0), (2.5, 1.5), "(justify left)"
            else:
                ref_at, val_at, just = (0, -self.half_h(upins) - top - 1.5), (0, self.half_h(upins) + bot + 2.5), ""
            props = "".join(
                f'(property "{k}" "{v}" (at {x + dx:.2f} {y + dy:.2f} 0) {"(hide yes) " if hide else ""}(effects (font (size 1.27 1.27)) {j}))'
                for k, v, (dx, dy), hide, j in (("Reference", part["ref"], ref_at, is_flag, just), ("Value", part["value"], val_at, False, just),
                                                ("Footprint", fp, (0, 0), True, ""), ("Datasheet", prop(sym, "Datasheet"), (0, 0), True, ""), ("Description", part["note"] or prop(sym, "Description"), (0, 0), True, "")))
            pin_ids = "".join(f'(pin "{p[1]}" (uuid "{uid(self.name, part["ref"], unit, p[1])}"))' for p in upins)
            self.items.append(f'(symbol (lib_id "{part["lib"]}:{part["name"]}") (at {x:.2f} {y:.2f} 0) (unit {unit}) (exclude_from_sim no) (in_bom {"no" if is_flag or str(fp).startswith("TestPoint:") else "yes"}) '
                              f'(on_board {"no" if is_flag else "yes"}) (dnp no) (uuid "{uid(self.name, part["ref"], unit)}") {props}{pin_ids}'
                              f'(instances (project "{self.name}" (path "/{self.root}" (reference "{part["ref"]}") (unit {unit})))))')
            seen = {}
            for _, num, pname, px, py, ang, ptype, hidden in upins:
                sx, sy = x + px, y - py
                key = (round(sx, 2), round(sy, 2))
                net = part["nets"].get(num, "__missing__")
                if net == "__missing__":
                    raise SystemExit(f"{self.name} {part['ref']} pin {num} ({pname}) has no net")
                if key in seen:  # stacked pins share one connection point
                    if seen[key] != net:
                        raise SystemExit(f"{part['ref']} stacked pins {num} on different nets")
                    continue
                seen[key] = net
                if net is None:
                    self.items.append(f'(no_connect (at {sx:.2f} {sy:.2f}) (uuid "{self._id()}"))')
                    continue
                out = (ang + 180) % 360
                dx, dy = {0: (G, 0), 180: (-G, 0), 90: (0, -G), 270: (0, G)}[out]
                ex, ey = sx + dx, sy + dy
                self.items.append(f'(wire (pts (xy {sx:.2f} {sy:.2f}) (xy {ex:.2f} {ey:.2f})) (stroke (width 0) (type default)) (uuid "{self._id()}"))')
                just = "left" if out in (0, 90) else "right"
                self.items.append(f'(label "{net}" (at {ex:.2f} {ey:.2f} {out}) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid "{self._id()}"))')
            x += self.width(upins, part) + G * 2  # next unit to the right

    @staticmethod
    def vert_ext(upins, part):
        """Height taken by labels on top pins (lib angle 270) and bottom pins (90)."""
        def ext(angle):
            ls = [len(part["nets"].get(q[1]) or "") for q in upins if q[5] == angle]
            return (G + max(ls) * 1.1) if ls else 0
        return ext(270), ext(90)

    @staticmethod
    def half_h(upins):
        ys = [p[4] for p in upins] or [0]
        return max(abs(min(ys)), abs(max(ys)))

    @staticmethod
    def width(upins, part):
        xs = [p[3] for p in upins] or [0]
        longest = max((len(n) for n in part["nets"].values() if n), default=0)
        return (max(xs) - min(xs)) + 2 * (G + longest * 1.1 + 2)

    def extent(self, part):
        sym = self.libsym(part["lib"], part["name"])
        ps = pins(sym)
        units = sorted({u for u, *_ in ps if u > 0}) or [1]
        w = sum(self.width([p for p in ps if p[0] in (0, u)], part) + G * 2 for u in units)
        ys = [p[4] for p in ps] or [0]
        top, bot = self.vert_ext(ps, part)
        return w, (max(ys) - min(ys)) + top + bot + 10

    def text(self, t, x, y, size=2.5):
        self.items.append(f'(text "{t}" (exclude_from_sim no) (at {x:.2f} {y:.2f} 0) (effects (font (size {size} {size}) (bold yes)) (justify left bottom)) (uuid "{self._id()}"))')

    def layout(self, blocks, page_w=560):
        """Blocks flow left to right, wrapping at page_w. Parts flow inside each block."""
        bx, by, row_h = 20.0, 30.0, 0.0
        for title, parts in blocks.items():
            dims = [self.extent(p) for p in parts]
            bw = min(max(sum(w for w, _ in dims), 60), 260)
            # rows inside the block
            rows, cur, cw = [], [], 0
            for p, (w, h) in zip(parts, dims):
                if cur and cw + w > bw:
                    rows.append(cur)
                    cur, cw = [], 0
                cur.append((p, w, h))
                cw += w
            rows.append(cur)
            bh = sum(max(h for _, _, h in r) for r in rows) + 12
            bw = max(sum(w for _, w, _ in r) for r in rows)
            if bx + bw > page_w and bx > 20:
                bx, by, row_h = 20.0, by + row_h + 10, 0.0
            self.text(title, bx, by)
            y = by + 8
            for r in rows:
                rh = max(h for _, _, h in r)
                x = bx
                for p, w, h in r:
                    px = round((x + w / 2) / G) * G
                    py = round((y + rh / 2) / G) * G
                    self.place(p, px, py)
                    x += w
                y += rh
            bx += bw + 15
            row_h = max(row_h, bh)
        return page_w + 20, by + row_h + 20

    def save(self, folder, blocks):
        w, h = self.layout(blocks)
        libs = "\n".join(self.libs.values())
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{self.name}.kicad_sch").write_text(
            f'(kicad_sch (version 20250610) (generator "ewi") (generator_version "10.0") (uuid "{self.root}") (paper "User" {math.ceil(w)} {math.ceil(h)}) '
            f'(title_block (title "{self.title}") (rev "0.1") (company "Yruea / EWI") (comment 1 "Generated by hardware/gen_schematics.py. Edit the netlist there, not here."))\n'
            f'(lib_symbols {libs})\n' + "\n".join(self.items) + '\n(sheet_instances (path "/" (page "1")))(embedded_fonts no))\n', encoding="utf8")
        (folder / f"{self.name}.kicad_pro").write_text(json.dumps({"meta": {"filename": f"{self.name}.kicad_pro", "version": 3}}, indent=2), encoding="utf8")
        (folder / "sym-lib-table").write_text('(sym_lib_table (version 7)\n  (lib (name "EWI")(type "KiCad")(uri "${KIPRJMOD}/../lib/EWI.kicad_sym")(options "")(descr "EWI custom symbols"))\n)\n', encoding="utf8")
        (folder / "fp-lib-table").write_text('(fp_lib_table (version 7)\n  (lib (name "EWI")(type "KiCad")(uri "${KIPRJMOD}/../lib/EWI.pretty")(options "")(descr "EWI custom footprints"))\n)\n', encoding="utf8")


def nets_of(blocks):
    """net -> number of connections, to catch typos (a net used once is suspicious)."""
    count = {}
    for parts in blocks.values():
        for p in parts:
            for n in p["nets"].values():
                if n:
                    count[n] = count.get(n, 0) + 1
    return count


def erc(folder, name):
    sch = folder / f"{name}.kicad_sch"
    rpt = folder / f"{name}-erc.json"
    subprocess.run([str(CLI), "sch", "erc", "--format", "json", "--severity-error", "--severity-warning", "-o", str(rpt), str(sch)], check=True, capture_output=True)
    subprocess.run([str(CLI), "sch", "export", "pdf", "-o", str(folder / f"{name}.pdf"), str(sch)], check=True, capture_output=True)
    data = json.loads(rpt.read_text(encoding="utf8"))
    # Library-table warnings depend on the local KiCad config, not on the design.
    env = {"lib_symbol_issues", "footprint_link_issues"}
    return [v for s in data.get("sheets", []) for v in s.get("violations", []) if v["type"] not in env]


if __name__ == "__main__":
    write_custom_lib()
    ok = True
    for name, (title, blocks) in BOARDS.items():
        singles = sorted(n for n, c in nets_of(blocks).items() if c == 1)
        sheet = Sheet(name, title)
        sheet.save(HERE / name, blocks)
        vio = erc(HERE / name, name)
        errs = [v for v in vio if v["severity"] == "error"]
        print(f"{name}: {len(errs)} ERC errors, {len(vio) - len(errs)} warnings; nets used once: {singles or 'none'}")
        for v in vio:
            items = "; ".join(i.get("description", "") for i in v.get("items", []))
            print(f"   [{v['severity']}] {v['type']}: {v['description']} | {items}")
        ok &= not errs
    sys.exit(0 if ok else 1)
