# Commercial and open-source EWI spec benchmark (as of Dec 2026)

Legend: "UNSOURCED" = widely reported or from general knowledge, but not confirmed against a source in this session. Verify before treating it as a requirement. Retailer pages are secondary sources. Roland and Yamaha spec pages returned HTTP 403 or 404 for some models, so some figures come through retailer or Roland support pages instead.

## Master comparison table

| Instrument | Status | Keys / touch type | Fingerings | Octave mech. / range | Expression sensors | Outputs | Power / life | Size / weight | Price (USD) |
|---|---|---|---|---|---|---|---|---|---|
| Akai EWI5000 | Sold through retail 2026 (release 2014) [1] | 13 capacitive note keys [1] | EWI, sax, flute, oboe, EVI (UNSOURCED for 5000; 4000s list in [6]) | 8 rollers, about 8 oct [7] | Breath pressure + bite (UNSOURCED for 5000); pitch-bend and glide plates (UNSOURCED) | Built-in synth; 2.4 GHz wireless **audio** (not wireless MIDI) [1][12]; USB-MIDI, line, headphone (UNSOURCED) | Li-ion, up to 6 h, USB charging [1] | 2.4 x 26.6 x 1.7 in, 0.90 kg; receiver 0.13 kg [1] | about $1,000 (UNSOURCED) |
| Akai EWI Solo | Current [2] | 14 note keys [2] | Sax, flute, oboe, EVI, EWI [2] | 5 oct [2] | Breath (type UNSOURCED); bite (UNSOURCED) | 200 sounds, built-in speaker, USB, 1/4 in line, 1/8 in headphone, 1/8 in aux in [2] | Li-ion, 12+ h, charges over USB [2] | 811.9 g [2] | $549 at GC and B&H; about $384 at Thomann [2] |
| Akai EWI USB | Discontinued per retailers [6] | 13 touch note keys [6] | EWI, sax, flute, oboe, EVI (UNSOURCED) | 2 moving + 2 fixed roller sensors, 5 oct [6][7] | Air pressure + bite [6] | USB-MIDI only. No internal sounds; cannot send program change [6][7] | USB bus power (UNSOURCED) | UNSOURCED | was about $300 (UNSOURCED) |
| Akai EWI4000s | Discontinued [6] | Touch note keys [6] | EWI, sax, flute, oboe, EVI, EVI reversed [6] | 8 rollers, about 8 oct [7] | Air-pressure breath. Manual spec table lists no bite, but the bite sensor is widely reported, a conflict [6] | Internal synth, MIDI DIN + USB (UNSOURCED) | 4 x AA (UNSOURCED) | UNSOURCED | was about $800 (UNSOURCED) |
| Yamaha YDS-150 | Current (UNSOURCED) | Mechanical sax keys, incl. high F#, front F, low A [3] | Sax only [3] | Sax octave key (UNSOURCED) | Breath only. No bite or lip (UNSOURCED) | 73 voices (56 sax), speaker, headphone, AUX IN, micro USB [3] | 4 x AAA or USB; 4.5 W on USB [3, third-party]. Battery life NOT FOUND | 110 x 699 x 103 mm, about 1.0 kg without batteries [3] | about $1,000-1,100 (UNSOURCED) |
| Yamaha WX5 | Discontinued [8] | 16 note keys incl. 2 assignable high keys. Mechanical (UNSOURCED; Yamaha lists "Touch Sensitivity: Yes") [8] | Sax / flute variants (UNSOURCED) | 4 octave keys, 7-octave control range [8] | Wind + **lip** sensor; pitch-bend wheel [8] | MIDI OUT (DIN), WX OUT (to VL70-m), DC IN; Ch 1-16 [8] | 6 x AA (SUM-4) or PA-3B adaptor, or power from tone generator [8] | 62 x 70 x 611 mm, 520 g without batteries [8] | n/a (used) |
| Yamaha WX7 | Discontinued (1987) (UNSOURCED) | Mechanical (UNSOURCED) | Sax (UNSOURCED) | Octave keys (UNSOURCED) | Wind + lip (UNSOURCED) | WX / MIDI (UNSOURCED) | UNSOURCED | UNSOURCED | n/a |
| Roland AE-30 Aerophone Pro | Current [4] | Sax-layout keys (UNSOURCED detail) | Sax, recorder, flute, EWI-like modes (UNSOURCED) | Octave keys + thumb lever (UNSOURCED) | Breath + bite; extra controllers (UNSOURCED detail) | ZEN-Core synth; BLE-MIDI (UNSOURCED for AE-30); USB (UNSOURCED) | 6 x AA NiMH (HR6), about 6 h at 1,900 mAh; 915 mA draw; 5.7 V adaptor [4] | 133 x 84 x 687 mm (one Roland page says 867, likely a typo); 1,140 g with batteries [4] | about $1,500 (UNSOURCED) |
| Roland AE-20 | Current [5] | Sax-compatible keys; octave keys; thumb lever [5] | Sax plus others (UNSOURCED) | Octave keys [5] | Breath + bite [5] | ZEN-Core SuperNATURAL; 2 x 1.5 W speakers; stereo mini phones; 1/4 in out; USB-C audio + MIDI; BT 4.2 A2DP + BLE-MIDI [5] | 6 x AA NiMH, about 6 h at 1,900 mAh; 900 mA; DC 5.7 V. Alkaline not allowed [5] | 133 x 84 x 632 mm, 1,100 g with batteries [5] | about $900-1,000 (UNSOURCED) |
| Roland AE-10 | Superseded by AE-20 (UNSOURCED) | Sax keys (UNSOURCED) | Sax, recorder, flute, EWI (UNSOURCED) | Octave keys (UNSOURCED) | Breath + bite (UNSOURCED) | SuperNATURAL, speaker, USB-MIDI, no BT (UNSOURCED) | 6 x AA (UNSOURCED) | UNSOURCED | UNSOURCED |
| Roland Aerophone Mini (AE-01) | Current (UNSOURCED) | Recorder-type layout [9] | Recorder, sax, flute (UNSOURCED) | Octave keys [9] | Breath only [9] | 6-tone PCM + reverb; stereo mini phones/out; USB micro-B (power) [9] | 4 x AA NiMH, about 10 h at 1,900 mAh. Alkaline not allowed [9] | 43 x 76 x 444 mm, 500 g [9] | about $330 (UNSOURCED) |
| Berglund NuEVI R2 | Current, waitlist [10][11] | Capacitive (MPR121), Teensy 3.2 [13] | EVI (trumpet-valve style) | Rollers (UNSOURCED count) | Breath; **PneuBite** (pneumatic bite); thumb-pad extra controller [11]. Lip/PB plates UNSOURCED | USB-MIDI [13]; WL model adds Panda MidiBeam wireless MIDI [11]; CV (UNSOURCED) | LiPo system [11] | UNSOURCED; SS keys and rollers [11] | $1,545 std; $1,745 WL; +$30 alt mouthpiece kit [11] |
| Berglund NuRAD | Current, waitlist [10][11] | Capacitive, EWI-style (UNSOURCED detail) | EWI / sax-ish (UNSOURCED) | Rollers (UNSOURCED) | Breath, bite, lip, PB (UNSOURCED) | USB-MIDI, optional wireless MIDI [11]; CV (UNSOURCED) | AAA, or LiPo option [11] | UNSOURCED | $1,595 AAA; $1,645 LiPo; $1,845 LiPo + wireless [11] |
| Odisei Travel Sax 2 | Current [14] | Sax keys, touch type UNSOURCED | Sax | UNSOURCED | Breath (type UNSOURCED) | Speaker, 3.5 mm phones, USB-C, BT 5.0 MIDI + audio; 50+ sounds via app [14] | 1,500 mAh LiPo, up to 6 h [14] | 23 cm long; 335 g (some colour listings say 450 g) [14] | about $400-500 (UNSOURCED) |
| Aodyo Sylphyo | Current (UNSOURCED) | Capacitive (UNSOURCED) | 40+ fingerings incl. recorder, clarinet, flute, sax [15] | UNSOURCED | Breath + motion/tilt and slider (UNSOURCED) | Wireless to "Link" receiver (240 g) giving audio + MIDI ports [15]; USB | 2,400 mAh Li, up to 6 h, USB charging [15] | 395 g [15] | NOT FOUND |

## Key/fingering system per instrument

### Takeaway
The market splits three ways. Capacitive touch keys with octave rollers (Akai, Berglund) give a 5-8 octave range. Mechanical sax-layout keys with octave keys (Yamaha YDS/WX, Roland AE-20/30, Travel Sax) suit sax players. Recorder-style layouts (Aerophone Mini, Sylphyo) target beginners. Multi-fingering modes are standard on all but the YDS-150.

### Cited Findings
- EWI5000 has 13 touch sensors on the note keys — [Retailer summary via B&H/Adorama](https://www.bhphotovideo.com/c/product/1060291-REG/akai_ewi_5000_electronic_wind.html)
- EWI4000s and EWI5000 have 8 rollers for about 8 octaves. EWI USB has 4 rollers for about 5 octaves — [Patchman EWI USB FAQ](https://www.patchmanmusic.com/ewiusb)
- EWI USB: 13 touch note keys; 2 moving + 2 fixed octave roller sensors; bite sensor + air pressure sensor — [Full Compass](https://www.fullcompass.com/prod/139552-akai-ewi-usb-ewi-usb)
- EWI4000s fingerings: EWI, sax, flute, oboe, EVI, EVI reversed — [Sweetwater EWI4000S](https://www.sweetwater.com/store/detail/EWI4000S)
- EWI Solo: 14 note keys, 5-octave range; flute, oboe, sax and EVI modes — [Guitar Center](https://www.guitarcenter.com/Akai-Professional/EWI-Solo-Electronic-Wind-Instrument.gc), [Adorama](https://www.adorama.com/akewisoloxus.html)
- YDS-150 uses the same fingering as an acoustic sax, including high F#, front F and low A keys — [Yamaha YDS-150 specs](https://usa.yamaha.com/products/musical_instruments/winds/digital_wind_instruments/yds-150/specs.html), [m-s-v.eu](https://m-s-v.eu/nl/detail/f22013ecdf6c4e77b3f34dd12780e165)
- WX5: 16 note keys (2 assignable high keys), 4 octave keys giving a 7-octave range — [Yamaha WX5 specs](https://usa.yamaha.com/products/music_production/midi_controllers/wx5/specs.html)
- AE-20: "Saxophone compatible" key layout, octave keys, thumb lever, S1/S2 buttons — [Roland AE-20 specs](https://www.roland.com/global/products/aerophone_ae-20/specifications/)
- Aerophone Mini: "Recorder type" key layout — [Roland Aerophone Mini specs](https://www.roland.com/global/products/aerophone_mini/specifications/)
- NuEVI uses an MPR121 capacitive touch controller and a Teensy 3.2 — [NuEVI GitHub (archival fork; main repo moved to berglundinst org)](https://github.com/Trasselfrisyr/NuEVI)
- Sylphyo offers 40+ fingerings (recorder, clarinet, flute, sax) — [Aodyo Sylphyo product sheet (FR)](https://downloads.aodyo.com/sylphyo/sylphyo-details-fr.pdf)

### Inferences
- Capacitive keys plus rollers give the largest range (8 oct), but sax players must relearn octave handling. A sax-first design should use a sax octave key or thumb key for the base range, and add a secondary octave-shift control for range beyond 2.5 oct.
- A 13-16 note-key count is the norm. A sax-style design will land around 16-20 contacts once palm keys, side keys and low B/Bb/A are included.

### Gaps
- Exact key counts for the AE-30, AE-10, Travel Sax 2 and NuRAD were not retrieved (Roland pages returned 403/404).
- Whether YDS-150 and Aerophone keys are mechanical switches or capacitive is not confirmed by a primary source here. The common understanding is mechanical for Yamaha and Roland (UNSOURCED).

## Expression sensors

### Takeaway
Breath pressure is universal. Bite is on Akai and Roland AE-20/30. Lip sensors appear only on the Yamaha WX line and Berglund. Pitch-bend is done with plates (Akai), a wheel (WX5) or a thumb lever (Roland). Motion/tilt is rare (Sylphyo). No vendor publishes sensor resolution.

### Cited Findings
- EWI USB has a bite sensor and an air-pressure sensor in the mouthpiece — [Full Compass](https://www.fullcompass.com/prod/139552-akai-ewi-usb-ewi-usb)
- EWI4000s manual spec table lists the mouthpiece as an "air pressure level sensor", with no bite listed. Retailers list bite. Treat this as a conflict — [manualsonline EWI4000s](https://babycare.manualsonline.com/manuals/mfg/akai/ewi4000s.html?p=49)
- WX5 has wind and lip sensors, WIND and LIP ZERO monitor LEDs, and a pitch-bend wheel — [Yamaha WX5 specs](https://usa.yamaha.com/products/music_production/midi_controllers/wx5/specs.html)
- AE-20 has a breath sensor and a bite sensor — [Roland AE-20 specs](https://www.roland.com/global/products/aerophone_ae-20/specifications/)
- Aerophone Mini has a breath sensor only — [Roland Aerophone Mini specs](https://www.roland.com/global/products/aerophone_mini/specifications/)
- NuEVI R2 Standard includes "PneuBite" (pneumatic bite) and an extra-controller thumb pad — [Berglund pricing](https://berglundinstruments.com/pricing)
- An MIT paper on the KeyWI notes erratic breath-to-output behaviour in some systems. Response quality varies by design — [KeyWI paper (MIT)](https://www.mit.edu/~mcaren/papers/KeyWI__An_Expressive_and_Accessible_Electronic_Wind_Instrument.pdf)

### Inferences
- All mainstream units sense breath pressure, not flow. They use a sealed mouthpiece with a bleed and a pressure sensor. A pressure sensor at 10+ bits is the practical baseline.
- Bite is a sax-player expectation for vibrato on Akai and Roland. A lip sensor (WX-style) is more reed-like but rarer.

### Gaps
- No manufacturer publishes ADC resolution, sample rate or breath-sensor part numbers (NuEVI hardware folder not read). Breath MIDI CC defaults (CC2/CC7/CC11/aftertouch) were not confirmed from manuals this session. Commonly, Akai and Roland allow CC2/CC7/CC11 and aftertouch selection (UNSOURCED).

## Output

### Takeaway
Modern units ship USB-C audio and MIDI plus BLE-MIDI (Roland AE-20, Travel Sax 2). Akai's wireless is audio-only. 5-pin DIN survives only on legacy and pro units (WX5, EWI4000s). CV output is limited to Berglund's ecosystem (unconfirmed).

### Cited Findings
- AE-20: USB-C (audio + MIDI), stereo mini phones, 1/4 in output, Bluetooth 4.2 with A2DP + GATT BLE-MIDI, 2 x 1.5 W speakers — [Roland AE-20 specs](https://www.roland.com/global/products/aerophone_ae-20/specifications/)
- Aerophone Mini: stereo mini phones/out, and USB micro-B used for power — [Roland Aerophone Mini specs](https://www.roland.com/global/products/aerophone_mini/specifications/)
- EWI5000 wireless is 2.4 GHz stereo audio. One review says it cannot transmit MIDI wirelessly — [Adorama](https://www.adorama.com/akewi5000xus.html), [Elektronauts thread](https://www.elektronauts.com/t/aerophone-aerophone-pro-wind-controller-from-roland/143752?page=3)
- EWI Solo: USB, 1/4 in line out, 1/8 in headphone, 1/8 in aux in, built-in speaker, 200 sounds — [Adorama](https://www.adorama.com/akewisoloxus.html)
- EWI USB has no internal sounds and is a USB-MIDI controller only — [Patchman](https://www.patchmanmusic.com/ewiusb)
- WX5 terminals: MIDI OUT, WX OUT, DC IN — [Yamaha WX5 specs](https://usa.yamaha.com/products/music_production/midi_controllers/wx5/specs.html)
- Travel Sax 2: Bluetooth 5.0 MIDI/audio, USB-C MIDI, speaker, 3.5 mm headphone — [Sweetwater](https://www.sweetwater.com/store/detail/TravelSax2T), [Thomann](https://www.thomannmusic.com/odisei_music_travel_sax_2_turquoise.htm)
- NuEVI WL and NuRAD wireless options use built-in wireless MIDI (Panda MidiBeam on NuEVI) — [Berglund pricing](https://berglundinstruments.com/pricing)
- YDS-150: headphone, AUX IN, micro USB — [Yamaha YDS-150 specs](https://usa.yamaha.com/products/musical_instruments/winds/digital_wind_instruments/yds-150/specs.html)

### Inferences
- The baseline for a 2026 design is USB-C class-compliant MIDI, plus BLE-MIDI and a headphone out. An onboard synth is a differentiator, not a requirement, for a controller-first product.

### Gaps
- CV output on NuEVI/NuRAD was not confirmed (the product pages were not read).

## Power

### Takeaway
Battery life clusters at about 6 h (EWI5000, AE-20/30, Travel Sax 2, Sylphyo). Outliers are the EWI Solo at 12+ h and the Aerophone Mini at about 10 h. Roland uses 6 x AA NiMH. Akai, Odisei and Aodyo use built-in Li-ion/LiPo with USB charging.

### Cited Findings
- EWI5000: Li-ion, up to 6 h, charges over USB. A user review reports battery failure "code 88" — [B&H](https://www.bhphotovideo.com/c/product/1060291-REG/akai_ewi_5000_electronic_wind.html), [Musician's Friend](https://www.musiciansfriend.com/keyboards-midi/akai-professional-ewi-5000-wireless-electronic-wind-controller)
- EWI Solo: Li-ion, 12+ h; charges over USB even when the battery is flat — [Adorama](https://www.adorama.com/akewisoloxus.html)
- AE-20: 6 x AA NiMH, about 6 h at 1,900 mAh, 900 mA draw — [Roland AE-20 specs](https://www.roland.com/global/products/aerophone_ae-20/specifications/)
- AE-30: 6 x AA NiMH, about 6 h, 915 mA draw — [Sweetwater AE-30 tech specs](https://www.sweetwater.com/sweetcare/articles/roland-30-technical-specifications-2/)
- Aerophone Mini: 4 x AA NiMH, about 10 h — [Roland Aerophone Mini specs](https://www.roland.com/global/products/aerophone_mini/specifications/)
- Travel Sax 2: 1,500 mAh LiPo, up to 6 h — [Thomann](https://www.thomann.co.uk/odisei_music_travel_sax_2_red_brick.htm)
- Sylphyo: 2,400 mAh lithium battery, up to 6 h — [Aodyo sheet](https://downloads.aodyo.com/sylphyo/sylphyo-details-fr.pdf)
- WX5: 6 x AA, adaptor, or power from the tone generator — [Yamaha WX5 specs](https://usa.yamaha.com/products/music_production/midi_controllers/wx5/specs.html)
- YDS-150: 4 x AAA or USB, 4.5 W on USB (third-party listing) — [desertcart](https://www.desertcart.sg/products/422576725-yamaha-digital-saxophone-yds-150)

### Inferences
- About 900 mA draw on Roland comes from speakers and the synth. A controller-only design with BLE should reach 10+ h on a 1,000-2,000 mAh cell. Target at least 6 h to match the market, and 12 h to compete with the EWI Solo.

### Gaps
- YDS-150 battery life was not found.

## Physical

### Takeaway
Full-size sax-style units are 630-700 mm long and weigh about 0.9-1.14 kg. Travel and beginner units are 230-450 mm and 0.33-0.5 kg.

### Cited Findings
- EWI5000: 26.6 in long, 0.90 kg — [B&H](https://www.bhphotovideo.com/c/product/1060291-REG/akai_ewi_5000_electronic_wind.html)
- AE-30: 687 mm, 1,140 g with batteries. A Roland comparison page lists 867 mm, likely a typo — [Roland support size comparison](https://support.roland.com/hc/en-us/articles/4414507338139-Aerophone-Pro-AE-30-Aerophone-AE-20-AE-20W-Size-and-Key-Spacing-Comparison)
- AE-20: 632 mm, 1,100 g — [Roland AE-20 specs](https://www.roland.com/global/products/aerophone_ae-20/specifications/)
- YDS-150: 699 mm, about 1.0 kg without batteries — [Yamaha YDS-150 specs](https://usa.yamaha.com/products/musical_instruments/winds/digital_wind_instruments/yds-150/specs.html)
- WX5: 611 mm, 520 g without batteries — [Yamaha WX5 specs](https://usa.yamaha.com/products/music_production/midi_controllers/wx5/specs.html)
- Aerophone Mini: 444 mm, 500 g — [Roland Aerophone Mini specs](https://www.roland.com/global/products/aerophone_mini/specifications/)
- Travel Sax 2: 23 cm, 335 g (some listings say 450 g) — [Thomann](https://www.thomann.co.uk/odisei_music_travel_sax_2_red_brick.htm)
- EWI Solo: 811.9 g — [Adorama](https://www.adorama.com/akewisoloxus.html)
- NuEVI R2 uses stainless steel keys and rollers and a ball-bearing canister — [Berglund pricing](https://berglundinstruments.com/pricing)

### Gaps
- Body materials (ABS and others) are not published by Akai, Roland or Yamaha in the sources read.

## Price, latency and reviewer feedback

### Takeaway
New prices run from about $384-549 (EWI Solo) to $1,545-1,845 (Berglund). No manufacturer publishes latency. Reviewer notes are anecdotal: Bluetooth MIDI latency is poor on cheap clones and on Android or Windows hosts, and Roland breath feel is often praised as more reed-like.

### Cited Findings
- EWI Solo: $549 (GC, B&H); about $384 (Thomann) — [Equipboard](https://equipboard.com/items/akai-ewi-solo)
- NuEVI R2: $1,545 / $1,745 WL. NuRAD: $1,595 / $1,645 / $1,845 — [Berglund pricing](https://berglundinstruments.com/pricing)
- A forum user calls Aerophone latency negligible on Apple devices but worse on Android and PC — [Elektronauts](https://www.elektronauts.com/t/aerophone-aerophone-pro-wind-controller-from-roland/143752?page=3)
- Gearspace posters report BLE-MIDI latency on cheap EWI clones as "not really usable" — [Gearspace](https://gearspace.com/threads/choosing-a-wind-synth.1416639/post-16763734)
- EWI Solo speaker is only loud enough for solo practice (retailer review) — [Guitar Center](https://www.guitarcenter.com/Akai-Professional/EWI-Solo-Electronic-Wind-Instrument.gc)
- Affiliate reviews call the EWI5000 fast once adapted, with sparse documentation. The AE-20 breath response is described as reed-like. These sites have low reliability — [digitalnpq](https://digitalnpq.org/best-digital-wind-instruments/), [Gear4music blog](https://www.gear4music.com/blog/which-electronic-wind-instrument-is-right-for-me/)

### Inferences
- A wired USB path with a latency target under 5 ms from key or breath to MIDI is a credible differentiator, since nobody publishes a number. BLE needs the shortest connection interval (7.5 ms) to be usable.

### Gaps
- Current US prices for EWI5000, AE-30, AE-20, AE-01, YDS-150 and Travel Sax 2 were not retrieved from primary sources.
- No measured latency figures were found for any instrument.
- Condensation and saliva complaints were not found in this session's sources. The EWI4000s/5000 water-key and sensor-failure stories are common lore (UNSOURCED).
- DIY projects (Hackaday mini-EWI builds, other GitHub EWIs) were not covered beyond NuEVI because of the tool-call budget.
