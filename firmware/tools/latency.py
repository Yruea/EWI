"""EWI latency measurement (SPEC R6, R7, V4), computer only: no scope or audio interface.

Flash a firmware built with CONFIG_EWI_LATENCY_TEST (firmware/README.md, "Latency"). It plays a
fixed 300 ms pattern in place of the sensors, reports each note event's internal delays as SysEx
and echoes ping notes on MIDI channel 16. This script:

1. listens for --seconds: decodes the SysEx reports (sensor tick to MIDI send, sensor tick to
   audio leaving for the DAC) and fits the note arrival times to the 300 ms pattern for jitter;
2. sends --pings notes on channel 16 and times the echoes: half the round trip is the one-way
   transport delay (USB or BLE);
3. adds what it can't see: up to 1 ms of sensor sampling (an event lands anywhere in a tick),
   the PCM5102A filter delay, and the BLE batching gate.

    pip install mido python-rtmidi
    python latency.py --port EWI --out latency-usb.md
    python latency.py --port "Echelis EWI" --out latency-ble.md   # BLE, where the OS shows it as a MIDI port
    python latency.py --selftest

The SysEx reports come over USB only. A BLE run still measures arrival jitter and the ping
round trip, and takes the internal delays from the USB run.
"""
import argparse
import queue
import statistics
import sys
import time

PERIOD_S = 0.300                      # EWI_LAT_PERIOD_MS
ONSET_NOTE, LEGATO_NOTE = 62, 64      # ewi_latency_stimulus
DAC_US = 22 / 48000 * 1e6             # PCM5102A normal x8 FIR group delay 22/fs (SLAS859C, Table 4): 458 us
SAMPLING_US = {"mean": 500, "max": 1000}
BLE_BATCH_US = {"mean": 3750, "max": 7500}  # ble.c sends a notification at most every 7.5 ms
LIMIT_US = 10000                      # SPEC R6: 10 ms or less
JITTER_LIMIT_US = 1000                # SPEC R6: about 1 ms


def decode_report(data):
    """SysEx data bytes (without F0 and F7) -> (type, midi_us, audio_us), or None if not a report."""
    data = tuple(data)
    if len(data) != 10 or data[:3] != (0x7D, ord("E"), ord("L")):
        return None
    midi_us = data[4] << 14 | data[5] << 7 | data[6]
    audio_us = data[7] << 14 | data[8] << 7 | data[9]
    return data[3], midi_us, audio_us


def fit_jitter(times, period=PERIOD_S):
    """Residuals (us) of arrival times from the best straight line t = a + b*k. Fitting the slope
    too absorbs the drift between the PC clock and the EWI's."""
    if len(times) < 3:
        return []
    ks = [round((t - times[0]) / period) for t in times]
    mk, mt = statistics.fmean(ks), statistics.fmean(times)
    b = sum((k - mk) * (t - mt) for k, t in zip(ks, times)) / sum((k - mk) ** 2 for k in ks)
    a = mt - b * mk
    return [(t - (a + b * k)) * 1e6 for k, t in zip(ks, times)]


def stats(values):
    v = sorted(values)
    if not v:
        return None
    pick = lambda q: v[min(len(v) - 1, int(q * len(v)))]
    return {"n": len(v), "mean": statistics.fmean(v), "p95": pick(0.95), "max": v[-1]}


def fmt(s, unit=1000.0):
    if not s:
        return "no data"
    return f"mean {s['mean'] / unit:.2f}, p95 {s['p95'] / unit:.2f}, max {s['max'] / unit:.2f} ms (n={s['n']})"


def measure(port_name, seconds, pings):
    import mido  # imported here so --selftest runs without it

    ins = [n for n in mido.get_input_names() if port_name.lower() in n.lower()]
    outs = [n for n in mido.get_output_names() if port_name.lower() in n.lower()]
    if not ins or not outs:
        sys.exit(f"no MIDI port matching {port_name!r}; inputs: {mido.get_input_names()}")
    q = queue.Queue()
    inp = mido.open_input(ins[0], callback=lambda m: q.put((time.perf_counter(), m)))
    out = mido.open_output(outs[0])
    print(f"listening on {ins[0]} for {seconds} s")

    reports, arrivals = {1: [], 2: []}, {ONSET_NOTE: [], LEGATO_NOTE: []}
    end = time.perf_counter() + seconds
    while time.perf_counter() < end:
        try:
            t, m = q.get(timeout=0.1)
        except queue.Empty:
            continue
        if m.type == "sysex" and (r := decode_report(m.data)):
            reports.setdefault(r[0], []).append(r[1:])
        elif m.type == "note_on" and m.velocity and m.channel != 15 and m.note in arrivals:
            arrivals[m.note].append(t)

    print(f"pinging {pings} times")
    rtts = []
    for i in range(pings):
        note = i % 128
        sent = time.perf_counter()
        out.send(mido.Message("note_on", channel=15, note=note, velocity=1))
        deadline = sent + 0.5
        while time.perf_counter() < deadline:
            try:
                t, m = q.get(timeout=deadline - time.perf_counter())
            except queue.Empty:
                break
            if m.type == "note_on" and m.channel == 15 and m.note == note:
                rtts.append((t - sent) * 1e6)
                break
        time.sleep(0.02)
    inp.close()
    out.close()
    return reports, arrivals, rtts


def report(port_name, reports, arrivals, rtts, ble):
    one_way = stats([r / 2 for r in rtts])
    lines = [f"# EWI latency, port {port_name!r}", ""]
    lines += [f"Ping round trip / 2 ({'BLE' if ble else 'USB'} one way, includes up to 1 ms until the EWI polls): {fmt(one_way)}", ""]
    ok = True
    for typ, name in ((1, "Breath onset"), (2, "Fingering change (includes the 3 ms settle)")):
        midi = stats([m for m, _ in reports.get(typ, [])])
        audio = stats([a for _, a in reports.get(typ, [])])
        lines += [f"## {name}", "", f"- Sensor tick to MIDI send: {fmt(midi)}",
                  f"- Sensor tick to audio leaving for the DAC: {fmt(audio)}"]
        rows = []
        if audio:
            rows.append(("Onboard synth (gesture to headphones)",
                         {k: SAMPLING_US[k] + audio[k] + DAC_US for k in ("mean", "max")}))
        if midi and one_way:
            extra = BLE_BATCH_US if ble else {"mean": 0, "max": 0}
            rows.append((f"{'BLE' if ble else 'USB'}-MIDI (gesture to the computer)",
                         {k: SAMPLING_US[k] + midi[k] + one_way[k] + extra[k] for k in ("mean", "max")}))
        if rows:
            lines += ["", "| Path | Mean | Worst | SPEC R6 (10 ms) |", "|---|---|---|---|"]
            for path, v in rows:
                passed = v["max"] <= LIMIT_US
                ok &= passed or ble  # BLE is best effort (SPEC R7)
                verdict = ("pass" if passed else "FAIL") if not ble else "best effort (R7)"
                lines.append(f"| {path} | {v['mean'] / 1000:.2f} ms | {v['max'] / 1000:.2f} ms | {verdict} |")
        lines.append("")
    for note, name in ((ONSET_NOTE, "onset"), (LEGATO_NOTE, "fingering change")):
        res = fit_jitter(arrivals[note])
        if res:
            pp = max(res) - min(res)
            lines.append(f"Arrival jitter, {name}: std {statistics.pstdev(res) / 1000:.2f} ms, "
                         f"peak to peak {pp / 1000:.2f} ms (n={len(res)}; SPEC R6 about 1 ms)")
            ok &= ble or pp <= 2 * JITTER_LIMIT_US
    lines += ["", "Added by calculation, not measured: sensor sampling (0.5 ms mean, 1 ms worst), "
              f"PCM5102A filter {DAC_US / 1000:.2f} ms" + (", BLE batching (3.75 ms mean, 7.5 ms worst)" if ble else "") +
              ". Not covered: the key's mechanical travel and the headphone amp (microseconds).", ""]
    return "\n".join(lines), ok


def selftest():
    assert decode_report((0x7D, 69, 76, 2, 0, 33, 97, 75, 45, 7)) == (2, 4321, 1234567)  # matches the firmware test
    assert decode_report((0x7D, 69, 76, 2, 0)) is None and decode_report((0x7E,) * 10) is None
    # 200 arrivals every 300 ms on a clock 50 ppm fast, 10 ms transport offset, +-0.4 ms alternating jitter
    times = [5 + 0.010 + k * PERIOD_S * 1.00005 + (0.0004 if k % 2 else -0.0004) for k in range(200)]
    res = fit_jitter(times)
    assert abs(max(res) - min(res) - 800) < 20, (max(res), min(res))  # drift and offset removed, jitter kept
    s = stats([1000, 2000, 3000, 4000])
    assert s["mean"] == 2500 and s["max"] == 4000
    text, ok = report("x", {1: [(1500, 4000)], 2: [(4500, 7000)]}, {62: times, 64: []}, [2000, 2200], ble=False)
    assert ok and "pass" in text and "FAIL" not in text, text
    text, ok = report("x", {1: [(1500, 9000)]}, {62: [], 64: []}, [2000], ble=False)
    assert not ok and "FAIL" in text  # 0.5..1 + 9 + 0.46 ms breaks 10 ms
    print("latency.py selftest passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", default="EWI", help="part of the MIDI port name")
    ap.add_argument("--seconds", type=float, default=30)
    ap.add_argument("--pings", type=int, default=200)
    ap.add_argument("--ble", action="store_true", help="the port is BLE-MIDI: adds batching, R7 best effort")
    ap.add_argument("--out", help="also write the report to this Markdown file")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    reports, arrivals, rtts = measure(a.port, a.seconds, a.pings)
    text, ok = report(a.port, reports, arrivals, rtts, a.ble)
    print(text)
    if a.out:
        with open(a.out, "w", encoding="utf8") as f:
            f.write(text)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
