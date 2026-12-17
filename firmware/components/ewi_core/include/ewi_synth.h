// Onboard synth: one analog-style voice. A saw/square oscillator goes through a resonant
// low-pass whose cutoff opens with breath. It plays the same MIDI the EWI sends out, so
// what you hear matches what a DAW gets.
#pragma once

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    // settings
    float saw_mix;                      // 0 = square, 1 = saw
    float cutoff_min_hz, cutoff_max_hz; // filter cutoff at no breath and at full breath
    float resonance;                    // 0-0.9
    float glide_ms;                     // pitch glide between legato notes
    float bend_semitones;               // pitch-bend range (bite vibrato)
    float gain;
    uint8_t breath_cc;                  // the CC that carries breath, 2 by default, or EWI_BREATH_AT
    int transpose;                      // semitones added to every note (the bass preset plays an octave down)
    // state
    float fs, phase, freq, target_freq, bend;
    float breath, level, level_coef, glide_coef;
    float ic1, ic2;                     // filter state
    int note;                           // sounding note, or -1
} ewi_synth;

void ewi_synth_init(ewi_synth *s, float sample_rate);
// Note on, note off, the breath CC (or channel aftertouch) and pitch bend; other messages are ignored.
void ewi_synth_midi(ewi_synth *s, uint8_t status, uint8_t d1, uint8_t d2);
// Sound presets: set the tone settings above, never the playing state.
#define EWI_SYNTH_PRESETS 6
void ewi_synth_preset(ewi_synth *s, int preset);
const char *ewi_synth_preset_name(int preset);
// Renders n mono samples in -1..1.
void ewi_synth_render(ewi_synth *s, float *out, int n);
