"""Breath signal chain model for the EWI (SPEC.md R3, R5, R6, V2).

Chain: breath pressure -> sensor (Laplace lag) -> sampler (fs) -> digital
filter H(z) -> MIDI CC send-on-change -> transport -> synth buffer.

Each filter is written as an analog prototype H(s), discretized to H(z),
then checked in the frequency domain (Bode, group delay), the time domain
(step, tonguing, vibrato) and with a Welch PSD of a synthetic phrase.

Run:  sim/.venv/Scripts/python sim/breath_chain.py
Out:  sim/out/*.png and sim/out/results.md
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal

OUT = Path(__file__).parent / "out"

# --- Chain parameters (sources in reports/EWI hardware requirements and parts.md) ---
FS = 2000.0  # Hz. MS4525DO updates every 0.5 ms.
SENSOR_TAU = 0.45e-3  # s. 1 ms 10-90 % rise / 2.2 (MPXV7002 figure, stand-in for the MS4525DO).
CC_INTERVAL = 2e-3  # s. SPEC R10: send on change, 2 ms or less.
USB_LATENCY = 1e-3  # s. USB full-speed frame. Unsourced, see report.
SYNTH_BUFFER = 64 / 48000  # s. 64 samples at 48 kHz. Unsourced arithmetic.
BLE_INTERVAL = (7.5e-3, 15e-3)  # s. BLE-MIDI connection interval range.
BUDGET = 10e-3  # s. SPEC R6.

# Pass criteria. "Flat to 50 Hz" is read as -3 dB or better at 50 Hz (assumption).
PASS_FREQ, PASS_DB, PASS_GD = 50.0, -3.0, 3e-3


def one_pole(fc):
    """H(s) = wc / (s + wc), discretized with the bilinear transform (prewarped)."""
    wc = 2 * np.pi * fc
    z, p, k = signal.bilinear_zpk([], [-wc], wc, FS)
    b, a = signal.zpk2tf(z, p, k)
    return (np.array([wc]), np.array([1.0, wc])), (b, a)


def butter2(fc):
    sb, sa = signal.butter(2, 2 * np.pi * fc, analog=True)
    return (sb, sa), signal.butter(2, fc, fs=FS)


def bessel2(fc):
    sb, sa = signal.bessel(2, 2 * np.pi * fc, analog=True, norm="mag")
    return (sb, sa), signal.bessel(2, fc, fs=FS, norm="mag")


def moving_average(n):
    """N-tap boxcar. Its Laplace form is (1 - e^{-sNT}) / (sNT); no rational H(s)."""
    return None, (np.ones(n) / n, np.array([1.0]))


FILTERS = {
    "one-pole 30 Hz (NuEVI default)": one_pole(30),
    "one-pole 80 Hz": one_pole(80),
    "Butterworth-2 80 Hz": butter2(80),
    "Bessel-2 80 Hz": bessel2(80),
    "moving average 8 taps (4 ms)": moving_average(8),
}


def sensor(x):
    """Sensor lag 1/(1 + s*tau), discretized at FS, then one sample of conversion delay."""
    b, a, _ = signal.cont2discrete(([1.0], [SENSOR_TAU, 1.0]), 1 / FS, method="zoh")
    y = signal.lfilter(b.ravel(), a, x)
    return np.concatenate([[0.0], y[:-1]])


def crossing_delay(t, ref, y, level):
    """Time from ref crossing `level` to y crossing it (first upward crossing)."""
    return t[np.argmax(y >= level)] - t[np.argmax(ref >= level)]


def noise_gain(b, a):
    """RMS of output noise over RMS of white input noise = sqrt(sum h[n]^2)."""
    h = signal.lfilter(b, a, np.r_[1.0, np.zeros(4095)])
    return np.sqrt(np.sum(h**2))


def analyse():
    OUT.mkdir(exist_ok=True)
    t = np.arange(0, 0.4, 1 / FS)
    step = np.where(t >= 0.05, 6.0, 0.0)  # kPa, 0 to 6 kPa attack
    tongue = np.where(np.sin(2 * np.pi * 16 * (t - 0.05)) >= 0, 5.0, 0.5) * (t >= 0.05)
    vibrato = 4.0 * (1 + 0.1 * np.sin(2 * np.pi * 5 * t))
    sensed_step = sensor(step)
    sensor_delay = crossing_delay(t, step, sensed_step, 3.0)

    rows, f = [], np.logspace(0, np.log10(FS / 2 * 0.99), 600)
    fig_b, (ax_m, ax_g) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    fig_t, axes_t = plt.subplots(3, 1, figsize=(8, 8))
    for name, (analog_tf, (b, a)) in FILTERS.items():
        _, h = signal.freqz(b, a, worN=f, fs=FS)
        _, gd = signal.group_delay((b, a), w=f, fs=FS)
        mag = 20 * np.log10(np.abs(h))
        (line,) = ax_m.semilogx(f, mag, label=name)
        ax_g.semilogx(f, gd / FS * 1e3, color=line.get_color())
        if analog_tf is not None:  # Laplace prototype, dashed, to show the bilinear match
            _, ha = signal.freqs(*analog_tf, worN=2 * np.pi * f)
            ax_m.semilogx(f, 20 * np.log10(np.abs(ha)), "--", color=line.get_color(), lw=0.8)

        db50 = 20 * np.log10(np.abs(signal.freqz(b, a, worN=[PASS_FREQ], fs=FS)[1][0]))
        gd5 = signal.group_delay((b, a), w=[5.0], fs=FS)[1][0] / FS
        out_step = signal.lfilter(b, a, sensed_step)
        step50 = crossing_delay(t, step, out_step, 3.0)
        vib = signal.lfilter(b, a, sensor(vibrato))
        settled = t > 0.2
        vib_err = np.sqrt(np.mean((vib[settled] - vibrato[settled]) ** 2)) / 0.4 * 100
        total_usb = step50 + CC_INTERVAL + USB_LATENCY + SYNTH_BUFFER
        rows.append(
            dict(
                name=name,
                db50=db50,
                gd5=gd5,
                step50=step50,
                vib_err=vib_err,
                ng=noise_gain(b, a),
                total=total_usb,
                ok=db50 >= PASS_DB and gd5 <= PASS_GD and total_usb <= BUDGET,
            )
        )
        for ax, x in zip(axes_t, (step, tongue, vibrato)):
            ax.plot(t * 1e3, signal.lfilter(b, a, sensor(x)), label=name, lw=1)

    ax_m.axvline(PASS_FREQ, color="k", ls=":", lw=0.8)
    ax_m.axhline(PASS_DB, color="k", ls=":", lw=0.8)
    ax_m.set(ylabel="magnitude (dB)", ylim=(-40, 3), title=f"Filters at fs = {FS:.0f} Hz (dashed: analog H(s))")
    ax_g.axhline(PASS_GD * 1e3, color="k", ls=":", lw=0.8)
    ax_g.set(xlabel="frequency (Hz)", ylabel="group delay (ms)", ylim=(0, 8))
    ax_m.legend(fontsize=7)
    fig_b.tight_layout()
    fig_b.savefig(OUT / "bode.png", dpi=130)

    for ax, x, title in zip(axes_t, (step, tongue, vibrato), ("attack step 0-6 kPa", "16 Hz tonguing", "5 Hz vibrato, 10 % depth")):
        ax.plot(t * 1e3, x, "k", lw=0.8, label="breath (true)")
        ax.set(title=title, ylabel="kPa")
    axes_t[0].set_xlim(40, 80)
    axes_t[1].set_xlim(40, 250)
    axes_t[2].set_xlim(200, 400)
    axes_t[2].set_xlabel("time (ms)")
    axes_t[0].legend(fontsize=7)
    fig_t.tight_layout()
    fig_t.savefig(OUT / "time.png", dpi=130)

    psd_plot(rows)
    return sensor_delay, rows


def psd_plot(rows):
    """Welch PSD (Hann, 1 s segments) of a synthetic 10 s phrase, before and after the chosen filter.
    Synthetic only: replace with a real mouthpiece recording (SPEC V1)."""
    rng = np.random.default_rng(0)
    t = np.arange(0, 10, 1 / FS)
    envelope = np.clip((t % 2.5) / 0.04, 0, 1) * 5.0  # 40 ms attacks every 2.5 s
    phrase = envelope * (1 + 0.1 * np.sin(2 * np.pi * 5.5 * t)) + 0.02 * rng.standard_normal(t.size)
    best = min((r for r in rows if r["ok"]), key=lambda r: r["total"], default=rows[0])
    b, a = FILTERS[best["name"]][1]
    fig, ax = plt.subplots(figsize=(8, 4))
    for x, label in ((phrase, "raw (synthetic + white noise)"), (signal.lfilter(b, a, phrase), f"after {best['name']}")):
        f, pxx = signal.welch(x, fs=FS, window="hann", nperseg=int(FS))
        ax.semilogy(f, pxx, label=label)
    ax.set(xlabel="frequency (Hz)", ylabel="PSD (kPa²/Hz)", title="Welch PSD, Hann, 1 s segments (synthetic phrase)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "psd.png", dpi=130)


def self_check():
    """Check the code against closed-form delays before trusting the table."""
    for fc in (30, 80):
        _, (b, a) = one_pole(fc)
        gd0 = signal.group_delay((b, a), w=[0.5], fs=FS)[1][0] / FS
        assert abs(gd0 - 1 / (2 * np.pi * fc)) / gd0 < 0.02, (fc, gd0)
    _, (b, a) = moving_average(8)
    assert abs(signal.group_delay((b, a), w=[1.0], fs=FS)[1][0] - 3.5) < 1e-6
    assert abs(noise_gain(b, a) - 1 / np.sqrt(8)) < 1e-9


def report(sensor_delay, rows):
    lines = [
        "# Breath chain simulation results",
        "",
        f"fs = {FS:.0f} Hz. Sensor lag tau = {SENSOR_TAU*1e3:.2f} ms plus one sample of conversion delay: "
        f"{sensor_delay*1e3:.2f} ms to 50 % of a step.",
        f"USB total = filter step delay + CC interval {CC_INTERVAL*1e3:.0f} ms + USB {USB_LATENCY*1e3:.0f} ms "
        f"+ synth buffer {SYNTH_BUFFER*1e3:.2f} ms. Budget {BUDGET*1e3:.0f} ms (SPEC R6).",
        f"Pass: {PASS_DB:.0f} dB or better at {PASS_FREQ:.0f} Hz, group delay at 5 Hz {PASS_GD*1e3:.0f} ms or less, USB total within budget.",
        "",
        "| Filter | dB at 50 Hz | Group delay at 5 Hz (ms) | Step 50 % delay incl. sensor (ms) | Vibrato RMS error (% of depth) | Noise gain | USB total (ms) | Pass |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['name']} | {r['db50']:.1f} | {r['gd5']*1e3:.2f} | {r['step50']*1e3:.2f} | {r['vib_err']:.0f} | "
            f"{r['ng']:.3f} | {r['total']*1e3:.2f} | {'yes' if r['ok'] else 'no'} |"
        )
    lo, hi = (min(r["total"] for r in rows) - USB_LATENCY + x for x in BLE_INTERVAL)
    lines += [
        "",
        f"BLE instead of USB adds {BLE_INTERVAL[0]*1e3:.1f}-{BLE_INTERVAL[1]*1e3:.0f} ms: best case {lo*1e3:.1f}-{hi*1e3:.1f} ms, outside budget.",
        "",
        "Noise gain is output noise RMS over white input noise RMS; lower means a quieter breath CC.",
        "The PSD plot uses a synthetic phrase. Replace it with a real mouthpiece recording (SPEC V1).",
    ]
    text = "\n".join(lines) + "\n"
    (OUT / "results.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    self_check()
    report(*analyse())
