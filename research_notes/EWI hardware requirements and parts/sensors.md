# EWI Sensors: Breath, Bite/Lip, and Key Sensing

Research date: 2026-12-15. Unit conversions used below (standard physics, not sourced): 1 cmH2O = 0.0981 kPa; 1 kPa = 10.2 cmH2O = 4.01 inH2O; 1 psi = 6.895 kPa.

## 1. Human breath pressure physiology (soft to fortissimo, max to survive)

### Takeaway
Professional reed players use roughly 15-80 cmH2O (about 1.5-7.8 kPa) on alto sax. Oboe reaches about 124 cmH2O (about 12.2 kPa). A breath sensor should resolve fine control across 0 to about 8 kPa, and survive at least about 15-20 kPa (inferred margin, not a sourced figure).

### Cited Findings
- Fuks & Sundberg measured blowing pressure in professional oboe, bassoon, clarinet, and alto sax players. Variation with loudness and pitch was systematic but differed by instrument. — [KTH, Fuks & Sundberg, Blowing pressures in reed woodwind instruments](https://www.speech.kth.se/music/publications/leofuks/thesis/paper1/ifuks4.html); also in [IOA proceedings PDF](https://www.ioa.org.uk/system/files/proceedings/leonardo_fuks_and_johan_sundberg_blowing_pressures_in_reed_woodwinds.pdf)
- **Alto sax:** text range for player Sx1 is 15-80 cmH2O (about 1.5-7.8 kPa). The pp means are 20 cmH2O (Sx1) and 18 cmH2O (Sx2). The ff means are 61 cmH2O (Sx1, G4) and 54 cmH2O (Sx2, Bb4). Player Sx2 peaked at 55 cmH2O. Pressure rises slightly with pitch in the lowest octave, then falls with pitch above it. Two players were tested on a C4-C6 scale. — [KTH, Fuks & Sundberg](https://www.speech.kth.se/music/publications/leofuks/thesis/paper1/ifuks4.html)
- **Clarinet:** 20-55 cmH2O in the text. The ff mean reaches 65 cmH2O (Cl1, Eb3). The pp-mp-mf steps are only 3-9 cmH2O apart. — [same](https://www.speech.kth.se/music/publications/leofuks/thesis/paper1/ifuks4.html)
- **Oboe:** 35-95 cmH2O (Ob1) and 41-124 cmH2O (Ob2). Pressure rises with both loudness and pitch. **Bassoon:** 12-90 cmH2O (Bn1). — [same](https://www.speech.kth.se/music/publications/leofuks/thesis/paper1/ifuks4.html)
- Note: the text ranges and the table means in that paper do not always match. The text ranges likely reflect individual takes. — [same](https://www.speech.kth.se/music/publications/leofuks/thesis/paper1/ifuks4.html)
- Sax mouth pressure is "a few kPa", or a few percent of an atmosphere. — [UNSW, Saxophone acoustics: an introduction](https://newt.phys.unsw.edu.au/jw/saxacoustics.html)
- A secondary source citing Fuks & Sundberg 1999 says clarinet pressure is 2-3 kPa for soft tone and 4-4.5 kPa for loud tone. It also says about 10 kPa (high loud oboe or bassoon) causes significant physiological strain. — search-result snippet of a French-language source. The original was not retrieved, so treat this as secondary.

### Inferences
- In kPa, the alto sax working span is about 1.5-7.8 kPa. A 0-10 kPa sensor covers all reed data except oboe ff. A 0-4 kPa sensor (such as the MP3V5004) clips above about 40 cmH2O, which is below sax ff.
- Commercial EWIs use a low-resistance mouthpiece with a leak, so real EWI mouth pressures are probably lower than reed-instrument pressures. The NuEVI's 3.92 kPa full-scale sensor suggests this. No measured EWI mouth-pressure data was found.
- Survival requirement: human max expiratory mouth pressure is well above 12 kPa. The sensor's proof/overpressure rating, not its range, should cover a hard blow or a bite on the tube. Take this from each datasheet's proof-pressure line.

### Gaps
- No sourced maximum human expiratory pressure (MEP) figure was retrieved. Respiratory-physiology literature has it, typically quoted around 100+ cmH2O for adults. This is unverified, so do not cite it without a source.
- No measured pressure data for an EWI mouthpiece with a bleed hole was found.
- The Fletcher papers (ANU/UNSW PDFs) were found but not read.

## 2. Breath sensing approaches (gauge with bleed, flow, mic)

### Takeaway
Shipping EWIs (Akai EWI5000, NuEVI) use a piezoresistive gauge pressure sensor in the mouthpiece. Flow sensors and microphones are possible alternatives, but no sourced EWI uses them.

### Cited Findings
- The NuEVI R2 breath sensor is "closed-type", using an NXP MP3V5004GP piezoresistive transducer, 0-3.92 kPa. — [Berglund Instruments NuEVI page](https://berglundinstruments.com/nuevi/)
- The NuEVI Hackaday component list also names the Freescale MP3V5004GP. — [Hackaday.io NuEVI project](https://hackaday.io/project/25756-nuevi-diy-evi-style-wind-controller)
- Akai EWI5000: the player holds the mouthpiece lightly between the lips and exhales. Breath passes out both sides of the mouth, and an air-pressure sensor detects the wind pressure. The default output is MIDI Breath CC. — [Akai EWI5000 manual (ManualsLib)](https://www.manualslib.com/manual/1595204/Akai-Ewi5000.html)
- A DIY breath controller (NITHbreathSensor) uses an MPX5010DP with an Arduino. — [NITHbreathSensor 5010DP](https://neeqstock.notion.site/NITHbreathSensor-5010DP-b23a43406b4d432d974a42bbe0f63695)
- Sensirion SDP3x/SDP8xx are differential sensors that can measure flow across a restriction. The ranges are ±500 Pa (SDP31) and ±125 Pa (SDP32). — [Sensirion SDP31 catalog](https://sensirion.com/products/catalog/SDP31); [SDP810-500Pa](https://sensirion.com/products/catalog/SDP810-500Pa)

### Inferences
- A gauge sensor in a closed tube or a small-leak tube is simplest and proven. Mouth pressure maps directly to breath CC. A bleed hole keeps air flowing so the player feels resistance and moisture does not stall in the tube.
- A flow sensor (SDP31 across an orifice) measures airflow, not pressure. Its ±500 Pa range is about 5 cmH2O, far below mouth pressure. It works only if placed across a restriction that drops a small fraction of the pressure. This adds mechanical design risk.
- A microphone reads noise or turbulence, not steady pressure. It is poor for sustained notes. No source was found, so this is engineering judgment only.
- Condensation and saliva: keep the sensor port above or away from the mouthpiece and use a drain or bleed path. A media-isolated part such as the LPS33HW (gel-filled, water-resistant) tolerates moisture better. No EWI-specific source was found.

### Gaps
- No public Akai or Roland service notes naming their breath-sensor part were found.
- No sourced study on saliva or condensation effects on EWI sensors was found.

## 3. Candidate pressure sensors

### Takeaway
For a 3.3 V ESP32-S3 design, the most direct choice is the MP3V5004GP (0-3.92 kPa, 3 V analog, used by NuEVI). It may clip at loud playing. Digital alternatives with more range: Honeywell ABP2 (I2C/SPI, 3.3 V) and TE MS4525DO (I2C, 3.3 V, 1 psi = 6.9 kPa, 0.5 ms update). The 5 V NXP parts (MPX5010, MPXV7002, MPXV5004) need 5 V supply and level scaling.

### Cited Findings
**MP3V5004GP (NXP, now also listed by ST)**
- Range 0-3.92 kPa gauge, output 0.6-3.0 V, sensitivity 600 mV/kPa, 8-SMD side port, 3.17 mm tube. — [DigiKey MX listing](https://www.digikey.com.mx/en/products/detail/nxp-usa-inc/MP3V5004GP/2186181); [element14](https://au.element14.com/nxp/mp3v5004gp/pressure-sensor-0-3-92kpa-gauge/dp/2776056)
- Supply: datasheet characteristics are specified at VS = 3.0 V. Listings give 2.7-3.3 V, and element14 gives a 3.3 V max. Accuracy about ±2.5%. Temperature-compensated 10-60 °C. — [JLCPCB C3253855](https://jlcpcb.com/partdetail/MP3V5004GP/C3253855); [element14](https://au.element14.com/nxp/mp3v5004gp/pressure-sensor-0-3-92kpa-gauge/dp/2776056)
- ST now hosts a product page for MP3V5004GP. — [st.com MP3V5004GP](https://www.st.com/en/mems-and-sensors/mp3v5004gp.html)
- LCSC/JLC part number C3253855. — [LCSC](https://lcsc.com/product-detail/Pressure-Sensors_NXP-Semicon-MP3V5004GP_C3253855.html)

**MPX5010 / MPXV5010 (NXP)**
- 0-10 kPa integrated, temperature-compensated sensor. The datasheet is Rev. 14, May 2024. — [NXP MPXx5010 block diagram](https://www.nxp.com/assets/block-diagram/en/MPXx5010.pdf); [LCSC datasheet C783034](https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2405281457_NXP-Semicon-MPX5010DP_C783034.pdf)
- 5 V part. Supply, sensitivity, and response time were not extracted because the datasheet fetch failed. Widely recalled values: 4.75-5.25 V, 450 mV/kPa, 1 ms response. **Unverified in this session.**

**MPXV7002DP, MPXV5004 (NXP)**
- The datasheet URLs on nxp.com returned 404. No specs were sourced. Known from general knowledge only: both are 5 V analog parts. **Unverified.**

**Honeywell ABP2**
- Supply 3.3 V (3.0-3.6 V range) in the datasheet operating table. Outputs are 24-bit I2C or SPI, or ratiometric analog, with supply options from 3.0 to 5.25 V. A 160 mbar (16 kPa) and a 1 psi variant exist. — [Honeywell ABP2 datasheet (RS copy)](https://docs.rs-online.com/578f/A700000015334102.pdf); [Honeywell ABP2 product page](https://automation.honeywell.com/us/en/products/sensing-solutions/sensors/pressure-sensors/board-mount-pressure-amplified/basic-abp2-series-board-mount-pressure-sensor); [RS 160 mbar listing](https://uk.rs-online.com/web/p/pressure-sensors/0736607)
- Response time and overpressure for low-range variants were **not sourced**.

**TE MS4525DO**
- Ranges 1, 2, 5, 15, 30, 50, 100, 150 psi (the 001 code means 1 psi, about 6.9 kPa). Supply 3.3 or 5.0 V. Interface I2C or SPI, 14-bit, I2C address 0x28. Update time 0.5 ms. Start time to data ready 8.4 ms. — [TE MS4525DO datasheet (Mouser)](https://www.mouser.com/datasheet/2/418/MS4525DO-710170.pdf)
- Operating temperature differs by source: -25 to 105 °C vs -10 to +85 °C. — [same](https://www.mouser.com/datasheet/2/418/MS4525DO-710170.pdf)

**Sensirion SDP31 / SDP810**
- SDP31 ±500 Pa, SDP32 ±125 Pa, digital I2C. SDP810 comes in 500 Pa and 125 Pa variants with I2C or analog output. The SEK-SDP31 kit supply is 2.7-5.5 V. — [Sensirion SDP31](https://sensirion.com/products/catalog/SDP31); [SEK-SDP31](https://sensirion.com/products/catalog/SEK-SDP31); [SDP810-500Pa](https://sensirion.com/products/catalog/SDP810-500Pa)
- One distributor lists SDP31-500PA as unavailable or no longer stocked. — search snippet (distributor not identified), so verify stock.
- SDP810-125Pa overload max is 1 bar. — [RS 1331912](https://uk.rs-online.com/web/p/pressure-sensor-ics/1331912)

**ST LPS33HW (water-resistant barometer)**
- 260-1260 hPa absolute, 24-bit output, water-resistant package (the datasheet says "water-resistant", not "waterproof"). — [LPS33HW datasheet (SparkFun copy)](https://cdn.sparkfun.com/assets/8/5/a/d/e/LPS33HW.pdf); [All About Circuits](https://www.allaboutcircuits.com/news/piezoresistve-miniature-MEMS-water-resistant-barometer-STmicroelectronics/)
- ODR 1-75 Hz (Adafruit listing, not confirmed against the ST datasheet). Overload max is 2000 kPa. — [Pimoroni/Adafruit](https://shop.pimoroni.com/products/adafruit-lps33hw-water-resistant-pressure-sensor-stemma-qt); [RS 2333014](https://sg.rs-online.com/web/p/pressure-sensor-ics/2333014)

### Inferences
- **3.3 V native:** MP3V5004GP, ABP2 (3.3 V variants), MS4525DO (3.3 V variant), SDP31/SDP810, and LPS33HW. **5 V only:** MPX5010, MPXV7002, MPXV5004. These need a 5 V rail and a divider into the ESP32 ADC.
- Barometers (LPS33HW, BMP585, LPS22HB) measure absolute pressure. They must subtract ambient pressure, and a 75 Hz max ODR gives about 13 ms latency. That is marginal for breath articulation; MS4525DO updates in 0.5 ms. The LPS33HW's range does cover about +26 kPa over sea level, and its moisture resistance is a real plus.
- Range choice: for a sax-like feel with a bleed, a 0-1 psi (6.9 kPa) or 0-10 kPa range gives headroom over the 3.92 kPa MP3V5004. Following NuEVI, MP3V5004 is proven adequate for an EWI-style low-resistance mouthpiece.
- The ESP32-S3 ADC is noisy and nonlinear near its rails. A digital sensor (MS4525DO, ABP2) avoids that problem.

### Gaps
- Not sourced: prices and current stock for all parts. No DigiKey/Mouser/LCSC stock was pulled.
- Not sourced: specs for BMP388, BMP585, and LPS22HB.
- Not sourced: response time and noise for MP3V5004GP and ABP2.
- Not sourced: datasheet values for MPXV7002DP, MPXV5004, and MPX5010 (fetches failed).
- Lifecycle: NXP's MEMS pressure line now appears on st.com, which suggests an ownership transfer. Confirm the ordering MPN and lifecycle at the distributor. No NRND notice was found for MP3V5004GP.

## 4. Bite and lip sensors

### Takeaway
Commercial and DIY EWIs include a bite sensor in the mouthpiece (Akai: vibrato; NuEVI: portamento) and a lip sensor (NuEVI: mod wheel/CC). The sensing method was not documented in any retrieved source.

### Cited Findings
- EWI5000 bite sensor: by default, biting sends a vibrato "blip" (pitch up-down). It is assignable to modulation. The manual warns that biting too hard can damage the vibrato sensor. — [Akai EWI5000 manual (ManualsLib)](https://www.manualslib.com/manual/1595204/Akai-Ewi5000.html?page=17)
- NuEVI R2: the bite sensor controls portamento, and the lip sensor is an extra controller for mod wheel or foot-pedal CC. The page does not state the sensing type. — [Berglund NuEVI](https://berglundinstruments.com/nuevi/)

### Inferences
- The damage warning implies a mechanical or deformable element under the bite area, not a pure capacitive pad. This is inference.
- Candidate approaches (engineering judgment, unsourced): a capacitive pad behind a flexible mouthpiece wall (reuses touch channels and has no moving parts), an FSR under silicone (cheap, but drifts and has hysteresis), a hall sensor plus magnet on a flex (stable, contactless), or a second pressure sensor on a sealed bite bladder.

### Gaps
- No source confirms the NuEVI or NuRAD bite/lip sensing method. The answer is likely in the NuEVI GitHub `hardware` folder, which was not read: [GitHub Trasselfrisyr/NuEVI](https://github.com/Trasselfrisyr/NuEVI).
- No source confirms the Akai or Roland bite sensor type.

## 5. Key sensing: capacitive controllers vs ESP32-S3 native touch vs mechanical

### Takeaway
Use the ESP32-S3 native touch for key sensing. It has 14 channels, hardware waterproof (shield and guard) support, and a measurement time of about 1 ms per channel. The MPR121 used by NuEVI is listed by NXP as "no longer manufactured", so avoid it for new designs. If more channels are needed, add an Azoteq IQS7222 or Microchip CAP1188. Their latency figures were not sourced.

### Cited Findings
- ESP32-S3 uses touch sensor version 2. It supports a hardware filter, benchmark, waterproofing, proximity sensing, and sleep wake-up. — [ESP-IDF v5.5 ESP32-S3 cap touch docs](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32s3/api-reference/peripherals/cap_touch_sens.html)
- Channels: 14 physical channels. CH0 is an internal de-noise channel, and the shield sensor is tied to channel 14. Waterproof layout uses a grid-style shield pad and a ring-style guard pad. — [ESP-IDF docs](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32s3/api-reference/peripherals/cap_touch_sens.html); [ESP-IDF v5.3 touch_pad](https://docs.espressif.com/projects/esp-idf/en/v5.3.1/esp32s3/api-reference/peripherals/touch_pad.html)
- Timing: the sampling clock is 8 MHz. Espressif suggests about 1 ms per measurement (raw value about 8000). The idle interval is set separately from the RTC slow clock. Idle channels set to high-Z increase sensitivity; set to ground, they increase stability. Frequency hopping is not supported on the S3. — [ESP-IDF docs](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32s3/api-reference/peripherals/cap_touch_sens.html)
- MPR121: 12 electrodes. Sample period 16 ms for all twelve electrodes, response time 64 ms, 29 µA average. Sample period is configurable from 1-128 ms. — [NXP MPR121 fact sheet](https://www.nxp.jp/docs/en/fact-sheet/MPR121FS.pdf)
- MPR121 status: the NXP product page is under a "no-longer-manufactured" path, and the KITMPR121EVM is discontinued or obsolete. — [NXP MPR121 page](https://www.nxp.com/pages/proximity-capacitive-touch-sensor-controller:MPR121); [NXP KITMPR121EVM](https://www.nxp.com/design/design-center/development-boards-and-designs/KITMPR121EVM)
- NuEVI R2 key and roller sensing: "Capacitive, using built in Teensy cap touch sense and the MPR121 chip." — [Berglund NuEVI](https://berglundinstruments.com/nuevi/)
- Akai EWI5000 has 13 capacitive touch note keys. The manual says dry hands can make keys unresponsive. — [Akai EWI5000 manual](https://www.manualslib.com/manual/1595204/Akai-Ewi5000.html); [Wikipedia EWI](https://wikipedia.com/wiki/EWI_(musical_instrument))
- CAP1188 cycle timing is set by averaging and the programmed cycle time. If averaging finishes early, the device sleeps for the rest of the cycle. Microchip AN2213 covers sampling and cycle timing. — [Adafruit CAP1188 driver docs](https://docs.circuitpython.org/projects/cap1188/en/latest/api.html); [Microchip AN2213](https://www.microchip.com/en-us/application-notes/an2213)
- The Azoteq IQS7222A/B/C/D datasheets are current (IQS7222A v1.8). — [Azoteq IQS7222A datasheet](https://www.azoteq.com/images/stories/pdf/IQS7222A_Datasheet_v1.8.pdf)
- A forum user suggests the Cypress CY8CMBR3002 as an MPR121 replacement, with about 120 ms response. — search snippet, forum not identified, so treat as weak.

### Inferences
- Channel budget: a sax-style key layout needs about 20-25 keys (inferred from typical sax keywork, not sourced). The S3 provides 13 usable touch pads after the shield pad, so a second controller or a key matrix is likely needed.
- Latency: at about 1 ms per channel × 13 channels, a full S3 scan takes about 13 ms. Firmware can shorten the per-channel time to trade noise for speed. MPR121's 64 ms response is slow for fast fingering, which suggests NuEVI tuned its registers. This is unverified.
- Moisture and sweat: use the S3 waterproof shield/guard. Dry-hand issues (per Akai) argue for a ground reference such as a thumb rest or body contact.
- Mechanical alternatives (unsourced): tactile switches give 0 ms sensing plus debounce (about 5 ms), with no moisture drift, but add travel, noise, and wear. Hall-effect keys (magnet plus a DRV5032-class switch) are contactless and immune to sweat, at more BOM and mechanics cost.

### Gaps
- Not sourced: CAP1188 and CAP1214 cycle-time numbers, IQS7222 report rate, and TTP229 specs.
- Not sourced: electrode design numbers (pad size, spacing, guard width). Microchip AN2213, the NXP "MPR121 design guidelines" ([NXP community PDF](https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/sensors/2732/1/MPR121%20design%20guidelines.pdf)), and Espressif's touch sensor application note are the sources to read next.
- Not sourced: lifecycle status of CAP1188 and TTP229.
- Not sourced: prices and stock for any touch controller.
- Source error noted: one search summary claimed the NuEVI is made by "Expressive E". That is wrong. The NuEVI is sold by Berglund Instruments ([Berglund NuEVI](https://berglundinstruments.com/nuevi/)), and the claim was disregarded.
