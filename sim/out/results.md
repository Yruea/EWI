# Breath chain simulation results

fs = 2000 Hz. Sensor lag tau = 0.45 ms plus one sample of conversion delay: 1.00 ms to 50 % of a step.
USB total = filter step delay + CC interval 2 ms + USB 1 ms + synth buffer 1.33 ms. Budget 10 ms (SPEC R6).
Pass: -3 dB or better at 50 Hz, group delay at 5 Hz 3 ms or less, USB total within budget.

| Filter | dB at 50 Hz | Group delay at 5 Hz (ms) | Step 50 % delay incl. sensor (ms) | Vibrato RMS error (% of depth) | Noise gain | USB total (ms) | Pass |
|---|---|---|---|---|---|---|---|
| one-pole 30 Hz (NuEVI default) | -5.8 | 5.16 | 5.00 | 14 | 0.212 | 9.33 | no |
| one-pole 80 Hz | -1.4 | 1.98 | 2.50 | 7 | 0.334 | 6.83 | yes |
| Butterworth-2 80 Hz | -0.6 | 2.81 | 4.00 | 9 | 0.297 | 8.33 | yes |
| Bessel-2 80 Hz | -1.1 | 2.69 | 3.50 | 9 | 0.302 | 7.83 | yes |
| moving average 8 taps (4 ms) | -0.6 | 1.75 | 3.00 | 7 | 0.354 | 7.33 | yes |

BLE instead of USB adds 7.5-15 ms: best case 13.3-20.8 ms, outside budget.

Noise gain is output noise RMS over white input noise RMS; lower means a quieter breath CC.
The PSD plot uses a synthetic phrase. Replace it with a real mouthpiece recording (SPEC V1).
