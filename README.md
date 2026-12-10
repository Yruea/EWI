# Electronic Wind Instrument (EWI)

A breath-controlled MIDI instrument that plays like a saxophone but makes its sound electronically. An ESP32 reads a breath-pressure sensor and the fingering keys, and firmware turns them into MIDI notes and continuous volume data that any synthesizer can play. Everything sits on a custom PCB I laid out myself.

<!-- TODO: hero photo of the instrument -->
<!-- ![The EWI](media/ewi.jpg) -->

**Status:** working instrument · demonstrated at Austin Straight Music · offered through [Echelis Audio](https://echelisaudio.com)

---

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

## What failed along the way

<!-- TODO: this is the most convincing section. List 2–4 real things that didn't work at first
     (noisy sensor readings? a PCB revision? stuck notes?) and how you fixed each. -->

## Repository layout

```
firmware/   ESP32 source code
hardware/   schematic and PCB files (or PDF exports)
media/      photos, demo video links
docs/       notes, measurements, diagrams
```

## Demo

<!-- TODO: link a short video of you playing it -->
