# Electronic Wind Instrument (EWI)

A breath-controlled MIDI instrument that plays like a saxophone but makes its sound electronically. An ESP32 reads a breath-pressure sensor and the fingering keys, and firmware turns them into MIDI notes and continuous volume data that any synthesizer can play. Everything sits on a custom PCB I laid out myself.

<!-- TODO: hero photo of the instrument -->
<!-- ![The EWI](media/ewi.jpg) -->

**Status:** working instrument · demonstrated at Austin Straight Music · offered through Echelis Audio

---

## Project history

- **September 2024** · started the first version as a 10th grader: early breath-pressure tests and firmware, no documentation yet.
- **2024–2026** · tuned it by ear the way I practice music: play, listen, change one variable, play again. The version that came out of that is what I later demoed at Austin Straight Music.
- **December 2026** · began documenting the rebuild here: the requirements spec, the breath-chain simulation, and the current design work. The commit history measures the documentation, not the project.

## Why I built it

I play alto saxophone. Most electronic wind instruments feel like switches: a note is on or off. I wanted one that responds to air the way a saxophone does: more breath, louder; less breath, softer; no delay you can feel.

## How it works

```mermaid
flowchart LR
    B[Breath-pressure sensor] -->|analog| ADC[ESP32 ADC]
    K[Fingering keys] -->|digital inputs| IO[ESP32 GPIO]
    ADC --> FW[Firmware]
    IO --> FW
    FW -->|Note On / Note Off| MIDI[MIDI out]
    FW -->|continuous volume data| MIDI
    MIDI --> SYN[Any synthesizer]
```

| Part | Role |
|---|---|
| ESP32 microcontroller | Reads the sensor and keys, runs the firmware |
| Breath-pressure sensor | Measures how hard the player is blowing <!-- TODO: part number --> |
| Fingering keys | Select the note, saxophone-style <!-- TODO: key count and type (touch / tactile) --> |
| Custom PCB | Ties it all together <!-- TODO: PCB tool used and layer count --> |
| MIDI output | Lets any synth or DAW play the sound <!-- TODO: USB-MIDI, BLE-MIDI or 5-pin DIN --> |

## The three problems that mattered

1. **Onset threshold.** How hard does a player have to blow before a note speaks? Too low and the instrument sputters from stray breath; too high and soft entrances die.
2. **Response curve.** Raw pressure readings don't map naturally to loudness. A straight-line mapping can make swells feel mechanical, so the curve has to be shaped until a crescendo feels like one. <!-- TODO: describe the curve you settled on (exponential? lookup table?) -->
3. **Latency.** How much delay can a player feel before a note seems late? <!-- TODO: what you measured or estimated, and what you changed to reduce it -->

**Method:** I tuned it the way I practice music: play, listen, change one variable, play again.

## Simulating the breath chain

Before locking in a filter I modelled the whole control chain: sensor lag, sampling, the digital filter, send-on-change MIDI CC, transport, and the synth buffer. Five candidate filters went in, each checked against the spec (flat to 50 Hz, 3 ms or less group delay at 5 Hz, 10 ms total latency budget).

| Filter | dB at 50 Hz | Group delay at 5 Hz (ms) | Step 50 % delay incl. sensor (ms) | Vibrato RMS error (% of depth) | Noise gain | USB total (ms) | Pass |
|---|---|---|---|---|---|---|---|
| one-pole 30 Hz (NuEVI default) | -5.8 | 5.16 | 5.00 | 14 | 0.212 | 9.33 | no |
| one-pole 80 Hz | -1.4 | 1.98 | 2.50 | 7 | 0.334 | 6.83 | yes |
| Butterworth-2 80 Hz | -0.6 | 2.81 | 4.00 | 9 | 0.297 | 8.33 | yes |
| Bessel-2 80 Hz | -1.1 | 2.69 | 3.50 | 9 | 0.302 | 7.83 | yes |
| moving average 8 taps (4 ms) | -0.6 | 1.75 | 3.00 | 7 | 0.354 | 7.33 | yes |

![Scorecard of the five candidate filters](sim/out/scorecard.png)

![Bode plot and group delay of the five candidate filters](sim/out/bode.png)

![Step, tonguing and vibrato response through each filter](sim/out/time.png)

The NuEVI-style 30 Hz one-pole fails on both counts: 5.8 dB down at 50 Hz, and 9.3 ms of latency leaves almost nothing of the 10 ms budget. The 8-tap moving average is the fastest and tracks vibrato best, at the cost of the noisiest breath CC. BLE-MIDI adds 7.5-15 ms and falls outside the budget even in the best case, so the transport is USB.

The model, its caveats and the rerun command live in [`sim/`](sim/README.md).

## What failed along the way

<!-- TODO: this is the most convincing section. List 2–4 real things that didn't work at first
     (noisy sensor readings? a PCB revision? stuck notes?) and how you fixed each. -->

## Repository layout

```
firmware/   ESP32 source code
hardware/   schematic and PCB files (or PDF exports)
media/      photos, demo video links
docs/       notes, measurements, diagrams, bring-up checklist (bringup.md)
sim/        breath signal chain simulation
```

## Demo

<!-- TODO: link a short video of you playing it -->
