# EWI firmware

ESP-IDF v6.1 firmware for the ESP32-S3-MINI-1 on the main board.

## What it does so far

A 1 kHz control task on core 1 does this every tick:

1. Powers the key sensor rail and waits 100 µs. Then it latches all 22 hall switches into the 74HC165 chain, reads it over SPI and powers the rail off.
2. Reads the MS4525DO breath sensor over I2C and filters it with an 80 Hz one-pole low-pass. That filter passed the breath-chain simulation (`sim/out/results.md`).
3. Turns the key mask into a sax fingering. The note map is in `components/ewi_core/ewi_core.c`. It covers low Bb (58) to high F# (90), with the octave key adding 12.
4. Sends note on and off, breath as CC2 and bite as pitch bend (vibrato). Everything goes out over USB-MIDI and the TRS jack (UART1, 31250 baud).

Note on and off use hysteresis: a note starts at 5 % breath and stops below 2 % (SPEC R8). A new fingering must hold for 3 ms before the note changes. That way, notes the fingers pass through on the way between two fingerings never sound. Note changes are legato: the new note on goes out before the old note off.

Both pressure sensors are zeroed at power-on, so don't blow or bite while it starts.

Not done yet: the onboard synth (I2S to the PCM5102A), BLE-MIDI, the OLED menu, settings storage, and battery and charger status.

## Layout

| Path | What |
|---|---|
| `components/ewi_core/` | Board-independent logic: chain decoding, fingering, breath filter, note on/off, bite bend. No ESP-IDF calls |
| `main/pins.h` | GPIOs, from the main board schematic |
| `main/sensors.c` | Key chain (SPI2), breath (I2C0), bite (ADC1) |
| `main/midi.c` | USB-MIDI (TinyUSB) and TRS MIDI out |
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
