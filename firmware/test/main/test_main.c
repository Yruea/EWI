// Unit tests for components/ewi_core. Run on an emulated ESP32-S3: firmware/README.md.
#include <stdio.h>
#include <string.h>

#include "ewi_core.h"
#include "ewi_synth.h"
#include "ewi_ui.h"
#include <math.h>
#include "unity.h"

#define K(k) EWI_KEY(k)
static const uint32_t LH = K(K_B) | K(K_A) | K(K_G), RH = K(K_F) | K(K_E) | K(K_D);

void setUp(void) {}
void tearDown(void) {}

static void test_chain_decoding(void)
{
    TEST_ASSERT_EQUAL_HEX32(0, ewi_keys_from_chain((uint8_t[]){0xFF, 0xFF, 0xFF, 0xFF}));
    TEST_ASSERT_EQUAL_HEX32(0, ewi_keys_from_chain((uint8_t[]){0xFF, 0x0F, 0xFF, 0x03}));  // unused D4-D7 tied low
    TEST_ASSERT_EQUAL_HEX32(K(K_OCTAVE), ewi_keys_from_chain((uint8_t[]){0xFE, 0xFF, 0xFF, 0xFF}));
    TEST_ASSERT_EQUAL_HEX32(K(K_LOW_BB), ewi_keys_from_chain((uint8_t[]){0xFF, 0xF7, 0xFF, 0xFF}));
    TEST_ASSERT_EQUAL_HEX32(K(K_HIGH_E), ewi_keys_from_chain((uint8_t[]){0xFF, 0xFF, 0xFE, 0xFF}));
    TEST_ASSERT_EQUAL_HEX32(K(K_LOW_C), ewi_keys_from_chain((uint8_t[]){0xFF, 0xFF, 0xFF, 0xFD}));
}

static void test_fingering(void)
{
    const struct { uint32_t keys; int note; } cases[] = {
        {0, 73},                                   // C# open
        {K(K_A), 72},                              // C
        {K(K_B) | K(K_SIDE_C), 72},                // side C
        {K(K_B), 71},                              // B
        {K(K_B) | K(K_BIS), 70},                   // bis Bb
        {K(K_B) | K(K_F), 70},                     // 1+1 Bb
        {K(K_B) | K(K_SIDE_BB), 70},               // side Bb
        {K(K_B) | K(K_A), 69},                     // A
        {LH | K(K_GS), 68},                        // G#
        {LH, 67},                                  // G
        {LH | K(K_E), 66},                         // fork F#
        {LH | K(K_ALT_FS), 66},                    // alternate F#
        {LH | K(K_F), 65},                         // F
        {LH | K(K_F) | K(K_E), 64},                // E
        {LH | RH | K(K_LOW_EB), 63},               // Eb
        {LH | RH, 62},                             // D
        {LH | RH | K(K_LOW_CS), 61},               // C#
        {LH | RH | K(K_LOW_C), 60},                // C
        {LH | RH | K(K_LOW_B), 59},                // B
        {LH | RH | K(K_LOW_BB), 58},               // Bb: lowest note
        {LH | RH | K(K_OCTAVE), 74},               // octave D
        {K(K_OCTAVE), 85},                         // octave C#
        {K(K_OCTAVE) | K(K_PALM_D), 86},           // palm D
        {K(K_OCTAVE) | K(K_PALM_D) | K(K_PALM_EB), 87},
        {K(K_OCTAVE) | K(K_PALM_D) | K(K_PALM_EB) | K(K_HIGH_E), 88},
        {K(K_OCTAVE) | K(K_PALM_D) | K(K_PALM_EB) | K(K_HIGH_E) | K(K_PALM_F), 89},
        {K(K_OCTAVE) | K(K_PALM_D) | K(K_PALM_EB) | K(K_HIGH_E) | K(K_PALM_F) | K(K_HIGH_FS), 90},  // highest
    };
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; i++) {
        char msg[32];
        snprintf(msg, sizeof msg, "case %u", (unsigned)i);
        TEST_ASSERT_EQUAL_INT_MESSAGE(cases[i].note, ewi_fingering_note(cases[i].keys), msg);
    }
}

static void test_lowpass_time_constant(void)
{
    ewi_lowpass f;
    ewi_lowpass_init(&f, 80.0f, 2000.0f);
    float y = 0;
    for (int i = 0; i < 4; i++) y = ewi_lowpass_step(&f, 1.0f);  // tau = 1 / (2 pi 80 Hz) = 2 ms = 4 samples
    TEST_ASSERT_FLOAT_WITHIN(0.03f, 0.632f, y);
}

static void test_ms4525_scale(void)
{
    TEST_ASSERT_FLOAT_WITHIN(0.5f, 0.0f, ewi_ms4525_pa(1638));
    TEST_ASSERT_FLOAT_WITHIN(1.0f, 6894.76f, ewi_ms4525_pa(14745));
    TEST_ASSERT_FLOAT_WITHIN(0.5f, 0.0f, ewi_ms4525_pa(0xC000 | 1638));  // status bits ignored
}

static uint8_t sent[32][3];
static int n_sent;
static void record(uint8_t s, uint8_t a, uint8_t b)
{
    TEST_ASSERT_TRUE_MESSAGE(n_sent < 32, "test MIDI log full");  // fail the test, never overrun the log
    sent[n_sent][0] = s, sent[n_sent][1] = a, sent[n_sent][2] = b;
    n_sent++;
}
static int notes_sent(uint8_t type)
{
    int n = 0;
    for (int i = 0; i < n_sent; i++) n += (sent[i][0] & 0xF0) == type;
    return n;
}

static void test_voice(void)
{
    ewi_voice v;
    ewi_voice_init(&v);
    n_sent = 0;
    for (int i = 0; i < 10; i++) ewi_voice_update(&v, 0.01f, 62, record);  // below threshold: breath CC only
    TEST_ASSERT_EQUAL(0, notes_sent(0x90));
    TEST_ASSERT_EQUAL_HEX8(0xB0, sent[0][0]);
    TEST_ASSERT_EQUAL(2, sent[0][1]);

    ewi_voice_update(&v, 0.5f, 62, record);  // note on, velocity from breath
    TEST_ASSERT_EQUAL(1, notes_sent(0x90));
    TEST_ASSERT_EQUAL(62, v.note);

    n_sent = 0;
    ewi_voice_update(&v, 0.03f, 62, record);  // between off and on: hysteresis holds the note
    TEST_ASSERT_EQUAL(0, notes_sent(0x80));

    n_sent = 0;
    ewi_voice_update(&v, 0.5f, 65, record);  // fingering not settled yet
    ewi_voice_update(&v, 0.5f, 64, record);  // a passing fingering
    TEST_ASSERT_EQUAL(62, v.note);
    for (int i = 0; i < 3; i++) ewi_voice_update(&v, 0.5f, 64, record);
    TEST_ASSERT_EQUAL(64, v.note);
    TEST_ASSERT_EQUAL(1, notes_sent(0x90));  // 65 never sounded
    int on = -1, off = -1;
    for (int i = 0; i < n_sent; i++) {
        if ((sent[i][0] & 0xF0) == 0x90) on = i;
        if ((sent[i][0] & 0xF0) == 0x80) off = i;
    }
    TEST_ASSERT_TRUE(on < off);  // legato: new note on first
    TEST_ASSERT_EQUAL(62, sent[off][1]);

    n_sent = 0;
    ewi_voice_update(&v, 0.0f, 64, record);
    TEST_ASSERT_EQUAL(1, notes_sent(0x80));
    TEST_ASSERT_EQUAL(-1, v.note);
}

static void test_aftertouch_breath(void)
{
    TEST_ASSERT_EQUAL(2, ewi_midi_len(0xD3));
    TEST_ASSERT_EQUAL(2, ewi_midi_len(0xC0));
    TEST_ASSERT_EQUAL(3, ewi_midi_len(0xB0));
    TEST_ASSERT_EQUAL(3, ewi_midi_len(0xE0));

    ewi_voice v;
    ewi_voice_init(&v);
    v.breath_cc = EWI_BREATH_AT;
    v.channel = 2;
    n_sent = 0;
    ewi_voice_update(&v, 0.5f, 62, record);
    TEST_ASSERT_EQUAL_HEX8(0xD2, sent[0][0]);  // channel pressure on channel 3
    TEST_ASSERT_EQUAL(64, sent[0][1]);
    TEST_ASSERT_EQUAL(0, notes_sent(0xB0));

    ewi_blemidi p;
    ewi_blemidi_reset(&p, 20);
    TEST_ASSERT_TRUE(ewi_blemidi_add(&p, 5, 0xD0, 64, 0));
    TEST_ASSERT_EQUAL(4, p.len);  // header, timestamp, status, pressure: no third byte
    TEST_ASSERT_EQUAL_HEX8_ARRAY(((uint8_t[]){0x80, 0x85, 0xD0, 64}), p.buf, 4);
    TEST_ASSERT_TRUE(ewi_blemidi_add(&p, 5, 0xD0, 65, 0));
    TEST_ASSERT_EQUAL(7, p.len);

    ewi_synth s;
    ewi_synth_init(&s, 48000);
    ewi_synth_midi(&s, 0xD0, 100, 0);
    TEST_ASSERT_EQUAL_FLOAT(0.0f, s.breath);  // the synth ignores aftertouch while breath is a CC
    s.breath_cc = EWI_BREATH_AT;
    ewi_synth_midi(&s, 0xD0, 127, 0);
    TEST_ASSERT_EQUAL_FLOAT(1.0f, s.breath);
    ewi_synth_midi(&s, 0xB0, 2, 0);
    TEST_ASSERT_EQUAL_FLOAT(1.0f, s.breath);  // and CC2 no longer moves it

    ewi_settings set;
    ewi_settings_default(&set);
    ewi_menu m = {.item = 1};  // Breath out
    ewi_menu_button(&m, &set, EWI_BTN_DOWN);
    TEST_ASSERT_EQUAL(EWI_BREATH_AT, set.breath_cc);  // wraps from CC2 to aftertouch
    TEST_ASSERT_TRUE(ewi_settings_valid(&set));
    ewi_menu_button(&m, &set, EWI_BTN_UP);
    TEST_ASSERT_EQUAL(2, set.breath_cc);
}

static void test_breath_14bit(void)
{
    ewi_voice v;
    ewi_voice_init(&v);
    v.hires = true;
    v.breath_cc = 11;
    n_sent = 0;
    ewi_voice_update(&v, 0.5f, 62, record);  // 8192 = MSB 64, LSB 0
    TEST_ASSERT_EQUAL(2, notes_sent(0xB0));
    TEST_ASSERT_EQUAL_UINT8_ARRAY(((uint8_t[]){0xB0, 11, 64}), sent[0], 3);
    TEST_ASSERT_EQUAL_UINT8_ARRAY(((uint8_t[]){0xB0, 43, 0}), sent[1], 3);

    const float count = 1.0f / 16383.0f;
    n_sent = 0;
    for (int i = 0; i < 5; i++) ewi_voice_update(&v, 0.5f + 2 * count, 62, record);
    TEST_ASSERT_EQUAL(0, notes_sent(0xB0));  // 2 counts: inside the deadband

    n_sent = 0;
    ewi_voice_update(&v, 0.5f + 10 * count, 62, record);
    TEST_ASSERT_EQUAL(1, notes_sent(0xB0));  // MSB unchanged: LSB only
    TEST_ASSERT_EQUAL_UINT8_ARRAY(((uint8_t[]){0xB0, 43, 10}), sent[0], 3);

    n_sent = 0;
    ewi_voice_update(&v, 0.6f, 62, record);
    ewi_voice_update(&v, 0.6f, 62, record);
    TEST_ASSERT_EQUAL(0, notes_sent(0xB0));  // within 3 ms of the last pair
    ewi_voice_update(&v, 0.6f, 62, record);
    TEST_ASSERT_EQUAL(2, notes_sent(0xB0));

    n_sent = 0;
    ewi_voice_update(&v, 0.0f, 62, record);  // rest goes out at once, gap or not
    TEST_ASSERT_EQUAL_UINT8_ARRAY(((uint8_t[]){0xB0, 11, 0}), sent[0], 3);
    TEST_ASSERT_EQUAL_UINT8_ARRAY(((uint8_t[]){0xB0, 43, 0}), sent[1], 3);

    v.breath_cc = EWI_BREATH_AT;  // aftertouch has no 14-bit form
    n_sent = 0;
    ewi_voice_update(&v, 0.5f, 62, record);
    TEST_ASSERT_EQUAL_HEX8(0xD0, sent[0][0]);
}

static void test_latency_tools(void)
{
    float b;
    int n;
    ewi_latency_stimulus(0, &b, &n);
    TEST_ASSERT_TRUE(b > 0.5f && n == 62);
    ewi_latency_stimulus(150, &b, &n);
    TEST_ASSERT_TRUE(b > 0.5f && n == 64);
    ewi_latency_stimulus(250, &b, &n);
    TEST_ASSERT_EQUAL_FLOAT(0.0f, b);
    ewi_latency_stimulus(300 + 50, &b, &n);
    TEST_ASSERT_TRUE(b > 0.5f && n == 62);  // repeats every 300 ms

    // the stimulus through the voice: one onset, one legato change after the settle time, one note off
    ewi_voice v;
    ewi_voice_init(&v);
    ewi_lowpass lp;
    ewi_lowpass_init(&lp, 80.0f, 1000.0f);
    int onset = -1, legato = -1, off = -1;
    for (uint32_t ms = 0; ms < 600; ms++) {  // the second cycle shows the steady state
        ewi_latency_stimulus(ms, &b, &n);
        const int before = v.note;
        n_sent = 0;  // only the note state matters here
        ewi_voice_update(&v, ewi_lowpass_step(&lp, b), n, record);
        if (before < 0 && v.note >= 0) onset = ms;
        if (before >= 0 && v.note >= 0 && v.note != before) legato = ms;
        if (before >= 0 && v.note < 0) off = ms;
    }
    TEST_ASSERT_EQUAL(300, onset);                    // breath passes 5 % on its first filtered tick
    TEST_ASSERT_EQUAL(403, legato);                   // 3 ms fingering settle
    TEST_ASSERT_TRUE(off > 500 && off < 515);         // breath decays through the 80 Hz filter to below 2 %

    uint8_t x[12];
    ewi_latency_sysex(x, EWI_LAT_LEGATO, 4321, 1234567);
    TEST_ASSERT_EQUAL_HEX8_ARRAY(((uint8_t[]){0xF0, 0x7D, 'E', 'L', 2}), x, 5);
    TEST_ASSERT_EQUAL_UINT32(4321, x[5] << 14 | x[6] << 7 | x[7]);
    TEST_ASSERT_EQUAL_UINT32(1234567, x[8] << 14 | x[9] << 7 | x[10]);
    for (int i = 1; i < 11; i++) TEST_ASSERT_TRUE(x[i] < 0x80);  // SysEx data bytes stay 7-bit
    TEST_ASSERT_EQUAL_HEX8(0xF7, x[11]);
}

static void test_bite_bend(void)
{
    TEST_ASSERT_EQUAL_UINT16(8192, ewi_bite_bend(0.4f, 0.4f, 1.0f));
    TEST_ASSERT_TRUE(ewi_bite_bend(0.5f, 0.4f, 1.0f) > 8192);
    TEST_ASSERT_EQUAL_UINT16(0, ewi_bite_bend(0.0f, 1.0f, 2.0f));
    TEST_ASSERT_EQUAL_UINT16(16383, ewi_bite_bend(1.0f, 0.0f, 2.0f));
}

#define FS 48000
static float buf[FS];

// one second of output; returns RMS, and the pitch from rising zero crossings
static float play(ewi_synth *s, float *hz)
{
    for (int i = 0; i < FS; i += 48) ewi_synth_render(s, buf + i, 48);
    float sum = 0;
    int ups = 0;
    for (int i = FS / 2; i < FS; i++) {  // second half: glide and level have settled
        sum += buf[i] * buf[i];
        ups += buf[i - 1] < 0 && buf[i] >= 0;
        TEST_ASSERT_TRUE(buf[i] >= -1.0f && buf[i] <= 1.0f);
    }
    if (hz) *hz = ups * 2.0f;
    return sqrtf(sum / (FS / 2));
}

static void test_synth_silent_without_note(void)
{
    ewi_synth s;
    ewi_synth_init(&s, FS);
    ewi_synth_midi(&s, 0xB0, 2, 100);
    TEST_ASSERT_EQUAL_FLOAT(0.0f, play(&s, NULL));
}

static void test_synth_pitch_and_breath(void)
{
    ewi_synth s;
    ewi_synth_init(&s, FS);
    s.cutoff_max_hz = 600;  // low cutoff and a pure saw: one rising zero crossing per cycle gives the pitch
    s.saw_mix = 1.0f;
    float hz, soft, loud;
    ewi_synth_midi(&s, 0x90, 69, 100);
    ewi_synth_midi(&s, 0xB0, 2, 30);
    soft = play(&s, &hz);
    TEST_ASSERT_FLOAT_WITHIN(4.0f, 440.0f, hz);
    ewi_synth_midi(&s, 0xB0, 2, 127);
    loud = play(&s, NULL);
    TEST_ASSERT_TRUE(loud > 2 * soft);

    ewi_synth_midi(&s, 0x90, 57, 100);  // legato down an octave: old note off comes after
    ewi_synth_midi(&s, 0x80, 69, 0);
    play(&s, &hz);
    TEST_ASSERT_FLOAT_WITHIN(3.0f, 220.0f, hz);

    ewi_synth_midi(&s, 0xE0, 0x7F, 0x7F);  // full bend up: +1 semitone
    play(&s, &hz);
    TEST_ASSERT_FLOAT_WITHIN(3.0f, 233.1f, hz);

    ewi_synth_midi(&s, 0x80, 57, 0);
    play(&s, NULL);
    TEST_ASSERT_EQUAL_FLOAT(0.0f, play(&s, NULL));
}

static void test_synth_presets(void)
{
    for (int p = 0; p < EWI_SYNTH_PRESETS; p++) {
        ewi_synth s;
        ewi_synth_init(&s, FS);
        ewi_synth_preset(&s, p);
        ewi_synth_midi(&s, 0x90, 62, 100);
        ewi_synth_midi(&s, 0xB0, 2, 127);
        const float rms = play(&s, NULL);  // play() also checks every sample is within -1..1
        TEST_ASSERT_TRUE_MESSAGE(rms > 0.02f && rms == rms, ewi_synth_preset_name(p));  // sounds, and not NaN
    }
    ewi_synth s;
    ewi_synth_init(&s, FS);
    ewi_synth_preset(&s, 4);
    TEST_ASSERT_EQUAL_STRING("Bass", ewi_synth_preset_name(4));
    s.saw_mix = 1.0f, s.cutoff_max_hz = 600, s.resonance = 0;  // clean saw, so zero crossings give the pitch
    ewi_synth_midi(&s, 0x90, 69, 100);
    ewi_synth_midi(&s, 0xB0, 2, 127);
    float hz;
    play(&s, &hz);
    TEST_ASSERT_FLOAT_WITHIN(3.0f, 220.0f, hz);  // A4 fingered, A3 sounds
    TEST_ASSERT_EQUAL_STRING("Lead", ewi_synth_preset_name(99));
}

static void test_blemidi_packet(void)
{
    ewi_blemidi p;
    ewi_blemidi_reset(&p, 20);  // default ATT MTU 23
    TEST_ASSERT_TRUE(ewi_blemidi_add(&p, 0x1234, 0x90, 62, 100));
    TEST_ASSERT_EQUAL_HEX8_ARRAY(((uint8_t[]){0xA4, 0xB4, 0x90, 62, 100}), p.buf, 5);  // 0x1234: high 0x24, low 0x34
    TEST_ASSERT_TRUE(ewi_blemidi_add(&p, 0x1235, 0xB0, 2, 64));
    TEST_ASSERT_EQUAL_HEX8_ARRAY(((uint8_t[]){0xB5, 0xB0, 2, 64}), p.buf + 5, 4);  // no second header
    TEST_ASSERT_TRUE(ewi_blemidi_add(&p, 0x1235, 0xB0, 2, 65));
    TEST_ASSERT_TRUE(ewi_blemidi_add(&p, 0x1235, 0xB0, 2, 66));
    TEST_ASSERT_EQUAL(17, p.len);
    TEST_ASSERT_FALSE(ewi_blemidi_add(&p, 0x1235, 0xB0, 2, 67));  // 21 bytes would not fit in 20
    TEST_ASSERT_EQUAL(17, p.len);
    ewi_blemidi_reset(&p, 20);
    TEST_ASSERT_TRUE(ewi_blemidi_add(&p, 0x1FFF, 0xE0, 0x7F, 0x7F));
    TEST_ASSERT_EQUAL_HEX8(0xBF, p.buf[0]);
    TEST_ASSERT_EQUAL_HEX8(0xFF, p.buf[1]);
}

static void test_menu(void)
{
    ewi_settings s;
    ewi_settings_default(&s);
    TEST_ASSERT_TRUE(ewi_settings_valid(&s));
    ewi_menu m = {.item = -1};
    TEST_ASSERT_FALSE(ewi_menu_button(&m, &s, EWI_BTN_UP));  // home screen: UP does nothing
    TEST_ASSERT_EQUAL(-1, m.item);
    ewi_menu_button(&m, &s, EWI_BTN_MENU);
    TEST_ASSERT_EQUAL(0, m.item);
    ewi_menu_button(&m, &s, EWI_BTN_DOWN);
    TEST_ASSERT_EQUAL(EWI_SYNTH_PRESETS - 1, s.sound);  // sounds wrap around
    ewi_menu_button(&m, &s, EWI_BTN_MENU);
    ewi_menu_button(&m, &s, EWI_BTN_UP);
    TEST_ASSERT_EQUAL(11, s.breath_cc);
    ewi_menu_button(&m, &s, EWI_BTN_DOWN);
    ewi_menu_button(&m, &s, EWI_BTN_DOWN);
    TEST_ASSERT_EQUAL(EWI_BREATH_AT, s.breath_cc);  // wraps: 2, 11, 7, 1, aftertouch
    ewi_menu_button(&m, &s, EWI_BTN_MENU);
    ewi_menu_button(&m, &s, EWI_BTN_UP);
    TEST_ASSERT_EQUAL(1, s.breath_14bit);
    ewi_menu_button(&m, &s, EWI_BTN_MENU);
    for (int i = 0; i < 20; i++) ewi_menu_button(&m, &s, EWI_BTN_UP);
    TEST_ASSERT_EQUAL(15, s.channel);  // stops at channel 16
    TEST_ASSERT_TRUE(ewi_settings_valid(&s));
    for (int i = 4; i < EWI_MENU_ITEMS; i++) TEST_ASSERT_FALSE(ewi_menu_button(&m, &s, EWI_BTN_MENU));
    TEST_ASSERT_TRUE(ewi_menu_button(&m, &s, EWI_BTN_MENU));  // past the last item: closes, save
    TEST_ASSERT_EQUAL(-1, m.item);

    ewi_menu_button(&m, &s, EWI_BTN_MENU);
    TEST_ASSERT_FALSE(ewi_menu_tick(&m, 4990));
    TEST_ASSERT_FALSE(ewi_menu_tick(&m, 10));  // timed out with nothing changed: no save
    TEST_ASSERT_EQUAL(-1, m.item);

    s.volume = 11;
    TEST_ASSERT_FALSE(ewi_settings_valid(&s));
}

static void test_screen(void)
{
    char name[8];
    ewi_note_name(61, name);
    TEST_ASSERT_EQUAL_STRING("C#4", name);
    ewi_note_name(58, name);
    TEST_ASSERT_EQUAL_STRING("Bb3", name);

    ewi_fb fb;
    ewi_fb_clear(&fb);
    ewi_fb_text(&fb, 0, 0, "I", 1);
    TEST_ASSERT_EQUAL_HEX8(0x7F, fb.px[0][2]);  // the I's stem
    TEST_ASSERT_EQUAL_HEX8(0x41, fb.px[0][1]);
    ewi_fb_text(&fb, 10, 4, "I", 1);  // straddles two pages
    TEST_ASSERT_EQUAL_HEX8(0xF0, fb.px[0][12]);
    TEST_ASSERT_EQUAL_HEX8(0x07, fb.px[1][12]);

    ewi_settings s;
    ewi_settings_default(&s);
    ewi_menu m = {.item = -1};
    ewi_ui_draw(&fb, &m, &s, &(ewi_ui_status){.note = 62, .breath = 1.0f, .battery = -1});
    TEST_ASSERT_EQUAL_HEX8(0x3F, fb.px[7][60] & 0x3F);  // full breath bar: rows 56-61
    ewi_ui_draw(&fb, &m, &s, &(ewi_ui_status){.note = -1, .breath = 0.0f, .battery = -1});
    TEST_ASSERT_EQUAL_HEX8(0x00, fb.px[7][60] & 0x3F);
}

static void test_diag_screen(void)
{
    ewi_fb fb;
    ewi_ui_draw_diag(&fb, &(ewi_diag){.keys = EWI_KEY(K_OCTAVE) | EWI_KEY(K_LOW_C), .breath_pa = 1234, .bite = 2048,
                                      .cell_mv = 3900, .charge = EWI_CHG_CHARGING});
    // K01 box at x 16-18, rows 10-16: filled, so its centre column is set on both pages
    TEST_ASSERT_EQUAL_HEX8(0xFC, fb.px[1][17] & 0xFC);  // rows 10-15
    TEST_ASSERT_EQUAL_HEX8(0x01, fb.px[2][17] & 0x01);  // row 16
    // K02 not pressed: hollow, centre column only has the top and bottom edges
    TEST_ASSERT_EQUAL_HEX8(0x04, fb.px[1][22] & 0xFC);
    // K22 = 10th box of the second row, x 61-63, rows 19-25: filled
    TEST_ASSERT_EQUAL_HEX8(0xF8, fb.px[2][62] & 0xF8);
    TEST_ASSERT_EQUAL_HEX8(0x03, fb.px[3][62] & 0x03);
}

static void test_battery(void)
{
    TEST_ASSERT_EQUAL(EWI_CHG_IDLE, ewi_charge_state(true, true));
    TEST_ASSERT_EQUAL(EWI_CHG_CHARGING, ewi_charge_state(true, false));
    TEST_ASSERT_EQUAL(EWI_CHG_FAULT, ewi_charge_state(false, true));
    TEST_ASSERT_EQUAL(EWI_CHG_FAULT_LATCHED, ewi_charge_state(false, false));

    TEST_ASSERT_EQUAL(0, ewi_battery_percent(3000));
    TEST_ASSERT_EQUAL(100, ewi_battery_percent(4250));
    TEST_ASSERT_EQUAL(52, ewi_battery_percent(3800));
    TEST_ASSERT_EQUAL(59, ewi_battery_percent(3850));  // halfway between 52 and 66
    for (int mv = 3300; mv < 4200; mv++) TEST_ASSERT_TRUE(ewi_battery_percent(mv + 1) >= ewi_battery_percent(mv));

    TEST_ASSERT_TRUE(ewi_led_on(EWI_CHG_CHARGING, 50, 1234));
    TEST_ASSERT_FALSE(ewi_led_on(EWI_CHG_IDLE, 50, 50));
    TEST_ASSERT_TRUE(ewi_led_on(EWI_CHG_IDLE, 5, 50));
    TEST_ASSERT_FALSE(ewi_led_on(EWI_CHG_IDLE, 5, 150));
    TEST_ASSERT_FALSE(ewi_led_on(EWI_CHG_IDLE, -1, 50));  // no reading yet
    TEST_ASSERT_TRUE(ewi_led_on(EWI_CHG_FAULT, 50, 100));
    TEST_ASSERT_FALSE(ewi_led_on(EWI_CHG_FAULT, 50, 200));

    ewi_fb a, b;
    ewi_settings s;
    ewi_settings_default(&s);
    ewi_menu m = {.item = -1};
    ewi_ui_draw(&a, &m, &s, &(ewi_ui_status){.note = -1, .battery = 80, .charge = EWI_CHG_IDLE});
    ewi_ui_draw(&b, &m, &s, &(ewi_ui_status){.note = -1, .battery = 80, .charge = EWI_CHG_CHARGING});
    TEST_ASSERT_TRUE(memcmp(a.px[0], b.px[0], 128) != 0);  // "CHG" shows on the top row
}

void app_main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_chain_decoding);
    RUN_TEST(test_fingering);
    RUN_TEST(test_lowpass_time_constant);
    RUN_TEST(test_ms4525_scale);
    RUN_TEST(test_voice);
    RUN_TEST(test_aftertouch_breath);
    RUN_TEST(test_breath_14bit);
    RUN_TEST(test_latency_tools);
    RUN_TEST(test_bite_bend);
    RUN_TEST(test_synth_silent_without_note);
    RUN_TEST(test_synth_pitch_and_breath);
    RUN_TEST(test_synth_presets);
    RUN_TEST(test_blemidi_packet);
    RUN_TEST(test_menu);
    RUN_TEST(test_screen);
    RUN_TEST(test_battery);
    RUN_TEST(test_diag_screen);
    printf(UNITY_END() ? "EWI TESTS FAILED\n" : "EWI TESTS PASSED\n");
}
