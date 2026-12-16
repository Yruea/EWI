# Breath-Signal Processing Chain and Frequency-Domain Simulation

Scope: breath-pressure control signal of an EWI, from sensor to synth. Numbers marked **[UNSOURCED]** are standard engineering derivations or my own estimates and have no citation. Numbers marked **[DERIVED]** are arithmetic from cited figures.

## 1. Spectral content of breath control signals (attacks, tonguing, vibrato, growl)

### Takeaway
Breath "control" gestures (swells, vibrato, tonguing) live below about 20 Hz. Vibrato is about 4–7 Hz. Fast double tonguing reaches 11–16 notes/s. Attack edges have 10–90 % times of tens of ms. Growl is an audio-rate breath modulation (about 130–400 Hz in one measurement), so a sensor chain that must pass growl needs roughly 500 Hz to 1 kHz of bandwidth, not 20–50 Hz.

### Cited Findings
- Vibrato in musical contexts is typically about 4–7 Hz, with 5.5–6 Hz most common; vibrato detection windows in performance studies use 2–10 Hz. — [SAGE Encyclopedia, "Vibrato"](https://sk.sagepub.com/ency/edvol/embed/music-in-the-social-and-behavioral-sciences/chpt/vibrato); [Rhythmic aspects of vibrato, MCG 2023](https://mcg.uva.nl/mcg-2023/papers/dhat-2/dhat-2.html)
- Flute vibrato measured at about 5 Hz, associated with about 10 % variation in blowing pressure (vibrato is a breath-pressure modulation on flute). — [Acoustical correlates of flute performance technique (ANU)](https://openresearch-repository.anu.edu.au/bitstream/1885/125582/1/Acoustical%20correlates%20of%20flute%20performance%20technique.pdf)
- Wind players' "vibrato" includes regular changes of mouth pressure (loudness), not just pitch. — [UNSW ISMRA2016-85](https://www.phys.unsw.edu.au/jw/reprints/ISMRA2016-85.pdf)
- Tonguing rates (121 brass players, Bertsch ISPS 2013): typical double tonguing 11–13 notes/s; fastest player about 16 notes/s (238 bpm sixteenths); 30 s double-tonguing averages 250 notes (female) and 287 notes (male), max 415 notes in 30 s. — [Bertsch 2013, ISPS](https://matthias-bertsch.at/Downloads/MB-PDF/2013e_ISPS2013-Bertsch-Tonguing.pdf)
- Clarinet tongue-release transients: time for barrel pressure to reach 200 Pa after tongue release was 77, 41 and 32 ms in three cases; reed channel opens in about 7 ms; fundamental grows at 475 ± 20 dB/s. Example steady blowing pressure 2.34 kPa. — [UNSW, Clarinet and saxophone articulations](https://newt.phys.unsw.edu.au/jw/articulations.html)
- Accented clarinet notes: players raise mouth pressure at tongue release, giving a faster transient rise (1080 dB/s vs 560 dB/s for normal notes). Li et al., JASA 139, 825–838 (2016). — [UNSW articulation reprints (search summary)](https://newt.phys.unsw.edu.au/jw/reprints/Articulation.pdf)
- Growl measured with an in-mouth pressure sensor swept from about 130 Hz to about 400 Hz over 8 s; the same source states players can make a slow 4–6 Hz modulation of breath pressure. — [McGill NIME05 paper (Scavone group)](https://caml.music.mcgill.ca/~gary/papers/nime05.pdf) (NOTE: figures taken from search-result text; the PDF itself could not be parsed, so verify page/figure before quoting.)

### Inferences
- Control bandwidth (no growl): tonguing at 16 notes/s is an on/off train at 16 Hz fundamental; to preserve edge shape to a few ms you want 3rd–5th harmonics, so a **-3 dB control bandwidth of about 50–100 Hz** is a reasonable requirement. **[DERIVED from Bertsch + UNSW]**
- A 10–90 % rise of about 7–30 ms corresponds to bandwidth BW ≈ 0.35 / t_r = 12–50 Hz (first-order relation). So attacks are covered by a 50 Hz chain. **[DERIVED; 0.35/t_r is the standard first-order rise-time rule, UNSOURCED here]**
- Growl as a breath feature (if the EWI should detect or pass it) needs at least 400 Hz passband, so about 1 kHz bandwidth and a sample rate of at least 2–4 kHz. **[DERIVED]**
- Suggested requirement split: "control path" 0–50 Hz to MIDI CC; optional "audio-rate breath path" 0–1 kHz for growl/flutter detection or direct CV/audio modulation. **[UNSOURCED recommendation]**

### Gaps
- No measured flutter-tongue rate found (commonly quoted as about 20–30 Hz in pedagogy, **[UNSOURCED]**).
- No saxophone-specific vibrato Hz figure retrieved; HAL paper "Vibrato of saxophones" (hal-00474666) has it but was not opened.
- No published PSD of EWI breath sensor output found.

## 2. Sampling, MIDI CC rates and anti-aliasing front end

### Takeaway
NuEVI reads the breath ADC every main-loop pass at 12 bits, low-passes at 30 Hz, and sends breath CC at most every 6 ms (adjustable 3–15 ms), only on change. ESP32 ADC is a ~1 pF sample-and-hold, roughly 1 kSPS with Wi-Fi on, ±6 % chip-to-chip error. A first-order RC is enough when the MCU oversamples heavily and filters digitally; a second-order Sallen-Key is warranted only if the ADC is sampled near the signal band.

### Cited Findings
- NuEVI firmware: `analogReadResolution(12)`; breath read every loop pass: `breathFilter.input(analogRead(breathSensorPin))`; filter `breathFilter.setFilter(LOWPASS, filterFreq, 0.0)` with `float filterFreq = 30.0;` (one-pole low-pass, 30 Hz). — [NuEVI.ino, GitHub](https://raw.githubusercontent.com/Trasselfrisyr/NuEVI/master/NuEVI/NuEVI.ino)
- NuEVI breath CC send interval: `unsigned short breathInterval = 6; // 3-15` (ms), sent only `if (breathCCval != oldbreath)`; 14-bit hi-res breath CC available for CC 5–8 (coarse = `>>7`, fine = `&0x7F`). Breath CV output updated every 500 µs (`cvTimer.begin(cvUpdate,500)`). — [NuEVI.ino](https://raw.githubusercontent.com/Trasselfrisyr/NuEVI/master/NuEVI/NuEVI.ino)
- MPXV7002 pressure sensor response time (10–90 %) 1.0 ms typical; warm-up 20 ms. — [MPXV7002 datasheet](https://www.logosfoundation.org/instrum_gwr/roro/Datasheets/MPXV7002.pdf)
- ESP32: SAR ADC sample-and-hold capacitance about 1 pF ("ADC is capacitive and can be considered as a large resistance"); about 1000 samples/s with Wi-Fi on; up to 2 MHz DMA theoretical with Wi-Fi off; ESP32-S2 DMA 611 Hz–83.333 kHz; no external reference, internal 1.1 V ref; chip-to-chip error ±6 % uncalibrated; ESP32-S3 effective range 2900 mV at 12 dB attenuation. — [Espressif ESP-FAQ ADC](https://docs.espressif.com/projects/esp-faq/en/latest/software-framework/peripherals/adc.html)
- Espressif staff on ESP32 forum: do not assume anything about ADC input impedance other than that it is high. — [esp32.com forum](https://esp32.com/viewtopic.php?p=146509)
- Other-vendor rule of thumb: ADC optimized for source impedance ≤ 10 kΩ (Microchip); higher source impedance needs longer sampling time (ST). — [Microchip Analog Input Circuitry](https://onlinedocs.microchip.com/oxy/GUID-6178B82B-1DE0-484B-ACA5-153F78A78E41-en-US-1/GUID-085B188C-E869-4105-8411-EB13F0E66D65.html); [ST AN5346](https://www.st.com/content/st_com/en/technical-documents/an5346-stm32g4-adc-use-tips-and-recommendations-stmicroelectronics_asset/chunk-002-topic-an5346-adc-errata-limitation.html)
- TI: the Rs/Cs "charge bucket" at a SAR input supplies sampling charge and is generally not a true anti-alias filter; a real anti-alias filter is a separate stage. TI's anti-alias cookbook targets aliased signals attenuated to about ½ LSB, uses a Bessel response for flat passband / linear phase, designed with Analog Engineer's Calculator + FilterPro. — [TI SBAA282](https://www.ti.com/lit/pdf/sbaa282); [TI SPRACT6A](https://ti.com/document-viewer/lit/html/SPRACT6A/GUID-6989B5D8-E283-4E60-ADED-1B88A9A889D7); [TI SBOA443](https://ti.com/document-viewer/lit/html/SBOA443/GUID-2DBDFFF7-91D0-43C8-B6F9-1706C8FE4E8D)

### Inferences
- First-order RC: fc = 1/(2πRC); attenuation at fs/2 ≈ 20·log10(fc/(fs/2)) for fs/2 ≫ fc (-20 dB/decade). Sallen-Key 2nd order: -40 dB/decade. **[UNSOURCED, textbook]**
- Example: sensor noise and 50/60 Hz pickup aside, breath energy above 1 kHz is small; with fs = 10 kHz and RC fc = 500 Hz, attenuation at 5 kHz is only about 20 dB; a 2nd-order fc = 500 Hz gives about 40 dB. With 4–16× oversampling plus digital decimation to 1 kHz, the RC is adequate. **[DERIVED]**
- Example RC: R = 1 kΩ, C = 330 nF → fc ≈ 482 Hz; large C also acts as charge bucket for the 1 pF S/H (C/C_sh ≫ 2^13 so kickback error < ½ LSB at 12 bits). **[DERIVED]**
- Note the MPXV7002 is ratiometric 5 V (0.5–4.5 V out); feeding a 3.3 V ESP32 needs a divider, which raises source impedance; size divider + C together. **[UNSOURCED; check datasheet supply spec]**
- Requirement suggestion: ADC ≥ 1 kSPS per breath channel (2× of 500 Hz growl-capable chain) or ≥ 200 SPS if control-only; prefer 2–10 kSPS with oversample-average. **[UNSOURCED recommendation]**

### Gaps
- NuEVI main-loop rate (and thus true breath sample rate) is not a fixed constant in source; must be measured. Akai EWI sample rate not publicly documented — none found.
- No official Espressif external-capacitor recommendation found.

## 3. Firmware smoothing filters and group delay

### Takeaway
Every smoothing filter trades noise for delay. A one-pole IIR at fc = 30 Hz (NuEVI default) has about 5.3 ms DC group delay; an N-tap moving average has (N-1)/2 samples of delay. The 1-euro filter adapts cutoff to signal speed to cut lag on fast gestures.

### Cited Findings
- NuEVI uses a one-pole LOWPASS at 30 Hz on breath; an older exponential smoothing `breathLevel = breathLevel*0.6+pressureSensor*0.4` is commented out. — [NuEVI.ino](https://raw.githubusercontent.com/Trasselfrisyr/NuEVI/master/NuEVI/NuEVI.ino)
- 1-euro filter (Casiez, Roussel, Vogel, CHI 2012, pp. 2527–2530, DOI 10.1145/2207676.2208639): two parameters, fcmin (min cutoff) and beta. "Decreasing fcmin reduces jitter but increases lag"; if high-speed lag is a problem, increase beta. Tuning: set beta = 0, fcmin ≈ 1 Hz, adjust fcmin while still; then raise beta during fast motion. — [Casiez 1€ page](https://gery.casiez.net/1euro/)
- Common implementations: cutoff = fcmin + beta·|dx̂/dt| (filtered derivative); tau = 1/(2π·cutoff); alpha = 1/(1 + tau/Te). — [1€ filter gist (third-party implementation)](https://gist.github.com/r-lyeh-archived/ab6a65fe333bf03b95ff) (third-party; verify against the paper)

### Formulas **[UNSOURCED, standard DSP; verify numerically with scipy.signal.group_delay]**
- N-tap moving average, H(z) = (1/N)·Σ z^-k: linear phase, group delay = (N-1)/2 samples = (N-1)/(2·fs) s at all frequencies. First null at fs/N.
- One-pole IIR y[n] = α·x[n] + (1-α)·y[n-1], H(z) = α / (1 - (1-α)z^-1):
  - DC group delay = (1-α)/α samples.
  - Time constant τ = -Ts / ln(1-α) ≈ Ts·(1-α)/α for small α; continuous equivalent fc = 1/(2πτ).
  - Continuous one-pole H(s) = 1/(1+sτ): group delay τ/(1+(ωτ)²), so DC delay = τ = 1/(2πfc).
  - NuEVI 30 Hz: τ = 1/(2π·30) ≈ 5.3 ms. **[DERIVED]**
  - NuEVI's commented-out α = 0.4: DC delay = 1.5 samples.
- Butterworth order n at fc: DC group delay grows with n; for 2nd-order, τg(0) = √2/(2πfc) ≈ 0.225/fc (e.g. 50 Hz → 4.5 ms). Bessel gives the flattest group delay.
- Implication: at 1 kHz sample rate a 16-tap MA adds 7.5 ms; a 30 Hz one-pole adds 5.3 ms; a 1-euro filter adds near-zero lag during fast attacks but fcmin-level lag at rest.

### Inferences
- Budget for filter delay ≤ 3–5 ms if overall target is 10 ms (see section 5). Options: oversample at 2–10 kHz, short MA (e.g. 8 taps at 4 kHz = 0.9 ms), then one-pole at 50–100 Hz (1.6–3.2 ms), or 1-euro. **[DERIVED]**

### Gaps
- No published comparison of filter types specifically on EWI breath data found.

## 4. Response curve mapping and note-onset detection

### Takeaway
NuEVI maps pressure linearly between a calibrated threshold and max into 14 bits, then applies one of 13 17-point piecewise-linear curves (lookup + interpolation). Note-on and note-off use the same threshold (no hysteresis in shown code), with a configurable velocity sample delay (0–30 ms) after onset.

### Cited Findings
- Mapping: `breathCurve(map(constrain(breathLevel, breathThrVal, breathMaxVal), breathThrVal, breathMaxVal, 0, 16383))`. — [NuEVI.ino](https://raw.githubusercontent.com/Trasselfrisyr/NuEVI/master/NuEVI/NuEVI.ino)
- Curves: `multiMap(inputVal, curveIn, curves[curve], 17)`, 17 breakpoints at 0..16383 step 1023; 13 curves (curveM4..curveZ2), linear at index 4. — [NuEVI.ino](https://raw.githubusercontent.com/Trasselfrisyr/NuEVI/master/NuEVI/NuEVI.ino)
- Threshold calibration on factory reset: `breathThrVal = constrain(calRead+200, ...)`, `breathMaxVal = breathThrVal+1500` (12-bit counts). Note on when `pressureSensor > breathThrVal`; off when `< breathThrVal` (same value). Velocity sampled after `velSmpDl` (0–30 ms); velocity bias `velBias` 0–9. — [NuEVI.ino](https://raw.githubusercontent.com/Trasselfrisyr/NuEVI/master/NuEVI/NuEVI.ino)

### Inferences
- Hysteresis is recommended to avoid chatter near threshold at slow release: e.g. on at Thr, off at Thr - h with h ≈ 2–5 % of range. **[UNSOURCED recommendation]**
- Velocity sample delay adds directly to note-on latency if note-on waits for velocity (0–30 ms). **[DERIVED]**
- Curve options for simulation: power law y = x^γ (γ < 1 "soft", > 1 "hard"), exponential, or 17-point LUT like NuEVI. **[UNSOURCED]**

### Gaps
- Akai EWI breath curve definitions (EWI4000s/EWI5000/EWI Solo) not publicly documented; none found.

## 5. Latency budget

### Takeaway
Target ≤ 10 ms gesture-to-sound with ≤ 1 ms jitter (Wessel & Wright). A plausible EWI budget: sensor 1 ms + ADC/oversample < 1 ms + filter 2–5 ms + loop/CC interval 0–6 ms + MIDI 1 ms + synth buffer 1.5–10 ms. The CC send interval and synth buffer dominate.

### Cited Findings
- Acceptable upper bound for audible reaction to gesture: 10 ms; their systems measured nearer 7 ms; jitter should stay within about 1 ms (flam timbre changes audible above 1 ms variation). — [Wessel & Wright, NIME 2001 / CMJ 2002](https://arxiv.org/pdf/2010.01570)
- 10 ms latency with ±3 ms jitter rated worse than zero latency in a 2016 study. — [Jack et al. 2016 (DOI)](https://www.doi.org/10.1145/2986416.2986428) (from search summary)
- DIN MIDI: 31.25 kbaud, 10 bits/byte → 320 µs per byte; 3-byte message ≈ 960 µs. — [MIDI spec (Cornell)](https://people.ece.cornell.edu/land/courses/ece4760/FinalProjects/s2000/selan/midi.html); [David's MIDI Spec (CMU)](https://www.cs.cmu.edu/~music/cmp/archives/cmsip/readings/davids-midi-spec.htm)
- MPXV7002 response 1.0 ms (10–90 %). — [datasheet](https://www.logosfoundation.org/instrum_gwr/roro/Datasheets/MPXV7002.pdf)
- NuEVI breath CC interval 6 ms default (3–15). — [NuEVI.ino](https://raw.githubusercontent.com/Trasselfrisyr/NuEVI/master/NuEVI/NuEVI.ino)

### Example budget **[DERIVED / UNSOURCED where noted]**
| Stage | Typical | Note |
|---|---|---|
| Sensor (MPXV7002) | ~0.5 ms delay (1 ms 10–90 %) | datasheet |
| Analog RC (fc 500 Hz) | 0.32 ms | τ = 1/(2πfc) |
| ADC + oversample | <0.5 ms | UNSOURCED |
| Digital filter | 2–5 ms | section 3 |
| CC interval (6 ms) | avg 3 ms, max 6 ms (also jitter) | NuEVI |
| MIDI DIN 3 bytes | 0.96 ms | spec |
| USB MIDI frame | ≤1 ms (full-speed frame) | UNSOURCED |
| Synth buffer 64–256 @48 kHz | 1.3–5.3 ms (×2 for double buffering) | UNSOURCED arithmetic |
| Total | ~9–20 ms | |

### Inferences
- To hit 10 ms, use CC interval ≤ 2 ms (or send on change with rate limit), filter delay ≤ 3 ms, synth buffer ≤ 128 samples. **[DERIVED]**
- Fixed-interval CC sending creates up to one interval of jitter; 6 ms interval exceeds Wessel & Wright's 1 ms jitter target for continuous control (though CC jitter may be less perceptible than onset jitter). **[DERIVED]**

### Gaps
- No published measured end-to-end latency for Akai EWI or NuEVI found.

## 6. Simulation tooling and measurement

### Takeaway
Use scipy.signal / python-control for transfer functions (continuous and discrete), Bode/group delay, discretization and time-domain step/tonguing tests; ngspice (via KiCad) for the analog sensor + RC/Sallen-Key + ADC S/H front end; measure real breath with a fast ADC and FFT using a Hann window.

### Cited Findings
- TI recommends Analog Engineer's Calculator (anti-alias designer), FilterPro, and TINA-TI SPICE models for SAR front-end design. — [TI SBAA282](https://www.ti.com/lit/pdf/sbaa282)
- scipy.signal provides `TransferFunction`, `lti`, `bode`, `freqs`, `freqz`, `group_delay`, `lsim`, `step`, `cont2discrete`, `butter`, `bessel`, `bilinear`, `welch`, `get_window`. — [SciPy signal reference](https://docs.scipy.org/doc/scipy/reference/signal.html)
- python-control provides `tf`, `ss`, `bode_plot`, `step_response`, `forced_response`, `sample_system` (c2d with zoh/tustin), `margin`. — [python-control docs](https://python-control.readthedocs.io/)

### Method **[UNSOURCED, standard practice]**
1. Model chain as cascade: H_sensor(s) = 1/(1+s·τs) with τs ≈ t_r/2.2 = 0.45 ms (from 1 ms 10–90 %); H_RC(s) = 1/(1+sRC); ZOH sampler at fs; H_filter(z); CC decimation (sample-and-hold at CC interval); MIDI delay e^{-sT}.
2. Discretize with `cont2discrete(..., method='zoh')` for sensor/RC, `'bilinear'` with prewarp for designed filters.
3. Plot magnitude and group delay (`freqz`, `group_delay`) up to fs/2; check passband ≥ 50 Hz (control) / 400 Hz (growl).
4. Time-domain tests via `lsim`/`dlsim`: step (attack), 16 Hz square (double tonguing), 5 Hz sine 10 % depth (vibrato), 130–400 Hz chirp (growl). Measure latency as 50 % crossing delay.
5. Monte Carlo component tolerances in ngspice (KiCad Simulator) for RC/Sallen-Key.
6. Measure real breath: sample sensor at ≥ 2–5 kHz (≥ 5× highest expected content), record 5–30 s per gesture, use Welch PSD (`scipy.signal.welch`) with Hann window, segment 1 s (1 Hz resolution) and 50 % overlap; remove DC/mean first. Use flat-top window only for amplitude of a known tone.
7. MATLAB/Octave alternative: `tf`, `c2d`, `bode`, `freqz`, `grpdelay` (Octave control + signal packages).

### Gaps
- scipy/python-control function lists cited from doc index pages; not individually re-verified this session.
- No published EWI-specific breath-signal FFT found to use as a reference spectrum.
