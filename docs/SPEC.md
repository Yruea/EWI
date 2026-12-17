# EWI requirements spec (draft 0.1)

Status: draft, 2026-12-15. Sources and reasoning: [`reports/EWI hardware requirements and parts.md`](../reports/EWI%20hardware%20requirements%20and%20parts.md). Block diagram: [`block-diagram.md`](block-diagram.md).

Legend: **D** = decided by Shane. **T** = target from research, change if measurement says so. **TBD** = open question. **[A]** = assumption, not sourced.

## 1. Product

| ID | Requirement | Status |
|---|---|---|
| P1 | Straight body like a Roland Aerophone (YDS-150 / AE-30 class), with an alto-style mouthpiece on a crook bent 18° toward the player and a brass bell at the foot; played with sax fingering | D (2026-12-17; was "saxophone-shaped body, curved neck and bell") |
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
| I5 | Settings panel: 0.96 in 128 x 64 SSD1306 OLED on its own I2C bus, 3 buttons (menu, up, down), 1 status LED (plain LED: a WS2812B needs about 3.5 V). OLED blanks after a timeout while playing | D (2026-12-16) |

## 4. Candidate parts

| Subsystem | Primary | Fallback | Status |
|---|---|---|---|
| MCU | ESP32-S3-MINI-1 (or WROOM-1 N16R8 if synth needs PSRAM) | none found with USB+BLE+touch | T |
| Breath sensor | TE MS4525DO, 001 (1 psi), 3.3 V, I2C, 0.5 ms (reed-like feel needs about 8 kPa) | Honeywell ABP2 | T |
| Bite sensor | Sealed silicone bladder plus second pressure sensor (MP3V5004GP on ADC avoids the MS4525DO 0x28 address clash) | none | T, build unknown, prototype |
| Keys (22, sax layout) | **TI DRV5033FAQDBZR** (LCSC C2869057), one per key, magnet in the key above it. Omnipolar, open-drain, SOT-23, 2.5-38 V, BOP ±3.5 mT typ (±1.8 to ±6.8 mT), BRP ±2 mT typ, 2.7 mA, continuous (30 kHz bandwidth). All 22 sensors and their pull-ups sit on one P-FET-switched rail that the MCU strobes every 1 ms: power on, wait 100 µs (FA power-on time 35-70 µs, from the DRV5033-Q1 sheet; verify against the base datasheet), latch all 22 outputs into 74HC165 shift registers, read over SPI, power off. Every key is sampled at the same instant, so there is no skew between keys | DRV5033AJQDBZR (LCSC C85151, ±6.9 mT, low stock); TMAG5328 A1Z (1.8 mA continuous, SOT-23-6, adjustable threshold) | D (part), magnet and gap TBD |
| Audio | PCM5102A I2S DAC + TPA6132A2-class headphone amp | | T, specs unverified |
| Charger | TI BQ25185 (power-path, 1 A) | MCP73871 | T |
| 3.3 V rail | Low-noise LDO, about 500 mA | | T |
| Battery level | 1 MΩ / 1 MΩ divider to an ADC1 pin (MAX17048 dropped: no datasheet retrieved, not stocked at JLCPCB) | | D |
| Battery | 1S Li-ion, 2,000 mAh | | D |

## 5. Mechanical (Fusion)

| ID | Requirement | Value | Status |
|---|---|---|---|
| M1 | Overall length | 630-700 mm | T |
| M2 | Width | Straight body (Aerophone-like), so no crook-to-bell span: body 56-66 mm, 84 mm across the side wings where the hands wrap round, bell mouth 90 mm (the widest point). Model: 90 x 90 mm overall | D (2026-12-17; was 103-133 mm across crook and bell, written for a curved sax body) |
| M3 | Mass with battery | under about 1.1 kg | T |
| M4 | Key layout | 22 keys, alto-sax positions | Positions **must be measured** on a real alto |
| M5 | Body sections | 2-3 parts, each under about 250 mm (MJF tolerance) | T |
| M6 | Process | MJF PA12 body, SLA mouthpiece, FDM for fit checks | T |
| M7 | Mouthpiece | Dead-end sensor tube, separate drain tube with restrictor, washable, no electronics inside | T, sizes by prototype |
| M8 | Touch pads (if capacitive) | Diameter = overlay thickness + 8 mm | T |
| M9 | Ports | USB-C, MIDI, headphone at bottom cap; battery low in bell | [A] |
| M10 | Strap ring, thumb rest, balance point | | Must measure |
| M11 | Keywork | Pivoting keys with return springs and a magnet per key; sensor-to-magnet gap set by key travel. Hall sensors must sit under every key, so the PCB follows the body (likely 2-3 boards joined by cable or flex) | D (mechanical), geometry TBD |
| M12 | Key power budget | Always on, 22 × 2.7 mA = 59 mA, about 7 h, which misses R11. Strobed at 10 % duty (100 µs per 1 ms): about 6 mA average | D (strobed) |
| M13 | Key magnets | One small NdFeB magnet per key. Size and closed/open gap chosen so the field at the sensor is well above 6.8 mT pressed and well below 0.5 mT released (worst-case BOP/BRP). Measure with the first key prototype | TBD |

## 6. Verification

| ID | Check | Method |
|---|---|---|
| V1 | R1-R5 | Mouthpiece test rig: log breath and bite at 2-5 kSPS, Welch PSD (Hann, 1 s segments) |
| V2 | R3, R6 filter part | `sim/breath_chain.py`: Laplace prototypes discretized to z (scipy), Bode and group delay, step, 16 Hz tonguing, 5 Hz vibrato, Welch PSD. First run (`sim/out/results.md`): NuEVI's 30 Hz one-pole fails (-5.8 dB at 50 Hz, 5.2 ms delay). One-pole 80 Hz, Bessel-2 80 Hz, Butterworth-2 80 Hz and an 8-tap moving average pass, 6.8-8.3 ms total over USB. Butterworth overshoots on attacks. Final pick waits on real sensor noise (V1) |
| V3 | Analog front end (if any) | ngspice in KiCad, Monte Carlo |
| V4 | R6, R7 | Measure end-to-end latency on hardware and publish it. Tooling ready, computer only: latency-test firmware (`CONFIG_EWI_LATENCY_TEST`) and `firmware/tools/latency.py`. Budget from the code and datasheets: 3.0-6.0 ms breath onset and 5.6-7.6 ms fingering change to headphones, 0.5-3.5 ms and 3.1-5.1 ms to a USB host (`firmware/README.md`, Latency). Measured values wait for an assembled board |
| V5 | R11 | Battery rundown test |
| V6 | All | Board bring-up: `docs/bringup.md`, power-up to latency in 9 stages, with a diagnostics screen in the firmware (UP + DOWN 1 s) for raw key, breath, bite and cell readings |

## 7. Open questions

1. ~~**Keys:** mechanical (hall/switch) or capacitive?~~ Decided 2026-12-15: mechanical keys with hall sensors.
2. ~~Growl~~ Decided: not passed.
3. ~~Mouthpiece feel~~ Decided: reed-like resistance.
4. ~~Bite default~~ Decided: vibrato.
5. ~~MIDI connector~~ Decided: 3.5 mm TRS type A.
6. ~~Battery~~ Decided: 8-10 h, 2,000 mAh.
