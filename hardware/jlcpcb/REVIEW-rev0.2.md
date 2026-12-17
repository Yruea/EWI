# Rev 0.2 JLCPCB order review (2026-12-16)

Review of the order files in this folder before anything is ordered. Stock and prices were read live from the JLCPCB parts library on 2026-12-16 and change daily: check them again in the quote.

## Verdict

The files are ready to upload. Three questions are not file problems; settle them before paying:

1. **Key boards.** Their hall sensor positions are approximate (SPEC M4: they must be measured on a real alto). Boards ordered now will likely need a second spin.
2. ~~No mounting holes on any board.~~ Added 2026-12-17: M2 SMT spacers (LCSC C5221851, 6,080 in stock) on every board, screwed from outside the body (hardware README, Mounting). Their hole and pad follow PEM's SMTSO-M2 pattern; confirm them against the YIYUAN drawing.
3. **Two parts JLCPCB can't place:** TPA6132A2 (main U7) and MS4525DO (neck U1). See Parts.

## Gerbers and drills

| Board | Outline | Layers in zip | Drills | Result |
|---|---|---|---|---|
| Main | 32 x 110 mm | 4 copper (gtl, g1, g2, gbl), mask, paste, silk both sides, gm1 | PTH 0.3 mm vias (184), 0.2 mm (4, TPA6132A2 thermal vias), 0.6 mm (4, USB-C shell tabs); NPTH 0.65/0.9/1.5 mm (8, connector pegs) | OK: 4-layer minimum drill is 0.15 mm |
| Neck | 26 x 52 mm | 2 copper, mask, paste, silk, gm1 | PTH 0.3 mm (8) | OK |
| Upper keys | 40 x 112 mm | same | PTH 0.3 mm (60) | OK |
| Lower keys | 36 x 100 mm | same | PTH 0.3 mm (52) | OK |

DRC on all four: 0 errors, 0 unconnected, 0 schematic parity. The only findings are library-table warnings from the local KiCad setup. ERC: 0 errors, 0 warnings on all four.

Quote settings: main board 4 layers, 1.6 mm; the others 2 layers, 1.6 mm. Default 1 oz copper, HASL or ENIG (ENIG is flatter for the 0.4 mm-pitch BQ25185 and 0.5 mm-pitch TPA6132A2).

## Parts

All parts are on the top side and SMD (the USB-C connector has 4 through-hole shell tabs, which JLCPCB assembles as part of the SMD part; confirm in the quote).

| Board | BOM lines | With LCSC number | Extended lines (about $3 fee each) | Parts per board |
|---|---|---|---|---|
| Main | 36 | 35 | 17: $51 | about $12.40 |
| Neck | 7 | 6 | 3: $9 | about $21.20 (MP3V5004GP is $20.88 of it) |
| Upper keys | 7 | 7 | 3: $9 | about $4.75 |
| Lower keys | 7 | 7 | 3: $9 | about $4.10 |

Every numbered line has stock for 5 boards. The lowest:

| Part | LCSC | Stock | Needed for 5 boards |
|---|---|---|---|
| PCM5102APWR | C107671 | 263 | 5. Low: order soon or it may run out |
| MP3V5004GP | C3253855 | 250 | 5 |
| TL3342F260QG (3 buttons) | C2886894 | 3326 | 15 |
| DRV5033FAQDBZR | C2869057 | 4451 | 110 (both key boards) |

**Changed in this review:** BQ25185DLHR (C19725033, 5047 in stock) and MP3V5004GP (C3253855) are now in the JLCPCB library. Both were added to `gen_jlc.py`. Fitting their pads to JLCPCB's footprints corrected the placement angles: BQ25185 +270°, MP3V5004GP 0° (KiCad had it at 180°). Without the numbers, both would have been placed at the wrong angle.

**Still without a number:**

| Part | Board | JLCPCB library | Plan |
|---|---|---|---|
| TPA6132A2RTER | Main U7 | C69901, 0 in stock | Global sourcing in the quote (JLCPCB buys it), or leave unplaced and solder by hand. WQFN-16 with an exposed pad needs hot air or a hot plate |
| MS4525DO-SS3AI001GS | Neck U1 | Not listed | Buy from a distributor, solder by hand (J-leads, fine with an iron). The ordering code is still unconfirmed with TE |

**Fee savings:** a search for basic-library equivalents of the passive extended lines (330n 0402, 33 Ω 1206, 470p 0402, green 0603 LED) found only 470p in 0603 (C1620), which would mean a footprint change on the neck. Not worth it for one order.

## Placement (CPL)

- 68 / 7 / 42 / 36 rows. All top side, all inside their outlines. Test points TP1-TP11 are excluded.
- Rotation and centre are fitted per part against JLCPCB's EasyEDA footprints. Only the two unnumbered parts keep KiCad's angle: check U7 (main) and U1 (neck) in the placement preview, pin 1 to the dot.

## Still open from the design (hardware/README.md)

- MS4525DO pads and PCM5102A, TPA6132A2 details marked "check against the datasheet".
- OLED connector pin order vs the module bought.
- TRS MIDI type A pin-out assumed (RP-054 not read).
- Key numbering and positions (SPEC M4).
