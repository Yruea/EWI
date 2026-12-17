# EWI firmware

ESP-IDF v6.1 firmware for the ESP32-S3-MINI-1 on the main board.

## What it does so far

A 1 kHz control task on core 1 does this every tick:

1. Powers the key sensor rail and waits 100 µs. Then it latches all 22 hall switches into the 74HC165 chain, reads it over SPI and powers the rail off.
2. Reads the MS4525DO breath sensor over I2C and filters it with an 80 Hz one-pole low-pass. That filter passed the breath-chain simulation (`sim/out/results.md`).
3. Turns the key mask into a sax fingering. The note map is in `components/ewi_core/ewi_core.c`. It covers low Bb (58) to high F# (90), with the octave key adding 12.
4. Sends note on and off, breath as CC2 (or another CC, or channel aftertouch) and bite as pitch bend (vibrato). Everything goes out over USB-MIDI, the TRS jack (UART1, 31250 baud) and BLE-MIDI, and to the onboard synth.

Note on and off use hysteresis: a note starts at 5 % breath and stops below 2 % (SPEC R8). A new fingering must hold for 3 ms before the note changes. That way, notes the fingers pass through on the way between two fingerings never sound. Note changes are legato: the new note on goes out before the old note off.

Both pressure sensors are zeroed at power-on, so don't blow or bite while it starts.

## Onboard synth

One analog-style voice (`components/ewi_core/ewi_synth.c`) plays the same MIDI messages the EWI sends out, so the headphones match what a DAW hears:

- A saw and square oscillator mix (70 % saw), with PolyBLEP smoothing so high notes don't alias.
- A resonant low-pass filter. Its cutoff opens from 300 Hz with no breath to 6 kHz at full breath, so blowing harder makes the sound louder and brighter, like a real horn.
- Breath sets loudness through a 5 ms smoother, so the 7-bit breath CC never steps audibly.
- Legato notes glide over 15 ms. Bite bends pitch up to 1 semitone each way.

Six presets, picked under **Sound** in the menu:

| Preset | Character | Saw / square | Filter (no breath to full) | Resonance | Glide |
|---|---|---|---|---|---|
| Lead | The default voice | 70 % saw | 300 Hz-6 kHz | 0.30 | 15 ms |
| Brass | Bright, wide sweep | All saw | 200 Hz-4.5 kHz | 0.15 | 10 ms |
| Reed | Clarinet-like odd harmonics | All square | 500 Hz-3.5 kHz | 0.20 | 10 ms |
| Mellow | Dark and soft, flute-like | 20 % saw | 400 Hz-2 kHz | 0 | 20 ms |
| Bass | An octave down | 80 % saw | 150 Hz-2.5 kHz | 0.50 | 30 ms |
| Squelch | The filter sings as breath opens it | All saw | 150 Hz-8 kHz | 0.80 | 40 ms |

A preset changes only the onboard synth; MIDI out is the same for all of them. Bass plays an octave down on the synth only. To shift MIDI too, use Transpose. The presets were tuned by reasoning, not by ear: they need a listen on hardware.

An audio task on core 0 renders 1 ms blocks at 48 kHz into I2S, and three DMA buffers add at most 3 ms on the way to the DAC. The DAC mute and the headphone-amp enable pins stay low until I2S is running, so power-up doesn't pop.

## BLE-MIDI

The EWI advertises as **Echelis EWI** with the standard BLE-MIDI service, so macOS, iOS and Android MIDI apps find it. Windows support for BLE-MIDI is weak (SPEC I2).

- Messages collect into one packet, each with its millisecond timestamp. A notification goes out at most every 7.5 ms, the shortest BLE connection interval, so the breath CC stream can't flood the link.
- On connect, the EWI asks for a 7.5-15 ms connection interval and offers a 247-byte MTU, so one packet holds about 60 messages.
- Incoming BLE MIDI is ignored. No pairing is required yet.

BLE latency is best effort (SPEC R7): up to one connection interval plus the 7.5 ms batching. Measure it on hardware (SPEC V4).

## Diagnostics screen

Hold UP + DOWN for 1 s on the home screen to show the raw readings: a box per key (filled when pressed), breath in Pa after the power-on zero, bite in ADC counts, the cell in mV and the charger state. The same again goes back. For board bring-up (`docs/bringup.md`). The status LED also lights for the first 0.5 s after boot, a sign of life before the OLED is known to work.

## OLED and menu

The home screen shows USB and BLE when a host is connected, the MIDI channel, the battery (with CHG while charging, or FAULT), the note playing in large type, and a breath bar.

| Button | Home screen | Menu |
|---|---|---|
| MENU | Opens the menu | Next setting; after the last one, closes |
| UP / DOWN | Nothing | Changes the setting. Hold to repeat |

The menu closes after 5 s without a press. Changed settings are saved to flash (NVS) when it closes, and loaded at power-on.

| Setting | Range | Default |
|---|---|---|
| Sound | Lead, Brass, Reed, Mellow, Bass, Squelch | Lead |
| Breath out | CC2, CC11, CC7, CC1, or channel aftertouch | CC2 |
| 14-bit breath | Off, On (not for aftertouch) | Off |
| MIDI channel | 1-16 | 1 |
| Transpose | -12 to +12 semitones | 0 |
| Breath range (pressure for full breath) | 4-12 kPa | 8 kPa |
| Vibrato (bite) depth | Off, 1-4 | 2 |
| Synth volume | 0-10 | 8 |

Changing the channel ends the sounding note on the old channel, so it can't hang. The OLED redraws 10 times a second from a low-priority task on core 0. A frame takes about 25 ms on its own I2C bus, so it never delays a breath read.

## Battery and charger

- **Battery level:** the control task reads the cell through the R7/R8 1M/1M divider on GPIO2 (ADC1, eFuse-calibrated) once a second. It averages over 30 s, so synth load steps don't make the gauge jump. Then it maps the voltage along a typical Li-ion rest-voltage curve, 3.3 V = 0 % to 4.2 V = 100 %. Under load it reads a few percent low.
- **Charger state:** comes from the BQ25185 STAT pins (datasheet SLUSF65B, Table 6-2):

| STAT1 | STAT2 | State | Screen | Status LED |
|---|---|---|---|---|
| High | High | Charge done, no USB power, or charging disabled | Percent | Off; 100 ms flash every 2 s below 10 % |
| High | Low | Charging | CHG and percent | On |
| Low | High | Recoverable fault: input overvoltage, battery too hot or cold, thermal shutdown, system short | FAULT | 4 Hz blink |
| Low | Low | Latched fault: ILIM/ISET short, battery overcurrent, safety timer | FAULT | 4 Hz blink |

The pins can't tell "charge done" from "unplugged", so there is no FULL indicator. The 18 kΩ on ILIM sets a 500 mA input limit and 4.2 V charge voltage (Table 6-1). The charger cuts off a flat cell by itself (battery undervoltage protection), so the firmware has no low-battery shutdown.

Breath out set to aftertouch sends channel pressure (2-byte 0xDn messages) instead of a CC. All outputs (USB, TRS, BLE) size each message by its status byte, and the onboard synth follows whichever breath message is chosen.

**14-bit breath** (SPEC R9, opt-in) sends the breath CC as an MSB/LSB pair: the MSB on the chosen CC and the LSB on that CC + 32 (CC2 and CC34, for example). The LSB always follows the MSB, and only the LSB goes out when the MSB hasn't changed. TRS MIDI carries only about 1,000 3-byte messages a second. So 14-bit updates go out only for changes of 4 counts or more, at least 3 ms apart, which is still far above the 100 Hz breath bandwidth. Rest and full breath always go out at once. The onboard synth reads the MSB only.

## Latency (SPEC R6, R7, V4)

### Budget from the code and datasheets

Worked out, not measured yet. Ranges run from best case to worst case.

| Stage | Breath onset | Fingering change | Source |
|---|---|---|---|
| Wait for the next 1 ms control tick | 0-1 ms | 0-1 ms | `main.c` loop |
| MS4525DO response / hall switch power-up | 0.5 ms | 0.1 ms (inside the tick) | SPEC sensor table |
| Breath filter (80 Hz one-pole) to cross the 5 % note-on threshold | 0-1 ms | none | `ewi_lowpass`, test `test_latency_tools` |
| Fingering settle | none | 3 ms | `ewi_voice.settle_ticks` |
| **To MIDI out** | **0.5-2.5 ms** | **3.1-4.1 ms** | |
| USB full-speed frame | 0-1 ms | 0-1 ms | USB 1 ms frames |
| **Gesture to computer, USB-MIDI** | **0.5-3.5 ms** | **3.1-5.1 ms** | 10 ms limit: pass |
| Synth picks the note up at its next 1 ms block | 0-1 ms | 0-1 ms | `audio.c` |
| I2S DMA queue (2 full buffers ahead) | 2 ms | 2 ms | `audio.c` |
| PCM5102A interpolation filter, 22/fs | 0.46 ms | 0.46 ms | Datasheet SLAS859C, Table 4 |
| **Gesture to headphones, onboard synth** | **3.0-6.0 ms** | **5.6-7.6 ms** | 10 ms limit: pass |
| BLE batching gate + connection interval | 0-7.5 ms + 7.5-15 ms | same | `ble.c`; R7 best effort |

The key's mechanical travel is not counted. The fingering settle is the largest single item, and the first to shorten if measurement shows the margin is thin. Setting the PCM5102A's FLT pin high would switch to its low-latency filter, saving 0.4 ms, but that is a board change.

### Measuring it (computer only)

1. Build and flash the latency-test firmware. It plays a fixed 300 ms pattern by itself (breath onset, then a fingering change), so **never ship it**:

   ```powershell
   idf.py -B build-latency -D SDKCONFIG=build-latency/sdkconfig -D "SDKCONFIG_DEFAULTS=sdkconfig.defaults;sdkconfig.latency" build flash
   ```

2. Plug the EWI into the computer over USB, then run:

   ```powershell
   pip install mido python-rtmidi
   python tools/latency.py --port EWI --out latency-usb.md
   ```

   For 30 s, it collects the EWI's own timing reports (SysEx) and the note arrival times. Then it times 200 pings that the EWI echoes. It prints the onset and fingering-change latency for the synth and USB paths against the 10 ms limit, plus the arrival jitter against the 1 ms target. It exits non-zero on a fail.

3. Where the OS lists the EWI's Bluetooth MIDI as a port (macOS: Audio MIDI Setup, Bluetooth), run it again with `--port "Echelis EWI" --ble`. Windows does not expose BLE-MIDI to this script.

What the test mode measures inside the EWI: the time from the start of the tick that sampled the sensors to the MIDI send, and to the audio block holding the new note leaving for the DAC. The 2 ms DMA wait is calculated, not measured. What it can't see: the key's travel, the sensor's own response, and the DAC and amp. Those are added from the budget above.

`python tools/latency.py --selftest` checks the script's decoding and its jitter fit without an EWI.

## Layout

| Path | What |
|---|---|
| `components/ewi_core/` | Board-independent logic: chain decoding, fingering, breath filter, note on/off, bite bend, synth, menu and screens. No ESP-IDF calls |
| `main/pins.h` | GPIOs, from the main board schematic |
| `main/sensors.c` | Key chain (SPI2), breath (I2C0), bite and battery (ADC1), charger STAT pins |
| `main/midi.c` | USB-MIDI (TinyUSB) and TRS MIDI out |
| `main/audio.c` | Synth to the PCM5102A over I2S |
| `main/ble.c` | BLE-MIDI peripheral (NimBLE) |
| `main/ui.c` | OLED, buttons, status LED, settings in NVS |
| `main/latency.c` | Latency test mode, built only with `CONFIG_EWI_LATENCY_TEST` (`sdkconfig.latency`) |
| `tools/latency.py` | Reads the latency test on a computer |
| `main/main.c` | Startup and the control loop |
| `test/` | Unity tests for `ewi_core` |

## Build

Install ESP-IDF v6.1.1 (`install.ps1 esp32s3`). Then, in an ESP-IDF PowerShell:

```powershell
cd firmware
idf.py build
idf.py -p COM5 flash monitor
```

## Tests

The `ewi_core` tests run on an emulated ESP32-S3 (QEMU), so they need no board:

```powershell
idf_tools.py install qemu-xtensa
cd firmware/test
idf.py qemu
```

The last line printed is `EWI TESTS PASSED` or `EWI TESTS FAILED`.
