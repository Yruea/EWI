# EWI hardware (schematic rev 0.2)

Four KiCad 10 boards, generated from one Python file. Edit the netlists in [`gen_schematics.py`](gen_schematics.py), then run:

```
python hardware/gen_footprints.py
python hardware/gen_schematics.py
```

It writes each `<board>/<board>.kicad_sch`, runs KiCad ERC, and exports a PDF. It exits non-zero on any ERC error. Rev 0.2: 0 errors, 0 warnings on all four boards (library-table warnings from the local KiCad config are filtered out).

| Board | Folder | What it holds |
|---|---|---|
| Main | [`ewi-main`](ewi-main/ewi-main.pdf) | USB-C, BQ25185 charger, LDOs, ESP32-S3-MINI-1, PCM5102A + TPA6132A2 audio, TRS MIDI out, buttons, LED, OLED and board links |
| Neck | [`ewi-neck`](ewi-neck/ewi-neck.pdf) | MS4525DO breath sensor, MP3V5004GP bite sensor |
| Upper keys | [`ewi-keys-upper`](ewi-keys-upper/ewi-keys-upper.pdf) | 12 DRV5033FA hall switches, 2 x 74HC165 |
| Lower keys | [`ewi-keys-lower`](ewi-keys-lower/ewi-keys-lower.pdf) | 10 DRV5033FA hall switches, 2 x 74HC165 |

The drawing style is label-based: every pin has a short wire and a net label, so the netlist is the design and the page is its view.

## Values and where they come from

| Part / value | Source |
|---|---|
| BQ25185 pinout, R_ILIM/VSET 18 kΩ (4.2 V, 500 mA input), R_ISET 1 kΩ (300 mA charge), 10 kΩ / B3435 NTC, SYS 4.5 V | TI datasheet SLUSF65B (Aug 2026), Table 4-1, Table 6-1, section 6.3.9, section 7.2 |
| MS4525DO pinout (1 GND, 2 SUPPLY, 3 SDA, 4 SCL, 5 INT, 6-8 NC), 100 nF within 2 cm, address 0x28 for interface code I | TE MS4525DO datasheet (07/2023), pinout table and ordering information |
| MP3V5004GP pinout (2 VS, 3 GND, 4 VOUT; 1 and 5-8 do not connect), 1 µF + 10 nF supply, 470 pF output | NXP MPxx5004 datasheet, Table 1 and application figure. **Assumption:** the 3 V MP3V5004GP keeps the 5 V family's SOP-8 pinout |
| MIDI OUT 33 Ω (0.5 W) to 3.3 V on DIN pin 4, 10 Ω from UART TX on pin 5, buffer optional | MIDI Association CA-033 (2014), Figure 1 |
| TRS type A: ring = pin 4, tip = pin 5, sleeve = pin 2 | **Assumption.** RP-054 gives the mapping only as a drawing, which was not read |
| ESP32-S3, PCM5102A, TPA6132A2, USBLC6-2SC6, AP2112K, TPS7A20, 74HC165, DRV5033, AO3401A pinouts | KiCad 10 standard symbol libraries |

## Custom footprints

[`gen_footprints.py`](gen_footprints.py) writes [`lib/EWI.pretty`](lib/EWI.pretty). Each board's `fp-lib-table` points at it.

| Footprint | Part | Source |
|---|---|---|
| `TI_WSON-10_2x2mm_P0.4mm_DLH0010A` | BQ25185 | TI example board layout for DLH0010A: pads 0.5 x 0.2, 2.1 mm centre to centre, 0.4 mm pitch; thermal pad 0.9 x 1.5 (pad 11, to GND), paste 0.85 x 1.38 |
| `TE_MS4525DO_SS_J-Lead` | MS4525DO-SS...S | TE datasheet 07/2023 page 12: 8 J-leads at 2.54 mm, lead width 0.5 mm, port 7.5 mm at +Y |
| `NXP_SOP-8_Case1369_SidePort` | MP3V5004GP | NXP MPxx5004 section 4.2: pads 2.54 x 1.52, 2.54 mm pitch, 16.76 mm between rows; case 1369 body and port |

## PCBs (layout rev 0.2)

[`gen_pcb.py`](gen_pcb.py) builds each board from its schematic: outline, stackup, placement, Freerouting autoroute, ground planes, then KiCad DRC with schematic parity. Run it with KiCad's Python; it needs Java and Freerouting 2.6.0 in `hardware/.tools/` (not committed):

```
"%LOCALAPPDATA%/Programs/KiCad/10.0/bin/python.exe" hardware/gen_pcb.py ewi-main ewi-neck
```

| Board | Size | Layers | Result |
|---|---|---|---|
| Main | 32 x 110 mm | 4: F signal, In1 GND plane, In2 signal, B signal | Fully routed, 0 DRC errors, 0 parity errors |
| Neck | 26 x 52 mm | 2: F signal, B GND pour | Fully routed, 0 DRC errors, 0 parity errors |
| Upper keys (left hand) | 40 x 112 mm | 2: F signal, B GND pour | Fully routed, 0 DRC errors, 0 parity errors |
| Lower keys (right hand) | 36 x 100 mm | 2: F signal, B GND pour | Fully routed, 0 DRC errors, 0 parity errors |

The only remaining DRC findings are library-table warnings from the local KiCad setup.

- Main board is 32 mm wide, not 30: USB-C and two PJ320D jacks need about 31 mm across the bottom edge.
- Placement: ICs and connectors have fixed coordinates (`fixed`). Each decoupling capacitor and pin resistor is placed against its pin (`near`): outside the pin's side of the part, nearest free spot first. All 28 sit within 3.8 mm of their pin, most within 2 mm. Leftover passives are packed into regions around them.
- Audio (DAC, amplifier) sits at the bottom by the jacks, about 50 mm from the ESP32. The A3V3 LDO sits by the 3V3 LDO, so the charger's SYS rail stays short and only the quiet A3V3 output runs down to the audio parts.
- Tracks: signals 0.15 mm, power 0.3 mm (500 mA input, 300 mA charge). Every power track is 0.3 mm except escapes under 1 mm at the BQ25185's 0.4 mm pitch pins.
- Freerouting's necked retry routes a whole power connection at 0.15 mm when one end is a fine-pitch pin. A cap right at the pin keeps that connection short. BAT from C3 to the battery connector is drawn by the script on B.Cu (`hand`), because C3's GND pad sits in the direct path. After routing, `widen_power` widens leftover thin power segments as far as DRC allows. The run reports any power track under 0.3 mm that is longer than 1.5 mm.
- Freerouting's optimizer is multi-threaded, so each run gives a different board. The script routes up to 5 times (`EWI_TRIES`) and keeps the first clean try, or the best one.
- Silkscreen: `tidy_silk` sets every reference label to 0.8 mm text with a 0.15 mm stroke, the smallest JLCPCB prints legibly. It puts each label at the first spot beside its part that is clear of pads, silkscreen, other parts and other labels. Labels with no free spot move to F.Fab, so they still show on the assembly drawing: C3, C9, C10, C11, R12, R15, SW2 and U5 on the main board, and C4 on the neck. ESP32 outline lines are pulled 0.2 mm back from the board edge.
- Freerouting router settings only take effect as environment variables (`FREEROUTING__ROUTER__...`); it ignores the command-line forms.
- Antenna end of the ESP32 module sits at the top board edge. The footprint's keepout keeps all copper out above it.
- PJ320D jacks are 4-pole. A TRS plug's sleeve touches both R2 and S, so both connect to GND in the schematic.
- Key boards: each DRV5033FA hall switch sits at its key's position, with its 10k pull-up and 10n cap against its pins. The positions in `KEYS` are **approximate**, estimated from alto key spacing in fingering charts and photos. Replace them with measurements from a real alto (SPEC M4) and rerun `gen_pcb.py` and `gen_jlc.py`.
- Key map (shift-register bit order, as the firmware reads it):

| Bits | Keys |
|---|---|
| K01-K12, upper board, left hand | octave (thumb), palm D, palm Eb, palm F, B, bis Bb, A, G, G#, low C#, low B, low Bb |
| K13-K22, lower board, right hand | high E (side), side C, side Bb, F, E, alt F#, D, high F# (side), low Eb, low C |

  Front F is left out, so the left hand fits the 12 inputs the schematic gives it. Palm F plays the same note.

## Mounting

Each board carries M2 SMT threaded spacers (YIYUAN SMTSOM230BTR, LCSC C5221851: 5.56 mm flange, 3 mm tall, 1.53 mm shank) on its part side. JLCPCB places them with the other top-side parts. An M2 screw comes from outside the body's back wall, up a printed pillar, and into the spacer. The card guides hold each board sideways and in depth. The spacers stop it sliding along the body and rattling.

| Board | Spacers (KiCad mm) | Screw |
|---|---|---|
| Main | H1 (4, 89) | M2 x 8; the pillar meets the spacer, since the parts face the back |
| Neck | H1 (22, 47.5) | M2 x 10, through the board from the bare side |
| Upper keys | H1 (15.5, 16.5), H2 (34.5, 108) | M2 x 10 |
| Lower keys | H1 (18, 5), H2 (32, 68) | M2 x 10 |

- Each spot is the one place on its board with 3.5 mm clear of copper and parts. The main and neck boards are dense, so they get one spacer each; the card guides take the rest of the load.
- `MOUNTS` in `gen_pcb.py` lists them. `build` places them before packing, so a full rebuild routes round them. The body script reads the same list for its pillars.
- Footprint `SMT_Standoff_M2_D5.56_L3`: plated 4.25 mm hole, 6.6 mm pad, board-only, no net, so the planes clear round it. **Assumption:** the spacer's datasheet could not be read; the hole and pad follow PEM's SMTSO-M2 pattern for 1.6 mm boards. Confirm against the YIYUAN drawing before ordering.
- Added in place on the routed rev 0.2 boards, without re-routing: DRC 0 errors, 0 unconnected, 0 parity on all four.

## JLCPCB order files

[`gen_jlc.py`](gen_jlc.py) writes the order files for each routed board to [`jlcpcb/`](jlcpcb/). Run it with KiCad's Python after `gen_pcb.py`:

```
"%LOCALAPPDATA%/Programs/KiCad/10.0/bin/python.exe" hardware/gen_jlc.py
```

| File | Contents |
|---|---|
| `<board>-gerbers.zip` | Copper, mask, paste, silkscreen and outline gerbers (Protel extensions, no X2, mask subtracted from silk), with PTH and NPTH Excellon drill files in mm. Upload this to the PCB quote. |
| `<board>-bom.csv` | `Comment, Designator, Footprint, LCSC Part #`, one line per value and footprint. |
| `<board>-cpl.csv` | `Designator, Mid X, Mid Y, Layer, Rotation` in mm, only for parts in the BOM. |

- Order the main board as 4 layers, 1.6 mm, and the neck and key boards as 2 layers.
- LCSC part numbers come from the JLCPCB parts library (`LCSC` in `gen_jlc.py`), basic parts first: 35 of 36 lines on the main board and 6 of 7 on the neck. The TPA6132A2 (listed, 0 stock) and MS4525DO (not listed) have no number: order them through JLCPCB global sourcing or solder them by hand. Order review with live stock: [`jlcpcb/REVIEW-rev0.2.md`](jlcpcb/REVIEW-rev0.2.md).
- Rotations and centres are fitted per part, not taken from a footprint-name table: JLCPCB places each LCSC part at the angle and origin of its EasyEDA footprint, so `gen_jlc.py` fetches that footprint (cached in `.tools/easyeda/`), fits the KiCad pads onto it, and writes the corrected angle and centre. This is why the two SOT-23-5 regulators differ: AP2112K +270°, TPS7A2033 +180°. Other corrections: AO3401A +180°, USBLC6 and PCM5102A +270°, JST PH +180°; the ESP32 module, USB-C and PJ320D centres move 2.55, 1.57 and 0.92 mm. The run stops if any fit is off by 0.5 mm or more. BQ25185 +270° and MP3V5004GP 0° (rev 0.2 review). The two parts without an LCSC number (TPA6132A2, MS4525DO) keep KiCad's angle: check them in JLCPCB's placement preview.

### Before ordering

- Look over the label positions in KiCad. A few labels in dense spots sit up to 4 mm from their part.
- Read the [rev 0.2 order review](jlcpcb/REVIEW-rev0.2.md): live stock, the two parts JLCPCB cannot place, and the open questions.
- Move the key sensors to measured alto positions (SPEC M4).
- Confirm the mounting spacer's hole and pad against the YIYUAN SMTSOM230BTR drawing (see Mounting).

## Rev 0.2: test points

Main board only, for bring-up ([`docs/bringup.md`](../docs/bringup.md)). Bare pads, not assembled: their footprints are excluded from the BOM and CPL.

| Pad | Net | Size | Where |
|---|---|---|---|
| TP1, TP2 | U0TXD, U0RXD (ESP32 TXD0/RXD0, the ESP-IDF console, 115200 baud) | 1.0 mm | 2 x 2 group right of the ESP32: TP1 top left, TP2 top right; each label sits under its pad |
| TP3, TP4 | ESP_EN (short to GND to reset), GND | 1.0 mm | Below TP1, TP2 |
| TP5-TP9 | VBUS, SYS, BAT, +3V3, GND | 1.5 mm | Row between the regulators and the charger, y = 50 mm |
| TP10, TP11 | A3V3, GND | 1.5 mm | Right of the DAC |

Reference labels are placed from their measured text box: KiCad's box for 0.8 mm text is about 1.56 mm tall, and offsetting by half the glyph height put every label spot onto small parts' own silkscreen. With that fixed, 4 labels on the main board stay on F.Fab (C10, R12, SW2, U5) instead of 12. `silk_first` puts chosen labels ahead of the rest: D1, the status LED named in the bring-up checklist, takes the spot C10 had. The neck and key boards were relabelled the same way, copper untouched: every label is now on silk (5 were on F.Fab before).

The native USB port is USB-MIDI in the firmware, so TP1/TP2 are the only way to read the boot log and crash dumps. Placing TP10/TP11 at the left edge pushed an HP_L via 0.27 mm from the board edge on every route; on the right they route clean.

## Changes from the block diagram

- **MAX17048 fuel gauge removed.** Its datasheet could not be retrieved and JLCPCB does not stock it. A 1 MΩ / 1 MΩ divider on GPIO2 reads battery voltage instead (2 µA drain).
- **RGB status LED replaced by one plain LED** on GPIO21. A WS2812B needs about 3.5 V or more, and the rail is 3.3 V.
- The power switch drives the enable pins of both LDOs, so no load current passes through the switch.

## Open items

- MS4525DO pads: TE's PCB layout note was not obtained. The pads cover the J-lead contact (10.4 to 12.7 mm lead span) plus 0.4 mm each way. Check against the note or a sample.
- MP3V5004GP pads use NXP's minimum recommended SOP footprint (section 4.2, drawn for case 98ASB17756C). Case 1369 has the same 2.54 mm pitch; its 18.21 mm lead tip span fits the 16.76 mm pad row spacing.
- Confirm the MS4525DO ordering code (`MS4525DO-SS3AI001GS` is assembled from the datasheet's code table) and its stock. Neither the MS4525DO nor the MAX17048 is on JLCPCB.
- PCM5102A LDOO capacitor (1 µF) and TPA6132A2 exposed pad to GND: check against the TI datasheets.
- TPA6132A2 gain pins set to -6 dB (G0 = G1 = 0) to keep the 2.1 Vrms DAC output from clipping on a 3.3 V supply. Check the gain table.
- Key numbering K01-K22 is generic. Map it to sax keys once the alto is measured.
- OLED connector pin order matches common 4-pin SSD1306 modules. Check it against the module bought.
