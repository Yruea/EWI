# EWI MCU, MIDI transport, onboard sound, and power: research notes (Dec 2026)

Convention: every number in "Cited Findings" has a source. Numbers from training knowledge that I could not re-verify this session are tagged **[UNSOURCED]** and sit under Gaps or Inferences. Verify those against datasheets before they go into a spec.

## 1. MCU candidates (USB-MIDI, BLE-MIDI, ADC, touch, price, modules)

### Takeaway
ESP32-S3 is the only candidate that gives native USB device (TinyUSB, class-compliant MIDI), BLE 5, and capacitive touch in one cheap, JLCPCB-friendly module. Its weak point is the ADC (INL ±8 LSB, ±100 mV chip-to-chip spread, roughly 30 mV error after calibration). Read the breath pressure sensor with an external ADC or a digital-output sensor, or accept heavy averaging. ESP32 classic, C3 and C6 have no USB-OTG device peripheral, so they cannot be a USB-MIDI device.

### Cited Findings
**ADC (Espressif's own comparison, Aug 2025):**
- ESP32: 12-bit, spec range 150-2450 mV, DNL ±7 LSB, INL ±12 LSB. Chip-to-chip sample variation ±6%. After Line Fitting calibration, error is "generally less than 30 mV", with no reading at the ends of the range. — [Espressif dev blog, ADC performance](https://developer.espressif.com/blog/2025/08/adc-performance/)
- ESP32-S3: 12-bit, spec range 0-2900 mV, DNL ±4 LSB, INL ±8 LSB, 100 ksps. Chip-to-chip variation ±100 mV. After Curve Fitting calibration, error runs -30 to 0 mV, and nonlinearity starts near 2750 mV. — [Espressif blog](https://developer.espressif.com/blog/2025/08/adc-performance/)
- ESP32-C3: DNL ±7, INL ±12, range 0-2500 mV. Error is about 50 mV at high voltage, and the blog says to avoid high voltages. ESP32-C6: range 0-3300 mV, DNL +12/-8, INL ±10. Error after calibration is about ±10 mV low in the range, +20 to 0 mV high in the range, and ±40 mV by spec. — [Espressif blog](https://developer.espressif.com/blog/2025/08/adc-performance/)
- Espressif calls the ESP32 and ESP32-S3 error performance "relatively poor". For full-range accuracy it recommends the H2, P4 or C5. — [Espressif blog](https://developer.espressif.com/blog/2025/08/adc-performance/)
- The S3 ADC reference is nominally 1100 mV but ranges from 1000 to 1200 mV between chips, which is why calibration is required. The IDF docs say the S3 ADC is "sensitive to noise". They recommend a 100 nF bypass capacitor on the ADC input pad plus multisampling. — [ESP-IDF ADC calibration (S3)](https://docs.espressif.com/projects/esp-idf/en/v5.3.6/esp32s3/api-reference/peripherals/adc_calibration.html)

**USB-MIDI:**
- The ESP-IDF TinyUSB MIDI example supports only the S2, S3 and P4 targets, not the RISC-V C-series. In Arduino, the board must be set to USB Type "USB-OTG", and you must use the native USB port, not the USB-serial bridge. — [Arduino forum, ESP32-S3 USB MIDI](https://forum.arduino.cc/t/esp32-s3-usb-midi/1401920); [PlatformIO thread](https://community.platformio.org/t/esp32-s3-midi-over-usb-not-working/54029)
- Working Arduino routes on the S3: Adafruit TinyUSB `Adafruit_USBD_MIDI` with the FortySevenEffects MIDI library, or the Control Surface library. A minimal port of the IDF example also exists. — [Arduino forum](https://forum.arduino.cc/t/esp32-s3-usb-midi/1401920); [esp32beans/esp32usbmidi](https://github.com/esp32beans/esp32usbmidi)
- Teensy 4.0: USB MIDI in both directions, with a customizable device name. PJRC store price is $19.95, plus a pins-soldered variant at $26.80. SparkFun lists it at $23.80. — [PJRC Teensy 4.0](https://www.pjrc.com/store/teensy40.html); [SparkFun](https://www.sparkfun.com/teensy-4-0.html)
- Teensy 4.0 ADC defaults to 10 bits. The hardware allows 12 bits, but "only up to 10 bits are normally usable due to noise". — [PJRC Teensy 4.0](https://www.pjrc.com/store/teensy40.html)
- NuEVI firmware targets the Teensy 3.2/3.1. It uses USB Type "MIDI", an MPR121 capacitive touch controller and an SSD1306 OLED. The original repo has moved to the berglundinst organisation. — [NuEVI GitHub (archival)](https://github.com/Trasselfrisyr/NuEVI)

**RP2350:**
- Erratum E9: Bank 0 GPIO input leakage up to 120 µA at 3.3 V IOVDD. The workaround is an external pull-down of 8.2 kΩ or less. The A4 stepping reportedly fixes it. — [Hackaday Sept 2024](https://hackaday.com/2024/09/20/raspberry-pi-rp2350-e9-erratum-redefined-as-input-mode-leakage-current); [Hackaday Jul 2025](https://hackaday.com/2025/07/31/raspberry-pi-rp2350-a4-stepping-addresses-e9-current-leakage-bug)
- Users report that E9 also corrupts ADC readings, with pins sticking near 2 V. These reports are anecdotal. — [pico-feedback #401](https://github.com/raspberrypi/pico-feedback/issues/401)
- A forum commenter cites a datasheet minimum of about 9 ENOB for the RP2350 ADC but measures closer to 7.5. This is an anecdotal measurement. — [arduino-pico discussion #2763](https://github.com/earlephilhower/arduino-pico/discussions/2763)

### Inferences
- **Breath sensor ADC:** a pressure sensor such as an MPXV7002 or MPX5010 [UNSOURCED part examples] on the S3 internal ADC gives about 8-9 usable bits after averaging. That is fine for 7-bit CC2 but marginal for 14-bit CC. Two better routes:
  - Use a digital pressure sensor (I2C/SPI). The pressure sensor researcher covers specific parts.
  - Use an external ADC such as the ADS1115 (16-bit) [UNSOURCED].
- **Touch:** the S3 has native capacitive touch channels: 14 [UNSOURCED, ESP32-S3 datasheet]. The classic ESP32 has 10 [UNSOURCED]. C3, C6 and RP2040/RP2350 have none, so they need an MPR121 (12 channels per chip [UNSOURCED]) like NuEVI. An EWI needs about 13-20 touch keys: octave rollers, a 7-8 key main stack, side keys, and bite/pitch-bend plates. One S3 is probably not enough on its own, so plan an S3 plus one MPR121, or two MPR121s.
- **USB-MIDI device on non-S3 chips:**
  - ESP32 classic, C3 and C6: needs a bridge chip. Hard to justify.
  - RP2040/RP2350: TinyUSB is native, but there is no radio, so it needs a separate BLE chip.
  - Teensy 4.0: best USB-MIDI library maturity, but no BLE, no touch, $20 per board, and not a module JLCPCB can place.
- **Recommended:** ESP32-S3-WROOM-1 (N8 or N16R8 flash/PSRAM variants) or ESP32-S3-MINI-1 for a slim wind body. The MINI is smaller, which matters inside a tube.

### Gaps
- **Not fetched:** LCSC/JLCPCB stock and price for ESP32-S3-WROOM-1-N8 (C2913202 [UNSOURCED part number]) and -MINI-1. My memory says about $3-4 and JLCPCB "extended" part [UNSOURCED]. Check LCSC live with the kicad-happy `lcsc`/`jlcpcb` skills.
- ESP32-S3 touch channel count and touch sensor version not confirmed from the datasheet this session.
- RP2040 ENOB: no source found. The often-quoted ~8.7 ENOB is [UNSOURCED].
- ESP32-C3/C6 have USB-Serial-JTAG only, not USB-OTG device [UNSOURCED, strong recollection]. This is consistent with the IDF finding that MIDI works only on S2/S3/P4.

## 2. MIDI transports and breath CCs

### Takeaway
Ship USB-MIDI (class-compliant, works everywhere with zero setup) as the primary transport and BLE-MIDI as secondary. Native Windows BLE-MIDI support was still incomplete as of Apr 2026. BLE adds roughly 7.5-15 ms of latency with jitter that scales with the connection interval. DIN/TRS output is cheap to add (one UART pin plus 2 resistors). Send breath on CC2 by default, with user-selectable CC11, CC7, CC1 or aftertouch, and an option for 14-bit CC.

### Cited Findings
- **BLE-MIDI per Apple's spec:**
  - The accessory should request a connection interval of 15 ms or less. Apple recommends asking for 11.25 ms first and falling back to 15 ms.
  - Timestamps are 13-bit milliseconds: 6 bits in the header, 7 in the timestamp byte. They wrap every 8192 ms.
  - Source: [Silicon Labs MIDI over BLE](https://docs.silabs.com/bluetooth/2.13/code-examples/applications/midi-over-ble)
- Jitter scales with the connection interval. The timestamps exist so the receiver can de-jitter. — [Nordic DevZone, Optimizing BLE-MIDI timing](https://devzone.nordicsemi.com/nordic/nordic-blog/b/blog/posts/optimizing-ble-midi-with-regards-to-timing-1293631358)
- 7.5 ms is the minimum BLE connection interval. The central decides the interval, and some hosts, such as Windows BLE MIDI stacks, ignore peripheral requests. — [Espressif BLE MIDI profile](https://docs.espressif.com/projects/esp-iot-solution/en/latest/bluetooth/ble_midi.html); [Android MIDI group](https://groups.google.com/g/android-midi/c/awtanDwxaCQ/m/7mkT2BojBgAJ)
- **Real-world BLE latency** (anecdotal user test, CME WIDI Bud Pro): about 7 ms average, range 3-11 ms. Against a BT 5.2 PC, about 6-8 ms. Bluetooth 6.2 reportedly allows shorter intervals. — [Thomann WIDI Bud Pro reviews](https://www.thomannmusic.com/cme_widi_bud_pro.htm)
- **Espressif BLE-MIDI:** an official `espressif/ble_midi` component with a peripheral example exists. — [Espressif component registry](https://components.espressif.com/components/espressif/ble_midi/examples/ble_midi_peripheral)
- **Windows (2026):**
  - Windows MIDI Services rolled out in Feb 2026 with MIDI 1.0 and 2.0 support. — [Windows Experience blog, 17 Feb 2026](https://blogs.windows.com/windowsexperience/2026/02/17/making-music-with-midi-just-got-a-real-boost-in-windows-11/)
  - The known-issues post (updated Apr 30, 2026) says there is no first-class BLE MIDI 1.0 transport yet ("eventually"). BLE devices rely on Korg's BLE driver, which is not multi-client and not visible in MIDI Services tools. — [Windows Music Dev blog](https://devblogs.microsoft.com/windows-music-dev/windows-midi-services-rollout-known-issues-and-workarounds)
  - Class-compliant USB MIDI is supported in-box and fully multi-client. — same source
  - Heise reported that BLE MIDI 1.0/2.0 transports were announced, which conflicts with the "eventually" wording. — [heise](https://heise.de/-11181074)
- **Breath CC:** commercial breath controllers default to CC2 (Breath) but can usually send any CC, pitch bend or aftertouch. — [UNI MIDI BC manual](https://tecontrol.se/files/UNI%20MIDI%20BC%20Users%20manual.pdf). NuEVI-derived T.WI firmware allows CC numbers other than 2, or aftertouch. — [hackaday T.WI log](https://hackaday.io/project/12315/log/69522)

### Inferences
- USB full-speed MIDI latency is bounded by host polling. A bulk endpoint polls every 1 ms frame, giving about 1 ms [UNSOURCED, typical figure]. USB is the low-latency path. BLE costs 4-15 ms plus jitter and should be marketed as "wireless convenience", not as equal to USB.
- **DIN/TRS:** 31.25 kbaud with 10 bits per byte gives 320 µs per byte, so a 3-byte message takes about 0.96 ms. That follows from the MIDI 1.0 electrical spec baud rate [UNSOURCED this session; standard midi.org figure]. A dense CC2 stream at 1 kHz would saturate DIN (max about 1000 three-byte messages per second). Use running status and send CC only when the value changes, rate-limited to about 200-500 Hz [UNSOURCED design judgement].
- **14-bit CC:** CC2 is the MSB and CC34 the LSB, per MIDI 1.0's 0-31 / 32-63 pairing [UNSOURCED]. It costs 2x the bandwidth and few synths honor it. Make it opt-in.
- Polyphonic aftertouch is irrelevant for a monophonic EWI. Channel aftertouch is a common breath alternative.
- MIDI 2.0 (32-bit controllers) is not required for v1. Windows now supports MIDI 2.0, so TinyUSB MIDI 2.0 support could be a later firmware item [UNSOURCED status].
- Other common EWI mappings: CC11 (Expression) for many soft-synths, CC7 for volume-only patches, and pitch bend from a bite sensor or plates. Akai EWI defaults [UNSOURCED].

### Gaps
- Did not fetch the midi.org BLE-MIDI or MIDI 1.0 electrical spec pages directly. The baud-rate math above is standard but not cited this session.
- No controlled lab measurement of BLE-MIDI latency on iOS or macOS in 2026. iOS/macOS have supported BLE-MIDI natively since iOS 8 / OS X Yosemite [UNSOURCED]. Android supports it since 6.0 [UNSOURCED].

## 3. Latency perception thresholds

### Takeaway
Design target: no more than 10 ms total action-to-sound latency with jitter around 1 ms or less. 20 ms, or 10 ms with ±3 ms jitter, measurably degrades performance. USB-MIDI plus a well-tuned soft-synth buffer meets this. BLE-MIDI plus a soft-synth often does not, and an onboard synth can.

### Cited Findings
- McPherson, Jack and Moro, "Action-Sound Latency: Are Our Tools Fast Enough?" (NIME 2016), tested many maker and computer configurations. Almost none met the commonly accepted latency and jitter guidelines. The paper calls the 10 ms figure from Wessel and Wright "perhaps the most common" guideline. — [NIME 2016 proceedings](https://nime.org/proc/nime2016_mcpherson/)
- Jack, Stockman and McPherson (Audio Mostly 2016) compared 0 ms, 10 ms, 20 ms and 10 ±3 ms jitter on a percussive instrument. 10 ms without jitter was acceptable. 20 ms and 10 ±3 ms "significantly degraded" the performer experience. — summarized from search of [QMUL/instrumentslab repository](https://qmro.qmul.ac.uk/xmlui/bitstream/handle/123456789/44614/Jack%20Action-sound%20Latency%202018%20Accepted.pdf?sequence=1) and [DOI 10.1145/2986416.2986428](https://www.doi.org/10.1145/2986416.2986428). The PDF text could not be extracted, so the details come from a search summary.
- Wessel and Wright, "Problems and Prospects for Intimate Musical Control of Computers", Computer Music Journal 26(3):11-22, 2002; earlier version NIME 2001. Its design criteria include "minimal and low variance latency". — [OSC.org listing](https://opensoundcontrol.stanford.edu/publications/2002-Problems-and-Prospects-for-Intimate-Musical-Control-of-Computers.html)
- A 2004 CNMAT latency paper restates the goal of 10 ms with about 1 ms jitter. It also cites ensemble-timing deterioration at about 20 ms one-way latency. — [CNMAT 2004 latency measurements](https://www.cnmat.berkeley.edu/sites/default/files/attachments/2004_audio-and-gesture-latency-measurements-on-linux-and-osx.pdf)

### Inferences
- **Example budget:** sensor scan 1 ms, filtering 1-2 ms, USB 1 ms, DAW buffer 128 samples at 48 kHz (2.7 ms ×2 for in+out [UNSOURCED arithmetic]). Total about 7-9 ms, which meets the target. The same chain over BLE adds 7.5-15 ms and lands at 15-25 ms, at or past the degradation threshold.
- Wind players are probably somewhat tolerant of onset latency, because acoustic wind instruments have attack transients of tens of ms [UNSOURCED]. However, breath-to-volume tracking latency is felt continuously. No wind-specific study was found.

### Gaps
- Lago & Kon, "The quest for low latency" (ICMC 2004): could not locate or verify its figures.
- Wessel & Wright's exact "10 ms / ±1 ms jitter" wording was not verified from the primary PDF, only through secondary sources.
- No study found specific to wind or breath controllers.

## 4. Optional onboard synth (I2S DAC/amp, headphone)

### Takeaway
An onboard synth is feasible on the ESP32-S3: dual-core 240 MHz with PSRAM [UNSOURCED specs], driving a cheap I2S DAC. This is the only path that gets wireless-free, sub-10 ms "practice mode" sound. Source-verified data on DAC parts was not gathered this session. Everything below is training knowledge to verify.

### Cited Findings
- No sources fetched this session on DAC parts (budget limit).

### Inferences
All [UNSOURCED, verify against TI/Maxim/NXP datasheets]:
- **PCM5102A** (TI): I2S stereo DAC with a 2.1 Vrms line-level ground-centred output. Needs no MCLK, because its internal PLL works from BCK. A small headphone amp after it (TPA6132A2 or similar) is the usual headphone path. Commonly available on LCSC.
- **MAX98357A** (Maxim/ADI): I2S mono class-D amp, about 3 W into 4 Ω. Speaker only, not suitable for headphones.
- **UDA1334A** (NXP): I2S stereo DAC with a line out that can weakly drive headphones. NXP status may be NRND.
- **Feasibility:** ESP32 Arduino synth libraries (Mozzi, ESP32 Synth, Faust-generated DSP) run 1-4 voice virtual-analog or wavetable synths at 44.1/48 kHz on an S3. A monophonic EWI voice is light work. Run audio on core 1 and BLE/USB on core 0.

### Gaps
- Not sourced: DAC output specs, LCSC stock, ESP32-S3 synth CPU benchmarks. Needs a follow-up pass.

## 5. Power: charger, USB-C sink, regulator, fuel gauge, battery size

### Takeaway
Use a power-path charger so the instrument plays normally while plugged in and charging still terminates correctly. TI BQ25185 (standalone, 1 A, power-path, 4 µA Iq) is the best-matched part found. TP4056 and MCP73831 without extra load-sharing parts are a known pitfall. Pair it with:
- 5.1 kΩ CC pull-downs for a USB-C sink
- a low-dropout 3.3 V LDO or buck-boost sized for the S3's RF peaks of about 300+ mA
- MAX17048 fuel gauge
- 1000-2000 mAh single cell for 8+ h

### Cited Findings
- **BQ25185:**
  - Single-cell, 1 A standalone linear charger with power-path management: it powers SYS and charges the battery at the same time.
  - SYS is regulated at 4.5 V. The battery FET is 115 mΩ, with up to 3.125 A discharge.
  - Input 3.0-18 V (25 V tolerant). Input current limit selectable 100/500/1100 mA. VINDPM and DPPM handle weak adapters.
  - Battery-only Iq about 4 µA. Supports Li-ion, Li-poly and LiFePO4. 10-pin WSON. Resistor-configured; the BQ25186 is the I2C variant. Datasheet SLUSF65A, Jan 2026.
  - Source: [TI BQ25185 product page](https://www.ti.com/product/BQ25185); [datasheet](https://www.ti.com/document-viewer/lit/html/SLUSF65)
- **TP4056 / MCP73831 with a load on the battery:** the load current confuses termination, so the charger may never terminate. The usual fix is a P-MOSFET plus Schottky load-sharing circuit (about 3 parts). — [Zak Kemble, Li charger with load sharing](https://blog.zakkemble.net/a-lithium-battery-charger-with-load-sharing/); [best-microcontroller-projects TP4056 part 2](https://www.best-microcontroller-projects.com/tp4056-page2.html)
- MCP73831 STAT can be driven to 5 V, which exceeds 3.3 V GPIO limits. Use the MCP73832 or a divider. — [Zak Kemble](https://blog.zakkemble.net/a-lithium-battery-charger-with-load-sharing/)
- Microchip MCP73871 integrates load sharing and gives the system load priority over charge current (VPCC). — [Microchip MCP73871 docs](https://onlinedocs.microchip.com/oxy/GUID-C6E38B72-C221-4B07-9F6D-CFD13054F19A-en-US-1/GUID-6741FC5B-46C7-481D-B635-739D3C66330E.html)
- **ESP32-S3 current:**
  - A third-party table based on the datasheet lists 340 mA peak for Wi-Fi TX at 802.11b, 1 Mbps, +21 dBm, and 291 mA at 802.11g, 54 Mbps, +19 dBm. — [Deneyap Kart S3 power consumption](https://deneyapkart.org/en/docs/guc-tuketimi-esp32-s3)
  - A user measured BLE activity on an S3 board at 85-125 mA. — [esp32.com forum](https://esp32.com/viewtopic.php?p=113049)
  - Espressif says to take per-mode figures from the datasheet's Current Consumption section. — [ESP-IDF current measurement guide](https://docs.espressif.com/projects/esp-idf/en/v5.2.3/esp32s3/api-guides/current-consumption-measurement-modules.html)

### Inferences
- **Battery size:** assume an average of about 60-100 mA with BLE connected, the CPU at 80-160 MHz, MPR121, sensor, and a small OLED [UNSOURCED estimate, partly anchored on the 85-125 mA BLE measurement above]. At that draw:
  - 8 h needs 500-800 mAh, plus about 30% derating, so **1000-1500 mAh**.
  - With an onboard synth and headphone amp, plan **about 2000 mAh** (an 18650 at about 2500-3500 mAh fits many EWI bodies [UNSOURCED]).
  - Disable Wi-Fi entirely and use BLE only.
- **Regulator:** a Li-ion cell runs 3.0-4.2 V and BQ25185 SYS can be up to 4.5 V.
  - **LDO:** a 3.3 V LDO with about 500 mA rating and dropout under 200 mV is simplest and quietest, which helps the ADC and audio. It drops out when the battery falls below about 3.5 V, wasting the last ~10-15% of capacity [UNSOURCED].
  - **Buck-boost:** a TPS63020/TPS63802-class part uses the full range but adds switching noise near the breath ADC and audio [UNSOURCED part examples].
  - **Recommendation:** an LDO (e.g. AP2112K-3.3 600 mA, ME6211, or TLV75533 [UNSOURCED]) unless the runtime spec forces a buck-boost.
- **USB-C sink:** 5.1 kΩ Rd on each of CC1 and CC2 (separate resistors, not shared) advertises a 5 V sink per the USB Type-C spec [UNSOURCED this session; standard]. Add ESD protection such as a USBLC6-2 on D+/D- [UNSOURCED].
- **Fuel gauge:** MAX17048 (ModelGauge, I2C, no sense resistor, about 3 µA hibernate [UNSOURCED]) gives the percentage on the OLED. Cheaper option: a divider on an ADC pin with a FET switch, but the S3 ADC error found above makes that coarse.
- **Plugged-in play:** with BQ25185 power-path, SYS runs from VBUS and the battery charges with what is left (DPPM). The instrument keeps working on a flat battery once plugged in. A USB host port gives 500 mA, so set ILIM to 500 mA and the charge current to about 300-500 mA.

### Gaps
- No JLCPCB/LCSC stock or price check for BQ25185, MCP73831, TP4056 or MAX17048. BQ25185 LCSC availability is unconfirmed; TI new parts are sometimes thin on LCSC. Fallback if BQ25185 is unavailable: MCP73871 or BQ24075 (both power-path).
- BQ24075 specs not fetched. From training: 1.5 A, power-path, 5.5 V SYS clamp [UNSOURCED].
- Official ESP32-S3 datasheet current table not fetched directly. The 340 mA comes from a third party.
