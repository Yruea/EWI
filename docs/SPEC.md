# EWI requirements spec (draft 0.1)

Status: draft, 2026-12-15. Sources and reasoning: [`reports/EWI hardware requirements and parts.md`](../reports/EWI%20hardware%20requirements%20and%20parts.md).

Legend: **D** = decided by Shane. **T** = target from research, change if measurement says so. **TBD** = open question. **[A]** = assumption, not sourced.

## 1. Product

| ID | Requirement | Status |
|---|---|---|
| P1 | Saxophone-shaped body (curved neck and bell, YDS-150 / AE-30 class), played with sax fingering | D |
| P2 | Makes its own sound: onboard synth with headphone output | D |
| P3 | Also works as a MIDI controller for any synth or DAW | D |
| P4 | Expression: breath plus bite sensor. No pitch-bend plates, octave rollers or IMU | D |

## 2. Performance targets

| ID | Requirement | Value | Status |
|---|---|---|---|
| R1 | Breath pressure range resolved | 0 to 7-10 kPa (alto sax plays 1.5-7.8 kPa); reed-like mouthpiece resistance | D (reed-like), range confirmed by test rig |
| R2 | Breath resolution | Distinct steps of 0.3 kPa or finer, at least 10 usable bits | T |
| R3 | Breath control bandwidth | 50-100 Hz flat | T |
| R4 | Growl | Not passed through. No 1 kHz path needed | D |
| R5 | Breath sample rate | 2-10 kSPS, decimated in firmware | T |
| R6 | Gesture-to-sound latency, onboard synth and USB-MIDI | 10 ms or less, jitter about 1 ms | T |
| R7 | Latency, BLE-MIDI | Best effort. Document measured value | T |
| R8 | Note on/off hysteresis | 2-5 % of breath range | T |
| R9 | Breath CC | CC2 default; CC11, CC7, CC1, aftertouch selectable; 14-bit opt-in | T |
| R10 | CC emission | Send on change, interval 2 ms or less | T |
| R11 | Battery life | 8-10 h on a 2,000 mAh 1S cell (6 h hard minimum) | D |
| R12 | Play while charging | Yes (power-path charger) | T |

## 3. Interfaces

| ID | Interface | Status |
|---|---|---|
| I1 | USB-C: class-compliant USB-MIDI (primary) and charging | D |
| I2 | Bluetooth LE MIDI (convenience; Windows support is weak as of Apr 2026) | D |
| I3 | 3.5 mm TRS MIDI out, type A (MIDI Association wiring); DIN via adapter cable | D |
| I6 | Bite sensor default mapping: vibrato | D |
| I4 | 3.5 mm headphone out | D |
| I5 | Some user feedback for settings (OLED, LEDs, or app-only) | **TBD** [A] |

## 4. Candidate parts

| Subsystem | Primary | Fallback | Status |
|---|---|---|---|
| MCU | ESP32-S3-MINI-1 (or WROOM-1 N16R8 if synth needs PSRAM) | none found with USB+BLE+touch | T |
| Breath sensor | TE MS4525DO, 001 (1 psi), 3.3 V, I2C, 0.5 ms (reed-like feel needs about 8 kPa) | Honeywell ABP2 | T |
| Bite sensor | Sealed silicone bladder plus second pressure sensor (MP3V5004GP on ADC avoids the MS4525DO 0x28 address clash) | none | T, build unknown, prototype |
| Keys (22, sax layout) | Mechanical keys, magnet in each key, hall sensor on the PCB under it. Continuous-sampling digital hall switch per key [A: duty-cycled low-power parts such as DRV5032 sample too slowly; verify rates]. 22 inputs read through 74HC165 shift registers over SPI or direct GPIO, full scan well under 1 ms | Linear hall (DRV5055 class) via analog mux, if key travel position is wanted | D (mechanical hall), part TBD |
| Audio | PCM5102A I2S DAC + TPA6132A2-class headphone amp | | T, specs unverified |
| Charger | TI BQ25185 (power-path, 1 A) | MCP73871 | T |
| 3.3 V rail | Low-noise LDO, about 500 mA | | T |
| Fuel gauge | MAX17048 | | T [A] |
| Battery | 1S Li-ion, 2,000 mAh | | D |

## 5. Mechanical (Fusion)

| ID | Requirement | Value | Status |
|---|---|---|---|
| M1 | Overall length | 630-700 mm | T |
| M2 | Width across crook and bell | 103-133 mm | T |
| M3 | Mass with battery | under about 1.1 kg | T |
| M4 | Key layout | 22 keys, alto-sax positions | Positions **must be measured** on a real alto |
| M5 | Body sections | 2-3 parts, each under about 250 mm (MJF tolerance) | T |
| M6 | Process | MJF PA12 body, SLA mouthpiece, FDM for fit checks | T |
| M7 | Mouthpiece | Dead-end sensor tube, separate drain tube with restrictor, washable, no electronics inside | T, sizes by prototype |
| M8 | Touch pads (if capacitive) | Diameter = overlay thickness + 8 mm | T |
| M9 | Ports | USB-C, MIDI, headphone at bottom cap; battery low in bell | [A] |
| M10 | Strap ring, thumb rest, balance point | | Must measure |
| M11 | Keywork | Pivoting keys with return springs and a magnet per key; sensor-to-magnet gap set by key travel. Hall sensors must sit under every key, so the PCB follows the body (likely 2-3 boards joined by cable or flex) | D (mechanical), geometry TBD |
| M12 | Key power budget | 22 always-on hall sensors may draw tens of mA [A: about 2-3 mA each for continuous parts; verify] and count against R11 | T, check in part selection |

## 6. Verification

| ID | Check | Method |
|---|---|---|
| V1 | R1-R5 | Mouthpiece test rig: log breath and bite at 2-5 kSPS, Welch PSD (Hann, 1 s segments) |
| V2 | R3, R6 filter part | Python model: Laplace cascade, discretized to z (scipy, python-control); step, 16 Hz tonguing, 5 Hz vibrato, growl chirp |
| V3 | Analog front end (if any) | ngspice in KiCad, Monte Carlo |
| V4 | R6, R7 | Measure end-to-end latency on hardware and publish it |
| V5 | R11 | Battery rundown test |

## 7. Open questions

1. ~~**Keys:** mechanical (hall/switch) or capacitive?~~ Decided 2026-12-15: mechanical keys with hall sensors.
2. ~~Growl~~ Decided: not passed.
3. ~~Mouthpiece feel~~ Decided: reed-like resistance.
4. ~~Bite default~~ Decided: vibrato.
5. ~~MIDI connector~~ Decided: 3.5 mm TRS type A.
6. ~~Battery~~ Decided: 8-10 h, 2,000 mAh.
