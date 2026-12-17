"""Read KiCad .kicad_sym symbols: s-expression blocks, pins, derived symbols."""
import os
from pathlib import Path
import re

# KiCad 10 libraries: KICAD_SHARE, else the default per-user Windows install
SHARE = Path(os.environ.get("KICAD_SHARE") or Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "KiCad" / "10.0" / "share" / "kicad")


def block(text, start, i=None):
    i = text.index(start) if i is None else i
    d = 0
    for j in range(i, len(text)):
        d += (text[j] == "(") - (text[j] == ")")
        if d == 0:
            return text[i:j + 1]


def top_symbol(text, name):
    """Top-level (symbol "name" ...) block, flattened if it extends a parent."""
    b = block(text, f'(symbol "{name}"\n') if f'(symbol "{name}"\n' in text else block(text, f'(symbol "{name}" ')
    m = re.search(r'\(extends "([^"]+)"\)', b)
    if not m:
        return b
    parent = top_symbol(text, m.group(1))
    body = parent.replace(f'(symbol "{m.group(1)}_', f'(symbol "{name}_')
    body = body.replace(f'(symbol "{m.group(1)}"', f'(symbol "{name}"', 1)
    for prop in ("Footprint", "Datasheet", "Description"):  # child's own values win
        cm = re.search(rf'\(property "{prop}" "([^"]*)"', b)
        if cm:
            body = re.sub(rf'(\(property "{prop}" ")[^"]*"', lambda x: x.group(1) + cm.group(1).replace("\\", "\\\\") + '"', body, count=1)
    return body


def lib_symbol(libname, name, libdir=None):
    path = (libdir or SHARE / "symbols") / f"{libname}.kicad_sym"
    return top_symbol(path.read_text(encoding="utf8"), name)


def pins(sym):
    """[(unit, number, name, x, y, angle, type, hidden)] from a flattened symbol block."""
    out = []
    for um in re.finditer(r'\(symbol "[^"]+_(\d+)_(\d+)"', sym):
        unit, style = int(um.group(1)), int(um.group(2))
        if style > 1:
            continue
        sub = block(sym, None, um.start())
        for pm in re.finditer(r'\(pin (\w+) \w+', sub):
            p = block(sub, None, pm.start())
            at = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', p)
            name = re.search(r'\(name "([^"]*)"', p).group(1)
            num = re.search(r'\(number "([^"]*)"', p).group(1)
            hidden = "(hide yes)" in p.split("(name")[0]
            out.append((unit, num, name, float(at.group(1)), float(at.group(2)), int(float(at.group(3) or 0)), pm.group(1), hidden))
    return out


def prop(sym, key):
    m = re.search(rf'\(property "{key}" "([^"]*)"', sym)
    return m.group(1) if m else ""
