# Simulation · Breath signal chain

The model behind every number in the [breath chain section](../README.md#simulating-the-breath-chain) of the overview. One Python script, reruns from this folder.

## The model

The chain, sensor to synth:

$$
p(t)\;\to\;\underbrace{H_s(s)=\tfrac{1}{1+s\tau}}_{\text{sensor, }\tau=0.45\,\text{ms}}\;\to\;\underbrace{\text{ZOH at }f_s=2\,\text{kHz}}_{+\,1\,\text{sample delay}}\;\to\;\underbrace{H(z)}_{\text{breath filter}}\;\to\;\underbrace{\text{CC on change}}_{\le 2\,\text{ms}}\;\to\;\underbrace{\text{USB frame}}_{1\,\text{ms}}\;\to\;\underbrace{\text{synth buffer}}_{64/48\,\text{kHz}}
$$

Each candidate starts as an analog prototype $H(s)$, discretized with the bilinear transform; the moving average is defined directly in $z$:

$$
H_{\text{1p}}(s)=\frac{\omega_c}{s+\omega_c},\qquad
H_{\text{But2}}(s)=\frac{\omega_c^2}{s^2+\sqrt{2}\,\omega_c s+\omega_c^2},\qquad
H_{\text{Bes2}}(s)=\text{2nd-order Bessel, magnitude-normalized at }\omega_c
$$

$$
H_{\text{MA}}(z)=\frac{1}{N}\sum_{k=0}^{N-1}z^{-k},\qquad N=8\;(NT=4\,\text{ms})
$$

Pass criteria and the reported metrics, with $H_d(e^{j\omega})$ the digital filter and $\omega=2\pi f/f_s$:

$$
|H_d|_{50\,\text{Hz}}\ \ge\ -3\,\text{dB},\qquad
\tau_g(5\,\text{Hz})=-\tfrac{d}{d\omega}\angle H_d\big|_{f=5\,\text{Hz}}\ \le\ 3\,\text{ms},\qquad
t_{\text{total}}=t_{\text{step},50\%}+t_{\text{CC}}+t_{\text{USB}}+t_{\text{synth}}\ \le\ 10\,\text{ms}
$$

$$
G_{\text{noise}}=\frac{\operatorname{RMS}(h*n)}{\operatorname{RMS}(n)},\ n\ \text{white};\qquad
\varepsilon_{\text{vib}}=\frac{\operatorname{RMS}\big(y_{\text{filt}}-y_{\text{ideal}}\big)}{\text{vibrato depth}}\times 100\%
$$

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
| `scorecard.py` | Renders `out/scorecard.png`, the three-panel summary, from `out/results.md` |
| `out/scorecard.png` | The summary image shown on the overview |

Each filter is written as an analog prototype H(s), discretized to H(z) with the bilinear transform, then checked in the frequency domain, the time domain and the noise domain.

## How to read the results

- fs = 2 kHz (the MS4525DO updates every 0.5 ms). Pass criteria from SPEC R5/R6: −3 dB or better at 50 Hz, group delay at 5 Hz of 3 ms or less, and total breath-to-sound latency within 10 ms.
- The sensor lag (tau = 0.45 ms) is an MPXV7002 figure standing in for the MS4525DO, and the USB frame time (1 ms) and synth buffer (64 samples at 48 kHz) are estimates. Treat absolute latency as a trend, not a measurement.
- Noise gain is output noise RMS over white input noise RMS, so lower means a quieter breath CC. The moving average is the fastest filter here but the noisiest; the 30 Hz one-pole is the quietest and the slowest.
- The PSD uses a synthetic phrase. Replace it with a real mouthpiece recording (SPEC V1).
- Growl (audio-rate breath modulation, roughly 130–400 Hz) is not modelled. This is the control path only.
