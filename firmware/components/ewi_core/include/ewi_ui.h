// Settings, the three-button menu and the 128x64 OLED screens. No ESP-IDF calls.
#pragma once

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint8_t sound;       // synth preset, 0 to EWI_SYNTH_PRESETS - 1
    uint8_t breath_cc;   // 2, 11, 7, 1 or EWI_BREATH_AT (SPEC R9)
    uint8_t breath_14bit; // 1: breath CC as 14-bit MSB/LSB pairs
    uint8_t channel;     // 0-15, shown as 1-16
    int8_t transpose;    // -12 to +12 semitones
    uint8_t breath_kpa;  // breath pressure for full scale, 4-12 kPa
    uint8_t bite_depth;  // vibrato depth 0 (off) to 4
    uint8_t volume;      // synth volume 0-10
} ewi_settings;

void ewi_settings_default(ewi_settings *s);
bool ewi_settings_valid(const ewi_settings *s);

enum { EWI_BTN_MENU, EWI_BTN_UP, EWI_BTN_DOWN };
#define EWI_MENU_ITEMS 8

typedef struct {
    int item;     // -1 = home screen, else the setting shown
    int idle_ms;
    bool dirty;
} ewi_menu;

// MENU opens the menu and steps through the settings, closing after the last one; UP and DOWN
// change the setting shown. Both return true when the menu just closed with changes to save.
bool ewi_menu_button(ewi_menu *m, ewi_settings *s, int button);
bool ewi_menu_tick(ewi_menu *m, int ms);  // closes the menu after 5 s without a press

void ewi_note_name(int note, char out[8]);  // 61 -> "C#4"

// SSD1306 page layout: bit (y % 8) of px[y / 8][x]
typedef struct {
    uint8_t px[8][128];
} ewi_fb;

void ewi_fb_clear(ewi_fb *fb);
void ewi_fb_text(ewi_fb *fb, int x, int y, const char *text, int scale);

// BQ25185 charger state from its open-drain STAT pins (datasheet SLUSF65B, Table 6-2).
// "Idle" covers charge done, no USB power, and charging disabled: the pins can't tell them apart.
enum { EWI_CHG_IDLE, EWI_CHG_CHARGING, EWI_CHG_FAULT, EWI_CHG_FAULT_LATCHED };
int ewi_charge_state(bool stat1_high, bool stat2_high);

// Li-ion state of charge (0-100) from cell voltage in mV, along a typical rest-voltage curve.
// shortcut: no load compensation, so it reads a few percent low while the synth plays; fine for a gauge
int ewi_battery_percent(int mv);

// Status LED at time ms: on while charging, 4 Hz blink on a fault, a 100 ms flash every 2 s below 10 %.
bool ewi_led_on(int charge, int percent, uint32_t ms);

typedef struct {
    int battery;   // percent, or -1 before the first reading
    int charge;    // EWI_CHG_*
    int note;      // sounding note, or -1
    float breath;  // 0-1
    bool usb, ble; // a host is connected
} ewi_ui_status;

void ewi_ui_draw(ewi_fb *fb, const ewi_menu *m, const ewi_settings *s, const ewi_ui_status *st);

// Bring-up diagnostics screen (docs/bringup.md): raw sensor and power readings.
typedef struct {
    uint32_t keys;    // pressed-key mask, bit k-1 = key k
    float breath_pa;  // after the power-on zero
    int bite;         // ADC counts, 0-4095
    int cell_mv;
    int charge;       // EWI_CHG_*
    bool usb, ble;
} ewi_diag;

void ewi_ui_draw_diag(ewi_fb *fb, const ewi_diag *d);
