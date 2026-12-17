#include "ewi_ui.h"

#include <stdio.h>
#include <string.h>

#include "ewi_core.h"
#include "ewi_synth.h"

void ewi_settings_default(ewi_settings *s)
{
    *s = (ewi_settings){.sound = 0, .breath_cc = 2, .breath_14bit = 0, .channel = 0, .transpose = 0, .breath_kpa = 8, .bite_depth = 2, .volume = 8};
}

bool ewi_settings_valid(const ewi_settings *s)
{
    return s->sound < EWI_SYNTH_PRESETS && (s->breath_cc == 2 || s->breath_cc == 11 || s->breath_cc == 7 || s->breath_cc == 1 || s->breath_cc == EWI_BREATH_AT) && s->breath_14bit <= 1 && s->channel <= 15 &&
           s->transpose >= -12 && s->transpose <= 12 && s->breath_kpa >= 4 && s->breath_kpa <= 12 &&
           s->bite_depth <= 4 && s->volume <= 10;
}

static int clamp(int v, int lo, int hi)
{
    return v < lo ? lo : v > hi ? hi : v;
}

static void step(ewi_settings *s, int item, int dir)
{
    static const uint8_t ccs[] = {2, 11, 7, 1, EWI_BREATH_AT};
    switch (item) {
    case 0: s->sound = (s->sound + dir + EWI_SYNTH_PRESETS) % EWI_SYNTH_PRESETS; break;
    case 1: {
        int k = 0;
        while (k < 4 && ccs[k] != s->breath_cc) k++;
        s->breath_cc = ccs[(k + dir + 5) % 5];
        break;
    }
    case 2: s->breath_14bit = !s->breath_14bit; break;
    case 3: s->channel = clamp(s->channel + dir, 0, 15); break;
    case 4: s->transpose = clamp(s->transpose + dir, -12, 12); break;
    case 5: s->breath_kpa = clamp(s->breath_kpa + dir, 4, 12); break;
    case 6: s->bite_depth = clamp(s->bite_depth + dir, 0, 4); break;
    case 7: s->volume = clamp(s->volume + dir, 0, 10); break;
    }
}

static bool menu_close(ewi_menu *m)
{
    const bool save = m->dirty;
    *m = (ewi_menu){.item = -1};
    return save;
}

bool ewi_menu_button(ewi_menu *m, ewi_settings *s, int button)
{
    m->idle_ms = 0;
    if (button == EWI_BTN_MENU) {
        if (++m->item == EWI_MENU_ITEMS) return menu_close(m);
    } else if (m->item >= 0) {
        step(s, m->item, button == EWI_BTN_UP ? 1 : -1);
        m->dirty = true;
    }
    return false;
}

bool ewi_menu_tick(ewi_menu *m, int ms)
{
    if (m->item < 0) return false;
    m->idle_ms += ms;
    return m->idle_ms >= 5000 && menu_close(m);
}

int ewi_charge_state(bool stat1_high, bool stat2_high)
{
    if (stat1_high) return stat2_high ? EWI_CHG_IDLE : EWI_CHG_CHARGING;
    return stat2_high ? EWI_CHG_FAULT : EWI_CHG_FAULT_LATCHED;
}

int ewi_battery_percent(int mv)
{
    static const int16_t curve[][2] = {{3300, 0}, {3500, 5}, {3600, 12}, {3650, 20}, {3700, 30}, {3750, 42},
                                       {3800, 52}, {3900, 66}, {4000, 78}, {4100, 90}, {4200, 100}};
    const int n = sizeof curve / sizeof curve[0];
    if (mv <= curve[0][0]) return 0;
    if (mv >= curve[n - 1][0]) return 100;
    int i = 1;
    while (mv > curve[i][0]) i++;
    return curve[i - 1][1] + (mv - curve[i - 1][0]) * (curve[i][1] - curve[i - 1][1]) / (curve[i][0] - curve[i - 1][0]);
}

bool ewi_led_on(int charge, int percent, uint32_t ms)
{
    if (charge == EWI_CHG_CHARGING) return true;
    if (charge != EWI_CHG_IDLE) return ms % 250 < 125;
    return percent >= 0 && percent < 10 && ms % 2000 < 100;
}

void ewi_note_name(int note, char out[8])
{
    static const char *names[] = {"C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"};
    note &= 0x7F;
    snprintf(out, 8, "%s%d", names[note % 12], note / 12 - 1);
}

// 5x7 ASCII font, 0x20-0x7E; each byte is one column, bit 0 at the top
static const uint8_t font[][5] = {
    {0x00, 0x00, 0x00, 0x00, 0x00}, {0x00, 0x00, 0x5F, 0x00, 0x00}, {0x00, 0x07, 0x00, 0x07, 0x00}, {0x14, 0x7F, 0x14, 0x7F, 0x14},
    {0x24, 0x2A, 0x7F, 0x2A, 0x12}, {0x23, 0x13, 0x08, 0x64, 0x62}, {0x36, 0x49, 0x56, 0x20, 0x50}, {0x00, 0x08, 0x07, 0x03, 0x00},
    {0x00, 0x1C, 0x22, 0x41, 0x00}, {0x00, 0x41, 0x22, 0x1C, 0x00}, {0x2A, 0x1C, 0x7F, 0x1C, 0x2A}, {0x08, 0x08, 0x3E, 0x08, 0x08},
    {0x00, 0x80, 0x70, 0x30, 0x00}, {0x08, 0x08, 0x08, 0x08, 0x08}, {0x00, 0x00, 0x60, 0x60, 0x00}, {0x20, 0x10, 0x08, 0x04, 0x02},
    {0x3E, 0x51, 0x49, 0x45, 0x3E}, {0x00, 0x42, 0x7F, 0x40, 0x00}, {0x72, 0x49, 0x49, 0x49, 0x46}, {0x21, 0x41, 0x49, 0x4D, 0x33},
    {0x18, 0x14, 0x12, 0x7F, 0x10}, {0x27, 0x45, 0x45, 0x45, 0x39}, {0x3C, 0x4A, 0x49, 0x49, 0x31}, {0x41, 0x21, 0x11, 0x09, 0x07},
    {0x36, 0x49, 0x49, 0x49, 0x36}, {0x46, 0x49, 0x49, 0x29, 0x1E}, {0x00, 0x00, 0x14, 0x00, 0x00}, {0x00, 0x40, 0x34, 0x00, 0x00},
    {0x00, 0x08, 0x14, 0x22, 0x41}, {0x14, 0x14, 0x14, 0x14, 0x14}, {0x00, 0x41, 0x22, 0x14, 0x08}, {0x02, 0x01, 0x59, 0x09, 0x06},
    {0x3E, 0x41, 0x5D, 0x59, 0x4E}, {0x7C, 0x12, 0x11, 0x12, 0x7C}, {0x7F, 0x49, 0x49, 0x49, 0x36}, {0x3E, 0x41, 0x41, 0x41, 0x22},
    {0x7F, 0x41, 0x41, 0x41, 0x3E}, {0x7F, 0x49, 0x49, 0x49, 0x41}, {0x7F, 0x09, 0x09, 0x09, 0x01}, {0x3E, 0x41, 0x41, 0x51, 0x73},
    {0x7F, 0x08, 0x08, 0x08, 0x7F}, {0x00, 0x41, 0x7F, 0x41, 0x00}, {0x20, 0x40, 0x41, 0x3F, 0x01}, {0x7F, 0x08, 0x14, 0x22, 0x41},
    {0x7F, 0x40, 0x40, 0x40, 0x40}, {0x7F, 0x02, 0x1C, 0x02, 0x7F}, {0x7F, 0x04, 0x08, 0x10, 0x7F}, {0x3E, 0x41, 0x41, 0x41, 0x3E},
    {0x7F, 0x09, 0x09, 0x09, 0x06}, {0x3E, 0x41, 0x51, 0x21, 0x5E}, {0x7F, 0x09, 0x19, 0x29, 0x46}, {0x26, 0x49, 0x49, 0x49, 0x32},
    {0x03, 0x01, 0x7F, 0x01, 0x03}, {0x3F, 0x40, 0x40, 0x40, 0x3F}, {0x1F, 0x20, 0x40, 0x20, 0x1F}, {0x3F, 0x40, 0x38, 0x40, 0x3F},
    {0x63, 0x14, 0x08, 0x14, 0x63}, {0x03, 0x04, 0x78, 0x04, 0x03}, {0x61, 0x59, 0x49, 0x4D, 0x43}, {0x00, 0x7F, 0x41, 0x41, 0x41},
    {0x02, 0x04, 0x08, 0x10, 0x20}, {0x00, 0x41, 0x41, 0x41, 0x7F}, {0x04, 0x02, 0x01, 0x02, 0x04}, {0x40, 0x40, 0x40, 0x40, 0x40},
    {0x00, 0x03, 0x07, 0x08, 0x00}, {0x20, 0x54, 0x54, 0x78, 0x40}, {0x7F, 0x28, 0x44, 0x44, 0x38}, {0x38, 0x44, 0x44, 0x44, 0x28},
    {0x38, 0x44, 0x44, 0x28, 0x7F}, {0x38, 0x54, 0x54, 0x54, 0x18}, {0x00, 0x08, 0x7E, 0x09, 0x02}, {0x18, 0xA4, 0xA4, 0x9C, 0x78},
    {0x7F, 0x08, 0x04, 0x04, 0x78}, {0x00, 0x44, 0x7D, 0x40, 0x00}, {0x20, 0x40, 0x40, 0x3D, 0x00}, {0x7F, 0x10, 0x28, 0x44, 0x00},
    {0x00, 0x41, 0x7F, 0x40, 0x00}, {0x7C, 0x04, 0x78, 0x04, 0x78}, {0x7C, 0x08, 0x04, 0x04, 0x78}, {0x38, 0x44, 0x44, 0x44, 0x38},
    {0xFC, 0x18, 0x24, 0x24, 0x18}, {0x18, 0x24, 0x24, 0x18, 0xFC}, {0x7C, 0x08, 0x04, 0x04, 0x08}, {0x48, 0x54, 0x54, 0x54, 0x24},
    {0x04, 0x04, 0x3F, 0x44, 0x24}, {0x3C, 0x40, 0x40, 0x20, 0x7C}, {0x1C, 0x20, 0x40, 0x20, 0x1C}, {0x3C, 0x40, 0x30, 0x40, 0x3C},
    {0x44, 0x28, 0x10, 0x28, 0x44}, {0x4C, 0x90, 0x90, 0x90, 0x7C}, {0x44, 0x64, 0x54, 0x4C, 0x44}, {0x00, 0x08, 0x36, 0x41, 0x00},
    {0x00, 0x00, 0x77, 0x00, 0x00}, {0x00, 0x41, 0x36, 0x08, 0x00}, {0x02, 0x01, 0x02, 0x04, 0x02},
};

void ewi_fb_clear(ewi_fb *fb)
{
    memset(fb, 0, sizeof *fb);
}

static void dot(ewi_fb *fb, int x, int y)
{
    if (x >= 0 && x < 128 && y >= 0 && y < 64) fb->px[y >> 3][x] |= 1 << (y & 7);
}

static void fill(ewi_fb *fb, int x, int y, int w, int h)
{
    for (int i = 0; i < w; i++)
        for (int j = 0; j < h; j++) dot(fb, x + i, y + j);
}

void ewi_fb_text(ewi_fb *fb, int x, int y, const char *text, int scale)
{
    for (; *text; text++, x += 6 * scale) {
        const int c = *text < 0x20 || *text > 0x7E ? '?' : *text;
        for (int col = 0; col < 5; col++)
            for (int row = 0; row < 8; row++)
                if (font[c - 0x20][col] >> row & 1) fill(fb, x + col * scale, y + row * scale, scale, scale);
    }
}

static int text_width(const char *t, int scale)
{
    return (int)strlen(t) * 6 * scale - scale;
}

void ewi_ui_draw(ewi_fb *fb, const ewi_menu *m, const ewi_settings *s, const ewi_ui_status *st)
{
    static const char *labels[EWI_MENU_ITEMS] = {"Sound", "Breath out", "14-bit breath", "MIDI channel", "Transpose", "Breath range", "Vibrato (bite)", "Synth volume"};
    char t[24];
    ewi_fb_clear(fb);
    if (m->item < 0) {
        ewi_fb_text(fb, 0, 0, st->usb ? "USB" : "", 1);
        ewi_fb_text(fb, 24, 0, st->ble ? "BLE" : "", 1);
        snprintf(t, sizeof t, "CH%d", s->channel + 1);
        ewi_fb_text(fb, 50, 0, t, 1);
        static const char *charge[] = {"", "CHG ", "FAULT ", "FAULT "};
        if (st->battery >= 0) snprintf(t, sizeof t, "%s%d%%", charge[st->charge & 3], st->battery);
        else snprintf(t, sizeof t, "%s", charge[st->charge & 3]);
        ewi_fb_text(fb, 128 - text_width(t, 1), 0, t, 1);
        if (st->note >= 0) {
            ewi_note_name(st->note, t);
            ewi_fb_text(fb, (128 - text_width(t, 4)) / 2, 14, t, 4);
        }
        // breath bar: outline, then a fill as wide as the breath
        fill(fb, 0, 54, 128, 1), fill(fb, 0, 63, 128, 1), fill(fb, 0, 54, 1, 10), fill(fb, 127, 54, 1, 10);
        const float b = st->breath < 0 ? 0 : st->breath > 1 ? 1 : st->breath;
        fill(fb, 2, 56, (int)(b * 124), 6);
        return;
    }
    snprintf(t, sizeof t, "%d/%d", m->item + 1, EWI_MENU_ITEMS);
    ewi_fb_text(fb, 0, 0, "Settings", 1);
    ewi_fb_text(fb, 128 - text_width(t, 1), 0, t, 1);
    ewi_fb_text(fb, 0, 14, labels[m->item], 1);
    switch (m->item) {
    case 0: snprintf(t, sizeof t, "%s", ewi_synth_preset_name(s->sound)); break;
    case 1:
        if (s->breath_cc == EWI_BREATH_AT) snprintf(t, sizeof t, "Aftertouch");
        else snprintf(t, sizeof t, "CC%d", s->breath_cc);
        break;
    case 2: snprintf(t, sizeof t, "%s", s->breath_cc == EWI_BREATH_AT ? "n/a (AT)" : s->breath_14bit ? "On" : "Off"); break;
    case 3: snprintf(t, sizeof t, "%d", s->channel + 1); break;
    case 4: snprintf(t, sizeof t, "%+d", s->transpose); break;
    case 5: snprintf(t, sizeof t, "%d kPa", s->breath_kpa); break;
    case 6: s->bite_depth ? snprintf(t, sizeof t, "%d", s->bite_depth) : snprintf(t, sizeof t, "Off"); break;
    case 7: snprintf(t, sizeof t, "%d", s->volume); break;
    }
    ewi_fb_text(fb, 0, 28, t, 2);
    ewi_fb_text(fb, 0, 56, "MENU next  UP/DN set", 1);
}

void ewi_ui_draw_diag(ewi_fb *fb, const ewi_diag *d)
{
    static const char *charge[] = {"idle", "CHG", "FAULT", "FAULT!"};
    char t[24];
    ewi_fb_clear(fb);
    snprintf(t, sizeof t, "DIAG %s %s", d->usb ? "USB" : "", d->ble ? "BLE" : "");
    ewi_fb_text(fb, 0, 0, t, 1);
    // one 3x7 box per key, filled when pressed: K01-K12 (upper board), then K13-K22 (lower board)
    ewi_fb_text(fb, 0, 10, "UP", 1), ewi_fb_text(fb, 0, 19, "LO", 1);
    for (int k = 1; k <= 22; k++) {
        const int x = 16 + (k <= 12 ? k - 1 : k - 13) * 5, y = k <= 12 ? 10 : 19;
        const bool on = d->keys >> (k - 1) & 1;
        if (on) fill(fb, x, y, 3, 7);
        else fill(fb, x, y, 3, 1), fill(fb, x, y + 6, 3, 1), fill(fb, x, y, 1, 7), fill(fb, x + 2, y, 1, 7);
    }
    snprintf(t, sizeof t, "Breath %6.0f Pa", d->breath_pa);
    ewi_fb_text(fb, 0, 29, t, 1);
    snprintf(t, sizeof t, "Bite   %6d", d->bite);
    ewi_fb_text(fb, 0, 38, t, 1);
    snprintf(t, sizeof t, "Cell %5d mV %s", d->cell_mv, charge[d->charge & 3]);
    ewi_fb_text(fb, 0, 47, t, 1);
    ewi_fb_text(fb, 0, 56, "UP+DOWN 1 s: exit", 1);
}
