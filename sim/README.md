# Simulation · Breath signal chain

The model behind every number in the [breath chain section](../README.md#simulating-the-breath-chain) of the overview. One Python script, reruns from this folder.

## Run it

```bash
pip install -r requirements.txt
python breath_chain.py      # writes out/*.png and out/results.md
```

## What's here

| Path | What it does |
|---|---|
| `breath_chain.py` | The chain model: sensor lag → sampler → digital filter H(z) → MIDI CC (send on change) → transport → synth buffer |
| `requirements.txt` | numpy, scipy, matplotlib |
| `out/results.md` | The filter comparison table the script writes |
| `out/bode.png` | Magnitude and group delay of each filter, digital vs analog prototype |
| `out/time.png` | Attack step, 16 Hz tonguing and 5 Hz vibrato through each filter |
| `out/psd.png` | Welch PSD of a synthetic phrase through each filter |

Each filter is written as an analog prototype H(s), discretized to H(z) with the bilinear transform, then checked in the frequency domain, the time domain and the noise domain.

## How to read the results

- fs = 2 kHz (the MS4525DO updates every 0.5 ms). Pass criteria from SPEC R5/R6: −3 dB or better at 50 Hz, group delay at 5 Hz of 3 ms or less, and total breath-to-sound latency within 10 ms.
- The sensor lag (tau = 0.45 ms) is an MPXV7002 figure standing in for the MS4525DO, and the USB frame time (1 ms) and synth buffer (64 samples at 48 kHz) are estimates. Treat absolute latency as a trend, not a measurement.
- Noise gain is output noise RMS over white input noise RMS, so lower means a quieter breath CC. The moving average is the fastest filter here but the noisiest; the 30 Hz one-pole is the quietest and the slowest.
- The PSD uses a synthetic phrase. Replace it with a real mouthpiece recording (SPEC V1).
- Growl (audio-rate breath modulation, roughly 130–400 Hz) is not modelled. This is the control path only.
