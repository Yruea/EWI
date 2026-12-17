"""Echelis Nightingale EWI body for Autodesk Fusion: two-tone shell, leather side pads, working sax-style keywork, boards inside.

Form: a straight body like a Roland Aerophone (flat-fronted, tapered, keys on the front face, mouthpiece in
line at the top) ending in a flared bell like a Yamaha YDS. Our own styling: maroon chassis, cream key deck
with a brass edge, oxblood leather side pads with cream piping, espresso keys with brass and ivory.

Keys work like a sax's: every key moves a magnet over its hall sensor on the key board, through a pocket
that leaves 0.8 mm of wall over the sensor (the body stays sealed against condensate).
- Main keys (B A G F E D, bis, alt F#) are plungers straight over their sensor: a brass retaining collar
  holds the cap's flange (up stop), a coil spring in the pocket lifts it, the carrier bottoming in the
  pocket is the down stop.
- Every other key is a lever. Its touch pad sits where an alto player expects it (LEVERS below), which
  can be well away from the sensor; the arm reaches back over the sensor and pivots on a pin between two
  pillars just beyond it. A spring in the pocket lifts the arm; a rubber foot on the tail is the up stop.
  So key spacing is free to follow the hand while the key boards stay as routed.

Run in Fusion: Utilities > Scripts and Add-Ins > + (this file), or through the Fusion MCP script runner
with EWI_REPO set to the repository root. It creates a new design each time (about five minutes).
Sizes live in P below. Sensor positions come from hardware/gen_pcb.py (KEYS).

Frame (mm): Y is the instrument axis, up toward the mouthpiece; Y = 0 is the body's bottom shoulder and the
bell hangs below it. +Z is the front (key deck). X matches the key boards' KiCad X. Body cross-sections are
superellipses |x/a|^n + |z/b|^n = 1. Keys are built at the origin in their own frame (out of the surface =
+Z, toward the touch pad = +Y) and moved onto the body.
"""
import ast
import math
import os
from pathlib import Path

import adsk.core
import adsk.fusion

REPO = Path(os.environ.get("EWI_REPO") or Path(globals().get("__file__", ".")).resolve().parents[1])

P = dict(  # mm
    wall=2.5,             # MJF PA12: 1.0 minimum, 1.5+ near fasteners (research notes, section 4)
    # core body cross-sections, bottom to top: (y, width, depth, superellipse n). The upper key board
    # reaches 26 mm left of the key line, which keeps the body wide up to y = 410.
    sections=((0, 56, 52, 3.0), (60, 62, 52, 3.5), (200, 66, 50, 4.5), (330, 64, 48, 4.5),
              (410, 62, 44, 4.5), (450, 42, 34, 3.0), (478, 30, 28, 2.5), (495, 26, 24, 2.0)),
    # side wings below the deck, where the hands wrap round: (y, width, depth); centred at wing_z
    wings=((40, 50, 20), (100, 78, 24), (250, 84, 24), (330, 76, 22), (375, 50, 18)),
    wing_z=-4.0, wing_n=3.0,
    # cream key deck: a plate standing deck_t proud of the maroon shell, half-width by height (y, half-width)
    deck=((15, 8), (40, 14), (120, 16), (260, 16), (300, 15), (400, 15), (450, 12), (478, 10), (488, 8)),
    deck_t=2.5,
    leather=dict(x=30.0, y=(100.0, 330.0), z=(-16.0, 5.0), t=2.0, pitch=23.0, groove=1.2),
    bell_z=9.0,           # bell axis sits toward the front, leaving the back of the shoulder for the ports
    bell_neck_r=15.0, bell_mid_y=-60.0, bell_mid_r=19.0, bell_len=110.0, bell_mouth_r=45.0,
    lower_top=250.0,      # key boards: top edge, Y
    upper_top=392.0,
    neck_board_top=455.0,
    key_clear=3.0,        # gap between a hall sensor and the inner wall
    part_h=1.2,           # SOT-23 hall sensor height above the board
    main_z=-10.0,         # main board's bare face, Z; its parts face the back
    main_bottom=3.5,      # main board's connector edge, Y (just above the shoulder wall)
    split_y=(0.0, 130.0, 265.0),  # joints: bell | bottom | middle | top; each 250 mm or less (SPEC M5)
    spigot=8.0,           # joint spigot length into the section below
    oled=dict(y=124.0, w=26.0, h=16.0, buttons_y=104.0),  # on the back, under the right thumb
    thumb_rest_y=200.0, strap_ring_y=318.0,
    battery=(50.0, 34.0, 10.0),  # 103450-size 1S 2000 mAh cell, L x W x T
    battery_y=20.0,
    # keys
    pocket_floor=0.8,            # wall left over each sensor at the bottom of a key pocket
    plunger_travel=2.0, lever_travel=1.5,  # magnet travel; lever touch travel is longer by the arm ratio
    magnet=(4.0, 2.0),    # N52 disc, diameter x height (SPEC M13: confirm against the hall sensor's range)
    pivot=6.0,            # lever pivot distance beyond the sensor
    turret=(4.8, 4.0),    # raised boss round a lever key's pocket: radius, height
)

COLOURS = {  # name: (Fusion library appearance, RGB tint or None)
    "Chassis maroon": ("Plastic - Glossy (Red)", (92, 22, 34)),
    "Deck cream": ("Plastic - Matte (White)", (233, 222, 200)),
    "Leather oxblood": ("Leather - Weathered", (74, 18, 24)),
    "Key espresso": ("Plastic - Glossy (Black)", (42, 27, 22)),
    "Pearl ivory": ("Plastic - Glossy (White)", (246, 239, 226)),
    "Brass": ("Brass - Polished", None),
    "Nickel": ("Nickel - Satin", None),
    "Rubber": ("Rubber - Soft", None),
    "Glass": ("Plastic - Glossy (Black)", None),
}

PEARL = ("B (LH1)", "A (LH2)", "G (LH3)", "F (RH1)", "E (RH2)", "D (RH3)")
SMALL_PEARL = ("bis Bb", "alt F#")
LEVERS = {  # label: touch point (x, y) on the surface, pad (length, width at bottom, width at top), and
    # options: "far" puts the pivot beyond the pad instead of behind the sensor (the two pinky keys, whose
    # sensors are too close together for two pivots between them); "one post" hangs the hinge on the outer
    # pillar only (high F#, whose inner pillar would hit the alt F# key)
    "octave (thumb, back)": ((6.0, 368.0), (16.0, 11.0, 12.0)),
    "palm D": ((-26.0, 394.0), (15.0, 9.0, 11.0)),
    "palm Eb": ((-30.0, 378.0), (15.0, 9.0, 11.0)),
    "palm F": ((-26.0, 362.0), (15.0, 9.0, 11.0)),
    "G# (pinky table)": ((-17.0, 319.0), (16.0, 9.0, 10.0)),
    "low C#": ((-26.0, 288.0), (13.0, 8.0, 9.0)),
    "low B": ((-13.0, 286.0), (13.0, 8.0, 9.0)),
    "low Bb": ((-19.0, 272.0), (13.0, 8.0, 9.0)),
    "high E (side)": ((28.0, 240.0), (14.0, 6.5, 7.0)),
    "side C": ((28.0, 224.0), (14.0, 6.5, 7.0)),
    "side Bb": ((28.0, 208.0), (14.0, 6.5, 7.0)),
    "high F# (side)": ((25.0, 191.0), (12.0, 6.5, 7.0), "one post"),
    "low Eb (pinky)": ((13.0, 177.0), (10.0, 8.0, 9.0), "far"),
    "low C (pinky)": ((12.0, 145.0), (10.0, 8.0, 9.0), "far"),
}


def mm(v):
    return v / 10.0  # Fusion API lengths are cm


def pt(x, y, z=0.0):
    return adsk.core.Point3D.create(mm(x), mm(y), mm(z))


def vec(x, y, z):
    v = adsk.core.Vector3D.create(x, y, z)
    v.normalize()
    return v


def val(v):
    return adsk.core.ValueInput.createByReal(mm(v))


def section_at(y):
    """(width, depth, n) linearly interpolated between the defined sections."""
    s = P["sections"]
    for (y0, w0, d0, n0), (y1, w1, d1, n1) in zip(s, s[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return w0 + t * (w1 - w0), d0 + t * (d1 - d0), n0 + t * (n1 - n0)
    raise ValueError(f"y={y} is outside the body")


def half_width(a, b, n, z):
    """Superellipse x extent at height z."""
    return a * max(0.0, 1 - (abs(z) / b) ** n) ** (1 / n)


def deck_half(y):
    d = P["deck"]
    if not d[0][0] <= y <= d[-1][0]:
        return 0.0
    for (y0, h0), (y1, h1) in zip(d, d[1:]):
        if y0 <= y <= y1:
            return h0 + (h1 - h0) * (y - y0) / (y1 - y0)


def on_deck(x, y, front=True):
    return front and abs(x) < deck_half(y) - 1.0


def surface_z(x, y, front=True):
    """Outer surface height of the core (deck top where the deck is)."""
    w, d, n = section_at(y)
    z = d / 2 * max(0.0, 1 - (abs(x) / (w / 2)) ** n) ** (1 / n)
    if on_deck(x, y, front):
        z += P["deck_t"]
    return z if front else -z


def thickness(x, y, front=True):
    return P["wall"] + (P["deck_t"] if on_deck(x, y, front) else 0.0)


def key_frame(sx, sy, tx, ty, front=True):
    """Frame at sensor point S on the surface: Z out of the surface, Y toward touch point T (along the
    body when T is within 4 mm of S). Returns (origin, X, Y, Z), the touch point in local (x, y), and the
    local direction of the body axis, for lining pads up with the body."""
    zs = surface_z(sx, sy, front)
    dg = (surface_z(sx + 0.2, sy, front) - surface_z(sx - 0.2, sy, front)) / 0.4
    s = 1 if front else -1
    n = vec(-dg * s, 0, s)
    o = (sx, sy, zs)
    tv = adsk.core.Vector3D.create(tx - sx, ty - sy, surface_z(tx, ty, front) - zs)
    tv = tv.copy()
    proj = n.copy()
    proj.scaleBy(tv.dotProduct(n))
    tv.subtract(proj)
    if tv.length < 4.0:
        yd = vec(-n.x * n.y, 1 - n.y * n.y, -n.z * n.y)  # body axis in the tangent plane
    else:
        yd = tv.copy()
        yd.normalize()
    xd = yd.crossProduct(n)
    xd.normalize()
    rel = adsk.core.Vector3D.create(tx - sx, ty - sy, 0)
    touch = (rel.dotProduct(xd), rel.dotProduct(yd))
    up = (xd.y, yd.y)  # world +Y in local coordinates
    ul = math.hypot(*up)
    return (o, xd, yd, n), touch, (up[0] / ul, up[1] / ul)


def local_surface_z(frame, lx, ly, front=True):
    """Local Z of the real surface under local point (lx, ly), for sizing posts and feet."""
    o, xd, yd, n = frame
    wx, wy = o[0] + lx * xd.x + ly * yd.x, o[1] + lx * xd.y + ly * yd.y
    d = adsk.core.Vector3D.create(wx - o[0], wy - o[1], surface_z(wx, wy, front) - o[2])
    return d.dotProduct(n)


def mounts_from_gen_pcb():
    """MOUNTS from hardware/gen_pcb.py: board name -> [(x, y)] of its SMT spacers, KiCad mm."""
    tree = ast.parse((REPO / "hardware" / "gen_pcb.py").read_text(encoding="utf8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "MOUNTS":
            return ast.literal_eval(node.value)
    raise RuntimeError("MOUNTS not found in gen_pcb.py")


# Board mounting: each board's SMT spacer (3 mm tall, on its part side) takes an M2 screw driven from outside
# the back wall, up a printed pillar. Key and neck boards: the pillar meets the bare face and the screw passes
# through the board into the spacer above. Main board (parts face the back): the pillar meets the spacer.
MOUNT = dict(spacer_h=3.0, spacer_r=2.78, pillar_r=3.5, hole_r=1.2, cb_r=2.2, engage=6.0, head_r=1.9, head_h=1.3)


def board_mounts(design):
    """Pillars, screw holes, spacers and screws for every board's mounting points. Returns their (x, y) list."""
    root = design.rootComponent
    occ = {o.component.name: o for o in root.occurrences}
    AP = design.appearances.itemByName
    JOIN, CUT = adsk.fusion.FeatureOperations.JoinFeatureOperation, adsk.fusion.FeatureOperations.CutFeatureOperation
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    body, kc = occ["Body"].component, occ["Keywork and trim"].component
    m = MOUNT
    plan = board_plan(keys_from_gen_pcb())
    plan["ewi-neck"] = (-13.0, P["neck_board_top"], -0.8)
    done = []
    for name, spots in mounts_from_gen_pcb().items():
        for kx, ky in spots:
            if name == "ewi-main":  # flipped about Y, parts toward the back
                x, y = 16.0 - kx, P["main_bottom"] + 110 - ky
                top = P["main_z"] - 1.6  # part side
                z_end, sp = top - m["spacer_h"], (top - m["spacer_h"], top)
                tip = z_end + 2.0  # M2 x 8
            else:
                ox, ytop, zb = plan[name]
                x, y = ox + kx, ytop - ky
                z_end, sp = zb, (zb + 1.6, zb + 1.6 + m["spacer_h"])
                tip = zb + 1.6 + 2.4  # M2 x 10
            W, D, n = section_at(y)
            a, b = W / 2, D / 2
            xs = min(abs(x) + m["pillar_r"], a - 0.01)
            z_out = -b * (1 - (xs / a) ** n) ** (1 / n)  # outer back surface at the pillar's outer edge
            host = next(bb for bb in body.bRepBodies if "shell" in bb.name.lower()
                        and bb.boundingBox.minPoint.y * 10 <= y <= bb.boundingBox.maxPoint.y * 10)
            _zcyl(body, x, y, z_out + 0.4, z_end, m["pillar_r"], JOIN, host)
            _zcyl(body, x, y, z_out - 2.0, z_end + 0.1, m["hole_r"], CUT, host)
            cb = z_end - m["engage"]
            _zcyl(body, x, y, z_out - 2.0, cb, m["cb_r"], CUT, host)  # counterbore: the head sits deep, short screw
            for z0, z1, r, ap, nm in ((sp[0], sp[1], m["spacer_r"], "Nickel", "board spacer"),
                                      (cb - m["head_h"], cb, m["head_r"], "Brass", "board screw"),
                                      (cb, tip, 1.0, "Brass", "board screw shank")):
                bd = _zcyl(kc, x, y, z0, z1, r, NEW).bodies.item(0)
                bd.name, bd.appearance = nm, AP(ap)
            done.append((name, round(x, 1), round(y, 1), round(z_out, 1), round(z_end, 1)))
    return done


def keys_from_gen_pcb():
    """KEYS from hardware/gen_pcb.py, read without importing it (it needs KiCad's pcbnew)."""
    tree = ast.parse((REPO / "hardware" / "gen_pcb.py").read_text(encoding="utf8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "KEYS":
            return eval(compile(ast.Expression(node.value), "gen_pcb.py", "eval"), {"__builtins__": {}, "dict": dict})
    raise RuntimeError("KEYS not found in gen_pcb.py")


def board_plan(keys):
    """Where each key board goes, after checking every board fits inside the wall over its length."""
    w = P["wall"]
    plan = {}
    for name, top in (("ewi-keys-upper", P["upper_top"]), ("ewi-keys-lower", P["lower_top"])):
        cfg = keys[name]
        bw, bh = cfg["size"]
        ys = [top - bh + i * bh / 10 for i in range(11)]
        # as close to the front wall as the tallest part allows, flat over its length
        zb = min(section_at(y)[1] / 2 - w - P["key_clear"] - P["part_h"] - 1.6 for y in ys)
        reach = max(cfg["centre"][0], bw - cfg["centre"][0])  # farthest board edge from the axis
        for y in ys:
            W, D, n = section_at(y)
            room = half_width(W / 2 - w, D / 2 - w, n, zb + 1.6)
            assert room >= reach, f"{name} hits the wall at y={y:.0f}: needs {reach} mm, has {room:.1f}"
        plan[name] = (-cfg["centre"][0], top, zb)
    for y in (P["neck_board_top"] - 52, P["neck_board_top"]):
        W, D, n = section_at(y)
        room = half_width(W / 2 - w, D / 2 - w, n, 3.0)  # centred in depth, parts to about +3
        assert room >= 13, f"neck board hits the wall at y={y:.0f}: has {room:.1f}"
    for y in (P["main_bottom"], P["main_bottom"] + 110):
        W, D, n = section_at(y)
        room = half_width(W / 2 - w, D / 2 - w, n, P["main_z"] - 1.6 - 4.6)
        assert room >= 16, f"main board hits the wall at y={y:.0f}: has {room:.1f}"
    return plan


def sensors(keys):
    """label: (x, y, front) of every hall sensor, in body coordinates."""
    out = {}
    for name, top in (("ewi-keys-upper", P["upper_top"]), ("ewi-keys-lower", P["lower_top"])):
        cfg = keys[name]
        for label, kx, ky in cfg["keys"]:
            out[label] = (kx, top - cfg["centre"][1] - ky, "back" not in label)
    assert set(out) == set(PEARL) | set(SMALL_PEARL) | set(LEVERS), "key labels changed in gen_pcb.py"
    return out


def superellipse_pts(W, D, n, count=32):
    for i in range(count):
        t = 2 * math.pi * i / count
        c, s = math.cos(t), math.sin(t)
        yield W / 2 * math.copysign(abs(c) ** (2 / n), c), D / 2 * math.copysign(abs(s) ** (2 / n), s)


TUBE = dict(od=3.2, wall=0.8)  # silicone, 1.6 mm bore: slides over 2 mm barbs
# Sensors on the neck board, port toward the mouthpiece (KiCad rotation 180, so footprint -x is world +x).
# size: outline (x, y, height above the board top); port: (x, height of its axis above the board top).
# MS4525DO-SS...S, U1 at x 13, y 12.745 on a 26 x 52 board. TE datasheet 07/2023 p.12: 12.7 mm over the
# J-leads, body 9.9 long and 4.1 thick on 3.4 mm leads (7.5 tall), one 2.1 mm port 7.5 mm past the body,
# 4.3 mm from the lead edge (2.05 off centre). The port height is scaled off the drawing, +-0.5 mm.
BREATH_SENSOR = dict(centre=(0.0, P["neck_board_top"] - 12.745), size=(12.7, 9.9, 7.5), port=(2.05, 5.9), port_len=7.5,
                     port_r=1.05)
DRAIN_X, DRAIN_Z = -22.0, -6.8  # left side, between the main board's card guides (top z -8.5) and the cradle ribs (bottom z -5)


def _ycyl(c, x, z, y0, y1, r, op, target=None):
    """Cylinder along Y from y0 to y1 in component c."""
    pin = c.constructionPlanes.createInput()
    pin.setByOffset(c.xZConstructionPlane, val((y0 + y1) / 2))
    pl = c.constructionPlanes.add(pin)
    pl.isLightBulbOn = False
    sk = c.sketches.add(pl)
    sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(x, (y0 + y1) / 2, z)), mm(r))
    sk.isLightBulbOn = False
    ei = c.features.extrudeFeatures.createInput(sk.profiles.item(0), op)
    ei.setSymmetricExtent(val(abs(y1 - y0)), True)
    if target:
        ei.participantBodies = [target]
    return c.features.extrudeFeatures.add(ei)


def _box(c, x0, x1, y0, y1, z0, z1, op, target=None):
    """Axis-aligned box from model-space limits in component c."""
    sk = c.sketches.add(c.xYConstructionPlane)
    sk.isLightBulbOn = False
    sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(pt(x0, y0)), sk.modelToSketchSpace(pt(x1, y1)))
    ei = c.features.extrudeFeatures.createInput(sk.profiles.item(0), op)
    ei.startExtent = adsk.fusion.OffsetStartDefinition.create(val(z0))
    ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(val(z1 - z0)), adsk.fusion.ExtentDirections.PositiveExtentDirection)
    if target:
        ei.participantBodies = [target]
    return c.features.extrudeFeatures.add(ei)


def _zcyl(c, x, y, z0, z1, r, op, target=None):
    """Cylinder along Z from z0 to z1 in component c."""
    sk = c.sketches.add(c.xYConstructionPlane)
    sk.isLightBulbOn = False
    sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(x, y)), mm(r))
    ei = c.features.extrudeFeatures.createInput(sk.profiles.item(0), op)
    ei.startExtent = adsk.fusion.OffsetStartDefinition.create(val(z0))
    ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(val(z1 - z0)), adsk.fusion.ExtentDirections.PositiveExtentDirection)
    if target:
        ei.participantBodies = [target]
    return c.features.extrudeFeatures.add(ei)


def _bite_bladder(mp, mpb, floor, crown, y0, y1, nx, ny, ap):
    """Silicone bite bladder in its pocket: groove and counterbore in the mouthpiece, then the bladder.

    (nx, ny) is the outlet nipple's position over the bite channel's riser.
    """
    B, hw = BLADDER, BITE["half_w"]
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    lip, g, w = B["lip"], B["gap"], B["wall"]
    _box(mp, -hw - lip, hw + lip, y0 - lip, y1 + lip, floor, floor + B["lip_h"], CUT, mpb)  # undercut groove
    _zcyl(mp, nx, ny, floor - B["nipple_l"], floor + 0.1, B["nipple_r"] - B["press"], CUT, mpb)  # counterbore

    pillow = _box(mp, -hw + g, hw - g, y0 + g, y1 - g, floor, crown + B["proud"], NEW).bodies.item(0)
    fi = mp.features.filletFeatures.createInput()
    topf = max(pillow.faces, key=lambda f: f.centroid.z)
    fi.addConstantRadiusEdgeSet(adsk.core.ObjectCollection.createWithArray(list(topf.edges)), val(1.2), True)
    mp.features.filletFeatures.add(fi)
    pillow = mp.bRepBodies.item(mp.bRepBodies.count - 1)
    si = mp.features.shellFeatures.createInput(adsk.core.ObjectCollection.createWithArray([pillow]), False)
    si.insideThickness = val(w)  # closed shell: a sealed air pocket
    mp.features.shellFeatures.add(si)
    pillow = mp.bRepBodies.item(mp.bRepBodies.count - 1)

    flange = _box(mp, -hw - lip + g / 2, hw + lip - g / 2, y0 - lip + g / 2, y1 + lip - g / 2, floor, floor + B["lip_h"],
                  NEW).bodies.item(0)
    _box(mp, -hw + g + w, hw - g - w, y0 + g + w, y1 - g - w, floor - 1, floor + B["lip_h"] + 1, CUT, flange)  # ring only
    nipple = _zcyl(mp, nx, ny, floor - B["nipple_l"], floor + w, B["nipple_r"], NEW).bodies.item(0)
    ci = mp.features.combineFeatures.createInput(pillow, adsk.core.ObjectCollection.createWithArray([flange, nipple]))
    ci.operation = JOIN
    mp.features.combineFeatures.add(ci)
    _zcyl(mp, nx, ny, floor - B["nipple_l"] - 0.1, floor + w + 0.2, B["bore_r"], CUT, pillow)  # outlet into the pocket
    pillow.name, pillow.appearance = "bite bladder", ap
    return pillow


def _tube(tc, points, name, ap, spec=None):
    """Hollow silicone tube along a fitted spline through model-space points."""
    spec = spec or TUBE
    sk = tc.sketches.add(tc.xYConstructionPlane)
    sk.isLightBulbOn = False
    col = adsk.core.ObjectCollection.create()
    for p in points:
        col.add(sk.modelToSketchSpace(pt(*p)))
    path = tc.features.createPath(sk.sketchCurves.sketchFittedSplines.add(col), False)
    pi = tc.features.pipeFeatures.createInput(path, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    pi.sectionSize = val(spec["od"])
    pi.sectionThickness = val(spec["wall"])
    b = tc.features.pipeFeatures.add(pi).bodies.item(0)
    b.name, b.appearance = name, ap
    return b


def _bead(c, loop, dia, ap, name, step=2.0, corner=0.0):
    """Round bead along a face's outer loop: one smooth closed spline fitted through points sampled along the
    loop, then piped. Piping the raw edges fails where the many small edges meet at kinks. For a loop with
    sharp corners, pass corner (mm): samples that close to each edge's ends are left out, so the spline rounds
    the corner instead of looping on itself."""
    pts = []
    for ce in loop.coEdges:
        ev = ce.edge.evaluator
        _, t0, t1 = ev.getParameterExtents()
        _, length = ev.getLengthAtParameter(t0, t1)
        n = max(2, int(length * 10 / step))
        # walk each edge the way the loop runs; the end point is the next edge's start
        a0, a1 = (t1, t0) if ce.isOpposedToEdge else (t0, t1)
        k = min(math.ceil(corner * n / (length * 10)), n // 2)  # samples to skip at each end
        ts = [a0 + (a1 - a0) * i / n for i in range(k, n - k + 1 if k else n)]
        _, ps = ev.getPointsAtParameters(ts)
        pts += list(ps)
    keep = [pts[0]]
    for q in pts[1:]:
        if q.distanceTo(keep[-1]) * 10 >= step * 0.5:
            keep.append(q)
    if keep[-1].distanceTo(keep[0]) * 10 < step * 0.5:
        keep.pop()
    sk = c.sketches.add(c.xYConstructionPlane)
    sk.isLightBulbOn = False
    col = adsk.core.ObjectCollection.create()
    for q in keep:
        col.add(sk.modelToSketchSpace(q))
    spline = sk.sketchCurves.sketchFittedSplines.add(col)
    spline.isClosed = True
    pi = c.features.pipeFeatures.createInput(c.features.createPath(spline, False), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    pi.sectionSize = val(dia)
    b = c.features.pipeFeatures.add(pi).bodies.item(0)
    b.name, b.appearance = name, ap
    return b


def _piping(c, loop, dia, ap, name):
    """Piping along a face's outer loop that follows each edge exactly: one pipe per edge (each edge is smooth,
    so it pipes cleanly) and a ball at every corner, joined into one body. No fitted curve, so no wobble."""
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    parts = []
    try:
        return _piping_parts(c, loop, dia, ap, name, parts, NEW)
    except RuntimeError:
        for p in parts:  # leave no half-built pipes behind
            c.features.removeFeatures.add(p)
        raise


def _piping_parts(c, loop, dia, ap, name, parts, NEW):
    for ce in loop.coEdges:
        try:
            path = c.features.createPath(ce.edge, False)
            pi = c.features.pipeFeatures.createInput(path, NEW)
            pi.sectionSize = val(dia)
            parts.append(c.features.pipeFeatures.add(pi).bodies.item(0))
        except RuntimeError:  # edge bends tighter than the pipe: pipe a smoothed copy of it instead
            ev = ce.edge.evaluator
            _, t0, t1 = ev.getParameterExtents()
            _, ps = ev.getPointsAtParameters([t0 + (t1 - t0) * i / 12 for i in range(13)])
            sk = c.sketches.add(c.xYConstructionPlane)
            sk.isLightBulbOn = False
            spline = sk.sketchCurves.sketchFittedSplines.add(
                adsk.core.ObjectCollection.createWithArray([sk.modelToSketchSpace(q) for q in ps]))
            pi = c.features.pipeFeatures.createInput(c.features.createPath(spline, False), NEW)
            pi.sectionSize = val(dia)
            parts.append(c.features.pipeFeatures.add(pi).bodies.item(0))
    tb = adsk.fusion.TemporaryBRepManager.get()
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    for ce in loop.coEdges:
        c.bRepBodies.add(tb.createSphere(ce.edge.startVertex.geometry, mm(dia / 2)), bf)
    bf.finishEdit()
    parts += [bf.bodies.item(i) for i in range(bf.bodies.count)]
    ci = c.features.combineFeatures.createInput(parts[0], adsk.core.ObjectCollection.createWithArray(parts[1:]))
    ci.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
    c.features.combineFeatures.add(ci)
    b = parts[0]
    b.name, b.appearance = name, ap
    for f in b.faces:  # joined tool faces keep their own appearance otherwise
        f.appearance = ap
    return b


# Mouthpiece: a crook that bends back toward the player like an alto neck, then an alto-style piece on the
# bent axis. The bend is in the YZ plane toward -Z (the player). The inside of the bend is the flat table
# (where an alto's reed would sit); the outside is the domed beak, the teeth side, which carries the bite
# bladder. Crook: l1 straight, an arc of radius r through theta degrees, then l3 straight. Its sections are
# (s, half-width, top, bottom, bottom n). The tip is built straight at y = stage, then moved onto the bent axis.
MOUTH = dict(theta=18.0, l1=4.0, r=50.0, l3=4.0, stage=1000.0,
             crook=((0.0, 13.0, 12.0, 12.0, 2.0), (1.0, 12.0, 12.0, 12.0, 2.0)),  # s as a fraction of the crook
             # the tip starts flush on the crook's end section and carries on its taper, so no crease at the joint
             tip=((0.0, 12.0, 12.0, 12.0, 2.0), (14.0, 11.6, 12.0, 11.4, 2.5), (30.0, 11.2, 10.5, 8.0, 4.0),
                  (46.0, 10.2, 7.5, 5.2, 6.0), (58.0, 8.6, 3.6, 2.6, 8.0)))


def mouth_frame():
    """Crook geometry: point, axis and teeth-side direction at arc length s, and the crook's length."""
    m = MOUTH
    th = math.radians(m["theta"])
    y0 = P["sections"][-1][0]
    arc = m["r"] * th
    length = m["l1"] + arc + m["l3"]

    def at(s):
        if s <= m["l1"]:
            return (0.0, y0 + s, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
        if s <= m["l1"] + arc:
            f = (s - m["l1"]) / m["r"]
            return ((0.0, y0 + m["l1"] + m["r"] * math.sin(f), -m["r"] + m["r"] * math.cos(f)),
                    (0.0, math.cos(f), -math.sin(f)), (0.0, math.sin(f), math.cos(f)))
        (_, py, pz), d, e = at(m["l1"] + arc)
        k = s - m["l1"] - arc
        return (0.0, py + k * d[1], pz + k * d[2]), d, e

    return at, length


def _mouth_section(c, plane, centre, d_v, w, ht, hb, nb, n=36):
    """Closed alto-style section on plane: round sides, a domed top (+d_v) and a flatter bottom (n = nb)."""
    sk = c.sketches.add(plane)
    sk.isLightBulbOn = False
    col = adsk.core.ObjectCollection.create()
    for i in range(n):
        a = 2 * math.pi * i / n
        ca, sa = math.cos(a), math.sin(a)
        x = w * math.copysign(abs(ca) ** (2 / 2.5), ca)
        v = ht * abs(sa) ** (2 / 2.5) if sa >= 0 else -hb * abs(sa) ** (2 / nb)
        col.add(sk.modelToSketchSpace(pt(centre[0] + x, centre[1] + v * d_v[1], centre[2] + v * d_v[2])))
    sk.sketchCurves.sketchFittedSplines.add(col).isClosed = True
    return sk.profiles.item(0)


def _spine_path(c, x, y_start, extra):
    """Path along the crook's axis, shifted to x: from y_start straight up to the bend, round it, and on
    `extra` mm past the crook's end. Returns (path, sketch)."""
    at, length = mouth_frame()
    m = MOUTH
    if x:
        pin = c.constructionPlanes.createInput()
        pin.setByOffset(c.yZConstructionPlane, val(x))
        plane = c.constructionPlanes.add(pin)
        plane.isLightBulbOn = False
    else:
        plane = c.yZConstructionPlane
    sk = c.sketches.add(plane)
    sk.isLightBulbOn = False
    sp = lambda p: sk.modelToSketchSpace(pt(x, p[1], p[2]))
    arc = m["r"] * math.radians(m["theta"])
    p1, p2 = at(m["l1"])[0], at(m["l1"] + arc)[0]
    (pe, d, _) = at(length)
    end = (x, pe[1] + extra * d[1], pe[2] + extra * d[2])
    lines, arcs = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
    l1 = lines.addByTwoPoints(sp((x, y_start, 0.0)), sp(p1))
    a = arcs.addByThreePoints(l1.endSketchPoint, sp(at(m["l1"] + arc / 2)[0]), sp(p2))
    lines.addByTwoPoints(a.endSketchPoint, sp(end))
    return c.features.createPath(l1, True), sk


def _pipe_cut(c, path, dia, target):
    pi = c.features.pipeFeatures.createInput(path, adsk.fusion.FeatureOperations.CutFeatureOperation)
    pi.sectionSize = val(dia)
    pi.participantBodies = [target]
    return c.features.pipeFeatures.add(pi)


def build_crook(mp, target):
    """Loft the crook through sections spaced along the bent axis and join it to target."""
    at, length = mouth_frame()
    (f0, w0, t0, b0, n0), (f1, w1, t1, b1, n1) = MOUTH["crook"]
    path, _ = _spine_path(mp, 0.0, P["sections"][-1][0] - 1.0, 1.0)  # 1 mm past each end
    li = mp.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    li.participantBodies = [target]
    for i in range(9):  # no centreline (Fusion rejects it here); 9 sections keep the bend smooth
        f = i / 8
        c, d, e = at(f * length)
        pin = mp.constructionPlanes.createInput()
        pin.setByDistanceOnPath(path, adsk.core.ValueInput.createByReal((1.0 + f * length) / (length + 2.0)))
        plane = mp.constructionPlanes.add(pin)
        plane.isLightBulbOn = False
        k = lambda a, b: a + (b - a) * f
        li.loftSections.add(_mouth_section(mp, plane, c, e, k(w0, w1), k(t0, t1), k(b0, b1), k(n0, n1)))
    return mp.features.loftFeatures.add(li)


def tip_height(s):
    """Top (teeth-side) height of the tip's section at s, by linear interpolation."""
    t = MOUTH["tip"]
    for (s0, _, h0, _, _), (s1, _, h1, _, _) in zip(t, t[1:]):
        if s0 <= s <= s1:
            return h0 + (h1 - h0) * (s - s0) / (s1 - s0)
    return t[-1][2]


def build_tip(mp):
    """Alto-style tip, straight along +Y from y = stage (its axis at x = z = 0, teeth side +Z). Returns the body."""
    S = MOUTH["stage"]
    li = mp.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for s, w, ht, hb, nb in MOUTH["tip"]:
        pin = mp.constructionPlanes.createInput()
        pin.setByOffset(mp.xZConstructionPlane, val(S + s))
        plane = mp.constructionPlanes.add(pin)
        plane.isLightBulbOn = False
        li.loftSections.add(_mouth_section(mp, plane, (0.0, S + s, 0.0), (0.0, 0.0, 1.0), w, ht, hb, nb))
    tip = mp.features.loftFeatures.add(li).bodies.item(0)
    try:
        fi = mp.features.filletFeatures.createInput()
        end = max(tip.faces, key=lambda f: f.centroid.y)
        fi.addConstantRadiusEdgeSet(adsk.core.ObjectCollection.createWithArray(list(end.edges)), val(1.0), True)
        mp.features.filletFeatures.add(fi)
    except RuntimeError:
        pass  # shortcut: square tip edge; tune the radius if it shows in renders
    return mp.bRepBodies.item(mp.bRepBodies.count - 1)


def place_tip(mp, bodies):
    """Move bodies built at the staging axis onto the crook's end, so the tip carries on along the bend."""
    at, length = mouth_frame()
    (px, py, pz), d, e = at(length)
    S = MOUTH["stage"]
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(pt(px, py - S * d[1], pz - S * d[2]), vec(1, 0, 0), vec(*d), vec(*e))
    mi = mp.features.moveFeatures.createInput2(adsk.core.ObjectCollection.createWithArray(bodies))
    mi.defineAsFreeMove(m)
    mp.features.moveFeatures.add(mi)


def _sensor(tc, spec, name, ap_body, ap_port):
    """Sensor outline on the neck board's top face (z 0.8) and its side port. Returns (port x, port z, tip y)."""
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    (cx, cy), (sw, sl, sh) = spec["centre"], spec["size"]
    px, pz = spec["port"]
    b = _box(tc, cx - sw / 2, cx + sw / 2, cy - sl / 2, cy + sl / 2, 0.8, 0.8 + sh, NEW).bodies.item(0)
    b.name, b.appearance = name, ap_body
    tip = cy + sl / 2 + spec["port_len"]
    b = _ycyl(tc, cx + px, 0.8 + pz, cy + sl / 2 - 0.5, tip, spec["port_r"], NEW).bodies.item(0)
    b.name, b.appearance = name + " port", ap_port
    return cx + px, 0.8 + pz, tip


def add_tubing(design):
    """Breath line from the mouthpiece to the MS4525DO, and a drain line from the mouthpiece out of the shoulder.

    The mouthpiece gets a bore into a small plenum at its base and two barbs: the front barb feeds the breath
    sensor, the back barb drains condensate down the left side and out through a hole in the shoulder, so
    water never runs toward the sensor or the boards. Works on a finished design, so it can be added to an
    open one without rebuilding.
    """
    root = design.rootComponent
    occ = {o.component.name: o for o in root.occurrences}
    AP = design.appearances.itemByName
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    top = P["sections"][-1][0]
    mp = occ["Mouthpiece"].component
    body = occ["Body"].component
    tc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
    tc.name = "Tubing"
    ycyl = _ycyl
    tube = lambda points, name: _tube(tc, points, name, AP("Pearl ivory"))  # translucent-white silicone look

    # mouthpiece: bore from the tip into a plenum at the base, two barbs below it
    mpb = mp.bRepBodies.itemByName("Mouthpiece")
    base = top - 12.0
    _pipe_cut(mp, _spine_path(mp, 0.0, base + 3.5, 2.0)[0], 2.5, mpb)  # bore up the crook; the tip has its own
    ycyl(mp, 0, 0, base + 1.0, base + 3.5, 3.5, CUT, mpb)  # plenum over a 1 mm floor that carries the barbs
    for z in (2.2, -2.2):
        ycyl(mp, 0, z, base - 5.0, base + 0.2, 1.0, JOIN, mpb)
        ycyl(mp, 0, z, base - 5.5, base + 1.5, 0.5, CUT, mpb)

    breath_line(design)
    dx, dz = DRAIN_X, DRAIN_Z
    tube([(0, base - 2.0, -2.2), (0, base - 9.0, -4.5), (0, base - 21.0, -8.0), (0, 440, -9.0), (0, 415, -9.0),
          (-8, 398, -8.5), (-18, 380, -7.2), (dx, 360, dz), (dx, 250, dz), (dx, 120, dz), (dx, 20, dz), (dx, -0.6, dz)],
         "drain tube")
    # drain exit through the shoulder wall
    shell = body.bRepBodies.itemByName("Bottom shell")
    ycyl(body, dx, dz, -1.0, P["wall"] + 1.0, TUBE["od"] / 2 + 0.2, CUT, shell)
    return tc


def notch_deck_beads(design, gap=1.0):
    """Gap the brass deck bead wherever keywork sits on the deck edge, like trim stopped short of each post.

    Each part that touches a bead gets a box cut through the bead, its footprint plus `gap` mm all round and
    the bead's full height, so keys that press down onto the edge still clear it.
    """
    tc = [o for o in design.rootComponent.occurrences if o.component.name == "Keywork and trim"][0].component
    beads = [b for b in tc.bRepBodies if "deck bead" in b.name]
    parts = [x for x in tc.bRepBodies if "bead" not in x.name]
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    jobs = []  # (bead, [footprint boxes]) worked out before anything is cut
    for bead in beads:
        bz, boxes = bead.boundingBox, []
        for part in parts:
            if bead.boundingBox.intersects(part.boundingBox) and _overlaps(design, bead, part):
                pb = part.boundingBox
                boxes.append((pb.minPoint.x * 10 - gap, pb.maxPoint.x * 10 + gap, pb.minPoint.y * 10 - gap,
                              pb.maxPoint.y * 10 + gap, bz.minPoint.z * 10 - 1.0, bz.maxPoint.z * 10 + 1.0))
        jobs.append((bead, boxes))
    for bead, boxes in jobs:
        if not boxes:
            continue
        tools = [_box(tc, *bx, NEW).bodies.item(0) for bx in boxes]
        ci = tc.features.combineFeatures.createInput(bead, adsk.core.ObjectCollection.createWithArray(tools))
        ci.operation = adsk.fusion.FeatureOperations.CutFeatureOperation
        ci.isKeepToolBodies = True
        tc.features.combineFeatures.add(ci)
        for t in tools:
            tc.features.removeFeatures.add(t)


def _overlaps(design, a, b):
    """True if bodies a and b overlap."""
    return design.analyzeInterference(design.createInterferenceInput(adsk.core.ObjectCollection.createWithArray([a, b]))).count > 0


def breath_line(design):
    """MS4525DO outline and the breath tube from the mouthpiece's front barb to its port."""
    base = P["sections"][-1][0] - 12.0
    AP = design.appearances.itemByName
    tc = [o for o in design.rootComponent.occurrences if o.component.name == "Tubing"][0].component
    px, pz, tip = _sensor(tc, BREATH_SENSOR, "MS4525DO", AP("Glass"), AP("Nickel"))
    port_y = tip - 2.0  # tube slides 2 mm onto the port
    _tube(tc, [(0, base - 2.0, 2.2), (0, base - 9.0, 3.0), (px / 2, base - 18.0, pz - 1.0), (px, port_y + 6.0, pz),
               (px, port_y, pz)], "breath tube", AP("Pearl ivory"))


# MP3V5004GP, U2 at x 13, y 36.25. NXP case 1369-01 (98ASA99303D) outline, nominal: body D = E1 12.07 square,
# A 8.0 tall, port T 3.05 OD, F 6.35 past the body, axis M 7.11 above the seating plane and N 2.15 off centre
# toward pins 5-8. The 18.2 mm lead span sits under 2 mm high and is left out.
BITE_SENSOR = dict(centre=(0.0, P["neck_board_top"] - 36.25), size=(12.07, 12.07, 8.0), port=(2.15, 7.11), port_len=6.35,
                   port_r=1.525)
BITE_TUBE = dict(od=4.0, wall=0.8)  # 2.4 mm bore: stretches over the 3.05 mm port and the 2.8 mm mouthpiece barb
# pocket span above the socket top, mm: 14-24 mm back from the tip, where the teeth sit and the mouthpiece is
# thick enough that the bladder's groove keeps 1 mm of wall to the outside
BITE = dict(y=(34.0, 44.0), half_w=4.0, depth=3.0, barb_x=5.0, barb_r=1.4)
# Bite bladder: moulded silicone, Shore 40A. A hollow pillow with a lip that snaps into an undercut groove
# in the pocket (sealed with a bead of RTV silicone) and an outlet nipple pressed into a counterbore over
# the bite channel. A 3.6 mm pillow with a 0.5 mm wall gives about 2.5 mm of squeeze before it bottoms.
BLADDER = dict(wall=0.5, proud=0.6, gap=0.1, lip=0.4, lip_h=0.6, nipple_r=0.8, nipple_l=1.6, bore_r=0.4,
               press=0.05)  # press: radial interference of the nipple in its counterbore


def add_bite_line(design):
    """Bite pad on the mouthpiece's teeth side (+Z, opposite the reed) with a sealed line to the MP3V5004GP.

    Biting squeezes the pad (a sealed silicone bladder in the real part, 0.5 mm wall); the pressure rise runs
    down a 1 mm channel in the mouthpiece, kept apart from the breath bore, to a third barb at its base and
    on to the bite sensor's side port. Works on a finished design, after add_tubing.
    """
    root = design.rootComponent
    occ = {o.component.name: o for o in root.occurrences}
    AP = design.appearances.itemByName
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    top = P["sections"][-1][0]
    base = top - 12.0
    mp = occ["Mouthpiece"].component
    tc = occ["Tubing"].component
    mpb = mp.bRepBodies.itemByName("Mouthpiece")

    # tip, built straight at the staging axis: breath bore, bladder pocket and the channel to the bladder
    S = MOUTH["stage"]
    tip = build_tip(mp)
    _ycyl(mp, 0, 0, S - 2.0, S + 70.0, 1.25, CUT, tip)
    y0, y1 = S + BITE["y"][0], S + BITE["y"][1]
    ym = (y0 + y1) / 2
    crown = tip_height(ym - S)
    floor = crown - BITE["depth"]
    hw, bx = BITE["half_w"], BITE["barb_x"]
    _box(mp, -hw, hw, y0, y1, floor, crown + 5.0, CUT, tip)
    bladder = _bite_bladder(mp, tip, floor, crown, y0, y1, bx * 0.5, ym, AP("Pearl ivory"))  # translucent silicone look
    _ycyl(mp, bx, 0, S - 2.0, ym + 0.5, 0.5, CUT, tip)  # channel beside the breath bore
    _zcyl(mp, bx * 0.5, ym, -0.5, floor + 0.5, 0.5, CUT, tip)  # riser to the bladder's outlet
    sk = mp.sketches.add(mp.yZConstructionPlane)  # short cross bore joining the two
    sk.isLightBulbOn = False
    sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(0, ym, 0)), mm(0.5))
    ei = mp.features.extrudeFeatures.createInput(sk.profiles.item(0), CUT)
    ei.startExtent = adsk.fusion.OffsetStartDefinition.create(val(bx * 0.5 - 0.5))
    ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(val(bx * 0.5 + 1.0)), adsk.fusion.ExtentDirections.PositiveExtentDirection)
    ei.participantBodies = [tip]
    mp.features.extrudeFeatures.add(ei)
    place_tip(mp, [tip, bladder])
    ci = mp.features.combineFeatures.createInput(mpb, adsk.core.ObjectCollection.createWithArray([tip]))
    ci.operation = JOIN
    mp.features.combineFeatures.add(ci)

    # third barb at the base, and the channel up the crook to meet the tip's
    _ycyl(mp, bx, 0, base - 5.0, base + 0.2, BITE["barb_r"], JOIN, mpb)
    _pipe_cut(mp, _spine_path(mp, bx, base - 5.5, 2.0)[0], 1.0, mpb)

    bite_tube(design)


def bite_tube(design):
    """MP3V5004GP outline and the bite tube from the third barb, down the +X side past the breath sensor."""
    base = P["sections"][-1][0] - 12.0
    AP = design.appearances.itemByName
    tc = [o for o in design.rootComponent.occurrences if o.component.name == "Tubing"][0].component
    px, pz, tip = _sensor(tc, BITE_SENSOR, "MP3V5004GP", AP("Glass"), AP("Nickel"))
    cy, bx = BITE_SENSOR["centre"][1], BITE["barb_x"]
    port_y = tip - 3.0  # tube slides 3 mm onto the port
    _tube(tc, [(bx, base - 2.0, 0), (bx + 1.5, base - 13.0, 2.0), (9.0, base - 28.0, 4.0), (9.0, cy + 19.0, pz),
               (5.0, port_y + 5.0, pz), (px + 0.3, port_y + 2.5, pz), (px, port_y, pz)], "bite tube", AP("Pearl ivory"),
          BITE_TUBE)


def run(_context: str):
    keys = keys_from_gen_pcb()
    plan = board_plan(keys)  # fails before anything is created if a board does not fit
    sens = sensors(keys)

    app = adsk.core.Application.get()
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    doc.name = "EWI body"
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    root = design.rootComponent
    for k, v in P.items():
        if isinstance(v, float):
            design.userParameters.add(k, adsk.core.ValueInput.createByString(f"{v} mm"), "mm", "ewi_body.py")

    lib = app.materialLibraries.itemByName("Fusion Appearance Library")
    AP = {}
    for name, (base, rgb) in COLOURS.items():
        a = design.appearances.addByCopy(lib.appearances.itemByName(base), name)
        if rgb:
            prop = adsk.core.ColorProperty.cast(a.appearanceProperties.itemById("opaque_albedo"))
            if prop:
                prop.value = adsk.core.Color.create(*rgb, 255)
        AP[name] = a

    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    w = P["wall"]

    def comp(name):
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ.component.name = name
        return occ

    def offset_plane(c, base, d):
        pin = c.constructionPlanes.createInput()
        pin.setByOffset(base, val(d))
        return c.constructionPlanes.add(pin)

    def all_profiles(sk):
        col = adsk.core.ObjectCollection.create()
        for i in range(sk.profiles.count):
            col.add(sk.profiles.item(i))
        return col

    def coll(items):
        col = adsk.core.ObjectCollection.create()
        for i in items:
            col.add(i)
        return col

    def combine(c, target, tools, op, keep=True):
        ci = c.features.combineFeatures.createInput(target, coll(tools))
        ci.operation = op
        ci.isKeepToolBodies = keep
        return c.features.combineFeatures.add(ci)

    def loft(c, sections, op, z0=0.0, bodies=None):
        """Loft through superellipse sections (y, W, D, n) centred at z0."""
        li = c.features.loftFeatures.createInput(op)
        for y, W, D, n in sections:
            sk = c.sketches.add(offset_plane(c, c.xZConstructionPlane, y))
            pts = adsk.core.ObjectCollection.create()
            for x, z in superellipse_pts(W, D, n):
                pts.add(sk.modelToSketchSpace(pt(x, y, z + z0)))
            sk.sketchCurves.sketchFittedSplines.add(pts).isClosed = True
            li.loftSections.add(sk.profiles.item(0))
        if bodies:
            li.participantBodies = bodies
        return c.features.loftFeatures.add(li)

    def box_cut(c, sketch_plane, rects, depth, bodies):
        """Cut rectangles (model-space corner pairs) through `bodies`, extruded symmetrically by depth."""
        sk = c.sketches.add(sketch_plane)
        for a, b in rects:
            sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(pt(*a)), sk.modelToSketchSpace(pt(*b)))
        ci = c.features.extrudeFeatures.createInput(all_profiles(sk), CUT)
        ci.setSymmetricExtent(val(depth), True)
        ci.participantBodies = bodies
        c.features.extrudeFeatures.add(ci)

    def block(c, x0, x1, y0, y1, z0, z1, ap, name):
        """Axis-aligned box from model-space limits."""
        sk = c.sketches.add(c.xYConstructionPlane)
        sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(pt(x0, y0)), sk.modelToSketchSpace(pt(x1, y1)))
        ei = c.features.extrudeFeatures.createInput(sk.profiles.item(0), NEW)
        ei.startExtent = adsk.fusion.OffsetStartDefinition.create(val(z0))
        ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(val(z1 - z0)), adsk.fusion.ExtentDirections.PositiveExtentDirection)
        b = c.features.extrudeFeatures.add(ei).bodies.item(0)
        b.name, b.appearance = name, ap
        return b

    def soften(c, bodies, r):
        """Cosmetic edge round; left sharp where the kernel cannot fit the radius."""
        for b in bodies:
            fi = c.features.filletFeatures.createInput()
            fi.addConstantRadiusEdgeSet(coll(b.edges), val(r), True)
            try:
                c.features.filletFeatures.add(fi)
            except RuntimeError:
                pass  # shortcut: sharp edge on this part; tune its radius if it shows in renders

    def pipe_along(c, loop, dia, ap, name, corner=0.0):
        """Round bead along a chain of edges (deck trim, piping). Cosmetic: skipped if the path is not one chain."""
        try:
            return _bead(c, loop, dia, ap, name, corner=corner)
        except RuntimeError:
            return None  # shortcut: no bead on this loop; check the renders for gaps

    def body_at(c, x, y, z):
        """Body of component c containing the point, or None."""
        p = pt(x, y, z)
        for b in c.bRepBodies:
            if b.pointContainment(p) == adsk.fusion.PointContainment.PointInsidePointContainment:
                return b
        return None

    body_occ = comp("Body")
    body_c = body_occ.component
    feats = body_c.features
    trim_occ = comp("Keywork and trim")
    kc = trim_occ.component

    # --- outer solid: core loft, side wings, bell ------------------------------------------------------
    main = loft(body_c, P["sections"], NEW).bodies.item(0)
    loft(body_c, [(y, W, D, P["wing_n"]) for y, W, D in P["wings"]], JOIN, P["wing_z"], [main])

    bz, L = P["bell_z"], P["bell_len"]
    bsk = body_c.sketches.add(offset_plane(body_c, body_c.xYConstructionPlane, bz))
    bsk.name = "bell profile"
    bl = bsk.sketchCurves.sketchLines
    sp = lambda x, y: bsk.modelToSketchSpace(pt(x, y, bz))
    top_y = 2.0  # overlap the shoulder so the join is solid
    l_top = bl.addByTwoPoints(sp(0, top_y), sp(P["bell_neck_r"], top_y))
    bl.addByTwoPoints(l_top.endSketchPoint, sp(P["bell_neck_r"], 0))
    fit = adsk.core.ObjectCollection.create()
    for x, y in ((P["bell_neck_r"], 0), (P["bell_mid_r"], P["bell_mid_y"]),
                 ((P["bell_mid_r"] + P["bell_mouth_r"]) / 2 - 4, -L + 18), (P["bell_mouth_r"], -L)):
        fit.add(sp(x, y))
    bsk.sketchCurves.sketchFittedSplines.add(fit)
    bl.addByTwoPoints(sp(P["bell_mouth_r"], -L), sp(0, -L))
    axis = bl.addByTwoPoints(sp(0, -L), sp(0, top_y))
    ri = feats.revolveFeatures.createInput(bsk.profiles.item(0), axis, JOIN)
    ri.setAngleExtent(False, adsk.core.ValueInput.createByReal(2 * math.pi))
    ri.participantBodies = [main]
    feats.revolveFeatures.add(ri)

    # --- leather side pads: a skin over the wing flanks, quilted by cross grooves, piped in cream ------
    lp = P["leather"]
    t = lp["t"]
    skin = loft(body_c, [(y, W + 2 * t, D + 2 * t, P["wing_n"]) for y, W, D in P["wings"]], NEW, P["wing_z"]).bodies.item(0)
    box_cut(body_c, body_c.xYConstructionPlane,
            [((-lp["x"], -300), (lp["x"], 900)), ((-150, -300), (150, lp["y"][0])), ((-150, lp["y"][1]), (150, 900))],
            300, [skin])
    box_cut(body_c, body_c.xZConstructionPlane,
            [((-150, 0, lp["z"][1]), (150, 0, 150)), ((-150, 0, -150), (150, 0, lp["z"][0]))], 2000, [skin])
    combine(body_c, skin, [main], CUT)
    leather = [b for b in body_c.bRepBodies if b != main]
    grooves = [(lp["y"][0] + k * lp["pitch"], lp["y"][0] + k * lp["pitch"] + lp["groove"])
               for k in range(1, int((lp["y"][1] - lp["y"][0]) / lp["pitch"]))]
    box_cut(body_c, body_c.yZConstructionPlane, [((0, y0, -150), (0, y1, 150)) for y0, y1 in grooves], 300, leather)
    leather = [b for b in body_c.bRepBodies if b != main]
    soften(body_c, leather, 0.6)
    leather = [b for b in body_c.bRepBodies if b != main]
    pads_occ = comp("Leather pads")
    piping = []
    for b in leather:  # cream piping round each pad's face, on the line where the face meets its rounded edge
        big = max(f.area for f in b.faces)
        face = max((f for f in b.faces if f.area > 0.3 * big), key=lambda f: abs(f.centroid.x))
        try:
            piping.append(_piping(body_c, next(lp for lp in face.loops if lp.isOuter), 0.7, AP["Deck cream"], "piping"))
        except RuntimeError:
            pass  # shortcut: this pad goes without piping; check the renders for gaps
    for i, b in enumerate(leather):
        b = b.moveToComponent(pads_occ)
        b.name, b.appearance = f"Pad {i + 1}", AP["Leather oxblood"]
    for b in piping:
        if b:
            b.moveToComponent(pads_occ)

    # --- cream deck plate: inflated core skin trimmed to the deck outline, brass bead round its top ----
    dt = P["deck_t"]
    deck = loft(body_c, [(y, W + 2 * dt, D + 2 * dt, n) for y, W, D, n in P["sections"]], NEW).bodies.item(0)
    sk = body_c.sketches.add(body_c.xYConstructionPlane)
    sk.name = "deck outline"
    sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(pt(-150, -300)), sk.modelToSketchSpace(pt(150, 900)))
    outline = adsk.core.ObjectCollection.create()
    for y, h in P["deck"]:
        outline.add(sk.modelToSketchSpace(pt(h, y)))
    for y, h in reversed(P["deck"][1:-1]):
        outline.add(sk.modelToSketchSpace(pt(-h, y)))
    sk.sketchCurves.sketchFittedSplines.add(outline).isClosed = True
    ring = max((sk.profiles.item(i) for i in range(sk.profiles.count)), key=lambda p: p.areaProperties().area)
    ci = feats.extrudeFeatures.createInput(coll([ring]), CUT)
    ci.setSymmetricExtent(val(300), True)
    ci.participantBodies = [deck]
    feats.extrudeFeatures.add(ci)
    box_cut(body_c, body_c.xZConstructionPlane, [((-150, 0, -150), (150, 0, 0))], 2000, [deck])
    combine(body_c, deck, [main], CUT)
    deck.name = "deck"
    big = max(f.area for f in deck.faces)
    top_face = max((f for f in deck.faces if f.area > 0.3 * big), key=lambda f: f.centroid.z)
    bead = pipe_along(body_c, next(lp for lp in top_face.loops if lp.isOuter), 1.4, AP["Brass"], "deck bead", corner=3.0)
    if bead:
        bead.moveToComponent(trim_occ)

    # --- hollow: open at the neck socket and the bell mouth --------------------------------------------
    top = P["sections"][-1][0]
    open_faces = adsk.core.ObjectCollection.create()
    for f in main.faces:
        if f.geometry.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType:
            cy = f.pointOnFace.y * 10
            if abs(cy - top) < 0.01 or abs(cy + L) < 0.01:
                open_faces.add(f)
    assert open_faces.count == 2, f"expected the socket and bell mouth faces, found {open_faces.count}"
    shi = feats.shellFeatures.createInput(open_faces, False)
    shi.insideThickness = val(w)
    feats.shellFeatures.add(shi)

    # --- openings: ports in the shoulder behind the bell; OLED and three buttons on the back -----------
    pz = P["main_z"] - 1.6  # main board's part side (the board is flipped, so KiCad x maps to -x)
    ports = [(-(kx - 16.0), wd, ht, lbl) for kx, wd, ht, lbl in
             ((5.2, 7.0, 7.0, "PHONES"), (16.0, 10.0, 4.5, "USB-C"), (26.8, 7.0, 7.0, "MIDI"))]
    box_cut(body_c, body_c.xZConstructionPlane,
            [((x - wd / 2, 0, pz - 0.3 - ht), (x + wd / 2, 0, pz - 0.3)) for x, wd, ht, _ in ports], 2 * w + 2, [main])
    o = P["oled"]
    sk = body_c.sketches.add(offset_plane(body_c, body_c.xYConstructionPlane, -12))
    sk.name = "OLED window and buttons"
    sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(pt(-o["w"] / 2, o["y"] - o["h"] / 2, -12)),
                                                     sk.modelToSketchSpace(pt(o["w"] / 2, o["y"] + o["h"] / 2, -12)))
    for bx in (-9, 0, 9):
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(bx, o["buttons_y"], -12)), mm(3.4))
    ci = feats.extrudeFeatures.createInput(all_profiles(sk), CUT)
    ci.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(val(25)), adsk.fusion.ExtentDirections.NegativeExtentDirection)
    ci.participantBodies = [main]
    feats.extrudeFeatures.add(ci)

    # --- split into printable sections ----------------------------------------------------------------------
    for y in P["split_y"]:
        pl = offset_plane(body_c, body_c.xZConstructionPlane, y)
        pl.name = f"joint y={y:g}"
        for b in [b for b in body_c.bRepBodies if b.boundingBox.minPoint.y < mm(y) < b.boundingBox.maxPoint.y]:
            feats.splitBodyFeatures.add(feats.splitBodyFeatures.createInput(b, pl, True))
    section_names = ["Bottom", "Middle", "Top"]
    for b in body_c.bRepBodies:
        bb = b.boundingBox
        if bb.maxPoint.y <= 0.001:
            b.name, b.appearance = "Bell", AP["Brass"]
            continue
        part = section_names[sum(bb.minPoint.y >= mm(y) - 0.001 for y in P["split_y"][1:])]
        is_deck = bb.minPoint.z >= -0.001
        b.name = f"{part} {'deck' if is_deck else 'shell'}"
        b.appearance = AP["Deck cream" if is_deck else "Chassis maroon"]
    piece = {b.name: b for b in body_c.bRepBodies}

    def shell_at(y):
        return piece[f"{section_names[sum(y >= j for j in P['split_y'][1:])]} shell"]

    # --- part builders: work in a key frame at the origin, then move onto the body --------------------
    def turned(c, prof, ap, name):
        """Revolve a closed (r, z) polygon about the local Z axis."""
        sk = c.sketches.add(c.xZConstructionPlane)
        lines = sk.sketchCurves.sketchLines
        pts = [sk.modelToSketchSpace(pt(r, 0, z)) for r, z in prof]
        first = prev = None
        for i in range(len(pts)):
            a = prev.endSketchPoint if prev else pts[0]
            b = pts[i + 1] if i + 1 < len(pts) else first.startSketchPoint
            prev = lines.addByTwoPoints(a, b)
            first = first or prev
        ax = lines.addByTwoPoints(sk.modelToSketchSpace(pt(0, 0, -60)), sk.modelToSketchSpace(pt(0, 0, 60)))
        ax.isConstruction = True
        ri = c.features.revolveFeatures.createInput(sk.profiles.item(0), ax, NEW)
        ri.setAngleExtent(False, adsk.core.ValueInput.createByReal(2 * math.pi))
        body = c.features.revolveFeatures.add(ri).bodies.item(0)
        body.name, body.appearance = name, ap
        return body

    def cylinder(c, axis, centre, r, length, ap, name):
        """Cylinder along local 'x' or 'z' through centre (x, y, z)."""
        x, y, z = centre
        base = c.yZConstructionPlane if axis == "x" else c.xYConstructionPlane
        sk = c.sketches.add(offset_plane(c, base, x if axis == "x" else z))
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(x, y, z)), mm(r))
        ei = c.features.extrudeFeatures.createInput(sk.profiles.item(0), NEW)
        ei.setSymmetricExtent(val(length), True)
        body = c.features.extrudeFeatures.add(ei).bodies.item(0)
        body.name, body.appearance = name, ap
        return body

    def post(c, x, y, z0, z1, r, ap, name):
        return cylinder(c, "z", (x, y, (z0 + z1) / 2), r, z1 - z0, ap, name)

    def plate(c, L, w1, w2, z0, thick, ap, name, r_top, centre=(0.0, 0.0), axis=(0.0, 1.0)):
        """Teardrop plate (w1 at the -axis end, w2 at +axis) from z0 up by thick, top edge rounded."""
        sk = c.sketches.add(c.xYConstructionPlane)
        ux, uy = axis
        pts = adsk.core.ObjectCollection.create()
        for i in range(28):
            a = 2 * math.pi * i / 28
            co, si = math.cos(a), math.sin(a)
            along = L / 2 * math.copysign(abs(si) ** (2 / 2.8), si)
            half = (w1 + (w2 - w1) * (along + L / 2) / L) / 2
            across = half * math.copysign(abs(co) ** (2 / 2.8), co)
            pts.add(sk.modelToSketchSpace(pt(centre[0] + along * ux + across * uy, centre[1] + along * uy - across * ux)))
        sk.sketchCurves.sketchFittedSplines.add(pts).isClosed = True
        ei = c.features.extrudeFeatures.createInput(sk.profiles.item(0), NEW)
        ei.startExtent = adsk.fusion.OffsetStartDefinition.create(val(z0))
        ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(val(thick)),
                            adsk.fusion.ExtentDirections.PositiveExtentDirection)
        body = c.features.extrudeFeatures.add(ei).bodies.item(0)
        body.name, body.appearance = name, ap
        top_face = max(body.faces, key=lambda f: f.centroid.z)
        fi = c.features.filletFeatures.createInput()
        fi.addConstantRadiusEdgeSet(coll(top_face.edges), val(r_top), True)
        c.features.filletFeatures.add(fi)
        return body

    def spring(c, r, wire, z0, z1, ap, name):
        """Compression spring: helix of mean radius r between z0 and z1, closed ends."""
        coils = max(2.0, (z1 - z0) / (wire * 2.2))
        sk = c.sketches.add(c.xYConstructionPlane)
        pts = adsk.core.ObjectCollection.create()
        steps = int(coils * 16)
        for i in range(steps + 1):
            a = 2 * math.pi * i / 16
            pts.add(sk.modelToSketchSpace(pt(r * math.cos(a), r * math.sin(a), z0 + wire / 2 + (z1 - z0 - wire) * i / steps)))
        path = c.features.createPath(sk.sketchCurves.sketchFittedSplines.add(pts), False)
        pi = c.features.pipeFeatures.createInput(path, NEW)
        pi.sectionSize = val(wire)
        body = c.features.pipeFeatures.add(pi).bodies.item(0)
        body.name, body.appearance = name, ap
        return body

    def place(c, bodies, frame):
        origin, xd, yd, zd = frame
        m = adsk.core.Matrix3D.create()
        m.setWithCoordinateSystem(pt(*origin), xd, yd, zd)
        mi = c.features.moveFeatures.createInput2(coll([b for b in bodies if b]))
        mi.defineAsFreeMove(m)
        c.features.moveFeatures.add(mi)

    def magnet_in(carrier, z0, label):
        """N52 disc in a bore at the bottom of a carrier."""
        md, mh = P["magnet"]
        mag = cylinder(kc, "z", (0, 0, z0 + mh / 2), md / 2, mh, AP["Nickel"], f"{label} magnet")
        combine(kc, carrier, [mag], CUT)
        return mag

    # --- keys ----------------------------------------------------------------------------------------
    pockets = []   # (frame, radius, z_floor, z_top) cut from the body after the keys are placed
    turrets = []   # (frame, sensor x, y, front)
    for label, (sx, sy, front) in sens.items():
        floor = -thickness(sx, sy, front) + P["pocket_floor"]
        if label in PEARL or label in SMALL_PEARL:
            s = 1.0 if label in PEARL else 0.62
            frame, _, _ = key_frame(sx, sy, sx, sy + 1, front)
            tr = P["plunger_travel"]
            sc = lambda prof: [(r * s, z) for r, z in prof]
            head = sc([(5.0, 5.0), (6.9, 5.4), (7.0, 7.6), (6.8, 8.4), (6.3, 8.8), (5.0, 8.7), (3.4, 8.45), (0, 8.4)])
            cap = turned(kc, [(0, floor + tr), (2.6, floor + tr), (2.6, 0.6), (6.0 * s, 0.6), (6.0 * s, 2.0),
                              (5.0 * s, 2.0)] + head, AP["Key espresso"], f"{label} cap")
            bodies = [turned(kc, sc([(6.3, 0), (8.0, 0), (8.0, 1.8), (7.6, 2.6), (5.2, 2.6), (5.2, 2.0), (6.3, 2.0)]),
                             AP["Brass"], f"{label} collar"),
                      cap,
                      turned(kc, sc([(7.05, 6.6), (7.5, 6.6), (7.5, 7.5), (7.05, 7.5)]), AP["Brass"], f"{label} ring"),
                      turned(kc, sc([(0, 8.1), (3.5, 8.1), (3.5, 8.45), (2.8, 8.7), (1.5, 8.8), (0, 8.82)]),
                             AP["Pearl ivory"], f"{label} pearl"),
                      spring(kc, 4.0 * s if s == 1 else 3.2, 0.5, floor, 0.6, AP["Nickel"], f"{label} spring"),
                      magnet_in(cap, floor + tr, label)]
            place(kc, bodies, frame)
            pockets.append((frame, 4.6 * s if s == 1 else 3.8, floor, 1.0))
            continue
        (tx, ty), (pl, pw1, pw2), *opts = LEVERS[label]
        far = "far" in opts
        posts = (-3.8,) if "one post" in opts else (-3.8, 3.8)
        pin_lo, pin_hi = min(posts) - 1.2, max(max(posts) + 1.2, 2.6)  # through every pillar and the hinge
        frame, (lx, ly), up = key_frame(sx, sy, tx, ty, front)
        th, tz = P["turret"]
        tr = P["lever_travel"]
        z_arm = tz + tr + 0.3
        if far:  # pivot beyond the pad; the arm's tail sits behind the sensor
            p = -(ly + pl / 2 + 3.0)
            tail, foot_y, arm0, arm1 = -p + 4.5, -p + 3.0, -3.5, -p + 4.5
        else:
            p = P["pivot"]
            tail, foot_y, arm0, arm1 = -p - 4.5, -p - 3.0, -p - 4.5, max(ly, 0) + 2.0
        carrier = cylinder(kc, "z", (0, 0, (floor + tr + z_arm + 0.2) / 2), 2.4, z_arm + 0.2 - floor - tr, AP["Key espresso"], f"{label} carrier")
        flange = cylinder(kc, "z", (0, 0, tz - 1.3), 3.2, 0.6, AP["Key espresso"], f"{label} flange")
        combine(kc, carrier, [flange], JOIN, keep=False)
        bodies = [carrier, magnet_in(carrier, floor + tr, label),
                  spring(kc, 2.9, 0.4, floor, tz - 1.6, AP["Nickel"], f"{label} spring"),
                  plate(kc, arm1 - arm0, 4.5, 4.5, z_arm, 2.0, AP["Key espresso"], f"{label} arm", 0.6,
                        centre=(0, (arm0 + arm1) / 2)),
                  plate(kc, pl, pw1, pw2, z_arm + 2.0, 2.6, AP["Key espresso"], label, 1.0, centre=(lx, ly), axis=up),
                  cylinder(kc, "x", (0, -p, z_arm + 1.0), 1.6, 5.2, AP["Brass"], f"{label} hinge"),
                  cylinder(kc, "x", ((pin_lo + pin_hi) / 2, -p, z_arm + 1.0), 0.7, pin_hi - pin_lo, AP["Nickel"], f"{label} pivot pin")]
        for px in posts:
            z0 = min(local_surface_z(frame, px, -p, front), 0.0) - 1.0
            bodies.append(post(kc, px, -p, z0, z_arm + 2.2, 1.2, AP["Brass"], f"{label} pillar"))
            bodies.append(place_cap := turned(kc, [(0, z_arm + 1.8), (1.7, z_arm + 1.8), (1.7, z_arm + 2.5), (1.2, z_arm + 3.1),
                                                   (0, z_arm + 3.3)], AP["Brass"], f"{label} pillar cap"))
            mv = adsk.core.Matrix3D.create()
            mv.translation = adsk.core.Vector3D.create(mm(px), mm(-p), 0)
            mi = kc.features.moveFeatures.createInput2(coll([place_cap]))
            mi.defineAsFreeMove(mv)
            kc.features.moveFeatures.add(mi)
        fz = local_surface_z(frame, 0, foot_y, front)
        bodies.append(post(kc, 0, foot_y, fz - 0.5, z_arm + 0.2, 1.4, AP["Rubber"], f"{label} stop foot"))
        place(kc, bodies, frame)
        pockets.append((frame, 3.6, floor, tz + 1.0))
        turrets.append((frame, sx, sy, front))

    # pinky-table roller between low Eb and low C, on two small brackets
    ex, ey = LEVERS["low Eb (pinky)"][0]
    cx_, cy_ = LEVERS["low C (pinky)"][0]
    rf, _, _ = key_frame((ex + cx_) / 2, (ey + cy_) / 2, (ex + cx_) / 2, (ey + cy_) / 2 + 1)
    rz = P["turret"][1] + P["lever_travel"] + 0.3 + 3.4
    place(kc, [cylinder(kc, "x", (0, 0, rz), 2.0, 8.0, AP["Nickel"], "pinky roller"),
               post(kc, -4.6, 0, -1.0, rz, 0.8, AP["Brass"], "roller bracket"),
               post(kc, 4.6, 0, -1.0, rz, 0.8, AP["Brass"], "roller bracket")], rf)

    # turrets join the outer part under them; pockets cut every part they pass through
    for frame, sx, sy, front in turrets:
        tb = post(body_c, 0, 0, -1.5, P["turret"][1], P["turret"][0], AP["Chassis maroon"], "turret")
        place(body_c, [tb], frame)
        host = [b for b in body_c.bRepBodies if b.name.endswith("deck" if on_deck(sx, sy, front) else "shell")
                and b.boundingBox.minPoint.y <= mm(sy) <= b.boundingBox.maxPoint.y]
        tb = body_c.bRepBodies.item(body_c.bRepBodies.count - 1)
        combine(body_c, host[0], [tb], JOIN, keep=False)
    tools = []
    for frame, r, z0, z1 in pockets:
        post(body_c, 0, 0, z0, z1, r, AP["Chassis maroon"], "pocket")
        tool = body_c.bRepBodies.item(body_c.bRepBodies.count - 1)
        place(body_c, [tool], frame)
        tools.append(body_c.bRepBodies.item(body_c.bRepBodies.count - 1))
    for b in [b for b in body_c.bRepBodies if b not in tools]:  # one cut per part: far faster than one per pocket
        hits = [t for t in tools if b.boundingBox.intersects(t.boundingBox)]
        if hits:
            combine(body_c, b, hits, CUT)
    for t in tools:
        feats.removeFeatures.add(t)

    # --- back hardware: right thumb hook, left thumb pad, strap ring, OLED glass, menu buttons ---------
    sk = kc.sketches.add(kc.yZConstructionPlane)
    hook = [(-8, 0), (8, 0), (8, 2.5), (-5.5, 2.5), (-5.5, 9), (2, 9), (2, 11.5), (-8, 11.5)]
    hl = sk.sketchCurves.sketchLines
    hp = [sk.modelToSketchSpace(pt(0, yy, zz)) for yy, zz in hook]
    for i in range(len(hp)):
        hl.addByTwoPoints(hp[i], hp[(i + 1) % len(hp)])
    ei = kc.features.extrudeFeatures.createInput(sk.profiles.item(0), NEW)
    ei.setSymmetricExtent(val(18), True)
    thumb = kc.features.extrudeFeatures.add(ei).bodies.item(0)
    thumb.name, thumb.appearance = "thumb hook", AP["Key espresso"]
    soften(kc, [thumb], 1.0)
    thumb = kc.bRepBodies.itemByName("thumb hook")
    hf, _, _ = key_frame(0, P["thumb_rest_y"], 0, P["thumb_rest_y"] + 1, False)
    hook_screws = [post(kc, 0, yy, 1.8, 2.8, 1.6, AP["Brass"], "hook screw") for yy in (-5.0, 5.0)]
    place(kc, [thumb] + hook_screws, (tuple(a - 0.6 * b for a, b in zip(hf[0], (hf[3].x, hf[3].y, hf[3].z))),) + hf[1:])

    oy = sens["octave (thumb, back)"][1]
    pf, _, _ = key_frame(-8, oy - 16, -8, oy - 15, False)
    place(kc, [turned(kc, [(0, -1), (7, -1), (7, 1.0), (6.2, 2.0), (0, 2.3)], AP["Rubber"], "left thumb pad")], pf)
    ring = kc.sketches.add(kc.xZConstructionPlane)
    ring.sketchCurves.sketchCircles.addByCenterRadius(ring.modelToSketchSpace(pt(0, 0, 12)), mm(1.4))
    rax = ring.sketchCurves.sketchLines.addByTwoPoints(ring.modelToSketchSpace(pt(-5, 0, 7)), ring.modelToSketchSpace(pt(5, 0, 7)))
    rax.isConstruction = True
    ri = kc.features.revolveFeatures.createInput(ring.profiles.item(0), rax, NEW)
    ri.setAngleExtent(False, adsk.core.ValueInput.createByReal(2 * math.pi))
    sr = kc.features.revolveFeatures.add(ri).bodies.item(0)
    sr.name, sr.appearance = "strap ring", AP["Brass"]
    sf, _, _ = key_frame(0, P["strap_ring_y"], 0, P["strap_ring_y"] + 1, False)
    place(kc, [sr, turned(kc, [(0, -1.0), (3.5, -1.0), (3.5, 1.5), (2.4, 2.6), (0, 2.8)], AP["Brass"], "strap ring boss")], sf)
    st = P["sections"][-1]
    place(kc, [turned(kc, [(st[1] / 2 - 0.2, 0), (st[1] / 2 + 1.2, 0), (st[1] / 2 + 1.4, 0.6), (st[1] / 2 + 1.4, 2.6),
                           (st[1] / 2 + 1.2, 3.2), (st[1] / 2 - 0.2, 3.2)], AP["Brass"], "neck ferrule")],
          ((0, top - 3.2, 0), vec(1, 0, 0), vec(0, 0, -1), vec(0, 1, 0)))
    bead_prof = [(P["bell_mouth_r"] - 0.4 + 1.3 * math.cos(a), 1.3 * math.sin(a)) for a in (2 * math.pi * i / 16 for i in range(16))]
    place(kc, [turned(kc, bead_prof, AP["Brass"], "bell bead")], ((0, -L, bz), vec(1, 0, 0), vec(0, 0, -1), vec(0, 1, 0)))
    og = surface_z(0, o["y"], False)
    g = block(kc, -o["w"] / 2 + 0.3, o["w"] / 2 - 0.3, o["y"] - o["h"] / 2 + 0.3, o["y"] + o["h"] / 2 - 0.3,
              og + 0.8, og + 1.8, AP["Glass"], "OLED glass")
    for bx in (-9, 0, 9):
        bf, _, _ = key_frame(bx, o["buttons_y"], bx, o["buttons_y"] + 1, False)
        place(kc, [turned(kc, [(0, -2.0), (3.0, -2.0), (3.0, 0.6), (2.5, 1.3), (0, 1.5)], AP["Deck cream"], "menu button")], bf)

    # --- joints: spigot on each upper section into the one below, two back screws into bosses ------------
    for j in P["split_y"][1:]:
        sl = P["spigot"]
        outer = [(y, W - 2 * w - 0.4, D - 2 * w - 0.4, n) for y in (j - sl, j) for W, D, n in [section_at(y)]]
        inner = [(y, W - 4.4, D - 4.4, n) for y, W, D, n in outer]
        sp_body = loft(body_c, outer, NEW).bodies.item(0)
        loft(body_c, inner, CUT, bodies=[sp_body])
        for sx in (-18.0, 18.0):
            W, D, n = section_at(j - sl / 2)
            zin = -half_width(D / 2 - w - 2.4, W / 2 - w - 2.4, n, sx)  # spigot's inner face at the back
            boss = post(body_c, sx, j - sl / 2, zin - 0.5, zin + 4.0, 3.0, AP["Chassis maroon"], "boss")
            combine(body_c, sp_body, [boss], JOIN, keep=False)
            hole = post(body_c, sx, j - sl / 2, -40, zin + 3.0, 1.1, AP["Chassis maroon"], "screw hole")
            for b in (sp_body, shell_at(j - 1)):
                combine(body_c, b, [hole], CUT)
            feats.removeFeatures.add(hole)
            hf, _, _ = key_frame(sx, j - sl / 2, sx, j - sl / 2 + 1, False)
            place(kc, [turned(kc, [(0, -1.2), (2.3, -1.2), (2.3, 0.3), (1.9, 0.9), (0, 1.1)], AP["Brass"], "joint screw"),
                       post(kc, 0, 0, -7.0, -1.2, 1.0, AP["Nickel"], "joint screw shank")], hf)
        sp_body.name = f"{section_names[sum(j >= y for y in P['split_y'][1:])]} joint spigot"  # glued in place
    bsp = turned(body_c, [(10.3, -1.0), (12.3, -1.0), (12.3, P["spigot"]), (10.3, P["spigot"])], AP["Brass"], "bell spigot")
    mi = feats.moveFeatures.createInput2(coll([bsp]))
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(pt(0, 0, bz), vec(1, 0, 0), vec(0, 0, -1), vec(0, 1, 0))
    mi.defineAsFreeMove(m)
    feats.moveFeatures.add(mi)
    bsp.name = "Bell spigot"

    # --- board guides (card slots from the wall) and the battery cradle ---------------------------------
    def guide(x_edge, side, y0, y1, zb, host):
        """Card guide: a block from the wall to 1 mm over the board edge with a slot for the 1.6 mm board."""
        W, D, n = section_at((y0 + y1) / 2)
        wall_x = side * (half_width(W / 2 - w, D / 2 - w, n, zb + 0.8) + 2.0)  # well into the wall so it joins
        if abs(wall_x - x_edge) < 2.2:
            return  # the board edge bears on the wall here
        g = block(body_c, min(x_edge - side * 1.0, wall_x), max(x_edge - side * 1.0, wall_x), y0, y1, zb - 1.5, zb + 3.1,
                  AP["Chassis maroon"], "board guide")
        slot = block(body_c, min(x_edge - side * 1.0, x_edge + side * 0.3), max(x_edge - side * 1.0, x_edge + side * 0.3),
                     y0 - 1, y1 + 1, zb - 0.1, zb + 1.7, AP["Chassis maroon"], "slot")
        combine(body_c, g, [slot], CUT, keep=False)
        combine(body_c, host, [g], JOIN, keep=False)

    for name, (ox, top_y, zb) in plan.items():
        bw, bh = keys[name]["size"]
        for frac in (0.15, 0.5, 0.85):
            yc = top_y - bh * frac
            for x_edge, side in ((ox, -1), (ox + bw, 1)):
                guide(x_edge, side, yc - 5, yc + 5, zb, shell_at(yc))
    for frac in (0.25, 0.75):
        yc = P["neck_board_top"] - 52 * frac
        for x_edge, side in ((-13.0, -1), (13.0, 1)):
            guide(x_edge, side, yc - 4, yc + 4, -0.8, shell_at(yc))
    for frac in (0.15, 0.5, 0.85):
        yc = P["main_bottom"] + 110 * frac
        for x_edge, side in ((-16.0, -1), (16.0, 1)):
            guide(x_edge, side, yc - 5, yc + 5, P["main_z"] - 1.6, shell_at(yc))
    blen, bw_, bt = P["battery"]
    by0, bz0 = P["battery_y"], P["main_z"] + 1.0
    cradle = [block(body_c, sx0, sx1, by0 - 2.0, by0 + blen + 2.0, bz0, bz0 + bt, AP["Chassis maroon"], "cradle")
              for sx0, sx1 in ((-bw_ / 2 - 2.0, -bw_ / 2 - 0.2), (bw_ / 2 + 0.2, bw_ / 2 + 2.0))]
    cradle += [block(body_c, -bw_ / 2 - 2.0, bw_ / 2 + 2.0, yy0, yy1, bz0, bz0 + 4.0, AP["Chassis maroon"], "cradle")
               for yy0, yy1 in ((by0 - 2.0, by0 - 0.2), (by0 + blen + 0.2, by0 + blen + 2.0))]
    for side in (-1, 1):
        for yy in (by0 + 10, by0 + blen - 14):
            W, D, n = section_at(yy)
            xw = half_width(W / 2 - w, D / 2 - w, n, bz0 + 5) + 1.0
            cradle.append(block(body_c, min(side * (bw_ / 2 + 1.0), side * xw), max(side * (bw_ / 2 + 1.0), side * xw),
                                yy, yy + 4, bz0 + 4, bz0 + 6, AP["Chassis maroon"], "cradle rib"))
    combine(body_c, shell_at(by0), cradle, JOIN, keep=False)
    # 0.2 mm all round the cell: the main board's card guides reach 0.5 mm above the cell's floor
    clear = block(body_c, -bw_ / 2 - 0.2, bw_ / 2 + 0.2, by0 - 0.2, by0 + blen + 0.2, bz0 - 0.2, bz0 + bt + 0.2,
                  AP["Chassis maroon"], "cell clearance")
    combine(body_c, shell_at(by0), [clear], CUT, keep=False)

    # --- engraving: brass-filled logo along the bottom deck, port labels on the shoulder ----------------
    def text_along(c, plane, start, end, text, height):
        sk = c.sketches.add(plane)
        ln = sk.sketchCurves.sketchLines.addByTwoPoints(sk.modelToSketchSpace(pt(*start)), sk.modelToSketchSpace(pt(*end)))
        ln.isConstruction = True
        ti = sk.sketchTexts.createInput2(text, mm(height))
        ti.setAsAlongPath(ln, True, adsk.core.HorizontalAlignments.CenterHorizontalAlignment, 30 if len(text) < 9 else 15)
        return sk.sketchTexts.add(ti)

    lz = surface_z(0, 70)
    logo = text_along(body_c, offset_plane(body_c, body_c.xYConstructionPlane, lz + 1.0), (2.5, 35, lz + 1.0), (2.5, 105, lz + 1.0), "ECHELIS", 5.0)
    ci = feats.extrudeFeatures.createInput(logo, CUT)
    ci.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(val(1.5)), adsk.fusion.ExtentDirections.NegativeExtentDirection)
    ci.participantBodies = [piece["Bottom deck"]]
    for f in feats.extrudeFeatures.add(ci).faces:  # brass-filled look: the engraved walls and floors
        f.appearance = AP["Brass"]
    nz = surface_z(-5.5, 70) + 1.0  # model name, smaller, beside the maker's name
    name = text_along(body_c, offset_plane(body_c, body_c.xYConstructionPlane, nz), (-4.0, 35, nz), (-4.0, 105, nz), "NIGHTINGALE", 2.8)
    ci = feats.extrudeFeatures.createInput(name, CUT)
    ci.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(val(1.5)), adsk.fusion.ExtentDirections.NegativeExtentDirection)
    ci.participantBodies = [piece["Bottom deck"]]
    for f in feats.extrudeFeatures.add(ci).faces:
        f.appearance = AP["Brass"]
    for x, wd, ht, lbl in ports:
        zl = pz - 0.3 - ht - 2.6
        lab = text_along(body_c, body_c.xZConstructionPlane, (x - 8, 0, zl), (x + 8, 0, zl), lbl, 1.8)
        ci = feats.extrudeFeatures.createInput(lab, CUT)
        ci.setDistanceExtent(False, val(0.35))
        ci.participantBodies = [piece["Bottom shell"]]
        try:
            feats.extrudeFeatures.add(ci)
        except RuntimeError:
            pass  # shortcut: label left off if its text misses the shoulder wall; check the back render

    # --- mouthpiece (separate part: washable, no electronics, SPEC M7) ----------------------------------
    mp = comp("Mouthpiece").component
    sock_r = min(st[1], st[2]) / 2 - w - 0.3  # slips into the socket
    ssk = mp.sketches.add(offset_plane(mp, mp.xZConstructionPlane, top - 12))
    ssk.sketchCurves.sketchCircles.addByCenterRadius(ssk.modelToSketchSpace(pt(0, top - 12, 0)), mm(sock_r))
    spig = mp.features.extrudeFeatures.createInput(ssk.profiles.item(0), NEW)
    spig.setDistanceExtent(False, val(12))  # straight spigot inside the socket
    spigot = mp.features.extrudeFeatures.add(spig).bodies.item(0)
    build_crook(mp, spigot)  # bends back toward the player; add_bite_line adds the alto-style tip
    spigot.name, spigot.appearance = "Mouthpiece", AP["Key espresso"]

    # --- boards from KiCad STEP (STEP frame: x 0..W, y -H..0, parts on +Z) -----------------------------
    def place_step(name, origin, xdir, ydir, zdir):
        opts = app.importManager.createSTEPImportOptions(str(REPO / "cad" / "step" / f"{name}.step"))
        holder = comp(f"PCB {name}")
        app.importManager.importToTarget2(opts, holder.component)
        m = adsk.core.Matrix3D.create()
        m.setWithCoordinateSystem(pt(*origin), vec(*xdir), vec(*ydir), vec(*zdir))
        holder.transform2 = m
        design.snapshots.add()  # parametric designs keep an occurrence move only through a snapshot

    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    for name, origin in plan.items():
        place_step(name, origin, X, Y, Z)
    place_step("ewi-neck", (-13.0, P["neck_board_top"], -0.8), X, Y, Z)
    # main board flipped about Y: parts face the back, connector edge (STEP y = -110) at the shoulder
    place_step("ewi-main", (16.0, P["main_bottom"] + 110, P["main_z"]), (-1, 0, 0), Y, (0, 0, -1))

    bat = comp("Battery 1S 2000 mAh").component
    block(bat, -bw_ / 2, bw_ / 2, by0, by0 + blen, bz0, bz0 + bt, AP["Glass"], "103450 cell")

    board_mounts(design)
    notch_deck_beads(design)
    add_tubing(design)
    add_bite_line(design)

    for c in design.allComponents:  # show solids only
        for s in c.sketches:
            s.isLightBulbOn = False
        for pl in c.constructionPlanes:
            pl.isLightBulbOn = False
    app.activeViewport.fit()
    print("body parts:", ", ".join(b.name for b in body_c.bRepBodies))
    print("leather bodies:", pads_occ.component.bRepBodies.count, " keywork bodies:", kc.bRepBodies.count)
