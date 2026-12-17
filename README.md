# Echelis Nightingale

A breath-controlled electronic wind instrument (EWI) that plays like an alto saxophone and makes its own sound. You blow into a mouthpiece and finger 22 saxophone keys. An ESP32-S3 turns breath, bite and fingering into notes for a synth built into the instrument, and sends the same performance out as MIDI over USB, Bluetooth and a TRS jack.

![The body in Autodesk Fusion: maroon shell, cream key deck, leather side pads, brass bell](media/ewi-turntable.gif)

![Main board, rev 0.2 (KiCad 3D render)](media/ewi-main-3d.png)

**Status:** working instrument · demonstrated at Austin Straight Music · offered through Echelis Audio

**This repository** documents the rebuild. That covers the requirements, the research behind them, a signal-chain simulation, four circuit boards (schematics, layouts and factory order files) and the firmware. The electronics design is complete and the firmware is written and tested in an emulator. The body is modelled in Autodesk Fusion with working keywork and the four boards inside it ([cad](cad/README.md)). No rebuild board has been manufactured yet.

| | |
|---|---|
| **Plays like** | Alto sax: 22 keys, sax fingering, low Bb to high F# |
| **Expression** | Breath (TE MS4525DO pressure sensor) and bite (NXP MP3V5004GP); bite bends pitch for vibrato |
| **Sound** | Onboard analog-style synth, 6 presets, 3.5 mm headphone out |
| **MIDI** | USB-C (class compliant), Bluetooth LE MIDI, 3.5 mm TRS type A |
| **Latency budget** | 3.0-6.0 ms breath to headphones, 0.5-3.5 ms breath to a USB host (target: 10 ms or less) |
| **Power** | 1S Li-ion, 2,000 mAh, USB-C charging, play while charging, 8-10 h target |
| **Electronics** | 4 boards: main (4 layers), neck, upper keys, lower keys (2 layers each) |
| **Firmware** | ESP-IDF 6.1, 1 kHz control loop, 48 kHz audio, 17 unit tests passing in QEMU |

---

## Project history

- **September 2024** · started the first version as a 10th grader: early breath-pressure tests and firmware, no documentation yet.
- **2024–2026** · tuned it by ear the way I practice music: play, listen, change one variable, play again. The version that came out of that is what I later demoed at Austin Straight Music.
- **December 2026** · began documenting the rebuild here: the requirements spec, the breath-chain simulation, and the current design work. The commit history measures the documentation, not the project.

## Why I built it

I play alto saxophone. Most electronic wind instruments feel like switches: a note is on or off. I wanted one that responds to air the way a saxophone does: more breath, louder; less breath, softer; no delay you can feel.

---

## How it works

```mermaid
flowchart LR
    subgraph Mouthpiece
        BR[Breath tube]
        BI[Bite bladder]
    end
    subgraph Neck[Neck board]
        BS[MS4525DO<br/>breath, I2C]
        BIS[MP3V5004GP<br/>bite, analog]
    end
    subgraph Keys[Key boards]
        H[22 hall switches<br/>one magnet per key]
        SR[74HC165 chain]
    end
    subgraph Main[Main board]
        MCU[ESP32-S3<br/>1 kHz control loop]
        SYN[Synth voice<br/>48 kHz]
        DAC[PCM5102A DAC<br/>+ TPA6132A2 amp]
        PWR[BQ25185 charger<br/>+ 2 LDOs]
        UI[OLED + 3 buttons]
    end
    BR --> BS
    BI --> BIS
    BS --> MCU
    BIS --> MCU
    H --> SR -->|SPI, every 1 ms| MCU
    MCU --> SYN --> DAC --> HP[Headphones]
    MCU --> USB[USB-MIDI]
    MCU --> BLE[BLE-MIDI]
    MCU --> TRS[TRS MIDI out]
    UI <--> MCU
    BAT[1S Li-ion] <--> PWR --> MCU
```

Every millisecond the firmware:

1. Switches on the key sensor rail for 100 µs and reads all 22 hall switches in one SPI transfer. Strobing them cuts key power from 59 mA to about 6 mA, which is what makes the battery target reachable.
2. Reads the breath sensor and runs it through an 80 Hz low-pass filter. That filter was chosen by simulation (below).
3. Turns the key pattern into a note. A new fingering must hold for 3 ms, so notes the fingers pass through on the way between fingerings never sound.
4. Starts a note at 5 % breath and stops it below 2 %. In between, breath goes out continuously as CC2, CC11, CC7, CC1 or channel aftertouch, chosen in the menu; 14-bit breath is optional.
5. Sends the same messages to the onboard synth, USB, Bluetooth and the TRS jack, so the headphones hear exactly what a DAW hears.

Full detail: [block diagram](docs/block-diagram.md) · [firmware](firmware/README.md).

## The three problems that matter

1. **Onset threshold.** How hard does a player have to blow before a note speaks? Too low and the instrument sputters from stray breath; too high and soft entrances die. The rebuild uses hysteresis: on at 5 % of the breath range, off below 2 %. The range itself is set in the menu (4-12 kPa, default 8). It runs reed-like: an alto sax plays at 1.5-7.8 kPa.
2. **Response curve.** Raw pressure readings don't map naturally to loudness. In the synth, breath sets loudness through a 5 ms smoother. It also opens a low-pass filter on an exponential curve (300 Hz to 6 kHz in the default voice), so blowing harder makes the sound brighter as well as louder, the way a horn does.
3. **Latency.** How much delay can a player feel before a note seems late? The target is 10 ms or less, with about 1 ms of jitter. The budget below comes from the code and datasheets, and the firmware has a test mode to measure it on hardware.

**Method:** I tuned it the way I practice music: play, listen, change one variable, play again.

## Simulating the breath chain

Before locking in a filter I modelled the whole control chain: sensor lag, sampling, the digital filter, send-on-change MIDI CC, transport, and the synth buffer. Five candidate filters went in, each checked against the spec (flat to 50 Hz, 3 ms or less group delay at 5 Hz, 10 ms total latency budget).

| Filter | dB at 50 Hz | Group delay at 5 Hz (ms) | Step 50 % delay incl. sensor (ms) | Vibrato RMS error (% of depth) | Noise gain | USB total (ms) | Pass |
|---|---|---|---|---|---|---|---|
| one-pole 30 Hz (NuEVI default) | -5.8 | 5.16 | 5.00 | 14 | 0.212 | 9.33 | no |
| **one-pole 80 Hz (chosen)** | -1.4 | 1.98 | 2.50 | 7 | 0.334 | 6.83 | yes |
| Butterworth-2 80 Hz | -0.6 | 2.81 | 4.00 | 9 | 0.297 | 8.33 | yes |
| Bessel-2 80 Hz | -1.1 | 2.69 | 3.50 | 9 | 0.302 | 7.83 | yes |
| moving average 8 taps (4 ms) | -0.6 | 1.75 | 3.00 | 7 | 0.354 | 7.33 | yes |

![Scorecard of the five candidate filters](sim/out/scorecard.png)

<details>
<summary>Bode plot and time-domain response</summary>

![Bode plot and group delay of the five candidate filters](sim/out/bode.png)

![Step, tonguing and vibrato response through each filter](sim/out/time.png)

</details>

The NuEVI-style 30 Hz one-pole fails on both counts: 5.8 dB down at 50 Hz, and 9.3 ms of latency leaves almost nothing of the 10 ms budget. The 80 Hz one-pole is the simplest filter that passes, so it's the one in the firmware. Model, caveats and rerun command: [`sim/`](sim/README.md).

## Latency budget

Worked out from the code and the datasheets; measured values come after bring-up.

| Path | Breath onset | Fingering change |
|---|---|---|
| Gesture to MIDI leaving the EWI | 0.5-2.5 ms | 3.1-4.1 ms |
| Gesture to a computer over USB | 0.5-3.5 ms | 3.1-5.1 ms |
| Gesture to headphones (onboard synth) | 3.0-6.0 ms | 5.6-7.6 ms |
| Bluetooth LE MIDI | adds 7.5-22.5 ms | best effort |

The fingering change carries the 3 ms settle time. The audio path carries 2 ms of DMA buffering and the DAC's 0.46 ms interpolation filter. A latency-test build of the firmware plays a fixed pattern by itself and reports its own timing over USB, and [`firmware/tools/latency.py`](firmware/tools/latency.py) turns that into a pass/fail report. Breakdown: [firmware README, Latency](firmware/README.md#latency-spec-r6-r7-v4).

---

## Hardware

Four boards, all generated from Python scripts. The netlists live in one file, and placement, autorouting (Freerouting), DRC and the JLCPCB order files are all scripted. Rev 0.2: ERC 0, DRC 0, schematic parity 0 on every board.

| Board | Size | Layers | Holds | Schematic |
|---|---|---|---|---|
| Main | 32 x 110 mm | 4 | ESP32-S3, charger, regulators, DAC and amp, USB-C, headphone and MIDI jacks, OLED and buttons, 11 test points | [PDF](hardware/ewi-main/ewi-main.pdf) |
| Neck | 26 x 52 mm | 2 | Breath and bite sensors, right under the mouthpiece | [PDF](hardware/ewi-neck/ewi-neck.pdf) |
| Upper keys | 40 x 112 mm | 2 | 12 hall switches (left hand, palm, octave), 2 shift registers | [PDF](hardware/ewi-keys-upper/ewi-keys-upper.pdf) |
| Lower keys | 36 x 100 mm | 2 | 10 hall switches (right hand, pinky table), 2 shift registers | [PDF](hardware/ewi-keys-lower/ewi-keys-lower.pdf) |

**Main board**
![Main board top view](media/ewi-main-top.png)

<details>
<summary>Neck and key boards</summary>

**Neck board**
![Neck board top view](media/ewi-neck-top.png)

**Upper key board** (left hand)
![Upper key board top view](media/ewi-keys-upper-top.png)

**Lower key board** (right hand)
![Lower key board top view](media/ewi-keys-lower-top.png)

</details>

The key boards' sensor positions are approximate until they're measured on a real alto. Everything else (values, footprints, routing decisions, test points, order files and the pre-order review) is in the [hardware README](hardware/README.md) and the [rev 0.2 order review](hardware/jlcpcb/REVIEW-rev0.2.md).

## Firmware

ESP-IDF 6.1 on the ESP32-S3. The board-independent logic (fingering, filtering, voice, synth, menu, display, MIDI packing) lives in one component with 17 unit tests that run in QEMU. The drivers sit beside it.

- **Control loop**, 1 kHz on core 1: keys, breath, bite, note logic, MIDI out.
- **Synth**, 48 kHz on core 0: PolyBLEP saw/square, resonant filter that opens with breath, glide, six presets (Lead, Brass, Reed, Mellow, Bass, Squelch).
- **MIDI**: USB class compliant, BLE-MIDI as "Echelis EWI", TRS at 31,250 baud. Breath as CC2/CC11/CC7/CC1 or aftertouch, optional 14-bit.
- **Menu** on the OLED: sound, breath output, 14-bit, channel, transpose, breath range, vibrato depth, volume. Saved to flash.
- **Battery**: charge state from the charger's status pins, cell voltage and a percent gauge on screen.
- **Bring-up tools**: a diagnostics screen (raw keys, breath, bite, cell voltage; hold UP+DOWN) and the latency-test build.

Details, build and test commands: [firmware README](firmware/README.md).

---

## Design decisions

| Decision | Why |
|---|---|
| Hall switches with a magnet per key, not capacitive touch | Real pivoting keys with travel and springs, like a sax. Detection doesn't depend on skin or humidity |
| Strobed key rail (100 µs every 1 ms) | 22 always-on sensors draw 59 mA, about 7 h of battery. Strobed: about 6 mA |
| MS4525DO digital breath sensor, 1 psi range | Covers 0-7 kPa sax pressure with headroom, 0.5 ms response, no analog front end to tune |
| MP3V5004GP for bite on the ADC | A second MS4525DO would clash with the first at I2C address 0x28 |
| 80 Hz one-pole breath filter | Simplest filter that passed every simulation check |
| 3 ms fingering settle | Stops passing-through notes when fingers move at slightly different times. The largest item in the latency budget, and the first to tune |
| USB-MIDI primary, BLE secondary | USB fits the 10 ms budget. BLE adds 7.5-15 ms per connection interval |
| PCM5102A DAC + TPA6132A2 amp on their own LDO | Low noise, ground-referenced headphone output, no output capacitors |
| Battery voltage divider, not a fuel-gauge chip | The planned MAX17048 had no obtainable datasheet and no JLCPCB stock |
| Placement angles fitted to JLCPCB's footprints, not looked up | Same-package parts need different corrections: the two SOT-23-5 regulators need +270° and +180° |
| Serial console on test pads (rev 0.2) | The USB port is MIDI, so without them the board has no debug log |

## What failed during the rebuild

- **The common breath filter.** The NuEVI's 30 Hz one-pole failed the simulation on both bandwidth and latency, so the design moved to 80 Hz.
- **The fuel gauge.** The MAX17048 couldn't be sourced or documented, so a resistor divider replaced it.
- **An RGB status LED.** A WS2812B needs about 3.5 V and the rail is 3.3 V. It became a plain LED.
- **Placement rotations.** Fixed rotation offsets per footprint gave wrong angles. Fitting each part's pads to the assembler's own footprint found the right ones, and later caught two more wrong angles: the charger and the bite sensor.
- **Silkscreen labels.** A label-spacing bug (KiCad's text box is twice the glyph height) left 12 reference labels off the main board. Fixed: 4 remain, all for parts in tight spots.
- **Routing.** One placement of the audio test pads pushed a headphone-signal via 0.27 mm from the board edge on every autorouter run. Moving the pads fixed it.

<!-- TODO (Shane): add 2-3 things that failed on the original 2024-26 instrument and how you fixed them. -->

## Roadmap

- [x] Requirements spec and research report
- [x] Breath signal-chain simulation
- [x] Block diagram, schematics, PCB layouts (rev 0.2), JLCPCB order files and review
- [x] Firmware: control loop, synth, USB/BLE/TRS MIDI, menu, battery, latency test, diagnostics
- [x] Body in Autodesk Fusion: printed sections with spigot joints, 22 working keys over the hall sensors, mouthpiece, boards and battery mounted ([cad](cad/README.md))
- [x] Breath, bite and drain tubing: mouthpiece barbs to the breath and bite sensors, drain out of the shoulder
- [x] Bite bladder: moulded silicone pillow, snap-in lip and press-fit outlet ([cad](cad/README.md))
- [ ] Cast a test bladder and tune it against the bite sensor
- [ ] Measure key positions on a real alto; move the key board sensors to match
- [x] Board mounting: M2 SMT spacers on every board, screwed from outside the back wall through printed pillars
- [ ] Order boards
- [ ] Bring-up ([checklist](docs/bringup.md)), measured latency, battery rundown

## Repository

```
docs/            SPEC.md (requirements), block-diagram.md, bringup.md (board bring-up checklist)
reports/         research report: commercial EWIs, sensors, MCU, power, mechanics
research_notes/  the source notes behind the report
sim/             breath signal-chain simulation (Python) and its results
hardware/        schematic, PCB and order-file generators; the four KiCad projects; jlcpcb/ order files
firmware/        ESP-IDF firmware, unit tests (QEMU), tools/latency.py
cad/             Fusion body script (ewi_body.py) and board STEP files
media/           board and body renders
```

Where to start: [status](docs/STATUS.md) · [requirements](docs/SPEC.md) · [research report](reports/EWI%20hardware%20requirements%20and%20parts.md) · [block diagram](docs/block-diagram.md) · [hardware](hardware/README.md) · [firmware](firmware/README.md) · [simulation](sim/README.md) · [bring-up](docs/bringup.md)

## Demo

<!-- TODO: link a short video of you playing it -->
