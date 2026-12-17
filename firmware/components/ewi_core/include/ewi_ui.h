// Settings, the three-button menu and the 128x64 OLED screens. No ESP-IDF calls.
#pragma once

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint8_t breath_cc;   // 2, 11, 7 or 1 (SPEC R9)
    uint8_t channel;     // 0-15, shown as 1-16
    int8_t transpose;    // -12 to +12 semitones
    uint8_t breath_kpa;  // breath pressure for full scale, 4-12 kPa
    uint8_t bite_depth;  // vibrato depth 0 (off) to 4
    uint8_t volume;      // synth volume 0-10
} ewi_settings;

void ewi_settings_default(ewi_settings *s);
bool ewi_settings_valid(const ewi_settings *s);

enum { EWI_BTN_MENU, EWI_BTN_UP, EWI_BTN_DOWN };
#define EWI_MENU_ITEMS 6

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

typedef struct {
    int note;      // sounding note, or -1
    float breath;  // 0-1
    bool usb, ble; // a host is connected
} ewi_ui_status;

void ewi_ui_draw(ewi_fb *fb, const ewi_menu *m, const ewi_settings *s, const ewi_ui_status *st);
