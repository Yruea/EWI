#include "ewi_core.h"

#include <math.h>
#include <stdlib.h>

uint32_t ewi_keys_from_chain(const uint8_t raw[4])
{
    // D0 carries a register's first key and D7 its eighth; D7 shifts out first, so bit 0 of
    // each byte is the first key. Unused inputs (D4-D7 of the second register) are tied low: mask them off.
    return (uint32_t)(~raw[0] & 0xFF)               // K01-K08
         | (uint32_t)(~raw[1] & 0x0F) << 8          // K09-K12
         | (uint32_t)(~raw[2] & 0xFF) << 12         // K13-K20
         | (uint32_t)(~raw[3] & 0x03) << 20;        // K21-K22
}

int ewi_fingering_note(uint32_t k)
{
#define ON(key) ((k & EWI_KEY(key)) != 0)
    const bool b = ON(K_B), a = ON(K_A), g = ON(K_G), f = ON(K_F), e = ON(K_E), d = ON(K_D);
    int n;
    if (ON(K_PALM_D) && !b && !a && !g) {  // palm keys above the open C#
        n = 74;                                         // D
        if (ON(K_PALM_EB)) n = 75;                      // Eb
        if (ON(K_PALM_EB) && ON(K_HIGH_E)) n = 76;      // E
        if (ON(K_PALM_EB) && ON(K_HIGH_E) && ON(K_PALM_F)) n = 77;  // F
        if (ON(K_HIGH_FS)) n = 78;                      // F#
    } else if (b && a && g) {
        if (f && e && d) {
            n = ON(K_LOW_BB) ? 58 : ON(K_LOW_B) ? 59 : ON(K_LOW_CS) ? 61 : ON(K_LOW_C) ? 60 : ON(K_LOW_EB) ? 63 : 62;
        } else if (f && e) {
            n = 64;                                     // E
        } else if (f) {
            n = 65;                                     // F
        } else if (e || ON(K_ALT_FS)) {
            n = 66;                                     // F#: fork (RH2) or the alternate key
        } else {
            n = ON(K_GS) ? 68 : 67;                     // G#, G
        }
    } else if (b && a) {
        n = 69;                                         // A
    } else if (b) {
        n = ON(K_SIDE_C) ? 72 : (ON(K_BIS) || ON(K_SIDE_BB) || f) ? 70 : 71;  // side C, Bb (bis, side, 1+1), B
    } else if (a) {
        n = 72;                                         // C (LH2 alone)
    } else {
        n = 73;                                         // C# (all open)
    }
    return ON(K_OCTAVE) ? n + 12 : n;
#undef ON
}

void ewi_lowpass_init(ewi_lowpass *f, float cutoff_hz, float sample_hz)
{
    f->a = 1.0f - expf(-2.0f * (float)M_PI * cutoff_hz / sample_hz);
    f->y = 0.0f;
}

float ewi_lowpass_step(ewi_lowpass *f, float x)
{
    f->y += f->a * (x - f->y);
    return f->y;
}

float ewi_ms4525_pa(uint16_t counts)
{
    // Type A: 10 % to 90 % of 2^14 counts spans Pmin to Pmax (0 to 1 psi = 6894.76 Pa)
    return ((float)(counts & 0x3FFF) - 1638.0f) * 6894.76f / (0.8f * 16383.0f);
}

void ewi_voice_init(ewi_voice *v)
{
    *v = (ewi_voice){.on = 0.05f, .off = 0.02f, .channel = 0, .breath_cc = 2, .settle_ticks = 3,
                     .note = -1, .pending = -1, .pending_ticks = 0, .last_cc = -1, .last_14 = -1};
}

static uint8_t to7(float x)
{
    return x <= 0.0f ? 0 : x >= 1.0f ? 127 : (uint8_t)(x * 127.0f + 0.5f);
}

void ewi_voice_update(ewi_voice *v, float breath, int fingered, ewi_midi_send send)
{
    const uint8_t ch = v->channel & 0x0F;
    // a fingering has to hold for a few ticks, so passing through other notes while the fingers
    // move between two fingerings never sounds
    if (fingered != v->pending) {
        v->pending = fingered;
        v->pending_ticks = 0;
    } else if (v->pending_ticks < v->settle_ticks) {
        v->pending_ticks++;
    }
    const bool settled = v->pending_ticks >= v->settle_ticks;

    if (v->hires && v->breath_cc != EWI_BREATH_AT) {
        const int x = breath <= 0.0f ? 0 : breath >= 1.0f ? 16383 : (int)(breath * 16383.0f + 0.5f);
        if (v->hires_wait > 0) v->hires_wait--;
        // TRS MIDI carries about 1000 3-byte messages a second. A 4-count deadband and a 3 ms gap
        // keep the MSB/LSB pairs well under that and still far above the 100 Hz breath bandwidth.
        // Rest and full breath always go out, so the receiver never stops just short of either.
        const bool end = (x == 0 || x == 16383) && x != v->last_14;
        if (end || ((v->last_14 < 0 || abs(x - v->last_14) >= 4) && !v->hires_wait)) {
            if (v->last_14 < 0 || x >> 7 != v->last_14 >> 7) send(0xB0 | ch, v->breath_cc, (uint8_t)(x >> 7));
            send(0xB0 | ch, v->breath_cc + 32, (uint8_t)(x & 0x7F));  // LSB after MSB, as receivers expect
            v->last_14 = x;
            v->hires_wait = 3;
        }
        v->last_cc = -1;  // a switch back to 7-bit sends the current value at once
    } else if (to7(breath) != v->last_cc) {
        const int cc = to7(breath);
        if (v->breath_cc == EWI_BREATH_AT) send(0xD0 | ch, (uint8_t)cc, 0);
        else send(0xB0 | ch, v->breath_cc, (uint8_t)cc);
        v->last_cc = cc;
        v->last_14 = -1;
    }

    if (v->note < 0) {
        if (breath >= v->on && settled) {
            v->note = v->pending;
            send(0x90 | ch, (uint8_t)v->note, to7(breath) ? to7(breath) : 1);
        }
    } else if (breath < v->off) {
        send(0x80 | ch, (uint8_t)v->note, 0);
        v->note = -1;
    } else if (settled && v->pending != v->note) {  // legato: new note on before the old note off
        send(0x90 | ch, (uint8_t)v->pending, to7(breath) ? to7(breath) : 1);
        send(0x80 | ch, (uint8_t)v->note, 0);
        v->note = v->pending;
    }
}

uint16_t ewi_bite_bend(float bite, float rest, float depth)
{
    float b = 8192.0f + (bite - rest) * depth * 8192.0f;
    return b < 0.0f ? 0 : b > 16383.0f ? 16383 : (uint16_t)(b + 0.5f);
}

void ewi_blemidi_reset(ewi_blemidi *p, int max)
{
    p->len = 0;
    p->max = max < (int)sizeof p->buf ? max : (int)sizeof p->buf;
}

bool ewi_blemidi_add(ewi_blemidi *p, uint16_t ms, uint8_t status, uint8_t d1, uint8_t d2)
{
    const int len = ewi_midi_len(status);
    const int need = 1 + len + (p->len ? 0 : 1);  // timestamp, message, and a header before the first
    if (p->len + need > p->max) return false;
    if (!p->len) p->buf[p->len++] = 0x80 | (ms >> 7 & 0x3F);
    p->buf[p->len++] = 0x80 | (ms & 0x7F);
    p->buf[p->len++] = status;
    p->buf[p->len++] = d1 & 0x7F;
    if (len == 3) p->buf[p->len++] = d2 & 0x7F;
    return true;
}

void ewi_latency_stimulus(uint32_t ms, float *breath, int *note)
{
    const uint32_t t = ms % EWI_LAT_PERIOD_MS;
    *breath = t < 200 ? 0.6f : 0.0f;
    *note = t >= 100 && t < 250 ? 64 : 62;  // back to 62 in the silence, so an onset is breath alone
}

void ewi_latency_sysex(uint8_t out[12], int type, uint32_t midi_us, uint32_t audio_us)
{
    out[0] = 0xF0, out[1] = 0x7D, out[2] = 'E', out[3] = 'L', out[4] = type & 0x7F;  // 0x7D: non-commercial ID
    for (int i = 0; i < 3; i++) {
        out[5 + i] = midi_us >> (14 - 7 * i) & 0x7F;  // most significant group first; 21 bits, up to 2 s
        out[8 + i] = audio_us >> (14 - 7 * i) & 0x7F;
    }
    out[11] = 0xF7;
}
