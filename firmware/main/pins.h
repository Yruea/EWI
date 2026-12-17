// ESP32-S3 GPIOs, from the main board schematic (hardware/gen_schematics.py, ESP pin map) and
// docs/block-diagram.md section 4.
#pragma once

#define PIN_BTN_MENU   0   // BOOT strap, active low
#define PIN_BITE_ADC   1   // ADC1_CH0, MP3V5004GP through 1k / 330n
#define PIN_VBAT_SENSE 2   // ADC1_CH1, 1M / 1M divider
#define PIN_I2S_BCK    4
#define PIN_I2S_LRCK   5
#define PIN_I2S_DIN    6
#define PIN_DAC_XSMT   7   // PCM5102A soft mute, low = muted
#define PIN_SDA0       8   // breath sensor bus (MS4525DO at 0x28)
#define PIN_SCL0       9
#define PIN_KEY_EN_N   10  // key sensor rail, low = on (P-FET Q1)
#define PIN_KEY_PL     11  // 74HC165 parallel load, low = load
#define PIN_KEY_SCK    12
#define PIN_KEY_QH     13
#define PIN_AMP_EN     15  // TPA6132A2 enable
#define PIN_CHG_STAT1  16
#define PIN_MIDI_TX    17  // TRS MIDI out, UART1
#define PIN_CHG_STAT2  18
#define PIN_LED        21
#define PIN_SDA1       38  // OLED bus
#define PIN_SCL1       39
#define PIN_BTN_UP     40
#define PIN_BTN_DOWN   41
