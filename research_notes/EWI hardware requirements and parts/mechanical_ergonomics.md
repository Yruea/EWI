# Mechanical and Ergonomic Design of a Saxophone-Style EWI Body (CAD requirements for Fusion)

Labels used below: **[published]** = manufacturer or design-guide figure with a link. **[derived]** = my unit conversion or arithmetic on a published figure. **[ESTIMATE, unsourced]** = engineering judgement or general knowledge with no source found in this session. Do not treat ESTIMATE values as specifications.

## 1. Overall body form factors (length, cross-section, weight, balance, strap ring, thumb rest)

### Takeaway
Commercial EWIs are 590-700 mm long and weigh 0.6-1.14 kg. Straight-tube designs (Akai) are about 43-82 mm in cross-section. Saxophone-shaped designs (Roland, Yamaha) are 103-133 mm wide because of the neck crook and bell. A low-cost straight controller (REMI) gets down to 350 x 45 x 35 mm and about 200 g. No manufacturer publishes a balance point or a strap-ring/thumb-rest position in mm.

### Cited Findings
- Akai EWI5000: 676 x 43 x 61 mm (26.6 x 1.7 x 2.4 in), 0.90 kg (1.98 lb). Wireless receiver: 122 x 91 x 61 mm, 0.13 kg. [published] — [B&H EWI5000](https://www.bhphotovideo.com/c/product/1060291-REG/akai_ewi_5000_electronic_wind.html); [Akai EWI5000 manual (ManualsDir mirror), tech specs](https://www.manualsdir.com/manuals/459731/akai-ewi5000.html?page=48)
- Akai EWI USB: 23 1/8 x 2 3/4 x 2 3/4 in, 1.3 lb, powered by USB at about 100 mA at 5 V. [published] — [Akai EWI USB page](https://akaipro.com/ewi-usb); [EWI USB manual tech specs](https://www.manualsdir.com/manuals/459732/akai-ewi_usb.html?page=29). Metric equivalent is about 587 x 70 x 70 mm and about 590 g. [derived]
- Akai EWI Solo (has a built-in speaker): 765 x 76 x 82 mm, 800 g. [published, retailer listing as reported in search summary; I did not open the primary page] — [Thomann EWI Solo](https://www.thomannmusic.com/akai_ewi_solo.htm)
- Roland Aerophone Pro AE-30: 133 W x 84 D x 687 H mm, 1,140 g including batteries, powered by 6 AA batteries or an external supply. [published] — [Gear4music AE-30](https://gear4music.com/Woodwind-Brass-Strings/Roland-AE-30-Aerophone-Pro-Digital-Wind-Instrument/3OAG); [Thomann AE-30](https://www.thomann.de/ie/roland_aerophone_pro_ae_30.htm)
  - **Conflict:** Roland's own support table lists the AE-30 height as 867 mm. Roland Australia's comparison chart and retailers give 687 mm, so 867 is probably a typo. — [Roland support: size and key spacing](https://support.roland.com/hc/en-us/articles/4414507338139-Aerophone-Pro-AE-30-Aerophone-AE-20-AE-20W-Size-and-Key-Spacing-Comparison); [Roland AU comparison chart PDF](https://rolandcorp.com.au/blog/wp-content/uploads/2022/05/Aerophone-Comparison-Chart.pdf)
  - Adorama lists 2.56 lb (1.16 kg), which is slightly different from 1,140 g. — [Adorama AE-30](https://www.adorama.com/roae30.html)
- Roland AE-20/AE-20W: same 133 mm width and 84 mm depth as the AE-30, 632 mm height, 1,100 g. Roland says the **position and spacing of the performance keys are identical** between the AE-30 and AE-20. Only the neck part and the bottom part are shorter on the AE-20. Both have 22 keys in a saxophone-compatible layout. — [Roland support article](https://support.roland.com/hc/en-us/articles/4414507338139-Aerophone-Pro-AE-30-Aerophone-AE-20-AE-20W-Are-there-any-differences-in-size-and-key-spacing-between-the-Aerophone-Pro-AE-30-and-Aerophone-AE-20); [Pro Music Vault review](https://promusicvault.com/roland-aerophone-review/)
- Yamaha YDS-150: 110 W x 699 H x 103 D mm, 1.0 kg without batteries, powered by USB or 4 AAA batteries. It has a real yellow-brass bell and ships with a mouthpiece set (mouthpiece, reed, ligature, cap), a soft case and a strap. [published] — [Yamaha YDS-150 specs](https://usa.yamaha.com/products/musical_instruments/winds/digital_wind_instruments/yds-150/specs.html)
- Yamaha YDS-120: 567 mm height, 810 g. [published, as reported in search summary] — [Yamaha YDS-120 specs](https://uk.yamaha.com/en/products/musical_instruments/winds/digital_wind_instruments/yds-120/specs.html)
- REMI mk2 DIY EWI: "Compact (350 x 45 x 35 mm) and light-weight (~200g)". Power and MIDI use one DIN-5 socket. Pitch bend uses an MMA8451 accelerometer instead of a thumb plate. — [REMI mk2 build page](http://www.mjbauer.biz/Build_the_REMI_mk2.htm)
- Akai EWIs attach the neck strap to a dedicated neck-strap mount. The left thumb sits on octave rollers on the back of the body. The right thumb sits between a thumb hook and the pitch-bend plate. — [Akai EWI Solo user guide](https://manualmachine.com/akai/ewisolo/7202388-users-guide); [Akai EWI4000s manual ch.2](https://www.manualsdir.com/manuals/46689/akai-ewi4000s.html?page=13)

### Inferences
- Target envelope for a sax-shaped Echelis body: about 630-700 mm overall length and 0.8-1.1 kg. An AE-20-sized body (632 mm) keeps the same hand layout as an AE-30 at 55 mm less length, which is evidence that the neck and bell lengths are free to change without hurting ergonomics.
- A straight tube needs only about 43-70 mm of cross-section for keys plus electronics (EWI5000/EWI USB). The extra 100-130 mm width of sax-shaped bodies comes from the crook and bell, not from the electronics.
- Weight under about 1 kg puts Echelis in line with Yamaha and Akai. The AE-30 (1.14 kg) carries 6 AA cells and a speaker.
- Place the strap ring at or slightly above the balance point, and behind the left-hand stack, as on an acoustic saxophone. [ESTIMATE, unsourced] On alto sax the strap ring is on the back of the body, roughly level with the left-hand B/A keys. [ESTIMATE, unsourced: general sax knowledge]

### Gaps
- No published balance point, strap-ring height, or thumb-rest position (mm) for any EWI. Measure a borrowed AE-20/AE-30/YDS-150, or estimate from photos with a known overall length.
- No published cross-section of the AE-30 key-stack tube (the 84 mm depth includes keys and thumb rest).
- No NuEVI/NuRAD mechanical dimensions found. The Berglund user guide may include some. — [User Guide NuEVI and NuRAD v1.6.1](https://berglundinstruments.com/downloads/firmware/1.6.1/User%20Guide%20NuEVI%20and%20NuRAD%20v1.6.1.pdf)

## 2. Saxophone key layout ergonomics and hand anthropometry

### Takeaway
I found no published mm spacing for alto saxophone main keys, palm keys, side keys or the pinky table. Roland confirms that its sax-style key spacing is fixed across models but gives no numbers. ANSUR II gives hand length and breadth percentiles. Capacitive touch guides give a fingertip-based pad-size rule (pad diameter = overlay thickness + 8 mm).

### Cited Findings
- Roland AE-30 and AE-20 use the same key position and spacing, with 22 keys in a sax-compatible layout. No mm values are given. — [Roland support](https://support.roland.com/hc/en-us/articles/4414507338139-Aerophone-Pro-AE-30-Aerophone-AE-20-AE-20W-Are-there-any-differences-in-size-and-key-spacing-between-the-Aerophone-Pro-AE-30-and-Aerophone-AE-20)
- NuRAD (sax-style EWI) controls include a side key, F, E and D keys, right- and left-hand pinky keys, and a configurable third LH pinky key. It can use sax or EVI fingering. — [Berglund User Guide v1.6.1](https://berglundinstruments.com/downloads/firmware/1.6.1/User%20Guide%20NuEVI%20and%20NuRAD%20v1.6.1.pdf)
- Sax key-height references give only relative heights. The J.L. Smith alto key-height gauge has steps for palm keys, the LH and RH stacks and the bell keys. Palm F is the smallest step and bell Bb the largest. — [J.L. Smith gauge PDF](https://www.jlsmithco.com/wp-content/uploads/2020/11/257020-Alto-Sax-Height-Gauge.pdf). Stohrer Music keeps a key-heights library that is still being collected. — [Stohrer key heights library](https://stohrermusic.com/articles/key-heights-library)
- Pearl geometry (relative, not mm): the main pearl heights are about even when the keys are pressed. Bis Bb sits level with the B pearl, and the A pearl lines up with B and front F. — [Music Medic: pearl heights](https://musicmedic.com/a-discussion-of-pearl-heights)
- Known ergonomic pain points: the LH pinky reaches for Eb, and the ring finger bends to reach side F#. — [Bret Pimentel: hand position](https://bretpimentel.com/saxophone-hand-position/). A Yamaha-era patent set the angles of the treble E, side C and thumb-hook buttons from ergonomics experiments (25 deg to the thumb hook). — [US 7161076](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7161076). Another patent adds height-adjustable key buttons for different finger lengths. — [US 7544874](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7544874)
- ANSUR II hand data (US Army, right hand, ages 17-58), percentiles 5th / 50th / 95th, values reported to agree with Gordon et al. 2014 within 1 mm — [Made Good Designs hand size chart](https://madegooddesigns.com/tools/hand-size-chart/):
  - Hand length: women 165/180/199 mm; men 177/193/210 mm
  - Hand breadth (metacarpal): women 72/78/85 mm; men 81/88/96 mm
  - Palm length: women 100/108/119 mm; men 107/116/127 mm
  - Hand circumference: women 173/187/202 mm; men 195/212/230 mm
- The ANSUR II public working databases (93 measured dimensions; 4,082 men, 1,986 women) do not appear to include a distal finger breadth. The 1987-88 Army hand survey (Greiner 1991, DTIC ADA244533) has digit-by-digit breadths. — [ANSUR II overview](https://ph.health.mil/PHC%20Resource%20Library/ANSURIIDatabasesOverview.pdf); [DTIC ADA244533](https://apps.dtic.mil/sti/pdfs/ADA244533.pdf)
- Touch-pad sizing rule: sensor plate diameter = overlay thickness + 8 mm, assuming an 8 mm fingertip contact. — [NXP capacitive sensor design guidelines](https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/sensors/4032/2/Capacitive%20Sensor%20Design%20Guidelines.pdf). Microchip's example uses a 12 mm electrode under 1 mm plastic. — [Microchip touch sensor guide](https://developerhelp.microchip.com/xwiki/bin/view/applications/touch-gesture/guide-to-design-touch-sensor/)

### Inferences
- Main-key pitch: a hand breadth of 72-96 mm across 4 knuckles gives about 18-24 mm per finger [derived]. Starting values for CAD are about 20-24 mm center-to-center for B-A-G and F-E-D, with a larger gap (about 50-70 mm) between the G and F stacks for the hand change. [ESTIMATE, unsourced; verify on a real alto]
- Main-key pad diameter: with a 1-2 mm overlay, the NXP rule gives a 9-10 mm minimum. Sax pearls are typically about 12-15 mm. [ESTIMATE, unsourced] A 12-14 mm pad suits both rules.
- Because Roland uses one spacing across all models, copying acoustic alto geometry is the accepted industry approach. The cheapest reliable source of key spacing is a direct measurement of an alto sax (or an AE-20/YDS-150) with calipers.

### Gaps
- **No published mm data** for alto key center spacing, palm-key positions, side-key positions, octave-key position or pinky-table geometry. This is the biggest open item. Action: measure a student alto (YAS-26 class) and record it in a table before CAD.
- Distal index-finger breadth percentiles were not retrieved (they are in DTIC ADA244533 tables).

## 3. Mouthpiece design (breath tube, bite sensor, drain, bleed, hygiene, materials)

### Takeaway
Shipping EWIs split the breath path in two. A small dead-end tube feeds the pressure sensor. A larger tube carries most of the air and the condensate to a drain at the bottom of the instrument. Bite sensing must stay dry because wet bite plates fail. I found no manufacturer drawings with tube or drain diameters.

### Cited Findings
- Akai EWI teardown: the smaller internal silicone tube runs to the pressure sensor and dead-ends. The larger tube carries excess breath to a drain hole at the bottom. Clean the tubes with a pipe cleaner, and stop at the first obstruction because the sensor tube goes straight to the sensor. — [Instructables EWI mods and cleaning](https://www.instructables.com/Electronic-Wind-Instrument-EWI-Cheap-Easy-Non-dest/) (content as summarized by search; the page body did not load on fetch)
- A larger second tube from the mouthpiece cavity to the bottom of the unit lets condensation and most of the air vent. — [Stick EWI Project](https://stickewiproject.com/instruments.html)
- REMI: a drain tube is recommended because condensation forms in the airways. An open path also plays better than a sealed system. Put a small restrictor in the drain tube near the T-joiner to reduce condensation. — [REMI mk2](http://www.mjbauer.biz/Build_the_REMI_mk2.htm) (as summarized by search)
- A hole in the mouthpiece lets moisture reach the sensors and electronics. Wet bite-sensor plates do not work. — [Patchman Wind Controller FAQ](https://www.patchmanmusic.com/WindControllerFAQ.html)
- Akai EWI Solo has a drain valve for releasing moisture and tells players to use it whenever they play. — [Akai EWI Solo user guide](https://www.bhphotovideo.com/lit_files/691189.pdf)
- Yamaha YDS-150 uses a real sax-style mouthpiece with a reed and ligature. — [Yamaha YDS-150 specs](https://usa.yamaha.com/products/musical_instruments/winds/digital_wind_instruments/yds-150/specs.html)
- A DIY electro-sax mouthpiece prototype found that condensation eventually drips, so the drain path must be designed in. — [G. Bryant: Electro-Sax mouthpiece](https://www.gbryant.co.uk/posts/2023-09-06_electro-sax-mouthpiece/)
- Example of a bite-proof sensor housing: MIT MouthIO uses an SLA-printed brace that encloses a flex PCB. — [MIT MouthIO](https://meche.mit.edu/news-media/interactive-mouthpiece-opens-new-opportunities-health-data-assistive-technology-and-hands)

### Inferences
- Required architecture: mouthpiece cavity, then a T. Branch 1 is a short dead-end tube to the pressure sensor, mounted above the drain level so water does not run into it. Branch 2 is a bleed/drain path through a restrictor to the lowest point of the body, with an exit hole or valve. Size the restrictor by playtest. [ESTIMATE, unsourced]
- Make the mouthpiece a slip-on, user-replaceable part with no electronics inside. Put the bite sensor behind a sealed wall (for example a silicone sleeve over a force or capacitive sensor) so the washable part never touches circuitry. [ESTIMATE, unsourced]
- Materials: use food-contact-rated silicone for the bite sleeve. SLA "biocompatible" or dental resins can be used for rigid mouthpiece shells. PETG is often called food-safe, but FDM layer lines trap bacteria. [ESTIMATE, unsourced: no material certification sources retrieved this session]

### Gaps
- No manufacturer data on tube inner diameters, drain hole size, restrictor size or bite sensor type for Akai, Roland or Berglund.
- No retrieved sources on food-contact certifications (FDA 21 CFR 177.2600 silicone, ISO 10993 resins). This is still open.

## 4. Manufacturing (process choice, walls, tolerances, PCB mounting, touch electrodes)

### Takeaway
For 10-300 units, MJF PA12 or SLA give the tolerances and surface finish needed for a playable body. FDM is fine for prototypes. Design rules: MJF needs walls of 1.0 mm or more, ±0.3 mm (<100 mm) or ±0.4 % tolerance, and 0.2-0.4 mm assembly clearance. SLA needs clearance of 0.5 mm or more between parts so they do not fuse. For touch keys, thinner plastic and larger electrodes give more signal. Plastic overlays of 1-3 mm are workable.

### Cited Findings
- JLC3DP MJF PA12: minimum wall 1.0 mm. Keep walls uniform. Minimum hole 1.5 mm. Clearance 0.2-0.4 mm for assembled parts and 0.6 mm for moving parts. Tolerance ±0.3 mm (<100 mm) or ±0.4 % (>100 mm). Walls of 1.5 mm or more for snaps, protrusions and fasteners. Escape holes of 2.5 mm or more. Holes shrink, and they shrink more in thicker walls. Increase wall thickness on larger parts. — [JLC3DP MJF](https://jlc3dp.com/capabilities/3d-printing-service/multi-jet-fusion); [JLC3DP design guideline](https://jlc3dp.com/help/article/3D-Printing-Design-Guideline)
- Other MJF minimums: Protolabs 0.508 mm (hollow thick features to 3-5 mm). Stratasys 0.5 mm. Materialise 1 mm (living hinges at 0.5 mm). — [Protolabs nylon design tip](https://www.protolabs.com/resources/design-tips/how-to-design-for-nylon-3d-printing/); [Stratasys MJF guide](https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_mjf_stratasys_direct_03062023.pdf); [Materialise PA12 MJF](https://www.materialise.com/en/industrial/3d-printing-materials/pa12-mjf)
- Formlabs SLA: minimum supported wall 0.2 mm (Form 4). Clearance below 0.5 mm may fuse parts. Minimum hole 0.5 mm. — [Formlabs Form 4 design guide](https://formlabs.com/blog/design-guide-form4); [Formlabs min wall thickness](https://formlabs.com/blog/minimum-wall-thickness-3d-printing/)
- Capacitive touch through plastic:
  - Finger capacitance is inversely proportional to overlay thickness. Glass can be about 3x as thick as plastic for the same sensitivity. Minimum overlay 0.5 mm for mutual-cap (CSX) sensing. — [Infineon CapSense design considerations](https://community.infineon.com/t5/CAPSENSE-MagSense/CapSense-Capacitive-Sensing-Design-Considerations/td-p/162166)
  - The strongest signal comes from a large electrode, a thin cover and a high-permittivity cover material. — [Microchip touch sensor guide](https://developerhelp.microchip.com/xwiki/bin/view/applications/touch-gesture/guide-to-design-touch-sensor/)
  - Mutual-cap RX-TX gap is about half the overlay thickness (3 mm overlay gives about 1.5 mm gap). — [TI E2E](https://e2e.ti.com/support/microcontrollers/msp-low-power-microcontrollers-group/msp430/f/msp-low-power-microcontroller-forum/598556/msp430fr2633-mutual-capacitance-button-design-for-different-overlay-thickness)
  - Extend the front panel about 50 mm past the sensor PCB on all sides for ESD. — [Mouser/Microchip touch design article](https://www.mouser.com/applications/touch_capacitive_design/)
  - PET or PC is recommended for overlays of 0.25 mm or less. — [Epec: capacitive touch overlay materials](https://blog.epectec.com/capacitive-touch-hmi-overlay-and-materials)
- Commercial EWIs use exposed metal keys and plates. Akai keys, rollers and plates sense the player's body as ground. Both thumbs must touch the ground plates, and dry hands reduce response. — [Akai EWI Solo user guide](https://manualmachine.com/akai/ewisolo/7202388-users-guide); [Akai EWI USB manual](https://www.manualsdir.com/manuals/459732/akai-ewi_usb.html?page=5)
- NuEVI uses MPR121 capacitive touch controllers on a Teensy (3.2 on R1, 4.0 on R2), an SSD1306 OLED, MENU and ENTER buttons, and a top cover that comes off for reset access. Hardware design files are in the repository `hardware` folder. The project has moved to the `berglundinst` GitHub organisation. — [NuEVI GitHub](https://github.com/Trasselfrisyr/NuEVI)

### Inferences
- Process choice for about 10-300 units: MJF PA12 (dyed black, optionally vapor-smoothed) for the body shells. SLA for the mouthpiece and small precise parts. FDM PETG/ASA for fit-check prototypes only. Injection-mold tooling (typically several thousand USD per tool) does not pay back below a few hundred units. [ESTIMATE, unsourced: no cost sources retrieved]
- Over 600-700 mm, ±0.4 % on MJF is about ±2.4-2.8 mm of length tolerance [derived]. Split the body into 2-3 sections (for example neck/mouthpiece, key stack, bell/bottom), each under about 250 mm. Use the length budget at the joints, not across the key stack.
- PCB mounting in a long tube: use a clamshell (front and back halves) with molded-in standoffs or rails, and screw the PCBs from the back half. Use one long key-stack PCB, or LH and RH boards joined by an FFC/ribbon. Keep the breath and drain tubing on the side opposite the electronics, and below them. [ESTIMATE, unsourced]
- Touch electrodes: exposed metal key caps (stainless or plated brass buttons screwed to the PCB) give the strongest, most EWI-like signal and a body-ground path. Plastic-covered copper pads with 1-1.5 mm walls work under MPR121-class sensing. The NXP rule then gives pads of at least 9-10 mm. Use a 1.5-2 mm wall only with larger pads. [Inference from cited guides; verify with an MPR121 test coupon]
- Add a thumb ground plate, or use the metal key caps, so self-capacitance has a reliable return path. This is how Akai designs work. [Inference]

### Gaps
- No retrieved cost-per-unit comparison (MJF vs SLA vs CNC vs injection molding) at 10/100/300 units.
- No MPR121-specific overlay thickness data. Check the NXP AN3863 MPR121 electrode application note.
- NuEVI/NuRAD case geometry was not retrieved (the Berglund repo `hardware` folder was not opened).

## 5. Battery, USB-C, strain relief, buttons/display/LEDs on existing EWIs

### Takeaway
Existing EWIs run from USB bus power (EWI USB at about 100 mA at 5 V), AA/AAA cells (Roland 6xAA, Yamaha 4xAAA, NuRAD AA), or internal LiPo (some NuEVI/NuRAD versions). Connectors and controls sit at the bottom or back of the body. Published data gives no exact port positions or strain-relief details.

### Cited Findings
- Akai EWI USB: USB-powered, about 100 mA at 5 V. — [EWI USB manual](https://www.manualsdir.com/manuals/459732/akai-ewi_usb.html?page=29)
- Roland AE-30: 6 AA batteries or an external supply. — [Thomann AE-30](https://www.thomann.de/ie/roland_aerophone_pro_ae_30.htm)
- Yamaha YDS-150: USB power or 4 AAA batteries. — [Yamaha YDS-150 specs](https://usa.yamaha.com/products/musical_instruments/winds/digital_wind_instruments/yds-150/specs.html)
- NuEVI/NuRAD: USB and battery power (AA or rechargeable LiPo depending on model), a power switch on battery versions, and a Micro-USB jack for MIDI and firmware updates. — [Berglund User Guide v1.6.1](https://berglundinstruments.com/downloads/firmware/1.6.1/User%20Guide%20NuEVI%20and%20NuRAD%20v1.6.1.pdf)
- NuEVI UI: SSD1306 OLED, MENU and ENTER buttons, reset button under the top cover. — [NuEVI GitHub](https://github.com/Trasselfrisyr/NuEVI)
- Akai EWI Solo/5000: favorites buttons, glide plate and pitch-bend plate, with the plate position adjustable by a screw. — [Akai EWI5000 manual p.7](https://www.manualslib.com/manual/1094156/Akai-Ewi5000.html?page=7); [Akai EWI Solo manual p.7](https://www.manualslib.fr/manual/132301/Akai-Professional-Ewi-Solo.html?page=7)
- REMI uses a single DIN-5 socket for MIDI out and 5 V power. — [REMI mk2](http://www.mjbauer.biz/Build_the_REMI_mk2.htm)

### Inferences
- Put USB-C at the bottom end cap, angled or recessed, so a cable hangs down without levering the port. Use a mid-mount or through-hole-shell USB-C receptacle backed by a printed boss, so plug forces go into the housing and not the solder joints. [ESTIMATE, unsourced]
- Put the battery (1S LiPo or AA holder) low in the bell or bottom section. This lowers the center of mass and puts the hatch away from the hands and the condensate path. Seal it from the drain outlet. [ESTIMATE, unsourced]
- Put the display, menu buttons and LEDs where the player can see them while holding the instrument: on the upper back or side of the neck section, or on the bell face. Keep them out of the hand zones. [ESTIMATE, unsourced]

### Gaps
- No dimensioned port or connector positions for any commercial EWI. No strain-relief design details.

## 6. Open-source EWI enclosures to learn from

### Takeaway
I found no dimensioned, open printable NuEVI/NuRAD case. Berglund sells finished instruments and a soft case. NuEVI hardware files are in the GitHub repo but were not inspected. REMI publishes construction notes and a drill template for a 350 x 45 x 35 mm enclosure.

### Cited Findings
- Berglund Instruments sells a NuRAD soft case ($149, stiff insert) and a NuRAD stand ($35). No enclosure CAD is given there. — [Berglund accessories](https://berglundinstruments.com/accessories)
- NuEVI repository has `hardware`, `simulation` and `user guides` folders. The repo has moved to the `berglundinst` organisation. — [NuEVI GitHub](https://github.com/Trasselfrisyr/NuEVI)
- REMI 2 links a Construction Notes PDF and an Enclosure Drill Template PDF. — [REMI mk2](http://www.mjbauer.biz/Build_the_REMI_mk2.htm)

### Inferences
- The REMI drill template and the NuEVI `hardware` folder are the most likely open sources of real enclosure geometry. Read them before CAD.

### Gaps
- No Printables or Thingiverse EWI body found with stated dimensions (search returned unrelated hits). Search those sites directly with "EWI", "wind controller" and "NuEVI".
- Fetch attempts failed (403 or empty) for: the Roland support article, the Instructables EWI teardown, and the Stick EWI page. Their content above comes from search summaries, not full-page reads.
