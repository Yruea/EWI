# EWI hardware (schematic rev 0.1)

Four KiCad 10 boards, generated from one Python file. Edit the netlists in [`gen_schematics.py`](gen_schematics.py), then run:

```
python hardware/gen_schematics.py
```

It writes each `<board>/<board>.kicad_sch`, runs KiCad ERC, and exports a PDF. It exits non-zero on any ERC error. Rev 0.1: 0 errors, 0 warnings on all four boards (library-table warnings from the local KiCad config are filtered out).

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

## Changes from the block diagram

- **MAX17048 fuel gauge removed.** Its datasheet could not be retrieved and JLCPCB does not stock it. A 1 MΩ / 1 MΩ divider on GPIO2 reads battery voltage instead (2 µA drain).
- **RGB status LED replaced by one plain LED** on GPIO21. A WS2812B needs about 3.5 V or more, and the rail is 3.3 V.
- The power switch drives the enable pins of both LDOs, so no load current passes through the switch.

## Open items before layout

- Footprints still to draw: BQ25185 (TI DLH WSON-10, 2 x 2 mm), MS4525DO (J-lead SMT), MP3V5004GP (case 1369 SOP-8 with port).
- Confirm the MS4525DO ordering code (`MS4525DO-SS3AI001GS` is assembled from the datasheet's code table) and its stock. Neither the MS4525DO nor the MAX17048 is on JLCPCB.
- PCM5102A LDOO capacitor (1 µF) and TPA6132A2 exposed pad to GND: check against the TI datasheets.
- TPA6132A2 gain pins set to -6 dB (G0 = G1 = 0) to keep the 2.1 Vrms DAC output from clipping on a 3.3 V supply. Check the gain table.
- Key numbering K01-K22 is generic. Map it to sax keys once the alto is measured.
- OLED connector pin order matches common 4-pin SSD1306 modules. Check it against the module bought.
