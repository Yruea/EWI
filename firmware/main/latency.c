// Latency test mode (CONFIG_EWI_LATENCY_TEST, SPEC V4): times each note event from the tick that
// sampled the sensors to the MIDI send and to the audio block leaving for the DAC.
#include "sdkconfig.h"
#if CONFIG_EWI_LATENCY_TEST
#include "esp_timer.h"
#include "ewi_core.h"
#include "io.h"

// After i2s_channel_write returns, the block waits behind the 2 other full DMA buffers (audio.c):
// it starts playing 2 ms later.
#define PLAYOUT_US 2000

static volatile int armed_note = -1, type;
static volatile int64_t t0, midi_us, audio_us;
static volatile bool done;

void latency_event(int event_type, int64_t sampled_at, int note)
{
    if (armed_note >= 0) return;  // the last event hasn't reached the audio yet: skip this one
    t0 = sampled_at;
    midi_us = esp_timer_get_time() - sampled_at;
    type = event_type;
    armed_note = note;
}

void latency_audio_out(int rendered_note)
{
    if (armed_note >= 0 && rendered_note == armed_note) {
        audio_us = esp_timer_get_time() - t0 + PLAYOUT_US;
        armed_note = -1;
        done = true;
    }
}

void latency_report(void)
{
    if (!done) return;
    done = false;
    uint8_t x[12];
    ewi_latency_sysex(x, type, (uint32_t)midi_us, (uint32_t)audio_us);
    midi_send_sysex(x, sizeof x);
}
#endif
