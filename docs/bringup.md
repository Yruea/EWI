# Board bring-up checklist

For the first assembled main board, neck board and key boards. Work down the list in order and stop at the first failure. Each stage only powers what the stage before has proven. Fill in the Result column as you go. A copy of this file with the results filled in is the bring-up record.

Tools: a DMM, a bench supply with a current limit (or a USB power meter), a USB-C cable, wired headphones, a computer with a MIDI monitor, and a 1S cell with a 10 k NTC.

Net names are from `hardware/gen_schematics.py`. Rev 0.1 boards have no test points: measure on the capacitor pads named in each row. Rev 0.2 adds 1.5 mm test pads TP1-TP11 (silkscreen refs): TP5 VBUS, TP6 SYS, TP7 BAT, TP8 +3V3 and TP9 GND between the regulators and the charger; TP10 A3V3 and TP11 GND by the audio; TP1-TP4 serial and reset (stage 4), a 2 x 2 group right of the ESP32: TP1 U0TXD top left, TP2 U0RXD top right (no room for their labels), TP3 ESP_EN and TP4 GND below them, labelled.

## 1. Before any power

| # | Check | Expect | Result |
|---|---|---|---|
| 1.1 | Look over the boards under a loupe: solder bridges on U2 (BQ25185), U5 (ESP32-S3), U6 (PCM5102A), U7 (TPA6132A2), and J1 USB-C pins | None | |
| 1.2 | U2, U3, U4, U6, U7 pin 1 orientation against the silkscreen (JLCPCB rotation errors show up here) | Correct | |
| 1.3 | Resistance to GND: VBUS (C1), SYS (C2), BAT (C3), +3V3 (C6), A3V3 (C8) | None below 1 kΩ. Capacitors charge, so watch for a reading that settles, not 0 Ω | |
| 1.4 | Resistance +3V3 to A3V3 | Not a short (separate rails) | |
| 1.5 | **Battery connector polarity.** JST-PH cells are wired both ways by different sellers. On the cell's plug: pin 1 = BAT+, pin 2 = NTC, pin 3 = GND (`J2`) | Matches. **If not, re-pin the plug: a reversed cell destroys the charger** | |
| 1.6 | Cell's NTC between pins 2 and 3 at room temperature | About 10 kΩ. Without an NTC the charger reads the battery as too cold and won't charge | |
| 1.7 | OLED module pin order: GND, VCC, SCL, SDA (`J3`). Modules vary | Matches, or swap wires | |

## 2. First power, USB only, no cell, power switch off

Bench supply 5 V, current limit 100 mA, into USB-C (or a USB meter on a laptop port).

| # | Check | Expect | Result |
|---|---|---|---|
| 2.1 | Supply current | A few mA (charger only). Current limit hit: unplug, back to 1.3 | |
| 2.2 | VBUS (C1) | 5.0 V | |
| 2.3 | SYS (C2) | 4.5 V ±2 % (BQ25185 SYS regulation, VBATREG ≤ 4.3 V) | |
| 2.4 | +3V3 (C6), A3V3 (C8) | 0 V: the switch is off, both LDOs disabled | |

## 3. Power switch on

Raise the current limit to 500 mA (the charger's input limit, set by R3 = 18 k).

| # | Check | Expect | Result |
|---|---|---|---|
| 3.1 | +3V3 (C6) | 3.3 V ±2 % | |
| 3.2 | A3V3 (C8) | 3.3 V | |
| 3.3 | Supply current, blank chip | Tens of mA | |
| 3.4 | PWR_EN (R9) | Same as SYS | |
| 3.5 | DAC_XSMT (R19), AMP_EN | 0 V: audio muted until firmware starts | |

## 4. First flash

The ESP32-S3's native USB is the only USB port, and the firmware turns it into a USB-MIDI device. On rev 0.1 there is **no serial log**: the status LED, the OLED and the diagnostics screen are the only signs of life. Rev 0.2 brings the ESP-IDF console out on test pads: a 3.3 V USB-serial adapter on TP1 (U0TXD, the EWI's output), TP2 (U0RXD) and TP4 (GND), 115200 baud, shows the boot log, the breath zero and any crash. TP3 (ESP_EN) to GND resets.

| # | Check | Expect | Result |
|---|---|---|---|
| 4.1 | Hold MENU (it is the BOOT strap, GPIO0), plug in USB, release | A new serial port (USB JTAG/serial) | |
| 4.2 | `idf.py -p COMx flash` in `firmware/` | Flash succeeds | |
| 4.3 | Unplug, plug in again without MENU | LED on for the first 0.5 s, then off | |
| 4.4 | Computer | A USB-MIDI device named "EWI" | |
| 4.5 | OLED | Home screen: USB, CH 1, the note name, the breath bar. Blank: check 1.7, the I2C address (0x3C in `ui.c`) and R13/R14 | |
| 4.6 | To flash again later | Repeat 4.1: the MIDI firmware doesn't expose the serial port. Rev 0.2: or hold MENU, tap TP3 to GND, and flash over the serial adapter | |
| 4.7 | Rev 0.2: serial adapter on TP1/TP2/TP4, reset | Boot log, then "breath zero ... Pa, bite rest ..." | |

## 5. Diagnostics screen

Hold UP + DOWN for 1 s on the home screen. Same again to leave. It shows the raw readings, refreshed 10 times a second. Don't blow or bite while switching on: the breath zero and the bite rest are taken in the first 0.1 s after boot.

| # | Check | Expect | Result |
|---|---|---|---|
| 5.1 | Breath at rest | Within ±20 Pa of 0. Stuck at 0 whatever you do: the MS4525DO isn't answering (J4 cable, I2C 0x28, R15/R16) | |
| 5.2 | Blow softly, then hard | Rises smoothly; a hard blow reaches roughly the "Breath range" setting (default 8 kPa = 8000 Pa) | |
| 5.3 | Bite at rest, then biting | A steady count at rest; changes by hundreds when biting. Record both | |
| 5.4 | Keys: press each of K01-K22 in turn (key map in `hardware/README.md`) | Exactly its box fills: top row K01-K12, bottom row K13-K22. Nothing filled at rest | |
| 5.5 | A key fills the wrong box | Swap in `ewi_keys_from_chain`'s order, or the key board wiring | |
| 5.6 | A key flickers or needs a hard press | Magnet distance or hall sensor height; the key boards' positions are approximate | |
| 5.7 | USB / BLE flags | USB shown while plugged into a computer | |

## 6. Battery and charger

Power off, unplug USB, then connect the cell (only after 1.5 and 1.6).

| # | Check | Expect | Result |
|---|---|---|---|
| 6.1 | Switch on, no USB | Plays on battery: OLED on | |
| 6.2 | BAT (C3) with a DMM vs "Cell" on the diagnostics screen | Within 50 mV. Off by a fixed ratio: the divider (R7/R8, 1 MΩ each) or the ADC calibration | |
| 6.3 | Plug in USB | Diagnostics shows "CHG"; the LED is on steady (`ewi_led_on`) | |
| 6.4 | Charge current: supply current with USB in, switch off | About 300 mA (R4 = 1 k sets ICHG = 300 AΩ / 1 kΩ), less near full | |
| 6.5 | Charged | "CHG" clears, BAT about 4.2 V | |
| 6.6 | "FAULT" shown, LED blinking fast | NTC out of range (1.6) or a charge timer fault. Record STAT1/STAT2 (R5/R6) and check BQ25185 Table 6-2 | |

## 7. Sound

| # | Check | Expect | Result |
|---|---|---|---|
| 7.1 | Headphones in, switch on | No loud pop (XSMT and AMP_EN go high 20 ms after I2S starts) | |
| 7.2 | Blow, finger a scale | Notes follow the keys; volume follows breath | |
| 7.3 | Pitch: tuner on the low note | Correct note (check the transpose setting is 0) | |
| 7.4 | Each of the 6 presets (Sound menu) | Sounds like its name; no crackle. Crackle at one preset only: the synth is missing its 1 ms deadline on that preset | |
| 7.5 | Volume menu at maximum, hard blow | No clipping distortion | |
| 7.6 | Hiss with no note | Inaudible at normal volume | |

## 8. MIDI out

| # | Check | Expect | Result |
|---|---|---|---|
| 8.1 | USB: MIDI monitor on the computer, play | Note on/off and the breath CC (or aftertouch, per the setting) on channel 1 | |
| 8.2 | 14-bit breath on | CC 2 and CC 34 pairs | |
| 8.3 | Bite | Pitch bend moves | |
| 8.4 | TRS MIDI out, type A adapter into a hardware synth | Plays. Silent: the TRS-A pin-out was assumed (RP-054 not read); try a type B adapter and note which works | |
| 8.5 | BLE: pair "Echelis EWI" (macOS Audio MIDI Setup, or a phone app) | Notes arrive; BLE flag on the OLED | |

## 9. Latency and the record

| # | Check | Expect | Result |
|---|---|---|---|
| 9.1 | Latency test (`firmware/README.md`, Latency): flash the latency build, run `tools/latency.py` | All USB and synth paths pass 10 ms. Paste the report here | |
| 9.2 | Flash the normal build again | The EWI no longer plays by itself | |
| 9.3 | Update `docs/SPEC.md` V1-V4 with what was measured; file every fix needed as a hardware issue | Done | |
