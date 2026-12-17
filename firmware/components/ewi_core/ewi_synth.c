#include "ewi_synth.h"

#include <math.h>

#include "ewi_core.h"

void ewi_synth_init(ewi_synth *s, float fs)
{
    *s = (ewi_synth){.saw_mix = 0.7f, .cutoff_min_hz = 300.0f, .cutoff_max_hz = 6000.0f, .resonance = 0.3f,
                     .glide_ms = 15.0f, .bend_semitones = 1.0f, .gain = 0.8f, .breath_cc = 2, .fs = fs, .freq = 440.0f,
                     .target_freq = 440.0f, .note = -1};
    s->level_coef = 1.0f - expf(-1.0f / (0.005f * fs));  // 5 ms: smooths 7-bit breath steps, no clicks
}

static const struct {
    const char *name;
    float saw_mix, cutoff_min_hz, cutoff_max_hz, resonance, glide_ms;
    int transpose;
} presets[EWI_SYNTH_PRESETS] = {
    {"Lead", 0.7f, 300, 6000, 0.30f, 15, 0},     // the default voice
    {"Brass", 1.0f, 200, 4500, 0.15f, 10, 0},    // all saw, wide filter sweep
    {"Reed", 0.0f, 500, 3500, 0.20f, 10, 0},     // square: odd harmonics, like a clarinet
    {"Mellow", 0.2f, 400, 2000, 0.00f, 20, 0},   // dark and soft, flute-like
    {"Bass", 0.8f, 150, 2500, 0.50f, 30, -12},   // an octave down
    {"Squelch", 1.0f, 150, 8000, 0.80f, 40, 0},  // high resonance: the filter sings as breath opens it
};

void ewi_synth_preset(ewi_synth *s, int preset)
{
    if (preset < 0 || preset >= EWI_SYNTH_PRESETS) preset = 0;
    s->saw_mix = presets[preset].saw_mix;
    s->cutoff_min_hz = presets[preset].cutoff_min_hz;
    s->cutoff_max_hz = presets[preset].cutoff_max_hz;
    s->resonance = presets[preset].resonance;
    s->glide_ms = presets[preset].glide_ms;
    s->transpose = presets[preset].transpose;
}

const char *ewi_synth_preset_name(int preset)
{
    return presets[preset < 0 || preset >= EWI_SYNTH_PRESETS ? 0 : preset].name;
}

void ewi_synth_midi(ewi_synth *s, uint8_t status, uint8_t d1, uint8_t d2)
{
    switch (status & 0xF0) {
    case 0x90:
        if (d2) {
            s->target_freq = 440.0f * exp2f((d1 + s->transpose - 69) / 12.0f);
            if (s->note < 0) s->freq = s->target_freq;  // glide only between legato notes
            s->note = d1;
            break;
        }
        [[fallthrough]];  // note on with velocity 0 is a note off
    case 0x80:
        if (d1 == s->note) s->note = -1;  // legato sends the new note on before the old note off
        break;
    case 0xB0:
        if (d1 == s->breath_cc) s->breath = d2 / 127.0f;
        break;
    case 0xD0:
        if (s->breath_cc == EWI_BREATH_AT) s->breath = d1 / 127.0f;
        break;
    case 0xE0:
        s->bend = ((d1 | d2 << 7) - 8192) / 8192.0f;
        break;
    }
}

// PolyBLEP: rounds off each waveform jump so it does not alias
static float blep(float t, float dt)
{
    if (t < dt) {
        t /= dt;
        return t + t - t * t - 1.0f;
    }
    if (t > 1.0f - dt) {
        t = (t - 1.0f) / dt;
        return t * t + t + t + 1.0f;
    }
    return 0.0f;
}

void ewi_synth_render(ewi_synth *s, float *out, int n)
{
    const float glide = s->glide_ms > 0 ? 1.0f - expf(-1.0f / (s->glide_ms * 0.001f * s->fs)) : 1.0f;
    const float target = s->note >= 0 ? s->breath : 0.0f;
    // filter coefficients once per block, from the level at its start (Zavalishin's TPT state-variable filter)
    float fc = s->cutoff_min_hz * powf(s->cutoff_max_hz / s->cutoff_min_hz, s->level);
    fc = fminf(fc, 0.45f * s->fs);
    const float g = tanf((float)M_PI * fc / s->fs), k = 2.0f - 2.0f * s->resonance;
    const float a1 = 1.0f / (1.0f + g * (g + k)), a2 = g * a1, a3 = g * a2;
    const float bend = exp2f(s->bend * s->bend_semitones / 12.0f);

    for (int i = 0; i < n; i++) {
        s->freq += glide * (s->target_freq - s->freq);
        s->level += s->level_coef * (target - s->level);
        if (target == 0.0f && s->level < 1e-6f) s->level = 0.0f;  // stop before denormals, which are slow
        const float dt = s->freq * bend / s->fs;
        const float p = s->phase, p2 = p < 0.5f ? p + 0.5f : p - 0.5f;
        const float saw = 2.0f * p - 1.0f - blep(p, dt);
        const float sq = (p < 0.5f ? 1.0f : -1.0f) + blep(p, dt) - blep(p2, dt);
        s->phase += dt;
        if (s->phase >= 1.0f) s->phase -= 1.0f;

        const float x = s->saw_mix * saw + (1.0f - s->saw_mix) * sq;
        const float v3 = x - s->ic2, v1 = a1 * s->ic1 + a2 * v3, v2 = s->ic2 + a2 * s->ic1 + a3 * v3;
        s->ic1 = 2.0f * v1 - s->ic1;
        s->ic2 = 2.0f * v2 - s->ic2;
        const float y = v2 * s->level * s->gain;
        out[i] = y > 1.0f ? 1.0f : y < -1.0f ? -1.0f : y;
    }
}
