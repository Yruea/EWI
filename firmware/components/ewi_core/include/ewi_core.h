// Board-independent EWI logic: key chain decoding, sax fingering, breath filter, note and
// expression output. No ESP-IDF calls here, so it runs under the unit tests as-is.
#pragma once

#include <stdbool.h>
#include <stdint.h>

// Key numbers K01-K22 (hardware/README.md key map). Bit k-1 of a key mask is key k.
enum {
    K_OCTAVE = 1, K_PALM_D, K_PALM_EB, K_PALM_F, K_B, K_BIS, K_A, K_G, K_GS, K_LOW_CS, K_LOW_B, K_LOW_BB,  // upper board
    K_HIGH_E, K_SIDE_C, K_SIDE_BB, K_F, K_E, K_ALT_FS, K_D, K_HIGH_FS, K_LOW_EB, K_LOW_C,              // lower board
};
#define EWI_KEY(k) (1u << ((k) - 1))

// The four 74HC165 bytes in the order they leave the chain (upper U13, U14, lower U11, U12),
// each read MSB first, to a mask of pressed keys. A pressed key pulls its hall switch low.
uint32_t ewi_keys_from_chain(const uint8_t raw[4]);

// Written alto sax pitch (MIDI note) for a key mask: low Bb3 = 58 to high F#6 = 90.
int ewi_fingering_note(uint32_t keys);

// One-pole low-pass, the breath filter the simulation passed at 80 Hz (sim/out/results.md).
typedef struct {
    float a, y;
} ewi_lowpass;
void ewi_lowpass_init(ewi_lowpass *f, float cutoff_hz, float sample_hz);
float ewi_lowpass_step(ewi_lowpass *f, float x);

// MS4525DO 14-bit reading (output type A, 0 to 1 psi) to pascals.
float ewi_ms4525_pa(uint16_t counts);

// Channel messages go through one 3-byte callback; program change and channel aftertouch
// (0xC0, 0xD0) carry only d1, and the outputs send ewi_midi_len bytes of {status, d1, d2}.
typedef void (*ewi_midi_send)(uint8_t status, uint8_t d1, uint8_t d2);
static inline int ewi_midi_len(uint8_t status) { return (status & 0xE0) == 0xC0 ? 2 : 3; }

#define EWI_BREATH_AT 128  // breath_cc value that sends breath as channel aftertouch instead of a CC

typedef struct {
    // settings
    float on, off;        // breath (0-1) that starts and ends a note; off < on is the hysteresis (SPEC R8)
    uint8_t channel;      // 0-15
    uint8_t breath_cc;    // CC2 by default, or EWI_BREATH_AT (SPEC R9)
    int settle_ticks;     // a new fingering must hold this many ticks before the note changes
    // state
    int note;             // sounding note, or -1
    int pending, pending_ticks;
    int last_cc;
    bool hires;           // 14-bit breath: MSB on breath_cc, LSB on breath_cc + 32 (SPEC R9); not for aftertouch
    int last_14, hires_wait;
} ewi_voice;

void ewi_voice_init(ewi_voice *v);
// One control tick: breath (0-1, filtered) and the fingered note in; MIDI out through send.
void ewi_voice_update(ewi_voice *v, float breath, int fingered, ewi_midi_send send);

// Bite to vibrato (SPEC I6): pitch bend from the bite pressure's deviation from its resting
// value, both 0-1. Returns a 14-bit pitch-bend value, 8192 = centre.
uint16_t ewi_bite_bend(float bite, float rest, float depth);

// BLE-MIDI packet (MIDI Association BLE-MIDI spec): a header byte carrying the top 6 bits of a
// 13-bit millisecond timestamp, then each message as a timestamp byte (low 7 bits) and the
// full message. Messages collect in one packet until the next notification sends it.
typedef struct {
    uint8_t buf[244];
    int len, max;  // max: the payload the link allows, ATT MTU - 3
} ewi_blemidi;

void ewi_blemidi_reset(ewi_blemidi *p, int max);
// false when the message does not fit; send the packet, reset, and add it again
bool ewi_blemidi_add(ewi_blemidi *p, uint16_t ms, uint8_t status, uint8_t d1, uint8_t d2);

// Latency test (SPEC V4, firmware built with CONFIG_EWI_LATENCY_TEST). A fixed 300 ms cycle
// replaces the sensors: breath steps on at 0 ms with note 62 (an onset), the fingering moves to 64
// at 100 ms (a legato change, which waits out the fingering settle time), breath stops at 200 ms
// and the fingering returns to 62 at 250 ms.
enum { EWI_LAT_ONSET = 1, EWI_LAT_LEGATO = 2 };
#define EWI_LAT_PERIOD_MS 300
void ewi_latency_stimulus(uint32_t ms, float *breath, int *note);
// SysEx report of one event, 12 bytes: F0 7D 45 4C, type, then the delays from the sensor
// sampling tick to the MIDI send and to the audio leaving for the DAC, in us as three 7-bit groups each, F7.
void ewi_latency_sysex(uint8_t out[12], int type, uint32_t midi_us, uint32_t audio_us);
