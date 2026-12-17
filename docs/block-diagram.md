# EWI block diagram (rev 0.2)

Status: draft, 2026-12-16. Rev 0.2 matches schematic rev 0.2 ([`hardware/`](../hardware/README.md)); rev 0.2 of the schematic only adds test points. Follows [`SPEC.md`](SPEC.md). Part numbers are the SPEC candidates; anything marked **[A]** is an assumption to confirm at schematic time.

## 1. Signal and data

```mermaid
flowchart TB
    subgraph MP[Mouthpiece, washable, no electronics]
        BT[Breath tube]
        BB[Bite bladder]
    end

    subgraph NECK[Neck board]
        BS[Breath sensor<br/>MS4525DO 1 psi<br/>I2C 0x28]
        BIS[Bite sensor<br/>MP3V5004GP<br/>analog 0.6-3.0 V]
    end

    subgraph KEYS[Key boards, upper and lower]
        HS[22 x DRV5033FA<br/>hall switches<br/>open drain]
        SR[3 x 74HC165<br/>24-bit shift chain]
        PF[P-FET<br/>key rail switch]
        HS --> SR
        PF -->|KEY_VDD| HS
    end

    subgraph MAIN[Main board]
        MCU[ESP32-S3-MINI-1<br/>USB OTG, BLE 5, I2S, UART]
        DAC[PCM5102A<br/>I2S DAC]
        AMP[TPA6132A2<br/>headphone amp]
        ESD[USBLC6-2<br/>ESD]
        FG[1 M / 1 M divider<br/>battery voltage]
        MIDI[TRS-A MIDI out<br/>3.3 V driver]
    end

    subgraph UI[Settings panel]
        OLED[SSD1306 0.96 in OLED<br/>128 x 64, I2C 0x3C]
        BTN[3 buttons<br/>menu, up, down]
    end

    MCU -->|I2C bus 1, own bus| OLED
    BTN -->|GPIO| MCU

    BT -->|dead-end tube| BS
    BB -->|sealed tube| BIS
    BS -->|I2C| MCU
    FG -->|ADC1| MCU
    BIS -->|RC filter, ADC1| MCU
    MCU -->|KEY_EN, 1 ms strobe| PF
    MCU -->|SCK, PL| SR
    SR -->|QH serial data| MCU
    MCU -->|I2S BCK, LRCK, DIN| DAC
    DAC -->|line, 2.1 Vrms| AMP
    AMP --> HP[3.5 mm headphone jack]
    MCU -->|UART TX 31.25 kbaud| MIDI
    MIDI --> TRS[3.5 mm TRS MIDI jack]
    USBC[USB-C receptacle] -->|D+ D-| ESD --> MCU
    MCU -.->|BLE MIDI, on-module antenna| HOST[Phone, tablet, computer]
    USBC -.->|USB MIDI| HOST
```

## 2. Power tree

```mermaid
flowchart TD
    VBUS[USB-C VBUS 5 V<br/>5.1 k Rd on CC1 and CC2] --> CHG[BQ25185<br/>power-path charger, 1 A]
    BAT[1S Li-ion 2,000 mAh<br/>with NTC] <--> CHG
    CHG -->|SYS 3.5-4.5 V| SW[Power switch or<br/>LDO enable from button, assumption]
    SW --> LDO1[LDO 3.3 V, about 500 mA<br/>digital rail]
    SW --> LDO2[Low-noise LDO 3.3 V<br/>audio rail, assumption]
    LDO1 --> D3V3[3V3: ESP32-S3, MS4525DO,<br/>MP3V5004GP, 74HC165, MIDI driver, OLED]
    LDO1 --> PFET[P-FET, KEY_EN]
    PFET --> KVDD[KEY_VDD: 22 x DRV5033FA<br/>plus pull-ups, 10 % duty]
    LDO2 --> A3V3[A3V3: PCM5102A, TPA6132A2]
    BAT --> FGC[Divider to ADC, battery level]
```

Current estimate (draw figures are unsourced except the BLE measurement, see the report):

| Load | Average |
|---|---|
| ESP32-S3, BLE on, Wi-Fi off | 85-125 mA (one user measurement) |
| Synth audio path (DAC + headphone amp) | 50-75 mA **[A]** |
| 22 hall switches strobed at 10 % | about 6 mA |
| Sensors, shift registers | under 5 mA **[A]** |
| OLED, mostly dark pixels | about 10-20 mA **[A]**; blank it after a timeout while playing |
| **Total** | **about 160-230 mA**, so roughly 7.5-10 h on 2,000 mAh. Blanking the OLED keeps SPEC R11 (8-10 h) |

## 3. Interfaces between blocks

| Link | Signals | Notes |
|---|---|---|
| I2C bus 0 | SDA, SCL | MS4525DO (0x28). 400 kHz. Pull-ups on main board. The MS4525DO sits on the neck board, so the bus runs through the body cable **[A: keep under about 30 cm or lower to 100 kHz]** |
| Bite analog | BITE | MP3V5004GP output through an RC into an ADC1 pin. ADC1 avoids the ADC2/radio conflict |
| Key chain | SCK, PL, QH, KEY_EN, KEY_VDD, 3V3, GND | 7 wires per key board, daisy-chained. Read order each 1 ms: KEY_EN low (P-FET on), wait 100 µs, pulse PL, clock 24 bits at SPI, KEY_EN high |
| I2S | BCK, LRCK, DIN, XSMT (mute) | PCM5102A needs no MCLK. Mute pin held low at power-up to avoid pops |
| Headphone | L, R, GND, amp enable | 3.5 mm TRS jack on the bottom cap |
| MIDI TRS | UART TX, 3V3 | TRS type A: ring = pin 4 (source), tip = pin 5 (sink), sleeve = pin 2 **[A: confirm against MIDI Association RP-054]**. Series resistors per the 3.3 V MIDI electrical spec **[A: 33 Ω on pin 4, 10 Ω on pin 5; confirm against CA-033]** |
| USB | D+, D-, VBUS, CC1, CC2 | Native USB on GPIO19/20. Class-compliant MIDI plus USB serial/JTAG for flashing |
| I2C bus 1 | SDA1, SCL1 | SSD1306 OLED only. A full 1 KB frame takes about 25 ms at 400 kHz, so it gets the S3's second I2C controller and never delays a breath read on bus 0 |
| Buttons | MENU (BOOT), UP, DOWN | Active low, internal pull-ups, debounced in firmware |
| Status LED | 1 plain LED, 1 kΩ | Charge and power state while the OLED is blank. A WS2812B needs about 3.5 V, more than the 3.3 V rail |

## 4. Proposed GPIO budget (ESP32-S3-MINI-1)

Final numbers are set in the schematic. Strapping pins (GPIO0, 3, 45, 46) carry only the button or nothing.

| Function | Pins | Proposed GPIO |
|---|---|---|
| USB D-, D+ | 2 | 19, 20 (fixed) |
| I2C SDA, SCL | 2 | 8, 9 |
| Bite ADC | 1 | 1 (ADC1_CH0) |
| Key chain SCK, PL, QH | 3 | 12, 11, 13 |
| Key rail enable | 1 | 10 |
| I2S BCK, LRCK, DIN | 3 | 4, 5, 6 |
| DAC mute, amp enable | 2 | 7, 15 |
| MIDI UART TX | 1 | 17 |
| Charger STAT1, STAT2 | 2 | 16, 18 |
| Battery voltage (ADC1) | 1 | 2 |
| Status LED | 1 | 21 |
| MENU button (BOOT) | 1 | 0 |
| UP, DOWN buttons | 2 | 40, 41 |
| OLED I2C bus 1 SDA, SCL | 2 | 38, 39 |
| **Total** | **24** | Spares remain for a fourth button or a bite-sensor upgrade |

If the WROOM-1 N16R8 replaces the MINI-1 for PSRAM, GPIO33-37 are taken by octal PSRAM; none of the pins above use them.

## 5. Board split

| Board | Location | Holds | Why |
|---|---|---|---|
| Neck board | Top of body, below the crook | MS4525DO, MP3V5004GP, tube barbs | Short tubes keep pneumatic lag low **[A: tube lag not modelled yet]** |
| Upper key board | Left-hand stack | Left-hand, palm and octave key sensors, one or two 74HC165 | Sensors must sit under each key (SPEC M11) |
| Lower key board | Right-hand stack and pinky table | Right-hand and pinky sensors, remaining 74HC165 | Same |
| Main board | Lower body, above the bell | ESP32-S3, power, audio, MIDI, USB-C, both 3.5 mm jacks | Ports on the bottom cap, battery low in the bell (SPEC M9). Antenna end must face plastic, away from the hands and the cell |

Boards join with FFC or JST-SH cables: the key chain needs 7 conductors, and I2C plus the bite signal add 3 more on the neck run.

## 6. Open items

- OLED and button position on the body: set in Fusion, where the player can see it without moving the hands. Decides whether the panel sits on the main board or on its own cable.
- Tube lag between mouthpiece and sensor: add to `sim/breath_chain.py` once tube length is known.
- Confirm the TRS-A pin mapping and 3.3 V MIDI resistor values against the MIDI Association documents.
- Confirm the BQ25185 SYS voltage range and NTC handling against its datasheet.
