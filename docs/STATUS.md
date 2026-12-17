# Echelis Nightingale: status (2026-12-17)

**Verdict:** the design is complete on paper. Every check that can run without hardware passes. The instrument is **not finished**, because nothing has been built yet. Seven spec items (R1-R7, R11, M3, M4, M10, M13) can only be closed by measuring real parts. Two assumptions in the schematic also need a datasheet or a multimeter before boards are ordered.

![Nightingale turntable](../media/ewi-turntable.gif)

## Where each part stands

| Area | State | Evidence |
|---|---|---|
| Requirements | Done, draft 0.1. All six open questions decided | [SPEC.md](SPEC.md) |
| Research | Done | [report](../reports/EWI%20hardware%20requirements%20and%20parts.md), 5 source notes |
| Breath-chain simulation | Done; reruns give the same numbers | [sim](../sim/README.md) |
| Schematics, 4 boards | Done, rev 0.2 | KiCad ERC: 0 errors (rerun 2026-12-17) |
| PCB layouts, 4 boards | Done, rev 0.2 | KiCad DRC: 0 errors, 0 unconnected, 0 parity (rerun 2026-12-17) |
| JLCPCB order files | Ready, reviewed | [REVIEW-rev0.2](../hardware/jlcpcb/REVIEW-rev0.2.md) |
| Firmware | Feature-complete for v1; builds (641 KB image) | QEMU unit tests: 17 pass |
| Body (Fusion) | Modelled in full, 2,099 timeline features | [cad](../cad/README.md), renders below |
| Mouthpiece, tubing, bite bladder | Modelled; clash-checked | contacts only at barbs and the nipple press fit |
| **Built hardware** | **None** | no boards ordered, no prints, no bladder cast |

## Checks run for this report

| Check | Result |
|---|---|
| KiCad DRC with schematic parity, all 4 boards | 0 errors, 0 unconnected, 0 parity. Warnings are only library-table links from this PC's KiCad setup (78 / 5 / 42 / 36) |
| KiCad ERC, all 4 boards | 0 errors. Warnings are only library and footprint links (same cause) |
| `sim/breath_chain.py` | Same table as the committed results; the 80 Hz one-pole still passes with 6.83 ms USB total |
| Firmware `ewi_core` unit tests (QEMU, 17 test cases) | 17 tests, 0 failures, 0 ignored: `EWI TESTS PASSED` |
| Fusion interference, mouthpiece against everything | Only the three tube-over-barb fits (3.4-6.0 mm³) and the bladder nipple press fit (0.39 mm³) |

## The electronics

```
Mouthpiece ─ breath tube ─► MS4525DO (I2C, 0.5 ms) ┐
           ─ bite bladder ► MP3V5004GP (ADC)       ├─ neck board 26x52, 2 layers
22 keys ─ magnet ─► DRV5033FA hall x22 ─► 74HC165 x4 ─ SPI ─┐  key boards 40x112 + 36x100, 2 layers
                                                    ESP32-S3-MINI-1, 1 kHz loop ─ main board 32x110, 4 layers
     USB-C (MIDI + charge) · BLE-MIDI · TRS MIDI · PCM5102A ─► TPA6132A2 ─► headphones
     BQ25185 power-path charger · 2 LDOs (3V3, quiet A3V3) · 1S 2,000 mAh cell · OLED + 3 buttons
```

| Board | Size | Layers | Holds | BOM lines | Parts cost per board (JLCPCB, 2026-12-16) |
|---|---|---|---|---|---|
| Main | 32 x 110 mm | 4 | MCU, charger, LDOs, audio, MIDI, UI | 36 | about $12.40 + $51 extended-part fees |
| Neck | 26 x 52 mm | 2 | breath and bite sensors | 7 | about $21.20 (MP3V5004GP is $20.88) + $9 |
| Upper keys | 40 x 112 mm | 2 | 12 hall switches, 2 x 74HC165 | 7 | about $4.75 + $9 |
| Lower keys | 36 x 100 mm | 2 | 10 hall switches, 2 x 74HC165 | 7 | about $4.10 + $9 |

Design points worth knowing:

- **Key power.** 22 hall switches always on draw 59 mA, about 7 h on the cell, which misses the 8-10 h target. They sit on one P-FET rail that is switched on for 100 µs every 1 ms, which brings it to about 6 mA. All 22 are latched at the same instant, so there is no skew between keys.
- **Two pressure sensors, two buses.** The bite sensor is analog because a second MS4525DO would clash with the first at I2C address 0x28.
- **Audio isolation.** The DAC and amp sit at the far end of the main board by the jacks, about 50 mm from the ESP32, on their own A3V3 LDO.
- **Play while charging.** The BQ25185 is a power-path charger: the system runs from USB while the cell charges.

### Latency budget (from code and datasheets, not yet measured)

| Path | Breath onset | Fingering change | Target |
|---|---|---|---|
| Gesture to USB host | 0.5-3.5 ms | 3.1-5.1 ms | 10 ms: pass |
| Gesture to headphones (onboard synth) | 3.0-6.0 ms | 5.6-7.6 ms | 10 ms: pass |
| BLE-MIDI | adds 7.5-22.5 ms | same | best effort (R7) |

### Breath filter choice (simulation)

| Filter | dB at 50 Hz | Group delay at 5 Hz | USB total | Pass |
|---|---|---|---|---|
| one-pole 30 Hz (NuEVI default) | -5.8 | 5.16 ms | 9.33 ms | no |
| **one-pole 80 Hz (chosen)** | -1.4 | 1.98 ms | 6.83 ms | yes |
| Butterworth-2 80 Hz | -0.6 | 2.81 ms | 8.33 ms | yes, overshoots on attacks |
| Bessel-2 80 Hz | -1.1 | 2.69 ms | 7.83 ms | yes |
| moving average, 8 taps | -0.6 | 1.75 ms | 7.33 ms | yes |

## The instrument

| Front | Back | Mouthpiece | Bite bladder |
|---|---|---|---|
| ![front](../media/ewi-body-front.png) | ![back](../media/ewi-body-back.png) | ![mouthpiece](../media/ewi-mouthpiece-side.png) | ![bladder](../media/ewi-bite-bladder.png) |

| Measure | Model | Spec | Note |
|---|---|---|---|
| Overall length | 684 mm | M1: 630-700 mm | pass |
| Width | 90 mm (bell mouth); body 56-84 mm with wings | M2: 103-133 mm | **below**. M2 was written for a curved sax body; the body is now straight like an Aerophone, so M2 needs rewriting rather than the body widening |
| Mass | about 0.55 kg with printed keys, 0.75 kg with brass keys (estimate) | M3: under 1.1 kg | estimate from modelled volumes; weigh the first print |
| Print sections | bell 110, bottom 130, middle 135 mm, top | M5: each under 250 mm | pass |
| Keys | 22, pivoting, magnet per key | M4, M11 | positions **approximate** |

Mass estimate, from Fusion volumes: body 332 cm³ PA12 (about 335 g), leather pads 75 cm³ (about 65 g), mouthpiece 34 cm³ SLA (about 40 g), cell (about 38 g), 4 boards (about 40 g), tubing (about 6 g), keywork 26 cm³ (about 30 g printed, about 220 g brass).

## What still needs real-world tests

| # | Test | Closes | Needs |
|---|---|---|---|
| 1 | Measure key positions on a real alto; update `KEYS` in `gen_pcb.py`; regenerate key boards | M4 | an alto and calipers |
| 2 | Magnet size and gap: field above 6.8 mT pressed, below 0.5 mT released | M13 | one printed key + DRV5033 + magnets |
| 3 | Confirm the MP3V5004GP pinout matches the 5 V family's SOP-8 (assumed) | neck board | datasheet for the 3 V part, or a continuity check |
| 4 | Confirm the TRS type A pin mapping (tip = pin 5, ring = pin 4; assumed) | I3 | MIDI Association RP-054 drawing, or a TRS-to-DIN adapter test |
| 5 | Add mounting holes from the body, then order | all boards | body bosses designed |
| 6 | Cast a test bladder; tune squeeze against the bite sensor | bite feel | silicone, a printed mould |
| 7 | Mouthpiece test rig: log breath and bite at 2-5 kSPS | R1-R5, V1 | neck board + printed mouthpiece |
| 8 | Board bring-up, 9 stages | V6 | assembled boards ([checklist](bringup.md)) |
| 9 | Measured latency (firmware test mode + `tools/latency.py`) | R6, R7, V4 | assembled main board |
| 10 | Battery rundown, 8-10 h | R11, V5 | full build |
| 11 | Weigh it; find the balance point and strap ring position | M3, M10 | full build |

Ordering risks: PCM5102A had only 263 in stock at JLCPCB; TPA6132A2 and MS4525DO can't be placed by JLCPCB (hand-solder or global sourcing). The MS4525DO ordering code is still unconfirmed with TE.

## Repository at a glance

| | |
|---|---|
| Commits | 56 since 2026-12-10, last `954ac2f` |
| Source lines (C, Python) | firmware 1,982 (main 778, core 707, tests 497) · hardware generators 1,306 · CAD 1,406 · sim 316 |
| Files changed most often | hardware (160), firmware (104), media (45), cad (26) |
| Renders | 18 files in `media/`, including a 36-frame turntable |
| Open roadmap items | 4 |
